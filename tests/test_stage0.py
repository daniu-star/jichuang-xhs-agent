"""阶段 0 验收测试：数据隔离、迁移版本与发布安全闸门。"""
from __future__ import annotations

import pytest

from app.config import settings
from app.db import SCHEMA_VERSION, init_db, schema_version
from app.services import publisher


def test_tests_never_touch_production_data_dir(test_data_dir):
    assert str(settings.data_dir) == test_data_dir
    assert settings.data_dir != settings.root / "data"


def test_schema_migrations_are_idempotent():
    init_db()
    first = schema_version()
    init_db()
    second = schema_version()
    assert first["current"] == SCHEMA_VERSION
    assert second == first


def test_migration_history_is_recorded():
    init_db()
    applied = schema_version()["applied"]
    assert applied
    for item in applied:
        assert {"version", "name", "applied_at"} <= set(item)
    assert [item["version"] for item in applied] == sorted(
        item["version"] for item in applied
    )


def test_publish_gate_blocks_when_disabled(monkeypatch):
    monkeypatch.setattr(
        publisher,
        "publisher_health",
        lambda: {
            "playwright_installed": True,
            "cookie_configured": True,
            "creator_cookie_ready": True,
            "publish_enabled": False,
            "headless": False,
            "channel": "chromium",
            "safety": "test",
        },
    )
    with pytest.raises(RuntimeError, match="发布功能尚未在本机配置中启用"):
        publisher.prepare_publish(1)


def test_health_reports_schema_version():
    from fastapi.testclient import TestClient

    from app.main import app

    with TestClient(app) as client:
        payload = client.get("/api/health").json()
    assert payload["schema"]["current"] == SCHEMA_VERSION
    assert payload["schema"]["target"] == SCHEMA_VERSION
