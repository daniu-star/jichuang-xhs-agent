"""app.services.scheduler_ops.common：scheduler.py 拆分实现（R14 纯搬移）。"""

from __future__ import annotations

from typing import Any, Callable
from datetime import datetime, timedelta, time as clock_time, timezone
import sqlite3
from app.services.scheduler_ops.config import (
    DailyJob,
    ERROR_POLICY,
)
import logging

LOGGER = logging.getLogger("app.services.scheduler")


def _job_time(job: DailyJob) -> clock_time:
    hour, minute = job.at.split(":")
    return clock_time(int(hour), int(minute))


# --- 时间与错误分类 ---------------------------------------------------------
def _now() -> datetime:
    """调度时钟：本机时区的当前时间（与旧实现的 datetime.now() 语义一致）。"""
    return datetime.now()


def _as_utc(moment: datetime) -> datetime:
    """把调度时刻换算成 UTC；朴素时间按本机时区解释（与 datetime.now() 一致）。"""
    return moment.astimezone(timezone.utc)


def _utc_iso(moment: datetime) -> str:
    """租约等跨进程比较的字段统一存 UTC ISO8601（微秒定长，可直接字符串比较）。"""
    return _as_utc(moment).isoformat(timespec="microseconds")


def _local_iso(moment: datetime) -> str:
    """运行历史存本机时间，便于按天幂等键与前端展示。"""
    local = moment.astimezone().replace(tzinfo=None) if moment.tzinfo else moment
    return local.isoformat(timespec="microseconds")


def _display_time(value: str | None) -> str:
    """把库里的本地时间戳截成 HH:MM:SS，保持旧 JSON 记录里的 at 字段格式。"""
    if not value:
        return ""
    text = str(value)
    return text[11:19] if len(text) >= 19 else text


def _scheduled_for(moment: datetime) -> str:
    """按天幂等键，使用本机日期（与旧 JSON 状态文件里的 date 语义一致）。"""
    return _local_iso(moment)[:10]


def classify_error(exc: BaseException) -> dict[str, Any]:
    """给任务异常分类，返回错误类型、是否可重试与下一步动作（5.5）。"""
    message = str(exc)
    lowered = message.lower()
    kind = "unknown"
    if isinstance(exc, PermissionError):
        kind = "permission_denied"
    if isinstance(exc, (TimeoutError, ConnectionError)) or any(
        token in lowered
        for token in (
            "timed out",
            "timeout",
            "connection refused",
            "connection reset",
            "temporary failure in name resolution",
            "network is unreachable",
        )
    ):
        kind = "network_transient"
    if isinstance(exc, sqlite3.OperationalError) and any(
        token in lowered for token in ("locked", "busy")
    ):
        kind = "db_busy"
    if isinstance(exc, FileNotFoundError) or "未配置" in message or "not configured" in lowered:
        kind = "config_error"
    if isinstance(exc, KeyError):
        kind = "config_error"
    if any(
        token in lowered
        for token in ("playwright", "target closed", "page crashed", "browser has been closed")
    ):
        kind = "browser_crashed"
    policy = ERROR_POLICY[kind]
    return {
        "error_type": kind,
        "message": message,
        "retryable": policy["retryable"],
        "human_required": policy["human_required"],
        "next_action": policy["next_action"],
    }
