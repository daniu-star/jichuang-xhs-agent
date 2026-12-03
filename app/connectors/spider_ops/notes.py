"""笔记检索与详情归一化（SpiderXhsAdapter 的 NotesMixin）。"""

from __future__ import annotations

from typing import Any
import time
import urllib.request

from app.services.account_identity import IdentityError, looks_like_url, parse_platform_user_id
from app.connectors.spider_ops.errors import ConnectorError
from app.connectors.spider_ops.helpers import _legacy_profile_slug, _note_media_refs, _note_music, _pick

class NotesMixin:
    """由 SpiderXhsAdapter 多继承混入的方法组。"""

    def search(self, keyword: str, limit: int = 10, sort: int = 0) -> list[dict[str, Any]]:
        """关键词搜索；网络错误最多重试一次，其余类别立即停止。"""
        with self._lock:
            last_error: ConnectorError | None = None
            for attempt in range(2):
                try:
                    client = self._get_client()
                    success, message, notes = client.search_some_note(
                        keyword,
                        min(limit, 100),
                        sort_type_choice=sort,
                        proxies=self._proxies(),
                    )
                    if not success:
                        raise self._error_from_response(message, stage="fetch_list")
                    if notes is None or not isinstance(notes, list):
                        raise self._structure_error(
                            "搜索响应缺少笔记列表，页面结构可能已变化",
                            stage="fetch_list",
                        )
                    result = [self._normalise_note(note, keyword) for note in notes]
                    self._remember_outcome(result, operation="search")
                    return result
                except Exception as exc:  # noqa: BLE001 - 统一转成带分类的连接器错误
                    error = self._as_connector_error(exc, stage="fetch_list")
                    last_error = error
                    # 不再无条件重建 client：重建会重新生成设备标识，
                    # 让同一账号每失败一次就“换一台设备”（T3.3）。
                    if attempt == 0 and error.retryable:
                        time.sleep(0.8)
                        continue
                    raise error
            raise last_error or ConnectorError(
                "小红书搜索失败", category="unknown", stage="fetch_list"
            )

    def fetch_note_detail(self, url: str) -> dict[str, Any]:
        """读取单篇笔记详情，补全正文与收藏/评论/转发计数。

        搜索列表通常只返回点赞数；详情接口是唯一可靠的补全路径。失败不做
        自动重试：批量采集时单篇失败不应拖垮整批，由调用方决定是否降级。
        """
        target = str(url or "").strip()
        if not target:
            raise ConnectorError(
                "缺少笔记链接",
                category="unknown",
                stage="fetch_detail",
                stopped_reason="没有可请求的笔记链接",
            )
        with self._lock:
            try:
                client = self._get_client()
                success, message, payload = client.get_note_info(
                    target, proxies=self._proxies()
                )
                if not success:
                    raise self._error_from_response(message, stage="fetch_detail")
                data = payload.get("data") if isinstance(payload, dict) else None
                items = data.get("items") if isinstance(data, dict) else None
                if not items or not isinstance(items, list):
                    raise self._structure_error(
                        "笔记详情响应缺少 data.items，页面结构可能已变化",
                        stage="fetch_detail",
                    )
                note = items[0]
                if not isinstance(note, dict):
                    raise self._structure_error(
                        "笔记详情条目不是对象，页面结构可能已变化",
                        stage="fetch_detail",
                    )
                result = self._normalise_note(note, keyword="")
                self._remember_outcome([result], operation="fetch_note_detail")
                return result
            except Exception as exc:  # noqa: BLE001 - 统一转成带分类的连接器错误
                # 同上：单篇详情失败不重建 client，保持设备态连续。
                raise self._as_connector_error(exc, stage="fetch_detail") from exc

    # --- 标准化 -----------------------------------------------------------

    @staticmethod
    def _normalise_note(note: dict[str, Any], keyword: str) -> dict[str, Any]:
        card = note.get("note_card") or note.get("note") or note
        user = card.get("user") or {}
        interact = card.get("interact_info") or {}
        note_id = str(_pick(note, "id", "note_id", default=_pick(card, "note_id", "id")))
        xsec = _pick(note, "xsec_token", default=_pick(card, "xsec_token"))
        url = f"https://www.xiaohongshu.com/explore/{note_id}"
        if xsec:
            url += f"?xsec_token={xsec}"
        return {
            "source": "spider_xhs",
            "source_id": note_id,
            "content_id": note_id,
            "keyword": keyword,
            "title": str(_pick(card, "display_title", "title")),
            "content": str(_pick(card, "desc", "content")),
            "author": str(_pick(user, "nickname", "name")),
            "author_id": _pick(user, "user_id", "userId", default=None),
            "published_at": _pick(card, "time", "publish_time", default=None),
            "topics": [
                {
                    "name": _pick(tag, "name", "title")
                    if isinstance(tag, dict)
                    else str(tag)
                }
                for tag in (card.get("tag_list") or [])
            ],
            "media_refs": _note_media_refs(card),
            "music": _note_music(card),
            "url": url,
            "metrics": {
                "liked": _pick(interact, "liked_count", "likedCount", default=None),
                "collected": _pick(
                    interact, "collected_count", "collectedCount", default=None
                ),
                "comments": _pick(
                    interact, "comment_count", "commentCount", default=None
                ),
                "shares": _pick(
                    interact, "share_count", "shared_count", "shareCount", default=None
                ),
            },
            "likes": _pick(interact, "liked_count", "likedCount", default=None),
            "saves": _pick(interact, "collected_count", "collectedCount", default=None),
            "comments": _pick(interact, "comment_count", "commentCount", default=None),
            "shares": _pick(
                interact, "share_count", "shared_count", "shareCount", default=None
            ),
            "content_type": "video"
            if str(_pick(card, "type", "note_type")).lower() == "video"
            else "image",
            "platform": "xiaohongshu",
            "content_format": "video"
            if str(_pick(card, "type", "note_type")).lower() == "video"
            else "image_text",
            "raw": note,
        }

    # --- 只读操作：目标账号 -------------------------------------------------

    @staticmethod
    def _resolve_notes_ref(
        platform_user_id: str, source_url: str
    ) -> tuple[str, str, str]:
        """把采集入参归一化为（平台用户 ID, xsec_token, xsec_source）。

        平台用户 ID 优先；来源链接只用于解析（补 xsec 参数或兼容历史入参）。
        拿不到平台用户 ID 时抛 `IdentityError`，由调用方在发起请求前停止。
        """
        ref = str(platform_user_id or "").strip()
        link = str(source_url or "").strip()
        if looks_like_url(ref):
            # 兼容旧调用：第一个参数是用户主页链接，只解析、不直接当 ID
            link = link or ref
            ref = ""
        user_id = ref or parse_platform_user_id(link) or _legacy_profile_slug(link)
        if not user_id:
            raise IdentityError(
                "缺少可用于采集的平台用户 ID，已停止且未发起请求；"
                "请先在账号详情中解析或补录平台用户 ID",
                code="platform_user_id_missing",
            )
        parsed_id = parse_platform_user_id(link) if link else ""
        if parsed_id and parsed_id != user_id:
            raise IdentityError(
                f"来源链接指向平台用户 ID {parsed_id}，与采集参数 {user_id} 不一致",
                code="identity_conflict",
            )
        params = urllib.parse.parse_qs(urllib.parse.urlparse(link).query) if link else {}
        xsec_token = (params.get("xsec_token") or [""])[0]
        xsec_source = (params.get("xsec_source") or ["pc_search"])[0]
        return user_id, xsec_token, xsec_source
