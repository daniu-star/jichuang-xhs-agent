"""回收与失败落定：陈旧会话证据、回收结果、终态、fail_session。"""

from __future__ import annotations

from typing import Any
import os
import sys
import time

from app import proc
from app.db import connect, row_dict, utc_now
from app.services import content_gate
from app.services.content_gate import ACTIVE_SESSION_STATUSES
from app.services.publisher_ops.config import PREPARE_REGISTRATION_GRACE_SECONDS, RECOVERY_LOG_FILENAME, STALE_HEARTBEAT_AGE_SECONDS, STALE_SESSION_TIMESTAMP_WINDOW_SECONDS
from app.services.publisher_ops.io import _append_cleanup_log, _read_json_file, _seconds_since, _session_dir, _session_idle_seconds
from app.services.publisher_ops.state import _ACTIVE_WORKERS
import sqlite3
from app.services.error_logging import _log_suppressed_error

def _stale_evidence(
    row: dict[str, Any], *, grace_seconds: float
) -> tuple[bool, str, dict[str, Any]]:
    """判断一条 ACTIVE 会话是否已经残废；返回 (是否 stale, 原因, 证据)。"""
    session_id = str(row["id"])
    db_status = str(row["status"])
    session_dir = _session_dir(session_id)
    evidence: dict[str, Any] = {"db_status": db_status}
    if not session_dir.exists():
        # worker 启动第一件事就是读 payload.json；目录缺失时不可能还有健康 worker。
        return True, "session_dir_missing", evidence
    payload = _read_json_file(session_dir / "payload.json")
    heartbeat = _read_json_file(session_dir / "heartbeat.json")
    parent_pid = int(payload.get("parent_pid") or 0)
    parent_token = str(payload.get("parent_token") or "")
    worker_pid = int(heartbeat.get("pid") or 0)
    worker_token = str(heartbeat.get("token") or "")
    evidence.update(
        {
            "parent_pid": parent_pid,
            "worker_pid": worker_pid,
            "heartbeat_at": str(heartbeat.get("at") or ""),
        }
    )
    registered = _ACTIVE_WORKERS.get(session_id)
    if registered is not None and registered.poll() is None:
        return False, "worker_registered_alive", evidence
    if worker_pid > 0 and proc.alive(worker_pid, worker_token):
        return False, "worker_heartbeat_pid_alive", evidence
    if parent_pid > 0 and proc.alive(parent_pid, parent_token):
        if parent_pid != os.getpid():
            # 另一个存活的服务进程持有会话：不判 stale，避免两个实例互相收尾。
            return False, "owner_process_alive_elsewhere", evidence
        age = _seconds_since(row.get("updated_at") or row.get("created_at"))
        if age is not None and age < grace_seconds:
            return False, "prepare_in_flight", evidence
        return True, "worker_missing_owner_alive", evidence
    if parent_pid > 0:
        return True, "owner_process_gone", evidence
    # 没有属主 pid 证据（旧版本会话 / payload 丢失）时用心跳与时间戳兜底。
    heartbeat_age = _seconds_since(heartbeat.get("at"))
    if heartbeat and heartbeat_age is not None and heartbeat_age < STALE_HEARTBEAT_AGE_SECONDS:
        return False, "heartbeat_fresh", {
            **evidence,
            "heartbeat_age_seconds": round(heartbeat_age, 1),
        }
    idle_seconds = _session_idle_seconds(session_dir)
    evidence["session_idle_seconds"] = round(idle_seconds, 1)
    if idle_seconds >= STALE_SESSION_TIMESTAMP_WINDOW_SECONDS:
        return True, "no_liveness_evidence", evidence
    return False, "recent_session_activity", evidence

def _recovery_outcome(session_id: str, db_status: str, reason: str) -> dict[str, str]:
    """把残留会话映射到终态；语义与 worker 自己写 status.json 保持一致。

    关键：库状态是 publishing 说明「发布指令可能已经提交」，恢复只能落到
    result_unknown（不自动重试、转人工核对）；落到 failed 会让用户误以为可以
    重发。ready_for_confirmation 尚未提交发布，取消是安全的。
    """
    status_payload = _read_json_file(_session_dir(session_id) / "status.json")
    worker_status = str(status_payload.get("status") or "")
    if worker_status in content_gate.FINISHED_SESSION_STATUSES:
        return {
            "status": worker_status,
            "message": str(status_payload.get("message") or "工作进程已结束，按最后状态恢复"),
            "platform_url": str(status_payload.get("platform_url") or ""),
            "error_stage": str(status_payload.get("error_stage") or "recovery"),
            "failure_code": str(status_payload.get("failure_code") or ""),
        }
    if db_status == "publishing":
        return {
            "status": "result_unknown",
            "message": (
                "发布指令已提交但结果未确认（服务或工作进程中断）；"
                "系统不会自动重试，请到创作中心人工核对"
            ),
            "platform_url": "",
            "error_stage": "result_check",
            "failure_code": "worker_lost_after_publish",
        }
    if db_status == "ready_for_confirmation":
        return {
            "status": "cancelled",
            "message": "会话在等待人工确认时中断，发布尚未提交，已自动取消",
            "platform_url": "",
            "error_stage": "recovery",
            "failure_code": "stale_session",
        }
    return {
        "status": "failed",
        "message": f"发布会话已中断（{reason}），未提交发布，可重新发起",
        "platform_url": "",
        "error_stage": "recovery",
        "failure_code": "stale_session",
    }

def _apply_terminal_state(session_id: str, outcome: dict[str, str]) -> bool:
    """只在行仍是 ACTIVE 时落终态；返回是否真的更新（并发下可能被人抢先）。"""
    placeholders = ",".join("?" for _ in ACTIVE_SESSION_STATUSES)
    with connect() as conn:
        cursor = conn.execute(
            f"""
            UPDATE publish_sessions
            SET status = ?, message = ?, platform_url = ?,
                error_stage = ?, failure_code = ?, updated_at = ?
            WHERE id = ? AND status IN ({placeholders})
            """,
            (
                outcome["status"],
                outcome["message"],
                outcome.get("platform_url", ""),
                outcome.get("error_stage", ""),
                outcome.get("failure_code", ""),
                utc_now(),
                session_id,
                *ACTIVE_SESSION_STATUSES,
            ),
        )
    return cursor.rowcount > 0

def recover_stale_sessions(*, reason: str = "startup", shutdown: bool = False) -> dict[str, Any]:
    """把崩溃/重启/启动失败留下的进行中会话收敛到终态，释放全局闸门。

    在 lifespan 启动时、关闭时各调用一次，并在每次 prepare_publish() 开头
    调用（免重启自愈：残留行不必等下一次服务重启）。返回可直接写审计日志的报告。
    """
    started = time.time()
    report: dict[str, Any] = {
        "at": utc_now(),
        "reason": reason,
        "checked": 0,
        "recovered": [],
        "live": [],
        "errors": [],
        "elapsed_ms": 0,
    }
    placeholders = ",".join("?" for _ in ACTIVE_SESSION_STATUSES)
    with connect() as conn:
        rows = [
            row_dict(row)
            for row in conn.execute(
                f"""
                SELECT id, status, message, updated_at, created_at
                FROM publish_sessions WHERE status IN ({placeholders})
                ORDER BY created_at ASC
                """,
                ACTIVE_SESSION_STATUSES,
            ).fetchall()
        ]
    report["checked"] = len(rows)
    grace = 0.0 if shutdown else PREPARE_REGISTRATION_GRACE_SECONDS
    for row in rows:
        session_id = str(row["id"])
        try:
            stale, why, evidence = _stale_evidence(row, grace_seconds=grace)
        except Exception as exc:  # noqa: BLE001 - 单条判定失败不能阻断整体恢复
            # broad-except: 边界层，单条判定失败不能阻断整体恢复（逐条隔离）
            _log_suppressed_error("会话陈旧判定失败", exc)
            report["errors"].append(
                {"session_id": session_id, "error": f"{type(exc).__name__}: {exc}"}
            )
            continue
        if not stale:
            report["live"].append(
                {"session_id": session_id, "db_status": row["status"], "reason": why}
            )
            continue
        outcome = _recovery_outcome(session_id, str(row["status"]), why)
        try:
            applied = _apply_terminal_state(session_id, outcome)
        except sqlite3.Error as exc:  # noqa: BLE001 - 逐条记录，不能把恢复做成静默失败
            report["errors"].append(
                {"session_id": session_id, "error": f"{type(exc).__name__}: {exc}"}
            )
            continue
        if not applied:
            report["live"].append(
                {
                    "session_id": session_id,
                    "db_status": row["status"],
                    "reason": "concurrently_recovered",
                }
            )
            continue
        report["recovered"].append(
            {
                "session_id": session_id,
                "db_status": row["status"],
                "reason": why,
                "outcome_status": outcome["status"],
                "evidence": evidence,
            }
        )
    report["elapsed_ms"] = int((time.time() - started) * 1000)
    _append_cleanup_log(RECOVERY_LOG_FILENAME, report)
    if report["recovered"] or report["errors"]:
        print(
            f"[recovery] reason={reason} checked={report['checked']} "
            f"recovered={len(report['recovered'])} live={len(report['live'])} "
            f"errors={len(report['errors'])}",
            file=sys.stderr,
        )
    return report

def fail_session(
    session_id: str,
    message: str,
    *,
    stage: str = "recovery",
    failure_code: str = "session_failed",
) -> bool:
    """把仍在进行中的发布会话置为 failed（幂等），释放全局闸门。

    publishing.prepare() 在 prepare_publish() 成功返回后还有写库、绑定 run、
    写账号绑定等步骤；这些步骤失败时旧实现只释放账号锁，会话行仍停在 ACTIVE，
    闸门会被永久占住。该函数为那条失败路径提供统一收尾入口（只需一行调用）。
    返回 True 表示确实置为终态，False 表示会话不存在或已是终态（幂等）。
    publish_sessions 表没有 last_error 列，错误文本统一写入 message，
    并用 error_stage/failure_code 保留结构化定位信息。
    """
    placeholders = ",".join("?" for _ in ACTIVE_SESSION_STATUSES)
    with connect() as conn:
        cursor = conn.execute(
            f"""
            UPDATE publish_sessions
            SET status = 'failed', message = ?, error_stage = ?, failure_code = ?,
                updated_at = ?
            WHERE id = ? AND status IN ({placeholders})
            """,
            (message, stage, failure_code, utc_now(), session_id, *ACTIVE_SESSION_STATUSES),
        )
    return cursor.rowcount > 0
