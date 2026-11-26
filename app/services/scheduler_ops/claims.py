"""app.services.scheduler_ops.claims：scheduler.py 拆分实现（R14 纯搬移）。"""

from __future__ import annotations

from typing import Any, Callable
from app.db import connect, json_dump, json_load, row_dict
from datetime import datetime, timedelta, time as clock_time, timezone
from app.services import run_context
import uuid
from app.services.scheduler_ops.config import (
    ACTIVE_STATUSES,
    DEFAULT_LEASE_SECONDS,
    ERROR_POLICY,
    FINISH_STATUSES,
    STATUS_CLAIMED,
    STATUS_EXPIRED,
    STATUS_FAILED,
    STATUS_PENDING,
    STATUS_RUNNING,
)
from app.services.scheduler_ops.common import (
    _local_iso,
    _now,
    _utc_iso,
)
from app.services.scheduler_ops.state import (
    _ensure_legacy_imported,
    _insert_pending_row,
)


def claim(
    job_key: str,
    scheduled_for: str,
    worker_id: str,
    lease_seconds: int = DEFAULT_LEASE_SECONDS,
    *,
    now: datetime | None = None,
) -> dict[str, Any] | None:
    """原子抢占某天某任务；已被有效租约占用时返回 None。

    并发安全依赖三点：`BEGIN IMMEDIATE` 写锁、带状态条件的单条 UPDATE、
    `UNIQUE (job_key, scheduled_for)`；`rowcount == 1` 才算抢占成功。
    可抢占的状态：pending / failed / expired，以及租约已过期的 claimed / running。
    """
    job_key = str(job_key).strip()
    scheduled_for = str(scheduled_for).strip()
    if not job_key or not scheduled_for:
        raise ValueError("job_key 与 scheduled_for 不能为空")
    moment = now or _now()
    lease = max(1, int(lease_seconds))
    worker = str(worker_id or "local").strip() or "local"
    stamp = _local_iso(moment)
    lease_until = _utc_iso(moment + timedelta(seconds=lease))
    run_id = uuid.uuid4().hex
    # 链路 ID：人工补跑沿用请求的 correlation_id，后台定时任务生成新的，
    # 这样「接口 → scheduled_jobs → 日志」三处能对齐同一个值。
    correlation_id = run_context.current().correlation_id or run_context.new_id()
    _ensure_legacy_imported()
    with connect() as conn:
        conn.execute("BEGIN IMMEDIATE")
        _insert_pending_row(conn, job_key, scheduled_for, stamp)
        cursor = conn.execute(
            """
            UPDATE scheduled_jobs
               SET status = ?, claimed_by = ?, lease_until = ?, attempt = attempt + 1,
                   run_id = ?, correlation_id = ?, started_at = ?, finished_at = NULL,
                   error = '', result_json = '{}', updated_at = ?
             WHERE job_key = ? AND scheduled_for = ?
               AND (
                    status IN (?, ?, ?)
                    OR (status IN (?, ?) AND (lease_until IS NULL OR lease_until < ?))
               )
            """,
            (
                STATUS_CLAIMED,
                worker,
                lease_until,
                run_id,
                correlation_id,
                stamp,
                stamp,
                job_key,
                scheduled_for,
                STATUS_PENDING,
                STATUS_FAILED,
                STATUS_EXPIRED,
                STATUS_CLAIMED,
                STATUS_RUNNING,
                _utc_iso(moment),
            ),
        )
        if cursor.rowcount != 1:
            return None
        row = conn.execute(
            "SELECT * FROM scheduled_jobs WHERE job_key = ? AND scheduled_for = ?",
            (job_key, scheduled_for),
        ).fetchone()
        payload = row_dict(row)
    payload["lease_seconds"] = lease
    return payload


def heartbeat(
    run_id: str,
    lease_seconds: int = DEFAULT_LEASE_SECONDS,
    *,
    now: datetime | None = None,
) -> bool:
    """续租；run_id 已不是所有者（被接管或已结束）时返回 False。"""
    moment = now or _now()
    lease = max(1, int(lease_seconds))
    with connect() as conn:
        cursor = conn.execute(
            """
            UPDATE scheduled_jobs
               SET lease_until = ?, updated_at = ?
             WHERE run_id = ? AND status IN (?, ?)
            """,
            (
                _utc_iso(moment + timedelta(seconds=lease)),
                _local_iso(moment),
                str(run_id),
                STATUS_CLAIMED,
                STATUS_RUNNING,
            ),
        )
        updated = cursor.rowcount == 1
    return updated


def finish(
    run_id: str,
    status: str,
    result: dict[str, Any] | None = None,
    error: str = "",
    *,
    now: datetime | None = None,
) -> dict[str, Any] | None:
    """落最终状态；run_id 已被接管时返回 None，绝不覆盖新执行者的结果。"""
    if status not in FINISH_STATUSES:
        raise ValueError(f"finish 不接受状态：{status}")
    moment = now or _now()
    stamp = _local_iso(moment)
    with connect() as conn:
        cursor = conn.execute(
            """
            UPDATE scheduled_jobs
               SET status = ?, result_json = ?, error = ?, finished_at = ?,
                   updated_at = ?, lease_until = NULL
             WHERE run_id = ? AND status IN (?, ?)
            """,
            (
                status,
                json_dump(result or {}),
                str(error or ""),
                stamp,
                stamp,
                str(run_id),
                STATUS_CLAIMED,
                STATUS_RUNNING,
            ),
        )
        if cursor.rowcount != 1:
            return None
        row = conn.execute(
            "SELECT * FROM scheduled_jobs WHERE run_id = ?", (str(run_id),)
        ).fetchone()
        payload = row_dict(row)
    return payload


def _mark_running(run_id: str, moment: datetime) -> bool:
    """claim → running；刚抢到租约后执行前调用，供状态机与审计区分。"""
    with connect() as conn:
        cursor = conn.execute(
            "UPDATE scheduled_jobs SET status = ?, updated_at = ?"
            " WHERE run_id = ? AND status = ?",
            (STATUS_RUNNING, _local_iso(moment), str(run_id), STATUS_CLAIMED),
        )
        marked = cursor.rowcount == 1
    return marked


def recover_expired(now: datetime | None = None) -> list[dict[str, Any]]:
    """把租约过期的 claimed/running 标记为 expired，返回被回收的任务。

    服务启动时调用一次即可；函数本身可重复调用，标记后由下一次 claim 接管
    （attempt 自增，旧 run_id 的 finish 会被拒绝）。
    """
    moment = now or _now()
    now_utc = _utc_iso(moment)
    stamp = _local_iso(moment)
    _ensure_legacy_imported()
    # 先只读探测，绝大多数 tick 没有过期租约，避免无谓地占用写锁
    with connect() as conn:
        candidate = conn.execute(
            """
            SELECT id FROM scheduled_jobs
             WHERE status IN (?, ?) AND (lease_until IS NULL OR lease_until < ?)
             LIMIT 1
            """,
            (STATUS_CLAIMED, STATUS_RUNNING, now_utc),
        ).fetchone()
    if candidate is None:
        return []
    with connect() as conn:
        conn.execute("BEGIN IMMEDIATE")
        rows = conn.execute(
            """
            SELECT * FROM scheduled_jobs
             WHERE status IN (?, ?) AND (lease_until IS NULL OR lease_until < ?)
             ORDER BY id
            """,
            (STATUS_CLAIMED, STATUS_RUNNING, now_utc),
        ).fetchall()
        if not rows:
            return []
        ids = [int(row["id"]) for row in rows]
        placeholders = ",".join("?" for _ in ids)
        policy = ERROR_POLICY["lease_lost"]
        result_json = json_dump(
            {
                "error_type": "lease_lost",
                "retryable": True,
                "human_required": policy["human_required"],
                "next_action": "由下一个 claim 接管重试",
                "recovered_at": stamp,
            }
        )
        error = "租约已过期：执行进程可能异常退出，任务待接管"
        conn.execute(
            f"""
            UPDATE scheduled_jobs
               SET status = ?, error = ?, result_json = ?, finished_at = ?,
                   updated_at = ?
             WHERE id IN ({placeholders}) AND status IN (?, ?)
            """,
            (STATUS_EXPIRED, error, result_json, stamp, stamp, *ids, *ACTIVE_STATUSES),
        )
    recovered: list[dict[str, Any]] = []
    for row in rows:
        item = row_dict(row)
        item.update(
            {
                "status": STATUS_EXPIRED,
                "error": error,
                "result_json": result_json,
                "finished_at": stamp,
                "updated_at": stamp,
                "next_action": "由下一个 claim 接管重试",
            }
        )
        recovered.append(item)
    return recovered
