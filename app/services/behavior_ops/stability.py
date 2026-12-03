"""behavior 行为/预算/稳定性 拆分模块（R14 纯搬移）：stability.py，自 app/services/behavior.py:599-906 原样搬移。"""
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
    BEHAVIOR_VERSION,
    CIRCUIT_SIGNALS,
    TASK_TYPES,
    STABILITY_RULES,
    behavior_profile,
    log_action,
)

from .limits import (
    budget_for,
)

def circuit_decision(signals: list[str]) -> dict[str, Any]:
    """把页面观察到的信号翻译成「停止并转人工」的判定。"""
    known = [item for item in signals if item in CIRCUIT_SIGNALS]
    unknown = [item for item in signals if item not in CIRCUIT_SIGNALS]
    if not known:
        return {
            "tripped": False,
            "status": "",
            "signals": unknown,
            "labels": [],
            "action": "continue",
        }
    status = CIRCUIT_SIGNALS[known[0]]["status"]
    return {
        "tripped": True,
        "status": status,
        "signals": known + unknown,
        "labels": [CIRCUIT_SIGNALS[item]["label"] for item in known],
        "action": "stop_and_hand_over",
        "allow_auto_retry": False,
    }


def log_anomaly(
    task_id: str, task_type: str, signals: list[str], *, account_id: str = "", stage: str = ""
) -> dict[str, Any]:
    decision = circuit_decision(signals)
    log_action(
        task_id,
        task_type,
        stage or "anomaly",
        "circuit_breaker",
        account_id=account_id,
        target=",".join(signals),
        ok=not decision["tripped"],
        detail=decision,
    )
    return decision


# --- 5.5.11 稳定性指标与扩频判定 -----------------------------------------


def stability_report(
    days: int = 1, *, now: datetime | None = None
) -> dict[str, Any]:
    """汇总 5.3 的观测指标；分母全部是已知任务数。"""
    moment = now or datetime.now(timezone.utc)
    start = (moment - timedelta(days=max(1, days))).isoformat()
    with connect() as conn:
        raw_sessions = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM publish_sessions WHERE created_at >= ?", (start,)
            ).fetchall()
        ]
        # 沙盒发布会话不构成平台风险证据，必须排除在稳定性结论之外（T2.4）。
        sandbox_sessions = [item for item in raw_sessions if item.get("is_sandbox")]
        sessions = [item for item in raw_sessions if not item.get("is_sandbox")]
        actions = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM action_logs WHERE created_at >= ?", (start,)
            ).fetchall()
        ]
        failures = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM collection_failures WHERE occurred_at >= ?", (start,)
            ).fetchall()
        ]
    task_ids = {item["task_id"] for item in actions}
    action_count = len(actions)
    failed_actions = len([item for item in actions if not item["ok"]])
    with connect() as conn:
        ordered = [
            row_dict(row)
            for row in conn.execute(
                "SELECT task_id, created_at FROM action_logs WHERE created_at >= ?"
                " ORDER BY id",
                (start,),
            ).fetchall()
        ]
    per_task: dict[str, list[datetime]] = {}
    for item in ordered:
        per_task.setdefault(item["task_id"], []).append(parse_timestamp(item["created_at"]))
    intervals: list[float] = []
    for times in per_task.values():
        intervals.extend(
            (times[idx] - times[idx - 1]).total_seconds() * 1000
            for idx in range(1, len(times))
        )
    total_tasks = len(task_ids)
    # 真实发布会话的终态名称是 result_unknown / paused_login / waiting_login 等，
    # 与旧指标里的 published / needs_login 不是同一套词汇（T2.4 口径错位修复）。
    published = [
        item
        for item in sessions
        # 只有 confirmed 才算成功：历史 '' 是旧实现没记账，不能当成功（T2.4）。
        if item["status"] == "published"
        and str(item.get("result_state") or "") == "confirmed"
    ]
    unknown = [
        item
        for item in sessions
        if item["status"] == "result_unknown"
        or (
            item["status"] == "published"
            and str(item.get("result_state") or "") == "unknown_publish_state"
        )
    ]
    login_failed = [
        item
        for item in sessions
        if item["status"] in {"needs_login", "paused_login", "waiting_login"}
    ]
    anomaly = [
        item
        for item in actions
        if item["action"] in {"circuit_breaker", "abort_on_anomaly"} and not item["ok"]
    ]
    interrupted_statuses = {
        "cancelled",
        "failed",
        "failed_retryable",
        "failed_terminal",
        "result_unknown",
        "needs_login",
        "paused_login",
        "paused_verification",
        "paused_structure",
        "waiting_login",
    }
    interrupted = [
        item for item in sessions if item["status"] in interrupted_statuses
    ]
    hashes: dict[str, int] = {}
    for item in sessions:
        key = item.get("content_hash") or ""
        if key:
            hashes[key] = hashes.get(key, 0) + 1
    duplicates = sum(count - 1 for count in hashes.values() if count > 1)
    resolved = [item for item in unknown if item.get("resolved_at")]
    recoveries = [item for item in failures if item.get("resolved_at")]

    def ratio(part: int, whole: int) -> float | None:
        return round(part / whole, 4) if whole else None

    metrics = {
        "window_days": days,
        "window_start": start,
        "window_end": moment.isoformat(),
        "tasks": total_tasks,
        "actions": action_count,
        "actions_per_task": ratio(action_count, total_tasks),
        "avg_action_interval_ms": (
            round(sum(intervals) / len(intervals)) if intervals else None
        ),
        "failed_action_rate": ratio(failed_actions, action_count),
        "sessions": len(sessions),
        "sandbox_sessions": len(sandbox_sessions),
        "duplicate_publish_count": duplicates,
        "unknown_result_rate": ratio(len(unknown), len(sessions)),
        "publish_success_rate": ratio(len(published), len(sessions)),
        "login_failure_rate": ratio(len(login_failed), len(sessions)),
        "anomaly_events": len(anomaly),
        "anomaly_page_rate": ratio(len(anomaly), max(1, total_tasks)),
        "interrupt_rate": ratio(len(interrupted), len(sessions)),
        "human_takeover_rate": ratio(len(resolved), len(unknown)),
        "recovery_rate": ratio(len(recoveries), len(failures)),
        "failure_stages": _failure_stage_distribution(actions),
        "denominator_note": "所有比率的分母都是已知任务/会话/动作数，不使用估算值",
    }
    checks: list[dict[str, Any]] = []
    reasons: list[str] = []

    def add(name: str, value, limit, *, max_required: bool) -> None:
        if value is None:
            checks.append(
                {"name": name, "value": None, "limit": limit, "status": "no_data"}
            )
            return
        bad = value > limit if max_required else value < limit
        checks.append(
            {
                "name": name,
                "value": value,
                "limit": limit,
                "status": "degraded" if bad else "ok",
            }
        )
        if bad:
            reasons.append(f"{name}={value} 越界（阈值 {limit}）")

    add("duplicate_publish_count", duplicates, STABILITY_RULES["max_duplicate_publish"], max_required=True)
    if len(sessions) >= STABILITY_RULES["min_tasks_for_conclusion"]:
        add("unknown_result_rate", metrics["unknown_result_rate"], STABILITY_RULES["max_unknown_result_rate"], max_required=True)
        add("login_failure_rate", metrics["login_failure_rate"], STABILITY_RULES["max_login_failure_rate"], max_required=True)
        add("interrupt_rate", metrics["interrupt_rate"], STABILITY_RULES["max_interrupt_rate"], max_required=True)
        add("human_takeover_rate", metrics["human_takeover_rate"], STABILITY_RULES["max_human_takeover_rate"], max_required=True)
        add("anomaly_page_rate", metrics["anomaly_page_rate"], STABILITY_RULES["max_anomaly_page_rate"], max_required=True)
    else:
        checks.append(
            {
                "name": "sample_size",
                "value": len(sessions),
                "limit": STABILITY_RULES["min_tasks_for_conclusion"],
                "status": "no_data",
            }
        )
    degraded = [item for item in checks if item["status"] == "degraded"]
    if degraded:
        status = "degraded"
    elif total_tasks == 0:
        status = "no_data"
    elif len(sessions) < STABILITY_RULES["min_tasks_for_conclusion"]:
        status = "insufficient"
    else:
        status = "stable"
    return {
        "behavior_version": BEHAVIOR_VERSION,
        "status": status,
        "metrics": metrics,
        "checks": checks,
        "reasons": reasons,
        "rules": dict(STABILITY_RULES),
    }


def _failure_stage_distribution(actions: list[dict[str, Any]]) -> dict[str, int]:
    distribution: dict[str, int] = {}
    for item in actions:
        if item["ok"]:
            continue
        distribution[item["stage"] or "unknown"] = (
            distribution.get(item["stage"] or "unknown", 0) + 1
        )
    return distribution


def record_stability_snapshot(days: int = 1) -> dict[str, Any]:
    report = stability_report(days=days)
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO stability_snapshots
            (window_start, window_end, metrics_json, status, reasons_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                report["metrics"]["window_start"],
                report["metrics"]["window_end"],
                json_dump(report["metrics"]),
                report["status"],
                json_dump(report["reasons"]),
                utc_now(),
            ),
        )
        snapshot_id = cursor.lastrowid
    return {**report, "snapshot_id": snapshot_id}


def list_stability_snapshots(limit: int = 20) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM stability_snapshots ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    result = []
    for row in rows:
        item = row_dict(row)
        item["metrics"] = json_load(item["metrics_json"], {})
        item["reasons"] = json_load(item["reasons_json"], [])
        result.append(item)
    return result


def frequency_expansion_allowed(now: datetime | None = None) -> dict[str, Any]:
    """5.5.11：连续一个观察周期不恶化，才允许扩大频率。

    判定需要「观察周期内的稳定性快照」：至少 2 条快照，且全部为 stable，
    并且最后一条快照距现在不超过一个观察周期。
    `insufficient`/`no_data` 表示样本不足、尚无结论：不能扩频，但也不等于恶化。
    """
    moment = now or datetime.now(timezone.utc)
    snapshots = list_stability_snapshots(limit=20)
    window = timedelta(days=STABILITY_RULES["observation_days"])
    recent = [
        item
        for item in snapshots
        if moment - parse_timestamp(item["created_at"]) <= window * 2
    ]
    if len(recent) < 2:
        return {
            "allowed": False,
            "reason": (
                "稳定性观察周期未完成：至少需要同一观察周期内 2 次快照，"
                f"当前 {len(recent)} 次"
            ),
            "snapshots": len(recent),
            "status": "insufficient",
        }
    degraded = [item for item in recent if item["status"] == "degraded"]
    if degraded:
        return {
            "allowed": False,
            "reason": f"最近一个观察周期存在 {len(degraded)} 次恶化快照，先修复再扩频",
            "snapshots": len(recent),
            "status": "degraded",
            "degraded_reasons": degraded[0]["reasons"],
        }
    inconclusive = [item for item in recent if item["status"] != "stable"]
    if inconclusive:
        return {
            "allowed": False,
            "reason": (
                f"最近一个观察周期有 {len(inconclusive)} 次快照样本不足，"
                "尚未形成稳定结论，暂不扩频"
            ),
            "snapshots": len(recent),
            "status": "insufficient",
        }
    return {
        "allowed": True,
        "reason": "连续观察周期内稳定性未恶化",
        "snapshots": len(recent),
        "status": "stable",
    }


def behavior_overview() -> dict[str, Any]:
    profile = behavior_profile()
    return {
        "behavior_version": BEHAVIOR_VERSION,
        "profile": profile.as_dict(),
        "sandbox": settings.sandbox_publish,
        "budgets": {name: budget_for(name) for name in TASK_TYPES},
        "stability": stability_report(days=STABILITY_RULES["observation_days"]),
        "frequency_expansion": frequency_expansion_allowed(),
        "circuit_signals": {
            key: value["label"] for key, value in CIRCUIT_SIGNALS.items()
        },
    }
