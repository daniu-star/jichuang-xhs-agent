"""app.services.ops_ops.reports：ops.py 拆分实现（R14 纯搬移）。"""

from __future__ import annotations

from typing import Any
from app.services import (
    accounts,
    behavior,
    collection,
    content_gate,
    creator_insights,
    publishing,
    run_context,
)
from app.db import connect, json_dump, json_load, row_dict, utc_now
from datetime import date, datetime, timedelta, timezone
from app.services.ops_ops.config import (
    OPS_VERSION,
)
from app.services.ops_ops.common import (
    LOGGER,
    _count_by,
    _day_bounds,
    _json_dict,
    _ratio,
    _status_of,
)
from app.services.ops_ops.checkpoints import (
    checkpoints,
)
from app.services.error_logging import _log_suppressed_error


# --- 日报 ---------------------------------------------------------------
def _target_account_snapshot() -> list[dict[str, str]]:
    try:
        rows = accounts.list_watch_targets(status="active")
    except Exception as exc:  # noqa: BLE001 - 账号表异常不应让日报失败
        _log_suppressed_error("读取账号快照失败", exc)
        return []
    targets: list[dict[str, str]] = []
    for item in rows[:6]:
        name = str(item.get("display_name") or item.get("account_name") or "").strip()
        if not name:
            continue
        targets.append(
            {
                "name": name,
                "platform_user_id": str(item.get("platform_user_id") or ""),
                "industry": str(item.get("industry") or ""),
                "purpose": str(item.get("purpose") or ""),
            }
        )
    return targets


def _creator_snapshot() -> dict[str, Any]:
    """日报只读最近一次成功拉取的创作者快照，避免生成日报时阻塞 30 秒以上。"""
    cached = creator_insights.cached_insights()
    if not cached:
        return {
            "status": "not_loaded",
            "message": "尚未拉取创作者平台数据；在运营页点“刷新创作者数据”后，这里会显示最近一次快照。",
            "metrics": None,
            "insights": [],
            "target_accounts": _target_account_snapshot(),
        }
    return {
        "status": cached.get("status") or "ok",
        "account_key": cached.get("account_key") or "",
        "account": cached.get("account") or {},
        "window": cached.get("window") or {},
        "comparisons": cached.get("comparisons") or [],
        "latest_note": cached.get("latest_note") or {},
        "notes": cached.get("notes") or [],
        "notes_summary": cached.get("notes_summary") or {},
        "peers": cached.get("peers") or [],
        "insights": cached.get("insights") or [],
        "target_accounts": _target_account_snapshot(),
        "fetched_at": cached.get("fetched_at") or "",
        "limitations": cached.get("limitations") or [],
    }


def daily_report(
    day: str | None = None, *, now: datetime | None = None, persist: bool = False
) -> dict[str, Any]:
    report_date, start, end = _day_bounds(day, now=now)
    with connect() as conn:
        sessions = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM publish_sessions WHERE created_at >= ? AND created_at < ?",
                (start, end),
            ).fetchall()
        ]
        runs = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM collection_runs WHERE started_at >= ? AND started_at < ?",
                (start, end),
            ).fetchall()
        ]
        factors = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM collection_failures WHERE occurred_at >= ? AND occurred_at < ?",
                (start, end),
            ).fetchall()
        ]
        outcomes = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM publish_outcomes WHERE collected_at >= ? AND collected_at < ?",
                (start, end),
            ).fetchall()
        ]
        topics = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM topic_cards WHERE created_at >= ? AND created_at < ?",
                (start, end),
            ).fetchall()
        ]
        jobs = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM content_jobs WHERE created_at >= ? AND created_at < ?",
                (start, end),
            ).fetchall()
        ]
        # V2-5-02：调度失败也进入日报，run_id 直接对应 scheduled_jobs 行
        schedules = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM scheduled_jobs WHERE scheduled_for = ?",
                (report_date,),
            ).fetchall()
        ]
    # 采集成功率口径：completed 才算成功；empty（跑完但 0 条）计入分母、不计入成功；
    # partial_success（抓到一半）必须计入失败，否则成功率会被高估。常量统一取自
    # collection.py，避免字面量再次漂移。
    collected_runs = [item for item in runs if item["status"] == collection.RUN_COMPLETED]
    failed_runs = [
        item
        for item in runs
        if item["status"]
        in {
            collection.RUN_FAILED_TERMINAL,
            collection.RUN_FAILED_RETRYABLE,
            collection.RUN_PARTIAL,
        }
    ]
    published = [item for item in sessions if item["status"] == "published"]
    unknown = [item for item in sessions if item["status"] == "result_unknown"]
    anomalies = [
        item
        for item in sessions
        if item["status"] in content_gate.PAUSED_SESSION_STATUSES
    ]
    duplicates = _duplicate_publish_count(sessions)
    missing_fields = {
        "publish_outcomes_missing_counts": len(
            [
                item
                for item in outcomes
                if any(
                    item.get(field) is None
                    for field in ("likes", "saves", "comments", "shares")
                )
            ]
        ),
        "collection_failures_unresolved": len(
            [item for item in factors if not item["resolved_at"]]
        ),
        "topics_with_self_experience_evidence": len(
            [
                item
                for item in topics
                if item["evidence_mode"] == "self_experience_required"
            ]
        ),
    }
    budget = {
        task: behavior.daily_budget_status(task, enforce_cooldown=False)
        for task in ("collect", "observe", "publish")
    }
    # V2-5-02：失败项必须能从日报反查到 collection run / publish session / 调度行，
    # 因此这里不是只给计数，而是给每条失败记录对应的 run_id 与 correlation_id。
    failures = _failure_items(runs, factors, sessions, schedules)
    correlation_id = str(run_context.current().correlation_id or "")
    report = {
        "ops_version": OPS_VERSION,
        "report_date": report_date,
        "correlation_id": correlation_id,
        "checkpoints": checkpoints(day=report_date, now=now),
        "collection": {
            "runs": len(runs),
            "completed": len(collected_runs),
            "failed": len(failed_runs),
            "success_rate": _ratio(len(collected_runs), len(runs)),
            "failures": len(factors),
            "unresolved_failures": missing_fields["collection_failures_unresolved"],
        },
        "topics": {
            "candidates": len(topics),
            "by_source": _count_by(topics, "source"),
            "selected": len([item for item in topics if item["status"] in {"selected", "used"}]),
        },
        "content": {
            "jobs": len(jobs),
            "reviewed": len([item for item in jobs if json_load(item["review"], {})]),
        },
        "publish": {
            "sessions": len(sessions),
            "published": len(published),
            "unknown": len(unknown),
            "anomaly_paused": len(anomalies),
            "success_rate": _ratio(len(published), len(sessions)),
            "unknown_rate": _ratio(len(unknown), len(sessions)),
            "duplicate_publish_count": duplicates,
            "outcomes_collected": len(outcomes),
        },
        "missing_data": missing_fields,
        "schedule": {
            "runs": len(schedules),
            "failed": len([item for item in schedules if item["status"] in {"failed", "expired"}]),
        },
        "failures": failures,
        "budget": {
            task: {
                "used": status["tasks_today"],
                "limit": status["budget"]["daily_limit"],
                "allowed": status["allowed"],
            }
            for task, status in budget.items()
        },
        "stability": behavior.stability_report(days=1),
        "frequency": publishing.get_active_experiment(),
        "creator": _creator_snapshot(),
        "denominator_note": "所有比率分母均为当日已知记录数；缺失值保持 null，不填 0",
        "limits": [
            "候选池数量不等于真热点数量，热点需多作者与主题扩散证据",
            "没有曝光分母时只有互动计数，没有互动率",
            "评分是规则基线，不是效果承诺",
        ],
    }
    status = _status_of(report)
    if failures and status == "ok":
        status = "attention"
    report["status"] = status
    if failures:
        LOGGER.warning(
            "运营日报存在失败项 report_date=%s count=%s correlation_id=%s",
            report_date,
            len(failures),
            correlation_id,
            extra={"correlation_id": correlation_id},
        )
    else:
        LOGGER.info(
            "运营日报生成 report_date=%s status=%s correlation_id=%s",
            report_date,
            status,
            correlation_id,
            extra={"correlation_id": correlation_id},
        )
    if persist:
        report["stored"] = record_report(report_date, "daily", report)
    return report


def _latest_action_correlations(run_ids: list[str]) -> dict[str, str]:
    """从 action_logs 反查每个 run 最近一条链路 ID（发布会话本身没有该列）。"""
    ids = [str(item) for item in run_ids if item]
    if not ids:
        return {}
    placeholders = ",".join("?" for _ in ids)
    with connect() as conn:
        rows = conn.execute(
            f"""
            SELECT run_id, correlation_id FROM action_logs
             WHERE run_id IN ({placeholders}) AND correlation_id <> ''
             ORDER BY id
            """,
            tuple(ids),
        ).fetchall()
    return {str(row["run_id"]): str(row["correlation_id"]) for row in rows}


def _failure_items(
    runs: list[dict[str, Any]],
    factors: list[dict[str, Any]],
    sessions: list[dict[str, Any]],
    schedules: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """把采集/发布/调度三类失败整理成可反查的条目（kind + ref_id + run_id）。"""
    failure_index: dict[str, dict[str, Any]] = {}
    for item in sorted(factors, key=lambda row: int(row.get("id") or 0)):
        failure_index[str(item.get("run_id") or "")] = item
    failed_runs = [
        item
        for item in runs
        if item["status"] in {"failed_terminal", "failed_retryable", "partial"}
    ]
    failed_sessions = [
        item
        for item in sessions
        if item["status"] in {"failed", "needs_login", "result_unknown"}
        or item["status"] in content_gate.PAUSED_SESSION_STATUSES
    ]
    failed_schedules = [item for item in schedules if item["status"] in {"failed", "expired"}]
    publish_correlations = _latest_action_correlations([str(item["id"]) for item in failed_sessions])
    schedule_correlations = _latest_action_correlations(
        [str(item.get("run_id") or "") for item in failed_schedules]
    )
    items: list[dict[str, Any]] = []
    for item in failed_runs:
        failure = failure_index.get(str(item["id"])) or {}
        items.append(
            {
                "kind": "collection_run",
                "ref_id": str(item["id"]),
                "run_id": str(item["id"]),
                "correlation_id": str(item.get("correlation_id") or ""),
                "status": str(item["status"]),
                "stage": str(item.get("current_stage") or ""),
                "error_type": str(failure.get("error_type") or ""),
                "error": str(failure.get("message") or ""),
                "next_action": str(failure.get("next_action") or ""),
            }
        )
    for item in failed_sessions:
        items.append(
            {
                "kind": "publish_session",
                "ref_id": str(item["id"]),
                "run_id": str(item.get("run_id") or item["id"]),
                "correlation_id": publish_correlations.get(str(item["id"]), ""),
                "status": str(item["status"]),
                "stage": str(item.get("error_stage") or ""),
                "error_type": "",
                "error": str(item.get("message") or ""),
                "next_action": "人工核对发布会话结果，未确认前禁止重发",
            }
        )
    for item in failed_schedules:
        result = _json_dict(item.get("result_json"))
        items.append(
            {
                "kind": "scheduled_job",
                "ref_id": f"{item['job_key']}@{item['scheduled_for']}",
                "run_id": str(item.get("run_id") or ""),
                "correlation_id": schedule_correlations.get(str(item.get("run_id") or ""), ""),
                "status": str(item["status"]),
                "stage": str(item["job_key"]),
                "error_type": str(result.get("error_type") or ""),
                "error": str(item.get("error") or ""),
                "next_action": str(result.get("next_action") or ""),
            }
        )
    return items


def _duplicate_publish_count(sessions: list[dict[str, Any]]) -> int:
    seen: dict[str, int] = {}
    for item in sessions:
        key = item.get("content_hash") or ""
        if key:
            seen[key] = seen.get(key, 0) + 1
    return sum(count - 1 for count in seen.values() if count > 1)


# --- 报告留档 -----------------------------------------------------------
def record_report(
    report_date: str, kind: str, payload: dict[str, Any], *, generated_by: str = "system"
) -> dict[str, Any]:
    """幂等留档：同一日期同一类型只保留一条，重复调用覆盖内容。"""
    status = payload.get("status") or _status_of(payload)
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO ops_reports
            (report_date, kind, status, payload_json, generated_by, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(report_date, kind) DO UPDATE SET
                status = excluded.status,
                payload_json = excluded.payload_json,
                generated_by = excluded.generated_by,
                created_at = excluded.created_at
            """,
            (
                report_date,
                kind,
                status,
                json_dump(payload),
                generated_by,
                utc_now(),
            ),
        )
        row = conn.execute(
            "SELECT * FROM ops_reports WHERE report_date = ? AND kind = ?",
            (report_date, kind),
        ).fetchone()
    return row_dict(row)
