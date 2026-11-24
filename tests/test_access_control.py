"""V2-0-04 本机边界与敏感接口保护验收测试。

覆盖：默认 loopback 放行本机、拒绝外部地址、token 模式下无令牌 403、
带令牌放行、审计可查操作者/接口/时间、未授权请求零业务副作用（不写业务库、
不启动 worker）。
"""
from __future__ import annotations

import dataclasses
from datetime import datetime

import pytest
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

from app.config import settings
from app.db import connect
from app.services import access_control, behavior

# 业务表：未授权请求不允许在这些表里产生任何行
_BUSINESS_TABLES = (
    "behavior_budgets",
    "publish_sessions",
    "action_logs",
    "watch_targets",
    "publish_experiments",
)


class _SensitiveSpy:
    """模拟真实敏感路由：会写业务库并启动 worker。"""

    def __init__(self) -> None:
        self.calls: list[str] = []
        self.actors: list[str] = []
        self.worker_starts = 0

    def sensitive_call(self, actor: str) -> dict:
        self.calls.append("hit")
        self.actors.append(actor)
        self.worker_starts += 1
        behavior.set_budget("collect", daily_limit=7, cooldown_minutes=3)
        return {"ok": True, "worker_started": True}


def _build_app(spy: _SensitiveSpy) -> FastAPI:
    app = FastAPI()

    @app.post("/api/publish/prepare")
    def _prepare(request: Request) -> dict:
        # 敏感接口：真实发布会在这里准备会话并启动 worker；
        # 操作者必须读服务端认定值，不能信任请求体里的 *_by。
        return spy.sensitive_call(access_control.request_actor(request))

    @app.get("/api/health")
    def _health() -> dict:
        # 非敏感接口：外部来源也应可用
        return {"status": "ok"}

    access_control.install_access_control(app)
    return app


def _client(app: FastAPI, host: str = "127.0.0.1") -> TestClient:
    return TestClient(app, client=(host, 50000))


def _business_counts() -> dict[str, int]:
    with connect() as conn:
        return {
            name: int(conn.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0])
            for name in _BUSINESS_TABLES
        }


def _audit_count() -> int:
    access_control._ensure_audit_table()
    with connect() as conn:
        return int(
            conn.execute(
                f"SELECT COUNT(*) FROM {access_control.ACCESS_AUDIT_TABLE}"
            ).fetchone()[0]
        )


@pytest.fixture
def token_mode(monkeypatch) -> str:
    token = "local-test-token"
    monkeypatch.setattr(
        access_control,
        "settings",
        dataclasses.replace(settings, access_mode="token", access_token=token),
    )
    return token


def test_loopback_client_can_call_sensitive_endpoint():
    spy = _SensitiveSpy()
    with _client(_build_app(spy)) as client:
        response = client.post("/api/publish/prepare")
    assert response.status_code == 200
    assert spy.calls == ["hit"]
    assert spy.worker_starts == 1
    audit = access_control.recent_audit(limit=5)
    assert audit[0]["allowed"] is True
    assert audit[0]["actor"] == "local"
    assert audit[0]["method"] == "POST"
    assert audit[0]["path"] == "/api/publish/prepare"
    assert audit[0]["client_host"] == "127.0.0.1"


def test_ipv6_loopback_client_is_allowed():
    spy = _SensitiveSpy()
    with _client(_build_app(spy), host="::1") as client:
        response = client.post("/api/publish/prepare")
    assert response.status_code == 200
    assert spy.calls == ["hit"]
    assert spy.actors == ["local"]


def test_external_client_is_rejected_with_zero_business_side_effects():
    spy = _SensitiveSpy()
    before = _business_counts()
    audit_before = _audit_count()
    with _client(_build_app(spy), host="203.0.113.9") as client:
        response = client.post("/api/publish/prepare")
    assert response.status_code == 403
    body = response.json()
    assert "非本机" in body["detail"]
    assert body["access"]["allowed"] is False
    assert body["access"]["path"] == "/api/publish/prepare"
    assert len(body["access"]["correlation_id"]) == 32

    # 零副作用：路由未执行、worker 未启动、业务库无写入
    assert spy.calls == []
    assert spy.actors == []
    assert spy.worker_starts == 0
    assert _business_counts() == before
    # 审计本身必须留痕（这是唯一允许的写入）
    assert _audit_count() == audit_before + 1
    latest = access_control.recent_audit(limit=1)[0]
    assert latest["allowed"] is False
    assert latest["actor"] == ""
    assert latest["client_host"] == "203.0.113.9"
    assert latest["task_id"] == body["access"]["correlation_id"]


def test_external_client_cannot_use_non_sensitive_endpoint_policy_for_sensitive_path():
    """外部来源连非敏感路径可用，但同一来源换敏感路径必须 403。"""
    spy = _SensitiveSpy()
    with _client(_build_app(spy), host="198.51.100.7") as client:
        assert client.get("/api/health").status_code == 200
        denied = client.post("/api/publish/prepare")
    assert denied.status_code == 403
    assert spy.calls == []


def test_token_mode_without_token_is_rejected(token_mode):
    spy = _SensitiveSpy()
    before = _business_counts()
    with _client(_build_app(spy)) as client:
        response = client.post("/api/publish/prepare")
    assert response.status_code == 403
    assert "令牌" in response.json()["detail"]
    assert spy.calls == []
    assert spy.actors == []
    assert spy.worker_starts == 0
    assert _business_counts() == before
    latest = access_control.recent_audit(limit=1)[0]
    assert latest["allowed"] is False
    assert latest["actor"] == ""


def test_token_mode_header_grants_access_and_audits_token_actor(token_mode):
    spy = _SensitiveSpy()
    with _client(_build_app(spy)) as client:
        response = client.post(
            "/api/publish/prepare", headers={"X-Local-Token": token_mode}
        )
    assert response.status_code == 200
    assert spy.calls == ["hit"]
    assert spy.actors[0].startswith("token:")
    latest = access_control.recent_audit(limit=1)[0]
    assert latest["allowed"] is True
    assert latest["actor"].startswith("token:")
    assert len(latest["actor"].split(":", 1)[1]) == 12
    assert latest["client_host"] == "127.0.0.1"
    # 审计里不能出现令牌原文
    assert token_mode not in latest["reason"]


def test_token_mode_cookie_grants_access(token_mode):
    spy = _SensitiveSpy()
    with TestClient(
        _build_app(spy),
        client=("127.0.0.1", 50000),
        cookies={access_control.TOKEN_COOKIE: token_mode},
    ) as client:
        response = client.post("/api/publish/prepare")
    assert response.status_code == 200
    assert spy.calls == ["hit"]
    assert spy.actors[0].startswith("token:")


def test_token_mode_wrong_token_is_rejected(token_mode):
    spy = _SensitiveSpy()
    with _client(_build_app(spy)) as client:
        response = client.post(
            "/api/publish/prepare", headers={"X-Local-Token": "wrong-token"}
        )
    assert response.status_code == 403
    assert "不正确" in response.json()["detail"]
    assert spy.calls == []
    assert spy.actors == []


def test_token_mode_without_configured_token_fails_closed(monkeypatch):
    monkeypatch.setattr(
        access_control,
        "settings",
        dataclasses.replace(settings, access_mode="token", access_token=""),
    )
    spy = _SensitiveSpy()
    with _client(_build_app(spy)) as client:
        response = client.post(
            "/api/publish/prepare", headers={"X-Local-Token": "any-token"}
        )
    assert response.status_code == 403
    assert "JICHUANG_ACCESS_TOKEN" in response.json()["detail"]
    assert spy.calls == []


def test_external_client_denied_even_with_valid_token(token_mode):
    spy = _SensitiveSpy()
    with _client(_build_app(spy), host="203.0.113.9") as client:
        response = client.post(
            "/api/publish/prepare", headers={"X-Local-Token": token_mode}
        )
    assert response.status_code == 403
    assert "非本机" in response.json()["detail"]
    assert spy.calls == []
    assert spy.actors == []


def test_unknown_access_mode_fails_closed(monkeypatch):
    monkeypatch.setattr(
        access_control,
        "settings",
        dataclasses.replace(settings, access_mode="whatever"),
    )
    spy = _SensitiveSpy()
    with _client(_build_app(spy)) as client:
        response = client.post("/api/publish/prepare")
    assert response.status_code == 403
    assert "未知访问模式" in response.json()["detail"]
    assert spy.calls == []


def test_audit_records_operator_endpoint_and_time():
    spy = _SensitiveSpy()
    with _client(_build_app(spy), host="203.0.113.9") as client:
        client.post("/api/publish/prepare")
    with _client(_build_app(spy)) as client:
        client.post("/api/publish/prepare")
    rows = access_control.recent_audit(limit=2)
    assert len(rows) == 2
    allowed_row, denied_row = rows[0], rows[1]
    assert allowed_row["allowed"] is True
    assert allowed_row["actor"] == "local"
    assert denied_row["allowed"] is False
    for row in rows:
        assert row["method"] == "POST"
        assert row["path"] == "/api/publish/prepare"
        assert datetime.fromisoformat(row["at"]).tzinfo is not None
        assert len(row["task_id"]) == 32
        assert row["reason"]


def test_audit_write_failure_does_not_change_access_decision(monkeypatch):
    def _broken(**kwargs):
        raise RuntimeError("audit database unavailable")

    monkeypatch.setattr(access_control, "record_audit", _broken)
    spy = _SensitiveSpy()
    with _client(_build_app(spy), host="203.0.113.9") as client:
        response = client.post("/api/publish/prepare")
    assert response.status_code == 403
    assert spy.calls == []


def test_install_access_control_wraps_new_app():
    app = FastAPI()

    @app.post("/api/behavior/budgets")
    def _write() -> dict:
        return {"ok": True}

    access_control.install_access_control(app)
    with _client(app, host="203.0.113.9") as client:
        assert client.post("/api/behavior/budgets").status_code == 403
    with _client(app) as client:
        assert client.post("/api/behavior/budgets").status_code == 200


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("PUT", "/api/xhs/cookie"),
        ("POST", "/api/xhs/cookie/login"),
        ("POST", "/api/xhs/search"),
        ("POST", "/api/trends/tasks/abc/run"),
        ("POST", "/api/trends/content-1/decision"),
        ("POST", "/api/trends/content-1/template"),
        ("POST", "/api/accounts"),
        ("POST", "/api/accounts/collect-due"),
        ("POST", "/api/accounts/acc-1/capture"),
        ("POST", "/api/behavior/budgets"),
        ("POST", "/api/ops/schedule/run"),
        ("POST", "/api/publish/prepare"),
        ("POST", "/api/publish/experiments"),
        ("POST", "/api/publish/sessions/s-1/confirm"),
        ("POST", "/api/publish/sessions/s-1/cancel"),
        ("POST", "/api/publish/sessions/s-1/resolve"),
        ("POST", "/api/publish/sessions/s-1/recovery"),
        ("POST", "/api/publish/sessions/s-1/outcome"),
        ("POST", "/api/web-models/generate"),
        ("POST", "/api/admin/backup"),
        ("POST", "/api/maintenance/migrate"),
    ],
)
def test_sensitive_endpoint_inventory(method: str, path: str):
    assert access_control.match_sensitive(method, path) is not None


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", "/api/health"),
        ("GET", "/api/publish/sessions"),
        ("GET", "/api/accounts"),
        ("GET", "/api/behavior/budgets"),
        ("GET", "/api/ops/gate"),
    ],
)
def test_non_sensitive_endpoints_are_not_blocked(method: str, path: str):
    # R2-4 起「所有写路由必须命中规则」改由 tests/test_access_control_coverage.py
    # 用更强的不变量统一断言（遍历 app.routes），这里只保留读接口不被误伤的反向用例。
    assert access_control.match_sensitive(method, path) is None


def test_is_loopback_host_boundaries():
    for host in ("127.0.0.1", "::1", "localhost", "::ffff:127.0.0.1", "127.0.0.2"):
        assert access_control.is_loopback_host(host) is True, host
    for host in ("0.0.0.0", "192.168.1.10", "203.0.113.9", "", "not-an-ip"):
        assert access_control.is_loopback_host(host) is False, host


def test_audit_writes_stay_inside_temporary_data_dir(test_data_dir):
    """自证：审计与业务写入都落在 conftest 的临时库，真实 data/jichuang.db 不受影响。"""
    assert str(settings.data_dir) == test_data_dir
    assert str(settings.app_db.parent) == test_data_dir
    assert settings.app_db != settings.root / "data" / "jichuang.db"
    with connect() as conn:
        conn.execute("SELECT 1")
    record = access_control.record_audit(
        actor="isolation-check",
        method="GET",
        path="/api/health",
        allowed=True,
        reason="自证：写入临时数据目录",
        client_host="127.0.0.1",
    )
    assert record["id"] > 0
    with connect() as conn:
        row = conn.execute(
            f"SELECT at, actor FROM {access_control.ACCESS_AUDIT_TABLE} WHERE id = ?",
            (record["id"],),
        ).fetchone()
    assert row["actor"] == "isolation-check"
    assert record["client_host"] == "127.0.0.1"
    assert str(settings.app_db).startswith(test_data_dir)
