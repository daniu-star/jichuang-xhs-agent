"""R2-1 本机请求边界（Host / Origin 校验）验收测试。

对应 R1 报告 P0-1：`access_control` 只判「谁在调用敏感接口」，DNS rebinding
场景下恶意页面与 127.0.0.1:8765 同源，`is_local_client()` 看到的对端仍是
loopback，22 条规则被整体绕过。本文件锁定新增的 local_guard 中间件行为。
"""
from __future__ import annotations

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.services import local_guard


def _build_app() -> FastAPI:
    """最小应用：只要一条 GET 和一条 POST，用来观察中间件拦截点。"""
    app = FastAPI()

    @app.get("/probe")
    def probe_get() -> dict:
        return {"ok": True}

    @app.post("/probe")
    def probe_post() -> dict:
        return {"ok": True}

    local_guard.install_local_guard(app)
    return app


def _client(app: FastAPI, host: str = "127.0.0.1") -> TestClient:
    return TestClient(app, client=(host, 50000))


_INSTALLED_ON_REAL_APP = False


def _guarded_real_app() -> FastAPI:
    """在真实应用上装一次 local_guard。

    `add_middleware` 只允许在应用启动前调用，因此第一次调用时清掉可能已被
    其它用例构建的中间件栈，之后复用同一次安装，避免重复叠加中间件。
    """
    global _INSTALLED_ON_REAL_APP
    from app.main import app as real_app

    if not _INSTALLED_ON_REAL_APP:
        installed = any(
            getattr(item.cls, "__name__", "") == "LocalGuardMiddleware"
            for item in real_app.user_middleware
        )
        if not installed and real_app.middleware_stack is None:
            local_guard.install_local_guard(real_app)
        _INSTALLED_ON_REAL_APP = True
    return real_app


# ---------------------------------------------------------------- Host 校验


def test_foreign_host_header_is_rejected_before_routing():
    """DNS rebinding 的核心请求形态：Host 是攻击者域名。"""
    with _client(_build_app()) as client:
        response = client.get("/probe", headers={"host": "evil.example.com"})
    assert response.status_code == 421
    body = response.json()
    assert body["status"] == "misdirected"
    assert body["access"]["allowed"] is False
    assert body["access"]["mode"] == "host-guard"
    assert body["access"]["method"] == "GET"
    assert body["access"]["path"] == "/probe"
    # 拒绝响应也带 correlation_id，方便与日志对齐
    assert body["access"]["correlation_id"]
    assert response.headers[local_guard.CORRELATION_HEADER] == body["access"]["correlation_id"]


def test_loopback_hosts_are_allowed():
    for host in ("127.0.0.1:8765", "localhost:8765", "[::1]:8765", "127.0.0.1"):
        with _client(_build_app()) as client:
            response = client.get("/probe", headers={"host": host})
        assert response.status_code == 200, host
        assert response.json() == {"ok": True}


def test_lan_and_public_hosts_are_rejected():
    for host in ("192.168.1.20:8765", "203.0.113.9", "internal.corp", "[fd00::1]:8765"):
        with _client(_build_app()) as client:
            response = client.get("/probe", headers={"host": host})
        assert response.status_code == 421, host


def test_missing_host_header_is_rejected_via_check_host():
    scope = {"type": "http", "client": ("127.0.0.1", 1), "server": ("127.0.0.1", 8765)}
    allowed, reason = local_guard.check_host("", scope)
    assert allowed is False
    assert "Host" in reason


def test_allowed_hosts_env_extends_whitelist(monkeypatch):
    monkeypatch.setenv(local_guard.ENV_ALLOWED_HOSTS, "jichuang.lan:8765, myhost")
    assert "jichuang.lan" in local_guard.allowed_hosts()
    assert "myhost" in local_guard.allowed_hosts()
    assert local_guard.host_is_allowed("jichuang.lan:8765") is True


# -------------------------------------------------------------- Origin 校验


def test_foreign_origin_write_is_rejected():
    with _client(_build_app()) as client:
        response = client.post(
            "/probe",
            headers={"origin": "http://evil.example.com", "host": "127.0.0.1:8765"},
        )
    assert response.status_code == 403
    body = response.json()
    assert body["status"] == "forbidden"
    assert body["access"]["mode"] == "host-guard"


def test_local_origin_write_is_allowed():
    for origin in ("http://127.0.0.1:8765", "http://localhost:8765"):
        with _client(_build_app()) as client:
            response = client.post("/probe", headers={"origin": origin})
        assert response.status_code == 200, origin


def test_null_origin_write_is_rejected():
    """file:// 与沙箱 iframe 会发 Origin: null，不属于本机页面。"""
    with _client(_build_app()) as client:
        response = client.post("/probe", headers={"origin": "null"})
    assert response.status_code == 403


def test_cross_site_fetch_metadata_write_is_rejected():
    with _client(_build_app()) as client:
        response = client.post("/probe", headers={"sec-fetch-site": "cross-site"})
    assert response.status_code == 403


def test_read_requests_are_not_origin_checked():
    """只读 GET 不加 Origin 限制：浏览器侧由同源策略/CORS 负责，避免误伤。"""
    with _client(_build_app()) as client:
        response = client.get("/probe", headers={"origin": "http://evil.example.com"})
    assert response.status_code == 200


def test_same_site_fetch_metadata_write_is_allowed():
    with _client(_build_app()) as client:
        response = client.post("/probe", headers={"sec-fetch-site": "same-origin"})
    assert response.status_code == 200


def test_optional_client_header_mode(monkeypatch):
    monkeypatch.setenv(local_guard.ENV_REQUIRE_CLIENT_HEADER, "1")
    with _client(_build_app()) as client:
        missing = client.post("/probe")
        present = client.post(
            "/probe", headers={local_guard.CLIENT_HEADER: local_guard.CLIENT_HEADER_VALUE}
        )
    assert missing.status_code == 403
    assert present.status_code == 200


# ------------------------------------------------------- 绑定地址与策略快照


def test_network_exposed_bind_skips_host_check():
    """运营者显式绑到 0.0.0.0 时不再校验 Host（该场景由 token 模式负责）。"""
    scope = {"type": "http", "client": ("192.168.1.9", 5000), "server": ("0.0.0.0", 8765)}
    allowed, _reason = local_guard.check_host("foo.lan:8765", scope)
    assert allowed is True


def test_loopback_bind_is_enforced():
    scope = {"type": "http", "client": ("192.168.1.9", 5000), "server": ("127.0.0.1", 8765)}
    allowed, _reason = local_guard.check_host("foo.lan:8765", scope)
    assert allowed is False


def test_in_process_transport_is_treated_as_local():
    scope = {"type": "http", "client": ("testclient", 1), "server": ("testserver", 80)}
    assert local_guard._is_in_process_transport(scope) is True
    assert local_guard.check_host("testserver", scope)[0] is True
    # 合成主机名只在进程内测试传输下等价于本机，真实连接带 testserver 仍拒绝
    real = {"type": "http", "client": ("203.0.113.9", 1), "server": ("127.0.0.1", 8765)}
    assert local_guard.check_host("testserver", real)[0] is False


def test_describe_policy_has_no_request_data():
    policy = local_guard.describe_policy()
    assert policy["write_origin_checked"] is True
    assert "127.0.0.1" in policy["allowed_hosts"]
    assert policy["require_client_header"] is False


# ------------------------------------------------- 真实应用上的端到端验证


def test_real_app_blocks_rebinding_on_read_endpoint():
    """真实应用：Host 为外部域名时 /api/health 也不可达（R1 实测为 200）。"""
    real_app = _guarded_real_app()
    with _client(real_app) as client:
        blocked = client.get("/api/health", headers={"host": "evil.example.com"})
        allowed = client.get("/api/health", headers={"host": "127.0.0.1:8765"})
    assert blocked.status_code == 421
    assert allowed.status_code in (200, 503)


def test_real_app_rejects_foreign_origin_write_before_validation():
    """R1 实测：POST /api/jobs + 外部 Origin 返回 422（请求已进业务层）；现在应 403。"""
    real_app = _guarded_real_app()
    with _client(real_app) as client:
        response = client.post(
            "/api/jobs",
            headers={"origin": "http://evil.example.com", "host": "127.0.0.1:8765"},
            json={},
        )
    assert response.status_code == 403
    assert response.json()["status"] == "forbidden"


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(pytest.main([__file__, "-q"]))

def test_wildcard_allowed_hosts_is_ignored_and_loudly_reported(monkeypatch):
    """白名单里的通配地址等于关闭防护，必须忽略并产生告警。"""
    monkeypatch.setenv(local_guard.ENV_ALLOWED_HOSTS, "*,0.0.0.0,myhost.local")

    hosts = local_guard.allowed_hosts()
    assert "myhost.local" in hosts
    assert "*" not in hosts
    assert "0.0.0.0" not in hosts

    warnings = local_guard.policy_warnings()
    assert any("*" in item for item in warnings), warnings
    assert any("0.0.0.0" in item for item in warnings), warnings


def test_describe_policy_reports_enforced_on_loopback():
    scope = {
        "server": ("127.0.0.1", 8765),
        "client": ("127.0.0.1", 50000),
        "headers": [],
    }
    policy = local_guard.describe_policy(scope)

    assert policy["enforced"] is True
    assert policy["status"] == "ok"
    assert policy["bind_host"] == "127.0.0.1"
    assert "127.0.0.1" in policy["allowed_hosts"]


def test_describe_policy_marks_disabled_when_bound_to_wildcard():
    """绑 0.0.0.0 时本层放行，健康检查必须能看出防护已降级。"""
    scope = {
        "server": ("0.0.0.0", 8765),
        "client": ("127.0.0.1", 50000),
        "headers": [],
    }
    policy = local_guard.describe_policy(scope)

    assert policy["enforced"] is False
    assert policy["status"] == "degraded"


def test_describe_policy_explains_why_guard_is_disabled():
    """R4-07：enforced=False 时必须给出可读原因，而不是只留一个布尔值。"""
    scope = {"server": ("0.0.0.0", 8765), "client": ("10.0.0.9", 50000), "headers": []}

    policy = local_guard.describe_policy(scope)

    assert policy["enforced"] is False
    assert policy["warnings"], "未强制时必须解释「为什么没强制、缺什么前提、风险是什么」"
    text = " ".join(policy["warnings"])
    assert "0.0.0.0" in text, text          # 为什么没强制
    assert "127.0.0.1" in text, text        # 恢复方式
    assert "token" in text.lower(), text    # 对外暴露时的替代前提
    assert "放行" in text, text             # 风险描述


def test_invalid_allowed_hosts_never_widen_the_whitelist(monkeypatch):
    """R4-07：通配/非本机地址/非法写法一律不生效，且逐项暴露驳回原因。"""
    bad_entries = [
        "*",
        "0.0.0.0",
        "1.2.3.4:8080",
        "192.168.1.10",
        "evil*.example.com",
        "http://x.local",
    ]
    monkeypatch.setenv(
        local_guard.ENV_ALLOWED_HOSTS, ",".join([*bad_entries, "good.local"])
    )

    hosts = local_guard.allowed_hosts()
    assert "good.local" in hosts
    for bad in bad_entries:
        assert bad not in hosts, f"非法条目 {bad!r} 不得进入白名单（会放宽防护）"

    policy = local_guard.describe_policy({"server": ("127.0.0.1", 8765), "headers": []})
    assert policy["status"] == "degraded"
    rejected = {item["entry"] for item in policy["invalid_allowed_hosts"]}
    assert set(bad_entries) <= rejected, rejected
    assert all(item["reason"] for item in policy["invalid_allowed_hosts"]), policy
    assert len(policy["warnings"]) >= len(bad_entries), policy["warnings"]


def test_port_qualified_hostname_is_accepted_but_warned(monkeypatch):
    """带端口的合法主机名可以生效（只看主机名），但必须显式告警而不是静默忽略。"""
    monkeypatch.setenv(local_guard.ENV_ALLOWED_HOSTS, "jichuang.lan:8765")

    assert "jichuang.lan" in local_guard.allowed_hosts()
    warnings = local_guard.policy_warnings()
    assert any("端口" in item for item in warnings), warnings


def test_loopback_numeric_hosts_are_allowed(monkeypatch):
    """合规条目不得被误判：本机地址与局域网名字都应正常放行。"""
    monkeypatch.setenv(local_guard.ENV_ALLOWED_HOSTS, "127.0.0.5,good.local")

    hosts = local_guard.allowed_hosts()
    assert {"127.0.0.5", "good.local"} <= set(hosts)
    assert local_guard.policy_warnings() == []
    assert local_guard.describe_policy({"headers": []})["status"] == "ok"
