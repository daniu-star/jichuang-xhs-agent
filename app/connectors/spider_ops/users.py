"""用户检索与主页/笔记归一化（SpiderXhsAdapter 的 UsersMixin）。"""

from __future__ import annotations

from typing import Any

from app.services.account_identity import IdentityError, looks_like_url
from app.connectors.spider_ops.helpers import _pick, _utc_now_iso

class UsersMixin:
    """由 SpiderXhsAdapter 多继承混入的方法组。"""

    def search_users(self, query: str, limit: int = 15) -> list[dict[str, Any]]:
        """按用户昵称/小红书号/赛道关键词搜索用户。

        平台接口只接受一个 keyword；所谓「精准/模糊」是调用方对结果的
        排序与标注策略，不是两种不同的平台接口。这里只负责取回并标准化，
        不伪造精确匹配。
        """
        with self._lock:
            try:
                client = self._get_client()
                success, message, users = client.search_some_user(
                    query, min(limit, 30), proxies=self._proxies()
                )
                if not success:
                    raise self._error_from_response(message, stage="fetch_list")
                if users is None or not isinstance(users, list):
                    raise self._structure_error(
                        "用户搜索响应缺少用户列表，页面结构可能已变化",
                        stage="fetch_list",
                    )
                result = [
                    self._normalise_user(user, query)
                    for user in users
                    if isinstance(user, dict)
                ]
                self._last_outcome = {
                    "operation": "search_users",
                    "category": "empty_result" if not result else "ok",
                    "count": len(result),
                    "empty": not result,
                    "checked_at": _utc_now_iso(),
                }
                return result
            except Exception as exc:  # noqa: BLE001
                raise self._as_connector_error(exc, stage="fetch_list") from exc

    @staticmethod
    def _normalise_user(user: dict[str, Any], query: str) -> dict[str, Any]:
        info = user.get("user_info") or user.get("user") or user
        uid = str(_pick(info, "user_id", "id", "userId"))
        red_id = str(_pick(info, "red_id", "redId", "red_id_str"))
        nickname = str(_pick(info, "nickname", "name", "nick_name"))
        avatar = str(_pick(info, "avatar", "image", "images"))
        fans = _pick(info, "fans", "fans_count", "fansCount", default=None)
        desc = str(_pick(info, "desc", "description", "user_desc"))
        notes = _pick(info, "note_count", "notes_count", default=None)
        home_url = (
            f"https://www.xiaohongshu.com/user/profile/{uid}" if uid else ""
        )
        haystack = f"{nickname} {red_id} {desc}".lower()
        return {
            "source": "spider_xhs",
            "user_id": uid,
            "red_id": red_id,
            "nickname": nickname,
            "avatar": avatar,
            "description": desc,
            "fans": fans,
            "note_count": notes,
            "home_url": home_url,
            "query": query,
            "matched_text": haystack,
            "match": "related",
        }

    def fetch_user_notes(
        self, platform_user_id: str = "", limit: int = 30, *, source_url: str = ""
    ) -> list[dict[str, Any]]:
        """抓取目标账号的已发布笔记；分页由本方法自己控制，单次不超过上限。

        `platform_user_id` 是唯一允许传给平台接口的用户标识；`source_url`
        只用于补 xsec_token / xsec_source。缺少平台用户 ID 时不发起任何请求。
        失败不做重试：账号维度以「立即停止 + 人工确认」为准。
        """
        user_id, xsec_token, xsec_source = self._resolve_notes_ref(
            platform_user_id, source_url
        )
        cap = max(1, min(limit, 100))
        with self._lock:
            try:
                client = self._get_client()
                collected: list[dict[str, Any]] = []
                cursor = ""
                while len(collected) < cap:
                    success, message, res_json = client.get_user_note_info(
                        user_id, cursor, xsec_token, xsec_source, proxies=self._proxies()
                    )
                    if not success:
                        raise self._error_from_response(message, stage="fetch_list")
                    data = res_json.get("data") if isinstance(res_json, dict) else None
                    if not isinstance(data, dict) or "notes" not in data:
                        raise self._structure_error(
                            "目标账号笔记响应缺少 data.notes，页面结构可能已变化",
                            stage="fetch_list",
                        )
                    notes = data.get("notes") or []
                    if not isinstance(notes, list):
                        raise self._structure_error(
                            "目标账号笔记列表不是数组，页面结构可能已变化",
                            stage="fetch_list",
                        )
                    collected.extend(notes)
                    if not notes or not data.get("has_more") or "cursor" not in data:
                        break
                    cursor = str(data["cursor"])
                result = [
                    self._normalise_note(note, keyword="") for note in collected[:cap]
                ]
                self._remember_outcome(result, operation="fetch_user_notes")
                return result
            except Exception as exc:  # noqa: BLE001 - 统一转成带分类的连接器错误
                # 不再无条件重建 client（T3.3）：重建会换设备标识，放大风控面。
                raise self._as_connector_error(exc, stage="fetch_list") from exc

    def fetch_user_profile(self, platform_user_id: str) -> dict[str, Any]:
        """抓取目标账号的公开资料；无法获取的字段一律为 None。

        只接受平台用户 ID：传完整链接会被直接拒绝，避免资料接口收到 URL。
        """
        user_id = str(platform_user_id or "").strip()
        if not user_id:
            raise IdentityError(
                "缺少平台用户 ID，资料采集不发起请求", code="platform_user_id_missing"
            )
        if looks_like_url(user_id):
            raise IdentityError(
                "资料接口只接受平台用户 ID，不能传入完整链接",
                code="platform_user_id_invalid",
            )
        with self._lock:
            try:
                client = self._get_client()
                success, message, res_json = client.get_user_info(
                    user_id, proxies=self._proxies()
                )
                if not success:
                    raise self._error_from_response(message, stage="fetch_detail")
                if not isinstance(res_json, dict):
                    raise self._structure_error(
                        "目标账号资料响应不是 JSON 对象，页面结构可能已变化",
                        stage="fetch_detail",
                    )
                data = res_json.get("data")
                if data is not None and not isinstance(data, dict):
                    raise self._structure_error(
                        "目标账号资料响应 data 不是对象，页面结构可能已变化",
                        stage="fetch_detail",
                    )
                info = (data or {}).get("basic_info") or {}
                if not isinstance(info, dict):
                    raise self._structure_error(
                        "目标账号资料缺少 basic_info，页面结构可能已变化",
                        stage="fetch_detail",
                    )
                return {
                    "author_id": user_id,
                    "name": str(_pick(info, "nickname", "name")),
                    "description": str(_pick(info, "desc", "description")),
                    "follower_count": _pick(info, "fans", "follower_count", default=None),
                    "following_count": _pick(
                        info, "follows", "following_count", default=None
                    ),
                    "note_count": _pick(info, "note_num", "note_count", default=None),
                    "likes_total": _pick(info, "liked", "likes_total", default=None),
                }
            except Exception as exc:  # noqa: BLE001
                # 同上：失败不重置设备身份。
                raise self._as_connector_error(exc, stage="fetch_detail") from exc
