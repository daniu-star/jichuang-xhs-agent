"""app.services.scheduler_ops.views：scheduler.py 拆分实现（R14 纯搬移）。"""

from __future__ import annotations

from typing import Any, Callable
from app.db import connect, json_dump, json_load, row_dict
from datetime import datetime, timedelta, time as clock_time, timezone
import os
from app.config import settings
import sqlite3
import threading
from app.services.scheduler_ops.config import (
    DEFAULT_LEASE_SECONDS,
    DailyJob,
    JOBS,
    STATUS_CLAIMED,
    STATUS_RUNNING,
    _LEGACY_STATUS,
)
from app.services.scheduler_ops.common import (
    LOGGER,
    _display_time,
    _job_time,
    _local_iso,
    _now,
    _scheduled_for,
    _utc_iso,
    classify_error,
)
from app.services.scheduler_ops.runners import (
    due_jobs,
)
from app.services.scheduler_ops.state import (
    _ensure_legacy_imported,
)
from app.services.scheduler_ops.claims import (
    recover_expired,
)
from app.services.scheduler_ops.execution import (
    _daily_state,
    run_due,
)


# --- 总览 -------------------------------------------------------------------
def _latest_row(job_key: str, day: str) -> dict[str, Any] | None:
    """任务最近一次运行（不晚于查询当天，避免读到未来日期）。"""
    with connect() as conn:
        row = conn.execute(
            """
            SELECT * FROM scheduled_jobs
             WHERE job_key = ? AND scheduled_for <= ?
             ORDER BY scheduled_for DESC, id DESC LIMIT 1
            """,
            (job_key, day),
        ).fetchone()
        payload = row_dict(row) if row else None
    return payload


def _recoverable_rows(moment: datetime) -> list[dict[str, Any]]:
    """当前仍处于 claimed/running 但租约已过期的任务（等待 recover/接管）。"""
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT * FROM scheduled_jobs
             WHERE status IN (?, ?) AND (lease_until IS NULL OR lease_until < ?)
             ORDER BY id
            """,
            (STATUS_CLAIMED, STATUS_RUNNING, _utc_iso(moment)),
        ).fetchall()
        items = [row_dict(row) for row in rows]
    return items


def _leased_keys(day: str, moment: datetime) -> set[str]:
    """当天仍被有效租约占用的任务（正在执行），不会被重复列为 due_now。"""
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT job_key FROM scheduled_jobs
             WHERE scheduled_for = ? AND status IN (?, ?)
               AND (lease_until IS NULL OR lease_until >= ?)
            """,
            (day, STATUS_CLAIMED, STATUS_RUNNING, _utc_iso(moment)),
        ).fetchall()
    return {str(row["job_key"]) for row in rows}


def list_runs(job_key: str = "", limit: int = 20) -> list[dict[str, Any]]:
    """按天查询任务运行历史（最新在前），供 API 展示失败原因与恢复轨迹。

    P1-07 要求保留失败历史：每条记录包含 status / attempt / run_id / correlation_id / error，
    以及 result_json 解析后的错误分类与 next_action。
    """
    _ensure_legacy_imported()
    size = max(1, min(200, int(limit)))
    sql = "SELECT * FROM scheduled_jobs"
    params: list[Any] = []
    if job_key:
        sql += " WHERE job_key = ?"
        params.append(str(job_key))
    sql += " ORDER BY scheduled_for DESC, id DESC LIMIT ?"
    params.append(size)
    with connect() as conn:
        rows = conn.execute(sql, tuple(params)).fetchall()
        items = [row_dict(row) for row in rows]
    history: list[dict[str, Any]] = []
    for item in items:
        result = json_load(str(item.get("result_json") or ""), {})
        item["result"] = result if isinstance(result, dict) else {}
        item["status_label"] = _LEGACY_STATUS.get(
            str(item.get("status")), str(item.get("status"))
        )
        history.append(item)
    return history


def _legacy_last(row: dict[str, Any]) -> dict[str, Any]:
    """把数据库行投影成旧版 last 记录（date/at/status/detail），并补充审计字段。"""
    result = json_load(str(row.get("result_json") or ""), {})
    if not isinstance(result, dict):
        result = {}
    detail = result.get("detail")
    return {
        "date": row.get("scheduled_for"),
        "at": _display_time(row.get("started_at") or row.get("finished_at")),
        "status": _LEGACY_STATUS.get(str(row.get("status")), str(row.get("status"))),
        "detail": detail if detail is not None else result,
        "state": row.get("status"),
        "run_id": row.get("run_id"),
        "attempt": row.get("attempt"),
        "claimed_by": row.get("claimed_by"),
        "error": row.get("error"),
        "finished_at": row.get("finished_at"),
        "next_action": result.get("next_action", ""),
        "retryable": result.get("retryable"),
    }


def _next_run_at(job: DailyJob, moment: datetime) -> str:
    """下一次计划执行时间（本地墙钟，ISO8601）。"""
    candidate = datetime.combine(moment.date(), _job_time(job))
    if moment.tzinfo is not None:
        candidate = candidate.replace(tzinfo=moment.tzinfo)
    if candidate <= moment:
        candidate += timedelta(days=1)
    return candidate.isoformat(timespec="seconds")


_last_tick_error: dict[str, Any] | None = None


def _record_tick_error(exc: BaseException) -> dict[str, Any]:
    """记录调度循环级异常（数据库不可用等），供总览接口查询。"""
    global _last_tick_error
    policy = classify_error(exc)
    _last_tick_error = {
        "at": _local_iso(_now()),
        "error": f"{type(exc).__name__}: {exc}",
        "error_type": policy["error_type"],
        "retryable": policy["retryable"],
        "next_action": policy["next_action"],
    }
    return _last_tick_error


def schedule_overview(now: datetime | None = None) -> dict[str, Any]:
    """调度总览：配置 + 每个任务最近一次运行/错误/attempt/run_id + 下次执行时间。

    完全由 `scheduled_jobs` 驱动，不再读取 JSON 状态文件。
    """
    moment = now or _now()
    _ensure_legacy_imported()
    day = _scheduled_for(moment)
    due = {job.key for job in due_jobs(moment, _daily_state(moment))}
    leased = _leased_keys(day, moment)
    recoverable = _recoverable_rows(moment)
    recoverable_keys = {str(item["job_key"]) for item in recoverable}
    jobs_payload: list[dict[str, Any]] = []
    for job in JOBS:
        row = _latest_row(job.key, day)
        due_now = job.key in due and job.key not in leased
        jobs_payload.append(
            {
                "key": job.key,
                "label": job.label,
                "at": job.at,
                "checkpoint": job.checkpoint,
                "due_now": due_now,
                "running": job.key in leased,
                "next_run_at": _local_iso(moment)
                if due_now
                else _next_run_at(job, moment),
                "last": _legacy_last(row) if row else None,
                "last_run": row,
                "lease_expired": job.key in recoverable_keys,
            }
        )
    return {
        "enabled": settings.enable_scheduler,
        "tick_seconds": settings.scheduler_tick_seconds,
        "storage": "sqlite:scheduled_jobs",
        "recoverable": {"pending": len(recoverable), "items": recoverable},
        "last_tick_error": _last_tick_error,
        "jobs": jobs_payload,
    }


class Scheduler:
    """守护线程：每 tick 秒检查一次是否有到期任务。"""

    def __init__(
        self,
        interval: int | None = None,
        *,
        worker_id: str | None = None,
        lease_seconds: int = DEFAULT_LEASE_SECONDS,
    ) -> None:
        self.interval = max(5, int(interval or settings.scheduler_tick_seconds))
        self.worker_id = worker_id or f"process-{os.getpid()}"
        self.lease_seconds = max(1, int(lease_seconds))
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def tick(self, now: datetime | None = None) -> list[dict[str, Any]]:
        # 等待登录的发布会话会占用账号与发布锁；每个 tick 顺带回收超时会话。
        try:
            from app.services.publishing_ops import lifecycle

            lifecycle.expire_waiting_login_sessions()
        except Exception as exc:  # noqa: BLE001 - 清理失败不能拖垮调度
            LOGGER.warning("回收等待登录会话失败：%s", type(exc).__name__)
        return run_due(
            now, worker_id=self.worker_id, lease_seconds=self.lease_seconds
        )

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        # 启动时回收上一进程崩溃遗留的过期租约，之后由本轮 tick 接管重试
        try:
            recovered = recover_expired()
        except sqlite3.Error:
            LOGGER.exception("启动时回收过期租约失败，调度线程仍会继续启动")
        else:
            if recovered:
                LOGGER.warning("启动时回收了 %d 个过期租约", len(recovered))
        self._stop.clear()
        self._thread = threading.Thread(target=self._loop, name="ops-scheduler", daemon=True)
        self._thread.start()

    def stop(self, timeout: float = 2.0) -> None:
        self._stop.set()
        if self._thread:
            self._thread.join(timeout)

    def _loop(self) -> None:
        while not self._stop.is_set():
            try:
                self.tick()
            except Exception as exc:  # noqa: BLE001 - 调度线程必须比单个任务活得久
                # P1-07：循环异常不能静默吞掉，要记录并可从总览接口查到
                _record_tick_error(exc)
                LOGGER.exception("调度循环执行失败")
            self._stop.wait(self.interval)
