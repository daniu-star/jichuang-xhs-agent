"""热度/价值/置信度评分与分层。"""
from __future__ import annotations

from app.services import collection
from app.services.metrics import parse_timestamp

from app.services.trends_ops.config import ALGORITHM_VERSION, FINAL_WEIGHTS, HEAT_WEIGHTS, SNAPSHOT_BUCKET_MINUTES, TIER_HIGH_VALUE, TIER_HOT_CANDIDATE, TIER_LOW, TIER_OBSERVING, TIER_THRESHOLDS, VALUE_WEIGHTS
from app.services.trends_ops.storage import _persist
from app.services.trends_ops.window import _content_time_anchor, _iso, _latest_snapshot_at, _load_contents, _now, _resolve_time_window, _topic_author_map, _window_bounds, _within_window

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
