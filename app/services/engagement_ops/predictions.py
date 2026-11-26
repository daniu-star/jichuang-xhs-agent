"""engagement 特征/预测 拆分模块（R14 纯搬移）：predictions.py，自 app/services/engagement.py:493-915 原样搬移。"""
from __future__ import annotations

import hashlib
import json
import math
import re
from collections import Counter
from typing import Any, Iterable

from app.db import connect, json_dump, json_load, utc_now

from .features import (
    FEATURE_VERSION,
    MODEL_VERSION,
    METRIC_KEYS,
    METRIC_LABELS,
    FEATURE_LABELS,
    _clamp,
    _mean,
    extract_features,
)

def _feature_map(features: list[dict[str, Any]]) -> dict[str, Any]:
    return {item["feature_name"]: item["value"] for item in features}


def _numeric(value: Any, default: float = 0.0) -> float:
    if value is None:
        return default
    if isinstance(value, bool):
        return 1.0 if value else 0.0
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, (list, dict, tuple, set)):
        return 1.0 if len(value) else 0.0
    return default


def _weighted_score(values: dict[str, Any], weights: dict[str, float], transforms: dict[str, Any] | None = None) -> tuple[float, dict[str, float]]:
    transforms = transforms or {}
    contributions: dict[str, float] = {}
    total_weight = 0.0
    for name, weight in weights.items():
        value = _numeric(values.get(name))
        if name in transforms:
            value = transforms[name](value)
        value = _clamp(value)
        contributions[name] = value * weight
        total_weight += weight
    return _clamp(sum(contributions.values()) / max(total_weight, 0.001)), contributions


def _cohort_percentile(metric: str, score: float, platform: str, content_format: str) -> tuple[float | None, int]:
    column = {
        "save_rate": "save_potential",
        "like_rate": "like_potential",
        "valid_comment_rate": "comment_potential",
        "share_rate": "share_potential",
    }[metric]
    with connect() as conn:
        rows = conn.execute(
            f"""
            SELECT {column} AS score FROM engagement_predictions
            WHERE entity_type = 'signal' AND platform = ? AND content_format = ?
              AND model_version = ? AND {column} IS NOT NULL
            """,
            (platform, content_format, MODEL_VERSION),
        ).fetchall()
    cohort = [float(row["score"]) for row in rows]
    if len(cohort) < 10:
        return None, len(cohort)
    percentile = (sum(value < score for value in cohort) + 0.5 * sum(value == score for value in cohort)) / len(cohort)
    return round(percentile, 3), len(cohort)


def predict(
    features: list[dict[str, Any]],
    platform: str,
    content_format: str,
    stage: str,
) -> dict[str, Any]:
    values = _feature_map(features)
    save_score, save_contrib = _weighted_score(
        values,
        {
            "reusable_asset_presence": 1.2, "procedure_completeness": 1.1,
            "decision_rule_coverage": 0.8, "reference_unit_density": 0.7,
            "retrieval_granularity": 1.0, "shelf_life": 0.7,
            "application_example_coverage": 0.8, "scanability": 0.8,
            "title_body_alignment": 0.7, "evidence_coverage": 0.6,
        },
        {
            "reference_unit_density": lambda x: x / 3,
            "shelf_life": lambda x: x / 4,
        },
    )
    like_score, like_contrib = _weighted_score(
        values,
        {
            "emotional_valence": 0.7, "emotional_arousal": 0.7,
            "self_relevance": 1.0, "identity_resonance": 1.0,
            "comprehension_fluency": 1.0, "reward_resolution_speed": 0.8,
            "problem_promise_specificity": 0.7, "title_body_alignment": 0.7,
        },
        {
            "emotional_valence": lambda x: (x + 1) / 2,
            "emotional_arousal": lambda x: 1 - abs(x - 0.6),
        },
    )
    comment_score, comment_contrib = _weighted_score(
        values,
        {
            "response_scope_clarity": 1.1, "estimated_response_effort": 0.9,
            "answer_space_openness": 0.9, "experience_disclosure_affordance": 0.9,
            "stance_divergence": 0.8, "knowledge_gap_affordance": 0.8,
            "dialogic_commitment": 0.6, "self_relevance": 0.7,
        },
        {
            "estimated_response_effort": lambda x: 1 - abs(x - 0.35) / 0.65,
            "answer_space_openness": lambda x: x / 3,
        },
    )
    share_score, share_contrib = _weighted_score(
        values,
        {
            "recipient_specificity": 1.1, "recipient_benefit_clarity": 1.1,
            "identity_signaling": 0.8, "standalone_interpretability": 0.9,
            "quotability": 0.7, "rhetorical_surprise": 0.8,
            "relationship_utility": 0.9, "evidence_coverage": 0.5,
        },
    )

    risk_values = [
        _numeric(values.get("interaction_incentive")),
        _numeric(values.get("absolute_claim_without_support")),
        _numeric(values.get("outgroup_hostility")),
        _numeric(values.get("toxicity_score")),
        _numeric(values.get("factual_risk_level")),
        _numeric(values.get("policy_risk_tags")),
    ]
    risk_score = _clamp(max(risk_values) * 0.65 + _mean(risk_values) * 0.35)
    quality_score = _clamp(
        _mean(
            [
                _numeric(values.get("title_body_alignment")),
                _numeric(values.get("comprehension_fluency")),
                _numeric(values.get("evidence_coverage")),
                1 - _numeric(values.get("reading_cost")),
            ]
        )
    )

    stages = {"topic": 0.47, "title": 0.53, "draft": 0.64, "final": 0.72, "signal": 0.62}
    measured = [item for item in features if item["value"] is not None]
    confidence = _clamp(
        stages.get(stage, 0.58)
        + min(0.08, len(measured) / max(1, len(features)) * 0.1)
        - (0.08 if content_format in {"image_text", "video"} else 0)
    )

    specs = {
        "save_rate": (save_score, save_contrib, 0.003, 0.058),
        "like_rate": (like_score, like_contrib, 0.010, 0.085),
        "valid_comment_rate": (comment_score, comment_contrib, 0.0005, 0.011),
        "share_rate": (share_score, share_contrib, 0.0005, 0.015),
    }
    predictions: dict[str, Any] = {}
    combined_contributions: dict[str, float] = {}
    for metric, (score, contributions, floor, span) in specs.items():
        expected = floor + span * score
        uncertainty = 0.34 + (1 - confidence) * 0.55
        percentile, cohort_size = _cohort_percentile(metric, score, platform, content_format)
        predictions[metric] = {
            "expected": round(expected, 4),
            "low": round(max(0.0, expected * (1 - uncertainty)), 4),
            "high": round(expected * (1 + uncertainty), 4),
            "potential_score": round(score, 3),
            "cohort_percentile": percentile,
            "cohort_size": cohort_size,
        }
        for name, contribution in contributions.items():
            combined_contributions[name] = max(combined_contributions.get(name, 0.0), contribution)

    dominant = max(METRIC_KEYS, key=lambda key: predictions[key]["potential_score"])
    sorted_positive = sorted(combined_contributions.items(), key=lambda item: item[1], reverse=True)
    top_positive = [
        {
            "feature_name": name,
            "label": FEATURE_LABELS.get(name, name),
            "value": values.get(name),
            "evidence_spans": next((item["evidence_spans"] for item in features if item["feature_name"] == name), []),
        }
        for name, _ in sorted_positive[:3]
    ]
    improvement_candidates = [
        name for name, _ in sorted(combined_contributions.items(), key=lambda item: item[1])
        if name in FEATURE_LABELS
    ]
    top_negative = [
        {"feature_name": name, "label": FEATURE_LABELS[name], "value": values.get(name)}
        for name in improvement_candidates[:2]
    ]
    missing = [
        item["feature_name"] for item in features
        if item["value"] is None and item["feature_name"] in {
            "claim_evidence_alignment", "subject_salience", "edge_density",
            "color_entropy", "text_area_ratio", "cut_rate", "speech_rate",
        }
    ]
    risk_level = "high" if risk_score >= 0.65 else "medium" if risk_score >= 0.35 else "low"
    return {
        "model_version": MODEL_VERSION,
        "feature_version": FEATURE_VERSION,
        "platform": platform,
        "content_format": content_format,
        "stage": stage,
        "estimate_kind": "uncalibrated_rules_baseline",
        "calibration_status": "cold_start_untrained",
        "predictions": predictions,
        "dominant_potential": dominant,
        "dominant_potential_label": METRIC_LABELS[dominant],
        "quality_score": round(quality_score, 3),
        "risk_score": round(risk_score, 3),
        "risk_level": risk_level,
        "prediction_confidence": round(confidence, 3),
        "top_positive_features": top_positive,
        "top_negative_features": top_negative,
        "missing_critical_features": missing,
        "disclaimer": "当前为未校准规则基线，仅用于同队列排序与内容修改比较，不构成实际效果承诺。",
    }


def _profile() -> dict[str, Any]:
    with connect() as conn:
        row = conn.execute("SELECT * FROM profiles WHERE id = 1").fetchone()
    return dict(row) if row else {}


def analyze(payload: dict[str, Any], stage: str = "draft") -> dict[str, Any]:
    platform = str(payload.get("platform") or "xiaohongshu")
    content_format = str(payload.get("content_format") or "image_text")
    features = extract_features(payload, _profile())
    prediction = predict(features, platform, content_format, stage)
    return {"features": features, "prediction": prediction}


def _content_hash(payload: dict[str, Any]) -> str:
    stable = json.dumps(payload, ensure_ascii=False, sort_keys=True, default=str)
    return hashlib.sha256(stable.encode("utf-8")).hexdigest()


def store_analysis(
    entity_type: str,
    entity_id: int,
    payload: dict[str, Any],
    stage: str,
) -> dict[str, Any]:
    result = analyze(payload, stage)
    prediction = result["prediction"]
    content_hash = _content_hash(payload)
    now = utc_now()
    with connect() as conn:
        for item in result["features"]:
            conn.execute(
                """
                INSERT INTO content_feature_values
                (entity_type, entity_id, content_hash, feature_version, feature_name,
                 feature_value_json, confidence, evidence_json, missing_reason,
                 extractor_version, extracted_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(entity_type, entity_id, feature_version, feature_name)
                DO UPDATE SET
                    content_hash = excluded.content_hash,
                    feature_value_json = excluded.feature_value_json,
                    confidence = excluded.confidence,
                    evidence_json = excluded.evidence_json,
                    missing_reason = excluded.missing_reason,
                    extractor_version = excluded.extractor_version,
                    extracted_at = excluded.extracted_at
                """,
                (
                    entity_type, entity_id, content_hash, FEATURE_VERSION,
                    item["feature_name"], json_dump(item["value"]), item["confidence"],
                    json_dump(item["evidence_spans"]), item["missing_reason"],
                    item["extractor_version"], now,
                ),
            )
        p = prediction["predictions"]
        conn.execute(
            """
            INSERT INTO engagement_predictions
            (entity_type, entity_id, content_hash, model_version, feature_version,
             platform, content_format, stage, prediction_json, dominant_potential,
             save_potential, like_potential, comment_potential, share_potential,
             quality_score, risk_score, risk_level, prediction_confidence,
             calibration_status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(entity_type, entity_id, model_version)
            DO UPDATE SET
                content_hash = excluded.content_hash,
                feature_version = excluded.feature_version,
                platform = excluded.platform,
                content_format = excluded.content_format,
                stage = excluded.stage,
                prediction_json = excluded.prediction_json,
                dominant_potential = excluded.dominant_potential,
                save_potential = excluded.save_potential,
                like_potential = excluded.like_potential,
                comment_potential = excluded.comment_potential,
                share_potential = excluded.share_potential,
                quality_score = excluded.quality_score,
                risk_score = excluded.risk_score,
                risk_level = excluded.risk_level,
                prediction_confidence = excluded.prediction_confidence,
                calibration_status = excluded.calibration_status,
                created_at = excluded.created_at
            """,
            (
                entity_type, entity_id, content_hash, MODEL_VERSION, FEATURE_VERSION,
                prediction["platform"], prediction["content_format"], stage,
                json_dump(prediction), prediction["dominant_potential"],
                p["save_rate"]["potential_score"], p["like_rate"]["potential_score"],
                p["valid_comment_rate"]["potential_score"], p["share_rate"]["potential_score"],
                prediction["quality_score"], prediction["risk_score"],
                prediction["risk_level"], prediction["prediction_confidence"],
                prediction["calibration_status"], now,
            ),
        )
    return result


def get_stored_prediction(entity_type: str, entity_id: int) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute(
            """
            SELECT prediction_json FROM engagement_predictions
            WHERE entity_type = ? AND entity_id = ? AND model_version = ?
            """,
            (entity_type, entity_id, MODEL_VERSION),
        ).fetchone()
    return json_load(row["prediction_json"], {}) if row else None


def save_outcome(entity_type: str, entity_id: int, metrics: dict[str, Any]) -> None:
    aliases = {
        "likes": ("likes", "liked", "liked_count"),
        "saves": ("saves", "collected", "collected_count"),
        "comments": ("comments", "comment_count"),
        "shares": ("shares", "shared", "share_count"),
        "impressions": ("impressions", "exposures", "views"),
    }

    def pick(keys: tuple[str, ...]) -> int | None:
        for key in keys:
            value = metrics.get(key)
            if value is None or value == "":
                continue
            try:
                return int(str(value).replace(",", ""))
            except (TypeError, ValueError):
                return None
        return None

    values = {name: pick(keys) for name, keys in aliases.items()}
    if all(value is None for value in values.values()):
        return
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO content_outcomes
            (entity_type, entity_id, likes, saves, comments, shares, impressions,
             observed_at, source)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'crawler')
            ON CONFLICT(entity_type, entity_id)
            DO UPDATE SET
                likes = excluded.likes, saves = excluded.saves,
                comments = excluded.comments, shares = excluded.shares,
                impressions = excluded.impressions, observed_at = excluded.observed_at
            """,
            (
                entity_type, entity_id, values["likes"], values["saves"],
                values["comments"], values["shares"], values["impressions"], utc_now(),
            ),
        )


def analysis_health() -> dict[str, Any]:
    with connect() as conn:
        feature_count = conn.execute(
            "SELECT COUNT(*) AS count FROM content_feature_values WHERE feature_version = ?",
            (FEATURE_VERSION,),
        ).fetchone()["count"]
        prediction_count = conn.execute(
            "SELECT COUNT(*) AS count FROM engagement_predictions WHERE model_version = ?",
            (MODEL_VERSION,),
        ).fetchone()["count"]
    return {
        "ready": True,
        "feature_version": FEATURE_VERSION,
        "model_version": MODEL_VERSION,
        "stored_features": feature_count,
        "stored_predictions": prediction_count,
        "calibration_status": "cold_start_untrained",
    }


def backfill_missing_signals(limit: int = 200) -> int:
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT signals.* FROM signals
            LEFT JOIN engagement_predictions
              ON engagement_predictions.entity_type = 'signal'
             AND engagement_predictions.entity_id = signals.id
             AND engagement_predictions.model_version = ?
            WHERE engagement_predictions.entity_id IS NULL
            ORDER BY signals.id DESC
            LIMIT ?
            """,
            (MODEL_VERSION, max(1, min(1000, limit))),
        ).fetchall()
    completed = 0
    for row in rows:
        item = dict(row)
        raw = json_load(item.get("raw"), {}) or {}
        card = raw.get("note_card") or raw.get("note") or raw
        content_format = (
            "video"
            if str(card.get("type") or card.get("note_type") or "").lower() == "video"
            else "image_text"
        )
        store_analysis(
            "signal",
            int(item["id"]),
            {
                "platform": "xiaohongshu",
                "content_format": content_format,
                "title": item.get("title", ""),
                "body": item.get("content", ""),
            },
            "signal",
        )
        save_outcome("signal", int(item["id"]), json_load(item.get("metrics"), {}) or {})
        completed += 1
    return completed
