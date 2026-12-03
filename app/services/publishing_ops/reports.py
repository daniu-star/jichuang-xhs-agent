"""发布闭环报表：实验报表、会话列表与会话详情。"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

from app.config import settings
from app.db import connect, json_load, row_dict
from app.services import behavior
from app.services.publisher import get_publish_session, list_publish_sessions
from app.services.publishing_ops.accounts_binding import _session_account_profile
from app.services.publishing_ops.config import EXPERIMENT_VERSION
from app.services.publishing_ops.experiments import get_active_experiment
from app.services.publishing_ops.recovery import _recovery_derived

# --- 4.4 实验指标 ---------------------------------------------------------


def experiment_report(days: int = 7) -> dict[str, Any]:
    """发布实验观测指标；率的分母全部来自已知计数。"""
    now = datetime.now(timezone.utc)
    cutoff = (now - timedelta(days=days)).isoformat()
    with connect() as conn:
        sessions = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM publish_sessions WHERE created_at >= ?", (cutoff,)
            ).fetchall()
        ]
        jobs = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM content_jobs WHERE created_at >= ?", (cutoff,)
            ).fetchall()
        ]
        outcomes = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM publish_outcomes WHERE collected_at >= ?", (cutoff,)
            ).fetchall()
        ]
    # 演练预览（dry_run）不提交发布：不计入发布实验口径，否则会稀释成功率并误报重复。
    sessions = [item for item in sessions if (item.get("mode") or "") != "dry_run"]
    total = len(sessions)
    published = [item for item in sessions if item["status"] == "published"]
    unknown = [item for item in sessions if item["status"] == "result_unknown"]
    failed = [item for item in sessions if item["status"] in {"failed", "needs_login"}]
    cancelled = [item for item in sessions if item["status"] == "cancelled"]
    reviewed = [job for job in jobs if (job.get("review") or "{}") != "{}"]
    approved = [
        job
        for job in reviewed
        if isinstance(json_load(job["review"], {}), dict)
        and json_load(job["review"], {}).get("approved") is not False
    ]
    hashes: dict[str, int] = {}
    for item in sessions:
        key = item.get("content_hash") or ""
        if key:
            hashes[key] = hashes.get(key, 0) + 1
    duplicates = sum(count - 1 for count in hashes.values() if count > 1)
    def ratio(part: int, whole: int) -> float | None:
        return round(part / whole, 4) if whole else None

    return {
        "experiment_version": EXPERIMENT_VERSION,
        "window_days": days,
        "active_experiment": get_active_experiment(),
        "published_count": len(published),
        "session_total": total,
        "review_pass_rate": ratio(len(approved), len(reviewed)),
        "publish_success_rate": ratio(len(published), total),
        "unknown_result_rate": ratio(len(unknown), total),
        "duplicate_publish_count": duplicates,
        "duplicate_publish_rate": ratio(duplicates, total),
        "account_anomaly_rate": ratio(len(failed), total),
        "cancelled_count": len(cancelled),
        "outcomes_collected": len(outcomes),
        "denominator_note": "所有比率的分母都是已知会话数或已知审核数，不使用估算值",
        "frequency_rule": "默认 1 次/日；只有质量与稳定性达标后才可升到 2 次/日，且最小间隔 ≥240 分钟",
    }

def list_sessions(status: str = "", limit: int = 20) -> list[dict[str, Any]]:
    return list_publish_sessions(limit=limit, status=status)

def session_detail(session_id: str) -> dict[str, Any]:
    session = get_publish_session(session_id)
    with connect() as conn:
        outcomes = [
            {**row_dict(row), "field_status": json_load(row["field_status_json"], {})}
            for row in conn.execute(
                "SELECT * FROM publish_outcomes WHERE publish_session_id = ?"
                " ORDER BY window_hours",
                (session_id,),
            ).fetchall()
        ]
        tasks = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM publish_recovery_tasks WHERE session_id = ?"
                " ORDER BY window_hours",
                (session_id,),
            ).fetchall()
        ]
    moment = datetime.now(timezone.utc)
    tasks = [_recovery_derived(item, now=moment) for item in tasks]
    session_dir = settings.publish_sessions_dir / session_id
    artifacts = (
        sorted(path.name for path in session_dir.iterdir() if path.is_file())
        if session_dir.exists()
        else []
    )
    account_profile = _session_account_profile(session)
    session["account_browser_confirmed"] = bool(account_profile.get("browser_confirmed"))
    session["account_cookie_key"] = str(account_profile.get("cookie_key") or "")
    return {
        "session": session,
        "outcomes": outcomes,
        "recovery_tasks": tasks,
        "artifacts": artifacts,
        # 5.5.1：动作阶段与最终状态可回放
        "actions": behavior.list_actions(task_id=session_id, limit=500),
        "action_summary": behavior.task_action_summary(session_id),
        "anomaly": behavior.circuit_decision(
            [
                item["target"]
                for item in behavior.list_actions(task_id=session_id, limit=500)
                if item["action"] == "abort_on_anomaly" and item["target"]
            ]
        ),
        "gray_mode": settings.gray_mode,
        "sandbox": settings.sandbox_publish,
    }
