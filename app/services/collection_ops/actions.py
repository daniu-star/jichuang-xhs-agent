"""collection 采集运行/快照 拆分模块（R14 纯搬移）：actions.py，自 app/services/collection.py:442-629 原样搬移。"""
from __future__ import annotations

import hashlib
import logging
import uuid
from typing import Any

from app.db import connect, json_dump, json_load, row_dict, utc_now
from app.services import run_context
from app.services.metrics import (
    COUNT_FIELDS,
    FIELD_MISSING,
    FIELD_PRESENT,
    bucket_start,
    count_or_none,
    coverage_ratio,
    field_status,
    normalize_timestamp,
    snapshot_delta,
)
from app.services.normalize import (
    make_excerpt,
    structure_signature,
    tag_signature,
    text_sha256,
)

from .runs import (
    LOGGER,
    STAGES,
    failure_policy,
    get_run,
)

def record_failure(
    run_id: str,
    *,
    stage: str,
    error_type: str,
    message: str = "",
) -> dict[str, Any]:
    """记录失败并落到对应状态；未知错误类型按不可自动重试处理。"""
    if stage not in STAGES:
        raise ValueError(f"未知采集阶段：{stage}")
    policy = failure_policy(error_type)
    now = utc_now()
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO collection_failures
            (run_id, stage, error_type, retryable, next_action, message, occurred_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run_id,
                stage,
                error_type,
                1 if policy["retryable"] else 0,
                policy["next_action"],
                message,
                now,
            ),
        )
        failure_id = int(cursor.lastrowid)
        conn.execute(
            """
            UPDATE collection_runs SET status = ?, current_stage = ?, updated_at = ?
            WHERE id = ?
            """,
            (policy["status"], stage, now, run_id),
        )
    run = get_run(run_id)
    LOGGER.warning(
        "采集失败 run_id=%s correlation_id=%s stage=%s error_type=%s status=%s",
        run_id,
        run.get("correlation_id") or "",
        stage,
        error_type,
        policy["status"],
        extra={
            "run_id": str(run_id),
            "correlation_id": str(run.get("correlation_id") or ""),
        },
    )
    return {
        "failure_id": failure_id,
        "error_type": error_type,
        "category": policy["category"],
        "status": policy["status"],
        "retryable": policy["retryable"],
        "next_action": policy["next_action"],
    }


def resolve_failures(run_id: str, stage: str | None = None) -> int:
    """把未解决的失败标记为已解决，返回受影响行数。"""
    now = utc_now()
    with connect() as conn:
        if stage is None:
            cursor = conn.execute(
                """
                UPDATE collection_failures SET resolved_at = ?
                WHERE run_id = ? AND resolved_at IS NULL
                """,
                (now, run_id),
            )
        else:
            cursor = conn.execute(
                """
                UPDATE collection_failures SET resolved_at = ?
                WHERE run_id = ? AND stage = ? AND resolved_at IS NULL
                """,
                (now, run_id, stage),
            )
        return int(cursor.rowcount)


def resume_plan(run_id: str) -> dict[str, Any]:
    """给出可从哪一步继续；不可自动重试的失败返回 resume_stage=None。"""
    run = get_run(run_id)
    with connect() as conn:
        row = conn.execute(
            """
            SELECT stage, error_type, retryable, next_action, message
            FROM collection_failures
            WHERE run_id = ? AND resolved_at IS NULL
            ORDER BY id DESC LIMIT 1
            """,
            (run_id,),
        ).fetchone()
    if not row:
        return {
            "run_id": run_id,
            "status": run["status"],
            "resume_stage": "open",
            "retryable": True,
            "reason": "没有未解决的失败记录",
            "next_action": "从任务起点开始",
        }
    retryable = bool(row["retryable"])
    return {
        "run_id": run_id,
        "status": run["status"],
        "resume_stage": row["stage"] if retryable else None,
        "retryable": retryable,
        "reason": row["error_type"],
        "next_action": row["next_action"],
        "message": row["message"],
    }


def set_run_correlation(run_id: str, correlation_id: str) -> dict[str, Any]:
    """把本次运行的链路 ID 写进采集任务，便于与 action_logs / 快照关联。

    只接受非空值；重复写入同一值不会改变任务 ID 或状态。
    """
    value = str(correlation_id or "").strip()
    if not value:
        return get_run(run_id)
    with connect() as conn:
        conn.execute(
            "UPDATE collection_runs SET correlation_id = ?, updated_at = ? WHERE id = ?",
            (value, utc_now(), run_id),
        )
    payload = get_run(run_id)
    LOGGER.info(
        "采集任务绑定链路 run_id=%s correlation_id=%s",
        run_id,
        value,
        extra={"run_id": str(run_id), "correlation_id": value},
    )
    return payload


def record_run_action(
    *,
    run_id: str,
    correlation_id: str = "",
    task_id: str = "",
    task_type: str = "collection",
    stage: str = "",
    action: str = "",
    account_id: str = "",
    target: str = "",
    ok: bool = True,
    elapsed_ms: int | None = None,
    detail: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """写入带 run_id / correlation_id 的动作日志（迁移 v16 已提供这两列）。

    与 `behavior.log_action` 的区别只有两点：显式绑定采集任务链路，
    且不经过行为治理模块，避免采集脚本为了写一行日志而依赖发布相关服务。
    调用方必须保证 detail 里不含 Cookie、令牌等敏感值。
    """
    record = {
        "task_id": str(task_id or run_id),
        "task_type": task_type,
        "account_id": account_id,
        "stage": stage,
        "action": action,
        "target": str(target)[:300],
        "ok": 1 if ok else 0,
        "elapsed_ms": elapsed_ms,
        "detail_json": json_dump(detail or {}),
        "created_at": utc_now(),
        "run_id": str(run_id),
        "correlation_id": str(correlation_id or ""),
    }
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO action_logs
            (task_id, task_type, account_id, stage, action, target, ok,
             elapsed_ms, detail_json, created_at, run_id, correlation_id)
            VALUES (:task_id, :task_type, :account_id, :stage, :action, :target,
                    :ok, :elapsed_ms, :detail_json, :created_at, :run_id,
                    :correlation_id)
            """,
            record,
        )
        record["id"] = int(cursor.lastrowid)
    return record
