from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

from app.db import connect, row_dict, utc_now
from app.services import agent, owner_accounts


LOCAL_TZ = timezone(timedelta(hours=8))
STATUSES = ("idea", "draft", "review", "ready", "published")
# 只允许相邻推进或回退一步，避免拖拽/误操作把“已发布”直接改成“想法”。
TRANSITIONS: dict[str, set[str]] = {
    "idea": {"draft"},
    "draft": {"idea", "review"},
    "review": {"draft", "ready"},
    "ready": {"review", "published"},
    "published": {"ready"},
}


def _account(account_id: str = "") -> str:
    return account_id or owner_accounts.current_account_id()


def _parse_dt(value: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except (TypeError, ValueError) as exc:
        raise ValueError("计划时间必须是 ISO 格式，例如 2026-11-20T10:00:00+08:00") from exc
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=LOCAL_TZ)
    return parsed


def _parse_time(value: str) -> str:
    """统一存 UTC，避免不同时区偏移下按字符串比较出错。"""
    return _parse_dt(value).astimezone(timezone.utc).isoformat()


def _row(row: Any) -> dict[str, Any]:
    item = row_dict(row)
    item["job_title"] = item.pop("job_title", "") or ""
    item["job_status"] = item.pop("job_status", "") or ""
    return item


def _fetch(conn: Any, calendar_id: str, account_id: str) -> dict[str, Any]:
    row = conn.execute(
        """
        SELECT c.*, j.selected_title AS job_title, j.status AS job_status
        FROM content_calendar c
        LEFT JOIN content_jobs j ON j.id = c.job_id
        WHERE c.id = ? AND c.account_id = ?
        """,
        (calendar_id, account_id),
    ).fetchone()
    if not row:
        raise ValueError("日历计划不存在")
    return _row(row)


def create(
    job_id: int,
    *,
    account_id: str = "",
    planned_at: str,
    status: str = "idea",
    channel: str = "xiaohongshu",
    note: str = "",
) -> dict[str, Any]:
    account_id = _account(account_id)
    agent.get_job(job_id, account_id)
    planned_at = _parse_time(planned_at)
    status = str(status or "idea")
    if status not in STATUSES:
        raise ValueError(f"不支持的日历状态：{status}")
    now = utc_now()
    with connect() as conn:
        if conn.execute(
            "SELECT 1 FROM content_calendar WHERE job_id = ?", (job_id,)
        ).fetchone():
            raise ValueError("该内容已有日历计划，一条内容只安排一个计划位")
        calendar_id = f"cal-{uuid.uuid4().hex[:16]}"
        conn.execute(
            """
            INSERT INTO content_calendar
                (id, job_id, account_id, planned_at, status, channel, note,
                 reminded_at, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, '', ?, ?)
            """,
            (
                calendar_id,
                job_id,
                account_id,
                planned_at,
                status,
                str(channel or "xiaohongshu"),
                str(note or ""),
                now,
                now,
            ),
        )
        return _fetch(conn, calendar_id, account_id)


def get(calendar_id: str, *, account_id: str = "") -> dict[str, Any]:
    with connect() as conn:
        return _fetch(conn, calendar_id, _account(account_id))


def update(
    calendar_id: str,
    *,
    account_id: str = "",
    planned_at: str | None = None,
    status: str | None = None,
    channel: str | None = None,
    note: str | None = None,
) -> dict[str, Any]:
    account_id = _account(account_id)
    with connect() as conn:
        current = _fetch(conn, calendar_id, account_id)
        changes: dict[str, Any] = {}
        if planned_at is not None:
            changes["planned_at"] = _parse_time(planned_at)
        if status is not None:
            target = str(status)
            if target not in STATUSES:
                raise ValueError(f"不支持的日历状态：{target}")
            if target != current["status"] and target not in TRANSITIONS.get(
                current["status"], set()
            ):
                raise ValueError(
                    f"不允许从 {current['status']} 直接改为 {target}"
                )
            changes["status"] = target
        if channel is not None:
            changes["channel"] = str(channel)
        if note is not None:
            changes["note"] = str(note)
        if not changes:
            return current
        changes["updated_at"] = utc_now()
        assignments = ", ".join(f"{key} = ?" for key in changes)
        conn.execute(
            f"UPDATE content_calendar SET {assignments} WHERE id = ? AND account_id = ?",
            (*changes.values(), calendar_id, account_id),
        )
        return _fetch(conn, calendar_id, account_id)


def delete(calendar_id: str, *, account_id: str = "") -> bool:
    account_id = _account(account_id)
    with connect() as conn:
        _fetch(conn, calendar_id, account_id)
        conn.execute(
            "DELETE FROM content_calendar WHERE id = ? AND account_id = ?",
            (calendar_id, account_id),
        )
        return True


def list_range(
    start: str, end: str, *, account_id: str = ""
) -> list[dict[str, Any]]:
    account_id = _account(account_id)
    start = _parse_time(start)
    end = _parse_time(end)
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT c.*, j.selected_title AS job_title, j.status AS job_status
            FROM content_calendar c
            LEFT JOIN content_jobs j ON j.id = c.job_id
            WHERE c.account_id = ? AND c.planned_at >= ? AND c.planned_at < ?
            ORDER BY c.planned_at, c.id
            """,
            (account_id, start, end),
        ).fetchall()
    return [_row(row) for row in rows]


def list_week(anchor: str, *, account_id: str = "") -> list[dict[str, Any]]:
    day = _parse_dt(anchor).astimezone(LOCAL_TZ).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    start = day - timedelta(days=day.weekday())
    return list_range(
        start.isoformat(), (start + timedelta(days=7)).isoformat(), account_id=account_id
    )


def list_month(anchor: str, *, account_id: str = "") -> list[dict[str, Any]]:
    day = _parse_dt(anchor).astimezone(LOCAL_TZ).replace(
        day=1, hour=0, minute=0, second=0, microsecond=0
    )
    end = (day.replace(year=day.year + 1, month=1) if day.month == 12
           else day.replace(month=day.month + 1))
    return list_range(day.isoformat(), end.isoformat(), account_id=account_id)


def mark_reminded(calendar_id: str, *, account_id: str = "") -> dict[str, Any]:
    account_id = _account(account_id)
    now = utc_now()
    with connect() as conn:
        _fetch(conn, calendar_id, account_id)
        conn.execute(
            "UPDATE content_calendar SET reminded_at = ?, updated_at = ?"
            " WHERE id = ? AND account_id = ?",
            (now, now, calendar_id, account_id),
        )
        return _fetch(conn, calendar_id, account_id)


def due_reminders(*, account_id: str = "", now: str | None = None) -> list[dict[str, Any]]:
    account_id = _account(account_id)
    now = _parse_time(now or utc_now())
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT c.*, j.selected_title AS job_title, j.status AS job_status
            FROM content_calendar c
            LEFT JOIN content_jobs j ON j.id = c.job_id
            WHERE c.account_id = ? AND c.planned_at <= ?
              AND c.reminded_at = '' AND c.status != 'published'
            ORDER BY c.planned_at, c.id
            """,
            (account_id, now),
        ).fetchall()
    return [_row(row) for row in rows]
