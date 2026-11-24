"""热点任务配置：版本常量、权重/阈值、配置校验与任务创建。"""
from __future__ import annotations

from app.services import collection

ALGORITHM_VERSION = "trend-rules-v1.0"

CONFIG_VERSION = "trend-task-config-v1.0"

HEAT_WEIGHTS = {
    "time_momentum": 0.45,
    "new_interaction": 0.30,
    "topic_diffusion": 0.25,
}

VALUE_WEIGHTS = {
    "account_relevance": 0.40,
    "interaction_depth": 0.35,
    "content_gap": 0.25,
}

FINAL_WEIGHTS = {"heat": 0.60, "value": 0.40}

TIER_THRESHOLDS = {
    "hot_heat": 0.60,
    "hot_diffusion_authors": 3,
    "hot_confidence": 0.50,
    "high_value": 0.60,
    "high_value_relevance": 0.50,
    "observing": 0.45,
}

TIME_WINDOWS: dict[str, int] = {"24h": 1440, "72h": 4320, "7d": 10080}

# V2-1-05：业务观察窗口与快照分桶粒度是两个独立维度。
# - observation_window（24h/72h/7d）：决定「最近热点」的业务范围；
# - snapshot_bucket_minutes：只决定快照按多久聚合，不参与业务筛选。
OBSERVATION_WINDOWS: dict[str, int] = {"24h": 1440, "72h": 4320, "7d": 10080}

CONTENT_TYPES_ALLOWED: tuple[str, ...] = ("image", "video", "tag", "music")

REFRESH_POLICIES: tuple[str, ...] = ("daily", "hourly", "manual")

MAX_KEYWORDS = 10

MAX_NOTES_PER_KEYWORD = 20

SNAPSHOT_BUCKET_MINUTES = 1440

TIER_HOT_CANDIDATE = "hot_candidate"

TIER_HIGH_VALUE = "high_value_candidate"

TIER_OBSERVING = "observing"

TIER_LOW = "low_priority"

TIER_LABELS = {
    TIER_HOT_CANDIDATE: "真热点候选",
    TIER_HIGH_VALUE: "高价值候选",
    TIER_OBSERVING: "持续观察",
    TIER_LOW: "低优先级",
}

DECISIONS: tuple[str, ...] = ("observe_only", "to_topic", "to_template_research", "ignore")

DECISION_LABELS = {
    "observe_only": "仅观察",
    "to_topic": "进入选题",
    "to_template_research": "进入模板研究",
    "ignore": "忽略",
}

class TrendConfigError(ValueError):
    """热点任务配置不合法。"""

def build_task_config(payload: dict[str, Any]) -> dict[str, Any]:
    """校验并规范化热点任务配置，保存为任务快照。"""
    raw_keywords = payload.get("keywords") or []
    if isinstance(raw_keywords, str):
        raw_keywords = [item for item in raw_keywords.split(",") if item.strip()]
    if not isinstance(raw_keywords, list) or not raw_keywords:
        raise TrendConfigError("keywords 不能为空")
    keywords: list[str] = []
    for item in raw_keywords:
        text = str(item).strip()
        if not text:
            continue
        if len(text) > 40:
            raise TrendConfigError(f"关键词过长（≤40 字）：{text[:20]}…")
        if text not in keywords:
            keywords.append(text)
    if not keywords:
        raise TrendConfigError("keywords 不能为空")
    if len(keywords) > MAX_KEYWORDS:
        raise TrendConfigError(f"单轮任务最多 {MAX_KEYWORDS} 个关键词")

    content_types = payload.get("content_types") or ["image", "video"]
    if not isinstance(content_types, list):
        raise TrendConfigError("content_types 必须是数组")
    normalized_types: list[str] = []
    for item in content_types:
        value = str(item).strip()
        if value not in CONTENT_TYPES_ALLOWED:
            raise TrendConfigError(
                f"不支持的内容类型：{value}（可选 {', '.join(CONTENT_TYPES_ALLOWED)}）"
            )
        if value not in normalized_types:
            normalized_types.append(value)

    time_window = str(payload.get("time_window") or "24h")
    if time_window not in TIME_WINDOWS:
        raise TrendConfigError(
            f"不支持的观察窗口：{time_window}（可选 {', '.join(TIME_WINDOWS)}）"
        )

    limit = payload.get("limit", MAX_NOTES_PER_KEYWORD)
    try:
        limit = int(limit)
    except (TypeError, ValueError) as exc:
        raise TrendConfigError("limit 必须是整数") from exc
    if limit < 1 or limit > MAX_NOTES_PER_KEYWORD:
        raise TrendConfigError(f"单关键词最多采集 {MAX_NOTES_PER_KEYWORD} 条")

    refresh_policy = str(payload.get("refresh_policy") or "daily")
    if refresh_policy not in REFRESH_POLICIES:
        raise TrendConfigError(
            f"不支持的刷新策略：{refresh_policy}（可选 {', '.join(REFRESH_POLICIES)}）"
        )

    account_theme = str(payload.get("account_theme") or "").strip()
    manual_review_required = payload.get("manual_review_required", True)

    return {
        "config_version": CONFIG_VERSION,
        "task_type": "trend_discovery",
        "keywords": keywords,
        "content_types": normalized_types,
        "time_window": time_window,
        "time_window_minutes": TIME_WINDOWS[time_window],
        "snapshot_bucket_minutes": SNAPSHOT_BUCKET_MINUTES,
        "limit": limit,
        "account_theme": account_theme,
        "refresh_policy": refresh_policy,
        "manual_review_required": bool(manual_review_required),
        "max_notes_per_keyword": MAX_NOTES_PER_KEYWORD,
    }

def create_task(payload: dict[str, Any]) -> dict[str, Any]:
    """创建每日热点任务，配置随任务快照保存。"""
    config = build_task_config(payload)
    created = collection.create_run(
        task_type="trend_discovery",
        target_kind="keyword",
        target_value="|".join(config["keywords"]),
        config=config,
        requested_limit=config["limit"] * len(config["keywords"]),
        window_minutes=config["snapshot_bucket_minutes"],
    )
    return created

TEMPLATE_STATUSES: tuple[str, ...] = ("candidate", "confirmed", "rejected")
