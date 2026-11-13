"""创作者中心只读连接器。

只使用创作者平台 Cookie，读取账号信息与已发布作品，再做本机聚合；
不写回平台、不发布、不抓取私域数据。没有 Cookie 时调用方不应进入这里。
"""

from __future__ import annotations

import sys
import threading
import time
from typing import Any

from app.config import settings
from app.services import integrations


class CreatorConnectorError(RuntimeError):
    """可读的创作者连接错误；不携带 Cookie 或签名材料。"""


_lock = threading.Lock()
_cache: dict[str, Any] = {"at": 0.0, "data": None}
_CACHE_SECONDS = 300


def _pick(obj: dict[str, Any], *keys: str, default: Any = None) -> Any:
    for key in keys:
        if key in obj and obj[key] is not None:
            return obj[key]
    return default


def _number(value: Any) -> int | None:
    if value is None or value == "":
        return None
    try:
        return int(float(str(value).replace(",", "")))
    except (TypeError, ValueError):
        return None


def _client():
    cookie = integrations.creator_cookie()
    if not cookie:
        raise CreatorConnectorError("尚未配置创作者平台 Cookie")
    spider_path = str(settings.spider_dir)
    if spider_path not in sys.path:
        sys.path.insert(0, spider_path)
    try:
        from apis.xhs_creator_apis import XHS_Creator_Apis
        from xhs_utils.xhs_creator import XHSCreatorAuth
    except Exception as exc:  # noqa: BLE001
        raise CreatorConnectorError(f"创作者连接器依赖不可用：{exc}") from exc
    try:
        auth = XHSCreatorAuth.from_cookie(cookie)
        return XHS_Creator_Apis(auth)
    except Exception as exc:  # noqa: BLE001
        raise CreatorConnectorError(f"创作者 Cookie 登录态校验失败：{exc}") from exc


def _normalise_note(note: dict[str, Any]) -> dict[str, Any]:
    card = note.get("note_card") or note.get("note") or note
    interact = card.get("interact_info") or note.get("interact_info") or {}
    note_id = str(_pick(note, "note_id", "id", default=_pick(card, "note_id", "id", default="")))
    title = str(_pick(card, "title", "display_title", default=""))
    views = _number(
        _pick(
            card,
            "read_count",
            "view_count",
            "views",
            "impression_count",
            default=_pick(note, "views", "view_count", default=None),
        )
    )
    likes = _number(
        _pick(
            interact,
            "liked_count",
            "likes",
            default=_pick(card, "liked_count", "likes", default=_pick(note, "likes")),
        )
    )
    collects = _number(
        _pick(
            interact,
            "collected_count",
            "collects",
            default=_pick(card, "collected_count", "collects", default=_pick(note, "collects")),
        )
    )
    comments = _number(
        _pick(
            interact,
            "comment_count",
            "comments",
            default=_pick(card, "comment_count", "comments", default=_pick(note, "comments")),
        )
    )
    shares = _number(
        _pick(
            interact,
            "share_count",
            "shares",
            default=_pick(card, "share_count", "shares", default=_pick(note, "shares")),
        )
    )
    return {
        "note_id": note_id,
        "title": title,
        "views": views,
        "likes": likes,
        "collects": collects,
        "comments": comments,
        "shares": shares,
        "url": f"https://www.xiaohongshu.com/explore/{note_id}" if note_id else "",
    }


def _aggregate(notes: list[dict[str, Any]]) -> dict[str, Any]:
    def total(key: str) -> int | None:
        values = [item[key] for item in notes if item.get(key) is not None]
        return sum(values) if values else None

    views = total("views")
    viewed_notes = [item for item in notes if item.get("views") is not None]
    interactions = [
        item[key]
        for item in viewed_notes
        for key in ("likes", "collects", "comments", "shares")
        if item.get(key) is not None
    ]
    interaction_total = sum(interactions) if interactions else None
    engagement = (
        interaction_total / views
        if views and interaction_total is not None and views > 0
        else None
    )
    medians: dict[str, float | None] = {}
    for key in ("views", "likes", "collects"):
        values = sorted(item[key] for item in notes if item.get(key) is not None)
        if not values:
            medians[key] = None
        elif len(values) % 2:
            medians[key] = float(values[len(values) // 2])
        else:
            medians[key] = (values[len(values) // 2 - 1] + values[len(values) // 2]) / 2
    return {
        "notes_count": len(notes),
        "total_views": views,
        "total_likes": total("likes"),
        "total_collects": total("collects"),
        "total_comments": total("comments"),
        "total_shares": total("shares"),
        "engagement_rate": engagement,
        "median_views": medians["views"],
        "median_likes": medians["likes"],
        "median_collects": medians["collects"],
        "note": "指标来自创作者平台已发布作品；缺失字段显示为空，不补 0。",
    }


def fetch_overview(*, force: bool = False) -> dict[str, Any]:
    """读取创作者账号信息与最近作品；5 分钟缓存，避免每次进页都打平台。"""
    with _lock:
        if (
            not force
            and _cache["data"] is not None
            and time.time() - _cache["at"] < _CACHE_SECONDS
        ):
            return dict(_cache["data"])
        client = _client()
        success, message, payload = client.get_user_info()
        if not success:
            raise CreatorConnectorError(f"读取创作者账号失败：{message}")
        data = (payload or {}).get("data") or {}
        info = data.get("user_info") or data.get("user") or data
        user = {
            "nickname": str(_pick(info, "nickname", "name", default="")),
            "red_id": str(_pick(info, "red_id", "redId", default="")),
            "fans": _number(_pick(info, "fans", "fans_count", "fansCount")),
            "follows": _number(_pick(info, "follows", "follow_count", "followsCount")),
            "note_count": _number(_pick(info, "note_count", "notes_count")),
        }
        notes_success, notes_message, raw_notes = client.get_all_posted_notes(tab=0)
        if not notes_success:
            raise CreatorConnectorError(f"读取创作者作品失败：{notes_message}")
        notes = [
            _normalise_note(item)
            for item in (raw_notes or [])
            if isinstance(item, dict)
        ][:50]
        result = {
            "configured": True,
            "source": "creator_api",
            "user": user,
            "metrics": _aggregate(notes),
            "notes": notes,
            "message": "已从创作者平台读取真实数据",
        }
        _cache["at"] = time.time()
        _cache["data"] = result
        return dict(result)


def clear_cache() -> None:
    _cache["at"] = 0.0
    _cache["data"] = None
