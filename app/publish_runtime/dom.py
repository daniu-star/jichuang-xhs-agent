"""DOM 定位、文本输入、上传与调试截图等页面操作。"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

from app import proc
from app.config import settings

from .common import _log_suppressed_error, _pause

def first_visible(locators):
    """从多个定位器中找到第一个可见的元素"""
    for locator in locators:
        try:
            if locator.count() and locator.first.is_visible():
                return locator.first
        except Exception as exc:  # noqa: BLE001 - 单个定位器失败不影响其他候选
            _log_suppressed_error("first_visible", exc)
            continue
    return None


def _parent_alive(pid: int, token: str = "") -> bool:
    """服务进程是否还活着（同时校验进程创建时间，避免 PID 复用误判）。"""
    if pid <= 0:
        return True
    return proc.alive(pid, token)


class ParentGone(RuntimeError):
    """服务进程已退出：worker 必须立刻收尾，不能继续占用浏览器与账号 Profile。"""


def wait_visible(locators, timeout_ms: int | None = None):
    """5.2.B：先等目标区域出现再动作，避免未加载就连续点击。

    超时上限固定，不会无限等待。
    """
    limit = timeout_ms if timeout_ms is not None else (
        # 沙盒跑在本机模拟页面，机器繁忙时渲染会变慢；给足预算但仍然有限
        6000 if settings.sandbox_publish else 10000
    )
    deadline = time.time() + limit / 1000
    while True:
        found = first_visible(locators)
        if found is not None:
            return found
        if time.time() >= deadline:
            return None
        time.sleep(0.1)


# 结果核对预算：点击发布后页面需要时间渲染成功文案，沙盒 DOM 更快但仍有抖动。
RESULT_CHECK_TIMEOUT_MS_SANDBOX = 8000
RESULT_CHECK_TIMEOUT_MS_REAL = 10000


def wait_publish_result(page, timeout_ms: int | None = None):
    """结果核对：有界轮询「发布成功/发布完成」，超时返回 None（由调用方判 unknown）。

    旧实现点完发布只做一次 first_visible：沙盒把 _pause(3000) 压到 250ms，DOM
    往往还没渲染出成功文案，于是把成功误判成 result_unknown；真实网络下同理。
    这里改成有界等待，但绝不无条件成功——没观测到明确结果时仍由调用方写
    result_unknown（不自动重试，转人工核对）。
    """
    limit = (
        timeout_ms
        if timeout_ms is not None
        else (
            RESULT_CHECK_TIMEOUT_MS_SANDBOX
            if settings.sandbox_publish
            else RESULT_CHECK_TIMEOUT_MS_REAL
        )
    )
    return wait_visible(
        [
            page.get_by_text("发布成功", exact=False),
            page.get_by_text("发布完成", exact=False),
        ],
        timeout_ms=limit,
    )


def click_publish_button(page) -> bool:
    """步骤1：点击首页上的"发布"按钮"""
    candidates = [
        # 导航栏中的发布按钮
        page.locator('a:has-text("发布")'),
        page.get_by_text("发布", exact=True),
        page.locator('[class*="publish"]'),
        page.locator('[class*="create"]'),
        # 浮动发布按钮
        page.locator('.publish-btn'),
        page.locator('.create-btn'),
    ]
    btn = wait_visible(candidates)
    if btn:
        btn.click()
        _pause(page, 1500)
        return True
    return False


def click_upload_image_text(page) -> bool:
    """步骤2：点击顶部工具栏的"上传图文"选项卡"""
    candidates = [
        page.get_by_text("上传图文", exact=True),
        page.locator('text="上传图文"'),
        page.locator('[class*="upload"] >> text="图文"'),
        # tab形式的上传图文
        page.get_by_role("tab", name="上传图文"),
        page.get_by_role("tab", name="发布图文"),
        page.locator('[class*="tab"] >> text="图文"'),
    ]
    tab = wait_visible(candidates)
    if tab:
        tab.click()
        _pause(page, 1200)
        return True
    return False


def upload_images(page, images: list[str]) -> tuple[bool, int]:
    """上传自有图片素材（image_text 发布形态）。

    返回 (是否成功, 实际提交数量)。找不到文件选择框时返回失败，由调用方转人工，
    不会退化成「静默只发文字」——那会与人工确认的内容不一致。
    """
    files = [path for path in images if path and Path(path).exists()]
    if not files:
        return False, 0
    candidates = [
        page.locator('input[type="file"][accept*="image"]'),
        page.locator('input[type="file"]'),
    ]
    target = None
    for candidate in candidates:
        try:
            if candidate.count() > 0:
                target = candidate.first
                break
        except Exception as exc:  # noqa: BLE001 - 探测下一个候选选择器
            _log_suppressed_error("upload_file_input_probe", exc)
            continue
    if target is None:
        return False, 0
    try:
        target.set_input_files(files)
    except Exception as exc:  # noqa: BLE001 - 记账后继续（R14）
        _log_suppressed_error('upload_set_input_files', exc)
        return False, 0
    # 等待缩略图或数量提示出现，最多 10 秒；超时不视为成功
    deadline = time.time() + (4 if settings.sandbox_publish else 10)
    while time.time() < deadline:
        try:
            previews = page.locator('img[src^="blob:"], [class*="preview"] img, [class*="upload"] img')
            if previews.count() >= min(len(files), 3):
                return True, len(files)
        except Exception as exc:  # noqa: BLE001 - 缩略图轮询失败按未就绪处理
            _log_suppressed_error("upload_preview_poll", exc)
        time.sleep(0.2)
    return False, len(files)


def click_text_with_image(page) -> bool:
    """步骤3：点击页面中心的"文字配图"选项"""
    candidates = [
        page.get_by_text("文字配图", exact=True),
        page.locator('text="文字配图"'),
        page.locator('[class*="text-image"]'),
        page.locator('[class*="textImage"]'),
        # 可能是卡片形式
        page.locator('.creator-card >> text="文字配图"'),
        # 可能是选项卡
        page.get_by_role("tab", name="文字配图"),
        page.locator('[class*="tab"] >> text="文字配图"'),
    ]
    btn = wait_visible(candidates)
    if btn:
        btn.click()
        _pause(page, 1500)
        return True
    return False


def type_text_content(page, text: str) -> bool:
    """步骤4：在中间位置输入文字内容"""
    candidates = [
        # contenteditable div（最常见）
        page.locator('[contenteditable="true"]').first,
        page.locator('.ql-editor[contenteditable="true"]').first,
        # textarea
        page.locator('textarea[placeholder*="正文"]'),
        page.locator('textarea[placeholder*="内容"]'),
        page.locator('textarea[placeholder*="文字"]'),
        page.locator('textarea[placeholder*="输入"]'),
        # 通用textarea
        page.locator('textarea').first,
    ]
    editor = wait_visible(candidates)
    if not editor:
        # 尝试点击中间区域后输入
        viewport = page.viewport_size
        if viewport:
            page.click(f"x={viewport['width'] // 2}, y={viewport['height'] // 2}")
            _pause(page, 500)
        editor = first_visible(candidates)

    if not editor:
        return False

    editor.click()
    _pause(page, 300)
    # 清空已有内容：Windows/Linux 用 Control，macOS 用 Meta
    page.keyboard.press("Control+A" if sys.platform != "darwin" else "Meta+A")
    page.keyboard.press("Backspace")
    _pause(page, 200)
    # 逐段输入文字
    page.keyboard.type(text, delay=30)
    _pause(page, 800)
    return True


def click_generate_image(page) -> bool:
    """步骤5：点击页面下端的"生成图片"按钮"""
    candidates = [
        page.get_by_text("生成图片", exact=True),
        page.locator('text="生成图片"'),
        page.locator('button:has-text("生成图片")'),
        page.locator('[class*="generate"] >> text="图片"'),
        page.locator('[class*="create-image"]'),
    ]
    btn = wait_visible(candidates)
    if btn:
        btn.click()
        _pause(page, 3000)  # 等待图片生成
        return True
    return False


def click_write_another(page) -> bool:
    """步骤6：如果文字超出，点击"再写一张"继续"""
    candidates = [
        page.get_by_text("再写一张", exact=True),
        page.locator('text="再写一张"'),
        page.locator('button:has-text("再写一张")'),
        page.locator('[class*="more"] >> text="再写"'),
    ]
    btn = first_visible(candidates)
    if btn:
        btn.click()
        _pause(page, 1500)
        return True
    return False


def click_publish_note(page) -> bool:
    """步骤7：点击"发布笔记"按钮"""
    candidates = [
        page.get_by_text("发布笔记", exact=True),
        page.locator('text="发布笔记"'),
        page.locator('button:has-text("发布笔记")'),
        page.locator('button:has-text("发布")').filter(
            has_text="发布笔记"
        ),
        # 也可以是简单的"发布"按钮
        page.get_by_role("button", name="发布笔记"),
    ]
    btn = wait_visible(candidates)
    if btn:
        btn.click()
        _pause(page, 3000)
        return True
    return False


def fill_title(page, title: str) -> bool:
    """填写标题（如果存在标题输入框）"""
    candidates = [
        page.get_by_placeholder("填写标题会有更多赞哦"),
        page.locator('input[placeholder*="标题"]'),
        page.locator('textarea[placeholder*="标题"]'),
        page.locator('[contenteditable="true"][class*="title"]').first,
    ]
    title_input = wait_visible(candidates)
    if title_input:
        title_input.click()
        title_input.fill(title[:20])
        return True
    return False


def save_debug_snapshot(page, session_dir: Path) -> None:
    """保存调试快照"""
    try:
        page.screenshot(path=str(session_dir / "debug-page.png"), full_page=True)
        debug = {
            "url": page.url,
            "title": page.title(),
            "all_visible_text": page.evaluate(
                "() => document.body.innerText.slice(0, 2000)"
            ),
            "buttons": page.evaluate(
                """() => [...document.querySelectorAll('button, [role="button"], a')].slice(0,50).map(x => ({
                    tag: x.tagName,
                    text: (x.innerText || '').trim().slice(0,60),
                    href: x.href || '',
                    className: String(x.className || '').slice(0,80),
                    visible: x.offsetParent !== null,
                }))"""
            ),
        }
        (session_dir / "debug-page.json").write_text(
            json.dumps(debug, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    except Exception as exc:  # noqa: BLE001 - 调试快照失败不能中断发布
        _log_suppressed_error("save_debug_snapshot", exc, session_dir=session_dir)
