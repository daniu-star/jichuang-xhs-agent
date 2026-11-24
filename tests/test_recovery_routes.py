"""R4 复盘回收路由层契约（recovery-routes-snippet.md §5 AC 对照）。

服务层状态机由 tests/test_recovery_executor.py 覆盖，这里只锁路由层：
形状（items/summary vs legacy 裸数组）、异常映射（409/404/424/429/503/400）、
skip 的终态保护，以及 content_gate 的账号边界（P2 越权修复）。
"""
from __future__ import annotations

from datetime import datetime, timedelta

import pytest

from app.db import connect, utc_now
from app.services import agent, publishing, recovery_executor
from app.services.recovery_executor import EXECUTOR_ENV

BASE = datetime.fromisoformat("2026-01-01T00:00:00+00:00")
_JOB_ID: int | None = None


def _job_id() -> int:
    global _JOB_ID
    if _JOB_ID is not None:
        return _JOB_ID
    with connect() as conn:
        topic_id = conn.execute(
            """
            INSERT INTO topic_cards
            (title, audience, user_problem, angle, content_function, score,
             evidence_ids, evidence_mode, knowledge_refs, status, created_at)
            VALUES ('选题-回收路由', '测试人群', '测试问题', '测试角度', '教程', 80.0,
                    '[]', 'self_experience_required', '[]', 'candidate', ?)
            """,
            (utc_now(),),
        ).lastrowid
    _JOB_ID = int(agent.create_job(topic_id)["id"])
    return _JOB_ID


def _new_session(session_id: str, *, status: str = "published") -> None:
    now = utc_now()
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO publish_sessions
            (id, content_job_id, status, image_paths, message, content_hash,
             account_id, created_at, updated_at)
            VALUES (?, ?, ?, '[]', '', 'hash', 'default', ?, ?)
            """,
            (session_id, _job_id(), status, now, now),
        )


def _seeded_session(name: str) -> str:
    session_id = f"r4-routes-{name}"
    _new_session(session_id)
    publishing.create_recovery_tasks(session_id)
    return session_id


def _set_task(session_id: str, window_hours: int, **fields) -> None:
    columns = ", ".join(f"{name} = ?" for name in fields)
    with connect() as conn:
        conn.execute(
            f"UPDATE publish_recovery_tasks SET {columns}"
            " WHERE session_id = ? AND window_hours = ?",
            (*fields.values(), session_id, window_hours),
        )


def _purge() -> None:
    with connect() as conn:
        conn.execute("DELETE FROM publish_recovery_tasks WHERE session_id LIKE 'r4-routes-%'")
        conn.execute("DELETE FROM publish_sessions WHERE id LIKE 'r4-routes-%'")


@pytest.fixture(autouse=True)
def _clean_rows():
    _purge()
    yield
    _purge()


@pytest.fixture
def off(monkeypatch):
    monkeypatch.setenv(EXECUTOR_ENV, "off")


@pytest.fixture
def dry_run(monkeypatch):
    monkeypatch.setenv(EXECUTOR_ENV, "dry_run")


@pytest.fixture
def live(monkeypatch):
    monkeypatch.setenv(EXECUTOR_ENV, "live")


def test_list_default_shape_and_legacy_array(client, off):
    # summary 是整张 publish_recovery_tasks 表的计数（publishing.recovery_list 的
    # all_rows 没有 session 过滤），同 worker 里其它用例留下的非终态任务会让绝对值
    # 不等于 3；所以先取基线、再断言"本次播种带来的增量"，避免顺序依赖。
    baseline = client.get("/api/publish/recovery", params={"session_id": "no-such-session"})
    baseline_open = baseline.json()["summary"]["pending"] + baseline.json()["summary"]["overdue"]
    session_id = _seeded_session("list")
    body = client.get("/api/publish/recovery", params={"session_id": session_id}).json()
    assert set(body) == {"items", "summary"}
    assert [item["window_hours"] for item in body["items"]] == [24, 72, 168]
    first = body["items"][0]
    assert {"is_overdue", "overdue_seconds", "overdue_days"} <= set(first)
    assert (
        body["summary"]["pending"] + body["summary"]["overdue"] == baseline_open + 3
    ), body["summary"]

    legacy = client.get(
        "/api/publish/recovery", params={"format": "legacy", "session_id": session_id}
    ).json()
    # legacy 分支也会透传 session_id（app/routes/publish.py 的
    # `if format == "legacy": return publishing.list_recovery_tasks(..., session_id=session_id)`），
    # 这里仍按 session 过滤后断言，是为了不依赖"全库只有这 3 条"。
    assert isinstance(legacy, list)
    scoped = [item for item in legacy if item["session_id"] == session_id]
    assert [item["window_hours"] for item in scoped] == [24, 72, 168]

    bad = client.get("/api/publish/recovery", params={"status": "wat"})
    assert bad.status_code == 400
    assert "status 只支持" in bad.json()["detail"]


def test_attempt_off_is_409_and_does_not_write(client, off):
    session_id = _seeded_session("off")
    before = client.get(
        "/api/publish/recovery", params={"session_id": session_id}
    ).json()["items"][0]
    resp = client.post(f"/api/publish/recovery/{session_id}/24/attempt")
    assert resp.status_code == 409
    body = resp.json()
    assert body["error_type"] == "executor_disabled"
    assert body["next_action"]
    after = client.get(
        "/api/publish/recovery", params={"session_id": session_id}
    ).json()["items"][0]
    assert after["attempts"] == before["attempts"] == 0


def test_attempt_dry_run_is_202_and_unknown_session_is_404(client, dry_run):
    session_id = _seeded_session("dry")
    resp = client.post(f"/api/publish/recovery/{session_id}/24/attempt")
    assert resp.status_code == 202, resp.text
    body = resp.json()
    assert body["attempts"] == 1 and body["executor_mode"] == "dry_run"

    missing = client.post("/api/publish/recovery/no-such-session/24/attempt")
    assert missing.status_code == 404
    assert missing.json()["error_type"] == "not_found"


def test_attempt_live_without_login_is_424(client, live, monkeypatch):
    monkeypatch.setattr(recovery_executor, "_live_login_ready", lambda: False)
    session_id = _seeded_session("login")
    resp = client.post(f"/api/publish/recovery/{session_id}/24/attempt")
    assert resp.status_code == 424
    body = resp.json()
    assert body["error_type"] == "login_required"
    assert "登录" in body["next_action"]


def test_second_attempt_within_rate_limit_is_429(client, dry_run):
    session_id = _seeded_session("rate")
    assert client.post(f"/api/publish/recovery/{session_id}/24/attempt").status_code == 202
    resp = client.post(f"/api/publish/recovery/{session_id}/24/attempt")
    assert resp.status_code == 429
    body = resp.json()
    assert body["error_type"] == "rate_limited"
    assert body["retry_after_seconds"] >= 1


def test_live_fetch_failure_is_503(client, live, monkeypatch):
    monkeypatch.setattr(recovery_executor, "_live_login_ready", lambda: True)
    session_id = _seeded_session("fetch")
    resp = client.post(f"/api/publish/recovery/{session_id}/24/attempt")
    assert resp.status_code == 503
    assert resp.json()["error_type"] == "fetch_unavailable"


def test_skip_is_200_and_done_task_is_409(client, off):
    session_id = _seeded_session("skip")
    ok = client.post(
        f"/api/publish/recovery/{session_id}/24/skip",
        json={"reason": "manual_skip", "note": "人工放弃"},
    )
    assert ok.status_code == 200
    assert ok.json()["status"] == "skipped"

    _set_task(session_id, 72, status="done")
    conflict = client.post(
        f"/api/publish/recovery/{session_id}/72/skip", json={"reason": "duplicate"}
    )
    assert conflict.status_code == 409
    assert conflict.json()["error_type"] == "terminal_state"

    bad_reason = client.post(
        f"/api/publish/recovery/{session_id}/168/skip", json={"reason": "wat"}
    )
    assert bad_reason.status_code == 400
    assert bad_reason.json()["error_type"] == "invalid_request"


def test_ops_recovery_scan_is_idempotent(client, off):
    session_id = _seeded_session("scan")
    _set_task(session_id, 24, status="pending", due_at=BASE.isoformat(),
              next_due_at=(BASE - timedelta(hours=1)).isoformat())
    first = client.post("/api/ops/recovery/scan")
    assert first.status_code == 200
    second = client.post("/api/ops/recovery/scan")
    assert second.status_code == 200
    assert second.json()["overdue"] == 0


def test_gate_does_not_leak_other_accounts_job(client, off):
    """P2：A 账号传 B 账号的 account_id 必须拿不到任务信息（404 而不是 200）。"""
    job_id = _job_id()
    allowed = client.get(f"/api/publish/gate/{job_id}", params={"account_id": "default"})
    assert allowed.status_code == 200, allowed.text

    leaked = client.get(
        f"/api/publish/gate/{job_id}", params={"account_id": "someone-else"}
    )
    assert leaked.status_code == 404, leaked.text
    assert "任务不存在" in leaked.json()["detail"]