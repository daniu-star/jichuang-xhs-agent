"""评分落库、候选查询与决策记录。"""
from __future__ import annotations

from app.db import connect
from app.db import json_dump
from app.db import json_load
from app.db import row_dict
from app.db import utc_now
from app.services import collection
from app.services.metrics import COUNT_FIELDS
from app.services.metrics import interaction_rate
from app.services.metrics import parse_timestamp

from app.services.trends_ops.config import ALGORITHM_VERSION, DECISIONS, DECISION_LABELS, SNAPSHOT_BUCKET_MINUTES, TIER_LABELS
from app.services.trends_ops.window import _iso, _now, _resolve_time_window, _window_bounds, _within_window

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
