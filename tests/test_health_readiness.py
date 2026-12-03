"""V2-0-01 健康与就绪状态验收测试。

覆盖任务书 7.V2-0-01 的验收项：存活与就绪分离、旧字段兼容、
未配置 Cookie / 依赖缺失 / 数据库异常 / 知识库缺失 / 沙盒模式 / 真实模式，
以及运营门禁 insufficient 不得被转换成通过。
"""
from __future__ import annotations

import dataclasses
from datetime import datetime

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.config import settings
from app.db import SCHEMA_VERSION
from app.routers.health import router as health_router
from app.services import health


def _app() -> FastAPI:
    app = FastAPI()
    app.include_router(health_router)
    return app


def _client() -> TestClient:
    return TestClient(_app())


def _ready_probes(monkeypatch) -> None:
    """把六个能力都调成就绪，用于验证“真实模式整体 ready”。"""
    monkeypatch.setattr(
        health,
        "probe_database",
        lambda: {"ok": True, "path": "test.db", "tables": 32, "reason": "SQLite 可读写"},
    )
    monkeypatch.setattr(
        health,
        "probe_schema",
        lambda: {"current": SCHEMA_VERSION, "target": SCHEMA_VERSION, "applied": []},
    )
    monkeypatch.setattr(
        health,
        "probe_knowledge",
        lambda: {"ready": True, "chunks": 2175, "title_nodes": 90, "version": "V1.0"},
    )
    monkeypatch.setattr(
        health,
        "probe_spider",
        lambda: {
            "installed": True,
            "configured": True,
            "ready": True,
            "missing_dependencies": [],
            "proxy_mode": "direct",
        },
    )
    monkeypatch.setattr(
        health,
        "probe_publisher",
        lambda: {
            "playwright_installed": True,
            "cookie_configured": True,
            "creator_cookie_ready": True,
            "publish_enabled": True,
            "sandbox": False,
            "base_url": "https://www.xiaohongshu.com",
        },
    )
    monkeypatch.setattr(
        health,
        "probe_publish_accounts",
        lambda: {"status": "ok", "accounts": 2, "ready": 2},
    )
    monkeypatch.setattr(
        health,
        "probe_web_models",
        lambda: {"enabled": True, "playwright_installed": True, "providers": {}},
    )
    monkeypatch.setattr(
        health, "probe_engagement", lambda: {"ready": True, "stored_predictions": 0}
    )
    monkeypatch.setattr(
        health,
        "probe_ops_gate",
        lambda: {
            "all_passed": True,
            "failed": [],
            "insufficient": [],
            "conditions": [],
            "decision": "可以进入下一阶段并评估扩频",
        },
    )
    monkeypatch.setattr(
        health,
        "settings",
        dataclasses.replace(settings, publish_base_url="https://www.xiaohongshu.com"),
    )


def test_health_keeps_legacy_fields_and_adds_new_ones():
    with _client() as client:
        response = client.get("/api/health")
    assert response.status_code == 200
    payload = response.json()

    # 旧字段：app/static/app.js 的 loadHealth() 与 tests/test_stage0.py 依赖
    for key in ("status", "app", "schema", "rag", "xhs", "publisher", "web_models", "engagement"):
        assert key in payload, f"旧字段 {key} 丢失"
    assert payload["app"] == "即创"
    assert {"current", "target", "applied"} <= set(payload["schema"])
    assert "ready" in payload["rag"]
    for key in ("ready", "installed", "configured", "missing_dependencies", "proxy_mode"):
        assert key in payload["xhs"], key
    for key in ("playwright_installed", "cookie_configured", "creator_cookie_ready", "publish_enabled"):
        assert key in payload["publisher"], key
    assert "stored_predictions" in payload["engagement"]

    # 新增字段
    for key in (
        "status",
        "liveness",
        "readiness",
        "mode",
        "components",
        "blocking_reasons",
        "schema",
        "correlation_id",
    ):
        assert key in payload, f"新增字段 {key} 缺失"
    assert payload["status"] in {"ready", "degraded", "not_ready"}
    assert payload["mode"] in {"real", "sandbox", "offline"}
    assert payload["liveness"]["alive"] is True
    assert isinstance(payload["readiness"], dict)
    assert payload["readiness"]["status"] == payload["status"]
    assert set(payload["components"]) == {
        "database",
        "knowledge",
        "schema",
        "spider",
        "publisher",
        # R14：可发布账号与 Cookie 就绪度（只给计数与状态枚举）。
        "publish_accounts",
        "ops_gate",
        # R3：本机防护策略作为第 7 个组件暴露，degraded 时进 blocking_reasons
        "local_guard",
        # R12：启动门禁作为第 8 个组件暴露（与 scripts/preflight.py --block-on-fail
        # 同一套判定，从上面已采集的 probe 值派生，不新增探测）。集合断言随之扩展，
        # 这是契约显式变更：组件数从 7 → 8。
        # 能力层：采集身份/风控/HTTP 观测的只读汇总（T2.1/T2.5）
        "xhs_capability",
        "preflight",
    }
    assert len(payload["correlation_id"]) == 32


def test_correlation_id_is_unique_per_request():
    with _client() as client:
        first = client.get("/api/health").json()["correlation_id"]
        second = client.get("/api/health").json()["correlation_id"]
    assert first != second


def test_liveness_never_touches_database_or_external_probe(monkeypatch):
    def _forbidden(*args, **kwargs):
        raise AssertionError("存活探针不应调用数据库或外部探测")

    monkeypatch.setattr(health, "_collect", _forbidden)
    with _client() as client:
        response = client.get("/api/health/live")
    assert response.status_code == 200
    body = response.json()
    assert body["alive"] is True and body["status"] == "alive"
    assert body["pid"] > 0
    assert body["python"]
    assert body["uptime_seconds"] >= 0


def test_without_cookie_live_passes_but_readiness_fails(monkeypatch):
    """验收：未配置 Cookie 时 live 通过、ready 不通过，且不返回笼统 ok。"""
    monkeypatch.setattr(
        health,
        "probe_spider",
        lambda: {
            "installed": True,
            "configured": False,
            "ready": False,
            "missing_dependencies": [],
            "proxy_mode": "direct",
        },
    )
    monkeypatch.setattr(
        health,
        "probe_publisher",
        lambda: {
            "playwright_installed": True,
            "cookie_configured": False,
            "creator_cookie_ready": False,
            "publish_enabled": True,
            "sandbox": False,
            "base_url": "https://www.xiaohongshu.com",
        },
    )
    monkeypatch.setattr(
        health,
        "settings",
        dataclasses.replace(settings, publish_base_url="https://www.xiaohongshu.com"),
    )
    with _client() as client:
        live = client.get("/api/health/live")
        ready = client.get("/api/health/ready")
        payload = client.get("/api/health").json()
    assert live.status_code == 200
    assert ready.status_code == 503
    body = ready.json()
    assert body["ready"] is False
    assert body["blocking_reasons"]
    assert any("Cookie" in reason for reason in body["blocking_reasons"])

    assert payload["status"] != "ready"
    assert payload["status"] != "ok"
    assert payload["xhs"]["ready"] is False
    assert payload["publisher"]["creator_cookie_ready"] is False
    assert payload["components"]["spider"]["state"] == "not_ready"
    assert payload["components"]["publisher"]["state"] == "not_ready"
    # 发布开关与真实能力不匹配时必须说明，而不是笼统失败
    assert "不匹配" in payload["components"]["publisher"]["reason"]


def test_missing_spider_dependency_is_not_ready(monkeypatch):
    monkeypatch.setattr(
        health,
        "probe_spider",
        lambda: {
            "installed": True,
            "configured": True,
            "ready": False,
            "missing_dependencies": ["curl_cffi", "execjs", "loguru"],
            "proxy_mode": "direct",
        },
    )
    with _client() as client:
        payload = client.get("/api/health").json()
        ready = client.get("/api/health/ready")
    component = payload["components"]["spider"]
    assert component["state"] == "not_ready"
    assert "curl_cffi" in component["reason"]
    assert ready.status_code == 503
    assert any("依赖缺失" in reason for reason in payload["blocking_reasons"])


def test_playwright_missing_marks_publisher_not_ready(monkeypatch):
    monkeypatch.setattr(
        health,
        "probe_publisher",
        lambda: {
            "playwright_installed": False,
            "cookie_configured": True,
            "creator_cookie_ready": True,
            "publish_enabled": True,
            "sandbox": False,
            "base_url": "https://www.xiaohongshu.com",
        },
    )
    payload = health.health_snapshot()
    assert payload["components"]["publisher"]["state"] == "not_ready"
    assert "Playwright" in payload["components"]["publisher"]["reason"]


def test_sandbox_mode_is_declared_and_never_claims_real_publish(monkeypatch):
    monkeypatch.setattr(
        health,
        "settings",
        dataclasses.replace(settings, publish_base_url="http://127.0.0.1:8899"),
    )
    monkeypatch.setattr(
        health,
        "probe_publisher",
        lambda: {
            "playwright_installed": True,
            "cookie_configured": False,
            "creator_cookie_ready": False,
            "publish_enabled": False,
            "sandbox": True,
            "base_url": "http://127.0.0.1:8899",
        },
    )
    with _client() as client:
        payload = client.get("/api/health").json()
        ready = client.get("/api/health/ready")
    assert payload["mode"] == "sandbox"
    publisher = payload["components"]["publisher"]
    assert publisher["state"] == "degraded"
    assert "沙盒" in publisher["reason"]
    assert payload["readiness"]["ready"] is False
    assert ready.status_code == 503
    blockers = health.publish_blocking_reasons()
    assert blockers


def test_database_probe_failure_is_not_ready(monkeypatch):
    def _boom() -> dict:
        raise RuntimeError("disk I/O error")

    monkeypatch.setattr(health, "probe_database", _boom)
    with _client() as client:
        live = client.get("/api/health/live")
        ready = client.get("/api/health/ready")
        payload = client.get("/api/health").json()
    assert live.status_code == 200
    assert ready.status_code == 503
    assert payload["status"] == "not_ready"
    component = payload["components"]["database"]
    assert component["state"] == "not_ready"
    # R14：探针 reason 只保留异常类型名（原文可能含库路径/SQL，只进日志）。
    # 断言强度不降：从「原文出现」改为「类型出现 + 原文不得出现」。
    assert "RuntimeError" in component["reason"]
    assert "disk I/O error" not in component["reason"]


def test_knowledge_missing_marks_overall_not_ready(monkeypatch):
    monkeypatch.setattr(
        health,
        "probe_knowledge",
        lambda: {"ready": False, "reason": "知识库数据库不存在"},
    )
    payload = health.health_snapshot()
    assert payload["components"]["knowledge"]["state"] == "not_ready"
    assert payload["status"] == "not_ready"
    assert "知识库" in " ".join(payload["blocking_reasons"])


def test_schema_mismatch_is_reported_as_blocking(monkeypatch):
    monkeypatch.setattr(
        health,
        "probe_schema",
        lambda: {"current": 8, "target": SCHEMA_VERSION, "applied": []},
    )
    payload = health.health_snapshot()
    component = payload["components"]["schema"]
    assert component["state"] == "not_ready"
    assert "迁移" in component["reason"]
    assert payload["status"] == "not_ready"


def test_all_capabilities_ready_yields_ready_and_200(monkeypatch):
    _ready_probes(monkeypatch)
    with _client() as client:
        payload = client.get("/api/health")
        ready = client.get("/api/health/ready")
    assert ready.status_code == 200
    assert ready.json()["ready"] is True
    body = payload.json()
    assert body["status"] == "ready"
    assert body["mode"] == "real"
    assert body["blocking_reasons"] == []
    assert all(item["state"] == "ready" for item in body["components"].values())
    assert health.publish_blocking_reasons() == []


def test_ops_gate_insufficient_is_not_treated_as_pass(monkeypatch):
    _ready_probes(monkeypatch)
    monkeypatch.setattr(
        health,
        "probe_ops_gate",
        lambda: {
            "all_passed": False,
            "failed": [],
            "insufficient": ["no_duplicate", "metrics_sound"],
            "conditions": [],
            "decision": "暂不扩大任务范围：no_duplicate、metrics_sound 缺少样本，尚未证明稳定",
        },
    )
    with _client() as client:
        payload = client.get("/api/health").json()
        ready = client.get("/api/health/ready")
    gate = payload["components"]["ops_gate"]
    assert gate["state"] == "not_ready"
    assert gate["gate_state"] == "insufficient"
    assert gate["gate"]["insufficient"] == ["no_duplicate", "metrics_sound"]
    assert payload["status"] != "ready"
    assert payload["readiness"]["ready"] is False
    assert ready.status_code == 503
    assert any("insufficient" in reason for reason in payload["blocking_reasons"])


def test_ops_gate_fail_marks_overall_not_ready(monkeypatch):
    _ready_probes(monkeypatch)
    monkeypatch.setattr(
        health,
        "probe_ops_gate",
        lambda: {
            "all_passed": False,
            "failed": ["p0_passed"],
            "insufficient": [],
            "conditions": [],
            "decision": "暂不扩大任务范围：p0_passed 未通过",
        },
    )
    payload = health.health_snapshot()
    assert payload["status"] == "not_ready"
    assert payload["components"]["ops_gate"]["gate_state"] == "fail"


def test_publish_blocking_reasons_returns_explicit_cause(monkeypatch):
    monkeypatch.setattr(
        health,
        "probe_publisher",
        lambda: {
            "playwright_installed": True,
            "cookie_configured": False,
            "creator_cookie_ready": False,
            "publish_enabled": True,
            "sandbox": False,
            "base_url": "https://www.xiaohongshu.com",
        },
    )
    reasons = health.publish_blocking_reasons()
    assert reasons
    assert any("Cookie" in reason for reason in reasons)


def test_checked_at_is_iso8601(monkeypatch):
    payload = health.health_snapshot()
    parsed = datetime.fromisoformat(payload["checked_at"])
    assert parsed.tzinfo is not None
    assert datetime.fromisoformat(payload["liveness"]["started_at"]).tzinfo is not None


def test_health_probes_use_isolated_temporary_data_dir(test_data_dir):
    """自证：健康探测指向 conftest 建的临时数据目录，不触碰真实 data/。"""
    assert str(settings.data_dir) == test_data_dir
    assert str(settings.app_db.parent) == test_data_dir
    assert settings.app_db != settings.root / "data" / "jichuang.db"
    payload = health.health_snapshot()
    assert payload["components"]["database"]["reason"]


def test_health_exposes_credential_source_from_env(monkeypatch):
    """R4-09：环境变量优先会绕开 DPAPI，必须在健康检查里可见。"""
    monkeypatch.setenv("XHS_COOKIES", "a1=probe; web_session=probe")

    payload = health.health_snapshot()

    assert payload["credential_source"] == "env_unencrypted"
    assert payload["credentials"]["source"] == "env_unencrypted"
    assert "环境变量" in payload["credentials"]["warning"]
    assert payload["components"]["spider"]["credential_source"] == "env_unencrypted"
    assert "未加密" in payload["components"]["spider"]["reason"]


def test_health_exposes_credential_source_from_dpapi_file(monkeypatch, tmp_path):
    """文件路径下应显示 dpapi，证明凭证没有走环境变量。"""
    from app.services import secret_store

    if not secret_store.protection_available():
        pytest.skip("非 Windows 平台没有 DPAPI，该用例不适用")

    path = tmp_path / "xhs_cookies.txt"
    path.write_text(secret_store.protect("a1=probe; web_session=probe"), encoding="utf-8")
    monkeypatch.delenv("XHS_COOKIES", raising=False)
    original = settings.xhs_cookie_file
    object.__setattr__(settings, "xhs_cookie_file", str(path))
    try:
        payload = health.health_snapshot()
    finally:
        object.__setattr__(settings, "xhs_cookie_file", original)

    assert payload["credential_source"] == "dpapi"
    assert payload["credentials"]["encryption_available"] is True
    assert "warning" not in payload["credentials"]


def test_publish_accounts_component_reports_counts_without_credentials(monkeypatch):
    """R14：可发布账号组件只给计数，不露昵称/路径/Cookie；非发布角色不算账号。"""
    from app.services import publish_accounts

    monkeypatch.setattr(
        publish_accounts,
        "list_accounts",
        lambda: [
            {"key": "browser-a", "display_name": "昵称 A", "roles": ["publish"]},
            {"key": "browser-b", "display_name": "昵称 B", "roles": ["publish"]},
            {"key": "browser-c", "display_name": "昵称 C", "roles": ["collection"]},
        ],
    )
    monkeypatch.setattr(
        publish_accounts,
        "load_cookie_items",
        lambda key: [{"name": "a1", "value": "cookie-secret"}] if key != "browser-b" else [],
    )

    probe = health.probe_publish_accounts()

    assert probe == {"status": "ok", "accounts": 2, "ready": 1}
    component = health._publish_accounts_component(probe, "")
    assert component["state"] == "ready"
    assert component["accounts"] == 2 and component["ready"] == 1
    rendered = repr(component)
    assert "昵称" not in rendered
    assert "browser-a" not in rendered
    assert "cookie-secret" not in rendered

    # 只有采集角色账号时，可发布账号为 0 → degraded（不是 missing：账号是存在的）
    monkeypatch.setattr(
        publish_accounts,
        "list_accounts",
        lambda: [{"key": "browser-c", "display_name": "昵称 C", "roles": ["collection"]}],
    )
    probe = health.probe_publish_accounts()
    assert probe == {"status": "degraded", "accounts": 0, "ready": 0}
    assert health._publish_accounts_component(probe, "")["state"] == "degraded"


def test_publish_accounts_missing_is_degraded_not_not_ready(monkeypatch, tmp_path):
    """缺账号是可后配的状态：组件 degraded，整体只降级、不判 not_ready。"""
    from app.services import publish_accounts

    monkeypatch.setattr(publish_accounts, "list_accounts", lambda: [])
    monkeypatch.setattr(publish_accounts, "_root", lambda: tmp_path)

    probe = health.probe_publish_accounts()

    assert probe == {"status": "missing", "accounts": 0, "ready": 0}
    component = health._publish_accounts_component(probe, "")
    assert component["state"] == "degraded"
    assert component["state"] != "not_ready"


def test_publish_accounts_read_failure_is_unknown_and_logged(
    monkeypatch, tmp_path, caplog
):
    """索引存在却读不出来是读失败：记 WARNING、状态 unknown，且不泄漏路径。"""
    from app.services import publish_accounts

    (tmp_path / "index.json").write_text("{broken", encoding="utf-8")
    monkeypatch.setattr(publish_accounts, "list_accounts", lambda: [])
    monkeypatch.setattr(publish_accounts, "_root", lambda: tmp_path)

    with caplog.at_level("WARNING", logger="app.services.health"):
        probe = health.probe_publish_accounts()

    assert probe == {"status": "unknown", "accounts": 0, "ready": 0}
    assert "发布账号" in caplog.text
    component = health._publish_accounts_component(probe, "")
    assert component["state"] == "degraded"
    assert str(tmp_path) not in component["reason"]
