"""创作者中心发布页操作、网络响应解析与账号 Cookie 快照。"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Any

from .common import LOGGER, _log_suppressed_error, _pause, now, page_text
from .dom import wait_visible
from app.services.xhs_capability.contracts import (
    RESULT_CONFIRMED,
    RESULT_FAILED,
    RESULT_UNKNOWN,
    ResultTruth,
)

CREATOR_PUBLISH_URL = "https://creator.xiaohongshu.com/publish/publish?source=official"


def creator_identity(page) -> tuple[str, str]:
    """读取创作者页当前登录账号，用于让用户确认“是不是这个账号”。"""
    target = wait_visible(
        [
            page.locator(".user-info"),
            page.locator("[class*='user-info']"),
        ],
        timeout_ms=8000,
    )
    if target is None:
        return "", ""
    try:
        name = target.inner_text().strip().splitlines()[0].strip()
    except Exception as exc:  # noqa: BLE001 - 读取不到昵称时按空值继续
        _log_suppressed_error("creator_identity_name", exc)
        name = ""
    avatar = ""
    for selector in (".user_avatar", ".user-info img", "img[class*='avatar']"):
        try:
            image = page.locator(selector).first
            if image.count() and image.is_visible():
                avatar = image.get_attribute("src") or ""
                if avatar:
                    break
        except Exception as exc:  # noqa: BLE001 - 探测下一个头像选择器
            _log_suppressed_error("creator_identity_avatar", exc)
            continue
    return name, avatar


def creator_choose_image_tab(page) -> bool:
    """创作者页默认停在视频上传；只点真实可见的 tab，避开离屏模板节点。"""
    target = wait_visible(
        [
            page.locator('.creator-tab[data-hp-bound="1"]', has_text="上传图文"),
            page.locator('[role="tab"][data-hp-bound="1"]', has_text="上传图文"),
            page.locator('.creator-tab', has_text="上传图文"),
            page.locator('[role="tab"]', has_text="上传图文"),
        ],
        timeout_ms=6000,
    )
    if target is None:
        return False
    try:
        target.click()
        _pause(page, 800)
        return True
    except Exception:  # broad-except: 边界层，目标标签页可能正在跳转，点到即失败，返回 False 交上层转人工
        return False


def creator_upload_images(page, images: list[str]) -> tuple[bool, int]:
    """创作者页的 file input 是隐藏的，set_input_files 可直接上传，不能等可见。"""
    files = [path for path in images if path and Path(path).exists()]
    if not files:
        return False, 0
    target = None
    try:
        inputs = page.locator('input[type="file"]')
        for index in range(inputs.count()):
            candidate = inputs.nth(index)
            accept = (candidate.get_attribute("accept") or "").lower()
            if "image" in accept or any(ext in accept for ext in (".jpg", ".jpeg", ".png", ".webp")):
                target = candidate
                break
    except Exception:  # broad-except: 边界层，Playwright 对关闭中的页面探测必然抛错，按未找到 file input 处理
        target = None
    if target is None:
        return False, 0
    try:
        target.set_input_files(files)
    except Exception as exc:  # noqa: BLE001 - 记账后继续（R14）
        _log_suppressed_error('creator_upload_set_input', exc)
        return False, 0
    # 必须等到所有图片都进入预览队列；只看到 1 张就返回会让发布按钮在
    # 其它图片仍上传/压缩时被点击，平台会静默丢弃这次提交。
    wanted = min(len(files), 18)
    deadline = time.time() + 90
    while time.time() < deadline:
        try:
            previews = page.locator(".img.preview")
            count = previews.count()
            text = page.locator("body").inner_text()
            match = re.search(r"(\d+)\s*/\s*18", text)
            if match:
                count = max(count, int(match.group(1)))
            if count >= wanted:
                _pause(page, 800)
                return True, len(files)
        except Exception as exc:  # noqa: BLE001 - 预览轮询失败按未就绪处理
            _log_suppressed_error("creator_upload_preview_poll", exc)
        time.sleep(0.4)
    return False, len(files)


def creator_fill_title(page, title: str) -> bool:
    target = wait_visible(
        [
            page.locator('input.d-text[placeholder*="填写标题"]'),
            page.locator('input[placeholder*="标题"]'),
        ],
        timeout_ms=15000,
    )
    if target is None:
        return False
    try:
        target.fill(title[:20])
        return True
    except Exception:  # broad-except: 边界层，填标题时节点可能被平台重渲染替换，失败由上层记录
        return False


def creator_fill_body(page, body: str) -> bool:
    target = wait_visible(
        [
            page.locator("div.tiptap.ProseMirror[contenteditable='true']"),
            page.locator("div.ProseMirror[contenteditable='true']"),
            page.locator("div.ql-editor[contenteditable='true']"),
            page.locator("div[role='textbox'][contenteditable='true']"),
        ],
        timeout_ms=15000,
    )
    if target is None:
        return False
    try:
        target.click()
        target.fill(body)
        return True
    except Exception:  # broad-except: 边界层，富文本编辑器节点可能被平台重建，返回 False 交上层记录
        return False


def _cdp_find_node(node: dict[str, Any], predicate) -> dict[str, Any] | None:
    if predicate(node):
        return node
    for child in node.get("children") or []:
        found = _cdp_find_node(child, predicate)
        if found is not None:
            return found
    for shadow in node.get("shadowRoots") or []:
        found = _cdp_find_node(shadow, predicate)
        if found is not None:
            return found
    return None


def _cdp_attrs(node: dict[str, Any]) -> dict[str, str]:
    raw = node.get("attributes") or []
    return {str(raw[i]): str(raw[i + 1]) for i in range(0, len(raw) - 1, 2)}


def creator_publish_state(page) -> dict[str, Any]:
    """读取发布按钮的可点击状态；找不到/禁用/加载中都返回明确字段。"""
    state: dict[str, Any] = {"found": False, "disabled": True, "loading": True, "x": 0.0, "y": 0.0}
    try:
        cdp = page.context.new_cdp_session(page)
        document = cdp.send("DOM.getDocument", {"depth": -1, "pierce": True})
        host = _cdp_find_node(
            document["root"], lambda node: node.get("nodeName") == "XHS-PUBLISH-BTN"
        )
        if host is None:
            return state
        attrs = _cdp_attrs(host)
        state["found"] = True
        state["disabled"] = str(attrs.get("submit-disabled", "false")).lower() == "true"
        state["loading"] = str(attrs.get("submit-loading", "false")).lower() == "true"
        shadow_roots = host.get("shadowRoots") or []
        if not shadow_roots:
            return state
        button = _cdp_find_node(
            shadow_roots[0],
            lambda node: node.get("nodeName") == "BUTTON"
            and "bg-red" in _cdp_attrs(node).get("class", ""),
        )
        if button is None:
            return state
        cdp.send("DOM.scrollIntoViewIfNeeded", {"nodeId": button["nodeId"]})
        box = cdp.send("DOM.getBoxModel", {"nodeId": button["nodeId"]})["model"]
        quad = box.get("content") or box.get("border")
        if quad:
            state["x"] = (quad[0] + quad[2] + quad[4] + quad[6]) / 4
            state["y"] = (quad[1] + quad[3] + quad[5] + quad[7]) / 4
    except Exception as exc:
        _log_suppressed_error('creator_publish_button_box', exc)
        state["error"] = str(exc)[:200]
    return state


def creator_click_publish(page) -> bool:
    """xhs-publish-btn 的 shadow root 是 closed，普通 locator 穿透不了。

    点击前等待按钮从 loading/disabled 稳定到可点击；用 CDP box model 发带
    buttons 位的真实鼠标事件，避免框架把点击当成不完整事件。
    """
    try:
        state = creator_publish_state(page)
        deadline = time.time() + 15
        while time.time() < deadline:
            if state.get("found") and not state.get("disabled") and not state.get("loading") and state.get("x"):
                break
            time.sleep(0.4)
            state = creator_publish_state(page)
        if (
            not state.get("found")
            or state.get("disabled")
            or state.get("loading")
            or not state.get("x")
        ):
            return False
        x = float(state["x"])
        y = float(state["y"])
        cdp = page.context.new_cdp_session(page)
        cdp.send(
            "Input.dispatchMouseEvent",
            {
                "type": "mousePressed",
                "x": x,
                "y": y,
                "button": "left",
                "buttons": 1,
                "clickCount": 1,
            },
        )
        cdp.send(
            "Input.dispatchMouseEvent",
            {
                "type": "mouseReleased",
                "x": x,
                "y": y,
                "button": "left",
                "buttons": 0,
                "clickCount": 1,
            },
        )
        _pause(page, 600)
        return True
    except Exception as exc:  # noqa: BLE001 - 记账后继续（R14）
        return False
        _log_suppressed_error('creator_publish_click', exc)


_PUBLISH_API_HINTS = ("/web_api/sns/v2/note", "/web_api/sns/", "/api/sns/web/")


def _is_publish_api(url: str, method: str = "") -> bool:
    """发布接口匹配：POST 到 note 类接口（版本/灰度路径可能不同）。

    旧实现只认 ``/web_api/sns/v2/note``；线上实测发布请求可能带版本或参数
    落在同族路径上，导致响应被漏记、只能退回 25 秒页面兜底。这里按家族
    匹配，仍要求 POST，避免把笔记列表等只读响应误当发布结果。
    """
    lowered = str(url or "").lower()
    if method and method.upper() != "POST":
        return False
    if "/web_api/sns/v2/note" in lowered:
        return True
    return ("/web_api/sns/" in lowered or "/api/sns/web/" in lowered) and (
        "note" in lowered or "publish" in lowered
    )


_PUBLISH_CAPTURE_KEY = "__xhsPublishCapture"

# 同步 Playwright 在 response 事件回调里读 body 会阻塞事件派发（Windows + Chromium
# 实测：document 响应可读，fetch 响应会挂起），所以发布响应正文改由页面内的 fetch
# 包装器捕获。它只做观测：请求/响应原样透传，不读 Cookie、不改请求内容。
_PUBLISH_CAPTURE_JS = """
() => {
  if (window.__xhsPublishCaptureInstalled) { return true; }
  window.__xhsPublishCaptureInstalled = true;
  window.__xhsPublishCapture = [];
  const originalFetch = window.fetch.bind(window);
  window.fetch = async function (...args) {
    const response = await originalFetch(...args);
    try {
      const url = String(
        (args[0] && args[0].url) || args[0] || (response && response.url) || ""
      );
      const lowered = url.toLowerCase();
      const looksPublish =
        lowered.indexOf("/web_api/sns/v2/note") >= 0 ||
        ((lowered.indexOf("/web_api/sns/") >= 0 ||
          lowered.indexOf("/api/sns/web/") >= 0) &&
          (lowered.indexOf("note") >= 0 || lowered.indexOf("publish") >= 0));
      if (looksPublish) {
        const clone = response.clone();
        const body = await clone.text();
        window.__xhsPublishCapture.push({
          url: response.url || url,
          status: response.status,
          body: String(body || "").slice(0, 4000),
          at: Date.now(),
        });
      }
    } catch (error) {
      window.__xhsPublishCapture.push({
        url: "",
        status: 0,
        body: "",
        error: String(error),
        at: Date.now(),
      });
    }
    return response;
  };
  return true;
}
"""


def install_publish_capture(page) -> bool:
    """安装页面内发布响应捕获器；失败不影响发布流程。"""
    try:
        page.evaluate(_PUBLISH_CAPTURE_JS)
        return True
    except Exception as exc:  # noqa: BLE001 - 观测失败不能阻断发布
        _log_suppressed_error("install_publish_capture", exc, stage="publish_confirm")
        return False


def publish_capture_entries(page) -> list[dict[str, Any]]:
    """读取页面内捕获的发布响应（正文已截断）；页面关闭时返回空列表。"""
    try:
        entries = page.evaluate(f"() => window.{_PUBLISH_CAPTURE_KEY} || []")
    except Exception:
        return []
    if not isinstance(entries, list):
        return []
    return [entry for entry in entries if isinstance(entry, dict)]


def _watch_publish_api(page) -> dict[str, Any]:
    """监听真正的发布请求/响应；响应正文由页面内捕获器提供。

    回调里只记录元数据，不读 body（同步 Playwright 读 fetch 响应体会阻塞）。
    """
    monitor: dict[str, Any] = {"requests": [], "responses": []}

    def on_request(request) -> None:
        try:
            if _is_publish_api(request.url, request.method):
                monitor["requests"].append({"url": request.url, "at": time.time()})
        except Exception as exc:  # noqa: BLE001 - 监听回调不能影响发布
            _log_suppressed_error("watch_publish_request", exc, stage="publish_confirm")

    def on_response(response) -> None:
        try:
            if not _is_publish_api(
                response.url, getattr(getattr(response, "request", None), "method", "")
            ):
                return
            # 不在这里读 body：同步 Playwright 的事件回调里读响应体会阻塞派发，
            # 导致「请求已发出但永远收不到响应」。正文由页面内捕获器提供。
            monitor["responses"].append(
                {
                    "url": response.url,
                    "status": response.status,
                    "body": "",
                    "at": time.time(),
                }
            )
        except Exception as exc:  # noqa: BLE001 - 监听回调不能影响发布
            _log_suppressed_error("watch_publish_response", exc, stage="publish_confirm")

    page.on("request", on_request)
    page.on("response", on_response)
    install_publish_capture(page)
    return monitor


def _response_outcome(body: str) -> tuple[str, str, str]:
    """把发布接口响应映射成结果四态：(state, note_id, 平台消息)。

    关键约束：平台返回成功但没有 note_id 时不能算 confirmed——2019 年后的
    发布接口在风控/降级时可能只回 success，不能凭一个布尔值写「已发布」。
    """
    try:
        payload = json.loads(body)
    except (TypeError, ValueError):
        return RESULT_FAILED, "", ""
    if not isinstance(payload, dict):
        return RESULT_FAILED, "", ""
    code = payload.get("code")
    message = str(payload.get("msg") or payload.get("message") or payload.get("error") or "")
    success = payload.get("success") is True or str(code) == "0"
    data = payload.get("data")
    note_id = ""
    if isinstance(data, dict):
        for key in ("note_id", "noteId", "id"):
            value = data.get(key)
            if value:
                note_id = str(value)
                break
    if not note_id and isinstance(data, dict):
        nested = data.get("note")
        if isinstance(nested, dict):
            for key in ("note_id", "noteId", "id"):
                value = nested.get(key)
                if value:
                    note_id = str(value)
                    break
    if not note_id:
        for key in ("note_id", "noteId"):
            if payload.get(key):
                note_id = str(payload[key])
                break
    if success and note_id:
        return RESULT_CONFIRMED, note_id, message
    if success:
        return RESULT_UNKNOWN, "", message
    return RESULT_FAILED, note_id, message


def _parse_publish_response(body: str) -> tuple[bool, str, str]:
    """兼容旧调用：返回 (是否确认成功, note_id, 平台消息)。"""
    state, note_id, message = _response_outcome(body)
    return state == RESULT_CONFIRMED, note_id, message


def creator_result(page, original_url: str) -> ResultTruth:
    """无发布接口响应时的兜底校验：只认 note_id 或明确成功文案。

    旧实现把「离开 /publish/publish 且仍在 creator 域」判为成功，登录页、
    风控页、网络断开都会命中；这里删除该启发式，无法确认时如实报 unknown。
    """
    deadline = time.time() + 25
    while time.time() < deadline:
        try:
            url = page.url or ""
            text = page_text(page)
            match = re.search(r"(?:noteId=|/explore/)([0-9a-f]{24})", url)
            if match:
                note_id = match.group(1)
                return ResultTruth(
                    RESULT_CONFIRMED,
                    note_id=note_id,
                    platform_url=f"https://www.xiaohongshu.com/explore/{note_id}",
                    source="note_id_url",
                )
            if "发布成功" in text or "发布完成" in text:
                # 只有成功文案、没有 note_id：可能是风控降级/页面缓存，不能算
                # confirmed（下游会拿 platform_url 当笔记地址），如实报 unknown。
                return ResultTruth(
                    RESULT_UNKNOWN,
                    platform_url=url,
                    source="success_text",
                )
        except Exception as exc:  # noqa: BLE001 - 结果轮询失败按未确认继续等
            _log_suppressed_error("creator_result_poll", exc, stage="result_check")
        time.sleep(0.5)
    return ResultTruth(RESULT_UNKNOWN, platform_url=original_url, source="no_confirmation")


def _creator_preview(page, session_dir: Path, filename: str = "creator-preview.png") -> str:
    path = session_dir / filename
    try:
        page.screenshot(path=str(path), full_page=True)
        return str(path)
    except Exception as exc:  # noqa: BLE001 - 预览截图失败不影响填表
        _log_suppressed_error("creator_preview_screenshot", exc, session_dir=session_dir)
        return ""


def _save_account_cookies(page, session_dir: Path, creator_name: str, creator_avatar: str) -> None:
    """把当前浏览器登录态写到会话目录；Cookie 值不进入日志与状态文件。"""
    try:
        cookies = page.context.cookies()
    except Exception as exc:  # noqa: BLE001 - 记账后继续（R14）
        return
        _log_suppressed_error('creator_session_cookies', exc)
    # R2-2：会话级 Cookie 与账号级快照一样必须加密落盘（DPAPI + 0600）。
    # 加密失败时 atomic_write_cookies 抛 SecretStoreError：这里放弃本次快照并
    # 留痕，不降级成明文写盘——发布填表流程本身不受影响。
    path = session_dir / "account_cookies.json"
    try:
        from app.services import publish_accounts

        publish_accounts.atomic_write_cookies(
            path,
            cookies,
            meta={
                "creator_name": creator_name,
                "creator_avatar": creator_avatar,
                "captured_at": now(),
            },
        )
    except Exception as exc:  # noqa: BLE001 - 快照失败不能中断发布填表
        LOGGER.warning(
            "会话 Cookie 加密落盘失败，已跳过本次快照：%s", type(exc).__name__
        )
    # 每次登录都落一份账号级快照，切换账号时才能复用；失败不影响本次填表。
    try:
        from app.services import publish_accounts

        publish_accounts.save_snapshot(creator_name, creator_avatar, cookies)
    except (OSError, ValueError) as exc:
        _log_suppressed_error("save_account_snapshot", exc, session_dir=session_dir)


def _wait_creator_identity(page, previous: str = "", timeout: float = 300.0) -> tuple[str, str]:
    deadline = time.time() + max(1.0, timeout)
    while time.time() < deadline:
        name, avatar = creator_identity(page)
        if name and name != previous:
            return name, avatar
        time.sleep(2)
    return "", ""
