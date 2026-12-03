"""反反爬能力层只读接口：能力快照、风险确认、采集结果人工收口。"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Body

from app.routes.common import *  # noqa: F401,F403

router = APIRouter()


@router.get("/api/capability")
def capability_snapshot():
    """当前采集身份、风险账本、HTTP 观测与发布真实性汇总（只读）。"""
    from app.services.xhs_capability import gate, ledger

    account = gate.active_collection_account()
    snapshot = gate.snapshot()
    snapshot["open_risk_events"] = ledger.open_risk_events(account_id=account)
    return snapshot


@router.get("/api/capability/account-health")
def capability_account_health():
    """账号健康看板：身份、风险、采集成功率、发布四态与人工干预（只读）。"""
    from app.services.xhs_capability import account_health, gate

    return account_health.snapshot(account_id=gate.active_collection_account())


@router.post("/api/capability/risk/ack")
def capability_risk_ack(payload: dict[str, Any] = Body(default={})):
    """人工确认风险事件；确认后才能解除 hard 风控的采集阻断。"""
    from app.services.xhs_capability import contracts, gate, ledger

    account = str(payload.get("account_id") or gate.active_collection_account())
    raw_event = payload.get("event_id")
    try:
        event_id = int(raw_event) if raw_event not in (None, "") else None
    except (TypeError, ValueError):
        raise api_error(400, ValueError("event_id 必须是整数")) from None
    if event_id is None and not account:
        # 空 body 不能一键清空所有风控：必须指定事件，或先选择采集账号。
        raise api_error(400, ValueError("请提供 event_id（或先选择采集账号）"))
    acknowledged = ledger.acknowledge_risk_events(
        account_id=account,
        event_id=event_id,
        # 未指定事件时只关闭需要人工确认的硬信号；captcha/429/403 冷却留给时间窗口。
        signals=(
            None
            if event_id is not None
            else (*contracts.HARD_RISK_SIGNALS, contracts.RISK_LOGIN_REQUIRED)
        ),
    )
    return {
        "acknowledged": acknowledged,
        "account_id": account,
        "risk": ledger.risk_status(account),
    }


@router.post("/api/xhs/collect/{run_id}/resolve")
def collect_run_resolve(run_id: str):
    """人工收口一个采集失败/暂停任务，避免「发没发出去」长期悬空。"""
    from app.services.collection import resolve_run

    try:
        return resolve_run(run_id)
    except ValueError as exc:
        raise api_error(404, exc) from exc
