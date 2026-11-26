"""app.services.ops_ops.jobs：ops.py 拆分实现（R14 纯搬移）。"""

from __future__ import annotations

from typing import Any
import contextvars
from datetime import date, datetime, timedelta, timezone
from app.services import (
    accounts,
    behavior,
    collection,
    content_gate,
    creator_insights,
    publishing,
    run_context,
)
from app.services.ops_ops.common import (
    LOGGER,
)


# --- 调度任务执行：链路 ID 传播 --------------------------------------------
def run_scheduled_job(
    job_key: str,
    *,
    worker_id: str = "manual",
    now: datetime | None = None,
    lease_seconds: int | None = None,
) -> dict[str, Any]:
    """在绑定链路上下文的前提下执行一个调度任务（人工补跑 / 后台调度共用入口）。

    V2-5-02 要求调度失败同时能在接口、数据库和日志里查到：
    - 当前请求已有 ``correlation_id`` 就沿用，否则生成一个，保证每次执行都有可追踪链路；
    - 执行前后各写一条结构化日志，结束日志带 ``scheduled_jobs.run_id``；
    - 失败不吞：异常由 ``scheduler.run_job`` 落库为 ``status='failed'``，这里只补日志，
      调用方仍能从返回值与 ``/api/ops/schedule/history`` 看到失败原因。
    """
    from app.services import scheduler

    job = next((item for item in scheduler.JOBS if item.key == str(job_key)), None)
    if job is None:
        raise ValueError(f"未知调度任务：{job_key}")
    ctx = run_context.current()
    correlation_id = ctx.correlation_id or run_context.new_id()
    kwargs: dict[str, Any] = {}
    if lease_seconds is not None:
        kwargs["lease_seconds"] = int(lease_seconds)

    def _execute() -> dict[str, Any]:
        # 在上下文副本里绑定链路 ID：调度器自己的日志也能带上它，并且不会把
        # 本次执行的 ID 残留到调用线程（后台线程会被下一次任务复用）。
        run_context.bind(correlation_id=correlation_id)
        LOGGER.info(
            "调度任务开始 job=%s worker=%s correlation_id=%s",
            job.key,
            worker_id,
            correlation_id,
            extra={"correlation_id": correlation_id},
        )
        record = scheduler.run_job(job, now=now, worker_id=worker_id, **kwargs)
        run_id = str(record.get("run_id") or "")
        status = str(record.get("status") or "")
        if status == "error":
            detail = record.get("detail") or {}
            LOGGER.warning(
                "调度任务失败 job=%s run_id=%s status=%s error=%s correlation_id=%s",
                job.key,
                run_id,
                status,
                detail.get("error", ""),
                correlation_id,
                extra={"run_id": run_id, "correlation_id": correlation_id},
            )
        else:
            LOGGER.info(
                "调度任务结束 job=%s run_id=%s status=%s correlation_id=%s",
                job.key,
                run_id,
                status,
                correlation_id,
                extra={"run_id": run_id, "correlation_id": correlation_id},
            )
        return record

    record = contextvars.copy_context().run(_execute)
    return {**record, "correlation_id": correlation_id}
