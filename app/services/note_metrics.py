from __future__ import annotations

import uuid
from typing import Any

from app.db import connect, json_dump, row_dict, utc_now
from app.services import agent, owner_accounts


WINDOWS = (24, 72, 168)
COUNT_FIELDS = ("views", "likes", "collects", "comments", "shares")


def _account(account_id: str = "") -> str:
    return account_id or owner_accounts.current_account_id()


def _count(value: Any) -> int | None:
    if value is None or value == "":
        return None
    return max(0, int(value))


def _row(row: Any) -> dict[str, Any]:
    item = row_dict(row)
    item["raw"] = item.pop("raw_json", "{}")
    return item


def _upsert(
    *,
    job: dict[str, Any],
    session_id: str,
    note_url: str,
    window_hours: int,
    values: dict[str, Any],
    source: str,
    cover_asset_id: int | None,
    title: str,
    hook: str,
) -> dict[str, Any]:
    now = utc_now()
    session_key = session_id or f"manual:{job['id']}"
    with connect() as conn:
        if session_id:
            existing = conn.execute(
                "SELECT id, publish_session_id FROM note_metrics"
                " WHERE publish_session_id = ? AND window_hours = ?",
                (session_key, window_hours),
            ).fetchone()
        else:
            existing = conn.execute(
                "SELECT id, publish_session_id FROM note_metrics"
                " WHERE job_id = ? AND window_hours = ?"
                " ORDER BY captured_at DESC, id DESC LIMIT 1",
                (job["id"], window_hours),
            ).fetchone()
            if existing:
                session_key = str(existing["publish_session_id"] or session_key)
        values_json = json_dump(values)
        if existing:
            metric_id = existing["id"]
            conn.execute(
                """
                UPDATE note_metrics
                SET job_id = ?, note_url = ?, captured_at = ?, views = ?, likes = ?,
                    collects = ?, comments = ?, shares = ?, cover_asset_id = ?,
                    title = ?, hook = ?, source = ?, raw_json = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    job["id"],
                    note_url,
                    now,
                    _count(values.get("views")),
                    _count(values.get("likes")),
                    _count(values.get("collects", values.get("saves"))),
                    _count(values.get("comments")),
                    _count(values.get("shares")),
                    cover_asset_id,
                    title,
                    hook,
                    source,
                    values_json,
                    now,
                    metric_id,
                ),
            )
        else:
            metric_id = f"nm-{uuid.uuid4().hex[:16]}"
            conn.execute(
                """
                INSERT INTO note_metrics
                    (id, job_id, publish_session_id, note_url, captured_at, window_hours,
                     views, likes, collects, comments, shares, cover_asset_id, title,
                     hook, source, raw_json, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    metric_id,
                    job["id"],
                    session_key,
                    note_url,
                    now,
                    window_hours,
                    _count(values.get("views")),
                    _count(values.get("likes")),
                    _count(values.get("collects", values.get("saves"))),
                    _count(values.get("comments")),
                    _count(values.get("shares")),
                    cover_asset_id,
                    title,
                    hook,
                    source,
                    values_json,
                    now,
                    now,
                ),
            )
        row = conn.execute("SELECT * FROM note_metrics WHERE id = ?", (metric_id,)).fetchone()
        return _row(row)


def _cover_id(job_id: int) -> int | None:
    with connect() as conn:
        row = conn.execute(
            """
            SELECT id FROM content_assets
            WHERE job_id = ? AND selected = 1 AND is_cover = 1
            ORDER BY position, id LIMIT 1
            """,
            (job_id,),
        ).fetchone()
    return int(row["id"]) if row else None


def capture(
    job_id: int,
    *,
    account_id: str = "",
    session_id: str = "",
    window_hours: int = 24,
    values: dict[str, Any] | None = None,
    source: str = "creator",
    note_url: str = "",
    cover_asset_id: int | None = None,
) -> dict[str, Any]:
    account_id = _account(account_id)
    job = agent.get_job(job_id, account_id)
    window_hours = int(window_hours)
    if window_hours not in WINDOWS:
        raise ValueError("指标窗口只支持 24 / 72 / 168 小时")
    if session_id:
        with connect() as conn:
            session = conn.execute(
                "SELECT * FROM publish_sessions WHERE id = ?", (session_id,)
            ).fetchone()
        if not session:
            raise ValueError("发布会话不存在")
        if int(session["content_job_id"]) != int(job_id):
            raise ValueError("发布会话与内容任务不匹配")
        note_url = note_url or str(session["platform_url"] or "")
        if values is None:
            with connect() as conn:
                outcome = conn.execute(
                    "SELECT * FROM publish_outcomes"
                    " WHERE publish_session_id = ? AND window_hours = ?",
                    (session_id, window_hours),
                ).fetchone()
            if not outcome:
                raise ValueError("该会话暂无指标数据，请手动填写")
            values = {
                "views": outcome["views"],
                "likes": outcome["likes"],
                "collects": outcome["saves"],
                "comments": outcome["comments"],
                "shares": outcome["shares"],
            }
            source = str(outcome["metrics_source"] or "creator")
    if values is None:
        raise ValueError("缺少指标数据；请传入 values 或先采集发布结果")
    if cover_asset_id is None:
        cover_asset_id = _cover_id(job_id)
    return _upsert(
        job=job,
        session_id=session_id,
        note_url=note_url,
        window_hours=window_hours,
        values=values,
        source=source,
        cover_asset_id=cover_asset_id,
        title=str(job.get("selected_title") or ""),
        hook=str(job.get("selected_hook") or ""),
    )


def manual(
    job_id: int,
    *,
    account_id: str = "",
    window_hours: int = 24,
    values: dict[str, Any],
    note_url: str = "",
    cover_asset_id: int | None = None,
) -> dict[str, Any]:
    return capture(
        job_id,
        account_id=account_id,
        window_hours=window_hours,
        values=values,
        source="manual",
        note_url=note_url,
        cover_asset_id=cover_asset_id,
    )


def list_for_job(job_id: int, *, account_id: str = "") -> list[dict[str, Any]]:
    job = agent.get_job(job_id, _account(account_id))
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM note_metrics WHERE job_id = ? ORDER BY window_hours, captured_at",
            (job["id"],),
        ).fetchall()
    return [_row(row) for row in rows]
