"""采集/登录/发布前置闸门（任务书 C1/C2、T2.4）。

判定顺序：风险账本 → 当日预算 → 身份就绪 → 观测回写。任何一步不满足都必须
在发请求之前拒绝，而不是等失败后再解释。
"""

from __future__ import annotations

from typing import Any

from app.services.behavior_ops import limits
from app.services.xhs_capability import contracts, identity, ledger, transport


def active_collection_account() -> str:
    """当前工作区选中的采集账号 key（仅用于账本归属，不代表鉴权）。"""
    try:
        from app.services import integrations

        return str(integrations.load_workspace().get("collection_account_key") or "")
    except Exception:  # noqa: BLE001 - 读不到工作区时按全局账号归属，不影响判定
        return ""


def _blocked(reason: str, **kwargs: Any) -> contracts.RiskDecision:
    return contracts.RiskDecision(
        blocked=True,
        status=contracts.DECISION_BLOCKED,
        reason=reason,
        **kwargs,
    )


def check_collection_gate(
    *, task_type: str = "collect", account_id: str = ""
) -> contracts.RiskDecision:
    """采集前置判定：风险 / 预算 / 身份 / 观测回写。"""
    account = account_id or active_collection_account()
    risk = ledger.risk_status(account)
    if risk["blocked"]:
        return _blocked(
            str(risk["reason"]),
            retry_after_seconds=int(risk.get("retry_after_seconds") or 0),
            next_allowed_at=str(risk.get("next_allowed_at") or ""),
            details={"risk": risk, "account_id": account},
        )

    budget = limits.daily_budget_status(task_type, account, enforce_cooldown=False)
    if not budget.get("allowed", True):
        return _blocked(
            str(budget.get("reason") or "当日预算已用尽"),
            details={"budget": budget, "account_id": account},
        )

    ready = identity.snapshot()
    if not ready["ready"]:
        return _blocked(
            "采集身份未就绪：" + str(ready["reason"]),
            details={"identity": ready, "account_id": account},
        )

    observed = ledger.http_summary(account_id=account)
    if not observed["observed"]:
        # 允许冷启动，但必须降级并记录：第一条请求失败时没有历史可对照。
        # 只在还没有未关闭的冷启动事件时写一次，避免每次闸门调用都刷一条。
        pending_cold_start = any(
            str(event.get("signal") or "") == "cold_start_observation"
            for event in ledger.open_risk_events(account_id=account)
        )
        if not pending_cold_start:
            ledger.record_risk_event(
                signal="cold_start_observation",
                account_id=account,
                source="gate",
                detail={"task_type": task_type},
            )
        return contracts.RiskDecision(
            blocked=False,
            status=contracts.DECISION_DEGRADED,
            reason="尚无 HTTP 观测记录：本次只允许 1 条只读目标，先建立回写证据",
            retry_after_seconds=0,
            details={"identity": ready, "observed": observed, "account_id": account},
        )

    return contracts.RiskDecision(
        blocked=False,
        status=contracts.DECISION_ALLOW,
        reason="风险、预算、身份、观测回写四项通过",
        details={"identity": ready, "observed": observed, "account_id": account},
    )


def check_login_gate(*, account_id: str = "") -> contracts.RiskDecision:
    """登录/扫码前置：只检查强风险；登录本身是恢复手段，不因弱风控被拦。"""
    account = account_id or active_collection_account()
    risk = ledger.risk_status(account)
    if risk["blocked"] and risk.get("status") == "capture_required":
        return _blocked(
            str(risk["reason"]),
            retry_after_seconds=int(risk.get("retry_after_seconds") or 0),
            next_allowed_at=str(risk.get("next_allowed_at") or ""),
            details={"risk": risk, "account_id": account},
        )
    return contracts.RiskDecision(
        blocked=False,
        status=contracts.DECISION_ALLOW,
        reason="登录前置检查通过",
        details={"account_id": account},
    )


def check_publish_gate(*, account_id: str = "") -> contracts.RiskDecision:
    """发布前置：强风控/登录失效期间不允许继续自动发布；其余交给既有 circuit_decision。

    采集侧的软冷却（captcha/429/403）不跨域拦截发布，只有 hard 风控与登录失效才阻断。
    """
    account = account_id or active_collection_account()
    risk = ledger.risk_status(account)
    if risk["blocked"] and str(risk.get("status")) in {"capture_required", "login_required"}:
        return _blocked(
            str(risk["reason"]),
            retry_after_seconds=int(risk.get("retry_after_seconds") or 0),
            next_allowed_at=str(risk.get("next_allowed_at") or ""),
            details={"risk": risk, "account_id": account},
        )
    return contracts.RiskDecision(
        blocked=False,
        status=contracts.DECISION_ALLOW,
        reason="发布前置风险检查通过",
        details={"account_id": account},
    )


def snapshot() -> dict[str, Any]:
    """供 /api/capability 与 health 使用的只读快照。"""
    account = active_collection_account()
    return {
        "account_id": account,
        "identity": identity.snapshot(),
        "risk": ledger.risk_status(account),
        "http": ledger.http_summary(account_id=account),
        "publish": ledger.publish_snapshot(),
        "transport": transport.snapshot(),
    }
