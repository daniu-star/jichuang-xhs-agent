"""创作者中心真实数据与规则建议。

只使用本机保存的发布账号 Cookie，在 headless 浏览器里打开创作者中心，
读取平台自己返回的账号指标、单篇表现和官方成长榜样。这里不写回平台，
不伪造缺失数字；没有账号或登录失效时返回可读的 unavailable 原因。
"""
from __future__ import annotations

import json
import logging
import sys
import threading
import time
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlparse

from app.config import settings
from app.services import publish_accounts
from app.services.error_logging import _log_suppressed_error

LOGGER = logging.getLogger(__name__)

HOME_URL = "https://creator.xiaohongshu.com/new/home"
CACHE_SECONDS = 300
_CACHE: dict[str, dict[str, Any]] = {}
_SNAPSHOT_PATH = settings.data_dir / "creator_insights_snapshot.json"
_LOCK = threading.Lock()
_CAPTURE_LOCK = threading.Lock()

_APIS = {
    "user": "/api/galaxy/user/info",
    "profile": "/api/galaxy/creator/home/personal_info",
    "latest": "/api/galaxy/creator/home/latest_note_data",
    "account": "/api/galaxy/v2/creator/datacenter/account/base",
    "peers": "/api/galaxy/v2/creator/datacenter/leaderboard/recommend",
}
_REQUIRED = ("profile", "account")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _number(value: Any) -> float | None:
    if value is None or value == "" or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip().replace(",", "")
    if text.endswith("万"):
        try:
            return float(text[:-1]) * 10000
        except ValueError:
            return None
    try:
        return float(text)
    except ValueError:
        return None


def _int(value: Any) -> int | None:
    number = _number(value)
    return int(number) if number is not None else None


def _pick(obj: dict[str, Any], *keys: str) -> Any:
    for key in keys:
        if isinstance(obj, dict) and obj.get(key) not in (None, ""):
            return obj[key]
    return None


def _body(payload: Any) -> dict[str, Any]:
    if isinstance(payload, dict) and isinstance(payload.get("body"), dict):
        return payload["body"]
    return payload if isinstance(payload, dict) else {}


def _data(payload: Any) -> dict[str, Any]:
    body = _body(payload)
    data = body.get("data")
    return data if isinstance(data, dict) else {}


def _cookie_header(items: list[dict[str, Any]]) -> str:
    return "; ".join(
        f"{item.get('name')}={item.get('value')}"
        for item in items
        if item.get("name") and str(item.get("domain") or "").endswith("xiaohongshu.com")
    )


def _fetch_notes(account: dict[str, Any]) -> tuple[list[dict[str, Any]], str]:
    """用同一个保存账号直接读取已发布笔记列表，补足“每一篇笔记”的明细。"""
    try:
        header = _cookie_header(
            publish_accounts.load_cookie_items(str(account.get("key") or ""))
        )
        if not header:
            return [], "保存的账号没有可用 Cookie"
        spider_path = str(settings.spider_dir)
        if spider_path not in sys.path:
            sys.path.insert(0, spider_path)
        from apis.xhs_creator_apis import XHS_Creator_Apis
        from xhs_utils.xhs_creator import XHSCreatorAuth

        client = XHS_Creator_Apis(XHSCreatorAuth.from_cookie(header))
        success, message, notes = client.get_all_posted_notes(tab=0)
        if not success:
            return [], str(message or "读取已发布笔记失败")
        if not isinstance(notes, list):
            return [], "已发布笔记响应缺少列表"
        return [item for item in notes if isinstance(item, dict)], ""
    except Exception as exc:  # noqa: BLE001 - 明细失败不阻断账号总览
        # broad-except: 边界层，第三方创作者中心接口，失败返回可读原因
        _log_suppressed_error("读取已发布笔记失败", exc)
        return [], str(exc)[:160]


def _note_row(item: dict[str, Any]) -> dict[str, Any] | None:
    note_id = str(item.get("id") or item.get("note_id") or "").strip()
    if not note_id:
        return None
    return {
        "note_id": note_id,
        "title": str(item.get("display_title") or item.get("title") or ""),
        "published_at": str(item.get("time") or ""),
        "views": _int(item.get("view_count")),
        "likes": _int(_pick(item, "likes", "liked_count", "like_count")),
        "collects": _int(_pick(item, "collected_count", "collect_count")),
        "comments": _int(_pick(item, "comments_count", "comment_count")),
        "shares": _int(_pick(item, "shared_count", "share_count")),
        "url": f"https://www.xiaohongshu.com/explore/{note_id}",
    }


def _notes_summary(notes: list[dict[str, Any]]) -> dict[str, Any]:
    def total(key: str) -> int:
        return sum(int(item.get(key) or 0) for item in notes)

    return {
        "count": len(notes),
        "views": total("views"),
        "likes": total("likes"),
        "collects": total("collects"),
        "comments": total("comments"),
        "shares": total("shares"),
    }


def _capture(account: dict[str, Any]) -> dict[str, Any]:
    from playwright.sync_api import sync_playwright

    cookies = publish_accounts.load_cookie_items(str(account.get("key") or ""))
    if not cookies:
        raise RuntimeError("保存的账号没有可用 Cookie，请重新登录发布账号")
    captured: dict[str, Any] = {}
    final_url = ""
    title = ""
    with sync_playwright() as pw:
        browser = None
        # 按账号隔离 Profile，避免不同账号的登录态互相覆盖；
        # Profile 被其它登录流程占用时退回到一次性上下文，不阻断只读读取。
        profile_dir = settings.account_browser_profile(str(account.get("key") or ""))
        try:
            context = pw.chromium.launch_persistent_context(
                str(profile_dir),
                headless=True,
                viewport={"width": 1440, "height": 960},
                locale="zh-CN",
            )
        except Exception as exc:
            # broad-except: 边界层，Playwright/浏览器，失败回退无登录态上下文
            _log_suppressed_error("持久化 profile 启动失败后改用临时上下文", exc)
            browser = pw.chromium.launch(headless=True)
            context = browser.new_context(
                viewport={"width": 1440, "height": 960}, locale="zh-CN"
            )
        try:
            context.clear_cookies()
            context.add_cookies(cookies)
            page = context.pages[0] if context.pages else context.new_page()

            def on_response(response: Any) -> None:
                path = urlparse(response.url).path
                for key, suffix in _APIS.items():
                    if path.endswith(suffix) and key not in captured:
                        try:
                            captured[key] = {
                                "status": response.status,
                                "body": response.json(),
                            }
                        except Exception as exc:  # noqa: BLE001 - 单个接口解析失败不拖垮整页
                            # broad-except: 边界层，浏览器响应体解析，单个接口失败不拖垮整页
                            _log_suppressed_error("解析接口响应 JSON 失败", exc)
                            captured[key] = {"status": response.status, "body": {}}

            page.on("response", on_response)
            page.goto(HOME_URL, wait_until="domcontentloaded", timeout=60000)
            deadline = time.time() + 18
            while time.time() < deadline:
                if all(key in captured for key in _REQUIRED):
                    break
                page.wait_for_timeout(300)
            page.wait_for_timeout(800)
            final_url = page.url
            title = page.title()
        finally:
            context.close()
            if browser is not None:
                browser.close()
    if "login" in final_url or not captured.get("profile"):
        raise RuntimeError("创作者登录态已失效，请重新登录发布账号")
    notes, notes_error = _fetch_notes(account)
    return {
        "captured": captured,
        "final_url": final_url,
        "page_title": title,
        "notes": notes,
        "notes_error": notes_error,
    }


def _normalise(account: dict[str, Any], capture: dict[str, Any]) -> dict[str, Any]:
    captured = capture["captured"]
    user = _data(captured.get("user"))
    profile = _data(captured.get("profile"))
    latest = _data(captured.get("latest"))
    base = _data(captured.get("account"))
    peers_data = _data(captured.get("peers"))
    seven = base.get("seven") if isinstance(base.get("seven"), dict) else {}
    thirty = base.get("thirty") if isinstance(base.get("thirty"), dict) else {}
    analyse = base.get("analyse_infos") if isinstance(base.get("analyse_infos"), list) else []
    note_info = latest.get("noteInfo") if isinstance(latest.get("noteInfo"), dict) else {}
    peers: list[dict[str, Any]] = []
    for item in (peers_data.get("user_list") or [])[:8]:
        if not isinstance(item, dict):
            continue
        notes = [note for note in (item.get("notes") or []) if isinstance(note, dict)]
        top_note = max(
            notes,
            key=lambda note: (_int(note.get("like_count")) or 0),
            default={},
        )
        peers.append(
            {
                "user_id": str(item.get("user_id") or ""),
                "nickname": str(item.get("nick_name") or ""),
                "avatar": str(item.get("avatar") or ""),
                "fans": _int(item.get("fans_count")),
                "category": str(item.get("post_category_name") or ""),
                "label": str(item.get("label_name") or ""),
                "home_url": str(item.get("web_profile_link") or ""),
                "top_note": {
                    "title": str(top_note.get("title") or top_note.get("note_id") or ""),
                    "likes": _int(top_note.get("like_count")),
                    "rise_fans": _int(top_note.get("rise_fans_count")),
                },
            }
        )
    account_info = {
        "name": str(profile.get("name") or user.get("userName") or account.get("display_name") or ""),
        "avatar": str(profile.get("avatar") or user.get("userAvatar") or account.get("avatar") or ""),
        "red_id": str(profile.get("red_num") or user.get("redId") or ""),
        "description": str(profile.get("personal_desc") or user.get("userDesc") or ""),
        "follow_count": _int(profile.get("follow_count")),
        "fans": _int(profile.get("fans_count")),
        "likes_collects": _int(profile.get("faved_count")),
        "platform_user_id": str(user.get("userId") or ""),
    }

    def metric_set(raw: dict[str, Any]) -> dict[str, Any]:
        return {
            "impressions": _int(raw.get("impl_count")),
            "views": _int(raw.get("view_count")),
            "cover_click_rate": _number(raw.get("cover_click_rate")),
            "likes": _int(raw.get("like_count")),
            "comments": _int(raw.get("comment_count")),
            "collects": _int(raw.get("collect_count")),
            "shares": _int(raw.get("share_count")),
            "home_views": _int(raw.get("home_view_count")),
            "rise_fans": _int(raw.get("rise_fans_count")),
            "net_rise_fans": _int(raw.get("net_rise_fans_count")),
            "published_notes": _int(raw.get("publish_note_num")),
            "avg_view_time": _number(raw.get("avg_view_time")),
            "summary": str(raw.get("summary") or ""),
        }

    comparisons = []
    for item in analyse[:8]:
        if not isinstance(item, dict):
            continue
        comparisons.append(
            {
                "quota": str(item.get("quota") or ""),
                "count": _int(item.get("count")),
                "scale": _number(item.get("scale")),
                "summary": str(item.get("summary") or ""),
                "special_display": str(item.get("special_display") or ""),
                "priority": _int(item.get("priority")),
            }
        )
    note_source = capture.get("notes") or captured.get("notes") or []
    notes = [
        row
        for row in (_note_row(item) for item in note_source if isinstance(item, dict))
        if row is not None
    ][:30]
    notes_summary = _notes_summary(notes)
    limitations = [
        "指标来自创作者中心页面实际返回；平台未返回的字段保持 null，不按 0 计算。",
        "同类分位来自平台 datacenter 的 analyse_infos，样本口径以平台为准。",
        "官方成长榜样是平台推荐，不等于竞品全部样本；爆款特征只做结构参考。",
    ]
    notes_error = capture.get("notes_error") or captured.get("notes_error")
    if notes_error:
        limitations.append(
            f"已发布笔记明细读取失败（{str(notes_error)[:80]}），"
            "账号总览仍可用；不补造单篇数据。"
        )
    fetched_at = _now()
    result = {
        "status": "ok",
        "source": "creator_platform",
        "account_key": str(account.get("key") or ""),
        "account": account_info,
        "window": {
            "seven": metric_set(seven),
            "thirty": metric_set(thirty),
        },
        "comparisons": comparisons,
        "latest_note": {
            "id": str(note_info.get("id") or ""),
            "title": str(note_info.get("title") or ""),
            "cover": str(note_info.get("coverUrl") or ""),
            "posted_at": _int(note_info.get("postTime")),
            "type": str(note_info.get("type") or ""),
        },
        "notes": notes,
        "notes_summary": notes_summary,
        "peers": peers,
        "fetched_at": fetched_at,
        "limitations": limitations,
    }
    result["insights"] = _derive_insights(result)
    return result


def _derive_insights(result: dict[str, Any]) -> list[dict[str, Any]]:
    """规则型建议：每条都能从上面字段直接复核，不做效果承诺。"""
    seven = result["window"]["seven"]
    thirty = result["window"]["thirty"]
    account = result["account"]
    insights: list[dict[str, Any]] = []

    def add(key: str, title: str, detail: str, action: str, level: str = "attention") -> None:
        insights.append(
            {"key": key, "title": title, "detail": detail, "action": action, "level": level}
        )

    if (seven.get("impressions") or 0) <= 0:
        add(
            "no_impression",
            "近 7 天没有曝光",
            "平台 7 日曝光为 0，当前内容没有进入推荐分发。",
            "先确认笔记是否审核通过、账号是否异常，再发 1 篇同赛道测试内容。",
            "high",
        )
    elif (seven.get("views") or 0) <= 1:
        add(
            "low_views",
            "有曝光但观看很少",
            f"7 日曝光 {seven.get('impressions')}，观看 {seven.get('views')}。",
            "优先改封面和标题的第一眼信息，不要先加长正文。",
        )
    click_rate = seven.get("cover_click_rate")
    if click_rate is not None and click_rate < 8:
        add(
            "low_click_rate",
            "封面点击率低于 8%",
            f"7 日封面点击率 {click_rate:.2f}%，低于 8% 的起量观察线。",
            "做 2 版封面 A/B：一版人物/场景近景，一版结果对比；标题只保留一个具体收益。",
        )
    interactions = sum(
        int(seven.get(key) or 0)
        for key in ("likes", "comments", "collects", "shares")
    )
    if (seven.get("impressions") or 0) > 0 and interactions == 0:
        add(
            "no_engagement",
            "有曝光但零互动",
            "曝光已经发生，但点赞、评论、收藏、分享均为 0。",
            "把正文前 3 行改成具体处境 + 一个可回答的问题；结尾只问一个问题。",
        )
    if (seven.get("published_notes") or 0) == 0:
        add(
            "no_publish",
            "近 7 天没有新笔记",
            "平台 7 日发布数为 0，账号缺少新的分发入口。",
            "用已有素材先发 1 篇低风险经验帖，保持账号活跃，再迭代封面。",
        )
    if (account.get("fans") or 0) == 0:
        add(
            "zero_fans",
            "账号还没有粉丝积累",
            "当前粉丝为 0，互动数据样本很少。",
            "先锁定一个细分场景连续发 5 篇，不要同时换赛道；每篇只验证一个变量。",
        )
    low = [
        item
        for item in result["comparisons"]
        if item.get("scale") is not None and item["scale"] < 0.2
    ]
    if low:
        item = low[0]
        add(
            "low_percentile",
            "同类分位偏低",
            f"{item.get('quota') or '指标'} 仅超过 {round((item.get('scale') or 0) * 100)}% 同类账号。",
            "先补这个指标对应的单点能力，不要同时优化所有指标。",
        )
    seven_impressions = seven.get("impressions") or 0
    thirty_impressions = thirty.get("impressions") or 0
    seven_daily = seven_impressions / 7
    thirty_daily = thirty_impressions / 30
    if thirty_impressions >= 10 and thirty_daily > max(seven_daily * 2, 0.5):
        add(
            "traffic_slowdown",
            "近 7 天曝光明显低于前 30 天日均",
            f"前 30 天日均曝光 {thirty_daily:.1f}，近 7 天日均 {seven_daily:.1f}。",
            "检查最近是否改过赛道/发布时间，先恢复到之前验证过的选题结构。",
        )
    if not insights:
        add(
            "keep_testing",
            "当前没有明显异常信号",
            "已有曝光与互动样本，但样本量仍小，暂不做效果承诺。",
            "保持每周 2—3 篇，按封面、标题、正文各做一次单变量对照。",
            "ok",
        )
    return insights


def _save_snapshot(result: dict[str, Any]) -> None:
    """保存最近一次成功读取，供网络/登录态临时异常时明确标注后回看。"""
    key = str(result.get("account_key") or "")
    if not key:
        return
    try:
        payload: dict[str, Any] = {}
        if _SNAPSHOT_PATH.exists():
            loaded = json.loads(_SNAPSHOT_PATH.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                payload = loaded
        payload[key] = {k: v for k, v in result.items() if k != "accounts"}
        _SNAPSHOT_PATH.parent.mkdir(parents=True, exist_ok=True)
        temp = _SNAPSHOT_PATH.with_name(_SNAPSHOT_PATH.name + ".tmp")
        temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        temp.replace(_SNAPSHOT_PATH)
    except Exception as exc:  # noqa: BLE001 - 快照写失败不影响本次真实数据返回
        LOGGER.debug("账号快照写入失败：%s", type(exc).__name__)


def _load_snapshot(account_key: str = "") -> dict[str, Any] | None:
    try:
        payload = json.loads(_SNAPSHOT_PATH.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001 - 没有快照/文件损坏都按没有处理
        LOGGER.debug("账号快照读取失败（不存在或损坏）：%s", type(exc).__name__)
        return None
    if not isinstance(payload, dict):
        return None
    if account_key:
        item = payload.get(account_key)
        return item if isinstance(item, dict) else None
    candidates = [item for item in payload.values() if isinstance(item, dict)]
    if not candidates:
        return None
    return max(candidates, key=lambda item: str(item.get("fetched_at") or ""))


def get_insights(account_key: str = "", *, refresh: bool = False) -> dict[str, Any]:
    accounts = publish_accounts.list_accounts()
    if not accounts:
        return {
            "status": "not_configured",
            "message": "还没有保存的发布账号；先在发布中心登录一次账号，系统会保存登录态。",
            "accounts": [],
            "limitations": [],
        }
    key = str(account_key or "").strip()
    if key:
        account = next((item for item in accounts if item.get("key") == key), None)
    else:
        account = accounts[0]
    if not account:
        return {
            "status": "unavailable",
            "message": "选择的已保存账号不存在，请刷新账号列表后重试。",
            "accounts": [{"key": item.get("key"), "display_name": item.get("display_name")} for item in accounts],
            "limitations": [],
        }
    key = str(account.get("key") or "")
    now = time.time()
    if not refresh:
        with _LOCK:
            cached = _CACHE.get(key)
            if cached and now - float(cached.get("_at") or 0) < CACHE_SECONDS:
                return cached
    try:
        # 创作者中心必须复用同一个 Profile 缓存，两个并发读取会抢 Profile 锁。
        with _CAPTURE_LOCK:
            result = _normalise(account, _capture(account))
    except Exception as exc:  # noqa: BLE001 - 登录失效/页面变化都返回可读原因
        # broad-except: 边界层，浏览器/页面结构，失败回退快照并返回可读原因
        _log_suppressed_error("实时读取创作者数据失败", exc)
        snapshot = _load_snapshot(key)
        if snapshot:
            stale = {
                **snapshot,
                "status": "stale",
                "account_key": key,
                "message": (
                    f"实时读取失败（{str(exc)[:120]}）；"
                    f"当前显示 {snapshot.get('fetched_at') or '最近一次'} 的成功快照。"
                ),
                "accounts": [
                    {"key": item.get("key"), "display_name": item.get("display_name")}
                    for item in accounts
                ],
                "limitations": [
                    *(snapshot.get("limitations") or []),
                    "本次实时读取未完成，显示的是最近一次成功快照；刷新可重试。",
                ],
            }
            with _LOCK:
                _CACHE[key] = {**stale, "_at": now}
            return stale
        return {
            "status": "unavailable",
            "account_key": key,
            "message": f"读取创作者数据失败：{exc}",
            "accounts": [{"key": item.get("key"), "display_name": item.get("display_name")} for item in accounts],
            "limitations": ["不伪造平台未返回的数据；请确认账号登录态后重试。"],
        }
    result["accounts"] = [
        {"key": item.get("key"), "display_name": item.get("display_name"), "avatar": item.get("avatar")}
        for item in accounts
    ]
    _save_snapshot(result)
    with _LOCK:
        _CACHE[key] = {**result, "_at": now}
    return result


def cached_insights() -> dict[str, Any] | None:
    with _LOCK:
        if _CACHE:
            item = max(_CACHE.values(), key=lambda row: float(row.get("_at") or 0))
            return {key: value for key, value in item.items() if key != "_at"}
    snapshot = _load_snapshot()
    if not snapshot:
        return None
    return {
        **snapshot,
        "status": "stale",
        "message": "当前显示的是最近一次成功快照；进入运营页刷新可重新读取平台数据。",
        "limitations": [
            *(snapshot.get("limitations") or []),
            "尚未完成本次实时读取，显示最近一次成功快照。",
        ],
    }


def clear_cache() -> None:
    with _LOCK:
        _CACHE.clear()
