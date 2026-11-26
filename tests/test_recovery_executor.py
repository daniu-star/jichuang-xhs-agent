"""R4 复盘回收执行器回归（recovery-spec.md AC-1..AC-14）。

覆盖三层：
1. 状态机与派生字段：pending/overdue/done/skipped、逾期只派生不落冗余列；
2. 执行器诚实语义：off 不写、dry_run 不伪造指标、live 无登录态 fail-closed、
   失败退避 1h/6h/24h、第 4 次才 skipped(retry_exhausted)；
3. 迁移 v28：空库补 4 列；v27 老表升级后数据不丢、next_due_at/resolved_by 回填正确。
"""
from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta

import pytest

from app import db
from app.db import connect, utc_now
from app.services import ops, publishing, recovery_executor
from app.services.publishing import RecoveryStateError
from app.services.recovery_executor import (
    EXECUTOR_ENV,
    ExecutorDisabled,
    LoginRequired,
    RateLimited,
    RecoveryNotFound,
    RecoveryRequestError,
    TerminalState,
)

pytestmark = pytest.mark.usefixtures("clean_publish_state")

SESSION_PREFIX = "r4-recovery-"
BASE = "2026-01-01T00:00:00+00:00"
BASE_MOMENT = datetime.fromisoformat(BASE)
_JOB_ID: int | None = None
_SESSION_IDS: list[str] = []


def _moment(value: str) -> datetime:
    return datetime.fromisoformat(value)


def _job_id() -> int:
    """建一个真实内容任务（publish_sessions.content_job_id 有外键约束）。"""
    global _JOB_ID
    if _JOB_ID is not None:
        return _JOB_ID
    from app.services import agent

    with connect() as conn:
        topic_id = conn.execute(
            """
            INSERT INTO topic_cards
            (title, audience, user_problem, angle, content_function, score,
             evidence_ids, evidence_mode, knowledge_refs, status, created_at)
            VALUES ('选题-复盘执行器', '测试人群', '测试问题', '测试角度', '教程', 80.0,
                    '[]', 'self_experience_required', '[]', 'candidate', ?)
            """,
            (utc_now(),),
        ).lastrowid
    job = agent.create_job(topic_id)
    _JOB_ID = int(job["id"])
    return _JOB_ID


def _new_session(
    session_id: str,
    *,
    updated_at: str | None = None,
    status: str = "published",
    account_id: str = "default",
) -> None:
    now = utc_now()
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO publish_sessions
            (id, content_job_id, status, image_paths, message, content_hash,
             account_id, created_at, updated_at)
            VALUES (?, ?, ?, '[]', '', 'hash', ?, ?, ?)
            """,
            (session_id, _job_id(), status, account_id, now, updated_at or now),
        )
    _SESSION_IDS.append(session_id)


def _seeded_session(name: str) -> str:
    session_id = SESSION_PREFIX + name
    _new_session(session_id, updated_at=BASE)
    publishing.create_recovery_tasks(session_id)
    return session_id


def _row(session_id: str, window_hours: int) -> dict:
    row = publishing.get_recovery_task(session_id, window_hours)
    assert row is not None
    return row


def _set_task(session_id: str, window_hours: int, **fields) -> None:
    columns = ", ".join(f"{name} = ?" for name in fields)
    with connect() as conn:
        conn.execute(
            f"UPDATE publish_recovery_tasks SET {columns}"
            " WHERE session_id = ? AND window_hours = ?",
            (*fields.values(), session_id, window_hours),
        )


def _outcome_count(session_id: str) -> int:
    with connect() as conn:
        return int(
            conn.execute(
                "SELECT COUNT(*) FROM publish_outcomes WHERE publish_session_id = ?",
                (session_id,),
            ).fetchone()[0]
        )


@pytest.fixture(autouse=True)
def _purge_recovery_rows():
    yield
    with connect() as conn:
        for session_id in list(_SESSION_IDS):
            conn.execute(
                "DELETE FROM publish_outcomes WHERE publish_session_id = ?",
                (session_id,),
            )
            conn.execute(
                "DELETE FROM publish_recovery_tasks WHERE session_id = ?",
                (session_id,),
            )
            conn.execute(
                "DELETE FROM publish_sessions WHERE id = ?", (session_id,)
            )
    _SESSION_IDS.clear()


# --- AC-1：建任务 ----------------------------------------------------------


def test_create_recovery_tasks_seeds_pending_with_next_due():
    session_id = SESSION_PREFIX + "seed"
    _new_session(session_id, updated_at=BASE)

    created = publishing.create_recovery_tasks(session_id)
    assert created["created_count"] == 3
    assert {item["window_hours"] for item in created["tasks"]} == {24, 72, 168}
    assert [item["window_hours"] for item in created["windows"]] == [24, 72, 168]

    for window, hours in ((24, 24), (72, 72), (168, 168)):
        row = _row(session_id, window)
        assert row["status"] == "pending"
        assert row["attempts"] == 0
        assert row["last_error"] == ""
        assert row["last_attempt_at"] == ""
        assert row["next_due_at"] == row["due_at"]
        assert _moment(row["due_at"]) == BASE_MOMENT + timedelta(hours=hours)

    # 重复建任务幂等
    again = publishing.create_recovery_tasks(session_id)
    assert again["created_count"] == 0
    assert len(again["tasks"]) == 3


# --- AC-2：到期扫描 --------------------------------------------------------


def test_scan_moves_only_due_pending_to_overdue_and_is_idempotent():
    session_id = _seeded_session("scan")
    now = BASE_MOMENT + timedelta(hours=25)

    result = publishing.scan_due_recovery(now=now)
    assert result["checked"] == 3
    assert result["overdue"] == 1
    assert result["ids"] == [f"{session_id}:24"]

    assert _row(session_id, 24)["status"] == "overdue"
    assert _row(session_id, 72)["status"] == "pending"
    assert _row(session_id, 168)["status"] == "pending"

    second = publishing.scan_due_recovery(now=now)
    assert second["checked"] == 2
    assert second["overdue"] == 0
    assert second["ids"] == []

    later = publishing.scan_due_recovery(now=BASE_MOMENT + timedelta(hours=73))
    assert later["ids"] == [f"{session_id}:72"]


# --- AC-3：逾期派生字段 ----------------------------------------------------


def test_recovery_list_derives_overdue_fields_and_rejects_bad_status():
    session_id = _seeded_session("derive")
    now = BASE_MOMENT + timedelta(hours=25)
    publishing.scan_due_recovery(now=now)

    data = publishing.recovery_list(status="overdue", now=now)
    items = [item for item in data["items"] if item["session_id"] == session_id]
    assert len(items) == 1
    item = items[0]
    assert item["is_overdue"] is True
    assert item["overdue_seconds"] == 3600
    assert item["overdue_days"] == 0
    assert item["reminder_level"] == "info"
    assert item["session_status"] == "published"
    assert item["account_id"] == "default"

    summary = data["summary"]
    assert summary["pending"] == 2
    assert summary["overdue"] == 1
    assert summary["done"] == 0
    assert summary["skipped"] == 0

    with pytest.raises(ValueError) as excinfo:
        publishing.recovery_list(status="failed")
    assert "pending/overdue/done/skipped" in str(excinfo.value)


# --- AC-4：执行器关闭 ------------------------------------------------------


def test_executor_off_writes_nothing(monkeypatch):
    monkeypatch.setenv(EXECUTOR_ENV, "off")
    session_id = _seeded_session("off")

    with pytest.raises(ExecutorDisabled) as excinfo:
        recovery_executor.attempt_recovery(session_id, 24)
    assert excinfo.value.http_status == 409

    row = _row(session_id, 24)
    assert row["attempts"] == 0
    assert row["last_attempt_at"] == ""
    assert row["status"] == "pending"


# --- AC-5：dry_run 计数但不伪造指标 ---------------------------------------


def test_dry_run_counts_attempt_without_fake_metrics(monkeypatch):
    monkeypatch.setenv(EXECUTOR_ENV, "dry_run")
    session_id = _seeded_session("dry")
    now = BASE_MOMENT + timedelta(hours=25)

    result = recovery_executor.attempt_recovery(session_id, 24, now=now)
    assert result["executor_mode"] == "dry_run"
    assert result["status"] == "overdue"
    assert result["attempts"] == 1
    assert result["last_attempt_at"] == now.isoformat()
    assert result["last_error"] == ""
    assert result["next_due_at"] == (now + timedelta(hours=1)).isoformat()

    row = _row(session_id, 24)
    assert row["attempts"] == 1
    assert row["status"] == "overdue"
    assert row["last_error"] == ""
    assert _outcome_count(session_id) == 0


# --- AC-6：无登录态 fail-closed -------------------------------------------


def test_live_without_login_fails_closed(monkeypatch):
    monkeypatch.setenv(EXECUTOR_ENV, "live")
    monkeypatch.setattr(recovery_executor, "_live_login_ready", lambda: False)
    session_id = _seeded_session("login")
    now = BASE_MOMENT + timedelta(hours=25)

    with pytest.raises(LoginRequired) as excinfo:
        recovery_executor.attempt_recovery(session_id, 24, now=now)
    assert "未检测到可用的创作者登录态" in str(excinfo.value)
    assert excinfo.value.http_status == 424

    row = _row(session_id, 24)
    assert row["attempts"] == 1
    assert row["status"] == "overdue"
    assert row["last_error"]
    assert row["next_due_at"] == (now + timedelta(hours=1)).isoformat()
    assert _outcome_count(session_id) == 0


# --- AC-7：重试耗尽 --------------------------------------------------------


def test_retry_exhausted_after_four_failures(monkeypatch):
    monkeypatch.setenv(EXECUTOR_ENV, "live")
    monkeypatch.setattr(recovery_executor, "_live_login_ready", lambda: False)
    session_id = _seeded_session("exhaust")
    _set_task(session_id, 24, attempts=3, status="overdue")
    now = BASE_MOMENT + timedelta(hours=25)

    result = recovery_executor.attempt_recovery(session_id, 24, now=now)
    assert result["status"] == "skipped"
    assert result["skipped_reason"] == "retry_exhausted"
    assert result["attempts"] == 4
    assert result["next_due_at"] == ""

    row = _row(session_id, 24)
    assert row["status"] == "skipped"
    assert row["skipped_reason"] == "retry_exhausted"
    assert row["next_due_at"] == ""
    assert row["attempts"] == 4
    assert _outcome_count(session_id) == 0


# --- AC-8：人工回填不改 attempts ------------------------------------------


def test_manual_record_outcome_marks_done_without_incrementing_attempts():
    session_id = _seeded_session("manual")

    outcome = publishing.record_outcome(
        session_id,
        24,
        {"likes": 3, "views": None},
        metrics_source="manual",
        source_tier="C",
    )
    assert outcome["counts"]["likes"] == 3

    row = _row(session_id, 24)
    assert row["status"] == "done"
    assert row["resolved_by"] == "manual"
    assert row["next_due_at"] == ""
    assert row["attempts"] == 0

    # skipped 的人工数据也能救回 done
    _set_task(session_id, 72, status="skipped", skipped_reason="no_data", next_due_at="")
    publishing.record_outcome(session_id, 72, {"likes": 1})
    rescued = _row(session_id, 72)
    assert rescued["status"] == "done"
    assert rescued["resolved_by"] == "manual"
    assert rescued["attempts"] == 0


# --- AC-9：人工跳过 --------------------------------------------------------


def test_skip_recovery_and_terminal_rules():
    session_id = _seeded_session("skip")
    now = BASE_MOMENT + timedelta(hours=25)

    skipped = publishing.skip_recovery(
        session_id, 168, "duplicate", note="同一篇内容已由 24h 窗口覆盖"
    )
    assert skipped["status"] == "skipped"
    assert skipped["skipped_reason"] == "duplicate"
    assert skipped["next_due_at"] == ""
    assert _row(session_id, 168)["status"] == "skipped"

    with pytest.raises(ValueError):
        publishing.skip_recovery(session_id, 168, "not_a_reason")
    with pytest.raises(ValueError):
        publishing.skip_recovery(session_id, 12, "no_data")
    with pytest.raises(ValueError):
        publishing.skip_recovery(SESSION_PREFIX + "missing", 24, "no_data")

    publishing.record_outcome(session_id, 24, {"likes": 1}, resolved_by="manual")
    with pytest.raises(RecoveryStateError) as excinfo:
        publishing.skip_recovery(session_id, 24, "manual_skip", now=now)
    assert excinfo.value.http_status == 409


def test_attempt_rejects_terminal_and_missing_tasks(monkeypatch):
    monkeypatch.setenv(EXECUTOR_ENV, "dry_run")
    session_id = _seeded_session("terminal")
    publishing.record_outcome(session_id, 24, {"likes": 1})

    with pytest.raises(TerminalState):
        recovery_executor.attempt_recovery(session_id, 24)
    with pytest.raises(RecoveryNotFound):
        recovery_executor.attempt_recovery(SESSION_PREFIX + "missing", 24)
    with pytest.raises(RecoveryRequestError):
        recovery_executor.attempt_recovery(session_id, 12)


# --- AC-10：summary --------------------------------------------------------


def test_recovery_summary_counts_states_and_critical_overdue():
    session_id = _seeded_session("summary")
    now = BASE_MOMENT + timedelta(days=10)
    publishing.scan_due_recovery(now=now)

    data = publishing.recovery_list(now=now)
    summary = data["summary"]
    assert summary["pending"] == 0
    assert summary["overdue"] == 3
    assert summary["done"] == 0
    assert summary["skipped"] == 0
    # 168h 窗口在 10 天时也逾期 3 天，critical 判定为 >3 天 → 两个 critical
    assert summary["critical_overdue"] == 2
    assert summary["oldest_overdue_days"] == 9

    publishing.skip_recovery(session_id, 24, "manual_skip", now=now)
    after = publishing.recovery_list(now=now)["summary"]
    assert after["skipped"] == 1
    assert after["overdue"] == 2


# --- AC-11：运维可见 -------------------------------------------------------


def test_ops_checkpoint_reports_recovery_overdue():
    session_id = _seeded_session("ops")
    now = BASE_MOMENT + timedelta(hours=25)
    publishing.scan_due_recovery(now=now)

    items = ops.checkpoints()
    recover = next(item for item in items if item["key"] == "recover")
    assert recover["due_recovery"] >= 1
    assert recover["overdue_recovery"] >= 1
    assert recover["status"] == "attention"
    assert "逾期" in recover["detail"]


# --- AC-14：限流与注入 now -------------------------------------------------


def test_attempt_is_rate_limited_within_60_seconds(monkeypatch):
    monkeypatch.setenv(EXECUTOR_ENV, "dry_run")
    session_id = _seeded_session("rate")
    now = BASE_MOMENT + timedelta(hours=25)
    recovery_executor.attempt_recovery(session_id, 24, now=now)

    with pytest.raises(RateLimited) as excinfo:
        recovery_executor.attempt_recovery(
            session_id, 24, now=now + timedelta(seconds=10)
        )
    assert excinfo.value.http_status == 429
    assert 1 <= int(excinfo.value.retry_after_seconds or 0) <= 60
    assert _row(session_id, 24)["attempts"] == 1


def test_live_success_with_injected_fetcher_marks_executor_done(monkeypatch):
    monkeypatch.setenv(EXECUTOR_ENV, "live")
    monkeypatch.setattr(recovery_executor, "_live_login_ready", lambda: True)
    session_id = _seeded_session("success")
    now = BASE_MOMENT + timedelta(hours=25)

    result = recovery_executor.attempt_recovery(
        session_id,
        24,
        now=now,
        fetcher=lambda session, window: {"likes": 4, "views": None},
    )
    assert result["status"] == "done"
    assert result["resolved_by"] == "executor"
    assert result["attempts"] == 1
    assert result["executor_mode"] == "live"

    row = _row(session_id, 24)
    assert row["status"] == "done"
    assert row["resolved_by"] == "executor"
    assert row["next_due_at"] == ""
    assert row["attempts"] == 1
    with connect() as conn:
        outcome = conn.execute(
            "SELECT metrics_source, source_tier FROM publish_outcomes"
            " WHERE publish_session_id = ? AND window_hours = 24",
            (session_id,),
        ).fetchone()
    assert outcome["metrics_source"] == "executor"
    assert outcome["source_tier"] == "A"


# --- AC-12：迁移 v28 -------------------------------------------------------


def test_schema_v28_has_recovery_executor_columns():
    version = db.schema_version()
    # R13 升到 v29（删除 content_assets.has_ai_label），这里保留「当前版本等于代码目标
    # 版本」的断言强度，只同步字面量。
    assert version["current"] == db.SCHEMA_VERSION == 29
    assert (28, "v4_recovery_executor") in db.MIGRATIONS
    assert db._MIGRATION_HANDLERS[28] is db._migration_v4_recovery_executor
    with connect() as conn:
        columns = {
            row["name"]
            for row in conn.execute("PRAGMA table_info(publish_recovery_tasks)")
        }
    assert {
        "last_attempt_at",
        "next_due_at",
        "skipped_reason",
        "resolved_by",
    } <= columns


def test_v27_recovery_table_migrates_without_losing_rows(tmp_path):
    legacy = tmp_path / "legacy-v27.db"
    conn = sqlite3.connect(legacy)
    conn.execute(
        """
        CREATE TABLE publish_recovery_tasks (
            session_id TEXT NOT NULL,
            window_hours INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            due_at TEXT NOT NULL,
            attempts INTEGER NOT NULL DEFAULT 0,
            last_error TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            PRIMARY KEY (session_id, window_hours)
        )
        """
    )
    rows = [
        ("legacy-pending", 24, "pending", "2026-01-02T00:00:00+00:00", 0, ""),
        ("legacy-overdue", 72, "overdue", "2025-12-01T00:00:00+00:00", 2, "超时"),
        ("legacy-done", 24, "done", "2025-12-20T00:00:00+00:00", 1, ""),
    ]
    for session_id, window, status, due_at, attempts, last_error in rows:
        conn.execute(
            "INSERT INTO publish_recovery_tasks"
            " (session_id, window_hours, status, due_at, attempts, last_error,"
            "  created_at, updated_at)"
            " VALUES (?, ?, ?, ?, ?, ?, '2025-11-01T00:00:00+00:00',"
            " '2025-11-01T00:00:00+00:00')",
            (session_id, window, status, due_at, attempts, last_error),
        )
    conn.commit()
    conn.close()

    with connect(legacy) as migration_conn:
        db._migration_v4_recovery_executor(migration_conn)
    # 幂等：重复执行无副作用、不报错
    with connect(legacy) as migration_conn:
        db._migration_v4_recovery_executor(migration_conn)

    with connect(legacy) as check_conn:
        columns = {
            row["name"]
            for row in check_conn.execute("PRAGMA table_info(publish_recovery_tasks)")
        }
        assert {
            "last_attempt_at",
            "next_due_at",
            "skipped_reason",
            "resolved_by",
        } <= columns
        pending = check_conn.execute(
            "SELECT * FROM publish_recovery_tasks"
            " WHERE session_id = 'legacy-pending' AND window_hours = 24"
        ).fetchone()
        overdue = check_conn.execute(
            "SELECT * FROM publish_recovery_tasks"
            " WHERE session_id = 'legacy-overdue' AND window_hours = 72"
        ).fetchone()
        done = check_conn.execute(
            "SELECT * FROM publish_recovery_tasks"
            " WHERE session_id = 'legacy-done' AND window_hours = 24"
        ).fetchone()

    assert pending["attempts"] == 0
    assert pending["due_at"] == "2026-01-02T00:00:00+00:00"
    assert pending["next_due_at"] == pending["due_at"]
    assert pending["status"] == "pending"
    assert pending["resolved_by"] == ""
    assert pending["skipped_reason"] == ""

    assert overdue["status"] == "overdue"  # 逾期的老任务不会被回填成 done
    assert overdue["attempts"] == 2
    assert overdue["last_error"] == "超时"
    assert overdue["next_due_at"] == overdue["due_at"]
    assert overdue["resolved_by"] == ""

    assert done["status"] == "done"
    assert done["resolved_by"] == "manual"
    assert done["next_due_at"] == ""
