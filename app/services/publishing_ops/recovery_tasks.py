"""发布后 24h/72h/7d 回收任务：生成、列表、扫描、跳过、记录结果。"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

from app.db import connect, json_dump, row_dict, utc_now
from app.services import run_context
from app.services.metrics import COUNT_FIELDS, field_status, parse_timestamp
from app.services.publisher import get_publish_session
from app.services.publishing_ops.config import LOGGER, PublishError, RECOVERY_SKIP_REASONS, RECOVERY_TASK_STATUSES, RECOVERY_WINDOWS, RecoveryStateError
from app.services.publishing_ops.recovery import _recovery_derived, _recovery_now, _recovery_summary

# --- 4.6.9 发布后回收任务 -------------------------------------------------


def create_recovery_tasks(session_id: str, *, now: datetime | None = None) -> dict[str, Any]:
    session = get_publish_session(session_id)
    if session["status"] != "published":
        raise PublishError("只有发布成功的会话才创建回收任务")
    base = parse_timestamp(session["updated_at"] or utc_now())
    moment = now or datetime.now(timezone.utc)
    created: list[dict[str, Any]] = []
    created_count = 0
    with connect() as conn:
        stamp = utc_now()
        before_changes = conn.total_changes
        for hours in RECOVERY_WINDOWS:
            due = (base + timedelta(hours=hours)).isoformat()
            conn.execute(
                """
                INSERT INTO publish_recovery_tasks
                (session_id, window_hours, status, due_at, next_due_at,
                 created_at, updated_at)
                VALUES (?, ?, 'pending', ?, ?, ?, ?)
                ON CONFLICT(session_id, window_hours) DO NOTHING
                """,
                (session_id, hours, due, due, stamp, stamp),
            )
            created.append({"window_hours": hours, "due_at": due})
        created_count = conn.total_changes - before_changes
        tasks = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM publish_recovery_tasks WHERE session_id = ?"
                " ORDER BY window_hours",
                (session_id,),
            ).fetchall()
        ]
    LOGGER.info(
        "发布回收任务创建 run_id=%s windows=%s created=%s correlation_id=%s",
        session_id,
        [item["window_hours"] for item in created],
        created_count,
        run_context.current().correlation_id,
        extra={
            "run_id": str(session_id),
            "correlation_id": str(run_context.current().correlation_id or ""),
        },
    )
    return {
        "session_id": session_id,
        "tasks": tasks,
        "created_count": created_count,
        "windows": created,
        "pending": len([item for item in created if parse_timestamp(item["due_at"]) > moment]),
    }

def list_recovery_tasks(
    status: str = "", limit: int = 100, session_id: str = ""
) -> list[dict[str, Any]]:
    """旧版裸数组视图（``?format=legacy``）；``session_id`` 与新版列表同义。"""
    sql = "SELECT * FROM publish_recovery_tasks"
    params: list[Any] = []
    where: list[str] = []
    if status:
        where.append("status = ?")
        params.append(status)
    if session_id:
        where.append("session_id = ?")
        params.append(session_id)
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY due_at LIMIT ?"
    params.append(max(1, limit))
    with connect() as conn:
        rows = conn.execute(sql, tuple(params)).fetchall()
    return [row_dict(row) for row in rows]

def due_recovery_tasks(now: datetime | None = None) -> list[dict[str, Any]]:
    """到期未闭环任务：pending 已到点，或 status=overdue（可能仍在退避）。"""
    moment = _recovery_now(now).isoformat()
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT * FROM publish_recovery_tasks
            WHERE status IN ('pending', 'overdue') AND due_at <= ?
            ORDER BY due_at
            """,
            (moment,),
        ).fetchall()
    return [row_dict(row) for row in rows]

def get_recovery_task(session_id: str, window_hours: int) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM publish_recovery_tasks"
            " WHERE session_id = ? AND window_hours = ?",
            (session_id, int(window_hours)),
        ).fetchone()
    return row_dict(row) if row else None

def recovery_list(
    status: str = "",
    session_id: str = "",
    limit: int = 100,
    *,
    now: datetime | None = None,
) -> dict[str, Any]:
    """列表接口的新形状：items + summary；非法状态直接拒绝（不静默返回空）。"""
    if status and status not in RECOVERY_TASK_STATUSES:
        raise ValueError(
            f"status 只支持 {'/'.join(RECOVERY_TASK_STATUSES)}"
        )
    sql = (
        "SELECT t.*, s.status AS session_status, s.account_id AS account_id"
        " FROM publish_recovery_tasks t"
        " LEFT JOIN publish_sessions s ON s.id = t.session_id"
    )
    params: list[Any] = []
    where: list[str] = []
    if status:
        where.append("t.status = ?")
        params.append(status)
    if session_id:
        where.append("t.session_id = ?")
        params.append(session_id)
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY t.due_at LIMIT ?"
    params.append(max(1, int(limit)))
    with connect() as conn:
        rows = [row_dict(row) for row in conn.execute(sql, tuple(params)).fetchall()]
        all_rows = [row_dict(row) for row in conn.execute(
            "SELECT status, due_at FROM publish_recovery_tasks"
        ).fetchall()]
    moment = _recovery_now(now)
    return {
        "items": [
            _recovery_derived(
                row,
                now=moment,
                session_status=str(row.get("session_status") or ""),
                account_id=str(row.get("account_id") or ""),
            )
            for row in rows
        ],
        "summary": _recovery_summary(all_rows, now=moment),
    }

def scan_due_recovery(now: datetime | None = None) -> dict[str, Any]:
    """把到点的 pending 任务推进为 overdue；幂等，返回本次推进结果。

    能力边界（R5 口径，勿误读为「自动回收」）：本函数**只做逾期标记**——
    - 不写 `attempts` / `last_attempt_at` / `last_error`：这三个字段只在
      `recovery_executor.attempt_recovery()` 真正执行过一次抓取后才写入；
    - 不抓取任何指标、不写 `publish_outcomes`，因此不会伪造「已回收」；
    - 真正的抓取只能由人工触发 `POST /api/publish/recovery/{session_id}/{window}/attempt`
      （且 `JICHUANG_RECOVERY_EXECUTOR` 默认 off；live 通道未接入前 fail-closed）。
    调度器的 `publish_recovery_scan`（每天 10:00）只调用本函数。
    """
    moment = _recovery_now(now)
    stamp = moment.isoformat()
    with connect() as conn:
        pending_total = conn.execute(
            "SELECT COUNT(*) FROM publish_recovery_tasks WHERE status = 'pending'"
        ).fetchone()[0]
        due_rows = conn.execute(
            """
            SELECT session_id, window_hours FROM publish_recovery_tasks
            WHERE status = 'pending' AND due_at <= ?
            ORDER BY due_at
            """,
            (stamp,),
        ).fetchall()
        ids = [f"{row['session_id']}:{int(row['window_hours'])}" for row in due_rows]
        for row in due_rows:
            # 只改状态：attempts/指标由 attempt_recovery 独占写入，此处绝不触碰。
            conn.execute(
                """
                UPDATE publish_recovery_tasks
                SET status = 'overdue', updated_at = ?
                WHERE session_id = ? AND window_hours = ? AND status = 'pending'
                """,
                (stamp, row["session_id"], int(row["window_hours"])),
            )
    if ids:
        LOGGER.info("复盘回收扫描：%d 个任务转 overdue", len(ids))
    return {"checked": int(pending_total), "overdue": len(ids), "ids": ids}

def skip_recovery(
    session_id: str,
    window_hours: int,
    reason: str,
    *,
    note: str = "",
    now: datetime | None = None,
) -> dict[str, Any]:
    """人工放弃某个回收窗口；已 done 的任务不允许再 skip。"""
    if int(window_hours) not in RECOVERY_WINDOWS:
        raise ValueError(f"回收窗口只支持 {RECOVERY_WINDOWS}")
    if reason not in RECOVERY_SKIP_REASONS:
        raise ValueError(f"跳过原因只支持 {'/'.join(RECOVERY_SKIP_REASONS)}")
    moment = _recovery_now(now)
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM publish_recovery_tasks"
            " WHERE session_id = ? AND window_hours = ?",
            (session_id, int(window_hours)),
        ).fetchone()
        if not row:
            raise ValueError("回收任务不存在")
        if str(row["status"]) == "done":
            raise RecoveryStateError("已完成的回收任务不能跳过")
        conn.execute(
            """
            UPDATE publish_recovery_tasks
            SET status = 'skipped', skipped_reason = ?, next_due_at = '',
                updated_at = ?
            WHERE session_id = ? AND window_hours = ?
            """,
            (reason, moment.isoformat(), session_id, int(window_hours)),
        )
    if note:
        LOGGER.info(
            "复盘回收跳过 run_id=%s window_hours=%s reason=%s note=%s",
            session_id,
            window_hours,
            reason,
            note,
        )
    return {
        "session_id": session_id,
        "window_hours": int(window_hours),
        "status": "skipped",
        "skipped_reason": reason,
        "next_due_at": "",
    }

def record_outcome(
    session_id: str,
    window_hours: int,
    counts: dict[str, Any],
    *,
    metrics_source: str = "manual",
    source_tier: str = "C",
    content_id: str | None = None,
    account_id: str | None = None,
    resolved_by: str = "manual",
) -> dict[str, Any]:
    """写入某回收窗口的互动计数；缺失字段保持 NULL。

    账号与内容一律从发布会话派生：客户端传入的值只作为一致性校验输入，
    与绑定的会话不一致时直接拒绝，避免错号、错内容写入运营数据。
    """
    if window_hours not in RECOVERY_WINDOWS:
        raise PublishError(f"回收窗口只支持 {RECOVERY_WINDOWS}")
    session = get_publish_session(session_id)
    bound_account = str(session.get("account_id") or "")
    if account_id and bound_account and account_id != bound_account:
        raise PublishError(
            f"回收数据的账号（{account_id}）与发布会话绑定的账号（{bound_account}）不一致"
        )
    if account_id and not bound_account:
        raise PublishError(
            "发布会话未绑定账号，不能按指定账号写入回收数据；请先补全会话账号绑定"
        )
    statuses = field_status(counts, COUNT_FIELDS)
    values = {
        name: (None if counts.get(name) is None else int(counts[name]))
        for name in COUNT_FIELDS
    }
    now = utc_now()
    session_job_id = session.get("content_job_id")
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO publish_outcomes
            (publish_session_id, window_hours, content_id, account_id, content_job_id,
             likes, saves, comments, shares, impressions, views, metrics_source,
             source_tier, field_status_json, collected_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(publish_session_id, window_hours) DO UPDATE SET
                likes = excluded.likes,
                saves = excluded.saves,
                comments = excluded.comments,
                shares = excluded.shares,
                impressions = excluded.impressions,
                views = excluded.views,
                metrics_source = excluded.metrics_source,
                source_tier = excluded.source_tier,
                field_status_json = excluded.field_status_json,
                collected_at = excluded.collected_at
            """,
            (
                session_id,
                window_hours,
                content_id or session.get("content_id"),
                bound_account,
                session_job_id,
                values["likes"],
                values["saves"],
                values["comments"],
                values["shares"],
                values["impressions"],
                values["views"],
                metrics_source,
                source_tier,
                json_dump(statuses),
                now,
            ),
        )
        conn.execute(
            """
            UPDATE publish_recovery_tasks
            SET status = 'done', resolved_by = ?, next_due_at = '',
                updated_at = ?
            WHERE session_id = ? AND window_hours = ?
            """,
            (resolved_by or "manual", now, session_id, window_hours),
        )
    LOGGER.info(
        "发布回收数据写入 run_id=%s window_hours=%s metrics_source=%s correlation_id=%s",
        session_id,
        window_hours,
        metrics_source,
        run_context.current().correlation_id,
        extra={
            "run_id": str(session_id),
            "correlation_id": str(run_context.current().correlation_id or ""),
        },
    )
    return {
        "session_id": session_id,
        "window_hours": window_hours,
        "counts": values,
        "field_status": statuses,
        "collected_at": now,
    }
