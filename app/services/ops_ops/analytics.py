"""app.services.ops_ops.analytics：ops.py 拆分实现（R14 纯搬移）。"""

from __future__ import annotations

from typing import Any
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
from datetime import date, datetime, timedelta, timezone
from app.services.ops_ops.common import (
    _now,
    _ratio,
)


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
