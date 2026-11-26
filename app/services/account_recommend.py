"""关键词推荐目标账号。

复用现有 SpiderXhsAdapter 的 search_users，只读检索并做可解释排序；
不自动采集、不创建观察账号，用户点「加入观察」后才写入 watch_targets。
"""
from __future__ import annotations

import math
import re
import sys
from typing import Any

from app.config import settings
from app.connectors.spider_xhs import SpiderXhsAdapter
from app.services import publish_accounts
from app.services.error_logging import _log_suppressed_error


def _fans_value(value: Any) -> int:
    if value is None or value == "":
        return 0
    if isinstance(value, (int, float)):
        return int(value)
    text = str(value).strip().replace(",", "")
    match = re.fullmatch(r"([\d.]+)\s*万", text)
    if match:
        return int(float(match.group(1)) * 10000)
    try:
        return int(float(text))
    except ValueError:
        return 0


def _reason(item: dict[str, Any], keyword: str) -> str:
    haystack = f"{item.get('nickname') or ''} {item.get('description') or ''}".lower()
    words = [word for word in re.split(r"[\s,，、/]+", keyword.lower()) if word]
    hits = [word for word in words if word in haystack]
    if hits:
        return "简介/昵称命中：" + "、".join(hits[:3])
    if _fans_value(item.get("fans")) >= 10000:
        return "同关键词高粉账号，可看内容结构"
    return "同关键词搜索结果，样本较小"


def _score(item: dict[str, Any], keyword: str) -> float:
    haystack = f"{item.get('nickname') or ''} {item.get('description') or ''}".lower()
    words = [word for word in re.split(r"[\s,，、/]+", keyword.lower()) if word]
    hits = sum(1 for word in words if word and word in haystack)
    fans = _fans_value(item.get("fans"))
    return hits * 10 + math.log10(max(fans, 1)) + (1 if item.get("note_count") else 0)


def _cookie_header(items: list[dict[str, Any]]) -> str:
    return "; ".join(
        f"{item.get('name')}={item.get('value')}"
        for item in items
        if item.get("name") and item.get("domain", "").endswith("xiaohongshu.com")
    )


def _search_with_saved_account(query: str, limit: int) -> list[dict[str, Any]]:
    """全局采集 Cookie 失效时，用已保存的发布账号登录态只读检索。"""
    spider_path = str(settings.spider_dir)
    if spider_path not in sys.path:
        sys.path.insert(0, spider_path)
    from apis.xhs_pc_apis import XHS_Apis
    from xhs_utils.xhs_pc import XHSPcAuth

    last_error: Exception | None = None
    for account in publish_accounts.list_accounts():
        key = str(account.get("key") or "")
        if not key:
            continue
        try:
            header = _cookie_header(publish_accounts.load_cookie_items(key))
            if not header:
                continue
            client = XHS_Apis(XHSPcAuth.from_cookie(header)).bootstrap()
            success, message, users = client.search_some_user(query, limit)
            if not success:
                raise RuntimeError(str(message or "用户搜索失败"))
            if not isinstance(users, list):
                raise RuntimeError("用户搜索响应缺少用户列表")
            return [
                SpiderXhsAdapter._normalise_user(item, query)
                for item in users
                if isinstance(item, dict)
            ]
        except Exception as exc:  # noqa: BLE001 - 继续尝试下一个已保存账号
            # broad-except: 边界层，第三方检索/网络，失败留给循环末尾统一报错，不中断多账号尝试
            _log_suppressed_error("全局检索失败后尝试已保存账号", exc)
            last_error = exc
            continue
    raise RuntimeError(
        "全局采集 Cookie 已失效，且没有可用的已保存发布账号；"
        "请重新登录发布账号，或更新信号采集 Cookie 后重试"
    ) from last_error


def recommend_accounts(keyword: str, limit: int = 8) -> dict[str, Any]:
    clean = str(keyword or "").strip()
    if not clean:
        raise ValueError("请输入关键词，例如“修图AIGC”“拍摄技巧”")
    count = max(1, min(int(limit or 8), 20))
    source = "spider_xhs"
    limitations = [
        "推荐来自平台关键词搜索，不代表平台官方认证或商业合作推荐。",
        "粉丝数、简介以搜索接口返回为准；点「加入观察」后才会按频率采集笔记。",
    ]
    try:
        items = SpiderXhsAdapter().search_users(clean, limit=max(12, count * 2))
    except Exception as exc:
        # broad-except: 边界层，第三方检索/网络，回退到已保存账号登录态
        _log_suppressed_error("全局检索不可用后改用已保存账号", exc)
        items = _search_with_saved_account(clean, max(12, count * 2))
        source = "saved_account"
        limitations.append("全局采集 Cookie 不可用，本次使用已保存发布账号的登录态检索。")
    normalised = []
    for item in items:
        uid = str(item.get("user_id") or "").strip()
        if not re.fullmatch(r"[0-9a-fA-F]{24}", uid):
            continue
        nickname = str(item.get("nickname") or "").strip()
        if not nickname:
            continue
        normalised.append(
            {
                "user_id": uid,
                "red_id": str(item.get("red_id") or ""),
                "nickname": nickname,
                "avatar": str(item.get("avatar") or ""),
                "description": str(item.get("description") or ""),
                "fans": str(item.get("fans") or ""),
                "fans_value": _fans_value(item.get("fans")),
                "note_count": item.get("note_count"),
                "home_url": str(item.get("home_url") or ""),
                "match_reason": _reason(item, clean),
                "score": round(_score(item, clean), 3),
            }
        )
    normalised.sort(key=lambda row: (row["score"], row["fans_value"]), reverse=True)
    return {
        "keyword": clean,
        "items": normalised[:count],
        "source": source,
        "limitations": limitations,
    }
