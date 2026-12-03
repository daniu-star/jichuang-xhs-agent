"""账号健康看板接口：只读聚合的契约测试（不发任何外部请求）。"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.db import connect
from app.main import app


@pytest.fixture()
def client() -> TestClient:
    return TestClient(app, client=("127.0.0.1", 50000))


def _seed_collection_runs(*, completed: int, failed: int) -> None:
    with connect() as conn:
        for index in range(completed):
            conn.execute(
                "INSERT INTO collection_runs (id, idempotency_key, task_type, target_kind,"
                " target_value, status, config_json, requested_limit, collected_count,"
                " new_count, updated_count, current_stage, started_at, finished_at,"
                " updated_at, correlation_id, raw_count, details_enriched)"
                " VALUES (?, ?, 'signal_collect', 'keyword', '测试', 'completed', '{}',"
                " 3, 3, 3, 3, 'done', '2026-12-01T00:00:00+00:00',"
                " '2026-12-01T00:00:05+00:00', '2026-12-01T00:00:05+00:00', '', 3, 3)",
                (f"health-completed-{index}", f"health-key-{index}"),
            )
        for index in range(failed):
            conn.execute(
                "INSERT INTO collection_runs (id, idempotency_key, task_type, target_kind,"
                " target_value, status, config_json, requested_limit, collected_count,"
                " new_count, updated_count, current_stage, started_at, finished_at,"
                " updated_at, correlation_id, raw_count, details_enriched)"
                " VALUES (?, ?, 'signal_collect', 'keyword', '测试', 'failed_terminal', '{}',"
                " 3, 0, 0, 0, 'failed', '2026-12-01T01:00:00+00:00',"
                " '2026-12-01T01:00:02+00:00', '2026-12-01T01:00:02+00:00', '', 0, 0)",
                (f"health-failed-{index}", f"health-key-f{index}"),
            )


def test_account_health_returns_identity_risk_and_stats(
    client: TestClient, monkeypatch
) -> None:
    monkeypatch.setenv("XHS_COOKIES", "a1=test-device; web_session=test-session")
    # 清空采集运行表，让成功率断言不受同会话其它用例残留影响。
    with connect() as conn:
        conn.execute("DELETE FROM collection_runs")
    _seed_collection_runs(completed=2, failed=1)

    response = client.get("/api/capability/account-health")
    assert response.status_code == 200
    body = response.json()
    for key in (
        "generated_at",
        "identity",
        "risk",
        "observed",
        "publish",
        "collection",
        "manual_takeover",
        "unresolved_sessions",
        "warnings",
    ):
        assert key in body
    assert body["identity"]["ready"] is True
    assert body["collection"]["total"] == 3
    assert body["collection"]["completed"] == 2
    assert body["collection"]["failed"] == 1
    assert body["collection"]["success_rate"] == pytest.approx(2 / 3, abs=0.001)
    assert body["risk"]["blocked"] is False
    codes = {item["code"] for item in body["warnings"]}
    assert "collection_success_low" in codes


def test_account_health_reports_blocked_risk(client: TestClient, monkeypatch) -> None:
    monkeypatch.setenv("XHS_COOKIES", "a1=test-device; web_session=test-session")
    from app.services.xhs_capability import ledger

    ledger.record_risk_event(
        signal="risk_461",
        account_id="",
        source="test",
        detail={"note": "health 看板用例"},
    )

    body = client.get("/api/capability/account-health").json()
    assert body["risk"]["blocked"] is True
    assert body["risk"]["status"] == "capture_required"
    codes = {item["code"] for item in body["warnings"]}
    assert "risk_blocked" in codes


def test_account_health_reports_identity_missing(client: TestClient, monkeypatch) -> None:
    monkeypatch.delenv("XHS_COOKIES", raising=False)
    body = client.get("/api/capability/account-health").json()
    assert body["identity"]["ready"] is False
    codes = {item["code"] for item in body["warnings"]}
    assert "identity_not_ready" in codes


def test_account_health_counts_manual_takeover(client: TestClient) -> None:
    with connect() as conn:
        conn.execute(
            "INSERT INTO security_events (event_type, account_id, session_id, action,"
            " outcome, detail_json, created_at)"
            " VALUES ('publish_manual_resolution', '', '', 'resolve', 'completed',"
            " '{}', '2026-12-01T02:00:00+00:00')"
        )
    body = client.get("/api/capability/account-health").json()
    assert body["manual_takeover"]["total"] >= 1
    assert "publish_manual_resolution" in body["manual_takeover"]["by_type"]
