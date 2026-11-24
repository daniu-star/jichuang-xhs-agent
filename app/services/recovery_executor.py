"""复盘回收执行器（R4 / S-2）。

职责：把「发布后 24h / 72h / 7d 回收任务」从只看板推进到有执行器，但坚持诚实：
- 只有真正执行过一次抓取才让 attempts +1（dry_run 也计数，因为它确实跑了一次
  受控尝试，且响应里明确标注 executor_mode）；
- 没有可用登录态 / 没有真实抓取通道时 fail-closed：写 last_error + 退避，
  状态保持 overdue，绝不写入 0 计数或把失败标成成功；
- 重试按 1h / 6h / 24h 退避，第 4 次仍失败才 skipped(retry_exhausted)；
- 所有时间由调用方注入（AC-14），本模块不直接 datetime.now()。
"""
from __future__ import annotations

import logging
import os
from datetime import datetime, timedelta, timezone
from typing import Any, Callable

from app.db import connect
from app.services import publishing
from app.services.publisher import publisher_health

LOGGER = logging.getLogger(__name__)

EXECUTOR_ENV = "JICHUANG_RECOVERY_EXECUTOR"
EXECUTOR_MODES = ("off", "dry_run", "live")
RATE_LIMIT_SECONDS = 60
_BACKOFF_HOURS = {1: 1, 2: 6, 3: 24}
_FALLBACK_BACKOFF_HOURS = 24
_MAX_ATTEMPTS = 4


class RecoveryError(RuntimeError):
    """执行器可映射到 HTTP 的受控失败。"""

    error_type = "recovery_error"
    http_status = 400

    def __init__(
        self,
        message: str,
        *,
        next_action: str = "",
        retry_after_seconds: int | None = None,
    ) -> None:
        super().__init__(message)
        self.next_action = next_action
        self.retry_after_seconds = retry_after_seconds


class ExecutorDisabled(RecoveryError):
    error_type = "executor_disabled"
    http_status = 409


class TerminalState(RecoveryError):
    error_type = "terminal_state"
    http_status = 409


class RecoveryNotFound(RecoveryError):
    error_type = "not_found"
    http_status = 404


class RecoveryRequestError(RecoveryError):
    error_type = "invalid_request"
    http_status = 400


class LoginRequired(RecoveryError):
    error_type = "login_required"
    http_status = 424


class RateLimited(RecoveryError):
    error_type = "rate_limited"
    http_status = 429


class FetchUnavailable(RecoveryError):
    error_type = "fetch_unavailable"
    http_status = 503


def executor_mode() -> str:
    """读取执行器开关；非法值按 off 处理并留日志，绝不猜测为 live。"""
    raw = str(os.getenv(EXECUTOR_ENV, "off") or "").strip().lower()
    if raw in EXECUTOR_MODES:
        return raw
    LOGGER.warning(
        "复盘回收执行器开关非法（%s=%r），按 off 处理", EXECUTOR_ENV, raw
    )
    return "off"


def _backoff_hours(attempts: int) -> int:
    return _BACKOFF_HOURS.get(attempts, _FALLBACK_BACKOFF_HOURS)


def _parse_moment(value: Any) -> datetime | None:
    if not value:
        return None
    try:
        return publishing.parse_timestamp(value)
    except (TypeError, ValueError):
        return None


def _now(now: datetime | None) -> datetime:
    moment = now or datetime.now(timezone.utc)
    if moment.tzinfo is None or moment.utcoffset() is None:
        raise ValueError("now 必须带时区（UTC）")
    return moment


def _update(session_id: str, window_hours: int, **fields: Any) -> None:
    columns = ", ".join(f"{name} = ?" for name in fields)
    with connect() as conn:
        conn.execute(
            f"UPDATE publish_recovery_tasks SET {columns}"
            " WHERE session_id = ? AND window_hours = ?",
            (*fields.values(), session_id, int(window_hours)),
        )


def _record_failure(
    *,
    session_id: str,
    window_hours: int,
    attempts: int,
    moment: datetime,
    message: str,
    error_cls: type[RecoveryError],
    next_action: str,
) -> dict[str, Any]:
    """记录一次失败；重试耗尽转 skipped，否则退避并抛出受控异常。"""
    stamp = moment.isoformat()
    if attempts >= _MAX_ATTEMPTS:
        _update(
            session_id,
            window_hours,
            status="skipped",
            skipped_reason=publishing.RECOVERY_RETRY_EXHAUSTED,
            last_error=message,
            next_due_at="",
            updated_at=stamp,
        )
        LOGGER.warning(
            "复盘回收重试耗尽 session=%s window=%s attempts=%s：%s",
            session_id,
            window_hours,
            attempts,
            message,
        )
        return {
            "session_id": session_id,
            "window_hours": int(window_hours),
            "status": "skipped",
            "skipped_reason": publishing.RECOVERY_RETRY_EXHAUSTED,
            "attempts": attempts,
            "last_error": message,
            "next_due_at": "",
            "executor_mode": "live",
        }
    next_due = moment + timedelta(hours=_backoff_hours(attempts))
    _update(
        session_id,
        window_hours,
        status="overdue",
        last_error=message,
        next_due_at=next_due.isoformat(),
        updated_at=stamp,
    )
    raise error_cls(message, next_action=next_action)


def _live_login_ready() -> bool:
    try:
        health = publisher_health()
    except Exception as exc:  # noqa: BLE001 - 探测失败按未就绪处理（fail-closed）
        LOGGER.warning("复盘回收执行器读取发布健康度失败：%s", exc)
        return False
    return bool(health.get("creator_cookie_ready"))


def _default_live_fetcher(session_id: str, window_hours: int) -> dict[str, Any]:
    """本仓库当前没有真实抓取通道；live 成功路径必须显式注入 fetcher。"""
    raise FetchUnavailable(
        "未配置真实抓取通道，无法自动采集复盘指标；请人工回填",
        next_action="人工填入该窗口的互动数据，或接入真实采集通道后再试",
    )


def attempt_recovery(
    session_id: str,
    window_hours: int,
    *,
    now: datetime | None = None,
    mode: str | None = None,
    fetcher: Callable[[str, int], dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """执行一次回收尝试；返回执行结果或抛出带 http_status 的受控异常。"""
    moment = _now(now)
    active_mode = executor_mode() if mode is None else str(mode).strip().lower()
    if active_mode not in EXECUTOR_MODES:
        active_mode = "off"
    if active_mode == "off":
        raise ExecutorDisabled(
            "复盘回收执行器未启用（%s=off）" % EXECUTOR_ENV,
            next_action="设置 JICHUANG_RECOVERY_EXECUTOR=dry_run 或 live 后再触发",
        )
    window = int(window_hours)
    if window not in publishing.RECOVERY_WINDOWS:
        raise RecoveryRequestError(f"回收窗口只支持 {publishing.RECOVERY_WINDOWS}")
    row = publishing.get_recovery_task(session_id, window)
    if row is None:
        raise RecoveryNotFound("回收任务不存在")
    status = str(row.get("status") or "")
    if status in ("done", "skipped"):
        raise TerminalState(
            "任务已是终态，不能再次抓取",
            next_action="如需重新收集，请人工回填或重新创建回收任务",
        )
    last = _parse_moment(row.get("last_attempt_at"))
    if last is not None:
        elapsed = (moment - last).total_seconds()
        if elapsed < RATE_LIMIT_SECONDS:
            raise RateLimited(
                "同一回收任务 60 秒内只能触发一次",
                retry_after_seconds=max(
                    1, int(RATE_LIMIT_SECONDS - elapsed) + 1
                ),
            )

    attempts = int(row.get("attempts") or 0) + 1
    stamp = moment.isoformat()
    _update(
        session_id,
        window,
        attempts=attempts,
        last_attempt_at=stamp,
        updated_at=stamp,
    )

    if active_mode == "dry_run":
        next_due = moment + timedelta(hours=_backoff_hours(attempts))
        _update(
            session_id,
            window,
            status="overdue",
            last_error="",
            next_due_at=next_due.isoformat(),
            updated_at=stamp,
        )
        return {
            "session_id": session_id,
            "window_hours": window,
            "status": "overdue",
            "attempts": attempts,
            "last_attempt_at": stamp,
            "last_error": "",
            "next_due_at": next_due.isoformat(),
            "executor_mode": "dry_run",
        }

    if not _live_login_ready():
        return _record_failure(
            session_id=session_id,
            window_hours=window,
            attempts=attempts,
            moment=moment,
            message="未检测到可用的创作者登录态，无法自动抓取；请手动填入或先登录",
            error_cls=LoginRequired,
            next_action=f"手动填入 {window}h 数据，或在本机完成小红书登录后重试",
        )

    try:
        counts = (fetcher or _default_live_fetcher)(session_id, window)
    except RecoveryError as exc:
        return _record_failure(
            session_id=session_id,
            window_hours=window,
            attempts=attempts,
            moment=moment,
            message=str(exc),
            error_cls=type(exc),
            next_action=exc.next_action or "人工回填该窗口的互动数据",
        )
    except Exception as exc:  # noqa: BLE001 - 抓取通道异常必须落库并退避
        LOGGER.warning(
            "复盘回收抓取异常 session=%s window=%s：%s: %s",
            session_id,
            window,
            type(exc).__name__,
            exc,
        )
        return _record_failure(
            session_id=session_id,
            window_hours=window,
            attempts=attempts,
            moment=moment,
            message=f"抓取失败：{type(exc).__name__}: {exc}",
            error_cls=FetchUnavailable,
            next_action="检查抓取通道后重试，或人工回填该窗口的互动数据",
        )
    publishing.record_outcome(
        session_id,
        window,
        counts,
        metrics_source="executor",
        source_tier="A",
        resolved_by="executor",
    )
    return {
        "session_id": session_id,
        "window_hours": window,
        "status": "done",
        "resolved_by": "executor",
        "attempts": attempts,
        "last_attempt_at": stamp,
        "executor_mode": "live",
    }