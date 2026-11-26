"""平台原始 payload → 标准内容记录。

规则（任务书 2-02 / 2-05）：
- 视频与音乐字段不可稳定获取时必须为 None，不允许用标题猜测填充；
- 每个字段都要给出 present / missing / invalid 状态；
- 热点内容默认只能作为趋势与结构参考，不自动进入商用模板库。
"""
from __future__ import annotations

import hashlib
import re
import unicodedata
from typing import Any, Iterable

from app.db import utc_now
from app.services.metrics import (
    FIELD_INVALID,
    FIELD_MISSING,
    FIELD_PRESENT,
    count_or_none,
    normalize_timestamp,
)

CONTENT_TYPES: tuple[str, ...] = ("image", "video", "unknown")

_COUNT_UNITS = {
    "万": 10_000,
    "w": 10_000,
    "W": 10_000,
    "亿": 100_000_000,
    "k": 1_000,
    "K": 1_000,
}

_COUNT_PATTERN = re.compile(r"^(\d+(?:\.\d+)?)\s*([万wW亿kK])$")

DEFAULT_RIGHTS_RULE = "热点内容默认只能作为趋势与结构参考，不自动进入商用模板库"


def parse_count_text(value: Any) -> int | None:
    """解析平台计数：支持 1234 / 1,234 / 1.2万 / 3.4亿 / 5k / 10w+。

    无法确定时返回 None；这里不做任何默认值填充。
    """
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return count_or_none(value)
    text = str(value).strip().replace(",", "").replace("+", "").replace(" ", "")
    if not text:
        return None
    if text.isdigit():
        return int(text)
    match = _COUNT_PATTERN.match(text)
    if not match:
        return None
    number = float(match.group(1))
    unit = _COUNT_UNITS.get(match.group(2))
    if unit is None:
        return None
    return int(round(number * unit))


def _first(payload: dict[str, Any], *keys: str) -> Any:
    for key in keys:
        if key in payload and payload[key] is not None:
            return payload[key]
    return None


def _detect_content_type(payload: dict[str, Any]) -> str:
    raw = str(_first(payload, "content_type", "type", "note_type") or "").lower()
    if raw in {"video", "视频"}:
        return "video"
    if raw in {"image", "image_text", "normal", "图文"}:
        return "image"
    return "unknown"


def _extract_topics(payload: dict[str, Any]) -> list[str]:
    raw = _first(payload, "topics", "tag_list", "tags", "hashtags")
    topics: list[str] = []
    if isinstance(raw, list):
        for item in raw:
            if isinstance(item, str):
                name = item.strip()
            elif isinstance(item, dict):
                name = str(_first(item, "name", "title", "tag_name") or "").strip()
            else:
                name = ""
            name = name.lstrip("#").strip()
            if name and name not in topics:
                topics.append(name)
    elif isinstance(raw, str):
        for name in re.split(r"[,，#\s]+", raw):
            if name and name not in topics:
                topics.append(name)
    return topics


def _extract_music(payload: dict[str, Any]) -> dict[str, Any] | None:
    """音乐线索：只有平台确实返回时才记录，否则为 None（不得由标题推断）。"""
    raw = _first(payload, "music", "music_info", "audio")
    if isinstance(raw, dict):
        music_id = _first(raw, "id", "music_id")
        music_name = _first(raw, "name", "music_name", "title")
        if music_id is None and music_name is None:
            return None
        return {
            "music_id": str(music_id) if music_id is not None else None,
            "music_name": str(music_name) if music_name is not None else None,
            "source": "platform",
        }
    if isinstance(raw, str) and raw.strip():
        return {"music_id": None, "music_name": raw.strip(), "source": "platform"}
    return None


def _extract_media_refs(payload: dict[str, Any]) -> list[str]:
    refs: list[str] = []
    raw = _first(payload, "media_refs", "images", "image_list", "video_url", "cover")
    if isinstance(raw, str) and raw.strip():
        refs.append(raw.strip())
    elif isinstance(raw, list):
        for item in raw:
            if isinstance(item, str) and item.strip():
                refs.append(item.strip())
            elif isinstance(item, dict):
                url = _first(item, "url", "origin_url", "src")
                if isinstance(url, str) and url.strip():
                    refs.append(url.strip())
    return refs


def build_rights_record(
    *,
    source: str,
    source_url: str,
    collected_at: str,
    content_type: str,
    is_original_material: bool = False,
    commercial_use_confirmed: bool = False,
) -> dict[str, Any]:
    """素材与版权闸门：默认不可商用、不可下载、需重新创作。"""
    risk_flags: list[str] = []
    if not commercial_use_confirmed:
        risk_flags.append("商用授权未确认")
    if content_type == "video":
        risk_flags.append("视频二次分发风险")
    if not is_original_material:
        risk_flags.append("非公司原始素材")

    return {
        "platform": "xiaohongshu" if source == "spider_xhs" else source,
        "source_url": source_url,
        "collected_at": collected_at,
        "content_type": content_type,
        "is_original_material": bool(is_original_material),
        "commercial_use_confirmed": bool(commercial_use_confirmed),
        "trend_reference_only": not bool(commercial_use_confirmed),
        "download_allowed": False,
        "requires_recreation": not bool(is_original_material),
        "risk_flags": risk_flags,
        "default_rule": DEFAULT_RIGHTS_RULE,
    }


def can_enter_template_library(rights: dict[str, Any]) -> bool:
    """只有明确确认商用授权、且不需要重新创作时才允许进入模板库。"""
    return bool(rights.get("commercial_use_confirmed")) and not bool(
        rights.get("requires_recreation", True)
    )


def standardize_note(
    payload: dict[str, Any],
    *,
    source: str = "manual",
    collected_at: Any = None,
    fallback_source_url: str = "",
) -> dict[str, Any]:
    """把平台原始 payload 变成标准记录；缺失字段一律为 None。"""
    moment = normalize_timestamp(
        collected_at or _first(payload, "collected_at") or utc_now(),
        "collected_at",
    )
    content_id = _first(payload, "content_id", "note_id", "id")
    content_id = str(content_id).strip() if content_id is not None else ""
    if not content_id:
        raise ValueError("原始内容缺少 content_id / note_id")

    author_id = _first(payload, "author_id")
    if author_id is None:
        author = _first(payload, "author", "user")
        if isinstance(author, dict):
            author_id = _first(author, "id", "user_id")
        elif isinstance(author, str):
            author_id = author
    author_name = ""
    author = _first(payload, "author", "user")
    if isinstance(author, dict):
        author_name = str(_first(author, "name", "nickname") or "")
    elif isinstance(author, str):
        author_name = author

    published_raw = _first(payload, "published_at", "publish_time", "time", "create_time")
    published_at = None
    if published_raw is not None:
        try:
            published_at = normalize_timestamp(published_raw, "published_at")
        except ValueError:  # noqa: BLE001 - 时间不可解析时按缺失处理，不猜
            published_at = None

    counts = {
        "likes": parse_count_text(_first(payload, "likes", "liked_count", "likedCount")),
        "saves": parse_count_text(_first(payload, "saves", "collected_count", "collectedCount")),
        "comments": parse_count_text(_first(payload, "comments", "comment_count", "commentCount")),
        "shares": parse_count_text(
            _first(payload, "shares", "share_count", "shared_count", "shareCount")
        ),
        "impressions": parse_count_text(_first(payload, "impressions", "impression_count")),
        "views": parse_count_text(_first(payload, "views", "view_count", "play_count")),
    }

    content_type = _detect_content_type(payload)
    topics = _extract_topics(payload)
    music = _extract_music(payload)
    media_refs = _extract_media_refs(payload)
    source_url = str(
        _first(payload, "source_url", "url", "note_url") or fallback_source_url or ""
    )

    title = _first(payload, "title", "display_title")
    body = _first(payload, "body", "desc", "content")

    field_status: dict[str, str] = {}
    for name, raw in (
        ("content_id", content_id),
        ("title", title),
        ("body", body),
        ("author_id", author_id),
        ("published_at", published_at),
        ("topics", topics),
        ("music", music),
        ("media_refs", media_refs),
        ("source_url", source_url),
        ("content_type", None if content_type == "unknown" else content_type),
    ):
        if raw is None or (isinstance(raw, (str, list)) and len(raw) == 0):
            field_status[name] = FIELD_MISSING
        else:
            field_status[name] = FIELD_PRESENT
    for name, raw in counts.items():
        if raw is None:
            raw_payload = _first(payload, name)
            field_status[name] = (
                FIELD_MISSING
                if raw_payload is None or str(raw_payload).strip() == ""
                else FIELD_INVALID
            )
        else:
            field_status[name] = FIELD_PRESENT

    rights = build_rights_record(
        source=source,
        source_url=source_url,
        collected_at=moment,
        content_type=content_type,
        is_original_material=bool(payload.get("is_original_material")),
        commercial_use_confirmed=bool(payload.get("commercial_use_confirmed")),
    )

    return {
        "content_id": content_id,
        "content_type": content_type,
        "title": str(title) if title is not None else None,
        "body": str(body) if body is not None else None,
        "author_id": str(author_id) if author_id is not None else None,
        "author_name": author_name,
        "published_at": published_at,
        "topics": topics,
        "music": music,
        "media_refs": media_refs,
        "counts": counts,
        "source_url": source_url,
        "collected_at": moment,
        "field_status": field_status,
        "rights_status": rights,
        "source": source,
    }


# --- 复制检测：规范化与指纹（阶段 1-04）------------------------------------
#
# 设计原则：
# 1) 纯函数、无 IO，采集侧与发布闸门侧复用同一套口径；
# 2) 只保存「最小必要指纹 + 摘要片段」，不扩散全文（任务书 5.1）；
# 3) 缺失的正文不会被补成空串——空串会让「没有正文」看起来像「正文相同」。
COPY_GUARD_VERSION = "copy-guard-v1.0"

# 正文摘要片段默认长度：覆盖长句/段落相似度所需上下文，又不至于扩散全文。
COPY_EXCERPT_LIMIT = 600

# 分片长度（12 个字符）：中文正文里连续 12 字以上重合通常意味着搬运；
# 正常同主题原创一般只有零散 6—10 字的通用表达，不会形成整段重合。
COPY_SHINGLE_SIZE = 12

# 句末与分段边界：摘要只在句子结束处截断，不切半个句子。
_SENTENCE_END = re.compile(r"[。！？!?…；;\n]")

# 零宽字符：平台正文里常见，不去掉会导致「同文不同哈希」。
_ZERO_WIDTH = re.compile("[\u200b-\u200f\u2060\ufeff]")

# emoji 与装饰符：表情/符号/变体选择符不承载文字语义，去除后保留语义。
_EMOJI = re.compile(
    "["
    "\U0001F000-\U0001FAFF"  # 表情、食物、交通、旗帜等 emoji 区段
    "\U00002600-\U000027BF"  # 杂项符号与装饰符（✅❌⭐ 等）
    "\U00002B00-\U00002BFF"  # 星形与箭头类装饰
    "\ufe0f\u200d"  # 变体选择符、零宽连接符
    "]"
)

# 列表行标记：数字序号、「一、」、短横线、圆点、带圈数字等。
_LIST_MARKER = re.compile(
    r"^\s*(?:\d+[.、)）]|[-*•·]|[①-⑳]|[一二三四五六七八九十]+[、.])"
)


def normalize_text(text: str | None) -> str:
    """复制检测用的规范化文本：全半角统一、去零宽/emoji、去所有空白。

    只做不改变语义的处理：不做同义词替换、不删标点，避免把「改写规避」
    引入比对口径。返回小写化结果，便于英文标签/标题比对。
    """
    if text is None:
        return ""
    normalized = unicodedata.normalize("NFKC", str(text))
    normalized = _ZERO_WIDTH.sub("", normalized)
    normalized = _EMOJI.sub("", normalized)
    normalized = re.sub(r"\s+", "", normalized)
    return normalized.casefold()


def text_sha256(text: str | None) -> str:
    """规范化文本的 SHA-256；空文本返回空串，表示「没有可用指纹」。"""
    normalized = normalize_text(text)
    if not normalized:
        return ""
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def make_excerpt(text: str | None, limit: int = COPY_EXCERPT_LIMIT) -> str:
    """取正文摘要片段：超长时在句末截断，不切半个字符、不切半个句子。

    摘要保留原始字符（不做规范化），保证命中证据可审计；比对时再由
    shingles() 规范化。先截断再比对两侧，长文搬运才不会被长度差稀释。
    """
    if text is None:
        return ""
    raw = str(text).strip()
    if limit <= 0:
        return ""
    if len(raw) <= limit:
        return raw
    window = raw[:limit]
    cut = 0
    for match in _SENTENCE_END.finditer(window):
        cut = match.end()
    return window[:cut] if cut else window


def tag_signature(tags: Iterable[str] | None) -> str:
    """标签签名：规范化、去重、排序后用 `|` 连接；无标签返回空串。

    排序保证同一标签集合在任何顺序下都得到同一签名，可直接做集合比较。
    """
    cleaned: list[str] = []
    for tag in tags or ():
        name = normalize_text(str(tag)).lstrip("#")
        if name and name not in cleaned:
            cleaned.append(name)
    return "|".join(sorted(cleaned))


def structure_signature(text: str | None) -> str:
    """结构签名：段落数、句子数、列表标记数、含 emoji 段落数。

    例：`v1:p3:s6:l0:e0`。只记录可解释的结构量，不记录原文，用于
    「结构高度重合但内容不同」的提示（闸门里只 warn，不阻断）。
    同一文本任意次调用结果一致，便于审计与回归比对。
    """
    if text is None:
        return ""
    raw = str(text).strip()
    if not raw:
        return ""
    paragraphs = [line for line in re.split(r"\n\s*\n|\n", raw) if line.strip()]
    sentences = [item for item in re.split(r"[。！？!?…；;\n]+", raw) if item.strip()]
    list_markers = sum(1 for line in raw.splitlines() if _LIST_MARKER.match(line))
    emoji_paragraphs = sum(1 for item in paragraphs if _EMOJI.search(item))
    return f"v1:p{len(paragraphs)}:s{len(sentences)}:l{list_markers}:e{emoji_paragraphs}"


def shingles(text: str | None, size: int = COPY_SHINGLE_SIZE) -> set[str]:
    """字符 n-gram 分片集合，用于长句/段落高相似的 Jaccard 比对。"""
    normalized = normalize_text(text)
    if not normalized or size <= 0:
        return set()
    if len(normalized) <= size:
        return {normalized}
    return {
        normalized[index : index + size]
        for index in range(len(normalized) - size + 1)
    }
