"""能力层契约测试：响应分类、账本、闸门、观测包装与人工收口接口。

这些用例只验证“看得见 / 停得下 / 记得对”的本地契约，不向小红书发任何请求。
"""
from __future__ import annotations

import json

import pytest
from fastapi.testclient import TestClient

from app import db
from app.db import connect, utc_now
from app.main import app
from app.services.xhs_capability import contracts, gate, ledger, observer


@pytest.fixture(autouse=True)
def _clean_capability_tables():
    with connect() as conn:
        conn.execute("DELETE FROM xhs_http_events")
        conn.execute("DELETE FROM xhs_risk_events")
    yield


def _ready_cookie(monkeypatch) -> None:
    monkeypatch.setenv("XHS_COOKIES", "a1=test-device; web_session=test-session")


def test_migration_v5_tables_and_columns_exist() -> None:
    assert db.SCHEMA_VERSION >= 30
    with connect() as conn:
        tables = {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            ).fetchall()
        }
        assert {"xhs_http_events", "xhs_risk_events"} <= tables
        columns = {
            row[1]
            for row in conn.execute("PRAGMA table_info(publish_sessions)").fetchall()
        }
    assert {"is_sandbox", "result_state", "resolution_source"} <= columns
    assert db.schema_version()["current"] == db.SCHEMA_VERSION


@pytest.mark.parametrize(
    ("status", "body", "category", "signal", "retry_after"),
    [
        (200, '{"code": 461, "msg": "x"}', "risk", contracts.RISK_461, 0),
        (200, '{"status_code":471}', "risk", contracts.RISK_471, 0),
        (200, '{"error_code":300011}', "risk", contracts.RISK_300011, 0),
        (461, "", "risk", contracts.RISK_461, 0),
        (471, "<html>请完成验证</html>", "risk", contracts.RISK_471, 0),
        (200, '{"code":"471"}', "risk", contracts.RISK_471, 0),
        (200, "<html>请完成验证</html>", "captcha", contracts.RISK_CAPTCHA, 1800),
        (401, "", "login_required", contracts.RISK_LOGIN_REQUIRED, 0),
        (200, '{"msg":"300012"}', "login_required", contracts.RISK_LOGIN_REQUIRED, 0),
        (429, "", "rate_limited", contracts.RISK_429, 900),
        (403, "", "forbidden", contracts.RISK_FORBIDDEN, 1800),
        (500, "oops", "server_error", "", 0),
        (404, "not found", "client_error", "", 0),
        (200, '{"success": true}', "ok", "", 0),
        (None, "", "transport_error", "", 0),
    ],
)
def test_classify_http_response(
    status, body, category, signal, retry_after
) -> None:
    assert contracts.classify_http_response(status, body) == (
        category,
        signal,
        retry_after,
    )


def test_classify_ignores_bare_risk_number_without_code_field() -> None:
    # 正文里偶然出现的 461 不能当成风控码，避免误停。
    assert contracts.classify_http_response(200, "note 461 views") == ("ok", "", 0)


def test_classify_risk_code_wins_over_captcha_text() -> None:
    category, signal, _ = contracts.classify_http_response(
        200, '{"code":461,"msg":"请完成验证"}'
    )
    assert (category, signal) == ("risk", contracts.RISK_461)


class _Response:
    def __init__(self, status_code: int, text: str) -> None:
        self.status_code = status_code
        self.text = text
        self.headers: dict[str, str] = {}


class _InnerClient:
    def __init__(self, response: _Response) -> None:
        self.response = response
        self.calls: list[tuple[str, str, dict]] = []

    def request(self, method: str, url: str, **kwargs):
        self.calls.append((method, url, kwargs))
        return self.response


def test_observed_client_records_risk_without_leaking_cookie() -> None:
    inner = _InnerClient(_Response(200, '{"code":471,"msg":"blocked"}'))
    client = observer.ObservedHttpClient(inner, account_id="acc-1")

    response = client.request(
        "GET",
        "https://edith.xiaohongshu.com/api/x",
        headers={"Cookie": "web_session=super-secret", "x-s": "signed"},
    )

    assert response.status_code == 200
    assert inner.calls[0][2]["headers"]["x-s"] == "signed"
    summary = ledger.http_summary(account_id="acc-1")
    assert summary["observed"] is True
    assert summary["category_counts"]["risk"] == 1
    assert summary["risk_events"][0]["risk_signal"] == contracts.RISK_471
    with connect() as conn:
        snippet, url = conn.execute(
            "SELECT body_snippet, url FROM xhs_http_events"
        ).fetchone()
    assert "super-secret" not in snippet
    assert "super-secret" not in url
    assert "x-s" not in snippet


def test_observed_client_rethrows_transport_error_and_records_it() -> None:
    class _Boom:
        def request(self, method, url, **kwargs):
            raise TimeoutError("read timed out")

    client = observer.ObservedHttpClient(_Boom(), account_id="")
    with pytest.raises(TimeoutError):
        client.get("https://edith.xiaohongshu.com/api/x")
    summary = ledger.http_summary()
    assert summary["category_counts"]["transport_error"] == 1


def test_hard_risk_blocks_until_acknowledged() -> None:
    ledger.record_risk_event(signal=contracts.RISK_461, account_id="acc-1")
    status = ledger.risk_status("acc-1")
    assert status["blocked"] is True
    assert status["status"] == "capture_required"
    assert status["requires_ack"] is True
    assert status["retry_after_seconds"] > 0

    assert ledger.acknowledge_risk_events(account_id="acc-1") == 1
    assert ledger.risk_status("acc-1")["blocked"] is False


def test_ack_with_account_also_closes_global_events() -> None:
    """账号上下文存在时，空账号写入的全局风控事件也要能被人工确认。"""
    ledger.record_risk_event(signal=contracts.RISK_471, account_id="")
    assert ledger.acknowledge_risk_events(account_id="acc-1") >= 1
    assert ledger.risk_status("")["blocked"] is False


def test_gate_blocks_when_identity_missing(monkeypatch) -> None:
    monkeypatch.delenv("XHS_COOKIES", raising=False)
    decision = gate.check_collection_gate()
    assert decision.blocked is True
    assert "采集身份未就绪" in decision.reason


def test_gate_degrades_on_cold_start_then_allows_with_observation(monkeypatch) -> None:
    _ready_cookie(monkeypatch)
    first = gate.check_collection_gate(task_type="search")
    assert first.blocked is False
    assert first.status == contracts.DECISION_DEGRADED
    assert "HTTP 观测" in first.reason

    ledger.record_http_event(
        method="GET",
        url="https://edith.xiaohongshu.com/api/x",
        status_code=200,
        elapsed_ms=12,
        category="ok",
    )
    second = gate.check_collection_gate(task_type="search")
    assert second.blocked is False
    assert second.status == contracts.DECISION_ALLOW


def test_gate_blocks_collection_on_hard_risk(monkeypatch) -> None:
    _ready_cookie(monkeypatch)
    ledger.record_risk_event(signal=contracts.RISK_300011, account_id="")
    decision = gate.check_collection_gate()
    assert decision.blocked is True
    assert "300011" in decision.reason


def test_login_gate_only_blocks_capture_required(monkeypatch) -> None:
    _ready_cookie(monkeypatch)
    ledger.record_risk_event(signal=contracts.RISK_CAPTCHA, account_id="")
    assert gate.check_login_gate().blocked is False
    ledger.record_risk_event(signal=contracts.RISK_461, account_id="")
    assert gate.check_login_gate().blocked is True


def test_publish_snapshot_separates_sandbox_sessions() -> None:
    with connect() as conn:
        # 只验证统计口径，不需要真的内容任务，先关掉外键约束。
        # 注意：PRAGMA 必须在任何写语句之前执行，否则会被隐式事务吞掉。
        conn.execute("PRAGMA foreign_keys = OFF")
        # 先清空会话表，避免同会话内其他用例残留的发布会话
        # 让 live_total/confirmed 变成累积值（全量跑时曾因此误红）。
        conn.execute("DELETE FROM publish_sessions")
        conn.execute(
            "INSERT INTO publish_sessions (id, content_job_id, status, image_paths,"
            " message, created_at, updated_at, is_sandbox, result_state)"
            " VALUES ('cap-live-1', 'job', 'published', '[]', '', ?, ?, 0, ?)",
            (utc_now(), utc_now(), contracts.RESULT_CONFIRMED),
        )
        conn.execute(
            "INSERT INTO publish_sessions (id, content_job_id, status, image_paths,"
            " message, created_at, updated_at, is_sandbox, result_state)"
            " VALUES ('cap-sandbox-1', 'job', 'published', '[]', '', ?, ?, 1, ?)",
            (utc_now(), utc_now(), contracts.RESULT_CONFIRMED),
        )
    snapshot = ledger.publish_snapshot()
    assert snapshot["live_total"] == 1
    assert snapshot["sandbox_total"] == 1
    assert snapshot["confirmed"] == 1


def test_collect_risk_ack_route_clears_hard_risk(monkeypatch) -> None:
    _ready_cookie(monkeypatch)
    event_id = ledger.record_risk_event(signal=contracts.RISK_471, account_id="")
    with TestClient(app, client=("127.0.0.1", 50000)) as client:
        response = client.post(
            "/api/capability/risk/ack", json={"event_id": event_id}
        )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["acknowledged"] >= 1
    assert body["risk"]["blocked"] is False


def test_ack_without_event_or_account_is_rejected(monkeypatch) -> None:
    from app.services.xhs_capability import gate

    monkeypatch.setattr(gate, "active_collection_account", lambda: "")
    with TestClient(app, client=("127.0.0.1", 50000)) as client:
        response = client.post("/api/capability/risk/ack", json={})
    assert response.status_code == 400
    assert "event_id" in response.text


def test_ack_by_account_does_not_clear_soft_cooldown() -> None:
    """手工 ack 只关闭需要确认的硬信号；验证码/429 冷却留给时间窗口。"""
    ledger.record_risk_event(signal=contracts.RISK_CAPTCHA, account_id="acc-soft")
    with TestClient(app, client=("127.0.0.1", 50000)) as client:
        response = client.post(
            "/api/capability/risk/ack", json={"account_id": "acc-soft"}
        )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["acknowledged"] == 0
    assert body["risk"]["blocked"] is True
    assert body["risk"]["status"] == "cooldown"


def test_resolve_unknown_collection_run_returns_404() -> None:
    with TestClient(app, client=("127.0.0.1", 50000)) as client:
        response = client.post("/api/xhs/collect/not-exist/resolve")
    assert response.status_code == 404


def test_resolve_paused_collection_run_records_audit_event() -> None:
    run_id = "cap-resolve-1"
    now = utc_now()
    with connect() as conn:
        conn.execute(
            "INSERT INTO collection_runs (id, idempotency_key, task_type, target_kind,"
            " target_value, status, config_json, current_stage, started_at, updated_at)"
            " VALUES (?, ?, 'collect', 'keyword', 'x', 'paused_verification', '{}',"
            " 'search', ?, ?)",
            (run_id, f"idem-{run_id}", now, now),
        )
    with TestClient(app, client=("127.0.0.1", 50000)) as client:
        response = client.post(f"/api/xhs/collect/{run_id}/resolve")
    assert response.status_code == 200, response.text
    with connect() as conn:
        status = conn.execute(
            "SELECT status, finished_at FROM collection_runs WHERE id = ?", (run_id,)
        ).fetchone()
        events = conn.execute(
            "SELECT event_type, detail_json FROM security_events"
            " WHERE event_type = 'collection_run_resolved' ORDER BY id DESC LIMIT 1"
        ).fetchone()
    assert status[0] == "completed"
    assert status[1]
    assert events is not None
    assert json.loads(events[1])["previous_status"] == "paused_verification"


# --- 传输自洽性 / 发布交换记账 / 请求节奏（本轮新增） ---

_UA_150 = (
    'UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
    '(KHTML, like Gecko) Chrome/150.0.0.0 Safari/537.36"\n'
    "SEC_CH_UA = 'v=\"8\", v=\"150\"'\n"
)


def _write_fake_transport(root, http_text: str, params_text: str) -> None:
    pc = root.joinpath("vendor", "Spider_XHS", "xhs_utils", "xhs_pc")
    pc.mkdir(parents=True, exist_ok=True)
    (pc / "http.py").write_text(http_text, encoding="utf-8")
    (pc / "params.py").write_text(params_text, encoding="utf-8")


def test_transport_snapshot_consistent(tmp_path) -> None:
    from app.services.xhs_capability import transport

    _write_fake_transport(tmp_path, "PC_IMPERSONATE = 'chrome150'\n", _UA_150)
    snap = transport.snapshot(tmp_path)
    assert snap["checked"] is True
    assert snap["consistent"] is True
    assert snap["impersonate"] == "chrome150"
    assert snap["ua_major"] == "150"
    assert snap["ua_ch_major"] == "150"
    assert snap["gaps"] == []


def test_transport_snapshot_reports_mismatch(tmp_path) -> None:
    from app.services.xhs_capability import transport

    _write_fake_transport(tmp_path, "PC_IMPERSONATE = 'chrome146'\n", _UA_150)
    snap = transport.snapshot(tmp_path)
    assert snap["checked"] is True
    assert snap["consistent"] is False
    assert snap["impersonate"] == "chrome146"
    assert snap["gaps"]


def test_transport_snapshot_missing_vendor_is_unknown(tmp_path) -> None:
    from app.services.xhs_capability import transport

    snap = transport.snapshot(tmp_path)
    assert snap["checked"] is False
    assert snap["consistent"] is False
    assert snap["gaps"]


def test_gate_snapshot_includes_transport(monkeypatch) -> None:
    _ready_cookie(monkeypatch)
    snap = gate.snapshot()
    assert "transport" in snap
    assert {"impersonate", "ua_major", "consistent", "checked", "gaps"} <= set(
        snap["transport"]
    )


def test_record_publish_exchange_records_risk_signal() -> None:
    out = observer.record_publish_exchange(
        url="https://edith.xiaohongshu.com/web_api/sns/v2/note",
        status_code=200,
        body='{"code":461,"msg":"风控"}',
    )
    assert out["category"] == "risk"
    assert out["risk_signal"] == contracts.RISK_461
    assert out["retry_after_seconds"] == 0
    assert any(
        item.get("signal") == contracts.RISK_461
        for item in ledger.open_risk_events(account_id="")
    )


def test_record_publish_exchange_ok_writes_http_event_only() -> None:
    out = observer.record_publish_exchange(
        url="https://edith.xiaohongshu.com/web_api/sns/v2/note",
        status_code=200,
        body='{"success":true,"data":{"note_id":"0123456789abcdef01234567"}}',
    )
    assert out["category"] == "ok"
    assert out["risk_signal"] == ""
    summary = ledger.http_summary(account_id="")
    assert summary["total"] >= 1
    assert summary["observed"] is True


def test_pacing_delay_can_be_disabled(monkeypatch) -> None:
    monkeypatch.setenv("XHS_HTTP_MIN_INTERVAL_MS", "0")
    monkeypatch.setenv("XHS_HTTP_PACING_JITTER_MS", "0")
    assert observer._pacing_delay_seconds() == 0.0


def test_pacing_delay_defaults_positive(monkeypatch) -> None:
    monkeypatch.delenv("XHS_HTTP_MIN_INTERVAL_MS", raising=False)
    monkeypatch.delenv("XHS_HTTP_PACING_JITTER_MS", raising=False)
    delay = observer._pacing_delay_seconds()
    assert 0.25 <= delay <= 0.37
