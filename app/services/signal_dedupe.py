"""内容级去重：同一作者、近似标题的多条搜索结果只保留一条代表。

平台搜索会为同一篇笔记返回不同 note_id（转发/切片/重复索引），仅按
``source_id`` 去重不够。这里用保守规则合并完全重复和高度相似的同作者内容，
同时累加命中来源与互动数，供采集流和选题生成共用。
"""
from __future__ import annotations

import json
import re
import unicodedata
from difflib import SequenceMatcher
from typing import Any

TITLE_SIMILARITY = 0.90
BODY_SIMILARITY = 0.85
MIN_FUZZY_TITLE_LENGTH = 4
METRIC_KEYS = ("liked", "collected", "comments", "shares")


def _normalise(text: Any) -> str:
    value = unicodedata.normalize("NFKC", str(text or "")).lower()
    return re.sub(r"[^\w\u4e00-\u9fff]+", "", value)


def _similar(left: str, right: str, threshold: float) -> bool:
    if not left or not right:
        return False
    if left == right:
        return True
    if min(len(left), len(right)) < MIN_FUZZY_TITLE_LENGTH:
        return False
    return SequenceMatcher(None, left, right).ratio() >= threshold


def _as_list(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(item) for item in value if item]
    if isinstance(value, str) and value.strip().startswith("["):
        try:
            parsed = json.loads(value)
        except ValueError:
            return [value] if value else []
        return [str(item) for item in parsed if item] if isinstance(parsed, list) else []
    return [str(value)] if value else []


def _metric_int(value: Any) -> int | None:
    if value is None or value == "":
        return None
    text = str(value).strip().replace(",", "")
    multiplier = 1
    if text.endswith("万"):
        multiplier = 10000
        text = text[:-1]
    try:
        return int(float(text) * multiplier)
    except ValueError:
        return None


def _is_duplicate(left: dict[str, Any], right: dict[str, Any]) -> bool:
    left_author = _normalise(left.get("author"))
    right_author = _normalise(right.get("author"))
    if not left_author or left_author != right_author:
        return False
    left_title = _normalise(left.get("title"))
    right_title = _normalise(right.get("title"))
    left_body = _normalise(left.get("content"))
    right_body = _normalise(right.get("content"))
    body_compatible = (
        not left_body
        or not right_body
        or _similar(left_body, right_body, BODY_SIMILARITY)
    )
    if left_title and right_title:
        if left_title == right_title:
            return body_compatible
        return body_compatible and _similar(
            left_title, right_title, TITLE_SIMILARITY
        )
    if left_body and right_body:
        return _similar(left_body, right_body, TITLE_SIMILARITY)
    return False


def _merge_metrics(target: dict[str, Any], source: dict[str, Any]) -> None:
    target_metrics = target.setdefault("metrics", {})
    source_metrics = source.get("metrics") or {}
    for key in METRIC_KEYS:
        current = target_metrics.get(key)
        incoming = source_metrics.get(key)
        current_number = _metric_int(current)
        incoming_number = _metric_int(incoming)
        if incoming_number is not None and (
            current_number is None or incoming_number > current_number
        ):
            target_metrics[key] = incoming
        elif current in (None, "") and incoming not in (None, ""):
            target_metrics[key] = incoming


def _merge(target: dict[str, Any], source: dict[str, Any]) -> None:
    target["duplicate_count"] = int(target.get("duplicate_count") or 1) + int(
        source.get("duplicate_count") or 1
    )
    matched = _as_list(target.get("matched_by"))
    for item in _as_list(source.get("matched_by")):
        if item not in matched:
            matched.append(item)
    target["matched_by"] = matched
    _merge_metrics(target, source)
    for key in ("title", "content", "author", "url", "author_id", "published_at"):
        if not target.get(key) and source.get(key):
            target[key] = source[key]
    duplicate_ids = list(target.get("duplicate_ids") or [])
    source_id = source.get("source_id") or source.get("id")
    if source_id and source_id not in duplicate_ids:
        duplicate_ids.append(source_id)
    target["duplicate_ids"] = duplicate_ids


def collapse_signals(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """按作者+标题/正文合并重复内容，保留首次出现的代表。"""
    collapsed: list[dict[str, Any]] = []
    for raw in items:
        item = dict(raw)
        item["matched_by"] = _as_list(item.get("matched_by"))
        item["metrics"] = dict(item.get("metrics") or {})
        item["duplicate_count"] = int(item.get("duplicate_count") or 1)
        for representative in collapsed:
            if _is_duplicate(representative, item):
                _merge(representative, item)
                break
        else:
            collapsed.append(item)
    return collapsed
