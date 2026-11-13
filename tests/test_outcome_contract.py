"""V2-1-03：回收数据契约（窗口、非负、来源等级、账号派生、库级兜底）。

对应《优化任务V2.0.md》4.2 P1-03 与 7.阶段1 任务 V2-1-03。

本文件证明四层约束都真实生效，而不是"接口层看起来拒绝"：
1. 接口层：`PublishOutcomeInput` 拒绝非法窗口/负值/未知来源等级（HTTP 422）；
2. 服务层：账号与内容从发布会话派生，客户端值不一致直接拒绝；
3. 数据库层：CHECK 约束挡住绕过服务层的直接 SQL 写入；
4. 触发器：`publish_session_id` 必须存在（`PRAGMA foreign_keys` 是连接级开关，不能只靠外键）。
"""
from __future__ import annotations

import sqlite3

import pytest
from fastapi.testclient import TestClient

from app.db import connect, utc_now
from app.main import app
from app.services import publishing
from app.services.publishing import PublishError


_JOB_ID: int | None = None


def _job_id() -> int:
    """建一个真实内容任务（publish_sessions.content_job_id 有外键约束）。"""
    global _JOB_ID
    if _JOB_ID is not None:
        return _JOB_ID
    from app.services import agent

    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO topic_cards
            (title, audience, user_problem, angle, content_function, score,
             evidence_ids, evidence_mode, knowledge_refs, status, created_at)
            VALUES ('选题-回收契约', '测试人群', '测试问题', '测试角度', '教程', 80.0,
                    '[]', 'self_experience_required', '[]', 'candidate', ?)
            """,
            (utc_now(),),
        )
        topic_id = cursor.lastrowid
    job = agent.create_job(topic_id)
    _JOB_ID = int(job["id"])
    return _JOB_ID


def _new_session(session_id: str, account_id: str = "", content_id: str = "note-1") -> None:
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO publish_sessions
            (id, content_job_id, status, content_hash, account_id, created_at, updated_at)
            VALUES (?, ?, 'published', 'hash', ?, ?, ?)
            """,
            (session_id, _job_id(), account_id, utc_now(), utc_now()),
        )


@pytest.fixture
def client(tmp_path) -> TestClient:
    with TestClient(app) as test_client:
        yield test_client


# --- 1. 接口层校验 --------------------------------------------------------


def test_api_rejects_invalid_window(client: TestClient) -> None:
    _new_session("sess-window")
    response = client.post(
        "/api/publish/sessions/sess-window/outcome",
        json={"window_hours": 48, "counts": {"likes": 1}},
    )
    assert response.status_code == 422, response.text


@pytest.mark.parametrize("field", ["likes", "saves", "comments", "shares", "impressions", "views"])
def test_api_rejects_negative_counts(client: TestClient, field: str) -> None:
    session_id = f"sess-negative-{field}"
    _new_session(session_id)
    response = client.post(
        f"/api/publish/sessions/{session_id}/outcome",
        json={"window_hours": 24, "counts": {field: -1}},
    )
    assert response.status_code == 422, response.text


def test_api_rejects_float_counts(client: TestClient) -> None:
    _new_session("sess-float")
    response = client.post(
        "/api/publish/sessions/sess-float/outcome",
        json={"window_hours": 24, "counts": {"likes": 3.5}},
    )
    assert response.status_code == 422, response.text


def test_api_rejects_unknown_source_tier(client: TestClient) -> None:
    _new_session("sess-tier")
    response = client.post(
        "/api/publish/sessions/sess-tier/outcome",
        json={"window_hours": 24, "counts": {}, "source_tier": "Z"},
    )
    assert response.status_code == 422, response.text


def test_api_accepts_all_three_windows(client: TestClient) -> None:
    _new_session("sess-ok")
    for window in (24, 72, 168):
        response = client.post(
            "/api/publish/sessions/sess-ok/outcome",
            json={"window_hours": window, "counts": {"likes": 3}},
        )
        assert response.status_code == 200, response.text
    with connect() as conn:
        rows = conn.execute(
            "SELECT window_hours FROM publish_outcomes WHERE publish_session_id = ? ORDER BY window_hours",
            ("sess-ok",),
        ).fetchall()
    assert [row["window_hours"] for row in rows] == [24, 72, 168]


# --- 2. 服务层：账号与内容从会话派生 --------------------------------------


def test_account_is_derived_from_session() -> None:
    _new_session("sess-derived", account_id="acc-bound")
    publishing.record_outcome("sess-derived", 24, {"likes": 5}, content_id=None)
    with connect() as conn:
        row = conn.execute(
            "SELECT account_id, content_job_id, content_id FROM publish_outcomes WHERE publish_session_id = ?",
            ("sess-derived",),
        ).fetchone()
    assert row["account_id"] == "acc-bound"
    assert row["content_job_id"] == _job_id()


def test_client_account_mismatch_is_rejected() -> None:
    _new_session("sess-mismatch", account_id="acc-bound")
    with pytest.raises(PublishError) as excinfo:
        publishing.record_outcome(
            "sess-mismatch", 24, {"likes": 1}, account_id="acc-other"
        )
    assert "不一致" in str(excinfo.value)
    with connect() as conn:
        assert (
            conn.execute(
                "SELECT COUNT(*) FROM publish_outcomes WHERE publish_session_id = ?",
                ("sess-mismatch",),
            ).fetchone()[0]
            == 0
        )


def test_client_account_on_unbound_session_is_rejected() -> None:
    _new_session("sess-unbound")
    with pytest.raises(PublishError) as excinfo:
        publishing.record_outcome(
            "sess-unbound", 24, {"likes": 1}, account_id="acc-guess"
        )
    assert "未绑定账号" in str(excinfo.value)


def test_service_rejects_invalid_window_directly() -> None:
    _new_session("sess-direct")
    with pytest.raises(PublishError) as excinfo:
        publishing.record_outcome("sess-direct", 12, {})
    assert "回收窗口" in str(excinfo.value)


# --- 3. 数据库层 CHECK 兜底（绕过服务层直接 SQL） --------------------------


def test_database_check_rejects_invalid_window() -> None:
    _new_session("sess-db-window")
    with pytest.raises(sqlite3.IntegrityError):
        with connect() as conn:
            conn.execute(
                """
                INSERT INTO publish_outcomes
                (publish_session_id, window_hours, likes, metrics_source, source_tier,
                 field_status_json, collected_at)
                VALUES ('sess-db-window', 48, 1, 'manual', 'C', '{}', ?)
                """,
                (utc_now(),),
            )


def test_database_check_rejects_negative_likes() -> None:
    _new_session("sess-db-negative")
    with pytest.raises(sqlite3.IntegrityError):
        with connect() as conn:
            conn.execute(
                """
                INSERT INTO publish_outcomes
                (publish_session_id, window_hours, likes, metrics_source, source_tier,
                 field_status_json, collected_at)
                VALUES ('sess-db-negative', 24, -5, 'manual', 'C', '{}', ?)
                """,
                (utc_now(),),
            )


def test_database_check_rejects_unknown_source_tier() -> None:
    _new_session("sess-db-tier")
    with pytest.raises(sqlite3.IntegrityError):
        with connect() as conn:
            conn.execute(
                """
                INSERT INTO publish_outcomes
                (publish_session_id, window_hours, likes, metrics_source, source_tier,
                 field_status_json, collected_at)
                VALUES ('sess-db-tier', 24, 1, 'manual', 'Z', '{}', ?)
                """,
                (utc_now(),),
            )


# --- 4. 触发器兜底：会话必须存在 ------------------------------------------


def test_trigger_rejects_unknown_session() -> None:
    with pytest.raises(sqlite3.IntegrityError) as excinfo:
        with connect() as conn:
            conn.execute(
                """
                INSERT INTO publish_outcomes
                (publish_session_id, window_hours, likes, metrics_source, source_tier,
                 field_status_json, collected_at)
                VALUES ('sess-not-exist', 24, 1, 'manual', 'C', '{}', ?)
                """,
                (utc_now(),),
            )
    assert "publish_session_id" in str(excinfo.value)


# --- 5. 非法历史行 / 缺失值口径 -------------------------------------------


def test_legacy_invalid_rows_have_quarantine_table() -> None:
    """迁移把不满足新约束的历史行放进 publish_outcomes_legacy 而不是删除。"""
    with connect() as conn:
        columns = [row["name"] for row in conn.execute("PRAGMA table_info(publish_outcomes_legacy)")]
    assert "invalid_reason" in columns


def test_missing_metrics_stay_null_not_zero() -> None:
    _new_session("sess-missing")
    outcome = publishing.record_outcome("sess-missing", 24, {"likes": 2})
    with connect() as conn:
        row = conn.execute(
            "SELECT likes, saves, comments, shares, field_status_json FROM publish_outcomes"
            " WHERE publish_session_id = ?",
            ("sess-missing",),
        ).fetchone()
    assert row["likes"] == 2
    assert row["saves"] is None and row["comments"] is None and row["shares"] is None
    status = row["field_status_json"]
    assert "missing" in status
