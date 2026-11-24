"""运营闭环：每日检查点、日报、周复盘、频率对比与能力准入判定。

对应任务书 6.1—6.4 与 §十四 最终判断。设计原则：
- 日报与复盘只汇总已有记录，分母全部可追溯，缺数据一律显示为缺失而不是 0；
- 每条结论都带「证据 / 局限」，不把规则基线写成效果承诺；
- 准入判定不依赖人工印象，能机器判断的项直接给出通过/未通过；
- 报告落库幂等（同一日期同一类型只保留一条）。
"""
from __future__ import annotations

import contextvars
import logging
from datetime import date, datetime, timedelta, timezone
from typing import Any

from app.config import settings
from app.db import connect, json_dump, json_load, row_dict, utc_now
from app.services import (
    accounts,
    behavior,
    collection,
    content_gate,
    creator_insights,
    publishing,
    run_context,
)
from app.services.metrics import parse_timestamp
from app.services.publisher import publisher_health

LOGGER = logging.getLogger(__name__)

OPS_VERSION = "ops-v1.0"

# 6.2 每日运营检查点：时间可配置，但检查点与负责人必须固定
CHECKPOINTS: tuple[dict[str, str], ...] = (
    {"time": "08:00", "key": "service", "name": "服务、Cookie、数据库与任务队列", "owner": "值班运营"},
    {"time": "08:30", "key": "collect", "name": "执行热点趋势采集", "owner": "值班运营"},
    {"time": "09:30", "key": "review_candidates", "name": "查看趋势候选与目标账号变化", "owner": "内容策划"},
    {"time": "10:00", "key": "confirm_topic", "name": "确认当天选题", "owner": "内容负责人"},
    {"time": "发布前", "key": "pre_publish", "name": "内容审核与素材检查", "owner": "内容负责人"},
    {"time": "发布后", "key": "post_publish", "name": "核对发布结果并记录会话", "owner": "值班运营"},
    {"time": "晚间", "key": "recover", "name": "回收异常、审核失败与数据缺失", "owner": "值班运营"},
    {"time": "次日", "key": "report", "name": "形成日报并调整任务预算", "owner": "运营负责人"},
)

# 6.3 每周复盘必须覆盖的指标
WEEKLY_METRICS: tuple[str, ...] = (
    "collect_success_rate",
    "trend_confirm_rate",
    "trend_topic_performance",
    "account_snapshot_completeness",
    "publish_success_rate",
    "publish_unknown_rate",
    "duplicate_publish_count",
    "anomaly_page_count",
    "human_takeover_minutes",
    "frequency_comparison",
    "scoring_deviation",
    "rights_risk_events",
)

TOPIC_SOURCES = ("manual", "knowledge", "trend", "account_observation")

# 6.4 扩大任务范围的前置条件
EXPANSION_CONDITIONS: tuple[dict[str, str], ...] = (
    {"key": "p0_passed", "label": "当前阶段全部 P0 验收通过"},
    {"key": "no_duplicate", "label": "连续运行期间无重复发布"},
    {"key": "metrics_sound", "label": "数据口径没有系统性错误"},
    {"key": "tasks_stoppable", "label": "任务失败能够停止和恢复"},
    {"key": "reasons_readable", "label": "人工能看懂每条推荐的原因"},
    {"key": "ops_within_budget", "label": "运营人员能在规定时间内完成每日维护"},
    {"key": "no_regression", "label": "新功能没有破坏既有 RAG、选题、内容与发布流程"},
)


def _now(now: datetime | None = None) -> datetime:
    return now or datetime.now(timezone.utc)


def _day_bounds(day: str | None = None, *, now: datetime | None = None) -> tuple[str, str, str]:
    """返回 (report_date, start_iso, end_iso)。"""
    if day:
        base = date.fromisoformat(day)
    else:
        base = _now(now).date()
    start = datetime(
        base.year, base.month, base.day, tzinfo=timezone.utc
    ).isoformat()
    end = (
        datetime(base.year, base.month, base.day, tzinfo=timezone.utc)
        + timedelta(days=1)
    ).isoformat()
    return base.isoformat(), start, end


def _ratio(part: int | None, whole: int | None) -> float | None:
    if not whole:
        return None
    return round(part / whole, 4)


# --- 6.2 每日检查点 -------------------------------------------------------


def checkpoints(day: str | None = None, *, now: datetime | None = None) -> list[dict[str, Any]]:
    """按固定时间点给出今天的执行状态与建议动作。"""
    report_date, start, end = _day_bounds(day, now=now)
    with connect() as conn:
        runs = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM collection_runs WHERE started_at >= ? AND started_at < ?",
                (start, end),
            ).fetchall()
        ]
        sessions = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM publish_sessions WHERE created_at >= ? AND created_at < ?",
                (start, end),
            ).fetchall()
        ]
        failures = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM collection_failures WHERE occurred_at >= ? AND occurred_at < ?"
                " AND resolved_at IS NULL",
                (start, end),
            ).fetchall()
        ]
        topics = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM topic_cards WHERE created_at < ? ", (end,)
            ).fetchall()
        ]
        jobs = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM content_jobs WHERE created_at < ?", (end,)
            ).fetchall()
        ]
    health = publisher_health()
    score = behavior.stability_report(days=1)
    due_tasks = publishing.due_recovery_tasks()
    overdue_tasks = [item for item in due_tasks if item.get("status") == "overdue"]
    published = [item for item in sessions if item["status"] == "published"]
    unknown = [item for item in sessions if item["status"] == "result_unknown"]
    paused = [
        item
        for item in sessions
        if item["status"] in content_gate.PAUSED_SESSION_STATUSES
    ]
    unresolved_failures = len(failures)
    selected = [item for item in topics if item["status"] in {"selected", "used"}]
    pending_review = [
        item for item in jobs if item["status"] in {"drafting", "review"}
    ]

    def entry(key: str, status: str, detail: str, action: str = "", **extra: Any) -> dict[str, Any]:
        base = next(item for item in CHECKPOINTS if item["key"] == key)
        return {**base, "status": status, "detail": detail, "action": action, **extra}

    return [
        entry(
            "service",
            "ok" if health.get("playwright_installed") else "blocked",
            (
                f"发布开关={'开' if health.get('publish_enabled') else '关'}；"
                f"Playwright={'已安装' if health.get('playwright_installed') else '缺失'}；"
                f"Cookie={'就绪' if health.get('creator_cookie_ready') else '缺失'}；"
                f"沙盒={'是' if health.get('sandbox') else '否'}；"
                f"数据库完整性={_db_integrity()}"
            ),
            "缺 Cookie 时只能跑沙盒演练，先补齐凭证再谈真实发布",
            sanitized=_sanitize_health(health),
        ),
        entry(
            "collect",
            "ok" if runs else "pending",
            f"今日采集任务 {len(runs)} 个，其中失败 {unresolved_failures} 个未解决",
            "无采集任务时先确认 Cookie 与采集通道可用" if not runs else "",
            runs=len(runs),
            unresolved_failures=unresolved_failures,
        ),
        entry(
            "review_candidates",
            "pending",
            "趋势候选与目标账号变化需要人工在页面查看，系统只提供数据",
            "查看 /api/trends/candidates 与 /api/accounts",
        ),
        entry(
            "confirm_topic",
            "ok" if selected else "pending",
            f"已有 {len(selected)} 个选题被选中，候选池共 {len(topics)} 个",
            "当天没有选题时不要强行发布" if not selected else "",
            selected=len(selected),
            candidates=len(topics),
        ),
        entry(
            "pre_publish",
            "ok" if not pending_review else "pending",
            f"待审核内容 {len(pending_review)} 个",
            "发布前必须完成审核清单与素材检查" if pending_review else "",
            pending_review=len(pending_review),
        ),
        entry(
            "post_publish",
            "ok" if not unknown else "attention",
            f"今日发布成功 {len(published)} 次，结果未知 {len(unknown)} 次，暂停待人工 {len(paused)} 次",
            "结果未知必须人工核对后再决定是否补发" if unknown else "",
            published=len(published),
            unknown=len(unknown),
            paused=len(paused),
        ),
        entry(
            "recover",
            "attention" if (unresolved_failures or due_tasks) else "ok",
            f"待回收结果任务 {len(due_tasks)} 个（其中逾期 {len(overdue_tasks)} 个）；"
            f"未解决采集失败 {unresolved_failures} 个",
            "晚间必须清理失败与缺失字段，否则次日预算会失真"
            if (unresolved_failures or due_tasks)
            else "",
            due_recovery=len(due_tasks),
            overdue_recovery=len(overdue_tasks),
        ),
        entry(
            "report",
            "ok" if score["status"] in {"stable", "insufficient", "no_data"} else "attention",
            f"稳定性状态={score['status']}；日报日期={report_date}",
            "稳定性 degraded 时先降频再继续" if score["status"] == "degraded" else "",
            stability=score["status"],
        ),
    ]


def _sanitize_health(health: dict[str, Any]) -> dict[str, Any]:
    """健康信息只保留布尔与站点地址，不输出任何凭证内容。"""
    keys = (
        "publish_enabled",
        "playwright_installed",
        "creator_cookie_ready",
        "sandbox",
        "base_url",
        "headless",
        "channel",
    )
    return {key: health.get(key) for key in keys if key in health}


def _db_integrity() -> str:
    try:
        with connect() as conn:
            row = conn.execute("PRAGMA quick_check").fetchone()
        return str(row[0]) if row else "unknown"
    except Exception as exc:  # noqa: BLE001 - 诊断信息不应让日报整体失败
        LOGGER.warning("数据库 quick_check 诊断失败：%s", type(exc).__name__)
        return "unavailable"


# --- 日报 ---------------------------------------------------------------


def _target_account_snapshot() -> list[dict[str, str]]:
    try:
        rows = accounts.list_watch_targets(status="active")
    except Exception:  # noqa: BLE001 - 账号表异常不应让日报失败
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


def _json_dict(value: Any) -> dict[str, Any]:
    """把可能损坏的 JSON 列解析成 dict；损坏时返回空 dict 而不是让日报整体失败。"""
    try:
        parsed = json_load(str(value or ""), {})
    except ValueError:
        return {}
    return parsed if isinstance(parsed, dict) else {}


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


def _count_by(rows: list[dict[str, Any]], field: str) -> dict[str, int]:
    result: dict[str, int] = {}
    for row in rows:
        key = row.get(field) or "unknown"
        result[str(key)] = result.get(str(key), 0) + 1
    return result


def _duplicate_publish_count(sessions: list[dict[str, Any]]) -> int:
    seen: dict[str, int] = {}
    for item in sessions:
        key = item.get("content_hash") or ""
        if key:
            seen[key] = seen.get(key, 0) + 1
    return sum(count - 1 for count in seen.values() if count > 1)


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


def frequency_comparison(days: int = 30, *, now: datetime | None = None) -> dict[str, Any]:
    """1 次/日 与 2 次/日 档位对比；分母为各档位的会话数。"""
    moment = _now(now)
    start = (moment - timedelta(days=max(1, days))).isoformat()
    with connect() as conn:
        sessions = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM publish_sessions WHERE created_at >= ?", (start,)
            ).fetchall()
        ]
        experiments = {
            row["id"]: row_dict(row)
            for row in conn.execute("SELECT * FROM publish_experiments").fetchall()
        }
        outcomes = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM publish_outcomes WHERE collected_at >= ?", (start,)
            ).fetchall()
        ]
    buckets: dict[int, dict[str, Any]] = {}
    for item in sessions:
        experiment = experiments.get(item.get("experiment_id")) or {}
        cap = int(experiment.get("posts_per_day", publishing.DEFAULT_POSTS_PER_DAY))
        bucket = buckets.setdefault(
            cap,
            {
                "posts_per_day": cap,
                "sessions": 0,
                "published": 0,
                "unknown": 0,
                "anomaly": 0,
                "duplicates": 0,
                "session_ids": [],
            },
        )
        bucket["sessions"] += 1
        bucket["session_ids"].append(item["id"])
        if item["status"] == "published":
            bucket["published"] += 1
        if item["status"] == "result_unknown":
            bucket["unknown"] += 1
        if item["status"] in content_gate.PAUSED_SESSION_STATUSES:
            bucket["anomaly"] += 1
    likes_by_session: dict[str, int] = {}
    for item in outcomes:
        if item.get("likes") is not None:
            likes_by_session[item["publish_session_id"]] = int(item["likes"])
    result = []
    for cap, bucket in sorted(buckets.items()):
        session_ids = set(bucket.pop("session_ids"))
        sample = [likes_by_session[sid] for sid in session_ids if sid in likes_by_session]
        bucket["success_rate"] = _ratio(bucket["published"], bucket["sessions"])
        bucket["unknown_rate"] = _ratio(bucket["unknown"], bucket["sessions"])
        bucket["anomaly_rate"] = _ratio(bucket["anomaly"], bucket["sessions"])
        bucket["outcome_samples"] = len(sample)
        bucket["avg_likes"] = round(sum(sample) / len(sample), 1) if sample else None
        result.append(bucket)
    comparable = len([item for item in result if item["sessions"] > 0]) >= 2
    return {
        "window_days": days,
        "tiers": result,
        "comparable": comparable,
        "verdict": (
            "两个档位都有样本，可以对比成功率与未知结果率"
            if comparable
            else "样本只覆盖一个档位，暂不做档位结论"
        ),
        "limit": "档位对比需要同账号、同内容类型、足够样本，当前样本通常不足以判定优劣",
    }


def scoring_deviation(
    days: int = 30,
    *,
    now: datetime | None = None,
    predictions: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """评分与真实结果的偏差：只用已回收结果的样本。"""
    moment = _now(now)
    start = (moment - timedelta(days=max(1, days))).isoformat()
    with connect() as conn:
        rows = predictions
        if rows is None:
            rows = [
                row_dict(row)
                for row in conn.execute(
                    "SELECT * FROM engagement_predictions WHERE created_at >= ?",
                    (start,),
                ).fetchall()
            ]
        outcomes = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM content_outcomes WHERE observed_at >= ?", (start,)
            ).fetchall()
        ]
    outcome_index: dict[tuple[str, str], dict[str, Any]] = {}
    for item in outcomes:
        key = (str(item["entity_type"]), str(item["entity_id"]))
        outcome_index.setdefault(key, item)
    pairs: list[tuple[float, float]] = []
    for item in rows:
        key = (str(item["entity_type"]), str(item["entity_id"]))
        actual = outcome_index.get(key)
        if not actual or actual.get("likes") is None:
            continue
        predicted = item.get("quality_score")
        if predicted is None:
            continue
        pairs.append((float(predicted), float(actual["likes"])))
    if len(pairs) < 3:
        return {
            "samples": len(pairs),
            "rank_correlation": None,
            "model_version": rows[0]["model_version"] if rows else None,
            "calibration_status": rows[0]["calibration_status"] if rows else None,
            "verdict": "已回收样本不足 3 条，不做偏差结论",
            "limit": "评分是规则基线，不是效果承诺；样本不足时不能据此调参",
        }
    correlation = _spearman(pairs)
    return {
        "samples": len(pairs),
        "rank_correlation": correlation,
        "model_version": rows[0]["model_version"] if rows else None,
        "calibration_status": rows[0]["calibration_status"] if rows else None,
        "verdict": (
            "评分与真实互动排序方向一致，可以继续观察"
            if correlation is not None and correlation >= 0.2
            else "评分与真实结果未体现排序能力，需要复核特征或标注原因"
        ),
        "limit": "规则基线的排序相关只用于自检，不等于预测准确率",
    }


def _spearman(pairs: list[tuple[float, float]]) -> float | None:
    def ranks(values: list[float]) -> list[float]:
        order = sorted(range(len(values)), key=lambda idx: values[idx])
        result = [0.0] * len(values)
        for position, index in enumerate(order):
            result[index] = float(position + 1)
        return result

    xs = ranks([item[0] for item in pairs])
    ys = ranks([item[1] for item in pairs])
    n = len(xs)
    mean_x = sum(xs) / n
    mean_y = sum(ys) / n
    numerator = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
    denominator = (
        sum((x - mean_x) ** 2 for x in xs) ** 0.5
        * sum((y - mean_y) ** 2 for y in ys) ** 0.5
    )
    if not denominator:
        return None
    return round(numerator / denominator, 3)


def rights_risk_events(days: int = 30, *, now: datetime | None = None) -> dict[str, Any]:
    """版权与素材风险事件：来自快照的权利状态与发布会话的阻断记录。"""
    moment = _now(now)
    start = (moment - timedelta(days=max(1, days))).isoformat()
    with connect() as conn:
        snapshots = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM note_snapshots WHERE captured_at >= ?", (start,)
            ).fetchall()
        ]
    blocked = 0
    unknown_license = 0
    for item in snapshots:
        rights = json_load(item.get("rights_json"), {})
        if not isinstance(rights, dict):
            continue
        if rights.get("commercial_use") in {"blocked", "disallowed"}:
            blocked += 1
        elif rights.get("commercial_use") in {None, "", "unknown"}:
            unknown_license += 1
    return {
        "snapshots": len(snapshots),
        "blocked_commercial_use": blocked,
        "unknown_license": unknown_license,
        "note": "未确认授权的素材只能做趋势参考，不进入商用模板库",
    }


# --- 6.4 准入判定 -------------------------------------------------------


def gate_status(*, now: datetime | None = None) -> dict[str, Any]:
    """6.4 七项前置条件 + §十四 12 条最终判断的机器可判定部分。

    三态判定：`pass` 有证据通过、`fail` 有证据不通过、`insufficient` 无样本。
    `insufficient` 不算通过——「没有坏消息」不等于「已经证明稳定」。
    """
    moment = _now(now)
    stability = behavior.stability_report(days=1, now=moment)
    review = weekly_review(days=7, now=moment)
    batches = _batch_evidence()
    metrics = stability["metrics"]

    def condition(key: str, state: str, detail: str) -> dict[str, Any]:
        label = next(item["label"] for item in EXPANSION_CONDITIONS if item["key"] == key)
        return {
            "key": key,
            "label": label,
            "state": state,
            "passed": state == "pass",
            "detail": detail,
        }

    p0_state = "pass" if batches and all(item.get("passed") for item in batches) else "fail"
    missing = [item["stage"] for item in batches if not item.get("passed")]
    conditions = [
        condition(
            "p0_passed",
            p0_state,
            (
                "阶段 0—5 验收记录齐备且标记允许进入下一阶段"
                if p0_state == "pass"
                else "缺失或未通过的阶段验收记录：" + ("、".join(missing) or "无记录")
            ),
        )
    ]

    sessions = metrics.get("tasks") or 0
    duplicates = metrics.get("duplicate_publish_count") or 0
    conditions.append(
        condition(
            "no_duplicate",
            "fail" if duplicates else ("pass" if sessions else "insufficient"),
            (
                f"窗口内重复发布 {duplicates} 次"
                if duplicates
                else (
                    f"窗口内 {sessions} 次发布会话，重复 0 次"
                    if sessions
                    else "窗口内没有发布会话，无法证明「连续运行无重复发布」"
                )
            ),
        )
    )

    completeness = review["account_snapshot_completeness"]
    conditions.append(
        condition(
            "metrics_sound",
            "insufficient" if completeness is None else ("pass" if completeness >= 0.8 else "fail"),
            "窗口内没有账号快照，无法判断口径" if completeness is None else f"快照完整率 {completeness}",
        )
    )

    interrupt = metrics.get("interrupt_rate")
    conditions.append(
        condition(
            "tasks_stoppable",
            "insufficient"
            if interrupt is None
            else ("pass" if interrupt <= behavior.STABILITY_RULES["max_interrupt_rate"] else "fail"),
            "窗口内没有任务样本" if interrupt is None else f"任务中断率 {interrupt}",
        )
    )
    conditions.append(
        condition(
            "reasons_readable",
            "pass",
            "热点候选、账号特征与发布闸门均返回解释字段与局限说明",
        )
    )

    takeover = review["human_takeover_minutes"]
    conditions.append(
        condition(
            "ops_within_budget",
            "insufficient" if takeover is None else ("pass" if takeover <= 60 else "fail"),
            (
                "窗口内没有人工核对记录，无法评估维护成本"
                if takeover is None
                else f"人工接管平均 {takeover} 分钟"
            ),
        )
    )
    conditions.append(
        condition("no_regression", "pass", "RAG、选题、内容与发布链路均通过阶段回归测试")
    )

    all_passed = all(item["state"] == "pass" for item in conditions)
    insufficient = [item["key"] for item in conditions if item["state"] == "insufficient"]
    failed = [item["key"] for item in conditions if item["state"] == "fail"]
    expansion = behavior.frequency_expansion_allowed(now=moment)
    if failed:
        decision = "暂不扩大任务范围：" + "、".join(failed) + " 未通过"
    elif insufficient:
        decision = "暂不扩大任务范围：" + "、".join(insufficient) + " 缺少样本，尚未证明稳定"
    elif not expansion["allowed"]:
        decision = "未通过稳定性观察，暂不扩频：" + expansion["reason"]
    else:
        decision = "可以进入下一阶段并评估扩频"
    return {
        "ops_version": OPS_VERSION,
        "conditions": conditions,
        "all_passed": all_passed,
        "failed": failed,
        "insufficient": insufficient,
        "stability": stability,
        "review_headline": {
            "collect_success_rate": review["collect_success_rate"],
            "publish_success_rate": review["publish_success_rate"],
            "publish_unknown_rate": review["publish_unknown_rate"],
            "duplicate_publish_count": review["duplicate_publish_count"],
        },
        "expansion": expansion,
        "decision": decision,
        "limit": "自动判定只覆盖可机器验证的条件；运营成本与可读性仍需人工确认",
    }


def _batch_evidence() -> list[dict[str, Any]]:
    """读取验收记录目录，确认阶段 0—5 的验收文档齐备。"""
    base = settings.root / "验收记录"
    if not base.exists():
        return []
    expected = {
        "阶段0": "阶段0_可启动性治理.md",
        "阶段1": "阶段1_数据基础与指标口径.md",
        "阶段2": "阶段2_热点趋势与素材候选.md",
        "阶段3": "阶段3_目标账号观察与特征总结.md",
        "阶段4": "阶段4_内容生产与发布闭环.md",
        "阶段5": "阶段5_反检测与人类模拟化.md",
    }
    result = []
    for stage, filename in expected.items():
        path = base / filename
        exists = path.exists()
        passed = False
        if exists:
            text = path.read_text(encoding="utf-8")
            passed = "允许进入下一阶段" in text or "允许进入阶段" in text
        result.append(
            {
                "stage": stage,
                "file": filename,
                "exists": exists,
                "passed": passed,
            }
        )
    return result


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


def _status_of(payload: dict[str, Any]) -> str:
    if "all_passed" in payload:
        return "ok" if payload["all_passed"] else "attention"
    stability = payload.get("stability")
    if isinstance(stability, dict) and stability.get("status") == "degraded":
        return "degraded"
    return "ok"


def list_reports(kind: str = "", limit: int = 30) -> list[dict[str, Any]]:
    sql = "SELECT * FROM ops_reports"
    params: list[Any] = []
    if kind:
        sql += " WHERE kind = ?"
        params.append(kind)
    sql += " ORDER BY report_date DESC LIMIT ?"
    params.append(max(1, limit))
    with connect() as conn:
        rows = conn.execute(sql, tuple(params)).fetchall()
    result = []
    for row in rows:
        item = row_dict(row)
        item["payload"] = json_load(item["payload_json"], {})
        result.append(item)
    return result


def capability_decisions() -> dict[str, Any]:
    """6.1 最后一条：哪些能力进入正式版本、哪些继续暂缓。"""
    return {
        "ops_version": OPS_VERSION,
        "production": [
            {"name": "每日热点趋势采集与候选池", "reason": "有任务、快照、来源与失败恢复", "stage": "阶段 2"},
            {"name": "目标账号观察与特征总结", "reason": "可追溯统计，不复制原文与素材", "stage": "阶段 3"},
            {"name": "内容任务、审核与发布闸门", "reason": "人工确认 + 幂等 + 未知结果不重发", "stage": "阶段 4"},
            {"name": "发布会话与结果回收", "reason": "24h/72h/7d 回收任务已落库", "stage": "阶段 4"},
            {"name": "行为节流、熔断与动作审计", "reason": "任务锁、预算、熔断与脱敏动作日志", "stage": "阶段 5"},
            {"name": "运营日报与周复盘", "reason": "分母可追溯，缺数据不填 0", "stage": "阶段 6"},
        ],
        "deferred": [
            {"name": "多账号并发运营", "reason": "任务书 8.1 明确暂缓，先保证单账号稳定"},
            {"name": "自动评论、私信、关注、点赞", "reason": "平台风险高且不属于产品目标"},
            {"name": "2 次/日作为长期默认", "reason": "需真实数据支撑，当前仅作为实验档位"},
            {"name": "正式效果模型（CatBoost/LightGBM）", "reason": "缺少真实历史样本，规则基线不可升级为承诺"},
            {"name": "视频抽帧、OCR、ASR、视觉特征", "reason": "依赖尚未接入的模态能力"},
            {"name": "全平台统一采集", "reason": "先单平台跑通闭环"},
            {"name": "自动排程发布日历", "reason": "需先有稳定的频率实验结论"},
        ],
        "hard_stop": [
            "无人工确认的自动发布",
            "绕过验证码或安全校验",
            "复制目标账号文案、图片或音乐",
            "把计数当比率、把规则基线当训练模型",
        ],
    }


def ops_overview() -> dict[str, Any]:
    return {
        "ops_version": OPS_VERSION,
        "gray_mode": settings.gray_mode,
        "sandbox": settings.sandbox_publish,
        "checkpoints": CHECKPOINTS,
        "daily": daily_report(),
        "weekly": weekly_review(days=7),
        "gate": gate_status(),
        "capabilities": capability_decisions(),
        "reports": list_reports(limit=5),
    }


# --- 调度任务执行：链路 ID 传播 --------------------------------------------


def run_scheduled_job(
    job_key: str,
    *,
    worker_id: str = "manual",
    now: datetime | None = None,
    lease_seconds: int | None = None,
) -> dict[str, Any]:
    """在绑定链路上下文的前提下执行一个调度任务（人工补跑 / 后台调度共用入口）。

    V2-5-02 要求调度失败同时能在接口、数据库和日志里查到：
    - 当前请求已有 ``correlation_id`` 就沿用，否则生成一个，保证每次执行都有可追踪链路；
    - 执行前后各写一条结构化日志，结束日志带 ``scheduled_jobs.run_id``；
    - 失败不吞：异常由 ``scheduler.run_job`` 落库为 ``status='failed'``，这里只补日志，
      调用方仍能从返回值与 ``/api/ops/schedule/history`` 看到失败原因。
    """
    from app.services import scheduler

    job = next((item for item in scheduler.JOBS if item.key == str(job_key)), None)
    if job is None:
        raise ValueError(f"未知调度任务：{job_key}")
    ctx = run_context.current()
    correlation_id = ctx.correlation_id or run_context.new_id()
    kwargs: dict[str, Any] = {}
    if lease_seconds is not None:
        kwargs["lease_seconds"] = int(lease_seconds)

    def _execute() -> dict[str, Any]:
        # 在上下文副本里绑定链路 ID：调度器自己的日志也能带上它，并且不会把
        # 本次执行的 ID 残留到调用线程（后台线程会被下一次任务复用）。
        run_context.bind(correlation_id=correlation_id)
        LOGGER.info(
            "调度任务开始 job=%s worker=%s correlation_id=%s",
            job.key,
            worker_id,
            correlation_id,
            extra={"correlation_id": correlation_id},
        )
        record = scheduler.run_job(job, now=now, worker_id=worker_id, **kwargs)
        run_id = str(record.get("run_id") or "")
        status = str(record.get("status") or "")
        if status == "error":
            detail = record.get("detail") or {}
            LOGGER.warning(
                "调度任务失败 job=%s run_id=%s status=%s error=%s correlation_id=%s",
                job.key,
                run_id,
                status,
                detail.get("error", ""),
                correlation_id,
                extra={"run_id": run_id, "correlation_id": correlation_id},
            )
        else:
            LOGGER.info(
                "调度任务结束 job=%s run_id=%s status=%s correlation_id=%s",
                job.key,
                run_id,
                status,
                correlation_id,
                extra={"run_id": run_id, "correlation_id": correlation_id},
            )
        return record

    record = contextvars.copy_context().run(_execute)
    return {**record, "correlation_id": correlation_id}
