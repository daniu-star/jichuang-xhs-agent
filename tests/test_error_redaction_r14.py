"""R14：异常分支脱敏——返回给前端的错误文本不得带内部路径/SQL/上游原文。

覆盖三处真实泄漏点（R14 grep 表见报告）：
1. `health._probe` 与 `health.probe_database`：reason 只留异常类型名；
2. `health._schema_component`：版本不可解析时只留类型名；
3. `app/routes/publish.py::_recovery_error`：底层异常原文不原样外发。
"""

from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.routes import publish as publish_routes  # noqa: E402
from app.routes.common import client_error_text  # noqa: E402
from app.services import health  # noqa: E402

SECRET_PATH = r"D:\private\secret-db\jichuang.db"


def test_probe_keeps_only_exception_type(monkeypatch) -> None:
    def boom() -> dict:
        raise sqlite3.OperationalError(f"unable to open database file: {SECRET_PATH}")

    value, error = health._probe("database", boom, {"ok": False, "reason": "fallback"})

    assert value["ok"] is False
    assert error == "OperationalError"
    assert SECRET_PATH not in error
    assert "unable to open" not in error


def test_probe_database_hides_sqlite_text(monkeypatch) -> None:
    def broken(*args, **kwargs):  # noqa: ANN001, ANN002, ANN003
        raise sqlite3.OperationalError(f"unable to open database file: {SECRET_PATH}")

    monkeypatch.setattr(health, "connect", broken)

    value = health.probe_database()

    assert value["ok"] is False
    assert SECRET_PATH not in value["reason"]
    assert value["reason"] == "数据库不可读写：OperationalError"


def test_schema_component_hides_raw_values() -> None:
    component = health._schema_component(
        {"current": SECRET_PATH, "target": SECRET_PATH}, ""
    )

    assert component["state"] == health.NOT_READY
    assert SECRET_PATH not in component["reason"]
    assert "ValueError" in component["reason"]


class _FakeRecovery(Exception):
    """按 duck typing 模拟 `recovery_executor.RecoveryError` 的对外契约。"""

    error_type = "executor_failed"
    next_action = ""
    retry_after_seconds = 0
    http_status = 409


def test_recovery_error_never_echoes_internal_text() -> None:
    from fastapi.responses import JSONResponse

    response = publish_routes._recovery_error(_FakeRecovery(f"Traceback at {SECRET_PATH}"))

    assert isinstance(response, JSONResponse)
    body = json.loads(response.body)
    assert body["detail"] == "回收执行失败（详情见服务端日志）"
    assert body["error_type"] == "executor_failed"
    assert SECRET_PATH not in json.dumps(body, ensure_ascii=False)


def test_recovery_error_keeps_short_chinese_domain_message() -> None:
    response = publish_routes._recovery_error(_FakeRecovery("回收窗口已结束"))

    body = json.loads(response.body)
    assert body["detail"] == "回收窗口已结束"


def test_client_error_text_filters_internal_text() -> None:
    assert client_error_text(ValueError("任务不存在")) == "任务不存在"
    assert client_error_text(ValueError(SECRET_PATH)) == ""
    assert client_error_text(ValueError("x" * 400)) == ""
    assert client_error_text(ValueError("第一行\n第二行")) == ""
