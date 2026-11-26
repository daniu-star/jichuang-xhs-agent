"""采集层通用小工具函数。"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
import re
from app.connectors.spider_ops.config import _COOKIE_HEADER, _SENSITIVE_PAIR

def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()

def _safe_error_text(value: Any, limit: int = 300) -> str:
    """错误/证据文本脱敏：去掉可能出现在 URL 或请求头里的会话材料。"""
    text = str(value or "")
    text = _SENSITIVE_PAIR.sub(lambda match: f"{match.group(1)}=***", text)
    text = _COOKIE_HEADER.sub(r"\1***", text)
    return text[:limit]

def _pick(obj: dict[str, Any], *keys: str, default: Any = "") -> Any:
    for key in keys:
        if key in obj and obj[key] is not None:
            return obj[key]
    return default

def _legacy_profile_slug(url: str) -> str:
    """兼容旧调用：历史版本把用户主页链接直接传给采集方法。

    只从 `/user/profile/<slug>` 形态里取出 slug；其它链接一律返回空串。
    该结果只用于本次请求，不写库、不参与身份判定，身份字段仍以
    `app.services.account_identity` 的解析结果为准。
    """
    match = re.search(r"/user/profile/([^/?#\s]+)", str(url or ""))
    return match.group(1) if match else ""

def _note_media_refs(card: dict[str, Any]) -> list[str]:
    refs: list[str] = []
    for image in card.get("image_list") or []:
        url = _pick(image, "url_default", "url", "url_pre") if isinstance(image, dict) else ""
        if url:
            refs.append(str(url))
    video = card.get("video") or {}
    if isinstance(video, dict):
        consumer = (video.get("consumer") or {}).get("origin_video_key")
        if consumer:
            refs.append(str(consumer))
    return refs

def _note_music(card: dict[str, Any]) -> dict[str, Any] | None:
    """只有平台返回时才记录音乐线索，不做任何推断。"""
    video = card.get("video") or {}
    if not isinstance(video, dict):
        return None
    capsule = video.get("capa") or {}
    if isinstance(capsule, dict) and (capsule.get("name") or capsule.get("id")):
        return {
            "music_id": str(capsule.get("id")) if capsule.get("id") else None,
            "music_name": str(capsule.get("name")) if capsule.get("name") else None,
            "source": "platform",
        }
    return None
