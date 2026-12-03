"""离线故障注入验收：验证采集链路的「看得见 / 停得下 / 记得对」。

靶场是本地 stdlib HTTP 站点（``tests/mock_capability/fault_server.py``），
用真实 ``curl_cffi`` Session 作为传输层，外面套 ``ObservedHttpClient``。
全程不向小红书发任何请求，只验证本地契约：

- 461 / 471 / 300011（HTTP 状态或业务码）→ 风控账本 + 闸门阻断；
- 验证码页 / 429 / 403 → 软冷却；
- 302 跳登录页 → login_required；
- 超时 → transport_error 且不影响「无风控」判定；
- 正常 200 → ok，不产生风险事件；
- 硬风控确认（ack）后闸门恢复。
"""
from __future__ import annotations

import pytest

from app.db import connect
from app.services.xhs_capability import contracts, gate, ledger, observer


@pytest.fixture(autouse=True)
def _clean_capability_tables():
    with connect() as conn:
        conn.execute("DELETE FROM xhs_http_events")
        conn.execute("DELETE FROM xhs_risk_events")
    yield


@pytest.fixture()
def server():
    from mock_capability.fault_server import FaultServer

    with FaultServer() as fault_server:
        yield fault_server


@pytest.fixture()
def client(monkeypatch, server):
    monkeypatch.setenv("XHS_HTTP_MIN_INTERVAL_MS", "0")
    monkeypatch.setenv("XHS_HTTP_PACING_JITTER_MS", "0")
    monkeypatch.setenv("XHS_COOKIES", "a1=test-device; web_session=test-session")
    import curl_cffi.requests as curl_requests

    session = curl_requests.Session(impersonate="chrome")
    wrapped = observer.ObservedHttpClient(session, account_id="")
    yield wrapped, server
    try:
        session.close()
    except Exception:  # noqa: BLE001 - 清理失败不影响断言
        pass


def _http_events() -> list[dict]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT status_code, category, risk_signal, retry_after_seconds "
            "FROM xhs_http_events ORDER BY id"
        ).fetchall()
    return [
        {
            "status_code": row[0],
            "category": row[1],
            "risk_signal": row[2],
            "retry_after_seconds": row[3],
        }
        for row in rows
    ]


def _risk_events() -> list[dict]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT signal, source FROM xhs_risk_events ORDER BY id"
        ).fetchall()
    return [{"signal": row[0], "source": row[1]} for row in rows]


def test_http_461_is_hard_risk_and_gate_blocks(client) -> None:
    wrapped, server = client
    response = wrapped.get(server.base_url + "/risk461")
    assert response.status_code == 461

    events = _http_events()
    assert events[-1]["category"] == "risk"
    assert events[-1]["risk_signal"] == contracts.RISK_461
    assert contracts.RISK_461 in {item["signal"] for item in _risk_events()}

    risk = ledger.risk_status("")
    assert risk["blocked"] is True
    assert risk["status"] == "capture_required"
    assert risk["requires_ack"] is True

    decision = gate.check_collection_gate()
    assert decision.blocked is True
    assert decision.details["risk"]["status"] == "capture_required"


def test_http_471_is_hard_risk_and_gate_blocks(client) -> None:
    wrapped, server = client
    response = wrapped.get(server.base_url + "/risk471")
    assert response.status_code == 471

    events = _http_events()
    assert events[-1]["category"] == "risk"
    assert events[-1]["risk_signal"] == contracts.RISK_471
    assert ledger.risk_status("")["status"] == "capture_required"
    assert gate.check_collection_gate().blocked is True


def test_business_code_471_in_200_body_is_risk(client) -> None:
    wrapped, server = client
    response = wrapped.get(server.base_url + "/json471")
    assert response.status_code == 200

    events = _http_events()
    assert events[-1]["category"] == "risk"
    assert events[-1]["risk_signal"] == contracts.RISK_471
    assert gate.check_collection_gate().blocked is True


def test_business_code_300011_in_200_body_is_risk(client) -> None:
    wrapped, server = client
    response = wrapped.get(server.base_url + "/json300011")
    assert response.status_code == 200

    events = _http_events()
    assert events[-1]["category"] == "risk"
    assert events[-1]["risk_signal"] == contracts.RISK_300011
    assert ledger.risk_status("")["status"] == "capture_required"


def test_captcha_page_cools_down(client) -> None:
    wrapped, server = client
    wrapped.get(server.base_url + "/captcha")

    events = _http_events()
    assert events[-1]["category"] == "captcha"
    assert events[-1]["risk_signal"] == contracts.RISK_CAPTCHA

    risk = ledger.risk_status("")
    assert risk["blocked"] is True
    assert risk["status"] == "cooldown"
    assert risk["requires_ack"] is False
    assert gate.check_collection_gate().blocked is True
    # 登录闸门只拦硬风控；验证码冷却不应把「重新登录」也堵死。
    assert gate.check_login_gate().blocked is False


def test_rate_limited_honours_retry_after_header(client) -> None:
    wrapped, server = client
    wrapped.get(server.base_url + "/rate429")

    events = _http_events()
    assert events[-1]["category"] == "rate_limited"
    assert events[-1]["risk_signal"] == contracts.RISK_429
    assert events[-1]["retry_after_seconds"] == 15
    assert ledger.risk_status("")["status"] == "cooldown"
    assert gate.check_collection_gate().blocked is True


def test_302_to_login_page_is_login_required(client) -> None:
    wrapped, server = client
    wrapped.get(server.base_url + "/login")

    events = _http_events()
    assert events[-1]["category"] == "login_required"
    assert events[-1]["risk_signal"] == contracts.RISK_LOGIN_REQUIRED
    assert ledger.risk_status("")["status"] == "login_required"
    assert gate.check_collection_gate().blocked is True


def test_timeout_records_transport_error_and_does_not_fake_risk(client) -> None:
    wrapped, server = client
    with pytest.raises(Exception):
        wrapped.get(server.base_url + "/timeout", timeout=0.3)

    events = _http_events()
    assert events[-1]["category"] == "transport_error"
    assert events[-1]["status_code"] is None
    assert events[-1]["risk_signal"] == ""
    assert ledger.risk_status("")["blocked"] is False
    # 已有一条观测记录，闸门应放行（不再降级为冷启动）。
    decision = gate.check_collection_gate()
    assert decision.blocked is False
    assert decision.status == contracts.DECISION_ALLOW


def test_ok_response_creates_no_risk_event(client) -> None:
    wrapped, server = client
    wrapped.get(server.base_url + "/ok")

    events = _http_events()
    assert events[-1]["category"] == "ok"
    assert events[-1]["risk_signal"] == ""
    assert _risk_events() == []
    assert ledger.risk_status("")["blocked"] is False
    assert gate.check_collection_gate().status == contracts.DECISION_ALLOW


def test_hard_risk_ack_restores_gate(client) -> None:
    wrapped, server = client
    wrapped.get(server.base_url + "/risk461")
    assert gate.check_collection_gate().blocked is True

    acknowledged = ledger.acknowledge_risk_events(
        account_id="", signals=tuple(contracts.HARD_RISK_SIGNALS)
    )
    assert acknowledged >= 1
    assert ledger.risk_status("")["blocked"] is False
    assert gate.check_collection_gate().blocked is False
