"""R3 发布运行时恢复：全局单活跃闸门可恢复 + 结果核对有界轮询。

对应 R1/R2 审计的两条结论（本文件是它们的回归测试）：

1. 【P0】`app/services/publisher.py` 的「全局单活跃发布会话」闸门以前只查库，
   且先写库后拉进程、没有回收机制：worker 崩溃 / 服务重启 / Popen 失败之后，
   `publish_sessions` 里残留一条 ACTIVE 行，之后所有发布永久 409，用户只能手工
   改库。现在 `recover_stale_sessions()` 按「pid 存活 + 心跳 + 时间戳」判定残留，
   `prepare_publish()` 开头先自愈（不用重启服务）；Popen 失败时把会话置 failed。
   本文件验证：崩溃残留恢复后可再次 prepare、prepare 失败不卡后续发布、并发下
   全局单活跃仍是数据库层原子不变量。
2. 【P1】`app/publish_worker.py` 的结果核对以前是「_pause 后只做一次
   first_visible」：沙盒把等待压到 250ms，DOM 还没渲染出成功文案就判
   `result_unknown`。现在改成有界轮询 `wait_publish_result()`，超时才 unknown；
   未识别结果绝不自动重试（result_unknown 语义不变）。
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import threading
import time
import uuid
from typing import Any

import pytest

from app import proc
from app.config import settings
from app.db import connect, utc_now
from app.services import publishing, publisher
from app.services import content_gate

SESSION_PREFIX = "r3-recovery-"
_OWNED_SESSIONS: set[str] = set()
_OWNED_IDS_LOCK = threading.Lock()


# --- 夹具 -----------------------------------------------------------------


def _session_ids() -> set[str]:
    with connect() as conn:
        return {str(row[0]) for row in conn.execute("SELECT id FROM publish_sessions")}


def _remember(session_id: str) -> str:
    with _OWNED_IDS_LOCK:
        _OWNED_SESSIONS.add(session_id)
    return session_id


@pytest.fixture(autouse=True)
def _purge_owned_sessions():
    """只清本文件造出来的会话行/目录/进程句柄，避免污染同批其它发布用例。"""
    yield
    with _OWNED_IDS_LOCK:
        owned = set(_OWNED_SESSIONS)
        _OWNED_SESSIONS.clear()
    for session_id in owned:
        publisher._ACTIVE_WORKERS.pop(session_id, None)
        with connect() as conn:
            conn.execute("DELETE FROM publish_sessions WHERE id = ?", (session_id,))
        shutil.rmtree(settings.publish_sessions_dir / session_id, ignore_errors=True)


def _make_job(title: str, body: str) -> dict[str, Any]:
    """建一个能通过闸门的普通内容任务（不依赖真实账号）。"""
    from app.services import agent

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
        job["id"],
        {
            "selected_title": title,
            "body": body,
            "status": "approved",
            "publish_mode": "text_image",
        },
    )


def _insert_session(
    session_id: str,
    *,
    content_job_id: int,
    status: str,
    updated_at: str | None = None,
) -> None:
    now = updated_at or utc_now()
    _remember(session_id)
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO publish_sessions
            (id, content_job_id, status, image_paths, message, created_at, updated_at,
             content_hash, asset_manifest_json, publish_form)
            VALUES (?, ?, ?, '[]', '', ?, ?, 'test-hash', '[]', 'text_image')
            """,
            (session_id, content_job_id, status, now, now),
        )


def _session_dir(session_id: str):
    path = settings.publish_sessions_dir / session_id
    path.mkdir(parents=True, exist_ok=True)
    return path


def _write_payload(session_id: str, *, parent_pid: int, parent_token: str = "") -> None:
    path = _session_dir(session_id) / "payload.json"
    path.write_text(
        json.dumps(
            {
                "session_id": session_id,
                "task_id": session_id,
                "parent_pid": parent_pid,
                "parent_token": parent_token,
            }
        ),
        encoding="utf-8",
    )


def _row(session_id: str) -> dict[str, Any] | None:
    from app.db import row_dict

    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM publish_sessions WHERE id = ?", (session_id,)
        ).fetchone()
    return row_dict(row) if row else None


def _active_rows() -> list[dict[str, Any]]:
    from app.db import row_dict

    placeholders = ",".join("?" for _ in content_gate.ACTIVE_SESSION_STATUSES)
    with connect() as conn:
        rows = conn.execute(
            f"SELECT id, status FROM publish_sessions WHERE status IN ({placeholders})",
            content_gate.ACTIVE_SESSION_STATUSES,
        ).fetchall()
    return [row_dict(row) for row in rows]


# --- prepare_publish 的隔离替身 -------------------------------------------


class _FakeProcess:
    """代替 subprocess.Popen 的 worker 句柄；poll() 为 None 视为仍在运行。"""

    pid = 424242

    def poll(self):  # noqa: D401 - 与 Popen 接口一致
        return None

    def wait(self, timeout: float | None = None):
        return 0


def _healthy_health() -> dict[str, Any]:
    return {
        "playwright_installed": True,
        "cookie_configured": True,
        "creator_cookie_ready": True,
        "publish_enabled": True,
        "headless": True,
        "channel": "chromium",
        "safety": "test",
        "sandbox": True,
    }


def _fake_gate(job: dict[str, Any]) -> dict[str, Any]:
    return {
        "can_publish": True,
        "blocking": [],
        "content_hash": "test-content-hash",
        "version_id": None,
        "experiment": None,
        "publish_mode": "text_image",
        "assets": {"manifest": []},
        "job": job,
    }


def _stub_prepare_dependencies(monkeypatch: pytest.MonkeyPatch, job: dict[str, Any]) -> None:
    """把 prepare_publish 的浏览器/闸门依赖替换成确定性的测试替身。"""
    monkeypatch.setattr(publisher, "publisher_health", _healthy_health)
    monkeypatch.setattr(publisher, "get_job", lambda content_job_id: job)
    monkeypatch.setattr(publisher, "list_assets", lambda content_job_id: [])
    monkeypatch.setattr(content_gate, "evaluate", lambda *a, **k: _fake_gate(job))
    monkeypatch.setattr(content_gate, "record_gate_result", lambda gate: None)


# --- 任务1：全局单活跃闸门恢复 -------------------------------------------


def test_crashed_active_session_is_recovered_and_prepare_succeeds(monkeypatch):
    """崩溃残留一条 running 行：prepare 先自愈，之后能正常建会话（免重启）。"""
    job = _make_job("恢复-崩溃残留", "正文")
    session_id = _remember(f"{SESSION_PREFIX}{uuid.uuid4().hex}")
    _write_payload(session_id, parent_pid=999_999, parent_token="dead-owner")
    _insert_session(session_id, content_job_id=job["id"], status="filling")

    report = publisher.recover_stale_sessions(reason="test")
    assert report["checked"] >= 1
    recovered = {item["session_id"]: item for item in report["recovered"]}
    assert session_id in recovered
    assert recovered[session_id]["reason"] == "owner_process_gone"
    row = _row(session_id)
    assert row is not None
    assert row["status"] == "failed"
    assert row["error_stage"] == "recovery"
    assert row["failure_code"] == "stale_session"
    # 恢复后闸门空出来：再建一条活跃会话必须成功
    assert publisher._insert_active_session(
        session_id=_remember(f"{SESSION_PREFIX}{uuid.uuid4().hex}"),
        content_job_id=job["id"],
        image_paths="[]",
        message="正在启动专用发布浏览器",
        content_hash="test-content-hash",
        version_id=None,
        experiment_id=None,
        asset_manifest_json="[]",
        publish_form="text_image",
    )


def test_prepare_self_heals_stale_session_without_restart(monkeypatch):
    """prepare 自身会先调用恢复：残留行不必等服务重启就能被清掉。"""
    job = _make_job("恢复-自愈", "正文")
    session_id = _remember(f"{SESSION_PREFIX}{uuid.uuid4().hex}")
    _write_payload(session_id, parent_pid=999_998, parent_token="dead-owner")
    _insert_session(session_id, content_job_id=job["id"], status="opening_creator")

    _stub_prepare_dependencies(monkeypatch, job)
    monkeypatch.setattr(publisher.subprocess, "Popen", lambda *a, **k: _FakeProcess())

    session = publisher.prepare_publish(job["id"], mode="dry_run", allow_unbound=True)
    _remember(str(session["id"]))
    assert session["status"] == "starting"
    assert _row(session_id)["status"] == "failed"


def test_prepare_failure_marks_session_failed_and_does_not_block_next(monkeypatch):
    """Popen 失败：会话行必须立刻置 failed（写清 error_stage/failure_code），
    否则全局闸门被永久占住；随后再 prepare 必须能成功。"""
    job = _make_job("恢复-启动失败", "正文")
    _stub_prepare_dependencies(monkeypatch, job)

    def _boom(*args, **kwargs):
        raise OSError("worker 启动失败（模拟）")

    monkeypatch.setattr(publisher.subprocess, "Popen", _boom)
    with pytest.raises(OSError, match="worker 启动失败"):
        publisher.prepare_publish(job["id"], mode="dry_run", allow_unbound=True)

    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM publish_sessions WHERE content_job_id = ?", (job["id"],)
        ).fetchall()
    assert len(rows) == 1
    from app.db import row_dict

    failed = row_dict(rows[0])
    _remember(str(failed["id"]))
    assert failed["status"] == "failed"
    assert failed["error_stage"] == "startup"
    assert failed["failure_code"] == "worker_spawn_failed"
    assert "启动失败" in failed["message"]
    # 失败会话的目录已清理，且闸门可再次使用
    assert not (settings.publish_sessions_dir / failed["id"]).exists()

    monkeypatch.setattr(publisher.subprocess, "Popen", lambda *a, **k: _FakeProcess())
    session = publisher.prepare_publish(job["id"], mode="dry_run", allow_unbound=True)
    _remember(str(session["id"]))
    assert session["status"] == "starting"
    assert len(_active_rows()) == 1


def test_fail_session_public_helper_releases_gate():
    """publishing.prepare() 失败路径可一行调用 fail_session() 释放闸门（幂等）。"""
    job = _make_job("恢复-fail_session", "正文")
    session_id = _remember(f"{SESSION_PREFIX}{uuid.uuid4().hex}")
    _insert_session(session_id, content_job_id=job["id"], status="filling")

    assert publisher.fail_session(
        session_id,
        "准备阶段失败（模拟）",
        stage="prepare",
        failure_code="prepare_failed",
    )
    row = _row(session_id)
    assert row["status"] == "failed"
    assert row["error_stage"] == "prepare"
    assert row["failure_code"] == "prepare_failed"
    # 幂等：已经是终态的会话不再重复写
    assert publisher.fail_session(session_id, "第二次") is False


def test_recovery_keeps_unknown_semantics_after_publish():
    """库状态 publishing 的残留会话只能落 result_unknown：结果未知绝不自动重试。"""
    job = _make_job("恢复-publishing", "正文")
    session_id = _remember(f"{SESSION_PREFIX}{uuid.uuid4().hex}")
    _write_payload(session_id, parent_pid=999_997, parent_token="dead-owner")
    _insert_session(session_id, content_job_id=job["id"], status="publishing")

    publisher.recover_stale_sessions(reason="test")
    row = _row(session_id)
    assert row["status"] == "result_unknown"
    assert row["failure_code"] == "worker_lost_after_publish"
    assert "不会自动重试" in row["message"]


def test_recovery_cancels_ready_for_confirmation_session():
    """等待人工确认的残留会话没有提交发布，恢复时安全取消。"""
    job = _make_job("恢复-待确认", "正文")
    session_id = _remember(f"{SESSION_PREFIX}{uuid.uuid4().hex}")
    _write_payload(session_id, parent_pid=999_996, parent_token="dead-owner")
    _insert_session(
        session_id, content_job_id=job["id"], status="ready_for_confirmation"
    )

    publisher.recover_stale_sessions(reason="test")
    assert _row(session_id)["status"] == "cancelled"


def test_owner_process_alive_elsewhere_is_not_recovered():
    """属主是另一个存活进程（双实例）时不得判 stale，防止两个服务互相收尾。"""
    job = _make_job("恢复-双活", "正文")
    child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
    try:
        token = proc.start_token(child.pid) or ""
        session_id = _remember(f"{SESSION_PREFIX}{uuid.uuid4().hex}")
        _write_payload(session_id, parent_pid=child.pid, parent_token=token)
        _insert_session(session_id, content_job_id=job["id"], status="filling")

        report = publisher.recover_stale_sessions(reason="test")
        assert session_id not in {item["session_id"] for item in report["recovered"]}
        assert any(
            item["session_id"] == session_id
            and item["reason"] == "owner_process_alive_elsewhere"
            for item in report["live"]
        )
        assert _row(session_id)["status"] == "filling"
    finally:
        child.terminate()
        try:
            child.wait(timeout=5)
        except subprocess.TimeoutExpired:  # pragma: no cover - 极端慢机器兜底
            child.kill()


def test_fresh_worker_heartbeat_is_not_recovered():
    """worker 心跳（pid+token 存活）说明会话只是慢，不能误判为残留。"""
    job = _make_job("恢复-心跳", "正文")
    session_id = _remember(f"{SESSION_PREFIX}{uuid.uuid4().hex}")
    session_dir = _session_dir(session_id)
    (session_dir / "heartbeat.json").write_text(
        json.dumps(
            {
                "pid": os.getpid(),
                "token": proc.start_token(os.getpid()) or "",
                "at": utc_now(),
                "stage": "ready_for_confirmation",
            }
        ),
        encoding="utf-8",
    )
    _insert_session(session_id, content_job_id=job["id"], status="filling")

    report = publisher.recover_stale_sessions(reason="test")
    assert any(
        item["session_id"] == session_id
        and item["reason"] == "worker_heartbeat_pid_alive"
        for item in report["live"]
    ), report
    assert _row(session_id)["status"] == "filling"


def test_conditional_insert_keeps_single_active_globally():
    """并发 prepare：数据库层条件插入只允许一个活跃会话，绝不依赖先查后插。"""
    job = _make_job("恢复-并发", "正文")
    barrier = threading.Barrier(2)
    results: list[bool] = []
    errors: list[BaseException] = []
    lock = threading.Lock()

    def _attempt() -> None:
        session_id = _remember(f"{SESSION_PREFIX}{uuid.uuid4().hex}")
        try:
            barrier.wait(timeout=5)
            ok = publisher._insert_active_session(
                session_id=session_id,
                content_job_id=job["id"],
                image_paths="[]",
                message="正在启动专用发布浏览器",
                content_hash="test-content-hash",
                version_id=None,
                experiment_id=None,
                asset_manifest_json="[]",
                publish_form="text_image",
            )
        except BaseException as exc:  # noqa: BLE001 - 收集后统一断言
            with lock:
                errors.append(exc)
            return
        with lock:
            results.append(ok)

    threads = [threading.Thread(target=_attempt) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=30)

    assert not errors, errors
    assert sorted(results) == [False, True]
    assert len(_active_rows()) == 1


def test_worker_heartbeat_file_contains_liveness_fields(tmp_path):
    """worker 心跳必须带 pid/token/at 字段，恢复逻辑才有可审计的存活证据。"""
    from app import publish_worker

    publish_worker._write_heartbeat(tmp_path, "unit-test")
    payload = json.loads((tmp_path / "heartbeat.json").read_text(encoding="utf-8"))
    assert payload["pid"] == os.getpid()
    assert payload["token"] == (proc.start_token(os.getpid()) or "")
    assert payload["at"]
    assert payload["stage"] == "unit-test"


# --- 任务2：结果核对有界轮询 ---------------------------------------------


class _SlowLocator:
    """前 fail_rounds 次 count() 返回 0，之后返回 1，模拟 DOM 慢渲染。"""

    def __init__(self, fail_rounds: int) -> None:
        self.fail_rounds = fail_rounds
        self.calls = 0

    def count(self) -> int:
        self.calls += 1
        return 0 if self.calls <= self.fail_rounds else 1

    @property
    def first(self):
        return self

    def is_visible(self) -> bool:
        return True


class _ResultPage:
    def __init__(self, locator: _SlowLocator) -> None:
        self.locator = locator

    def get_by_text(self, text: str, exact: bool = False):
        return self.locator


def test_slow_rendering_page_eventually_counts_as_success():
    """慢渲染页面：有界轮询必须等到成功文案，而不是一次性观测误判 unknown。"""
    from app import publish_worker

    locator = _SlowLocator(fail_rounds=3)
    page = _ResultPage(locator)
    result = publish_worker.wait_publish_result(page, timeout_ms=2000)
    assert result is not None
    # 一次性观测只会调用 1 次 count；这里必须至少两轮（每轮两个定位器）
    assert locator.calls > 1


def test_real_unknown_stays_unknown():
    """始终没有成功文案：有界轮询超时返回 None（调用方写 result_unknown，不重试）。"""
    from app import publish_worker

    locator = _SlowLocator(fail_rounds=10**9)
    page = _ResultPage(locator)
    started = time.time()
    result = publish_worker.wait_publish_result(page, timeout_ms=300)
    elapsed = time.time() - started
    assert result is None
    assert elapsed >= 0.25
    assert locator.calls > 1
