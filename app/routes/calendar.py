from __future__ import annotations

from fastapi import APIRouter

from app.routes.common import *  # noqa: F401,F403

router = APIRouter()


@router.get("/api/calendar")
def calendar_range(start: str, end: str):
    try:
        return content_calendar.list_range(
            start, end, account_id=owner_accounts.current_account_id()
        )
    except ValueError as exc:
        raise api_error(400, exc) from exc


@router.get("/api/calendar/week")
def calendar_week(anchor: str = ""):
    try:
        return content_calendar.list_week(
            anchor or _calendar_now(), account_id=owner_accounts.current_account_id()
        )
    except ValueError as exc:
        raise api_error(400, exc) from exc


@router.get("/api/calendar/month")
def calendar_month(anchor: str = ""):
    try:
        return content_calendar.list_month(
            anchor or _calendar_now(), account_id=owner_accounts.current_account_id()
        )
    except ValueError as exc:
        raise api_error(400, exc) from exc


@router.get("/api/calendar/due")
def calendar_due(now: str = ""):
    try:
        return content_calendar.due_reminders(
            now=now or None, account_id=owner_accounts.current_account_id()
        )
    except ValueError as exc:
        raise api_error(400, exc) from exc


@router.post("/api/calendar")
def calendar_create(payload: CalendarCreateInput):
    try:
        return content_calendar.create(
            payload.job_id,
            account_id=owner_accounts.current_account_id(),
            planned_at=payload.planned_at,
            status=payload.status,
            channel=payload.channel,
            note=payload.note,
        )
    except ValueError as exc:
        raise api_error(400, exc) from exc


@router.patch("/api/calendar/{calendar_id}")
def calendar_update(calendar_id: str, payload: CalendarUpdateInput):
    try:
        return content_calendar.update(
            calendar_id,
            account_id=owner_accounts.current_account_id(),
            **payload.model_dump(exclude_unset=True),
        )
    except ValueError as exc:
        raise api_error(404, exc) from exc


@router.delete("/api/calendar/{calendar_id}")
def calendar_delete(calendar_id: str):
    try:
        content_calendar.delete(
            calendar_id, account_id=owner_accounts.current_account_id()
        )
        return {"deleted": True}
    except ValueError as exc:
        raise api_error(404, exc) from exc


@router.post("/api/calendar/{calendar_id}/remind")
def calendar_remind(calendar_id: str):
    try:
        return content_calendar.mark_reminded(
            calendar_id, account_id=owner_accounts.current_account_id()
        )
    except ValueError as exc:
        raise api_error(404, exc) from exc
