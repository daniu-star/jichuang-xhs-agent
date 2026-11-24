"""回收任务的时间推导、汇总与派生展示字段。"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Iterable

from app.services.metrics import parse_timestamp
from app.services.publishing_ops.config import RECOVERY_OPEN_STATUSES, RECOVERY_TASK_STATUSES

def _recovery_now(now: datetime | None) -> datetime:
    return now or datetime.now(timezone.utc)

def _recovery_due(row: dict[str, Any]) -> datetime | None:
    try:
        return parse_timestamp(row.get("due_at") or "")
    except (TypeError, ValueError):
        return None

def _recovery_derived(
    row: dict[str, Any],
    *,
    now: datetime | None = None,
    session_status: str = "",
    account_id: str = "",
) -> dict[str, Any]:
    """派生逾期字段；不落库，避免时间冗余列与状态漂移。"""
    moment = _recovery_now(now)
    due = _recovery_due(row)
    status = str(row.get("status") or "")
    overdue_seconds = max(0, int((moment - due).total_seconds())) if due else 0
    is_overdue = (
        bool(due) and status in RECOVERY_OPEN_STATUSES and due <= moment
    )
    if not is_overdue:
        overdue_seconds = 0
    overdue_days = overdue_seconds // 86400
    if overdue_days > 3:
        reminder_level = "critical"
    elif overdue_days >= 1:
        reminder_level = "warning"
    else:
        reminder_level = "info"
    item = dict(row)
    item.update(
        {
            "is_overdue": is_overdue,
            "overdue_seconds": overdue_seconds,
            "overdue_days": overdue_days,
            "reminder_level": reminder_level,
            "session_status": session_status,
            "account_id": account_id,
        }
    )
    return item

def _recovery_summary(
    rows: Iterable[dict[str, Any]], *, now: datetime | None = None
) -> dict[str, Any]:
    moment = _recovery_now(now)
    counts = {status: 0 for status in RECOVERY_TASK_STATUSES}
    oldest_overdue_days = 0
    critical_overdue = 0
    for row in rows:
        status = str(row.get("status") or "")
        if status in counts:
            counts[status] += 1
        item = _recovery_derived(row, now=moment)
        if item["is_overdue"]:
            oldest_overdue_days = max(oldest_overdue_days, item["overdue_days"])
            if item["reminder_level"] == "critical":
                critical_overdue += 1
    return {
        **counts,
        "oldest_overdue_days": oldest_overdue_days,
        "critical_overdue": critical_overdue,
    }
