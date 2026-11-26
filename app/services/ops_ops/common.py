"""app.services.ops_ops.common：ops.py 拆分实现（R14 纯搬移）。"""

from __future__ import annotations

from typing import Any
from datetime import date, datetime, timedelta, timezone
from app.db import connect, json_dump, json_load, row_dict, utc_now
import logging

LOGGER = logging.getLogger("app.services.ops")


def _now(now: datetime | None = None) -> datetime:
    return now or datetime.now(timezone.utc)


def _day_bounds(day: str | None = None, *, now: datetime | None = None) -> tuple[str, str, str]:
    """返回 (report_date, start_iso, end_iso)。"""
    if day:
        base = date.fromisoformat(day)
    else:
        base = _now(now).date()
    start = datetime(
        base.year, base.month, base.day, tzinfo=timezone.utc
    ).isoformat()
    end = (
        datetime(base.year, base.month, base.day, tzinfo=timezone.utc)
        + timedelta(days=1)
    ).isoformat()
    return base.isoformat(), start, end


def _ratio(part: int | None, whole: int | None) -> float | None:
    if not whole:
        return None
    return round(part / whole, 4)


def _json_dict(value: Any) -> dict[str, Any]:
    """把可能损坏的 JSON 列解析成 dict；损坏时返回空 dict 而不是让日报整体失败。"""
    try:
        parsed = json_load(str(value or ""), {})
    except ValueError:
        return {}
    return parsed if isinstance(parsed, dict) else {}


def _count_by(rows: list[dict[str, Any]], field: str) -> dict[str, int]:
    result: dict[str, int] = {}
    for row in rows:
        key = row.get(field) or "unknown"
        result[str(key)] = result.get(str(key), 0) + 1
    return result


def _status_of(payload: dict[str, Any]) -> str:
    if "all_passed" in payload:
        return "ok" if payload["all_passed"] else "attention"
    stability = payload.get("stability")
    if isinstance(stability, dict) and stability.get("status") == "degraded":
        return "degraded"
    return "ok"
