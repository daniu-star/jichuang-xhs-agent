"""app.services.scheduler_ops.execution：scheduler.py 拆分实现（R14 纯搬移）。"""

from __future__ import annotations

from typing import Any, Callable
from app.db import connect, json_dump, json_load, row_dict
import contextvars
from datetime import datetime, timedelta, time as clock_time, timezone
from app.services import run_context
import sqlite3
import threading
from app.services.scheduler_ops.config import (
    DEFAULT_LEASE_SECONDS,
    DailyJob,
    ERROR_POLICY,
    STATUS_CLAIMED,
    STATUS_DONE,
    STATUS_FAILED,
    STATUS_SKIPPED,
    _LEGACY_STATUS,
)
from app.services.scheduler_ops.common import (
    LOGGER,
    _display_time,
    _local_iso,
    _now,
    _scheduled_for,
    classify_error,
)
from app.services.scheduler_ops.runners import (
    RUNNERS,
    due_jobs,
)
from app.services.scheduler_ops.state import (
    _ensure_legacy_imported,
)
from app.services.scheduler_ops.claims import (
    _mark_running,
    claim,
    finish,
    heartbeat,
    recover_expired,
)
from app.services.error_logging import _log_suppressed_error


def _daily_state(moment: datetime) -> dict[str, Any]:
    """把当天数据库状态投影成旧版 state dict，复用 due_jobs 的纯判定。"""
    day = _scheduled_for(moment)
    with connect() as conn:
        rows = conn.execute(
            "SELECT job_key, status FROM scheduled_jobs WHERE scheduled_for = ?",
            (day,),
        ).fetchall()
    jobs: dict[str, Any] = {}
    for row in rows:
        jobs[str(row["job_key"])] = {
            "date": day,
            "status": _LEGACY_STATUS.get(str(row["status"]), str(row["status"])),
        }
    return {"jobs": jobs}


def _lease_keeper(run_id: str, lease_seconds: int, stopped: threading.Event) -> None:
    """执行期间按租约 1/3 的周期续租，避免长任务被别的 worker 误判为过期。"""
    interval = max(2.0, float(lease_seconds) / 3.0)
    while not stopped.wait(interval):
        try:
            if not heartbeat(run_id, lease_seconds):
                LOGGER.warning(
                    "调度任务续租失败：run_id=%s 已被接管或已结束", run_id
                )
                return
        except sqlite3.Error:
            # 数据库瞬时锁冲突等错误允许下一轮继续续租，但必须留痕
            LOGGER.exception("调度任务续租出错：run_id=%s（下一轮继续尝试）", run_id)


def _execute(
    job: DailyJob, claimed: dict[str, Any], moment: datetime
) -> dict[str, Any]:
    """执行已抢到租约的任务，并把最终状态写回数据库。"""
    run_id = str(claimed["run_id"])
    attempt = int(claimed["attempt"])
    lease_seconds = int(claimed.get("lease_seconds") or DEFAULT_LEASE_SECONDS)
    record: dict[str, Any] = {
        "key": job.key,
        "label": job.label,
        "date": str(claimed["scheduled_for"]),
        "at": _display_time(_local_iso(moment)),
        "run_id": run_id,
        "attempt": attempt,
        "worker_id": str(claimed["claimed_by"]),
        "state": STATUS_CLAIMED,
        "status": "running",
        "detail": {},
    }
    if not _mark_running(run_id, moment):
        record.update(status="error", state=STATUS_FAILED)
        record["detail"] = {
            "error": "抢占后状态已变化，拒绝执行",
            "error_type": "lease_lost",
            "next_action": ERROR_POLICY["lease_lost"]["next_action"],
        }
        LOGGER.error("调度任务 %s 抢占后失去租约：run_id=%s", job.key, run_id)
        return record

    detail: dict[str, Any] = {}
    failure: Exception | None = None
    stopped = threading.Event()
    keeper = threading.Thread(
        target=_lease_keeper,
        args=(run_id, lease_seconds, stopped),
        name=f"ops-lease-{job.key}",
        daemon=True,
    )
    keeper.start()
    try:
        # 在上下文副本里执行运行器：后台调度线程与人工补跑共用同一条链路信息，
        # 且不会把本次执行的 ID 残留到下一轮 tick。
        correlation_id = str(claimed.get("correlation_id") or "")

        def _run() -> dict[str, Any]:
            if correlation_id:
                run_context.bind(
                    run_id=run_id, correlation_id=correlation_id, task_id=run_id
                )
            return RUNNERS[job.key]() or {}

        detail = contextvars.copy_context().run(_run)
        if not isinstance(detail, dict):
            raise TypeError(f"运行器返回结构非法：{type(detail).__name__}")
    except Exception as exc:  # noqa: BLE001 - 任务失败必须落库，不能拖垮整轮调度
        # broad-except: 边界层，运行器异常必须转成任务失败落库，不能拖垮整轮调度
        _log_suppressed_error("调度任务运行失败", exc)
        failure = exc
    finally:
        stopped.set()
        keeper.join(timeout=1.0)

    if failure is not None:
        error_text = f"{type(failure).__name__}: {failure}"
        policy = classify_error(failure)
        result = {
            "error": error_text,
            "error_type": policy["error_type"],
            "retryable": policy["retryable"],
            "human_required": policy["human_required"],
            "next_action": policy["next_action"],
            "attempt": attempt,
            "worker_id": record["worker_id"],
            "run_id": run_id,
        }
        finished = finish(run_id, STATUS_FAILED, result, error_text, now=moment)
        record.update(status="error", state=STATUS_FAILED)
        record["detail"] = {
            "error": error_text,
            "error_type": policy["error_type"],
            "retryable": policy["retryable"],
            "next_action": policy["next_action"],
        }
        LOGGER.warning("调度任务 %s 执行失败（attempt=%s）：%s", job.key, attempt, error_text)
    elif detail.get("skipped"):
        reason = str(detail.get("skipped") or "未说明跳过原因")
        result = {
            "detail": detail,
            "skipped_reason": reason,
            "attempt": attempt,
            "worker_id": record["worker_id"],
            "run_id": run_id,
        }
        finished = finish(run_id, STATUS_SKIPPED, result, "", now=moment)
        record.update(status="skipped", state=STATUS_SKIPPED, detail=detail)
    else:
        result = {
            "detail": detail,
            "attempt": attempt,
            "worker_id": record["worker_id"],
            "run_id": run_id,
        }
        finished = finish(run_id, STATUS_DONE, result, "", now=moment)
        record.update(status="ok", state=STATUS_DONE, detail=detail)

    if finished is None:
        # 任务执行期间租约被接管：结果不得覆盖新执行者，只在本轮返回值里报告
        record.update(status="error", state=STATUS_FAILED)
        record["detail"] = {
            "error": "任务执行完成后租约已被接管，本次结果未写入数据库",
            "error_type": "lease_lost",
            "retryable": False,
            "next_action": ERROR_POLICY["lease_lost"]["next_action"],
        }
        LOGGER.error(
            "调度任务 %s 完成时租约已被接管，结果未落库：run_id=%s", job.key, run_id
        )
    else:
        record["finished_at"] = finished["finished_at"]
    return record


def run_job(
    job: DailyJob,
    now: datetime | None = None,
    *,
    worker_id: str = "local",
    lease_seconds: int = DEFAULT_LEASE_SECONDS,
) -> dict[str, Any]:
    """执行单个任务：先 claim 再执行，最终状态落库（失败只记录，不抛出）。

    未抢到租约（其它 worker 正在执行或当天已完成）时返回 status="busy"，
    不会重复执行任务。
    """
    moment = now or _now()
    _ensure_legacy_imported()
    day = _scheduled_for(moment)
    claimed = claim(job.key, day, worker_id, lease_seconds, now=moment)
    if claimed is None:
        return {
            "key": job.key,
            "label": job.label,
            "date": day,
            "at": _display_time(_local_iso(moment)),
            "status": "busy",
            "state": "leased",
            "detail": {"reason": "该任务当天已被其它 worker 持有有效租约或已完成"},
        }
    return _execute(job, claimed, moment)


def run_due(
    now: datetime | None = None,
    worker_id: str = "local",
    *,
    lease_seconds: int = DEFAULT_LEASE_SECONDS,
) -> list[dict[str, Any]]:
    """按到期任务逐个 claim → 执行 → finish；单个任务失败不影响其它任务。"""
    moment = now or _now()
    _ensure_legacy_imported()
    try:
        recover_expired(moment)
    except sqlite3.Error:
        LOGGER.exception("回收过期租约失败，本轮继续尝试执行到期任务")
    executed: list[dict[str, Any]] = []
    for job in due_jobs(moment, _daily_state(moment)):
        try:
            claimed = claim(
                job.key, _scheduled_for(moment), worker_id, lease_seconds, now=moment
            )
        except sqlite3.Error:
            LOGGER.exception("抢占任务 %s 失败，跳过本轮", job.key)
            continue
        if claimed is None:
            # 已有其它 worker 持有有效租约，交给对方执行
            continue
        try:
            executed.append(_execute(job, claimed, moment))
        except sqlite3.Error:
            # 落库失败属于基础设施异常：留痕后继续执行其它任务，避免整轮中断
            LOGGER.exception("任务 %s 执行期间数据库异常，本轮跳过", job.key)
            continue
    return executed
