"""启动门禁（startup gate）：把「这台机器现在能不能启动」变成可判定的结论。

两个消费者共用同一套检查项与判定口径：

- ``scripts/preflight.py --block-on-fail``：启动前一次性门禁，存在阻塞项即 ``exit 2``；
- ``/api/health`` 的第 8 个组件 ``preflight``：进程内复查，不通过时 ``/ready`` 返回 503。

检查项尽量复用既有实现，不另起一套探测：数据库与表结构版本取自 :mod:`app.db`
（``schema_version()`` / ``SCHEMA_VERSION``），登录态、Playwright 与浏览器通道取自
:func:`app.services.publisher.publisher_health` 的同一套判定口径，采集依赖与解释器
版本沿用 ``scripts/preflight.py`` 原有的 ``importlib.util.find_spec`` 探测方式。

本模块只做判定、不做修复。唯一副作用是 :func:`check_data_dir` 会在数据目录里写一个
随即删除的空探针文件——``os.access`` 在 Windows 上对 ACL/只读属性不可靠，只有真正
落一次盘才能回答「启动后能不能写库」。
"""

from __future__ import annotations

import errno
import importlib.util
import logging
import os
import shutil
import socket
import sqlite3
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Callable

LOGGER = logging.getLogger(__name__)

PASS = "pass"
WARN = "warn"
BLOCK = "block"

MIN_PYTHON = (3, 11)
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8765

# 采集依赖：与 scripts/preflight.py 的历史口径保持一致（不 import 连接器本身，
# 避免「缺依赖时连检查脚本都起不来」）。
SPIDER_DEPENDENCIES = ("curl_cffi", "execjs", "loguru")

_BROWSERS_PATH_ENV = "PLAYWRIGHT_BROWSERS_PATH"
_CHROMIUM_PREFIXES = ("chromium-", "chromium_headless_shell-")

# 健康检查会被前端轮询，数据目录探针按目录缓存一小段时间，避免每次就绪探测都写盘。
_DATA_DIR_TTL_SECONDS = 60.0
_data_dir_cache: dict[str, tuple[float, dict[str, Any]]] = {}


def _check(check_id: str, label: str, status: str, detail: str) -> dict[str, Any]:
    return {"id": check_id, "label": label, "status": status, "detail": detail}


# --- 单项检查 -----------------------------------------------------------


def check_python_version() -> dict[str, Any]:
    current = tuple(sys.version_info[:2])
    wanted = f"{MIN_PYTHON[0]}.{MIN_PYTHON[1]}"
    running = f"{current[0]}.{current[1]}"
    if current >= MIN_PYTHON:
        return _check("python", "Python 版本", PASS, f"{running}（要求 {wanted}+）")
    return _check(
        "python",
        "Python 版本",
        BLOCK,
        f"{running} 低于要求的 {wanted}：请改用项目自带的 Python 解释器启动",
    )


def check_dependencies(missing: list[str] | None = None) -> dict[str, Any]:
    """采集依赖是否可导入。默认按 :data:`SPIDER_DEPENDENCIES` 现场探测。"""
    if missing is None:
        missing = [
            name for name in SPIDER_DEPENDENCIES if importlib.util.find_spec(name) is None
        ]
    if not missing:
        return _check("dependencies", "采集依赖", PASS, "采集依赖齐全")
    return _check(
        "dependencies",
        "采集依赖",
        BLOCK,
        "缺少采集依赖：" + "、".join(missing) + "（执行 pip install -r requirements.txt）",
    )


def check_knowledge_db(path: Path | str) -> dict[str, Any]:
    target = Path(path)
    if not target.exists():
        return _check(
            "knowledge",
            "知识库",
            BLOCK,
            f"知识库不存在：{target}（请先完成知识库初始化）",
        )
    if not target.is_file():
        return _check("knowledge", "知识库", BLOCK, f"知识库路径不是文件：{target}")
    return _check("knowledge", "知识库", PASS, f"知识库就绪：{target}")


def check_data_dir(path: Path | str, *, probe: bool = True) -> dict[str, Any]:
    """数据目录是否可写。

    ``exist_ok`` 的语义：目录不存在不算失败——``app.db.connect()`` 首次启动会自动建目录。
    目录存在时必须真的写一个探针文件，才能证明「启动后建库/落盘不会失败」。
    """
    target = Path(path)
    try:
        if target.exists() and not target.is_dir():
            return _check(
                "data_dir",
                "数据目录",
                BLOCK,
                f"数据目录路径不是目录（被同名文件占用）：{target}",
            )
        if not target.is_dir():
            return _check(
                "data_dir",
                "数据目录",
                WARN,
                f"数据目录尚不存在（首次启动会自动创建）：{target}",
            )
    except OSError as exc:
        return _check("data_dir", "数据目录", BLOCK, f"无法访问数据目录：{exc}")
    if not probe:
        return _check("data_dir", "数据目录", PASS, f"数据目录存在：{target}")
    probe_path: Path | None = None
    try:
        handle = tempfile.NamedTemporaryFile(
            dir=str(target), prefix=".preflight-", suffix=".probe", delete=False
        )
        probe_path = Path(handle.name)
        handle.write(b"ok")
        handle.close()
    except OSError as exc:
        reason = exc.strerror or type(exc).__name__
        return _check("data_dir", "数据目录", BLOCK, f"数据目录不可写：{target}（{reason}）")
    finally:
        if probe_path is not None:
            try:
                probe_path.unlink(missing_ok=True)
            except OSError:  # 探针删不掉不影响判定，只是留一个 0 字节文件
                LOGGER.warning("启动门禁探针文件删除失败：%s", probe_path)
    return _check("data_dir", "数据目录", PASS, f"数据目录可写：{target}")


def check_database(path: Path | str) -> dict[str, Any]:
    target = Path(path)
    if not target.exists():
        return _check(
            "database",
            "数据库",
            WARN,
            f"数据库尚未创建（首次启动会自动建库）：{target}",
        )
    try:
        uri = f"file:{target.as_posix()}?mode=ro"
        conn = sqlite3.connect(uri, uri=True, timeout=2.0)
        try:
            conn.execute("SELECT 1").fetchone()
        finally:
            conn.close()
    except sqlite3.Error as exc:
        return _check("database", "数据库", BLOCK, f"数据库无法只读打开：{exc}")
    return _check("database", "数据库", PASS, f"数据库可读：{target}")


def check_schema_version(current: int | None, target: int | None) -> dict[str, Any]:
    """表结构版本必须与代码一致。

    低于代码 → 需要显式迁移；高于代码 → 代码比库旧（回滚或换机器常见），
    两者都不能启动，否则运行期会撞到缺列/多列。
    """
    if target is None:
        return _check("schema", "表结构版本", WARN, "代码未声明表结构版本")
    if current is None:
        return _check(
            "schema",
            "表结构版本",
            WARN,
            f"数据库尚未记录表结构版本（首次启动会初始化到 v{target}）",
        )
    if int(current) < int(target):
        return _check(
            "schema",
            "表结构版本",
            BLOCK,
            f"数据库 v{current} 低于代码 v{target}：请先执行 scripts/migrate_db.py 完成迁移",
        )
    if int(current) > int(target):
        return _check(
            "schema",
            "表结构版本",
            BLOCK,
            f"数据库 v{current} 高于代码 v{target}：数据库比代码新，请换用匹配的代码版本启动",
        )
    return _check("schema", "表结构版本", PASS, f"表结构版本一致：v{current}")


def check_login(
    *,
    cookie_configured: bool,
    creator_cookie_ready: bool = False,
    publish_enabled: bool = False,
) -> dict[str, Any]:
    """登录态分两级：采集登录态缺失是阻塞；创作端（发布）不完整只降级为警告。

    发布开关默认关闭是本产品的安全默认值，不能因此拒绝启动；同理 Creator Cookie
    不完整只意味着「真实发布不可用」，采集与本机生成仍然可用。
    """
    if not cookie_configured:
        return _check(
            "login",
            "登录态",
            BLOCK,
            "登录态缺失：XHS_COOKIES 与 XHS_COOKIE_FILE 均为空，采集与发布都不可用",
        )
    if creator_cookie_ready and publish_enabled:
        return _check("login", "登录态", PASS, "采集与发布登录态均已就绪")
    missing: list[str] = []
    if not creator_cookie_ready:
        missing.append("Creator 登录态不完整")
    if not publish_enabled:
        missing.append("真实发布开关关闭")
    return _check(
        "login",
        "登录态",
        WARN,
        "采集登录态已配置；" + "、".join(missing) + "（采集与本机生成仍可用，发布不可用）",
    )


def check_playwright(installed: bool) -> dict[str, Any]:
    if installed:
        return _check("playwright", "Playwright", PASS, "Playwright 已安装")
    return _check(
        "playwright",
        "Playwright",
        BLOCK,
        "Playwright 未安装：发布与网页模型不可用（执行 pip install playwright 后"
        "再运行 python -m playwright install chromium）",
    )


def _browser_roots() -> list[Path]:
    roots: list[Path] = []
    override = os.environ.get(_BROWSERS_PATH_ENV)
    if override:
        roots.append(Path(override))
    local_appdata = os.environ.get("LOCALAPPDATA")
    if local_appdata:
        roots.append(Path(local_appdata) / "ms-playwright")
    home = Path.home()
    roots.append(home / ".cache" / "ms-playwright")
    roots.append(home / "Library" / "Caches" / "ms-playwright")
    return roots


def find_chromium(*, channel: str = "", executable: str = "") -> Path | None:
    """定位浏览器可执行文件/安装目录；找不到返回 ``None``（由调用方判定阻塞）。"""
    if executable:
        candidate = Path(executable).expanduser()
        return candidate if candidate.exists() else None
    channel = (channel or "chromium").strip()
    if channel not in ("chromium", ""):
        found = shutil.which(channel)
        if found:
            return Path(found)
        for base in (
            os.environ.get("PROGRAMFILES", ""),
            os.environ.get("PROGRAMFILES(X86)", ""),
            os.environ.get("LOCALAPPDATA", ""),
        ):
            if not base:
                continue
            candidate = Path(base) / "Google" / "Chrome" / "Application" / "chrome.exe"
            if candidate.exists():
                return candidate
        return None
    for root in _browser_roots():
        try:
            entries = sorted(root.iterdir())
        except OSError:
            continue
        for entry in entries:
            if entry.is_dir() and entry.name.startswith(_CHROMIUM_PREFIXES):
                return entry
    return None


def check_browser(*, channel: str = "chromium", executable: str = "") -> dict[str, Any]:
    located = find_chromium(channel=channel, executable=executable)
    if located is not None:
        return _check("browser", "浏览器内核", PASS, f"浏览器可用：{located}")
    if executable:
        return _check(
            "browser",
            "浏览器内核",
            BLOCK,
            f"PLAYWRIGHT_EXECUTABLE 指向的文件不存在：{executable}",
        )
    if channel and channel not in ("chromium", ""):
        return _check(
            "browser",
            "浏览器内核",
            BLOCK,
            f"找不到 {channel} 浏览器：请安装对应浏览器，或改用 PLAYWRIGHT_CHANNEL=chromium",
        )
    return _check(
        "browser",
        "浏览器内核",
        BLOCK,
        "未找到 Chromium（Playwright 浏览器未安装）：执行 python -m playwright install chromium",
    )


def check_port(host: str = DEFAULT_HOST, port: int = DEFAULT_PORT) -> dict[str, Any]:
    """端口占用检查：只能在服务未启动时由外部进程做（服务内部端口必然被自己占用）。"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.bind((host, int(port)))
    except OSError as exc:
        if exc.errno in (errno.EADDRINUSE, getattr(errno, "WSAEADDRINUSE", 10048), 10048):
            return _check(
                "port",
                "监听端口",
                BLOCK,
                f"{host}:{port} 已被占用：可能已有实例在运行，请先关闭它或换端口",
            )
        return _check("port", "监听端口", BLOCK, f"无法监听 {host}:{port}：{exc}")
    finally:
        sock.close()
    return _check("port", "监听端口", PASS, f"{host}:{port} 可用")


# --- 汇总与两个消费者入口 ------------------------------------------------


def summarize(checks: list[dict[str, Any]]) -> dict[str, Any]:
    blocking = [item for item in checks if item.get("status") == BLOCK]
    warnings = [item for item in checks if item.get("status") == WARN]
    return {
        "ok": not blocking,
        "checks": checks,
        "blocking": blocking,
        "warnings": warnings,
    }


def _publisher_facts(settings_obj: Any) -> dict[str, Any]:
    """登录态/浏览器事实优先取自 ``publisher_health()``（与 /api/health 同口径）。

    采集依赖缺失时 ``publisher_health`` 可能导入失败：此时退回最基础的探测，
    保证门禁本身仍能给出结论，而不是把「检查脚本崩了」当成「检查通过」。
    """
    try:
        from app.services.publisher import publisher_health

        facts = publisher_health()
        return {
            "cookie_configured": bool(facts.get("cookie_configured")),
            "creator_cookie_ready": bool(facts.get("creator_cookie_ready")),
            "publish_enabled": bool(facts.get("publish_enabled")),
            "playwright_installed": bool(facts.get("playwright_installed")),
            "channel": str(facts.get("channel") or ""),
            "executable": str(facts.get("executable_override") or ""),
        }
    except Exception as exc:  # noqa: BLE001 - 门禁不能因为探测实现导入失败而崩
        LOGGER.warning(
            "无法加载 publisher_health（%s），登录态与浏览器改用基础探测", type(exc).__name__
        )
        return {
            "cookie_configured": bool(getattr(settings_obj, "xhs_cookies", "")),
            "creator_cookie_ready": False,
            "publish_enabled": bool(getattr(settings_obj, "allow_auto_publish", False)),
            "playwright_installed": importlib.util.find_spec("playwright") is not None,
            "channel": str(getattr(settings_obj, "playwright_channel", "") or ""),
            "executable": str(getattr(settings_obj, "playwright_executable", "") or ""),
        }


def evaluate_startup(
    *,
    host: str = DEFAULT_HOST,
    port: int = DEFAULT_PORT,
    settings_obj: Any = None,
) -> dict[str, Any]:
    """启动门禁全量检查（供 ``scripts/preflight.py --block-on-fail`` 使用）。"""
    if settings_obj is None:
        from app.config import settings as settings_obj  # 局部导入避免模块级耦合
    from app.db import SCHEMA_VERSION, schema_version

    try:
        schema = schema_version()
        current = schema.get("current")
    except Exception as exc:  # 数据库不可读时由 check_database 报阻塞，这里只降级
        LOGGER.warning("读取表结构版本失败：%s", type(exc).__name__)
        current = None

    facts = _publisher_facts(settings_obj)
    checks = [
        check_python_version(),
        check_dependencies(),
        check_data_dir(getattr(settings_obj, "data_dir", "")),
        check_database(getattr(settings_obj, "app_db", "")),
        check_schema_version(current, SCHEMA_VERSION),
        check_knowledge_db(getattr(settings_obj, "knowledge_db", "")),
        check_login(
            cookie_configured=facts["cookie_configured"],
            creator_cookie_ready=facts["creator_cookie_ready"],
            publish_enabled=facts["publish_enabled"],
        ),
        check_playwright(facts["playwright_installed"]),
        check_browser(channel=facts["channel"], executable=facts["executable"]),
        check_port(host, port),
    ]
    return summarize(checks)


def _cached_data_dir_check(path: Path | str) -> dict[str, Any]:
    key = str(path)
    now = time.monotonic()
    cached = _data_dir_cache.get(key)
    if cached is not None and now - cached[0] < _DATA_DIR_TTL_SECONDS:
        return dict(cached[1])
    result = check_data_dir(path)
    _data_dir_cache[key] = (now, result)
    return dict(result)


def from_health(values: dict[str, dict[str, Any]], *, settings_obj: Any = None) -> dict[str, Any]:
    """从 ``/api/health`` 已采集的探测值派生门禁结论（不再新增探测副作用）。

    刻意不包含端口与浏览器二进制：端口在服务内部必然被自己占用（检查永远为假），
    浏览器二进制在 CI/精简环境可能未安装，只适合启动前的本地门禁，不适合就绪探针。
    """
    if settings_obj is None:
        from app.config import settings as settings_obj
    database = values.get("database") or {}
    schema = values.get("schema") or {}
    spider = values.get("spider") or {}
    publisher = values.get("publisher") or {}
    checks = [
        check_python_version(),
        _cached_data_dir_check(getattr(settings_obj, "data_dir", "")),
        check_database_probe(database),
        check_schema_version(schema.get("current"), schema.get("target")),
        check_login(
            cookie_configured=bool(spider.get("configured")),
            creator_cookie_ready=bool(publisher.get("creator_cookie_ready")),
            publish_enabled=bool(publisher.get("publish_enabled")),
        ),
        check_playwright(bool(publisher.get("playwright_installed"))),
    ]
    return summarize(checks)


def check_database_probe(value: dict[str, Any]) -> dict[str, Any]:
    """把 ``probe_database()`` 的结论翻译成门禁检查项（health 侧不重复打开数据库）。"""
    if value.get("ok"):
        tables = int(value.get("tables") or 0)
        return _check("database", "数据库", PASS, f"SQLite 可用，共 {tables} 张表")
    return _check(
        "database",
        "数据库",
        BLOCK,
        str(value.get("reason") or "数据库不可用"),
    )


__all__ = [
    "PASS",
    "WARN",
    "BLOCK",
    "MIN_PYTHON",
    "DEFAULT_HOST",
    "DEFAULT_PORT",
    "SPIDER_DEPENDENCIES",
    "check_python_version",
    "check_dependencies",
    "check_knowledge_db",
    "check_data_dir",
    "check_database",
    "check_database_probe",
    "check_schema_version",
    "check_login",
    "check_playwright",
    "check_browser",
    "check_port",
    "find_chromium",
    "summarize",
    "evaluate_startup",
    "from_health",
]