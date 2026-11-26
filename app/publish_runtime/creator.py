"""创作者中心发布页操作、网络响应解析与账号 Cookie 快照。"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Any

from .common import LOGGER, _log_suppressed_error, _pause, now, page_text
from .dom import wait_visible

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


def _watch_publish_api(page) -> dict[str, Any]:
    """监听真正的发布请求/响应；只记录路径、状态和脱敏后的响应正文。"""
    monitor: dict[str, Any] = {"requests": [], "responses": []}

    def is_note_api(url: str, method: str = "") -> bool:
        return "/web_api/sns/v2/note" in url and (not method or method.upper() == "POST")

    def on_request(request) -> None:
        try:
            if is_note_api(request.url, request.method):
                monitor["requests"].append({"url": request.url, "at": time.time()})
        except Exception as exc:  # noqa: BLE001 - 监听回调不能影响发布
            _log_suppressed_error("watch_publish_request", exc, stage="publish_confirm")

    def on_response(response) -> None:
        try:
            if not is_note_api(response.url):
                return
            body = ""
            try:
                body = response.text()[:4000]
            except Exception as exc:  # noqa: BLE001 - 响应体读不到仍记录状态码
                _log_suppressed_error("watch_publish_response_body", exc, stage="publish_confirm")
            monitor["responses"].append(
                {
                    "url": response.url,
                    "status": response.status,
                    "body": body,
                    "at": time.time(),
                }
            )
        except Exception as exc:  # noqa: BLE001 - 监听回调不能影响发布
            _log_suppressed_error("watch_publish_response", exc, stage="publish_confirm")

    page.on("request", on_request)
    page.on("response", on_response)
    return monitor


def _parse_publish_response(body: str) -> tuple[bool, str, str]:
    """解析小红书发布接口响应；返回 (是否成功, note_id, 平台消息)。"""
    try:
        payload = json.loads(body)
    except (TypeError, ValueError):
        return False, "", ""
    if not isinstance(payload, dict):
        return False, "", ""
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
    if not note_id:
        for key in ("note_id", "noteId"):
            if payload.get(key):
                note_id = str(payload[key])
                break
    if success and note_id:
        return True, note_id, message
    return success, note_id, message


def creator_result(page, original_url: str) -> tuple[bool, str]:
    """无发布接口响应时的兜底校验：URL 离开发布页或出现明确成功文案。"""
    deadline = time.time() + 25
    while time.time() < deadline:
        try:
            url = page.url or ""
            text = page_text(page)
            note_id = ""
            match = re.search(r"(?:noteId=|/explore/)([0-9a-f]{24})", url)
            if match:
                note_id = match.group(1)
            if note_id:
                return True, f"https://www.xiaohongshu.com/explore/{note_id}"
            if "发布成功" in text or "发布完成" in text:
                return True, url
            if "/publish/publish" not in url and "creator.xiaohongshu.com" in url:
                return True, url
        except Exception as exc:  # noqa: BLE001 - 结果轮询失败按未确认继续等
            _log_suppressed_error("creator_result_poll", exc, stage="result_check")
        time.sleep(0.5)
    return False, original_url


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
