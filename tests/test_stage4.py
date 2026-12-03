"""阶段 4 验收测试：内容生产、发布闸门、会话状态与回收闭环。

对应《新媒体Agent后续推进任务文档.md》4.6。当前没有可用账号，端到端演练全部
跑在 `tests/mock_publish` 的本地模拟页面上（真实 Playwright，但不连接小红书）。
"""
from __future__ import annotations

import json
import uuid
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.db import connect, utc_now
from app.main import app
from app.services import agent, content_gate, publishing
from app.services.publisher import get_publish_session

MOCK_LOG = Path(__file__).resolve().parent / "mock_publish" / "publish-log.jsonl"


def _make_job(title: str, body: str, *, status: str = "approved") -> dict:
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO topic_cards
            (title, audience, user_problem, angle, content_function, score,
             evidence_ids, evidence_mode, knowledge_refs, status, created_at)
            VALUES (?, '测试人群', '测试问题', '测试角度', '教程', 80.0, '[]',
                    'self_experience_required', '[]', 'candidate', ?)
            """,
            (f"选题-{title}", utc_now()),
        )
        topic_id = cursor.lastrowid
    job = agent.create_job(topic_id)
    return agent.update_job(
        job["id"], {"selected_title": title, "body": body, "status": status}
    )


# --- 沙盒环境：本地模拟页面 + 真实 Playwright -----------------------------


@pytest.fixture(scope="module", autouse=True)
def sandbox_env():
    """整个模块都在沙盒模式运行：本地模拟页面 + 真实 Playwright，不连接小红书。"""
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from mock_publish.server import MockPublishServer, find_chromium

    log_path = Path(settings.data_dir) / "mock_publish_log.jsonl"
    server = MockPublishServer(log_path)
    server.__enter__()
    executable = find_chromium()
    saved = (
        settings.publish_base_url,
        settings.playwright_headless,
        settings.playwright_executable,
    )
    import os

    os.environ["XHS_PUBLISH_BASE_URL"] = server.base_url
    os.environ["PLAYWRIGHT_HEADLESS"] = "true"
    if executable:
        os.environ["PLAYWRIGHT_CHROMIUM_EXECUTABLE"] = executable
    object.__setattr__(settings, "publish_base_url", server.base_url)
    object.__setattr__(settings, "playwright_headless", True)
    if executable:
        object.__setattr__(settings, "playwright_executable", executable)
    try:
        yield server
    finally:
        (
            object.__setattr__(settings, "publish_base_url", saved[0])
            or object.__setattr__(settings, "playwright_headless", saved[1])
            or object.__setattr__(settings, "playwright_executable", saved[2])
        )
        server.__exit__(None, None, None)


def _wait(session_id: str, targets: set[str], timeout: float = 90.0) -> dict:
    import time

    deadline = time.time() + timeout
    last = None
    while time.time() < deadline:
        last = get_publish_session(session_id)
        if last["status"] in targets:
            return last
        time.sleep(0.3)
    raise AssertionError(
        f"会话在 {timeout}s 内未到 {targets}，最后状态 {(last or {}).get('status')}: "
        f"{(last or {}).get('message')}"
    )


# --- 4.6.1 从已确认选题创建内容任务 --------------------------------------


def test_create_job_from_confirmed_topic():
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO topic_cards
            (title, audience, user_problem, angle, content_function, score,
             evidence_ids, evidence_mode, knowledge_refs, status, created_at)
            VALUES ('阶段4选题', '人群', '问题', '角度', '教程', 82.0, '[]',
                    'platform_evidence', '[]', 'candidate', ?)
            """,
            (utc_now(),),
        )
        topic_id = cursor.lastrowid
    job = agent.create_job(topic_id)
    assert job["topic_card_id"] == topic_id
    with connect() as conn:
        topic = conn.execute(
            "SELECT status FROM topic_cards WHERE id = ?", (topic_id,)
        ).fetchone()
        versions = conn.execute(
            "SELECT step FROM content_versions WHERE content_job_id = ?", (job["id"],)
        ).fetchall()
    assert topic["status"] == "selected"
    assert [row["step"] for row in versions] == ["initial_draft"]


# --- 4.6.2 保存标题、正文、素材与版本 ------------------------------------


def test_job_keeps_versions_and_assets():
    job = _make_job("阶段四版本测试", "第一次正文内容，用于验证版本记录。")
    updated = agent.update_job(job["id"], {"body": "第二次正文内容，已人工修改。"})
    assert updated["body"] == "第二次正文内容，已人工修改。"
    with connect() as conn:
        steps = [
            row["step"]
            for row in conn.execute(
                "SELECT step FROM content_versions WHERE content_job_id = ? ORDER BY id",
                (job["id"],),
            ).fetchall()
        ]
    assert steps[0] == "initial_draft"
    assert steps.count("manual_edit") == 2  # _make_job 里一次 + 本用例一次

    asset_dir = settings.assets_dir / str(job["id"])
    asset_dir.mkdir(parents=True, exist_ok=True)
    (asset_dir / "cover.png").write_bytes(b"\x89PNG\r\n\x1a\n" + b"0" * 64)
    gate = content_gate.evaluate(job["id"])
    assert "cover.png" in gate["assets"]["images"]
    assert gate["assets"]["manifest"][0]["name"] == "cover.png"


# --- 4.6.3 闸门拦截空标题 / 空正文 / 重复任务 ---------------------------


def test_gate_blocks_empty_title_and_body():
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO content_jobs
            (topic_card_id, status, selected_title, selected_hook, body,
             generation_packet, review, created_at, updated_at)
            VALUES (NULL, 'drafting', '', '', '', '{}', '{}', ?, ?)
            """,
            (utc_now(), utc_now()),
        )
        job_id = cursor.lastrowid
    gate = content_gate.evaluate(job_id)
    assert gate["can_publish"] is False
    codes = {item["code"] for item in gate["blocking"]}
    assert "title_length" in codes
    assert "body_present" in codes


def test_gate_blocks_absolute_and_medical_claims():
    job = _make_job(
        "阶段四绝对化测试",
        "这个方法保证 3 天治愈，是全城唯一的顶级方案，100% 有效。",
    )
    gate = content_gate.evaluate(job["id"])
    assert gate["can_publish"] is False
    claim = next(item for item in gate["checks"] if item["code"] == "claim_check")
    assert claim["status"] == content_gate.BLOCK


def test_gate_blocks_duplicate_content():
    job = _make_job("阶段四重复测试", "用于验证重复发布拦截的正文，内容保持一致。")
    gate = content_gate.evaluate(job["id"])
    assert gate["can_publish"] is True
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO publish_sessions
            (id, content_job_id, status, image_paths, message, created_at, updated_at,
             content_hash)
            VALUES ('dup-session-1', ?, 'published', '[]', '沙盒演练', ?, ?, ?)
            """,
            (job["id"], utc_now(), utc_now(), gate["content_hash"]),
        )
    recheck = content_gate.evaluate(job["id"])
    duplicate = next(item for item in recheck["checks"] if item["code"] == "duplicate")
    assert duplicate["status"] == content_gate.BLOCK
    assert recheck["can_publish"] is False


def test_dry_run_preview_does_not_count_as_duplicate():
    """演练预览不提交发布，也不应阻塞同一内容随后的真实发布。"""
    job = _make_job("阶段四演练不占重复", "用于验证演练会话不阻塞真实发布的正文。")
    gate = content_gate.evaluate(job["id"])
    assert gate["can_publish"] is True
    dry_id = "dry-dup-" + uuid.uuid4().hex
    try:
        with connect() as conn:
            conn.execute(
                """
                INSERT INTO publish_sessions
                (id, content_job_id, status, image_paths, message,
                 created_at, updated_at, content_hash, mode)
                VALUES (?, ?, 'ready_for_confirmation', '[]', '演练预览',
                        ?, ?, ?, 'dry_run')
                """,
                (dry_id, job["id"], utc_now(), utc_now(), gate["content_hash"]),
            )
        recheck = content_gate.evaluate(job["id"])
        duplicate = next(item for item in recheck["checks"] if item["code"] == "duplicate")
        assert duplicate["status"] == content_gate.PASS
        assert recheck["can_publish"] is True
    finally:
        with connect() as conn:
            conn.execute("DELETE FROM publish_sessions WHERE id = ?", (dry_id,))


def test_gate_blocks_copied_observed_title():
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO note_snapshots
            (content_id, window_minutes, bucket_start, source, source_tier, title,
             captured_at, author_id)
            VALUES ('gate-observed-1', 1440, ?, 'manual', 'A',
                    '冬季羽绒服怎么选才不踩坑', ?, 'observed-a')
            """,
            (utc_now(), utc_now()),
        )
    job = _make_job("冬季羽绒服怎么选才不踩坑", "完全照搬别人标题的正文内容，用于验证复制拦截。")
    gate = content_gate.evaluate(job["id"])
    copy_check = next(item for item in gate["checks"] if item["code"] == "source_copy")
    assert copy_check["status"] == content_gate.BLOCK
    assert gate["can_publish"] is False


# --- 4.6.6 ENABLE_XHS_PUBLISH=false 不触发发布 --------------------------


def test_publish_disabled_blocks_prepare():
    job = _make_job("阶段四开关测试", "用于验证发布开关关闭时不会启动任何会话。")
    saved = settings.enable_xhs_publish
    object.__setattr__(settings, "enable_xhs_publish", False)
    try:
        gate = content_gate.evaluate(job["id"])
        account_check = next(
            item for item in gate["checks"] if item["code"] == "account_ready"
        )
        assert account_check["status"] == content_gate.BLOCK
        with pytest.raises(publishing.PublishError):
            publishing.prepare(job["id"])
        with connect() as conn:
            count = conn.execute(
                "SELECT COUNT(*) AS n FROM publish_sessions WHERE content_job_id = ?",
                (job["id"],),
            ).fetchone()["n"]
        assert count == 0
    finally:
        object.__setattr__(settings, "enable_xhs_publish", saved)


# --- 4.4 频率档位 --------------------------------------------------------


def test_frequency_experiment_two_tiers():
    saved = publishing.get_active_experiment()
    one = publishing.set_experiment(1, reason="阶段4验收：先跑 1 次/日")
    assert one["posts_per_day"] == 1
    assert one["status"] == "active"
    assert one["reason"]

    two = publishing.set_experiment(
        2, reason="阶段4验收：质量达标后升到 2 次/日", min_interval_minutes=240
    )
    assert two["posts_per_day"] == 2
    with connect() as conn:
        retired = conn.execute(
            "SELECT COUNT(*) AS n FROM publish_experiments WHERE status = 'retired'"
        ).fetchone()["n"]
    assert retired >= 1  # 旧档位被退役，历史保留

    with pytest.raises(publishing.PublishError):
        publishing.set_experiment(2, reason="", min_interval_minutes=240)
    with pytest.raises(publishing.PublishError):
        publishing.set_experiment(2, reason="间隔太小", min_interval_minutes=60)
    with pytest.raises(publishing.PublishError):
        publishing.set_experiment(5, reason="非法档位")

    slot = publishing.slot_status()
    assert slot["posts_per_day"] == 2
    assert slot["min_interval_minutes"] == 240
    # 恢复默认 1 次/日，避免影响后续用例
    publishing.set_experiment(
        saved["posts_per_day"], reason="恢复默认档位", min_interval_minutes=saved.get("min_interval_minutes")
    )


def test_slot_blocks_second_publish_within_interval():
    publishing.set_experiment(2, reason="验收：最小间隔生效", min_interval_minutes=240)
    job = _make_job("阶段四间隔测试", "用于验证最小间隔拦截的正文内容。")
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO publish_sessions
            (id, content_job_id, status, image_paths, message, created_at, updated_at)
            VALUES ('slot-session-1', ?, 'published', '[]', '验收占位', ?, ?)
            """,
            (job["id"], utc_now(), utc_now()),
        )
    slot = publishing.slot_status()
    assert slot["allowed"] is False
    # 无论先命中档位还是间隔，间隔本身都必须被正确计算
    assert slot["minutes_since_last"] is not None
    assert slot["minutes_since_last"] < slot["min_interval_minutes"]
    assert "最小间隔" in slot["reason"] or "已发布" in slot["reason"]
    publishing.set_experiment(1, reason="恢复默认档位", min_interval_minutes=360)


def test_dry_run_does_not_consume_publish_slot():
    """演练会话只用于校对，不占用真实账号的每日发布档位或最小间隔。"""
    job = _make_job("阶段四演练不占档位", "用于验证演练会话不消耗发布档位的正文内容。")
    before = publishing.slot_status()
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO publish_sessions
            (id, content_job_id, status, mode, image_paths, message, created_at, updated_at)
            VALUES ('dryrun-slot-session', ?, 'paused_structure', 'dry_run', '[]', '演练占位', ?, ?)
            """,
            (job["id"], utc_now(), utc_now()),
        )
    after = publishing.slot_status()
    assert after["used"] == before["used"]
    assert after["last_session_at"] == before["last_session_at"]
    assert all(item["mode"] != "dry_run" for item in content_gate._sessions_today(utc_now()))


# --- 4.6.4 / 4.6.5 / 4.6.8 端到端：自动填写 → 人工确认 → 发布成功 -------


def test_sandbox_publish_stops_for_confirmation_then_publishes(sandbox_env):
    job = _make_job(
        "阶段四端到端演练一次",
        "这是端到端演练的正文，用于验证自动填写与人工确认，不涉及任何对外发布。",
    )
    gate = content_gate.evaluate(job["id"])
    assert gate["can_publish"] is True, gate["blocking"]

    session = publishing.prepare(job["id"])
    session_id = session["id"]
    assert session["sandbox"] is True
    assert session["frequency_enforced"] is False

    ready = _wait(session_id, {"ready_for_confirmation", "failed", "needs_login"})
    assert ready["status"] == "ready_for_confirmation", ready["message"]
    assert ready["can_confirm"] is True
    assert Path(settings.publish_sessions_dir / session_id / "payload.json").exists()

    # 未携带一次性口令时不会触发点击。
    # 这里刻意不用 `with TestClient(app)`：进入/退出上下文会跑一遍应用 lifespan，
    # 而 R3 的发布 worker 恢复逻辑把「服务关闭」当成取消在途会话的信号
    # （captured log: `[recovery] reason=shutdown ...`、`关闭时强制终止发布 worker 1 个`），
    # 于是"校验 422"这个动作本身会把同一条在途发布会话置为 cancelled。
    # 用不带 lifespan 的客户端只发这一个校验请求：断言不变，也不干扰会话生命周期。
    client = TestClient(app)
    try:
        bad = client.post(
            f"/api/publish/sessions/{session_id}/confirm", json={"confirmation": "nope"}
        )
        assert bad.status_code == 422
    finally:
        client.close()

    command_path = settings.publish_sessions_dir / session_id / "command.json"
    command_path.write_text(
        json.dumps({"action": "publish", "nonce": "test"}), encoding="utf-8"
    )
    final = _wait(session_id, {"published", "failed", "result_unknown", "cancelled"})
    assert final["status"] == "published", final["message"]
    assert "沙盒" in final["message"]

    # 重复确认被拒绝，会话不会被二次点击
    with pytest.raises(Exception):
        publishing.confirm(session_id)

    detail = publishing.session_detail(session_id)
    assert "payload.json" in detail["artifacts"]
    assert "command.json" in detail["artifacts"]
    assert detail["sandbox"] is True
    assert detail["session"]["content_hash"]

    published_events = sandbox_env.publishes()
    assert len(published_events) >= 1
    assert any("端到端演练" in item["text"] for item in published_events)


# --- 4.6.7 结果未知不自动重发 -------------------------------------------


def test_unknown_result_requires_human_and_never_retries():
    job = _make_job("阶段四未知结果测试", "用于验证结果未知时的处置流程，不会被自动重发。")
    gate = content_gate.evaluate(job["id"])
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO publish_sessions
            (id, content_job_id, status, image_paths, message, created_at, updated_at,
             content_hash)
            VALUES ('unknown-session-1', ?, 'result_unknown', '[]',
                    '已提交发布，但未识别到明确结果', ?, ?, ?)
            """,
            (job["id"], utc_now(), utc_now(), gate["content_hash"]),
        )
    with pytest.raises(publishing.PublishError):
        publishing.confirm("unknown-session-1")
    with pytest.raises(publishing.PublishError):
        publishing.resolve_unknown("unknown-session-1", "published", resolved_by="  ")
    with pytest.raises(publishing.PublishError):
        publishing.resolve_unknown("unknown-session-1", "auto_retry", resolved_by="运营")

    resolved = publishing.resolve_unknown(
        "unknown-session-1", "published", resolved_by="运营负责人", note="平台后台已可见"
    )
    assert resolved["status"] == "published"
    assert resolved["resolution"] == "published"
    assert resolved["resolved_by"] == "运营负责人"
    # 人工核对 published 必须落到四态 confirmed，否则 status 与 result_state 口径分裂。
    assert resolved["result_state"] == "confirmed"
    assert resolved["resolution_source"] == "manual_verification"
    with pytest.raises(publishing.PublishError):
        publishing.resolve_unknown(
            "unknown-session-1", "not_published", resolved_by="运营负责人"
        )
    # 核对为「已发布」后才会生成回收任务
    tasks = publishing.list_recovery_tasks()
    assert any(item["session_id"] == "unknown-session-1" for item in tasks)


# --- 4.6.9 24h / 72h / 7d 回收任务 --------------------------------------


def test_recovery_tasks_and_outcome_collection():
    job = _make_job("阶段四回收测试", "用于验证 24 小时、72 小时与 7 天回收任务的正文。")
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO publish_sessions
            (id, content_job_id, status, image_paths, message, created_at, updated_at)
            VALUES ('recovery-session-1', ?, 'published', '[]', '验收占位', ?, ?)
            """,
            (job["id"], utc_now(), utc_now()),
        )
    created = publishing.create_recovery_tasks("recovery-session-1")
    assert [item["window_hours"] for item in created["windows"]] == [24, 72, 168]
    tasks = [
        item
        for item in publishing.list_recovery_tasks()
        if item["session_id"] == "recovery-session-1"
    ]
    assert len(tasks) == 3
    assert all(item["status"] == "pending" for item in tasks)

    outcome = publishing.record_outcome(
        "recovery-session-1",
        24,
        {"likes": 12, "saves": None, "comments": 3, "shares": None, "impressions": None},
        metrics_source="manual",
        source_tier="C",
    )
    assert outcome["counts"]["likes"] == 12
    assert outcome["counts"]["saves"] is None  # 缺失保持 NULL
    assert outcome["field_status"]["saves"] == "missing"
    with connect() as conn:
        done = conn.execute(
            "SELECT status FROM publish_recovery_tasks WHERE session_id = ? AND window_hours = 24",
            ("recovery-session-1",),
        ).fetchone()
    assert done["status"] == "done"
    with pytest.raises(publishing.PublishError):
        publishing.record_outcome("recovery-session-1", 12, {"likes": 1})


# --- 4.6.11 可查看各类任务 ----------------------------------------------


def test_list_sessions_by_status():
    job = _make_job("阶段四状态筛选", "用于验证按状态筛选发布会话的正文内容。")
    with connect() as conn:
        for status in ("failed", "cancelled", "result_unknown", "published"):
            conn.execute(
                """
                INSERT INTO publish_sessions
                (id, content_job_id, status, image_paths, message, created_at, updated_at)
                VALUES (?, ?, ?, '[]', '状态筛选用例', ?, ?)
                """,
                (f"status-demo-{status}", job["id"], status, utc_now(), utc_now()),
            )
    for status in ("failed", "cancelled", "result_unknown", "published"):
        items = publishing.list_sessions(status=status)
        assert any(item["id"] == f"status-demo-{status}" for item in items)
        assert all(item["status"] == status for item in items)


# --- 4.6.10 / 4.4 实验报表 ----------------------------------------------


def test_experiment_report_uses_known_denominators():
    # 关键点：本用例自己造数据，不依赖"前一个用例已经写过会话"。
    # 报表是全局聚合（窗口内全部 publish_sessions），并行/乱序下同 worker 的其它用例
    # 会往同一个库里写会话，所以既有 `session_total >= 1` 也不能默认成立。
    baseline = publishing.experiment_report(days=1)

    job = _make_job("实验报表重复口径", "同一篇内容发布两次用于验证重复计数的正文。")
    digest = uuid.uuid4().hex
    ids = [f"dup-demo-{digest}-{index}" for index in range(2)]
    with connect() as conn:
        for session_id in ids:
            conn.execute(
                """
                INSERT INTO publish_sessions
                (id, content_job_id, status, image_paths, message, content_hash,
                 created_at, updated_at)
                VALUES (?, ?, 'published', '[]', '重复口径用例', ?, ?, ?)
                """,
                (session_id, job["id"], digest, utc_now(), utc_now()),
            )

    try:
        report = publishing.experiment_report(days=1)
        assert report["session_total"] >= baseline["session_total"] + 2
        assert report["active_experiment"]["posts_per_day"] in (0, 1, 2)
        assert "分母" in report["denominator_note"]
        for key in ("review_pass_rate", "publish_success_rate", "unknown_result_rate",
                    "duplicate_publish_rate", "account_anomaly_rate"):
            assert key in report
        # 重复发布数口径：窗口内 content_hash 相同的会话数 - 1。
        # 用增量断言：只关心"我们造的这两条"带来的 +1，不受库里已有重复影响。
        assert report["duplicate_publish_count"] == baseline["duplicate_publish_count"] + 1
    finally:
        # 实验报表与稳定性快照都是"窗口内全局聚合"：残留的重复会话会让后面的
        # test_stage5 用例把 duplicate_publish_count 判成"恶化"（degraded），
        # 复用同一个 session 级库时必须在本用例结束前删掉自己造的数据。
        with connect() as conn:
            conn.execute(
                "DELETE FROM publish_sessions WHERE id IN (?, ?)", tuple(ids)
            )


# --- 4.6.12 十次演练证据（由 scripts/rehearse.py 生成） ------------------


def test_ten_rehearsal_evidence_is_valid():
    evidence_path = (
        Path(__file__).resolve().parents[1] / "验收记录" / "阶段4_发布演练.json"
    )
    if not evidence_path.exists():
        pytest.skip("尚未运行 scripts/rehearse.py --times 10")
    evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
    assert evidence["rehearsal_times"] >= 10
    assert len(evidence["results"]) >= 10
    assert evidence["pass_criteria"]["all_sessions_stopped_at_confirmation"] is True
    assert evidence["pass_criteria"]["all_sessions_published"] is True
    assert evidence["pass_criteria"]["zero_duplicate_publish"] is True
    assert evidence["pass_criteria"]["duplicate_gate_effective"] is True
    assert evidence["duplicate_publish_events"] == 0
    assert evidence["sandbox_mode"] is True


# --- HTTP 接口 ----------------------------------------------------------


def test_publish_http_endpoints():
    job = _make_job("阶段四接口测试", "用于验证发布相关接口返回结构的正文内容。")
    with TestClient(app) as client:
        status = client.get("/api/publish/status")
        assert status.status_code == 200
        assert "slot" in status.json()

        gate = client.get(f"/api/publish/gate/{job['id']}")
        assert gate.status_code == 200
        assert gate.json()["gate_version"] == content_gate.GATE_VERSION

        experiments = client.get("/api/publish/experiments")
        assert experiments.status_code == 200

        bad = client.post(
            "/api/publish/experiments", json={"posts_per_day": 9, "reason": "非法"}
        )
        assert bad.status_code == 422
        no_reason = client.post(
            "/api/publish/experiments", json={"posts_per_day": 2, "reason": ""}
        )
        assert no_reason.status_code == 422

        report = client.get("/api/publish/report")
        assert report.status_code == 200

        recovery = client.get("/api/publish/recovery")
        assert recovery.status_code == 200

        sessions = client.get("/api/publish/sessions")
        assert sessions.status_code == 200

        missing = client.get("/api/publish/sessions/no-such-session")
        assert missing.status_code == 404
