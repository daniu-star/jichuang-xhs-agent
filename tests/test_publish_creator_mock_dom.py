"""离线验收：真实发布流程的 creator 页面契约（本地 mock，不连接小红书）。

覆盖真实浏览器里的 creator 自动化函数：
- 账号身份、上传图文 tab、隐藏 file input 上传、标题/富文本填写；
- closed shadow root 的发布按钮定位（CDP）与单次点击；
- 发布接口监听（`/web_api/sns/v2/note`）与四态判定：
  成功+note_id→confirmed；成功无 note_id→unknown；业务失败→failed；
  按钮禁用/缺失→不点击。

与 `tests/test_stage4.py` 的区别：stage4 跑的是沙盒 DOM 旧流程；本文件直接
驱动生产用的 `app/publish_runtime/creator.py`，不需要真实账号。
"""
from __future__ import annotations

import base64
import time
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

from app.publish_runtime import creator as creator_mod
from app.services.xhs_capability.contracts import RESULT_CONFIRMED, RESULT_FAILED, RESULT_UNKNOWN

_PNG_B64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
)


@pytest.fixture()
def mock_server(tmp_path: Path):
    from mock_publish.server import MockPublishServer, find_chromium

    log = tmp_path / "creator-mock-log.jsonl"
    with MockPublishServer(log_path=log) as server:
        yield server, find_chromium()


def _open_page(playwright, server, chromium_path: str, scenario: str):
    launch_kwargs = {"headless": True}
    if chromium_path:
        launch_kwargs["executable_path"] = chromium_path
    browser = playwright.chromium.launch(**launch_kwargs)
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.goto(f"{server.creator_url}?scenario={scenario}", wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(800)
    return browser, page


def _wait_until(page, predicate, timeout_s: float = 8.0) -> bool:
    """同步 Playwright 的事件回调只会在 API 调用期间派发，因此必须用
    ``page.wait_for_timeout`` 轮询，不能用 ``time.sleep`` 干等。"""
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        if predicate():
            return True
        page.wait_for_timeout(200)
    return bool(predicate())


def test_creator_flow_confirms_with_note_id_and_clicks_once(mock_server, tmp_path: Path):
    server, chromium = mock_server
    with sync_playwright() as p:
        browser, page = _open_page(p, server, chromium, "ok")
        try:
            name, avatar = creator_mod.creator_identity(page)
            assert name, "creator_identity 未读到昵称"
            assert avatar, "creator_identity 未读到头像"

            assert creator_mod.creator_choose_image_tab(page) is True

            png_path = tmp_path / "creator_fixture.png"
            png_path.write_bytes(base64.b64decode(_PNG_B64))

            uploaded, count = creator_mod.creator_upload_images(page, [str(png_path)])
            assert uploaded is True
            assert count == 1
            assert page.locator("#previews img").count() >= 1

            assert creator_mod.creator_fill_title(page, "链路验收测试B") is True
            assert page.locator("#title-input").input_value() == "链路验收测试B"
            assert creator_mod.creator_fill_body(page, "第二次低频发布验收正文") is True
            assert page.locator("#editor").inner_text().strip() == "第二次低频发布验收正文"

            state = creator_mod.creator_publish_state(page)
            assert state["found"] is True
            assert state["disabled"] is False
            assert state["loading"] is False
            assert state["x"] > 0 and state["y"] > 0

            monitor = creator_mod._watch_publish_api(page)
            assert creator_mod.creator_click_publish(page) is True
            assert _wait_until(
                page, lambda: bool(creator_mod.publish_capture_entries(page))
            ), "未捕获到发布响应"
            assert monitor["requests"], "未监听到发布请求"
            assert "web_api/sns/v2/note" in monitor["requests"][0]["url"]
            assert server.creator_posts() and len(server.creator_posts()) == 1, "必须只点击一次"

            captured = creator_mod.publish_capture_entries(page)
            outcome, note_id, message = creator_mod._response_outcome(captured[0]["body"])
            assert outcome == RESULT_CONFIRMED
            assert len(note_id) == 24
            assert creator_mod._parse_publish_response(captured[0]["body"])[0] is True
        finally:
            browser.close()


def test_creator_success_without_note_id_is_unknown(mock_server):
    server, chromium = mock_server
    with sync_playwright() as p:
        browser, page = _open_page(p, server, chromium, "unknown")
        try:
            monitor = creator_mod._watch_publish_api(page)
            assert creator_mod.creator_click_publish(page) is True
            assert _wait_until(
                page, lambda: bool(creator_mod.publish_capture_entries(page))
            ), "未捕获到发布响应"
            captured = creator_mod.publish_capture_entries(page)
            outcome, note_id, _ = creator_mod._response_outcome(captured[0]["body"])
            assert outcome == RESULT_UNKNOWN
            assert note_id == ""
        finally:
            browser.close()


def test_creator_business_failure_is_failed(mock_server):
    server, chromium = mock_server
    with sync_playwright() as p:
        browser, page = _open_page(p, server, chromium, "fail")
        try:
            monitor = creator_mod._watch_publish_api(page)
            assert creator_mod.creator_click_publish(page) is True
            assert _wait_until(
                page, lambda: bool(creator_mod.publish_capture_entries(page))
            ), "未捕获到发布响应"
            captured = creator_mod.publish_capture_entries(page)
            outcome, _, message = creator_mod._response_outcome(captured[0]["body"])
            assert outcome == RESULT_FAILED
            assert "发布失败" in message
        finally:
            browser.close()


def test_creator_disabled_button_is_not_clicked(mock_server):
    server, chromium = mock_server
    with sync_playwright() as p:
        browser, page = _open_page(p, server, chromium, "disabled")
        try:
            state = creator_mod.creator_publish_state(page)
            assert state["found"] is True
            assert state["disabled"] is True
            assert creator_mod.creator_click_publish(page) is False
            assert server.creator_posts() == []
        finally:
            browser.close()


def test_creator_missing_button_reports_not_found(mock_server):
    server, chromium = mock_server
    with sync_playwright() as p:
        browser, page = _open_page(p, server, chromium, "missing")
        try:
            state = creator_mod.creator_publish_state(page)
            assert state["found"] is False
            assert creator_mod.creator_click_publish(page) is False
            assert server.creator_posts() == []
        finally:
            browser.close()
