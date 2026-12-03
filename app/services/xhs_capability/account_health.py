"""账号健康看板数据：只读聚合，不发任何外部请求。

回答运营者最关心的五个问题：

1. 采集身份是否就绪（Cookie 名/来源，不读值）；
2. 风险账本是否被阻断、最近 24h 有没有风控信号；
3. 最近 7 天采集运行动数与成功率；
4. 发布结果四态的分布与未收口会话；
5. 最近 30 天人工干预（收口/确认）次数。

看板只消费本层已记录的观测与账本，不做任何平台探测，也不改变任何状态。
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

from app.db import connect, row_dict, utc_now
from app.services.xhs_capability import identity, ledger

_COLLECTION_WINDOW_DAYS = 7
_TAKEOVER_WINDOW_DAYS = 30
_UNRESOLVED_LIMIT = 5

_SUCCESS_STATUSES = {"completed"}
_FAILED_STATUSES = {"failed_terminal", "failed_retryable"}
_PAUSED_STATUSES = {
    "paused_login",
    "paused_verification",
    "paused_structure",
    "paused_structure_change",
    "waiting_login",
}


def _cutoff(days: int) -> str:
    return (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()


def _collection_stats(days: int) -> dict[str, Any]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT status, COUNT(*) AS total FROM collection_runs"
            " WHERE COALESCE(deleted_at, '') = '' AND started_at >= ?"
            " GROUP BY status",
            (_cutoff(days),),
        ).fetchall()
        last = conn.execute(
            "SELECT MAX(started_at) AS last_at FROM collection_runs"
            " WHERE COALESCE(deleted_at, '') = ''"
        ).fetchone()
    counts = {str(row[0] or "unknown"): int(row[1] or 0) for row in rows}
    total = sum(counts.values())
    completed = sum(counts.get(status, 0) for status in _SUCCESS_STATUSES)
    failed = sum(counts.get(status, 0) for status in _FAILED_STATUSES)
    paused = sum(counts.get(status, 0) for status in _PAUSED_STATUSES)
    success_rate = round(completed / total, 3) if total else None
    return {
        "window_days": days,
        "total": total,
        "completed": completed,
        "failed": failed,
        "paused": paused,
        "other": max(0, total - completed - failed - paused),
        "success_rate": success_rate,
        "status_counts": counts,
        "last_started_at": str((last[0] if last else "") or ""),
    }


def _manual_takeovers(days: int) -> dict[str, Any]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT event_type, COUNT(*) AS total, MAX(created_at) AS last_at"
            " FROM security_events"
            " WHERE created_at >= ?"
            " AND (action = 'resolve' OR event_type IN"
            " ('collection_run_resolved', 'publish_manual_resolution'))"
            " GROUP BY event_type",
            (_cutoff(days),),
        ).fetchall()
    by_type = {str(row[0] or "unknown"): int(row[1] or 0) for row in rows}
    return {
        "window_days": days,
        "total": sum(by_type.values()),
        "by_type": by_type,
        "last_at": max((str(row[2] or "") for row in rows), default=""),
    }


def _unresolved_sessions(limit: int) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT id, status, result_state, created_at, message"
            " FROM publish_sessions"
            " WHERE is_sandbox = 0"
            " AND result_state IN ('unresolved', 'unknown_publish_state')"
            " ORDER BY created_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [row_dict(row) for row in rows]


def _warnings(
    *,
    identity_state: dict[str, Any],
    risk: dict[str, Any],
    observed: dict[str, Any],
    publish: dict[str, Any],
    collection: dict[str, Any],
) -> list[dict[str, str]]:
    warnings: list[dict[str, str]] = []
    if not identity_state.get("ready"):
        warnings.append(
            {
                "level": "warning",
                "code": "identity_not_ready",
                "message": "采集身份未就绪：" + str(identity_state.get("reason") or ""),
            }
        )
    if risk.get("blocked"):
        warnings.append(
            {
                "level": "error",
                "code": "risk_blocked",
                "message": str(risk.get("reason") or "风险账本阻断中"),
            }
        )
    risk_events = list(observed.get("risk_events") or [])
    if risk_events:
        warnings.append(
            {
                "level": "warning",
                "code": "risk_observed",
                "message": f"最近 {observed.get('window_hours', 24)} 小时出现 "
                f"{len(risk_events)} 条风控相关响应，请先核对账本再继续采集",
            }
        )
    if int(publish.get("unresolved") or 0) > 0:
        warnings.append(
            {
                "level": "warning",
                "code": "publish_unresolved",
                "message": f"有 {int(publish.get('unresolved') or 0)} 条发布结果未收口，"
                "请到发布中心人工核对",
            }
        )
    success_rate = collection.get("success_rate")
    if success_rate is not None and success_rate < 0.8:
        warnings.append(
            {
                "level": "warning",
                "code": "collection_success_low",
                "message": f"最近 {collection.get('window_days', 7)} 天采集成功率 "
                f"{success_rate:.0%}，低于 80%",
            }
        )
    if not warnings:
        warnings.append(
            {"level": "ok", "code": "healthy", "message": "未发现需要立即处理的风险信号"}
        )
    return warnings


def snapshot(*, account_id: str = "", hours: int = 24) -> dict[str, Any]:
    """账号健康看板的只读快照。"""
    identity_state = identity.snapshot()
    risk = ledger.risk_status(account_id)
    observed = ledger.http_summary(account_id=account_id, hours=hours)
    publish = ledger.publish_snapshot()
    collection = _collection_stats(_COLLECTION_WINDOW_DAYS)
    takeovers = _manual_takeovers(_TAKEOVER_WINDOW_DAYS)
    unresolved = _unresolved_sessions(_UNRESOLVED_LIMIT)
    warnings = _warnings(
        identity_state=identity_state,
        risk=risk,
        observed=observed,
        publish=publish,
        collection=collection,
    )
    return {
        "generated_at": utc_now(),
        "account_id": account_id,
        "identity": identity_state,
        "risk": risk,
        "observed": observed,
        "publish": publish,
        "collection": collection,
        "manual_takeover": takeovers,
        "unresolved_sessions": unresolved,
        "warnings": warnings,
    }
