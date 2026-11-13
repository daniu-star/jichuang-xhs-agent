"""热点趋势：任务配置校验、热度/价值/置信度评分、分层与素材闸门。

公式与阈值全部带版本（任务书 2-03）：
    HeatScore    = 45% 时间动量 + 30% 新增互动代理 + 25% 主题扩散
    ValueScore   = 40% 账号相关度 + 35% 互动深度 + 25% 内容缺口
    FinalPriority= (60% HeatScore + 40% ValueScore) × ConfidenceFactor

硬约束：
- 单篇高点赞不能单独认定为真热点；
- 没有第二次快照不能宣称「持续增长」，也不能进入真热点候选；
- 没有曝光分母不输出任何互动率，只用「互动结构占比」这类分母已知的指标；
- 缺失的分量不参与加权，权重按剩余分量重新归一，同时降低置信度。
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Iterable

from app.db import connect, json_dump, json_load, row_dict, utc_now
from app.services import collection, normalize
from app.services.metrics import (
    COUNT_FIELDS,
    MetricError,
    interaction_rate,
    parse_timestamp,
)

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


def _clamp(value: float) -> float:
    return max(0.0, min(1.0, float(value)))


def _normalized_weights(components: dict[str, dict[str, Any]], weights: dict[str, float]) -> dict[str, float]:
    available = {
        name: weight
        for name, weight in weights.items()
        if components.get(name, {}).get("value") is not None
    }
    total = sum(available.values())
    if total <= 0:
        return {}
    return {name: weight / total for name, weight in available.items()}


def _weighted(components: dict[str, dict[str, Any]], weights: dict[str, float]) -> float | None:
    effective = _normalized_weights(components, weights)
    if not effective:
        return None
    return round(
        sum(components[name]["value"] * weight for name, weight in effective.items()), 6
    )


def _component(value: float | None, *, status: str, evidence: Any = None, reason: str = "") -> dict[str, Any]:
    return {
        "value": None if value is None else round(_clamp(value), 6),
        "status": status,
        "evidence": evidence if evidence is not None else {},
        "missing_reason": reason,
    }


def _time_momentum(
    published_at: str | None, snapshots: list[dict[str, Any]], now: datetime
) -> dict[str, Any]:
    """时间动量 = 新鲜度（0—1）与相邻快照互动增幅的组合。"""
    parts: list[tuple[float, str]] = []
    if published_at:
        age_hours = (now - parse_timestamp(published_at)).total_seconds() / 3600
        if age_hours < 0:
            return _component(None, status="invalid", reason="发布时间晚于当前时间")
        freshness = _clamp(1 - age_hours / 168)
        parts.append((freshness, f"发布至今 {age_hours:.1f} 小时"))
    if len(snapshots) >= 2:
        newest, previous = snapshots[0], snapshots[1]
        def total(rows: dict[str, Any]) -> int | None:
            values = [rows.get(name) for name in ("likes", "saves", "comments", "shares")]
            if all(item is None for item in values):
                return None
            return sum(item or 0 for item in values)

        delta = collection.snapshot_delta(total(newest), total(previous))
        if delta["status"] == "counter_regression":
            parts.append((0.0, "计数回退，动量按 0 处理"))
        elif delta["value"] is not None:
            hours = max(
                1.0,
                (
                    parse_timestamp(newest["bucket_start"])
                    - parse_timestamp(previous["bucket_start"])
                ).total_seconds()
                / 3600,
            )
            velocity = delta["value"] / hours
            parts.append((_clamp(velocity / 200), f"新增互动 {delta['value']} / {hours:.0f} 小时"))
    if not parts:
        return _component(None, status="missing", reason="缺少发布时间且不足两次快照")
    value = sum(item[0] for item in parts) / len(parts)
    return _component(value, status="ok", evidence=[item[1] for item in parts])


def _new_interaction(snapshots: list[dict[str, Any]]) -> dict[str, Any]:
    """新增互动代理：只用相邻快照的增量，不用单篇总量。"""
    if len(snapshots) < 2:
        return _component(None, status="missing", reason="需要第二次快照才能计算新增互动")
    newest, previous = snapshots[0], snapshots[1]
    deltas: dict[str, int] = {}
    for name in ("likes", "saves", "comments", "shares"):
        result = collection.snapshot_delta(newest.get(name), previous.get(name))
        if result["value"] is not None:
            deltas[name] = result["value"]
    if not deltas:
        return _component(None, status="missing", reason="相邻快照缺少可比计数")
    total = sum(deltas.values())
    return _component(_clamp(total / 500), status="ok", evidence=deltas)


def _topic_diffusion(
    topics: Iterable[str], topic_author_map: dict[str, set[str]]
) -> dict[str, Any]:
    """主题扩散：同一话题下有多个独立作者出现。"""
    best_topic = None
    best_authors: set[str] = set()
    for topic in topics:
        authors = topic_author_map.get(topic) or set()
        if len(authors) > len(best_authors):
            best_topic, best_authors = topic, authors
    if not best_authors:
        return _component(None, status="missing", reason="没有可用话题标签")
    count = len(best_authors)
    return _component(
        _clamp((count - 1) / 4),
        status="ok",
        evidence={"topic": best_topic, "distinct_authors": count},
    )


def _keyword_hits(text: str, keywords: Iterable[str]) -> list[str]:
    lowered = (text or "").lower()
    return [word for word in keywords if word.lower() in lowered]


def _account_relevance(
    *, title: str, topics: list[str], account_theme: str, keywords: Iterable[str]
) -> dict[str, Any]:
    """账号相关度：与本轮关键词、账号主题的重合程度。"""
    haystack = " ".join([title or "", *topics])
    hits = _keyword_hits(haystack, keywords)
    if hits:
        return _component(
            _clamp(0.6 + 0.1 * len(hits)),
            status="ok",
            evidence={"matched_keywords": hits},
        )
    if account_theme:
        theme_hits = _keyword_hits(haystack, [account_theme])
        if theme_hits:
            return _component(
                0.5, status="ok", evidence={"matched_theme": account_theme}
            )
    return _component(0.0, status="ok", evidence={"matched_keywords": []})


def _interaction_depth(counts: dict[str, Any]) -> dict[str, Any]:
    """互动深度：收藏与评论占全部互动的比例（分母已知，但不是「互动率」）。"""
    likes = counts.get("likes")
    saves = counts.get("saves")
    comments = counts.get("comments")
    shares = counts.get("shares")
    if all(item is None for item in (likes, saves, comments, shares)):
        return _component(None, status="missing", reason="缺少互动计数")
    deep = (saves or 0) + (comments or 0)
    total = (likes or 0) + deep + (shares or 0)
    if total <= 0:
        return _component(None, status="missing", reason="互动总量为 0，无法计算占比")
    return _component(
        _clamp(deep / total * 1.5),
        status="ok",
        evidence={"deep_interactions": deep, "total_interactions": total},
    )


def _content_gap(topics: list[str], own_topics: Iterable[str]) -> dict[str, Any]:
    """内容缺口：公司账号尚未覆盖该话题时得分更高。"""
    if not topics:
        return _component(None, status="missing", reason="没有话题标签，无法判断缺口")
    owned = set(own_topics)
    overlap = [topic for topic in topics if topic in owned]
    score = 1.0 - len(overlap) / len(topics)
    return _component(
        _clamp(score),
        status="ok",
        evidence={"covered_topics": overlap, "uncovered": [t for t in topics if t not in owned]},
    )


def _confidence(
    components: dict[str, dict[str, Any]],
    *,
    snapshot_count: int,
    coverage: float,
    source_tier: str,
) -> dict[str, Any]:
    base = 0.40
    if snapshot_count >= 2:
        base += 0.20
    base += 0.20 * _clamp(coverage)
    if source_tier == "A":
        base += 0.20
    elif source_tier == "B":
        base += 0.10
    available = sum(
        1 for item in components.values() if item["value"] is not None
    )
    base *= 0.7 + 0.3 * (available / max(1, len(components)))
    return {
        "value": round(_clamp(base), 4),
        "snapshot_count": snapshot_count,
        "field_coverage": round(coverage, 4),
        "source_tier": source_tier,
        "available_components": available,
    }


def _tier(
    *,
    heat: float | None,
    value: float | None,
    confidence: float,
    components: dict[str, dict[str, Any]],
) -> tuple[str, list[str]]:
    """分层；没有第二次快照时最高只能到「持续观察」（任务书 2-04 / 7.1）。"""
    reasons: list[str] = []
    diffusion = components["topic_diffusion"]["evidence"].get("distinct_authors", 0)
    has_second = components["new_interaction"]["value"] is not None

    if not has_second:
        reasons.append("只有一次快照，不能认定为真热点或持续增长")
        if (heat is not None and heat >= TIER_THRESHOLDS["observing"]) or (
            value is not None and value >= TIER_THRESHOLDS["observing"]
        ):
            return TIER_OBSERVING, reasons + ["热度或价值达到观察线"]
        return TIER_LOW, reasons + ["数据不足且未达观察线"]

    hot = (
        heat is not None
        and heat >= TIER_THRESHOLDS["hot_heat"]
        and diffusion >= TIER_THRESHOLDS["hot_diffusion_authors"]
        and confidence >= TIER_THRESHOLDS["hot_confidence"]
    )
    if hot:
        return TIER_HOT_CANDIDATE, [
            f"Heat={heat:.2f} ≥ {TIER_THRESHOLDS['hot_heat']}",
            f"独立作者 {diffusion} ≥ {TIER_THRESHOLDS['hot_diffusion_authors']}",
            f"置信度 {confidence:.2f} ≥ {TIER_THRESHOLDS['hot_confidence']}",
        ]

    relevance = components["account_relevance"]["value"] or 0.0
    gap = components["content_gap"]["value"] or 0.0
    if (
        value is not None
        and value >= TIER_THRESHOLDS["high_value"]
        and relevance >= TIER_THRESHOLDS["high_value_relevance"]
        and gap > 0
    ):
        return TIER_HIGH_VALUE, [
            f"Value={value:.2f} ≥ {TIER_THRESHOLDS['high_value']}",
            f"账号相关度 {relevance:.2f} ≥ {TIER_THRESHOLDS['high_value_relevance']}",
            "存在内容缺口",
        ]

    if (heat is not None and heat >= TIER_THRESHOLDS["observing"]) or (
        value is not None and value >= TIER_THRESHOLDS["observing"]
    ):
        return TIER_OBSERVING, ["达到观察线，但未满足热点或高价值条件"]
    return TIER_LOW, ["数据弱或与定位无关，仅保留证据"]


def _now() -> datetime:
    return datetime.now(timezone.utc)


# --- V2-1-05：业务窗口 / 分桶语义 ------------------------------------------


def window_minutes_to_label(minutes: int) -> str:
    """分钟数 → 业务窗口标签；未知粒度显式返回 f"{minutes}min"，不猜测。"""
    normalized = int(minutes)
    for label, value in OBSERVATION_WINDOWS.items():
        if value == normalized:
            return label
    return f"{normalized}min"


def window_label_to_minutes(label: str) -> int:
    """业务窗口标签 → 分钟数；兼容历史遗留的 f"{n}min" 形式。"""
    if label in OBSERVATION_WINDOWS:
        return OBSERVATION_WINDOWS[label]
    text = str(label or "").strip()
    if text.endswith("min"):
        try:
            minutes = int(text[:-3])
        except ValueError as exc:
            raise ValueError(f"不支持的观察窗口：{label}") from exc
        if minutes > 0:
            return minutes
    raise ValueError(
        f"不支持的观察窗口：{label}（可选 {', '.join(OBSERVATION_WINDOWS)}）"
    )


def _positive_minutes(value: Any, field: str) -> int:
    try:
        minutes = int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field} 必须是正整数分钟：{value!r}") from exc
    if minutes <= 0:
        raise ValueError(f"{field} 必须是正整数分钟：{value!r}")
    return minutes


def _resolve_time_window(
    *,
    window_minutes: int | None,
    observation_window: str | None,
    snapshot_bucket_minutes: int | None,
) -> dict[str, Any]:
    """把新旧两套窗口参数归一成明确的业务窗口 + 分桶粒度。

    - 显式传 `observation_window`：新契约，业务窗口由标签决定，按业务窗口筛选；
    - 只传 `window_minutes`：旧契约。旧参数同时承担两种语义，因此
      `window_minutes` 继续作为分桶粒度；只有当它恰好等于已知业务窗口
      （1440/4320/10080）时才反推业务窗口，否则（如 60）只当分桶，
      不擅自假设业务窗口。
    """
    bucket = _positive_minutes(
        snapshot_bucket_minutes
        if snapshot_bucket_minutes is not None
        else (window_minutes if window_minutes is not None else SNAPSHOT_BUCKET_MINUTES),
        "snapshot_bucket_minutes",
    )
    if observation_window is not None:
        label = str(observation_window).strip()
        return {
            "explicit": True,
            "legacy": False,
            "observation_window": label,
            "observation_minutes": window_label_to_minutes(label),
            "snapshot_bucket_minutes": bucket,
            "business_filter": True,
        }
    legacy_minutes = _positive_minutes(
        window_minutes if window_minutes is not None else SNAPSHOT_BUCKET_MINUTES,
        "window_minutes",
    )
    known = legacy_minutes in OBSERVATION_WINDOWS.values()
    return {
        "explicit": False,
        "legacy": True,
        "observation_window": window_minutes_to_label(legacy_minutes),
        "observation_minutes": legacy_minutes if known else None,
        "snapshot_bucket_minutes": bucket,
        "business_filter": known,
    }


def _window_bounds(
    now: datetime,
    minutes: int,
    from_ts: Any = None,
    to_ts: Any = None,
) -> tuple[datetime, datetime]:
    """业务窗口 [now - minutes, now]；显式 from/to 只能收窄，不能放宽窗口。"""
    start = now - timedelta(minutes=minutes)
    end = now
    if from_ts is not None:
        start = max(start, parse_timestamp(from_ts, "from_ts"))
    if to_ts is not None:
        end = min(end, parse_timestamp(to_ts, "to_ts"))
    return start, end


def _iso(moment: datetime) -> str:
    return moment.astimezone(timezone.utc).isoformat()


def _content_time_anchor(latest: dict[str, Any]) -> str | None:
    """内容的业务时间锚点：优先发布时间，缺失时退化为最新快照时间。"""
    return (
        latest.get("published_at")
        or latest.get("captured_at")
        or latest.get("bucket_start")
    )


def _latest_snapshot_at(latest: dict[str, Any]) -> str | None:
    return latest.get("captured_at") or latest.get("bucket_start")


def _within_window(anchor: Any, start: datetime, end: datetime) -> bool:
    """锚点是否落在业务窗口内；无法解析的时间一律视为不可追溯（False）。"""
    if not anchor:
        return False
    try:
        moment = parse_timestamp(anchor, "内容时间锚点")
    except MetricError:
        return False
    return start <= moment <= end


def _topic_author_map(contents: list[dict[str, Any]]) -> dict[str, set[str]]:
    mapping: dict[str, set[str]] = {}
    for item in contents:
        author = item.get("author_id") or ""
        if not author:
            continue
        for topic in item.get("topics") or []:
            mapping.setdefault(topic, set()).add(author)
    return mapping


def _load_contents(window_minutes: int) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT content_id, MAX(bucket_start) AS latest_bucket
            FROM note_snapshots WHERE window_minutes = ?
            GROUP BY content_id
            """,
            (window_minutes,),
        ).fetchall()
    contents: list[dict[str, Any]] = []
    for row in rows:
        snapshots = collection.list_snapshots(
            row["content_id"], window_minutes=window_minutes, limit=100
        )
        if not snapshots:
            continue
        latest = snapshots[0]
        contents.append(
            {
                "content_id": row["content_id"],
                "snapshots": snapshots,
                "latest": latest,
                "topics": latest.get("topics") or [],
                "author_id": latest.get("author_id"),
                "title": latest.get("title") or "",
            }
        )
    return contents


def compute_trend_scores(
    *,
    window_minutes: int = SNAPSHOT_BUCKET_MINUTES,
    observation_window: str | None = None,
    snapshot_bucket_minutes: int | None = None,
    keywords: Iterable[str] = (),
    account_theme: str = "",
    own_topics: Iterable[str] = (),
    content_ids: Iterable[str] | None = None,
) -> dict[str, Any]:
    """对快照数据打分并落库；返回本轮摘要。

    V2-1-05：`observation_window` 是业务窗口（24h/72h/7d），
    `snapshot_bucket_minutes` 是快照分桶粒度，两者互不影响。
    只传旧的 `window_minutes` 时按旧语义工作（它同时作为分桶粒度），
    不做业务窗口过滤，保证旧调用与旧数据行为不变。
    """
    keywords = list(keywords)
    own_topics = list(own_topics)
    window = _resolve_time_window(
        window_minutes=window_minutes,
        observation_window=observation_window,
        snapshot_bucket_minutes=snapshot_bucket_minutes,
    )
    bucket = window["snapshot_bucket_minutes"]
    contents = _load_contents(bucket)
    now = _now()
    # 显式业务窗口（新契约）下，窗口外内容不参与评分：它们不是当前热点候选。
    skipped: list[dict[str, Any]] = []
    window_start: datetime | None = None
    window_end: datetime | None = None
    if window["explicit"]:
        window_start, window_end = _window_bounds(now, window["observation_minutes"])
        kept: list[dict[str, Any]] = []
        for item in contents:
            anchor = _content_time_anchor(item["latest"])
            if not _within_window(anchor, window_start, window_end):
                skipped.append(
                    {
                        "content_id": item["content_id"],
                        "content_time": anchor,
                        "reason": "发布时间（缺失时取最新快照时间）不在业务窗口内",
                    }
                )
                continue
            kept.append(item)
        contents = kept
    # 主题扩散必须基于整个时间窗内的全部内容，不能只看本轮要打分的子集。
    author_map = _topic_author_map(contents)
    if content_ids is not None:
        wanted = set(content_ids)
        contents = [item for item in contents if item["content_id"] in wanted]
        # 只报告本轮点名内容的跳过原因，避免把窗口外历史数据全部回传。
        skipped = [item for item in skipped if item["content_id"] in wanted]
    scored: list[dict[str, Any]] = []
    tier_counts: dict[str, int] = {}

    for item in contents:
        latest = item["latest"]
        components = {
            "time_momentum": _time_momentum(
                latest.get("published_at"), item["snapshots"], now
            ),
            "new_interaction": _new_interaction(item["snapshots"]),
            "topic_diffusion": _topic_diffusion(item["topics"], author_map),
            "account_relevance": _account_relevance(
                title=item["title"],
                topics=item["topics"],
                account_theme=account_theme,
                keywords=keywords,
            ),
            "interaction_depth": _interaction_depth(latest),
            "content_gap": _content_gap(item["topics"], own_topics),
        }
        heat = _weighted(components, HEAT_WEIGHTS)
        value = _weighted(components, VALUE_WEIGHTS)
        confidence = _confidence(
            components,
            snapshot_count=len(item["snapshots"]),
            coverage=_coverage(latest.get("field_status") or {}),
            source_tier=latest.get("source_tier") or "A",
        )
        if heat is None or value is None:
            final = None
        else:
            final = round(
                (FINAL_WEIGHTS["heat"] * heat + FINAL_WEIGHTS["value"] * value)
                * confidence["value"],
                6,
            )
        tier, tier_reasons = _tier(
            heat=heat, value=value, confidence=confidence["value"], components=components
        )
        explanation = {
            "algorithm_version": ALGORITHM_VERSION,
            "weights": {
                "heat": HEAT_WEIGHTS,
                "value": VALUE_WEIGHTS,
                "final": FINAL_WEIGHTS,
            },
            "thresholds": TIER_THRESHOLDS,
            "components": components,
            "effective_weights": {
                "heat": _normalized_weights(components, HEAT_WEIGHTS),
                "value": _normalized_weights(components, VALUE_WEIGHTS),
            },
            "confidence": confidence,
            "tier_reasons": tier_reasons,
            "rate_policy": "没有曝光或播放分母时不输出互动率",
        }
        record = {
            "content_id": item["content_id"],
            # 旧列 window_minutes 继续承载分桶粒度（主键的一部分），业务窗口另存。
            "window_minutes": bucket,
            "bucket_start": latest["bucket_start"],
            "algorithm_version": ALGORITHM_VERSION,
            "observation_window": window["observation_window"],
            "snapshot_bucket_minutes": bucket,
            "published_at": latest.get("published_at"),
            "latest_snapshot_at": _latest_snapshot_at(latest),
            "heat_score": heat,
            "value_score": value,
            "confidence_factor": confidence["value"],
            "final_priority": final,
            "tier": tier,
            "explanation": explanation,
            "content_type": latest.get("content_type"),
            "title": item["title"],
            "author_id": item["author_id"],
            "topics": item["topics"],
            "music": latest.get("music"),
            "rights": latest.get("rights") or {},
            "snapshot_count": len(item["snapshots"]),
        }
        _persist(record, components)
        scored.append(record)
        tier_counts[tier] = tier_counts.get(tier, 0) + 1

    scored.sort(
        key=lambda row: (row["final_priority"] is None, -(row["final_priority"] or 0))
    )
    reason: str | None = None
    if not scored:
        reason = (
            "业务窗口内没有可评分的内容：没有发布时间（缺失时取最新快照时间）"
            "落在窗口内且可追溯的快照"
            if window["explicit"]
            else "没有可评分的快照数据"
        )
    return {
        "algorithm_version": ALGORITHM_VERSION,
        "window_minutes": bucket,
        "observation_window": window["observation_window"],
        "observation_minutes": window["observation_minutes"],
        "snapshot_bucket_minutes": bucket,
        "business_window_filtered": bool(window["explicit"]),
        "window_start": _iso(window_start) if window_start else None,
        "window_end": _iso(window_end) if window_end else None,
        "scored": len(scored),
        "tier_counts": tier_counts,
        "items": scored,
        "skipped": skipped,
        "reason": reason,
    }


def _coverage(field_status: dict[str, str]) -> float:
    if not field_status:
        return 0.0
    present = sum(1 for value in field_status.values() if value == "present")
    return present / len(field_status)


def _persist(record: dict[str, Any], components: dict[str, dict[str, Any]]) -> None:
    now = utc_now()
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO trend_scores
            (content_id, window_minutes, bucket_start, algorithm_version, heat_score,
             value_score, confidence_factor, final_priority, tier, explanation_json,
             computed_at, observation_window, snapshot_bucket_minutes, published_at,
             latest_snapshot_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(content_id, window_minutes, bucket_start, algorithm_version)
            DO UPDATE SET
                heat_score = excluded.heat_score,
                value_score = excluded.value_score,
                confidence_factor = excluded.confidence_factor,
                final_priority = excluded.final_priority,
                tier = excluded.tier,
                explanation_json = excluded.explanation_json,
                computed_at = excluded.computed_at,
                observation_window = excluded.observation_window,
                snapshot_bucket_minutes = excluded.snapshot_bucket_minutes,
                published_at = excluded.published_at,
                latest_snapshot_at = excluded.latest_snapshot_at
            """,
            (
                record["content_id"],
                record["window_minutes"],
                record["bucket_start"],
                record["algorithm_version"],
                record["heat_score"],
                record["value_score"],
                record["confidence_factor"],
                record["final_priority"],
                record["tier"],
                json_dump(record["explanation"]),
                now,
                record["observation_window"],
                record["snapshot_bucket_minutes"],
                record["published_at"],
                record["latest_snapshot_at"],
            ),
        )
        for name, item in components.items():
            conn.execute(
                """
                INSERT INTO note_features
                (content_id, snapshot_bucket, feature_name, feature_version,
                 feature_value_json, evidence_json, missing_reason, computed_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(content_id, snapshot_bucket, feature_version, feature_name)
                DO UPDATE SET
                    feature_value_json = excluded.feature_value_json,
                    evidence_json = excluded.evidence_json,
                    missing_reason = excluded.missing_reason,
                    computed_at = excluded.computed_at
                """,
                (
                    record["content_id"],
                    record["bucket_start"],
                    name,
                    ALGORITHM_VERSION,
                    json_dump(item["value"]),
                    json_dump(item["evidence"]),
                    item["missing_reason"] or None,
                    now,
                ),
            )


# --- 查询与人工确认 ---------------------------------------------------------


def _decorate_candidates(conn: Any, rows: Iterable[Any]) -> list[dict[str, Any]]:
    """补全候选的解释、分层标签、人工决策与最新快照内容。"""
    items: list[dict[str, Any]] = []
    for row in rows:
        item = row_dict(row)
        item["explanation"] = json_load(item.pop("explanation_json"), {})
        item["tier_label"] = TIER_LABELS.get(item["tier"], item["tier"])
        # 决策记录沿用旧键 window_minutes；新写入行的该列即分桶粒度。
        item["decision"] = _decision_for(
            conn, item["content_id"], item["window_minutes"], item["bucket_start"]
        )
        snapshot = conn.execute(
            """
            SELECT title, content_type, author_id, topics_json, music_json,
                   rights_json, likes, saves, comments, shares, impressions, views,
                   source_tier, field_status_json
            FROM note_snapshots
            WHERE content_id = ? AND window_minutes = ? AND bucket_start = ?
            """,
            (item["content_id"], item["window_minutes"], item["bucket_start"]),
        ).fetchone()
        if snapshot:
            item["content"] = {
                "title": snapshot["title"],
                "content_type": snapshot["content_type"],
                "author_id": snapshot["author_id"],
                "topics": json_load(snapshot["topics_json"], []),
                "music": json_load(snapshot["music_json"], None),
                "rights": json_load(snapshot["rights_json"], {}),
                "counts": {name: snapshot[name] for name in COUNT_FIELDS},
                "source_tier": snapshot["source_tier"],
                "field_status": json_load(snapshot["field_status_json"], {}),
            }
        items.append(item)
    return items


def _no_candidate_reason(window: dict[str, Any]) -> str:
    if window["business_filter"]:
        return f"业务窗口 {window['observation_window']} 内没有可用快照"
    return "没有可用快照"


def _candidate_report(
    *,
    window_minutes: int,
    observation_window: str | None,
    tier: str | None,
    limit: int,
    from_ts: Any,
    to_ts: Any,
) -> dict[str, Any]:
    """候选查询的唯一实现：业务窗口筛选 + 新旧参数兼容 + 元信息。

    筛选口径（任务书 5.2）：内容的发布时间（缺失时退化为最新快照时间）
    必须落在 [now - 业务窗口, now]；显式 from_ts/to_ts 只能收窄该区间。
    分桶粒度只影响快照存储，不参与这里的业务筛选。
    """
    window = _resolve_time_window(
        window_minutes=window_minutes,
        observation_window=observation_window,
        snapshot_bucket_minutes=None,
    )
    now = _now()
    start_text: str | None = None
    end_text: str | None = None
    if window["business_filter"]:
        start, end = _window_bounds(now, window["observation_minutes"], from_ts, to_ts)
        start_text, end_text = _iso(start), _iso(end)
    elif from_ts is not None or to_ts is not None:
        # 旧调用只给分桶粒度，无法确定业务窗口；显式 from/to 仍作为时间范围生效。
        if from_ts is not None:
            start_text = _iso(parse_timestamp(from_ts, "from_ts"))
        if to_ts is not None:
            end_text = _iso(parse_timestamp(to_ts, "to_ts"))

    wheres = ["algorithm_version = ?", "observation_window = ?"]
    params: list[Any] = [ALGORITHM_VERSION, window["observation_window"]]
    if window["legacy"]:
        # 旧契约：旧列 window_minutes 仍是分桶键，保持原来的过滤语义。
        wheres.append("window_minutes = ?")
        params.append(window["snapshot_bucket_minutes"])
    if start_text is not None or end_text is not None:
        # 时间锚点：发布时间优先，缺失时退化为最新快照时间；无锚点的行不可追溯。
        anchor = "COALESCE(published_at, latest_snapshot_at)"
        wheres.append(f"{anchor} IS NOT NULL")
        if start_text is not None:
            wheres.append(f"{anchor} >= ?")
            params.append(start_text)
        if end_text is not None:
            wheres.append(f"{anchor} <= ?")
            params.append(end_text)
    if tier:
        wheres.append("tier = ?")
        params.append(tier)
    sql = (
        "SELECT * FROM trend_scores WHERE "
        + " AND ".join(wheres)
        + " ORDER BY final_priority IS NULL, final_priority DESC, computed_at DESC LIMIT ?"
    )
    params.append(max(1, limit))
    with connect() as conn:
        rows = conn.execute(sql, tuple(params)).fetchall()
        items = _decorate_candidates(conn, rows)
    if items:
        reason: str | None = None
    else:
        reason = _no_candidate_reason(window)
    if window["business_filter"]:
        denominator_note = (
            "分母 = 业务窗口内发布时间（缺失时取最新快照时间）可追溯的内容数；"
            "没有样本时返回空列表，不补 0、不产生假分数。"
        )
    else:
        denominator_note = (
            "旧调用只给 window_minutes，无法确定业务窗口，本轮未按业务窗口过滤；"
            "没有样本时返回空列表，不补 0、不产生假分数。"
        )
    return {
        "observation_window": window["observation_window"],
        "observation_minutes": window["observation_minutes"],
        "snapshot_bucket_minutes": window["snapshot_bucket_minutes"],
        "window_minutes": window["snapshot_bucket_minutes"],
        "business_window_filtered": window["business_filter"],
        "window_start": start_text,
        "window_end": end_text,
        "now": _iso(now),
        "items": items,
        "reason": reason,
        "denominator_note": denominator_note,
    }


def list_candidates(
    *,
    window_minutes: int = SNAPSHOT_BUCKET_MINUTES,
    observation_window: str | None = None,
    tier: str | None = None,
    limit: int = 50,
    from_ts: Any = None,
    to_ts: Any = None,
) -> list[dict[str, Any]] | dict[str, Any]:
    """列出最近热点候选。

    V2-1-05：
    - 显式传 `observation_window`（24h/72h/7d）时，返回带窗口元信息的报告：
      `{"items": [...], "reason": ..., "observation_window": ..., "window_start": ...}`；
      没有样本时 items 为空且 reason 说明原因，不返回假分数。
    - 只传 `window_minutes` 的旧调用仍返回列表，保持既有服务 / HTTP 契约。
    """
    report = _candidate_report(
        window_minutes=window_minutes,
        observation_window=observation_window,
        tier=tier,
        limit=limit,
        from_ts=from_ts,
        to_ts=to_ts,
    )
    if observation_window is None:
        return report["items"]
    return report


def _decision_for(conn: Any, content_id: str, window_minutes: int, bucket: str) -> dict[str, Any] | None:
    row = conn.execute(
        """
        SELECT decision, decided_by, note, updated_at FROM trend_decisions
        WHERE content_id = ? AND window_minutes = ? AND bucket_start = ?
        """,
        (content_id, window_minutes, bucket),
    ).fetchone()
    if not row:
        return None
    return {
        "decision": row["decision"],
        "label": DECISION_LABELS.get(row["decision"], row["decision"]),
        "decided_by": row["decided_by"],
        "note": row["note"],
        "updated_at": row["updated_at"],
    }


def get_candidate_detail(
    content_id: str,
    *,
    window_minutes: int = SNAPSHOT_BUCKET_MINUTES,
    observation_window: str | None = None,
    snapshot_bucket_minutes: int | None = None,
    from_ts: Any = None,
    to_ts: Any = None,
) -> dict[str, Any]:
    """候选详情：返回全部时间字段，并区分「当前窗口内的评分」与「历史评分」。

    V2-1-05 语义：
    - `score` 只在内容时间锚点（发布时间，缺失时取最新快照时间）落在业务窗口内时
      返回，避免把历史评分当作当前热点；
    - 窗口外的历史评分仍放在 `latest_score`，并给出 `window_reason`，保证可追溯；
    - `snapshot_bucket_minutes` 只决定读哪一组快照，不改变业务窗口判断。
    """
    window = _resolve_time_window(
        window_minutes=window_minutes,
        observation_window=observation_window,
        snapshot_bucket_minutes=snapshot_bucket_minutes,
    )
    bucket = window["snapshot_bucket_minutes"]
    snapshots = collection.list_snapshots(content_id, window_minutes=bucket, limit=50)
    if not snapshots:
        raise ValueError("该内容没有快照数据")
    with connect() as conn:
        row = conn.execute(
            """
            SELECT * FROM trend_scores
            WHERE content_id = ? AND window_minutes = ? AND algorithm_version = ?
              AND observation_window = ?
            ORDER BY bucket_start DESC, computed_at DESC LIMIT 1
            """,
            (content_id, bucket, ALGORITHM_VERSION, window["observation_window"]),
        ).fetchone()
        features = conn.execute(
            """
            SELECT feature_name, feature_version, feature_value_json, evidence_json,
                   missing_reason, computed_at
            FROM note_features WHERE content_id = ? ORDER BY feature_name
            """,
            (content_id,),
        ).fetchall()
        decision = _decision_for(conn, content_id, bucket, snapshots[0]["bucket_start"])
    latest_score = None
    if row:
        latest_score = row_dict(row)
        latest_score["explanation"] = json_load(
            latest_score.pop("explanation_json"), {}
        )
        latest_score["tier_label"] = TIER_LABELS.get(
            latest_score["tier"], latest_score["tier"]
        )
    # 时间锚点逐级退化：评分行里的发布时间 → 最新快照的发布时间 → 最新快照时间
    published_at = (latest_score or {}).get("published_at") or snapshots[0].get(
        "published_at"
    )
    latest_snapshot_at = (
        ((latest_score or {}).get("latest_snapshot_at"))
        or snapshots[0].get("captured_at")
        or snapshots[0].get("bucket_start")
    )
    computed_at = (latest_score or {}).get("computed_at")
    now = _now()
    in_window: bool | None = None
    window_start: datetime | None = None
    window_end: datetime | None = None
    window_reason: str | None = None
    if window["business_filter"]:
        window_start, window_end = _window_bounds(
            now, window["observation_minutes"], from_ts, to_ts
        )
        anchor = published_at or latest_snapshot_at
        in_window = _within_window(anchor, window_start, window_end)
        if not in_window:
            window_reason = (
                f"内容发布时间（缺失时取最新快照时间）{anchor} 不在业务窗口 "
                f"{window['observation_window']}（{_iso(window_start)} ~ "
                f"{_iso(window_end)}）内，不作为当前热点候选"
            )
    if latest_score is None:
        window_reason = window_reason or (
            f"没有业务窗口 {window['observation_window']} 下的评分记录"
        )
    score = latest_score if in_window is not False else None
    return {
        "content_id": content_id,
        "window_minutes": bucket,
        "snapshot_bucket_minutes": bucket,
        "observation_window": window["observation_window"],
        "observation_minutes": window["observation_minutes"],
        "published_at": published_at,
        "latest_snapshot_at": latest_snapshot_at,
        "computed_at": computed_at,
        "in_observation_window": in_window,
        "business_window_filtered": window["business_filter"],
        "window_start": _iso(window_start) if window_start else None,
        "window_end": _iso(window_end) if window_end else None,
        "window_reason": window_reason,
        "snapshots": snapshots,
        "increments": {
            name: collection.content_increment(
                content_id, field=name, window_minutes=bucket
            )
            for name in ("likes", "saves", "comments", "shares")
        },
        "rates": {
            "like_rate": interaction_rate(
                snapshots[0].get("likes"),
                snapshots[0].get("impressions") or snapshots[0].get("views"),
            ),
        },
        "score": score,
        "latest_score": latest_score,
        "features": [
            {
                "feature_name": item["feature_name"],
                "feature_version": item["feature_version"],
                "value": json_load(item["feature_value_json"], None),
                "evidence": json_load(item["evidence_json"], {}),
                "missing_reason": item["missing_reason"],
                "computed_at": item["computed_at"],
            }
            for item in features
        ],
        "rights": snapshots[0].get("rights") or {},
        "decision": decision,
    }


def record_decision(
    content_id: str,
    decision: str,
    *,
    window_minutes: int = SNAPSHOT_BUCKET_MINUTES,
    note: str = "",
    decided_by: str = "human",
) -> dict[str, Any]:
    if decision not in DECISIONS:
        raise ValueError(f"不支持的人工确认动作：{decision}")
    snapshots = collection.list_snapshots(content_id, window_minutes=window_minutes, limit=1)
    if not snapshots:
        raise ValueError("该内容没有快照数据")
    bucket = snapshots[0]["bucket_start"]
    now = utc_now()
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO trend_decisions
            (content_id, window_minutes, bucket_start, decision, decided_by, note,
             created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(content_id, window_minutes, bucket_start) DO UPDATE SET
                decision = excluded.decision,
                decided_by = excluded.decided_by,
                note = excluded.note,
                updated_at = excluded.updated_at
            """,
            (content_id, window_minutes, bucket, decision, decided_by, note, now, now),
        )
    return {
        "content_id": content_id,
        "bucket_start": bucket,
        "decision": decision,
        "label": DECISION_LABELS[decision],
        "updated_at": now,
    }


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
    except Exception:  # noqa: BLE001 - 画像缺失不应阻断选题确认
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


# --- 模板候选（2.3 阶段输出：模板候选人工确认流程）-------------------------

TEMPLATE_STATUSES: tuple[str, ...] = ("candidate", "confirmed", "rejected")


def _template_row(row: Any) -> dict[str, Any]:
    item = row_dict(row)
    item["media_refs"] = json_load(item.pop("media_refs_json", None), [])
    item["evidence"] = json_load(item.pop("evidence_json", None), {})
    return item


def list_template_candidates(status: str = "", limit: int = 50) -> list[dict[str, Any]]:
    """模板候选列表；`confirmed` 才是允许作为产品更新模板的来源。"""
    query = "SELECT * FROM template_candidates"
    params: list[Any] = []
    if status:
        if status not in TEMPLATE_STATUSES:
            raise ValueError(f"不支持的模板状态：{status}")
        query += " WHERE status = ?"
        params.append(status)
    query += " ORDER BY updated_at DESC, id DESC LIMIT ?"
    params.append(max(1, min(int(limit), 200)))
    with connect() as conn:
        rows = conn.execute(query, params).fetchall()
    return [_template_row(row) for row in rows]


def confirm_template_candidate(
    content_id: str,
    *,
    confirmed_by: str,
    window_minutes: int = SNAPSHOT_BUCKET_MINUTES,
    note: str = "",
) -> dict[str, Any]:
    """人工确认「进入模板研究」。

    只有版权明确可商用、且不需要重新创作的素材才允许确认；
    其余只能作为趋势参考，确认动作会被拒绝并说明原因。
    """
    operator = (confirmed_by or "").strip()
    if not operator:
        raise ValueError("必须提供人工确认人，系统不会自动确认模板候选")
    detail = get_candidate_detail(content_id, window_minutes=window_minutes)
    rights = detail.get("rights") or {}
    if not rights:
        raise ValueError("该内容缺少版权信息，不能进入模板候选")
    if not normalize.can_enter_template_library(rights):
        raise ValueError(
            "版权状态不满足模板库要求（需明确可商用且无需重新创作），只能作为趋势参考"
        )
    snapshot = detail["snapshots"][0]
    content = (detail.get("content") or {})
    score = detail.get("score") or {}
    now = utc_now()
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO template_candidates
            (content_id, window_minutes, bucket_start, title, content_type, author_id,
             source_url, rights_status, media_refs_json, evidence_json, status,
             confirmed_by, note, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'confirmed', ?, ?, ?, ?)
            ON CONFLICT(content_id, window_minutes, bucket_start) DO UPDATE SET
                status = 'confirmed',
                confirmed_by = excluded.confirmed_by,
                note = excluded.note,
                updated_at = excluded.updated_at
            """,
            (
                content_id,
                window_minutes,
                snapshot["bucket_start"],
                str(content.get("title") or snapshot.get("title") or "")[:120],
                str(content.get("content_type") or ""),
                str(content.get("author_id") or ""),
                str(content.get("source_url") or snapshot.get("source_url") or ""),
                str(rights.get("status") or rights.get("rights_status") or ""),
                json_dump(content.get("media_refs") or snapshot.get("media_refs") or []),
                json_dump(
                    {
                        "tier": score.get("tier"),
                        "heat_score": score.get("heat_score"),
                        "value_score": score.get("value_score"),
                        "confidence_factor": score.get("confidence_factor"),
                        "algorithm_version": score.get("algorithm_version"),
                        "rights": rights,
                    }
                ),
                operator,
                note,
                now,
                now,
            ),
        )
        row = conn.execute(
            """
            SELECT * FROM template_candidates
            WHERE content_id = ? AND window_minutes = ? AND bucket_start = ?
            """,
            (content_id, window_minutes, snapshot["bucket_start"]),
        ).fetchone()
    record_decision(
        content_id,
        "to_template_research",
        window_minutes=window_minutes,
        note=note or "人工确认进入模板研究",
        decided_by=operator,
    )
    result = _template_row(row)
    result["note_message"] = "模板候选已确认；仅可用于产品更新与再创作参考，不得直接搬运素材"
    return result


def reject_template_candidate(candidate_id: int, *, rejected_by: str, note: str = "") -> dict[str, Any]:
    operator = (rejected_by or "").strip()
    if not operator:
        raise ValueError("必须提供人工操作人")
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM template_candidates WHERE id = ?", (candidate_id,)
        ).fetchone()
        if row is None:
            raise ValueError("模板候选不存在")
        conn.execute(
            """
            UPDATE template_candidates
            SET status = 'rejected', confirmed_by = ?, note = ?, updated_at = ?
            WHERE id = ?
            """,
            (operator, note, utc_now(), candidate_id),
        )
        updated = conn.execute(
            "SELECT * FROM template_candidates WHERE id = ?", (candidate_id,)
        ).fetchone()
    return _template_row(updated)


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


# --- 采集入口 --------------------------------------------------------------


def ingest_notes(
    run_id: str,
    raw_notes: Iterable[dict[str, Any]],
    *,
    source: str = "manual",
    window_minutes: int = SNAPSHOT_BUCKET_MINUTES,
    captured_at: Any = None,
    content_types: Iterable[str] | None = None,
    finish: bool = True,
) -> dict[str, Any]:
    """把一批原始笔记写入原始层与标准层；幂等，重复导入不新增快照。"""
    run = collection.get_run(run_id)
    allowed_types = set(content_types) if content_types else None
    created_snapshots = 0
    raw_saved = 0
    content_ids: list[str] = []
    rejected: list[dict[str, str]] = []
    for raw in raw_notes:
        try:
            standard = normalize.standardize_note(
                raw, source=source, collected_at=captured_at
            )
        except Exception as exc:  # noqa: BLE001 - 单条失败不影响整批
            rejected.append({"reason": str(exc), "keys": ",".join(sorted(raw)[:6])})
            continue
        if allowed_types is not None and standard["content_type"] not in allowed_types:
            rejected.append(
                {
                    "reason": f"content_type_filtered:{standard['content_type']}",
                    "keys": standard["content_id"],
                }
            )
            continue
        collection.save_raw_note(
            run_id=run_id,
            source=source,
            source_id=standard["content_id"],
            payload=raw,
            collected_at=standard["collected_at"],
        )
        raw_saved += 1
        content_ids.append(standard["content_id"])
        if standard.get("author_id"):
            collection.upsert_author(
                author_id=standard["author_id"],
                name=standard.get("author_name") or "",
                source=source,
                observed_at=standard["collected_at"],
            )
        result = collection.save_note_snapshot(
            content_id=standard["content_id"],
            source=source,
            counts=standard["counts"],
            run_id=run_id,
            captured_at=standard["collected_at"],
            window_minutes=window_minutes,
            content_type=standard["content_type"],
            author_id=standard["author_id"],
            published_at=standard["published_at"],
            title=standard["title"],
            # V2-1-04：把正文交给快照层计算复制检测指纹（正文缺失时传 None，
            # 由快照层落 NULL 并记 field_status["body"]="missing"，不补空串）。
            body=standard.get("body"),
            topics=standard["topics"],
            music=standard["music"],
            media_refs=standard["media_refs"],
            rights=standard["rights_status"],
        )
        if result["created"]:
            created_snapshots += 1
    if finish:
        collection.finish_run(
            run_id,
            collection.RUN_COMPLETED,
            collected_count=raw_saved,
            new_count=created_snapshots,
            updated_count=raw_saved - created_snapshots,
        )
    return {
        "run_id": run["id"],
        "raw_saved": raw_saved,
        "new_snapshots": created_snapshots,
        "updated_snapshots": raw_saved - created_snapshots,
        "content_ids": content_ids,
        "rejected": rejected,
    }


def fetch_notes_via_spider(
    keywords: Iterable[str], limit: int
) -> list[dict[str, Any]]:
    """真实采集入口：串行调用 Spider_XHS，单关键词不超过上限。

    没有 Cookie 或依赖缺失时由适配层抛出 RuntimeError，调用方必须停手，
    不允许改用手工数据伪装成真实采集。
    """
    from app.connectors.spider_xhs import spider_xhs

    notes: list[dict[str, Any]] = []
    for keyword in keywords:
        batch = spider_xhs.search(keyword, min(limit, MAX_NOTES_PER_KEYWORD), 0)
        for item in batch:
            item.setdefault("keyword", keyword)
        notes.extend(batch)
    return notes


def run_task(
    run_id: str,
    *,
    fetcher: Callable[[list[str], int], list[dict[str, Any]]] | None = None,
) -> dict[str, Any]:
    """执行每日趋势任务：采集 → 标准化入库 → 打分。"""
    run = collection.get_run(run_id)
    config = run["config"]
    keywords = config.get("keywords") or []
    limit = int(config.get("limit") or MAX_NOTES_PER_KEYWORD)
    bucket = int(config.get("snapshot_bucket_minutes") or SNAPSHOT_BUCKET_MINUTES)
    fetch = fetcher or fetch_notes_via_spider

    collection.set_stage(run_id, "fetch_list")
    try:
        notes = fetch(keywords, limit)
    except RuntimeError as exc:
        collection.record_failure(
            run_id, stage="fetch_list", error_type="login_expired", message=str(exc)
        )
        raise
    except Exception as exc:  # noqa: BLE001 - 采集层未知错误一律停止
        collection.record_failure(
            run_id, stage="fetch_list", error_type="network_transient", message=str(exc)
        )
        raise

    if not notes:
        collection.record_failure(
            run_id,
            stage="fetch_list",
            error_type="empty_result",
            message="采集结果为空，与历史行为不一致时需人工核对",
        )
        return {"run_id": run_id, "status": collection.RUN_PARTIAL, "collected": 0}

    collection.set_stage(run_id, "snapshot")
    ingested = ingest_notes(
        run_id,
        notes,
        source="spider_xhs",
        window_minutes=bucket,
        content_types=config.get("content_types") or None,
        finish=False,
    )
    collection.set_stage(run_id, "persist")
    scored = compute_trend_scores(
        window_minutes=bucket,
        keywords=keywords,
        account_theme=config.get("account_theme") or "",
        content_ids=ingested["content_ids"],
    )
    collection.finish_run(
        run_id,
        collection.RUN_COMPLETED,
        collected_count=ingested["raw_saved"],
        new_count=ingested["new_snapshots"],
        updated_count=ingested["updated_snapshots"],
    )
    return {
        "run_id": run_id,
        "status": collection.RUN_COMPLETED,
        "collected": ingested["raw_saved"],
        "new_snapshots": ingested["new_snapshots"],
        "rejected": ingested["rejected"],
        "scored": scored["scored"],
        "tier_counts": scored["tier_counts"],
    }
