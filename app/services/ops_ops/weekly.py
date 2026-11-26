"""app.services.ops_ops.weekly：ops.py 拆分实现（R14 纯搬移）。"""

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
from app.services.metrics import parse_timestamp
from app.services.ops_ops.config import (
    OPS_VERSION,
    WEEKLY_METRICS,
)
from app.services.ops_ops.common import (
    _now,
    _ratio,
)
from app.services.ops_ops.reports import (
    _duplicate_publish_count,
)
from app.services.ops_ops.analytics import (
    frequency_comparison,
    rights_risk_events,
    scoring_deviation,
)


# --- 6.3 周复盘 ---------------------------------------------------------
def weekly_review(days: int = 7, *, now: datetime | None = None) -> dict[str, Any]:
    moment = _now(now)
    start = (moment - timedelta(days=max(1, days))).isoformat()
    iso = moment.isoformat()
    with connect() as conn:
        runs = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM collection_runs WHERE started_at >= ?", (start,)
            ).fetchall()
        ]
        candidates = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM trend_scores WHERE computed_at >= ?", (start,)
            ).fetchall()
        ]
        decisions = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM trend_decisions WHERE created_at >= ?", (start,)
            ).fetchall()
        ]
        topics = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM topic_cards WHERE created_at >= ?", (start,)
            ).fetchall()
        ]
        snapshots = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM note_snapshots WHERE captured_at >= ?", (start,)
            ).fetchall()
        ]
        sessions = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM publish_sessions WHERE created_at >= ?", (start,)
            ).fetchall()
        ]
        outcomes = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM publish_outcomes WHERE collected_at >= ?", (start,)
            ).fetchall()
        ]
        failures = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM collection_failures WHERE occurred_at >= ?", (start,)
            ).fetchall()
        ]
        predictions = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM engagement_predictions WHERE created_at >= ?", (start,)
            ).fetchall()
        ]
    completed = [item for item in runs if item["status"] == collection.RUN_COMPLETED]
    evaluated = [item for item in candidates if item["tier"] in {"hot_candidate", "high_value_candidate"}]
    confirmed = [item for item in decisions if item["decision"] == "to_topic"]
    trend_topics = [item for item in topics if item.get("source") == "trend"]
    snapshot_complete = [
        item
        for item in snapshots
        if item.get("title") and item.get("likes") is not None and item.get("published_at")
    ]
    unresolved = [item for item in failures if not item["resolved_at"]]
    stability = behavior.stability_report(days=max(1, days), now=moment)
    review = {
        "ops_version": OPS_VERSION,
        "window_days": days,
        "from": start,
        "to": iso,
        "collect_success_rate": _ratio(len(completed), len(runs)),
        "collect_runs": len(runs),
        "trend_confirm_rate": _ratio(len(confirmed), len(evaluated)),
        "trend_evaluated": len(evaluated),
        "trend_confirmed": len(confirmed),
        "trend_topic_performance": _topic_performance(conn_rows=trend_topics),
        "account_snapshot_completeness": _ratio(len(snapshot_complete), len(snapshots)),
        "account_snapshots": len(snapshots),
        "publish_success_rate": _ratio(
            len([item for item in sessions if item["status"] == "published"]), len(sessions)
        ),
        "publish_unknown_rate": _ratio(
            len([item for item in sessions if item["status"] == "result_unknown"]),
            len(sessions),
        ),
        "duplicate_publish_count": _duplicate_publish_count(sessions),
        "anomaly_page_count": stability["metrics"]["anomaly_events"],
        "human_takeover_minutes": _human_takeover_minutes(sessions),
        "frequency_comparison": frequency_comparison(days=days, now=moment),
        "scoring_deviation": scoring_deviation(days=days, now=moment, predictions=predictions),
        "rights_risk_events": rights_risk_events(days=days, now=moment),
        "unresolved_failures": len(unresolved),
        "outcomes_collected": len(outcomes),
        "stability_status": stability["status"],
        "metric_order": list(WEEKLY_METRICS),
        "denominator_note": "比率分母均为窗口内已知记录数；无数据时返回 null",
        "limits": [
            "人工接管时间由会话等待时长近似，不含线下沟通",
            "评分偏差只用已回收的真实结果，未回收的样本不参与",
            "趋势候选表现样本通常很少，不足以做显著性判断",
        ],
    }
    return review


def _human_takeover_minutes(sessions: list[dict[str, Any]]) -> float | None:
    """人工接管时长：未知结果会话从创建到人工核对之间的分钟数。"""
    spans = []
    for item in sessions:
        if not item.get("resolved_at"):
            continue
        spans.append(
            (parse_timestamp(item["resolved_at"]) - parse_timestamp(item["created_at"]))
            .total_seconds()
            / 60
        )
    if not spans:
        return None
    return round(sum(spans) / len(spans), 1)


def _topic_performance(*, conn_rows: list[dict[str, Any]]) -> dict[str, Any]:
    """热点进入选题后的实际表现：只统计已回收结果的样本。"""
    if not conn_rows:
        return {
            "samples": 0,
            "published": 0,
            "with_outcomes": 0,
            "avg_likes": None,
            "note": "窗口内没有来自热点的选题",
        }
    ids = [item["id"] for item in conn_rows]
    placeholders = ",".join("?" for _ in ids)
    with connect() as conn:
        jobs = conn.execute(
            f"SELECT id FROM content_jobs WHERE topic_card_id IN ({placeholders})",
            tuple(ids),
        ).fetchall()
        job_ids = [row["id"] for row in jobs]
        sessions: list[dict[str, Any]] = []
        if job_ids:
            job_placeholders = ",".join("?" for _ in job_ids)
            sessions = [
                row_dict(row)
                for row in conn.execute(
                    f"SELECT * FROM publish_sessions WHERE content_job_id IN ({job_placeholders})",
                    tuple(job_ids),
                ).fetchall()
            ]
    session_ids = [item["id"] for item in sessions if item["status"] == "published"]
    likes: list[int] = []
    if session_ids:
        session_placeholders = ",".join("?" for _ in session_ids)
        with connect() as conn:
            rows = conn.execute(
                f"SELECT likes FROM publish_outcomes WHERE publish_session_id IN"
                f" ({session_placeholders}) AND likes IS NOT NULL",
                tuple(session_ids),
            ).fetchall()
        likes = [int(row["likes"]) for row in rows]
    return {
        "samples": len(conn_rows),
        "content_jobs": len(job_ids) if job_ids else 0,
        "published": len(session_ids),
        "with_outcomes": len(likes),
        "avg_likes": round(sum(likes) / len(likes), 1) if likes else None,
        "note": "只统计已回收结果的样本，样本不足时不下结论",
    }
