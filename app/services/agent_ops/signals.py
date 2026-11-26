"""app.services.agent_ops.signals：agent.py 拆分实现（R14 纯搬移）。"""

from __future__ import annotations

from typing import Any, Callable
from app.services.engagement import (
    METRIC_KEYS,
    MODEL_VERSION,
    get_stored_prediction,
    save_outcome,
    store_analysis,
)
from app.services.signal_dedupe import collapse_signals
from app.db import connect, json_dump, json_load, row_dict, utc_now


def list_signals(
    limit: int = 20,
    sort_by: str = "latest",
    source: str = "all",
    run_id: str = "",
) -> list[dict[str, Any]]:
    order_map = {
        "latest": "signals.id DESC",
        "save_potential": "prediction_save DESC, signals.id DESC",
        "like_potential": "prediction_like DESC, signals.id DESC",
        "comment_potential": "prediction_comment DESC, signals.id DESC",
        "share_potential": "prediction_share DESC, signals.id DESC",
        "risk_low": "prediction_risk ASC, signals.id DESC",
        "quality": "prediction_quality DESC, signals.id DESC",
    }
    if sort_by not in order_map:
        raise ValueError("不支持的信号排序方式")
    conditions: list[str] = []
    params: list[Any] = [MODEL_VERSION]
    if source != "all":
        conditions.append("signals.source = ?")
        params.append(source)
    if run_id:
        conditions.append("signals.collection_run_id = ?")
        params.append(run_id)
    where = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    params.append(max(1, min(100, limit)))
    with connect() as conn:
        rows = conn.execute(
            f"""
            SELECT signals.*,
                   engagement_predictions.prediction_json,
                   engagement_predictions.save_potential AS prediction_save,
                   engagement_predictions.like_potential AS prediction_like,
                   engagement_predictions.comment_potential AS prediction_comment,
                   engagement_predictions.share_potential AS prediction_share,
                   engagement_predictions.risk_score AS prediction_risk,
                   engagement_predictions.quality_score AS prediction_quality,
                   content_outcomes.impressions AS observed_impressions
            FROM signals
            LEFT JOIN engagement_predictions
              ON engagement_predictions.entity_type = 'signal'
             AND engagement_predictions.entity_id = signals.id
             AND engagement_predictions.model_version = ?
            LEFT JOIN content_outcomes
              ON content_outcomes.entity_type = 'signal'
             AND content_outcomes.entity_id = signals.id
            {where}
            ORDER BY {order_map[sort_by]}
            LIMIT ?
            """,
            tuple(params),
        ).fetchall()
    items = []
    for row in rows:
        item = row_dict(row)
        item["metrics"] = json_load(item["metrics"], {})
        item["matched_by"] = json_load(item.get("matched_by"), [])
        item["media_refs"] = json_load(item.pop("media_refs_json", None), [])
        item["prediction"] = json_load(item.pop("prediction_json", None), None)
        item["data_quality"] = {
            "has_exposure_denominator": item.pop("observed_impressions", None)
            is not None,
            "rate_label_ready": False,
        }
        item["data_quality"]["rate_label_ready"] = item["data_quality"][
            "has_exposure_denominator"
        ]
        for key in (
            "prediction_save",
            "prediction_like",
            "prediction_comment",
            "prediction_share",
            "prediction_risk",
            "prediction_quality",
        ):
            item.pop(key, None)
        item.pop("raw", None)
        items.append(item)
    return collapse_signals(items)


def save_signals(
    signals: list[dict[str, Any]], *, run_id: str | None = None
) -> int:
    saved = 0
    analysis_queue: list[tuple[int, dict[str, Any]]] = []
    with connect() as conn:
        for item in signals:
            source = item.get("source", "manual")
            source_id = item.get("source_id") or None
            existing = None
            if source_id:
                existing = conn.execute(
                    "SELECT id FROM signals WHERE source = ? AND source_id = ?",
                    (source, source_id),
                ).fetchone()
            values = (
                item.get("keyword", ""),
                item.get("title", ""),
                item.get("content", ""),
                item.get("author", ""),
                item.get("url", ""),
                json_dump(item.get("metrics", {})),
                json_dump(item.get("raw", item)),
                utc_now(),
                json_dump(item.get("matched_by", [])),
                json_dump(item.get("media_refs", [])),
            )
            if existing:
                signal_id = int(existing["id"])
                conn.execute(
                    """
                    UPDATE signals SET keyword = ?, title = ?, content = ?,
                        author = ?, url = ?, metrics = ?, raw = ?, collected_at = ?,
                        matched_by = ?, media_refs_json = ?,
                        collection_run_id = COALESCE(?, collection_run_id)
                    WHERE id = ?
                    """,
                    (*values, run_id, signal_id),
                )
            else:
                cursor = conn.execute(
                    """
                    INSERT INTO signals
                    (source, source_id, keyword, title, content, author, url,
                     metrics, raw, collected_at, matched_by, media_refs_json,
                     collection_run_id)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (source, source_id, *values, run_id),
                )
                signal_id = int(cursor.lastrowid)
                saved += 1
            analysis_queue.append((signal_id, item))
    for signal_id, item in analysis_queue:
        payload = {
            "platform": item.get("platform", "xiaohongshu"),
            "content_format": item.get("content_format", "image_text"),
            "title": item.get("title", ""),
            "body": item.get("content", ""),
        }
        store_analysis("signal", signal_id, payload, "signal")
        save_outcome("signal", signal_id, item.get("metrics", {}))
    return saved
