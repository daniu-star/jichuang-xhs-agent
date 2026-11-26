"""behavior 行为/预算/稳定性 拆分模块（R14 纯搬移）：limits.py，自 app/services/behavior.py:386-593 原样搬移。"""
from __future__ import annotations

import hashlib
import json
import logging
import random
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any

from app.config import settings
from app.db import connect, json_dump, json_load, row_dict, utc_now
from app.services import run_context
from app.services.metrics import parse_timestamp

from .core import (
    TASK_TYPES,
    DEFAULT_BUDGETS,
)

class TaskBlocked(RuntimeError):
    """任务因预算、锁或冷却被拒绝启动。"""


def lock_key(task_type: str, account_id: str) -> str:
    return f"{task_type}:{account_id or 'global'}"


def acquire_task_lock(
    task_type: str, account_id: str, task_id: str, ttl_minutes: int = 30
) -> dict[str, Any]:
    """同一账号同一时间只允许一个主任务；过期锁可被接管。"""
    key = lock_key(task_type, account_id)
    now = datetime.now(timezone.utc)
    expires = (now + timedelta(minutes=ttl_minutes)).isoformat()
    with connect() as conn:
        conn.execute(
            "DELETE FROM task_locks WHERE expires_at <= ?", (now.isoformat(),)
        )
        existing = conn.execute(
            "SELECT * FROM task_locks WHERE lock_key = ?", (key,)
        ).fetchone()
        if existing and existing["task_id"] != str(task_id):
            raise TaskBlocked(
                f"该账号已有 {task_type} 任务在运行（{existing['task_id']}），不允许并发"
            )
        conn.execute(
            """
            INSERT INTO task_locks
            (lock_key, task_id, task_type, account_id, acquired_at, expires_at)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(lock_key) DO UPDATE SET
                task_id = excluded.task_id,
                acquired_at = excluded.acquired_at,
                expires_at = excluded.expires_at
            """,
            (key, str(task_id), task_type, account_id, now.isoformat(), expires),
        )
    return {"lock_key": key, "task_id": str(task_id), "expires_at": expires}


def release_task_lock(task_type: str, account_id: str, task_id: str) -> bool:
    key = lock_key(task_type, account_id)
    with connect() as conn:
        cursor = conn.execute(
            "DELETE FROM task_locks WHERE lock_key = ? AND task_id = ?",
            (key, str(task_id)),
        )
    return cursor.rowcount > 0


def budget_for(task_type: str) -> dict[str, int]:
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM behavior_budgets WHERE task_type = ?", (task_type,)
        ).fetchone()
    if row:
        return {
            "daily_limit": row["daily_limit"],
            "cooldown_minutes": row["cooldown_minutes"],
            "max_attempts": row["max_attempts"],
            "backoff_minutes": row["backoff_minutes"],
        }
    return dict(DEFAULT_BUDGETS.get(task_type, DEFAULT_BUDGETS["collect"]))


def set_budget(
    task_type: str,
    *,
    daily_limit: int,
    cooldown_minutes: int,
    max_attempts: int = 2,
    backoff_minutes: int = 30,
) -> dict[str, Any]:
    if task_type not in TASK_TYPES:
        raise ValueError(f"不支持的任务类型：{task_type}")
    if daily_limit < 0 or cooldown_minutes < 0 or max_attempts < 1:
        raise ValueError("预算参数不合法")
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO behavior_budgets
            (task_type, daily_limit, cooldown_minutes, max_attempts,
             backoff_minutes, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(task_type) DO UPDATE SET
                daily_limit = excluded.daily_limit,
                cooldown_minutes = excluded.cooldown_minutes,
                max_attempts = excluded.max_attempts,
                backoff_minutes = excluded.backoff_minutes,
                updated_at = excluded.updated_at
            """,
            (
                task_type,
                daily_limit,
                cooldown_minutes,
                max_attempts,
                backoff_minutes,
                utc_now(),
            ),
        )
    return {"task_type": task_type, **budget_for(task_type)}


def _task_rows(task_type: str, since_iso: str) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM action_logs WHERE task_type = ? AND created_at >= ?"
            " ORDER BY id DESC",
            (task_type, since_iso),
        ).fetchall()
    return [row_dict(row) for row in rows]


def daily_budget_status(
    task_type: str, account_id: str = "", *, enforce_cooldown: bool = True
) -> dict[str, Any]:
    """当天预算与冷却状态；只读。

    `enforce_cooldown=False` 用于采集/观察：这类任务的节奏由账号自身的刷新策略
    （`due_targets`）决定，再叠一层全局冷却会误伤多账号串行刷新。
    """
    budget = budget_for(task_type)
    now = datetime.now(timezone.utc)
    day_start = now.replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
    sql = """
        SELECT DISTINCT task_id, MIN(created_at) AS started_at
        FROM action_logs
        WHERE task_type = ? AND created_at >= ?
    """
    params: list[Any] = [task_type, day_start]
    if account_id:
        sql += " AND account_id = ?"
        params.append(account_id)
    sql += " GROUP BY task_id ORDER BY started_at"
    with connect() as conn:
        rows = [row_dict(row) for row in conn.execute(sql, tuple(params)).fetchall()]
    tasks_today = len(rows)
    last_started = rows[-1]["started_at"] if rows else None
    minutes_since_last = None
    if last_started:
        minutes_since_last = round(
            (now - parse_timestamp(last_started)).total_seconds() / 60, 1
        )
    allowed = True
    reason = "预算允许"
    if tasks_today >= budget["daily_limit"]:
        allowed = False
        reason = f"今日已运行 {tasks_today}/{budget['daily_limit']} 个 {task_type} 任务"
    elif (
        enforce_cooldown
        and minutes_since_last is not None
        and minutes_since_last < budget["cooldown_minutes"]
    ):
        allowed = False
        reason = (
            f"距上一次 {task_type} 任务仅 {minutes_since_last} 分钟，"
            f"冷却要求 {budget['cooldown_minutes']} 分钟"
        )
    return {
        "task_type": task_type,
        "account_id": account_id,
        "budget": budget,
        "tasks_today": tasks_today,
        "minutes_since_last": minutes_since_last,
        "cooldown_enforced": enforce_cooldown,
        "allowed": allowed,
        "reason": reason,
    }


def backoff_status(task_type: str, task_id: str) -> dict[str, Any]:
    """失败后的退避：不立即连续重试（5.2.A）。"""
    budget = budget_for(task_type)
    with connect() as conn:
        failures = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM action_logs WHERE task_id = ? AND ok = 0"
                " ORDER BY id DESC",
                (str(task_id),),
            ).fetchall()
        ]
    if not failures:
        return {
            "attempts": 0,
            "max_attempts": budget["max_attempts"],
            "exhausted": False,
            "retry_after_minutes": 0,
            "reason": "无失败动作",
        }
    last = parse_timestamp(failures[0]["created_at"])
    retry_after = budget["backoff_minutes"] * max(1, len(failures))
    deadline = last + timedelta(minutes=retry_after)
    now = datetime.now(timezone.utc)
    return {
        "attempts": len(failures),
        "max_attempts": budget["max_attempts"],
        "exhausted": len(failures) >= budget["max_attempts"],
        "retry_after_minutes": retry_after,
        "retry_at": deadline.isoformat(),
        "can_retry_now": now >= deadline,
        "reason": (
            f"已失败 {len(failures)} 次，达到上限 {budget['max_attempts']}，转人工处理"
            if len(failures) >= budget["max_attempts"]
            else f"失败后退避 {retry_after} 分钟"
        ),
    }
