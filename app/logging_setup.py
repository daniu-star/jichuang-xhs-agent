"""应用文件日志：按大小轮转、保留上限、统一脱敏与链路字段。

对应任务书 V2-5-02 第 4、5 条：
- 统一结构化日志字段：每行带 ``correlation_id`` / ``run_id`` / ``task_id``，
  取值优先用调用方显式传入的 ``extra``，缺失时自动从 ``run_context`` 补齐；
- 日志文件按大小轮转并保留固定数量的备份（默认 5MB × 5 个备份）；
- 日志中不出现 Cookie、完整请求头或令牌：所有经过本模块 handler 的记录
  在落盘前统一脱敏，异常堆栈同样会被脱敏。

接入方式（由 ``app/main.py`` 在应用创建后调用一次）::

    from app.logging_setup import install_file_logging
    install_file_logging()

没有接入时模块不会产生任何副作用：不会建目录、不会改日志级别。
"""
from __future__ import annotations

import logging
import os
import re
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Any

from app.config import settings
from app.services import run_context

LOG_DIRNAME = "logs"
DEFAULT_LOG_FILENAME = "app.log"
# 单个日志文件 5MB，保留 5 个备份：总量上限约 30MB，够排查又不会吃满磁盘
DEFAULT_MAX_BYTES = 5 * 1024 * 1024
DEFAULT_BACKUP_COUNT = 5

LOG_FORMAT = (
    "%(asctime)s %(levelname)s %(name)s "
    "[correlation_id=%(correlation_id)s run_id=%(run_id)s task_id=%(task_id)s] "
    "%(message)s"
)

# 这些键名在日志里一律脱敏；键名大小写不敏感，值到空白/分隔符为止。
_SECRET_KEY = (
    r"web[-_]?session|websession|a1|gid|xsec[-_]?appid|xsec[-_]?token|xsec[-_]?t|"
    r"access[-_]?token|refresh[-_]?token|authorization|set[-_]?cookie|cookie|"
    r"session[-_]?id|sessionid|token|password|secret|signature|api[-_]?key"
)
_COOKIE_HEADER = re.compile(r"(?i)\b(cookie|set-cookie)\s*:\s*[^\r\n]*")
_BEARER = re.compile(r"(?i)\bbearer\s+[A-Za-z0-9\-_.~+/]{8,}=*")
_KEY_VALUE = re.compile(
    rf"(?i)\b({_SECRET_KEY})\b\s*[:=]\s*[\"']?([^\s;,&\r\n\"']+)"
)


def redact_secrets(text: str) -> str:
    """日志文本脱敏：只处理 Cookie/令牌类键值与请求头，不动链路 ID。

    与 ``behavior.redact`` 的区别：这里面向整行日志，必须保留 ``run_id`` /
    ``correlation_id`` 这类 32 位十六进制链路标识，因此不做「长十六进制一律打码」，
    只按敏感键名、Cookie 请求头和 Bearer 令牌处理。
    """
    if not text:
        return ""
    result = str(text)
    result = _COOKIE_HEADER.sub(lambda m: f"{m.group(1)}: ***", result)
    result = _BEARER.sub("Bearer ***", result)
    result = _KEY_VALUE.sub(lambda m: f"{m.group(1)}=***", result)
    return result


class ContextFieldsFilter(logging.Filter):
    """补齐链路字段；调用方显式写入的 ``extra`` 优先，不被上下文覆盖。"""

    def filter(self, record: logging.LogRecord) -> bool:
        ctx = run_context.current()
        defaults = {
            "correlation_id": ctx.correlation_id,
            "run_id": ctx.run_id,
            "task_id": ctx.task_id,
        }
        for name, value in defaults.items():
            if not getattr(record, name, ""):
                setattr(record, name, value or "")
        return True


class SecretRedactingFilter(logging.Filter):
    """把记录里的 Cookie/令牌替换成占位符。

    改写的是 ``record.msg`` 而非格式化结果，因此任何挂在本 logger 上的
    handler（文件、控制台）拿到的都是已脱敏文本；``record.args`` 同时清空，
    避免二次格式化把原始参数拼回来。
    """

    def filter(self, record: logging.LogRecord) -> bool:
        try:
            message = record.getMessage()
        except (TypeError, ValueError):
            # 参数与占位符不匹配时交给 logging 自己的 handleError 处理，
            # 脱敏过滤器不能因为一条坏日志把业务流程打断。
            return True
        cleaned = redact_secrets(message)
        if cleaned != message:
            record.msg = cleaned
            record.args = ()
        return True


class ContextFormatter(logging.Formatter):
    """保证链路字段一定存在（缺失时输出空值而不是抛 KeyError），并脱敏异常堆栈。"""

    def format(self, record: logging.LogRecord) -> str:
        for name in ("correlation_id", "run_id", "task_id"):
            if not hasattr(record, name):
                setattr(record, name, "")
        text = super().format(record)
        return redact_secrets(text)


def _log_dir(log_dir: str | Path | None) -> Path:
    if log_dir is not None:
        return Path(log_dir)
    env_dir = os.getenv("JICHUANG_LOG_DIR", "").strip()
    if env_dir:
        return Path(env_dir)
    return Path(settings.data_dir) / LOG_DIRNAME


def _env_int(name: str, default: int) -> int:
    raw = os.getenv(name, "").strip()
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError as exc:
        raise ValueError(f"环境变量 {name} 必须是整数：{raw!r}") from exc


# 当前由本模块安装的 handler / 目标 logger，用于幂等安装与测试重置
_STATE: dict[str, Any] = {"handler": None, "path": None, "logger": None}


def current_handler() -> RotatingFileHandler | None:
    """返回当前安装的文件 handler（测试用于 flush / 检查轮转参数）。"""
    handler = _STATE.get("handler")
    return handler if isinstance(handler, RotatingFileHandler) else None


def install_secret_filter(logger: logging.Logger | None = None) -> None:
    """给 logger 上已有的 handler 挂脱敏过滤器（重复调用不会重复添加）。"""
    target = logger or logging.getLogger()
    for handler in target.handlers:
        if not any(isinstance(item, SecretRedactingFilter) for item in handler.filters):
            handler.addFilter(SecretRedactingFilter())


def reset_file_logging() -> None:
    """摘掉本模块安装的 handler 并关闭文件；不影响其它 handler。"""
    handler = _STATE.get("handler")
    logger = _STATE.get("logger")
    if handler is not None and isinstance(logger, logging.Logger):
        logger.removeHandler(handler)
        handler.close()
    _STATE.update(handler=None, path=None, logger=None)


def install_loguru_redaction(stream=None) -> bool:
    """把 loguru 的输出也接进统一脱敏管道。

    ``vendor/Spider_XHS`` 里的采集器用 loguru 打日志（默认 sink 是 stderr），
    不经过 ``logging`` 的 ``SecretRedactingFilter``；一旦有人把 Cookie 打进
    debug 日志，凭证会直接落到控制台/重定向文件里。这里把 loguru 的默认
    sink 换成一个「先脱敏、再写出」的 sink。loguru 未安装时返回 False
    （本项目主依赖里没有 loguru，只有 vendor 采集器需要）。
    """
    try:
        from loguru import logger as loguru_logger
    except Exception:  # noqa: BLE001 - loguru 是可选依赖
        return False

    target = stream if stream is not None else sys.stderr

    def _sink(message) -> None:  # type: ignore[no-untyped-def]
        text = redact_secrets(str(message).rstrip("\n"))
        try:
            target.write(text + "\n")
            target.flush()
        except (OSError, ValueError):  # 输出流已关闭/编码不可写时不要影响业务
            pass

    loguru_logger.remove()
    loguru_logger.add(_sink, level="DEBUG", format="{message}", colorize=False)
    _STATE["loguru_sink"] = _sink
    return True


def install_file_logging(
    log_dir: str | Path | None = None,
    *,
    filename: str = DEFAULT_LOG_FILENAME,
    max_bytes: int | None = None,
    backup_count: int | None = None,
    level: int = logging.INFO,
    force: bool = False,
) -> Path:
    """安装按大小轮转的文件日志，返回日志文件路径。

    参数均可由环境变量覆盖，便于部署侧调整而不改代码：
    ``JICHUANG_LOG_DIR``、``JICHUANG_LOG_MAX_BYTES``、``JICHUANG_LOG_BACKUP_COUNT``。

    默认挂到 ``app`` logger（而非 root），只收敛应用自身日志、不放大第三方库噪声；
    同时把 ``app`` logger 级别降到不高于 ``level``，否则 INFO 级链路日志会被默认
    WARNING 级别挡掉。重复调用是幂等的；``force=True`` 会先替换已有 handler。
    """
    path = _log_dir(log_dir) / str(filename)
    resolved_max = (
        int(max_bytes)
        if max_bytes is not None
        else _env_int("JICHUANG_LOG_MAX_BYTES", DEFAULT_MAX_BYTES)
    )
    resolved_backups = (
        int(backup_count)
        if backup_count is not None
        else _env_int("JICHUANG_LOG_BACKUP_COUNT", DEFAULT_BACKUP_COUNT)
    )
    if resolved_max <= 0:
        raise ValueError("日志轮转阈值必须大于 0 字节")
    if resolved_backups < 0:
        raise ValueError("日志备份数量不能为负数")

    existing = current_handler()
    if existing is not None and not force and _STATE.get("path") == path:
        if (
            existing.maxBytes == resolved_max
            and existing.backupCount == resolved_backups
        ):
            return path
    reset_file_logging()

    path.parent.mkdir(parents=True, exist_ok=True)
    handler = RotatingFileHandler(
        path,
        maxBytes=resolved_max,
        backupCount=resolved_backups,
        encoding="utf-8",
    )
    handler.setLevel(level)
    handler.addFilter(ContextFieldsFilter())
    handler.addFilter(SecretRedactingFilter())
    handler.setFormatter(ContextFormatter(LOG_FORMAT))

    target = logging.getLogger("app")
    if target.level == logging.NOTSET or target.level > level:
        target.setLevel(level)
    target.addHandler(handler)
    # 控制台等既有 handler 一并脱敏，避免同一个 Cookie 只被文件日志挡住
    install_secret_filter(target)
    # vendor 采集器用 loguru，默认 sink 绕过了 logging，这里统一接管
    install_loguru_redaction()

    _STATE.update(handler=handler, path=path, logger=target)
    return path


__all__ = [
    "DEFAULT_BACKUP_COUNT",
    "DEFAULT_LOG_FILENAME",
    "DEFAULT_MAX_BYTES",
    "LOG_FORMAT",
    "ContextFieldsFilter",
    "ContextFormatter",
    "SecretRedactingFilter",
    "current_handler",
    "install_file_logging",
    "install_loguru_redaction",
    "install_secret_filter",
    "redact_secrets",
    "reset_file_logging",
]
