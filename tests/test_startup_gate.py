"""R12：启动门禁（`app/services/startup_gate.py`）的判定语义测试。

重点保证三件事：
- 阻塞项（BLOCK）与警告项（WARN）的边界清晰，且正常本机状态不会误判为阻塞；
- `from_health()` 只从 health 已采集的 probe 值派生，不引入端口/浏览器等新探测；
- 所有检查函数是纯函数式返回结构（`id/label/status/detail`），便于 CLI 与 health 共用。
"""

from __future__ import annotations

import socket
import sqlite3
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from app.services import startup_gate

BLOCK = startup_gate.BLOCK
WARN = startup_gate.WARN
PASS = startup_gate.PASS


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


# --- 解释器 / 依赖 / 知识库 ------------------------------------------------


def test_python_version_passes_on_supported_runtime() -> None:
    assert sys.version_info[:2] >= startup_gate.MIN_PYTHON
    result = startup_gate.check_python_version()
    assert result["status"] == PASS
    assert result["id"] == "python"


def test_missing_dependencies_block() -> None:
    result = startup_gate.check_dependencies(missing=["curl_cffi", "execjs"])
    assert result["status"] == BLOCK
    assert "curl_cffi" in result["detail"]


def test_present_dependencies_pass() -> None:
    result = startup_gate.check_dependencies(missing=[])
    assert result["status"] == PASS


def test_missing_knowledge_db_blocks(tmp_path: Path) -> None:
    result = startup_gate.check_knowledge_db(tmp_path / "no.sqlite")
    assert result["status"] == BLOCK


def test_existing_knowledge_db_passes(tmp_path: Path) -> None:
    db = tmp_path / "kb.sqlite"
    db.write_bytes(b"")
    assert startup_gate.check_knowledge_db(db)["status"] == PASS


# --- 数据目录 --------------------------------------------------------------


def test_writable_data_dir_passes(tmp_path: Path) -> None:
    result = startup_gate.check_data_dir(tmp_path)
    assert result["status"] == PASS
    # 探针文件不能残留
    assert not list(tmp_path.glob(".preflight-*.probe"))


def test_missing_data_dir_is_only_a_warning(tmp_path: Path) -> None:
    """首次启动会自动创建数据目录，不该因此阻止启动。"""
    result = startup_gate.check_data_dir(tmp_path / "brand-new")
    assert result["status"] == WARN


def test_data_dir_that_is_a_file_blocks(tmp_path: Path) -> None:
    blocker = tmp_path / "not-a-dir"
    blocker.write_text("x", encoding="utf-8")
    result = startup_gate.check_data_dir(blocker)
    assert result["status"] == BLOCK


def test_data_dir_probe_can_be_disabled(tmp_path: Path) -> None:
    result = startup_gate.check_data_dir(tmp_path, probe=False)
    assert result["status"] == PASS


# --- 数据库 / schema -------------------------------------------------------


def test_missing_database_is_only_a_warning(tmp_path: Path) -> None:
    result = startup_gate.check_database(tmp_path / "app.db")
    assert result["status"] == WARN


def test_readable_database_passes(tmp_path: Path) -> None:
    db = tmp_path / "app.db"
    with sqlite3.connect(db) as conn:
        conn.execute("CREATE TABLE t (id INTEGER PRIMARY KEY)")
    result = startup_gate.check_database(db)
    assert result["status"] == PASS


def test_corrupt_database_blocks(tmp_path: Path) -> None:
    db = tmp_path / "app.db"
    db.write_bytes(b"this is definitely not a sqlite database" * 8)
    result = startup_gate.check_database(db)
    assert result["status"] == BLOCK


@pytest.mark.parametrize(
    ("current", "target", "expected"),
    [
        (28, 28, PASS),
        (27, 28, BLOCK),  # 代码比库新：要先迁移
        (29, 28, BLOCK),  # 库比代码新：换匹配的代码版本
        (None, 28, WARN),  # 首次启动
    ],
)
def test_schema_version_states(current: int | None, target: int | None, expected: str) -> None:
    assert startup_gate.check_schema_version(current, target)["status"] == expected


# --- 登录态 ----------------------------------------------------------------


def test_login_missing_blocks() -> None:
    result = startup_gate.check_login(cookie_configured=False)
    assert result["status"] == BLOCK


def test_login_without_creator_cookie_is_warning() -> None:
    result = startup_gate.check_login(
        cookie_configured=True,
        creator_cookie_ready=False,
        publish_enabled=False,
    )
    assert result["status"] == WARN
    assert "Creator" in result["detail"]


def test_complete_login_passes() -> None:
    result = startup_gate.check_login(
        cookie_configured=True,
        creator_cookie_ready=True,
        publish_enabled=True,
    )
    assert result["status"] == PASS


# --- Playwright / 浏览器 ---------------------------------------------------


def test_missing_playwright_blocks() -> None:
    assert startup_gate.check_playwright(installed=False)["status"] == BLOCK


def test_missing_browser_executable_blocks(tmp_path: Path) -> None:
    result = startup_gate.check_browser(executable=str(tmp_path / "nope.exe"))
    assert result["status"] == BLOCK


def test_existing_browser_executable_passes(tmp_path: Path) -> None:
    exe = tmp_path / "chrome.exe"
    exe.write_bytes(b"")
    result = startup_gate.check_browser(executable=str(exe))
    assert result["status"] == PASS


# --- 端口 ------------------------------------------------------------------


def test_free_port_passes() -> None:
    assert startup_gate.check_port("127.0.0.1", _free_port())["status"] == PASS


def test_occupied_port_blocks() -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        sock.listen(1)
        port = int(sock.getsockname()[1])
        result = startup_gate.check_port("127.0.0.1", port)
    assert result["status"] == BLOCK
    assert str(port) in result["detail"]


# --- 汇总 / health 派生 ----------------------------------------------------


def test_summarize_separates_blocking_from_warnings() -> None:
    checks = [
        startup_gate._check("a", "A", PASS, "ok"),
        startup_gate._check("b", "B", WARN, "careful"),
    ]
    summary = startup_gate.summarize(checks)
    assert summary["ok"] is True
    assert summary["blocking"] == []
    assert len(summary["warnings"]) == 1

    checks.append(startup_gate._check("c", "C", BLOCK, "broken"))
    summary = startup_gate.summarize(checks)
    assert summary["ok"] is False
    assert [item["id"] for item in summary["blocking"]] == ["c"]
    assert summary["blocking"][0]["detail"] == "broken"


def _ready_values() -> dict[str, dict[str, object]]:
    return {
        "database": {"ok": True, "tables": 3, "path": "test.db", "reason": "SQLite 可读写"},
        "schema": {"current": 28, "target": 28, "applied": []},
        "spider": {"installed": True, "configured": True, "ready": True, "missing_dependencies": []},
        "publisher": {
            "playwright_installed": True,
            "cookie_configured": True,
            "creator_cookie_ready": True,
            "publish_enabled": True,
        },
    }


def test_from_health_all_ready(tmp_path: Path) -> None:
    summary = startup_gate.from_health(
        _ready_values(), settings_obj=SimpleNamespace(data_dir=tmp_path)
    )

    ids = {item["id"] for item in summary["checks"]}
    assert ids == {"python", "data_dir", "database", "schema", "login", "playwright"}
    # 端口与浏览器二进制只能由启动前的 CLI 检查，服务内的 health 不做这两项
    assert "port" not in ids and "browser" not in ids
    assert summary["ok"] is True
    assert summary["blocking"] == []


def test_from_health_reports_missing_login(tmp_path: Path) -> None:
    values = _ready_values()
    values["spider"] = {"installed": True, "configured": False, "ready": False}
    values["publisher"] = {
        "playwright_installed": True,
        "cookie_configured": False,
        "creator_cookie_ready": False,
        "publish_enabled": False,
    }

    summary = startup_gate.from_health(values, settings_obj=SimpleNamespace(data_dir=tmp_path))

    assert summary["ok"] is False
    assert any("登录态" in item["detail"] for item in summary["blocking"])


def test_from_health_reports_schema_drift(tmp_path: Path) -> None:
    values = _ready_values()
    values["schema"] = {"current": 27, "target": 28, "applied": []}

    summary = startup_gate.from_health(values, settings_obj=SimpleNamespace(data_dir=tmp_path))

    assert summary["ok"] is False
    assert [item["id"] for item in summary["blocking"]] == ["schema"]


def test_check_database_probe_shapes() -> None:
    assert startup_gate.check_database_probe({"ok": True, "tables": 7})["status"] == PASS
    blocked = startup_gate.check_database_probe({"ok": False, "reason": "文件已损坏"})
    assert blocked["status"] == BLOCK
    assert "文件已损坏" in blocked["detail"]


def test_checks_share_the_same_shape() -> None:
    for item in (
        startup_gate.check_python_version(),
        startup_gate.check_dependencies(missing=[]),
        startup_gate.check_login(cookie_configured=True, creator_cookie_ready=True, publish_enabled=True),
    ):
        assert set(item) == {"id", "label", "status", "detail"}
        assert item["status"] in {PASS, WARN, BLOCK}