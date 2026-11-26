"""app.services.ops_ops.checkpoints：ops.py 拆分实现（R14 纯搬移）。"""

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
from app.services.publisher import publisher_health
from app.services.ops_ops.config import (
    CHECKPOINTS,
)
from app.services.ops_ops.common import (
    LOGGER,
    _day_bounds,
)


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
