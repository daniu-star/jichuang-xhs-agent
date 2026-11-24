"""账号小结：可解释统计特征（互动占比、选题分布、发布时间等）。"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Iterable

from app.db import connect, json_load, row_dict, utc_now
from app.services.metrics import parse_timestamp
from app.services.accounts_ops.config import CONTENT_FUNCTION_RULES, OPENING_RULES, PROFILE_VERSION, WatchTargetError
from app.services.accounts_ops.targets import _author_keys, get_watch_target

# --- 3-03 特征总结 ---------------------------------------------------------


def _account_notes(
    account_id: str, days: int, target: dict[str, Any] | None = None
) -> list[dict[str, Any]]:
    """取最近 days 天内采集到的该账号内容，每个 content_id 只取最新快照。

    读取时同时兼容「历史按内部账号键写入」与「按平台用户 ID 写入」两种归属，
    否则账号解析出平台 ID 之后会读不到升级前的历史快照。
    """
    cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
    keys = _author_keys(target or get_watch_target(account_id))
    placeholders = ",".join("?" for _ in keys) or "''"
    with connect() as conn:
        rows = conn.execute(
            f"""
            SELECT s.* FROM note_snapshots s
            JOIN (
                SELECT content_id, MAX(bucket_start) AS latest
                FROM note_snapshots WHERE author_id IN ({placeholders})
                GROUP BY content_id
            ) m ON m.content_id = s.content_id AND m.latest = s.bucket_start
            WHERE s.author_id IN ({placeholders}) AND s.captured_at >= ?
            ORDER BY s.published_at IS NULL, s.published_at DESC
            """,
            tuple(keys) + tuple(keys) + (cutoff,),
        ).fetchall()
    items = []
    for row in rows:
        item = row_dict(row)
        item["topics"] = json_load(item.pop("topics_json"), [])
        item["music"] = json_load(item.pop("music_json"), None)
        item["field_status"] = json_load(item.pop("field_status_json"), {})
        items.append(item)
    return items

def _share(count: int, total: int) -> float | None:
    if total <= 0:
        return None
    return round(count / total, 4)

def _classify(text: str, rules: Iterable[tuple[str, tuple[str, ...]]]) -> str:
    for label, tokens in rules:
        if any(token in text for token in tokens):
            return label
    return "其他"

def _title_structure(title: str) -> dict[str, Any]:
    return {
        "length": len(title),
        "opening": _classify(title[:10], OPENING_RULES),
        "has_number": any(char.isdigit() for char in title),
        "question": any(char in title for char in ("?", "？")),
    }

def _interaction_mix(notes: list[dict[str, Any]]) -> dict[str, Any]:
    totals = {name: 0 for name in ("likes", "saves", "comments", "shares")}
    present = {name: 0 for name in totals}
    for note in notes:
        for name in totals:
            value = note.get(name)
            if value is not None:
                totals[name] += value
                present[name] += 1
    grand = sum(totals.values())
    shares = {
        name: (round(value / grand, 4) if grand > 0 else None)
        for name, value in totals.items()
    }
    strongest = None
    known = {name: value for name, value in shares.items() if value is not None}
    if known:
        strongest = max(known, key=known.get)
    return {
        "totals": totals,
        "fields_present": present,
        "share_of_interactions": shares,
        "strongest_dimension": strongest,
        "denominator": grand,
        "note": "分母是已知的互动总量，因此命名为「占比」，不是互动率",
    }

def _total_interactions(note: dict[str, Any]) -> int:
    return sum(
        note.get(name) or 0 for name in ("likes", "saves", "comments", "shares")
    )

def _topic_distribution(notes: list[dict[str, Any]], top: int = 10) -> dict[str, Any]:
    counts: dict[str, int] = {}
    notes_with_topics = 0
    for note in notes:
        topics = note.get("topics") or []
        if topics:
            notes_with_topics += 1
        for topic in topics:
            counts[topic] = counts.get(topic, 0) + 1
    ranked = sorted(counts.items(), key=lambda kv: -kv[1])[:top]
    return {
        "sample_size": notes_with_topics,
        "items": [
            {"topic": topic, "count": count, "share": _share(count, notes_with_topics)}
            for topic, count in ranked
        ],
        "missing_reason": None if notes_with_topics else "所有内容都没有话题标签",
    }

def _tag_cooccurrence(notes: list[dict[str, Any]], top: int = 5) -> dict[str, Any]:
    pairs: dict[tuple[str, str], int] = {}
    for note in notes:
        topics = sorted(set(note.get("topics") or []))
        for index, first in enumerate(topics):
            for second in topics[index + 1 :]:
                pairs[(first, second)] = pairs.get((first, second), 0) + 1
    ranked = sorted(pairs.items(), key=lambda kv: -kv[1])[:top]
    return {
        "sample_size": sum(1 for note in notes if len(note.get("topics") or []) >= 2),
        "items": [
            {"pair": [first, second], "count": count} for (first, second), count in ranked
        ],
    }

def _publish_hours(notes: list[dict[str, Any]]) -> dict[str, Any]:
    hours: dict[int, int] = {}
    known = 0
    for note in notes:
        published = note.get("published_at")
        if not published:
            continue
        hours[parse_timestamp(published).hour] = (
            hours.get(parse_timestamp(published).hour, 0) + 1
        )
        known += 1
    ranked = sorted(hours.items(), key=lambda kv: -kv[1])
    return {
        "sample_size": known,
        "histogram": {str(hour): hours[hour] for hour in sorted(hours)},
        "top_hours": [hour for hour, _ in ranked[:3]],
        "missing_reason": None if known else "全部内容缺少发布时间",
    }

def _type_ratio(notes: list[dict[str, Any]]) -> dict[str, Any]:
    counts = {"image": 0, "video": 0, "unknown": 0}
    for note in notes:
        key = note.get("content_type") or "unknown"
        counts[key if key in counts else "unknown"] += 1
    total = len(notes)
    return {
        "counts": counts,
        "image_share": _share(counts["image"], total),
        "video_share": _share(counts["video"], total),
        "unknown_share": _share(counts["unknown"], total),
    }

def _top_performers(notes: list[dict[str, Any]]) -> dict[str, Any]:
    scored = [note for note in notes if note.get("likes") is not None]
    if len(scored) < 5:
        return {
            "sample_size": len(scored),
            "available": False,
            "reason": "有效样本少于 5 条，不做高表现特征归纳",
            "items": [],
        }
    ranked = sorted(scored, key=_total_interactions, reverse=True)
    cut = max(1, len(ranked) // 4)
    top = ranked[:cut]
    topics: dict[str, int] = {}
    types: dict[str, int] = {}
    lengths: list[int] = []
    hours: list[int] = []
    for note in top:
        for topic in note.get("topics") or []:
            topics[topic] = topics.get(topic, 0) + 1
        types[note.get("content_type") or "unknown"] = (
            types.get(note.get("content_type") or "unknown", 0) + 1
        )
        if note.get("title"):
            lengths.append(len(note["title"]))
        if note.get("published_at"):
            hours.append(parse_timestamp(note["published_at"]).hour)
    return {
        "sample_size": len(top),
        "available": True,
        "common_topics": [
            {"topic": topic, "count": count}
            for topic, count in sorted(topics.items(), key=lambda kv: -kv[1])[:3]
        ],
        "common_types": types,
        "avg_title_length": round(sum(lengths) / len(lengths), 1) if lengths else None,
        "common_hours": hours[:5],
        "note": "只描述高表现内容的共同特征，不构成成功公式",
    }

def _window_change(account_id: str, notes_30: list[dict[str, Any]]) -> dict[str, Any]:
    """近 7 天与近 30 天的计数变化，全部用计数，不用率。"""
    now = datetime.now(timezone.utc)
    cutoff_7 = now - timedelta(days=7)
    recent = [
        note
        for note in notes_30
        if note.get("captured_at") and parse_timestamp(note["captured_at"]) >= cutoff_7
    ]
    def average_total(items: list[dict[str, Any]]) -> float | None:
        values = [_total_interactions(note) for note in items if note.get("likes") is not None]
        if not values:
            return None
        return round(sum(values) / len(values), 2)

    return {
        "last_7_days": {
            "note_count": len(recent),
            "avg_interactions_per_note": average_total(recent),
        },
        "last_30_days": {
            "note_count": len(notes_30),
            "avg_interactions_per_note": average_total(notes_30),
        },
        "note": "用计数与均值描述变化；样本少于 5 条时不宜解读趋势",
    }

def account_summary(account_id: str, days: int = 30) -> dict[str, Any]:
    target = get_watch_target(account_id)
    if not target["analysis_allowed"]:
        raise WatchTargetError("该账号未开启分析权限")
    if days not in (7, 30):
        raise WatchTargetError("统计窗口只支持 7 天或 30 天")
    notes = _account_notes(account_id, days, target=target)
    missing_fields: list[str] = []
    if not notes:
        missing_fields.append("content_snapshots")
    elif not any(note.get("published_at") for note in notes):
        missing_fields.append("published_at")
    if notes and not any(note.get("topics") for note in notes):
        missing_fields.append("topics")
    if notes and not any(note.get("impressions") or note.get("views") for note in notes):
        missing_fields.append("impressions_or_views")

    titles = [note["title"] for note in notes if note.get("title")]
    structures = [_title_structure(title) for title in titles]
    lengths = [item["length"] for item in structures]
    openings: dict[str, int] = {}
    for item in structures:
        openings[item["opening"]] = openings.get(item["opening"], 0) + 1
    functions: dict[str, int] = {}
    for title in titles:
        label = _classify(title, CONTENT_FUNCTION_RULES)
        functions[label] = functions.get(label, 0) + 1

    span_days = days
    return {
        "account_id": account_id,
        "display_name": target["display_name"],
        "industry": target["industry"],
        "identity": target["identity"],
        "profile_version": PROFILE_VERSION,
        "window": {
            "days": days,
            "from": (datetime.now(timezone.utc) - timedelta(days=days)).isoformat(),
            "to": utc_now(),
            "basis": "按采集时间(captured_at)筛选的账号内容快照",
        },
        "sample_size": len(notes),
        "data_quality": {
            "last_success_at": target.get("last_success_at"),
            "last_error_at": target.get("last_error_at"),
            "last_error": target.get("last_error"),
            "missing_fields": missing_fields,
            "freshness": target["freshness"],
        },
        "topic_distribution": _topic_distribution(notes),
        "tag_cooccurrence": _tag_cooccurrence(notes),
        "title_profile": {
            "sample_size": len(titles),
            "avg_length": round(sum(lengths) / len(lengths), 2) if lengths else None,
            "min_length": min(lengths) if lengths else None,
            "max_length": max(lengths) if lengths else None,
            "opening_distribution": openings,
            "question_share": _share(sum(1 for item in structures if item["question"]), len(structures)),
            "number_share": _share(sum(1 for item in structures if item["has_number"]), len(structures)),
        },
        "content_functions": {
            "sample_size": len(titles),
            "distribution": functions,
            "method": "标题关键词规则匹配，属于可解释近似，不是内容主题定论",
        },
        "publish_hours": _publish_hours(notes),
        "publish_frequency": {
            "note_count": len(notes),
            "span_days": span_days,
            "notes_per_day": round(len(notes) / span_days, 3) if span_days else None,
            "note": "按采集窗口推算的频率，不代表平台后台的真实发布总数",
        },
        "type_ratio": _type_ratio(notes),
        "interaction_mix": _interaction_mix(notes),
        "top_performers": _top_performers(notes),
        "change": _window_change(account_id, notes),
        "limitations": [
            "统计只覆盖已采集到的内容，缺失内容不会被估算补齐",
            "无曝光/播放分母时不输出互动率",
            "互动占比的分母是已知互动总量",
            "观察结论不是该账号的固定成功公式，不能直接照搬",
        ],
    }
