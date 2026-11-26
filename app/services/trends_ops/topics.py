"""由候选生成选题卡与每日概览。"""
from __future__ import annotations

from app.db import connect
from app.db import json_dump
from app.db import utc_now

from app.services.trends_ops.config import ALGORITHM_VERSION, SNAPSHOT_BUCKET_MINUTES, TIER_LABELS
from app.services.trends_ops.storage import _candidate_report, list_candidates, record_decision
from app.services.error_logging import _log_suppressed_error

def create_topic_from_candidate(
    content_id: str,
    *,
    confirmed_by: str,
    window_minutes: int = SNAPSHOT_BUCKET_MINUTES,
    angle: str = "",
    note: str = "",
) -> dict[str, Any]:
    """人工确认「进入选题」后，把热点候选转成选题卡（带来源归因）。

    只迁移主题与方法，不搬运原文、图片或音乐；`source='trend'` 让运营复盘能
    对比「热点推荐」与「人工选题」的实际表现。
    """
    operator = (confirmed_by or "").strip()
    if not operator:
        raise ValueError("必须提供人工确认人，系统不会自动确认选题")
    candidates = list_candidates(window_minutes=window_minutes, limit=200)
    target = next((item for item in candidates if item["content_id"] == content_id), None)
    if target is None:
        raise ValueError("该内容没有可用的热度评分，不能进入选题")
    content = target.get("content") or {}
    topics = [str(item).lstrip("#") for item in (content.get("topics") or []) if item]
    title = str(content.get("title") or "").strip()
    theme = topics[0] if topics else title
    from app.services import agent as agent_service

    try:
        context = agent_service.account_context()
        if not theme or theme == content_id:
            theme = context.get("domain") or "热点主题"
        audience = context.get("audience") or "同类兴趣用户"
    except Exception as exc:  # noqa: BLE001 - 画像缺失不应阻断选题确认
        _log_suppressed_error("读取账号画像失败", exc)
        if not theme or theme == content_id:
            theme = "热点主题"
        audience = "同类兴趣用户"
    user_problem = f"看到{theme}这类内容，想借鉴但不知道怎么换成自己的场景"
    resolved_angle = angle.strip() or f"只借结构不搬原帖，用自有素材重做一遍{theme}"
    variants = (
        "先别照搬，拆开看它为什么有效",
        "如果换成我的场景，我会先改这一步",
        "能借鉴的其实只有结构",
    )
    variant = variants[sum(ord(char) for char in content_id) % len(variants)]
    topic_title = f"{theme}：{variant}"[:60]
    knowledge_refs = [
        {
            "source": "trend_candidate",
            "content_id": content_id,
            "window_minutes": window_minutes,
            "bucket_start": target["bucket_start"],
            "algorithm_version": target["algorithm_version"],
            "tier": target["tier"],
            "heat_score": target["heat_score"],
            "value_score": target["value_score"],
            "confidence_factor": target["confidence_factor"],
            "topics": topics,
            "note": "仅参考主题与结构，不复用原文、图片或音乐",
        }
    ]
    evidence_ids = [content_id] if content_id else []
    evidence_mode = (
        "platform_evidence" if evidence_ids else "self_experience_required"
    )
    now = utc_now()
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO topic_cards
            (title, audience, user_problem, angle, content_function, score,
             evidence_ids, evidence_mode, knowledge_refs, status, created_at,
             source, source_ref, created_by)
            VALUES (?, ?, ?, ?, '教程', ?, ?, ?, ?, 'candidate', ?, 'trend', ?, ?)
            """,
            (
                topic_title,
                audience,
                user_problem,
                resolved_angle,
                float(target["final_priority"] or 0),
                json_dump(evidence_ids),
                evidence_mode,
                json_dump(knowledge_refs),
                now,
                f"trend:{content_id}:{window_minutes}:{target['bucket_start']}",
                operator,
            ),
        )
        topic_card_id = cursor.lastrowid
    record_decision(
        content_id,
        "to_topic",
        window_minutes=window_minutes,
        note=note or f"已转选题卡 {topic_card_id}",
        decided_by=operator,
    )
    return {
        "topic_card_id": topic_card_id,
        "content_id": content_id,
        "source": "trend",
        "tier": target["tier"],
        "evidence_mode": evidence_mode,
        "confirmed_by": operator,
        "note": "热点只提供主题与结构参考，内容需重新创作",
    }

def daily_summary(
    *,
    window_minutes: int = SNAPSHOT_BUCKET_MINUTES,
    observation_window: str | None = None,
    from_ts: Any = None,
    to_ts: Any = None,
) -> dict[str, Any]:
    """每日趋势摘要：只陈述事实与局限，不把候选说成确认热点。

    V2-1-05：支持显式业务窗口；没有样本时返回空计数与 `reason`，不伪造分数。
    """
    report = _candidate_report(
        window_minutes=window_minutes,
        observation_window=observation_window,
        tier=None,
        limit=200,
        from_ts=from_ts,
        to_ts=to_ts,
    )
    candidates = report["items"]
    tier_counts: dict[str, int] = {}
    for item in candidates:
        tier_counts[item["tier"]] = tier_counts.get(item["tier"], 0) + 1
    decided = sum(1 for item in candidates if item["decision"])
    missing_music = sum(
        1 for item in candidates if not (item.get("content") or {}).get("music")
    )
    return {
        "algorithm_version": ALGORITHM_VERSION,
        "window_minutes": report["window_minutes"],
        "observation_window": report["observation_window"],
        "snapshot_bucket_minutes": report["snapshot_bucket_minutes"],
        "business_window_filtered": report["business_window_filtered"],
        "window_start": report["window_start"],
        "window_end": report["window_end"],
        "sample_status": "ok" if candidates else "no_samples",
        "reason": report["reason"],
        "denominator_note": report["denominator_note"],
        "generated_at": utc_now(),
        "total_candidates": len(candidates),
        "tier_counts": {
            TIER_LABELS.get(tier, tier): count for tier, count in tier_counts.items()
        },
        "waiting_for_second_snapshot": sum(
            1 for item in candidates if item["explanation"]["confidence"]["snapshot_count"] < 2
        ),
        "missing_music_field": missing_music,
        "decided_count": decided,
        "needs_human_review": max(0, len(candidates) - decided),
        "limitations": [
            "「真热点候选」需人工确认后才可称为确认热点",
            "没有第二次快照的内容不展示增长率",
            "没有曝光分母时不输出互动率",
            "热点内容默认只能作为趋势与结构参考，不自动进入商用模板库",
            "没有窗口内样本时返回空结果与原因，不补 0、不产生假分数",
        ],
    }
