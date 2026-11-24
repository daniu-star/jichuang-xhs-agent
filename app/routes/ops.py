from __future__ import annotations

from fastapi import APIRouter

from app.routes.common import *  # noqa: F401,F403

router = APIRouter()


@router.get("/api/behavior/overview")
def behavior_overview_endpoint():
    return behavior.behavior_overview()


@router.get("/api/behavior/actions")
def behavior_actions(
    task_id: str = Query(default=""), limit: int = Query(default=200, ge=1, le=1000)
):
    return behavior.list_actions(task_id=task_id, limit=limit)


@router.get("/api/behavior/budgets")
def behavior_budgets():
    return {name: behavior.budget_for(name) for name in behavior.TASK_TYPES}


@router.post("/api/behavior/budgets")
def behavior_budget_set(payload: BehaviorBudgetInput):
    try:
        return behavior.set_budget(
            payload.task_type,
            daily_limit=payload.daily_limit,
            cooldown_minutes=payload.cooldown_minutes,
            max_attempts=payload.max_attempts,
            backoff_minutes=payload.backoff_minutes,
        )
    except ValueError as exc:
        raise api_error(400, exc) from exc


@router.get("/api/behavior/stability")
def behavior_stability(days: int = Query(default=1, ge=1, le=30)):
    return {
        "report": behavior.stability_report(days=days),
        "expansion": behavior.frequency_expansion_allowed(),
        "snapshots": behavior.list_stability_snapshots(limit=10),
    }


@router.post("/api/behavior/stability")
def behavior_stability_record(days: int = Query(default=1, ge=1, le=30)):
    return behavior.record_stability_snapshot(days=days)


@router.get("/api/ops/overview")
def ops_overview_endpoint():
    return ops.ops_overview()


@router.get("/api/ops/daily")
def ops_daily(
    day: str = Query(default=""),
    persist: bool = Query(default=False),
):
    return ops.daily_report(day or None, persist=persist)


@router.get("/api/ops/checkpoints")
def ops_checkpoints(day: str = Query(default="")):
    return {"ops_version": ops.OPS_VERSION, "items": ops.checkpoints(day or None)}


@router.get("/api/ops/weekly")
def ops_weekly(days: int = Query(default=7, ge=1, le=90)):
    return ops.weekly_review(days=days)


@router.get("/api/ops/frequency")
def ops_frequency(days: int = Query(default=30, ge=1, le=180)):
    return ops.frequency_comparison(days=days)


@router.get("/api/ops/gate")
def ops_gate():
    return ops.gate_status()


@router.get("/api/ops/capabilities")
def ops_capabilities():
    return ops.capability_decisions()


@router.get("/api/ops/reports")
def ops_reports(kind: str = Query(default=""), limit: int = Query(default=30, ge=1, le=200)):
    return {"items": ops.list_reports(kind=kind, limit=limit)}


@router.get("/api/ops/schedule")
def ops_schedule():
    """每日定时任务：配置、今日是否到期、上次运行结果。"""
    return schedule_overview()


@router.post("/api/ops/schedule/run")
def ops_schedule_run(worker_id: str = Query(default="manual-api")):
    """立即执行到期任务，便于人工补跑或验证配置。

    走与常驻调度器相同的 claim/lease 状态机：已完成或正被其它 worker 持有的任务不会重复执行。
    """
    return {
        "executed": run_due(worker_id=worker_id),
        "storage": "sqlite:scheduled_jobs",
    }


@router.get("/api/ops/schedule/history")
def ops_schedule_history(
    job_key: str = Query(default=""), limit: int = Query(default=20, ge=1, le=200)
):
    """调度运行历史：含状态、尝试次数、run_id、错误与建议动作。"""
    return {"items": list_runs(job_key or None, limit=limit)}


@router.post("/api/ops/schedule/recover")
def ops_schedule_recover():
    """手动回收过期租约（启动时已自动执行一次）。"""
    recovered = recover_expired()
    return {"recovered": recovered, "count": len(recovered)}


@router.post("/api/ops/recovery/scan")
def ops_recovery_scan():
    """手动触发一次复盘到期扫描（幂等；与每日 10:00 调度共用同一状态机）。"""
    return publishing.scan_due_recovery()
