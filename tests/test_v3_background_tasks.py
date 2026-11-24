"""选题生成与建任务初稿不应阻塞 HTTP 请求。"""

from __future__ import annotations

import threading
import time

from fastapi.testclient import TestClient

from app.db import connect, json_dump, utc_now
from app.main import app


def _wait_task(client: TestClient, task_id: str, timeout: float = 5.0) -> dict:
    deadline = time.monotonic() + timeout
    last: dict = {}
    while time.monotonic() < deadline:
        response = client.get(f"/api/topics/generate/{task_id}")
        assert response.status_code == 200
        last = response.json()
        if last["status"] in {"completed", "failed"}:
            return last
        time.sleep(0.03)
    raise AssertionError(f"选题后台任务未在 {timeout}s 内完成：{last}")


def test_topic_generation_returns_task_before_llm_finishes(monkeypatch):
    from app.services import agent

    release = threading.Event()
    entered = threading.Event()

    def fake_generate(focus, limit, target_metric, *, created_by="", progress=None, account_id=""):
        entered.set()
        if progress:
            progress(40, "豆包正在生成选题")
        # 卡住后台线程，证明 HTTP 响应不是等模型返回后才发出的。
        assert release.wait(timeout=10)
        if progress:
            progress(100, "选题卡已更新")
        return [{"id": index, "title": f"测试选题 {index}"} for index in range(limit)]

    monkeypatch.setattr(agent, "generate_topics", fake_generate)

    with TestClient(app) as client:
        started_at = time.monotonic()
        response = client.post(
            "/api/topics/generate",
            json={"focus": "修图", "limit": 5, "background": True},
        )
        assert response.status_code == 200
        body = response.json()
        assert body["task_id"]
        try:
            # 后台线程已进入模型调用并卡住，而 HTTP 此刻已经返回 —— 这是"不阻塞"的
            # 确定性证据。不能再用绝对耗时阈值（并发机器上 1.0s 会被负载抖动误伤）。
            # 后台线程可能被操作系统调度推迟（-n 4 且机器已有其它负载时实测 >2s），
            # 因此给足 10s 让"线程已进入模型调用"这件事显现；判别力由 release 未被置位 +
            # 兜底上限保证：若请求真的同步等模型，最早已在 release.wait(10) 超时后才返回。
            assert entered.wait(timeout=10.0)
            assert not release.is_set()
            assert time.monotonic() - started_at < 8.0
        finally:
            release.set()

        task = _wait_task(client, body["task_id"])
        assert task["status"] == "completed"
        assert task["progress"] == 100
        assert len(task["items"]) == 5


def test_create_job_background_returns_before_llm_draft(monkeypatch):
    from app.services import agent

    monkeypatch.setenv("JICHUANG_AUTO_COPY_LLM", "1")

    release = threading.Event()
    entered = threading.Event()

    def fake_draft(topic, context):
        entered.set()
        # 卡住后台补全线程：创建任务必须在模型返回之前就响应。
        assert release.wait(timeout=10)
        return {
            "titles": ["豆包补全后的标题"],
            "hooks": ["豆包补全后的开头。"],
            "body": "这是豆包在后台补全的正文，用来验证创建任务不会被模型阻塞。",
            "tags": ["修图", "记录"],
        }

    monkeypatch.setattr(agent, "_build_llm_draft", fake_draft)

    with TestClient(app) as client:
        with connect() as conn:
            now = utc_now()
            cursor = conn.execute(
                """
                INSERT INTO topic_cards
                (title, audience, user_problem, angle, content_function, score,
                 evidence_ids, evidence_mode, knowledge_refs, status, created_at,
                 source, source_ref, created_by)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'candidate', ?, 'knowledge', 'rules', 'test')
                """,
                (
                    "测试选题",
                    "测试人群",
                    "测试问题",
                    "测试角度",
                    "收藏",
                    80,
                    json_dump([]),
                    "self_experience_required",
                    json_dump([]),
                    now,
                ),
            )
            topic_id = cursor.lastrowid

        started_at = time.monotonic()
        response = client.post(
            "/api/jobs",
            json={"topic_card_id": topic_id, "background": True},
        )
        assert response.status_code == 200
        job = response.json()
        try:
            # 与上一个用例同口径：以后台线程"已进入且仍被卡住"作为非阻塞证据。
            assert entered.wait(timeout=10.0)
            assert not release.is_set()
            assert time.monotonic() - started_at < 8.0
        finally:
            release.set()
        assert job["selected_title"] != "豆包补全后的标题"

        deadline = time.monotonic() + 8.0
        status: dict = {}
        while time.monotonic() < deadline:
            status_response = client.get(f"/api/jobs/{job['id']}/draft-status")
            assert status_response.status_code == 200
            status = status_response.json()
            if status["status"] in {"completed", "failed", "skipped"}:
                break
            time.sleep(0.05)
        assert status.get("status") == "completed", status

        updated = client.get(f"/api/jobs/{job['id']}").json()
        assert updated["selected_title"] == "豆包补全后的标题"
        assert "后台补全" in updated["body"]
