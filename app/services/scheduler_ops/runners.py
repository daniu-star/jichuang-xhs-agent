"""app.services.scheduler_ops.runners：scheduler.py 拆分实现（R14 纯搬移）。"""

from __future__ import annotations

from typing import Any, Callable
from datetime import datetime, timedelta, time as clock_time, timezone
from app.config import settings
from app.services.scheduler_ops.config import (
    DailyJob,
    JOBS,
)
from app.services.scheduler_ops.common import (
    LOGGER,
    _job_time,
)


# --- 运行器 -----------------------------------------------------------------
def _run_trend_collect() -> dict[str, Any]:
    from app.services import collection, trends

    keywords = [item.strip() for item in settings.trend_keywords.split(",") if item.strip()]
    if not keywords:
        return {"skipped": "未配置 TREND_KEYWORDS，热点任务不执行"}
    task = trends.create_task({"keywords": keywords, "time_window": "24h", "limit": 20})
    run_id = task["run"]["id"]
    if not task.get("created", False):
        return {"skipped": "当日任务已存在（幂等复用）", "run_id": run_id}
    trends.run_task(run_id)
    return {"run_id": run_id, "status": collection.get_run(run_id)["status"]}


def _run_account_refresh() -> dict[str, Any]:
    from app.services import accounts

    result = accounts.collect_due_targets()
    return {
        "attempted": result["attempted"],
        "succeeded": result["succeeded"],
        "failed": result["failed"],
        "paused": [item["account_id"] for item in result["paused"]],
    }


def _run_daily_report() -> dict[str, Any]:
    from app.services import ops

    report = ops.daily_report(persist=True)
    return {"report_date": report["report_date"], "status": report["status"]}


def _run_publish_recovery_scan() -> dict[str, Any]:
    from app.services import publishing

    result = publishing.scan_due_recovery()
    return {
        "checked": result["checked"],
        "overdue": result["overdue"],
        "ids": result["ids"],
    }


def _run_archive_prune() -> dict[str, Any]:
    """每日清理诊断归档（launch_errors / publish-*.log）。

    R13 从 ``publishing.prepare()`` 主链路挪到这里：发布准备不再顺手做文件清理，
    维护动作按固定周期执行；``prune_all`` 内部永不抛异常，外面仍兜一层，避免
    单次维护失败拖垮整轮调度。
    """
    from app.services import archive_retention

    try:
        result = archive_retention.prune_all()
    except Exception:  # noqa: BLE001 - 维护动作失败不能影响其它定时任务
        LOGGER.warning("定时归档清理失败（不影响发布）", exc_info=True)
        return {"ok": False, "deleted": 0, "errors": 0}
    return {
        "ok": bool(result.get("ok")),
        "deleted": int(result.get("deleted") or 0),
        "errors": int(result.get("errors") or 0),
    }


RUNNERS: dict[str, Callable[[], dict[str, Any]]] = {
    "trend_collect": _run_trend_collect,
    "account_refresh": _run_account_refresh,
    "publish_recovery_scan": _run_publish_recovery_scan,
    "daily_report": _run_daily_report,
    "archive_prune": _run_archive_prune,
}


# --- 判定与执行 -------------------------------------------------------------
def due_jobs(now: datetime, state: dict[str, Any]) -> list[DailyJob]:
    """返回「今天该跑但还没跑」的任务；同一任务同一天只跑一次。

    纯函数，`state` 既可以是旧 JSON 结构，也可以由 `_daily_state` 从数据库投影，
    这样判定规则只有一份。failed/expired 不算完成，允许当天重试。
    """
    today = now.date().isoformat()
    last = state.get("jobs") or {}
    due: list[DailyJob] = []
    for job in JOBS:
        if now.time() < _job_time(job):
            continue
        record = last.get(job.key) or {}
        if record.get("date") == today and record.get("status") in {"ok", "skipped"}:
            continue
        due.append(job)
    return due
