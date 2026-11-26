"""scripts.doctor_ops.probes：doctor.py 拆分实现（R14 纯搬移）。"""

from __future__ import annotations

from typing import Any
from pathlib import Path
import importlib.metadata
import importlib.util
import os
import sqlite3
import sys
from scripts.doctor_ops.config import (
    CREATOR_COOKIE_KEYS,
)
from scripts.doctor_ops.paths import (
    ROOT,
)


def _read_schema_version(db: Path) -> int | None:
    """只读读取 schema_migrations 的最大版本；只读打开，避免触发写事务。"""
    uri = f"file:{db.resolve().as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True, timeout=10)
    try:
        exists = conn.execute(
            "SELECT name FROM sqlite_master"
            " WHERE type='table' AND name='schema_migrations'"
        ).fetchone()
        if not exists:
            return None
        value = conn.execute("SELECT max(version) FROM schema_migrations").fetchone()[0]
        return int(value) if value is not None else None
    finally:
        conn.close()


def _database_diagnostics(db: Path, required_tables: tuple[str, ...]) -> dict[str, Any]:
    """只读执行完整性/外键检查并核对必需表。"""
    uri = f"file:{db.resolve().as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True, timeout=10)
    try:
        integrity = str(conn.execute("PRAGMA integrity_check").fetchone()[0])
        violations = len(conn.execute("PRAGMA foreign_key_check").fetchall())
        existing = {
            str(row[0])
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
        chunks = _count_rows(conn, "chunks") if "chunks" in existing else None
        title_nodes = (
            _count_rows(conn, "title_nodes") if "title_nodes" in existing else None
        )
    finally:
        conn.close()
    missing = [name for name in required_tables if name not in existing]
    return {
        "integrity": integrity,
        "foreign_key_violations": violations,
        "missing_tables": missing,
        "chunks": chunks,
        "title_nodes": title_nodes,
    }


def _count_rows(conn: sqlite3.Connection, table: str) -> str:
    try:
        return str(conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0])
    except sqlite3.Error:
        return "未知"


def _count_rows_in_db(db: Path, table: str) -> str:
    try:
        conn = sqlite3.connect(f"file:{db.resolve().as_posix()}?mode=ro", uri=True)
        try:
            return _count_rows(conn, table)
        finally:
            conn.close()
    except sqlite3.Error:
        return "未知"


def _cookie_names(raw: str) -> set[str]:
    return {part.split("=", 1)[0].strip() for part in raw.split(";") if "=" in part}


def _cookie_file_info(path_text: str) -> dict[str, Any]:
    info: dict[str, Any] = {
        "path": path_text or None,
        "exists": False,
        "is_file": False,
        "readable": False,
        "size_bytes": None,
        "looks_macos_path": bool(path_text)
        and (
            path_text.startswith("/Users/")
            or path_text.startswith("/Volumes/")
            or path_text.startswith("/home/")
        ),
        "error": None,
    }
    if not path_text:
        return info
    path = Path(path_text)
    info["exists"] = path.exists()
    info["is_file"] = path.is_file()
    if info["is_file"]:
        info["size_bytes"] = path.stat().st_size
        try:
            with path.open("rb") as handle:
                handle.read(1)
            info["readable"] = True
        except OSError as exc:
            info["error"] = f"{type(exc).__name__}: {exc}"
    return info


def _playwright_browsers_dir() -> Path:
    override = os.getenv("PLAYWRIGHT_BROWSERS_PATH", "").strip()
    if override:
        return Path(override)
    if os.name == "nt":
        return Path(os.getenv("LOCALAPPDATA", str(Path.home()))) / "ms-playwright"
    return Path.home() / ".cache" / "ms-playwright"


def _venv_info() -> dict[str, Any]:
    """识别项目虚拟环境布局：.venv-win（Windows）优先于 .venv。"""
    active = sys.prefix != sys.base_prefix
    info: dict[str, Any] = {
        "active": active,
        "prefix": sys.prefix,
        "project_venv": None,
        "layout": "none",
    }
    windows_venv = ROOT / ".venv-win" / "Scripts" / "python.exe"
    legacy_windows = ROOT / ".venv" / "Scripts" / "python.exe"
    linux_venv = ROOT / ".venv" / "bin" / "python"
    if windows_venv.exists():
        info.update(project_venv=str(windows_venv), layout="windows-win")
    elif legacy_windows.exists():
        info.update(project_venv=str(legacy_windows), layout="windows")
    elif linux_venv.exists():
        info.update(project_venv=str(linux_venv), layout="linux")
    return info


def _publisher_flags(
    cookie_configured: bool, cookie_names: set[str]
) -> dict[str, Any]:
    """与 app/services/publisher.publisher_health 同口径计算发布能力。"""
    creator_cookie_ready = CREATOR_COOKIE_KEYS.issubset(cookie_names)
    playwright_installed = importlib.util.find_spec("playwright") is not None
    try:
        from app.config import settings

        enable_publish = settings.enable_xhs_publish
        sandbox = settings.sandbox_publish
        gray_mode = settings.gray_mode
    except Exception:  # noqa: BLE001 - 配置不可用时能力一律视为未就绪  # broad-except: 边界层，诊断工具边界：配置不可用时发布能力一律视为未就绪
        enable_publish = False
        sandbox = True
        gray_mode = ""
    publish_ready = (
        enable_publish
        and playwright_installed
        and not sandbox
        and gray_mode in ("", "publish")
        and creator_cookie_ready
    )
    return {
        "cookie_configured": cookie_configured,
        "creator_cookie_ready": creator_cookie_ready,
        "playwright_installed": playwright_installed,
        "publish_switch": enable_publish,
        "sandbox": sandbox,
        "gray_mode": gray_mode,
        "publish_ready": publish_ready,
    }
