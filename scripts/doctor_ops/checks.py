"""scripts.doctor_ops.checks：doctor.py 拆分实现（R14 纯搬移）。"""

from __future__ import annotations

from typing import Any
import importlib.metadata
import importlib.util
import os
import platform
import shutil
import socket
import sqlite3
import sys
from scripts.doctor_ops.config import (
    APP_PORT,
    COOKIE_KEY_NAMES,
    CORE_PACKAGES,
    DEV_PACKAGES,
    FORMAT,
    GRAY_MODES,
    MIN_PYTHON,
    SPIDER_PACKAGES,
    TOOL,
)
from scripts.doctor_ops.paths import (
    ROOT,
)
from scripts.doctor_ops.report import (
    Report,
    _installed_versions,
    _package_version,
    utc_now,
)
from scripts.doctor_ops.probes import (
    _cookie_file_info,
    _cookie_names,
    _count_rows_in_db,
    _database_diagnostics,
    _playwright_browsers_dir,
    _publisher_flags,
    _read_schema_version,
    _venv_info,
)
from scripts.doctor_ops.network import (
    _bind_info,
    _classify_bind,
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
    except Exception as exc:  # noqa: BLE001 - 配置无法加载时继续输出部分诊断  # broad-except: 边界层，诊断工具边界：配置加载失败已写入 report.add，继续输出部分诊断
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
    except Exception as exc:  # noqa: BLE001 - app.db 无法导入属于阻断问题  # broad-except: 边界层，诊断工具边界：app.db 导入失败已写入 report.add 并降级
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
    except Exception:  # noqa: BLE001 - 配置不可用时按默认边界记录事实  # broad-except: 边界层，诊断工具边界：配置不可用时按 loopback 事实记录，不中断诊断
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
