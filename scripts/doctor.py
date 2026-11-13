"""运行前诊断：只读检查环境、依赖、路径、迁移版本与真实能力开关。

由 ``scripts/doctor.ps1``（``-Json`` / ``-Strict``）与 ``scripts/doctor.sh`` 调用。

退出码（结构化含义，便于 CI 与运维脚本判断）：

- ``0``：全部正常，真实采集/发布能力也已就绪；
- ``1``：存在阻断启动的错误（Python 版本、核心依赖、知识库缺失、数据目录不可写等）；
- ``2``：可启动，但存在警告（例如采集依赖缺失、Cookie 未配置、待迁移）；
- ``3``：``--strict`` 模式下真实采集或真实发布未就绪（能力降级，禁止进入真实灰度）。

输出约定：

- 默认输出中文表格化诊断；
- ``--json`` 只输出 UTF-8 JSON（不混入任何表格文本），字段见 ``build_payload``；
- 无论终端还是重定向文件，输出统一按 UTF-8 编码，修复 Windows GBK 乱码问题。
"""
from __future__ import annotations

import argparse
import importlib.metadata
import importlib.util
import json
import os
import platform
import re
import shutil
import socket
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

MIN_PYTHON = (3, 11)
APP_PORT = 8765
FORMAT = "jichuang.doctor/1"
TOOL = "doctor"

# 运行时核心依赖：import 名 -> 发行包名（用于读取版本）。
CORE_PACKAGES: tuple[tuple[str, str], ...] = (
    ("fastapi", "fastapi"),
    ("uvicorn", "uvicorn"),
    ("pydantic", "pydantic"),
    ("dotenv", "python-dotenv"),
    ("requests", "requests"),
    ("yaml", "PyYAML"),
    ("playwright", "playwright"),
    ("multipart", "python-multipart"),
)
# Spider_XHS 上游依赖（vendor/Spider_XHS/requirements.txt），只用于真实采集。
SPIDER_PACKAGES: tuple[tuple[str, str], ...] = (
    ("curl_cffi", "curl_cffi"),
    ("execjs", "PyExecJS"),
    ("loguru", "loguru"),
    ("retry", "retry"),
    ("openpyxl", "openpyxl"),
    ("aiohttp", "aiohttp"),
)
# 测试依赖不属于运行必需项，但缺失会让回归测试无法执行。
DEV_PACKAGES: tuple[tuple[str, str], ...] = (
    ("pytest", "pytest"),
    ("httpx2", "httpx2"),
)
# 与 app/services/publishing.py 的 GRAY_MODES 保持一致；doctor 保持轻量只读，
# 不 import 发布编排模块。tests/test_environment_contract.py 会断言两者一致。
GRAY_MODES = ("", "readonly", "publish")
# V2-0-04：默认只监听本机。这里只从启动脚本里解析事实，不 import / 不执行脚本。
START_SCRIPT_CANDIDATES = ("scripts/start.ps1", "start.bat")
LOOPBACK_HOSTS = {"127.0.0.1", "localhost", "::1"}
HOST_ARG_RE = re.compile(r"--host[=\s]+([0-9A-Za-z._:\-]+)")
PORT_ARG_RE = re.compile(r"--port[=\s]+(\d{1,5})")
CREATOR_COOKIE_KEYS = {"web_session", "access-token-creator.xiaohongshu.com"}
COOKIE_KEY_NAMES = {
    "web_session",
    "a1",
    "webId",
    "access-token-creator.xiaohongshu.com",
}

STATUS_PREFIX = {"ok": "[正常]", "warn": "[警告]", "error": "[错误]", "info": "[信息]"}


def configure_stdio() -> None:
    """统一标准流为 UTF-8，修复 Windows GBK 控制台/重定向乱码（P1-12）。"""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is None:
            continue
        try:
            reconfigure(encoding="utf-8", errors="replace")
        except (OSError, ValueError):
            continue


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _package_version(dist_name: str) -> str | None:
    try:
        return importlib.metadata.version(dist_name)
    except importlib.metadata.PackageNotFoundError:
        return None


def _installed_versions(
    packages: tuple[tuple[str, str], ...],
) -> dict[str, str | None]:
    return {name: _package_version(dist) for name, dist in packages}


class Report:
    """收集结构化检查项，并按模式输出人类可读文本或纯 JSON。"""

    def __init__(self) -> None:
        self.checks: list[dict[str, Any]] = []
        self.payload: dict[str, Any] = {}

    def add(
        self,
        check_id: str,
        status: str,
        message: str,
        details: dict[str, Any] | None = None,
    ) -> None:
        if status not in STATUS_PREFIX:
            raise ValueError(f"未知检查状态：{status}")
        self.checks.append(
            {
                "id": check_id,
                "status": status,
                "message": message,
                "details": details or {},
            }
        )

    def counts(self) -> dict[str, int]:
        counts = {"ok": 0, "warn": 0, "error": 0, "info": 0}
        for item in self.checks:
            counts[item["status"]] += 1
        counts["total"] = len(self.checks)
        return counts

    def print_human(self) -> None:
        for item in self.checks:
            print(f"{STATUS_PREFIX[item['status']]} {item['message']}")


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
    except Exception:  # noqa: BLE001 - 配置不可用时能力一律视为未就绪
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


def _parse_start_bind_sources(root: Path) -> dict[str, dict[str, Any]]:
    """从启动脚本解析 uvicorn 的 --host/--port；解析不到时保持 None。"""
    sources: dict[str, dict[str, Any]] = {}
    for relative in START_SCRIPT_CANDIDATES:
        path = root / relative
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        host_match = HOST_ARG_RE.search(text)
        port_match = PORT_ARG_RE.search(text)
        sources[relative] = {
            "host": host_match.group(1) if host_match else None,
            "port": int(port_match.group(1)) if port_match else None,
        }
    return sources


def _bind_info(root: Path) -> dict[str, Any]:
    """汇总启动脚本的绑定事实；解析不到时 host/port 统一写 unknown。"""
    sources = _parse_start_bind_sources(root)
    primary: tuple[str, dict[str, Any]] | None = None
    for relative in START_SCRIPT_CANDIDATES:
        item = sources.get(relative)
        if item and item.get("host") and item.get("port"):
            primary = (relative, item)
            break

    if primary is None:
        host: str | None = None
        port: int | None = None
        source = "unknown"
    else:
        source, item = primary
        host = str(item["host"])
        port = int(item["port"])

    if host is None:
        mode = "unknown"
    elif host in LOOPBACK_HOSTS or host.startswith("127."):
        mode = "loopback"
    else:
        mode = "non-loopback"
    return {
        "host": host if host is not None else "unknown",
        "port": port if port is not None else "unknown",
        "source": source,
        "mode": mode,
        "sources": sources,
    }


def _classify_bind(
    bind: dict[str, Any],
    *,
    access_mode: str,
    access_token_configured: bool,
    strict: bool,
) -> tuple[str, str]:
    """给绑定事实定级：--strict 下「非本机 + 未启用 token 模式」判为阻断错误。"""
    host = bind.get("host")
    port = bind.get("port")
    token_mode = access_mode == "token"
    if bind.get("mode") == "loopback":
        return "info", f"启动脚本绑定 {host}:{port}（仅本机）；访问模式={access_mode}"
    if bind.get("mode") == "unknown":
        return (
            "warn",
            "未能从启动脚本解析 --host/--port（bind=unknown），请人工确认只监听本机",
        )
    if token_mode:
        if not access_token_configured:
            return (
                "warn",
                f"启动脚本绑定 {host}:{port}（非本机）且 JICHUANG_ACCESS_MODE=token，"
                "但本地令牌为空：敏感操作会失败关闭，请设置 JICHUANG_ACCESS_TOKEN",
            )
        return (
            "warn",
            f"启动脚本绑定 {host}:{port}（非本机）；已启用 token 模式，"
            "请确认反向代理与防火墙边界",
        )
    status = "error" if strict else "warn"
    return status, (
        f"启动脚本绑定 {host}:{port}（非本机）且未启用 token 模式"
        "（JICHUANG_ACCESS_MODE != token）"
    )


def run_checks(strict: bool = False) -> Report:
    report = Report()
    payload: dict[str, Any] = {
        "tool": TOOL,
        "format": FORMAT,
        "generated_at": utc_now(),
        "project_root": str(ROOT),
        "environment": {},
        "dependencies": {},
        "playwright": {},
        "paths": {},
        "database": {},
        "capabilities": {},
        "port": {},
        "bind": {},
        "checks": report.checks,
    }
    report.payload = payload

    # ---------- Python / 虚拟环境 / SQLite ----------
    version_text = ".".join(str(part) for part in sys.version_info[:3])
    python_ok = sys.version_info >= MIN_PYTHON
    venv = _venv_info()
    sqlite_version = sqlite3.sqlite_version
    payload["environment"] = {
        "platform": platform.platform(),
        "python": {
            "version": version_text,
            "executable": sys.executable,
            "min_required": ".".join(str(part) for part in MIN_PYTHON),
            "ok": python_ok,
        },
        "venv": venv,
        "sqlite": {"version": sqlite_version, "module": "sqlite3"},
        "environment_variables": {
            "PYTHONUTF8": os.getenv("PYTHONUTF8"),
            "PYTHONIOENCODING": os.getenv("PYTHONIOENCODING"),
        },
    }
    if python_ok:
        report.add(
            "python.version", "ok", f"Python {version_text}（{sys.executable}）"
        )
    else:
        report.add(
            "python.version",
            "error",
            f"Python 版本过低：{version_text}，需要 "
            f"{'.'.join(str(part) for part in MIN_PYTHON)}+",
        )

    if venv["layout"] == "windows-win":
        report.add("python.venv", "ok", f"Windows 虚拟环境：{venv['project_venv']}")
    elif venv["layout"] == "windows":
        report.add("python.venv", "ok", f"虚拟环境：{venv['project_venv']}")
    elif venv["layout"] == "linux":
        report.add(
            "python.venv",
            "warn",
            f"检测到 {venv['project_venv']}（Linux/macOS 布局），Windows 下无法执行；"
            "当前使用的是系统 Python。请运行 scripts\\setup_windows.ps1 创建 .venv-win",
        )
    else:
        report.add(
            "python.venv",
            "warn",
            "未找到项目虚拟环境 .venv-win / .venv，当前使用系统 Python；"
            "如需可复现环境请运行 scripts\\setup_windows.ps1",
        )

    report.add(
        "sqlite.version",
        "ok",
        f"SQLite {sqlite_version}（Python sqlite3 模块）",
    )

    # ---------- 依赖 ----------
    core_versions = _installed_versions(CORE_PACKAGES)
    missing_core = [name for name, version in core_versions.items() if version is None]
    spider_versions = _installed_versions(SPIDER_PACKAGES)
    missing_spider = [
        name for name, version in spider_versions.items() if version is None
    ]
    dev_versions = _installed_versions(DEV_PACKAGES)
    missing_dev = [name for name, version in dev_versions.items() if version is None]
    payload["dependencies"] = {
        "core": {
            "required": [name for name, _ in CORE_PACKAGES],
            "missing": missing_core,
            "installed": core_versions,
        },
        "spider": {
            "required": [name for name, _ in SPIDER_PACKAGES],
            "missing": missing_spider,
            "installed": spider_versions,
            "requirements_file": str(ROOT / "vendor" / "Spider_XHS" / "requirements.txt"),
        },
        "dev": {
            "required": [name for name, _ in DEV_PACKAGES],
            "missing": missing_dev,
            "installed": dev_versions,
            "requirements_file": str(ROOT / "requirements-dev.txt"),
        },
    }
    if missing_core:
        report.add(
            "dependencies.core",
            "error",
            "核心依赖缺失：" + ", ".join(missing_core) + "（pip install -r requirements.txt）",
            {"missing": missing_core},
        )
    else:
        report.add(
            "dependencies.core",
            "ok",
            f"核心依赖完整（{len(CORE_PACKAGES)} 个）",
            {"versions": core_versions},
        )

    if missing_spider:
        report.add(
            "dependencies.spider",
            "warn",
            "Spider_XHS 依赖缺失："
            + ", ".join(missing_spider)
            + "（pip install -r vendor/Spider_XHS/requirements.txt）；采集通道不可用",
            {"missing": missing_spider},
        )
    else:
        report.add(
            "dependencies.spider",
            "ok",
            f"Spider_XHS 依赖完整（{len(SPIDER_PACKAGES)} 个）",
            {"versions": spider_versions},
        )

    if missing_dev:
        report.add(
            "dependencies.dev",
            "warn",
            "测试依赖缺失：" + ", ".join(missing_dev) + "（pip install -r requirements-dev.txt）",
            {"missing": missing_dev},
        )
    else:
        report.add(
            "dependencies.dev",
            "ok",
            f"测试依赖完整（{len(DEV_PACKAGES)} 个：pytest、httpx2）",
            {"versions": dev_versions},
        )

    # ---------- Playwright 浏览器 ----------
    playwright_installed = importlib.util.find_spec("playwright") is not None
    browsers_dir = _playwright_browsers_dir()
    chromium: str | None = None
    if not playwright_installed:
        report.add("playwright.browser", "warn", "Playwright 未安装，跳过浏览器检查")
        payload["playwright"] = {
            "package_installed": False,
            "version": None,
            "browsers_dir": str(browsers_dir),
            "chromium": None,
        }
    else:
        playwright_version = _package_version("playwright")
        if not browsers_dir.exists():
            report.add(
                "playwright.browser",
                "warn",
                f"Playwright 浏览器目录不存在：{browsers_dir}"
                "（python -m playwright install chromium）",
            )
        else:
            candidates = sorted(browsers_dir.glob("chromium*"))
            chromium = candidates[0].name if candidates else None
            if chromium:
                report.add(
                    "playwright.browser",
                    "ok",
                    f"Playwright Chromium 已安装：{chromium}",
                )
            else:
                report.add(
                    "playwright.browser",
                    "warn",
                    f"{browsers_dir} 下未找到 chromium"
                    "（python -m playwright install chromium）",
                )
        payload["playwright"] = {
            "package_installed": True,
            "version": playwright_version,
            "browsers_dir": str(browsers_dir),
            "chromium": chromium,
        }

    # ---------- 路径与数据目录 ----------
    try:
        from app.config import settings
    except Exception as exc:  # noqa: BLE001 - 配置无法加载时继续输出部分诊断
        report.add("config.load", "error", f"无法加载 app.config：{exc}")
        return report

    data_dir = settings.data_dir
    knowledge_db = settings.knowledge_db
    app_db = settings.app_db
    data_dir_info: dict[str, Any] = {
        "path": str(data_dir),
        "writable": False,
        "free_bytes": None,
        "error": None,
    }
    try:
        data_dir.mkdir(parents=True, exist_ok=True)
        probe = data_dir / ".doctor-write-probe"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink()
        data_dir_info["writable"] = True
        data_dir_info["free_bytes"] = shutil.disk_usage(data_dir).free
    except OSError as exc:
        data_dir_info["error"] = f"{type(exc).__name__}: {exc}"

    report.add("paths.root", "info", f"项目根目录：{settings.root}")
    report.add("paths.data_dir", "info", f"数据目录：{data_dir}")
    if data_dir_info["writable"]:
        report.add("paths.data_dir_writable", "ok", "数据目录可写")
    else:
        report.add(
            "paths.data_dir_writable",
            "error",
            f"数据目录不可写：{data_dir}（{data_dir_info['error']}）",
        )

    if not knowledge_db.exists():
        report.add(
            "paths.knowledge_db",
            "error",
            f"知识库不存在：{knowledge_db}（服务无法启动）",
        )
        knowledge_info = {"path": str(knowledge_db), "exists": False}
    else:
        chunks = _count_rows_in_db(knowledge_db, "chunks")
        titles = _count_rows_in_db(knowledge_db, "title_nodes")
        report.add(
            "paths.knowledge_db",
            "ok",
            f"知识库存在：{knowledge_db}（chunks={chunks}, title_nodes={titles}）",
        )
        knowledge_info = {
            "path": str(knowledge_db),
            "exists": True,
            "chunks": chunks,
            "title_nodes": titles,
        }

    cookie_file_info = _cookie_file_info(settings.xhs_cookie_file)
    payload["paths"] = {
        "root": str(settings.root),
        "data_dir": data_dir_info,
        "knowledge_db": knowledge_info,
        "app_db": str(app_db),
        "cookie_file": cookie_file_info,
        "browser_profile_dir": str(settings.browser_profile_dir),
        "xhs_login_profile_dir": str(settings.xhs_login_profile_dir),
    }
    report.add(
        "paths.browser_profile",
        "info",
        f"采集浏览器 Profile：{settings.browser_profile_dir}",
    )
    report.add(
        "paths.login_profile",
        "info",
        f"登录 Profile：{settings.xhs_login_profile_dir}",
    )
    for label, path in (
        ("采集/发布 Profile", settings.browser_profile_dir),
        ("登录 Profile", settings.xhs_login_profile_dir),
    ):
        if path.exists():
            report.add(f"paths.profile.{label}", "ok", f"{label} 已存在：{path}")
        else:
            report.add(
                f"paths.profile.{label}",
                "warn",
                f"{label} 不存在，首次使用时创建：{path}",
            )

    if cookie_file_info["path"] and not cookie_file_info["is_file"]:
        if cookie_file_info["looks_macos_path"]:
            report.add(
                "paths.cookie_file",
                "warn",
                "XHS_COOKIE_FILE 是 macOS/Linux 路径，Windows 下不可用："
                f"{cookie_file_info['path']}（请在 .env 中改为 Windows 路径或直接使用 XHS_COOKIES）",
            )
        else:
            report.add(
                "paths.cookie_file",
                "warn",
                "XHS_COOKIE_FILE 指向的文件不存在："
                f"{cookie_file_info['path']}（真实采集/发布不可用）",
            )
    elif cookie_file_info["path"] and not cookie_file_info["readable"]:
        report.add(
            "paths.cookie_file",
            "warn",
            f"XHS_COOKIE_FILE 不可读：{cookie_file_info['path']}"
            f"（{cookie_file_info['error']}）",
        )
    elif cookie_file_info["path"]:
        report.add(
            "paths.cookie_file",
            "ok",
            f"XHS_COOKIE_FILE 可读：{cookie_file_info['path']}"
            f"（{cookie_file_info['size_bytes']} 字节）",
        )

    # ---------- 数据库与迁移版本 ----------
    payload["database"] = {
        "exists": app_db.exists(),
        "path": str(app_db),
        "schema_version": None,
        "target_version": None,
        "migration_pending": None,
        "migration_status": "unknown",
        "integrity": None,
        "foreign_key_violations": None,
        "missing_tables": [],
    }
    try:
        from app.db import REQUIRED_TABLES, SCHEMA_VERSION
    except Exception as exc:  # noqa: BLE001 - app.db 无法导入属于阻断问题
        report.add("database.module", "error", f"无法加载 app.db：{exc}")
        REQUIRED_TABLES = ()
        SCHEMA_VERSION = None

    if SCHEMA_VERSION is not None:
        payload["database"]["target_version"] = SCHEMA_VERSION
        if not app_db.exists():
            report.add(
                "database.app_db",
                "ok",
                f"应用数据库尚未创建，首次启动时生成：{app_db}",
            )
            payload["database"]["migration_status"] = "missing"
        else:
            try:
                current = _read_schema_version(app_db)
                diagnostics = _database_diagnostics(app_db, REQUIRED_TABLES)
            except sqlite3.Error as exc:
                current = None
                diagnostics = {
                    "integrity": None,
                    "foreign_key_violations": None,
                    "missing_tables": [],
                    "error": f"{type(exc).__name__}: {exc}",
                }
            payload["database"].update(
                {
                    "schema_version": current,
                    "integrity": diagnostics["integrity"],
                    "foreign_key_violations": diagnostics["foreign_key_violations"],
                    "missing_tables": diagnostics["missing_tables"],
                }
            )
            report.add(
                "database.app_db",
                "ok",
                f"应用数据库存在：{app_db}（schema_version={current}）",
            )
            if current is None or current < SCHEMA_VERSION:
                payload["database"]["migration_pending"] = True
                payload["database"]["migration_status"] = "pending"
                report.add(
                    "database.migration",
                    "warn",
                    f"数据库待迁移：当前 schema_version={current}，目标 {SCHEMA_VERSION}；"
                    "请执行 python scripts\\migrate.py（显式迁移，自动备份 db+wal+shm）",
                )
            elif current > SCHEMA_VERSION:
                payload["database"]["migration_pending"] = False
                payload["database"]["migration_status"] = "ahead"
                report.add(
                    "database.migration",
                    "warn",
                    f"库内 schema_version={current} 高于代码目标 {SCHEMA_VERSION}："
                    "请确认是否使用了更新的代码或回滚了版本",
                )
            else:
                payload["database"]["migration_pending"] = False
                payload["database"]["migration_status"] = "current"
                report.add(
                    "database.migration",
                    "ok",
                    f"数据库迁移版本：{current}（与代码 SCHEMA_VERSION 一致）",
                )

            pending = (
                payload["database"]["migration_status"] == "pending"
            )
            if diagnostics["integrity"] == "ok" and not diagnostics["missing_tables"]:
                report.add("database.integrity", "ok", "数据库完整性检查：ok")
            elif diagnostics["integrity"] == "ok" and pending:
                # 待迁移库缺新表是正常中间态，迁移后再校验，不能误报为阻断错误。
                report.add(
                    "database.integrity",
                    "warn",
                    "数据库完整性：integrity=ok"
                    f"（待迁移补齐表：{', '.join(diagnostics['missing_tables'])}）",
                )
            else:
                report.add(
                    "database.integrity",
                    "error",
                    "数据库完整性检查失败："
                    f"integrity={diagnostics['integrity']}, "
                    f"缺少表={diagnostics['missing_tables']}",
                )
            if diagnostics["foreign_key_violations"]:
                report.add(
                    "database.foreign_keys",
                    "warn",
                    "数据库存在外键违规："
                    f"{diagnostics['foreign_key_violations']} 条"
                    "（执行 scripts\\migrate.py 校验，或从备份恢复）",
                )
            else:
                report.add("database.foreign_keys", "ok", "外键检查：无违规")

    # ---------- Cookie 与发布能力一致性 ----------
    try:
        raw_cookie = settings.xhs_cookies
        cookie_error = None
    except OSError as exc:
        raw_cookie = ""
        cookie_error = f"{type(exc).__name__}: {exc}"
    names = _cookie_names(raw_cookie)
    key_names = sorted(names & COOKIE_KEY_NAMES)
    cookie_configured = bool(raw_cookie)
    if cookie_configured:
        report.add(
            "credentials.cookie",
            "ok",
            f"小红书 Cookie 已配置（长度 {len(raw_cookie)}，"
            f"关键项 {', '.join(key_names) or '无'}）",
        )
    else:
        report.add(
            "credentials.cookie",
            "warn",
            f"小红书 Cookie 未配置（来源：{settings.xhs_cookie_file or 'XHS_COOKIES 为空'}）；"
            "采集与发布不可用",
        )
    if cookie_error:
        report.add("credentials.cookie_read", "warn", f"读取 Cookie 失败：{cookie_error}")

    publisher = _publisher_flags(cookie_configured, names)
    spider_ready = (
        not missing_spider
        and bool(settings.spider_dir.exists())
        and cookie_configured
    )
    collection_ready = spider_ready
    inconsistencies: list[str] = []
    if publisher["publish_switch"] and not cookie_configured:
        inconsistencies.append("ENABLE_XHS_PUBLISH=true 但 Cookie 未配置，真实发布不可用")
    if publisher["publish_switch"] and publisher["sandbox"]:
        inconsistencies.append(
            "ENABLE_XHS_PUBLISH=true 但当前是沙盒发布地址（不会访问真实站点）"
        )
    if publisher["publish_switch"] and not publisher["creator_cookie_ready"]:
        inconsistencies.append(
            "ENABLE_XHS_PUBLISH=true 但 Creator Cookie 关键项不完整"
            "（需要 web_session 与 access-token-creator.xiaohongshu.com）"
        )
    if not publisher["publish_switch"] and publisher["gray_mode"] == "publish":
        inconsistencies.append("XHS_GRAY_MODE=publish 但 ENABLE_XHS_PUBLISH=false")
    if publisher["gray_mode"] not in GRAY_MODES:
        inconsistencies.append(
            f"XHS_GRAY_MODE={publisher['gray_mode']!r} 不是合法灰度模式 {GRAY_MODES}"
        )
    # 注意：发布开关关闭时缺 Creator token 不是「不一致」，而是刻意的安全默认；
    # 这种情况下真实的未就绪原因由 capabilities.publish 单独说明，避免重复告警。

    payload["capabilities"] = {
        "cookie_configured": cookie_configured,
        "creator_cookie_ready": publisher["creator_cookie_ready"],
        "cookie_key_names": key_names,
        "spider_dir_exists": bool(settings.spider_dir.exists()),
        "spider_ready": spider_ready,
        "collection_ready": collection_ready,
        "publish_switch": publisher["publish_switch"],
        "sandbox": publisher["sandbox"],
        "gray_mode": publisher["gray_mode"],
        "playwright_ready": publisher["playwright_installed"],
        "publish_ready": publisher["publish_ready"],
        "inconsistencies": inconsistencies,
        "readiness": (
            "ready"
            if collection_ready and publisher["publish_ready"]
            else "degraded"
        ),
    }
    if collection_ready:
        # 「就绪」只代表本机前置条件（依赖 + Cookie 已配置）满足；
        # 登录态是否有效必须另做一次在线校验，不能在这里冒充已验证。
        report.add(
            "capabilities.collection",
            "ok",
            "真实采集前置条件就绪（依赖与 Cookie 已配置；"
            "登录态请用 scripts/verify_real_ready.py --online 验证）",
        )
    else:
        reasons = []
        if not cookie_configured:
            reasons.append("Cookie 未配置")
        if missing_spider:
            reasons.append("采集依赖缺失（" + ", ".join(missing_spider) + "）")
        if not settings.spider_dir.exists():
            reasons.append("vendor/Spider_XHS 不存在")
        report.add(
            "capabilities.collection",
            "warn",
            "真实采集能力：未就绪（" + "；".join(reasons or ["未知原因"]) + "）",
        )
    if publisher["publish_ready"]:
        report.add("capabilities.publish", "ok", "真实发布能力：就绪")
    else:
        reasons = []
        if not publisher["publish_switch"]:
            reasons.append("ENABLE_XHS_PUBLISH=false")
        if not publisher["creator_cookie_ready"]:
            reasons.append("Creator Cookie 未就绪")
        if publisher["sandbox"]:
            reasons.append("当前为沙盒发布地址")
        if not publisher["playwright_installed"]:
            reasons.append("Playwright 未安装")
        if publisher["gray_mode"] == "readonly":
            reasons.append("XHS_GRAY_MODE=readonly")
        report.add(
            "capabilities.publish",
            "warn",
            "真实发布能力：未就绪（" + "；".join(reasons or ["未知原因"]) + "）",
        )
    if inconsistencies:
        report.add(
            "capabilities.consistency",
            "warn",
            "发布开关与真实能力不一致：" + "；".join(inconsistencies),
            {"inconsistencies": inconsistencies},
        )
    else:
        report.add(
            "capabilities.consistency", "ok", "发布开关与真实能力一致"
        )
    report.add(
        "capabilities.flags",
        "info",
        f"ENABLE_XHS_PUBLISH={settings.enable_xhs_publish}，"
        f"XHS_GRAY_MODE={settings.gray_mode or '(空)'}，"
        f"ENABLE_SCHEDULER={settings.enable_scheduler}，"
        f"ENABLE_WEB_MODELS={settings.enable_web_models}，"
        f"PLAYWRIGHT_CHANNEL={settings.playwright_channel}",
    )

    # ---------- 启动脚本绑定事实（V2-0-04） ----------
    bind = _bind_info(ROOT)
    try:
        access_mode = settings.access_mode or "loopback"
        access_token_configured = bool(settings.access_token)
    except Exception:  # noqa: BLE001 - 配置不可用时按默认边界记录事实
        access_mode = "loopback"
        access_token_configured = False
    bind.update(
        {
            "access_mode": access_mode,
            "token_mode": access_mode == "token",
            "token_configured": access_token_configured,
        }
    )
    payload["bind"] = bind
    bind_status, bind_message = _classify_bind(
        bind,
        access_mode=access_mode,
        access_token_configured=access_token_configured,
        strict=strict,
    )
    report.add("bind", bind_status, bind_message)

    # ---------- 端口 ----------
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.5)
        busy = sock.connect_ex(("127.0.0.1", APP_PORT)) == 0
    payload["port"] = {"port": APP_PORT, "available": not busy}
    if busy:
        report.add(
            "port",
            "warn",
            f"端口 {APP_PORT} 已被占用（服务可能已启动），启动前请确认",
        )
    else:
        report.add("port", "ok", f"端口 {APP_PORT} 可用")

    return report


def build_payload(
    report: Report,
    *,
    args: argparse.Namespace,
    exit_code: int,
) -> dict[str, Any]:
    """把检查结果组装为稳定的 JSON 合同（tests/test_environment_contract.py 依赖）。"""
    counts = report.counts()
    payload = dict(report.payload)
    summary_status = "ok"
    if counts["error"]:
        summary_status = "failed"
    elif counts["warn"]:
        summary_status = "degraded"
    capabilities = payload.get("capabilities") or {}
    payload.update(
        {
            "mode": {"json": bool(args.json), "strict": bool(args.strict)},
            "checks": report.checks,
            "summary": {
                "ok": counts["ok"],
                "warn": counts["warn"],
                "error": counts["error"],
                "info": counts["info"],
                "total": counts["total"],
                "status": summary_status,
            },
            "readiness": {
                "collection_ready": bool(capabilities.get("collection_ready")),
                "publish_ready": bool(capabilities.get("publish_ready")),
                "real_publish_allowed": bool(capabilities.get("publish_ready")),
            },
            "exit_code": exit_code,
            "next_actions": _next_actions(payload, args),
        }
    )
    return payload


def _next_actions(payload: dict[str, Any], args: argparse.Namespace) -> list[str]:
    actions: list[str] = []
    database = payload.get("database") or {}
    dependencies = payload.get("dependencies") or {}
    capabilities = payload.get("capabilities") or {}
    venv = (payload.get("environment") or {}).get("venv") or {}
    if dependencies.get("core", {}).get("missing"):
        actions.append("安装运行依赖：pip install -r requirements.txt")
    if venv.get("layout") == "linux":
        actions.append(
            "Windows 下创建可复现环境：powershell -File scripts\\setup_windows.ps1"
        )
    if database.get("migration_status") == "pending":
        actions.append(
            "执行显式迁移（自动备份 db+wal+shm）：python scripts\\migrate.py"
        )
    if dependencies.get("spider", {}).get("missing"):
        actions.append(
            "安装采集依赖：powershell -File scripts\\setup_windows.ps1，"
            "或 pip install -r vendor\\Spider_XHS\\requirements.txt"
        )
    if not capabilities.get("cookie_configured"):
        actions.append(
            "配置小红书 Cookie：在 .env 中设置 XHS_COOKIES 或 XHS_COOKIE_FILE"
            "（模板见 .env.example，禁止提交到 Git）"
        )
    if capabilities.get("publish_switch") and not capabilities.get("publish_ready"):
        actions.append(
            "真实发布未就绪：保持 ENABLE_XHS_PUBLISH=false，"
            "补齐 Cookie/Creator 授权并完成闸门验证后再打开"
        )
    bind = payload.get("bind") or {}
    if bind.get("mode") == "non-loopback" and not bind.get("token_mode"):
        actions.append(
            "启动脚本绑定非本机地址且未启用 token 模式：改回 --host 127.0.0.1，"
            "或设置 JICHUANG_ACCESS_MODE=token 并配置 JICHUANG_ACCESS_TOKEN"
        )
    if args.strict and not (
        capabilities.get("collection_ready") and capabilities.get("publish_ready")
    ):
        actions.append(
            "严格模式判定真实采集/发布未就绪（退出码 3）：当前只允许沙盒与只读联调"
        )
    if not actions:
        actions.append("环境正常，可执行 scripts\\start.ps1 启动服务")
    return actions


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="即创运行前诊断：环境、依赖、路径、迁移版本与真实能力开关",
        epilog=(
            "退出码：0 正常；1 阻断错误；2 有警告但可启动；"
            "3 --strict 下真实采集/发布未就绪。"
            "JSON 重定向示例：python scripts\\doctor.py --json > doctor.json"
        ),
    )
    parser.add_argument(
        "--json", action="store_true", help="只输出 UTF-8 JSON，不混入表格文本"
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="严格模式：真实采集或真实发布未就绪时返回非零退出码（3）",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    configure_stdio()
    args = _build_parser().parse_args(argv)
    report = run_checks(strict=args.strict)
    counts = report.counts()
    if counts["error"]:
        exit_code = 1
    elif args.strict and report.payload.get("capabilities"):
        capabilities = report.payload["capabilities"]
        if not (capabilities.get("collection_ready") and capabilities.get("publish_ready")):
            exit_code = 3
        elif counts["warn"]:
            exit_code = 2
        else:
            exit_code = 0
    elif counts["warn"]:
        exit_code = 2
    else:
        exit_code = 0

    payload = build_payload(report, args=args, exit_code=exit_code)
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return exit_code

    print("即创 · 运行前诊断")
    print("=" * 56)
    report.print_human()
    print("=" * 56)
    summary = payload["summary"]
    print(
        f"结果：正常 {summary['ok']} 项，警告 {summary['warn']} 项，"
        f"错误 {summary['error']} 项"
    )
    if exit_code == 1:
        print("存在阻断启动的问题，请先按上面的错误项修复。")
    elif exit_code == 3:
        print("严格模式：真实采集/发布未就绪，禁止进入真实灰度。")
    elif exit_code == 2:
        print("可启动，但部分能力受限；请按警告项确认影响范围。")
    else:
        print("环境正常。")
    for action in payload["next_actions"]:
        print(f"[下一步] {action}")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
