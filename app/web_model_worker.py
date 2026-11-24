from __future__ import annotations

import json
import logging
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.config import settings

LOGGER = logging.getLogger(__name__)


PROVIDERS = {
    "gemini": {
        "url": "https://gemini.google.com/app",
        "editors": [
            "rich-textarea div[contenteditable='true']",
            "div.ql-editor[contenteditable='true']",
            "textarea",
        ],
        "responses": [
            "model-response",
            "[data-test-id='model-response']",
            ".model-response-text",
        ],
        "send": [
            "button[aria-label*='Send message']",
            "button[aria-label*='发送']",
            "button.send-button",
        ],
    },
    "chatgpt": {
        "url": "https://chatgpt.com/",
        "editors": [
            "#prompt-textarea",
            "div.ProseMirror[contenteditable='true']",
            "textarea[placeholder]",
        ],
        "responses": [
            "[data-message-author-role='assistant']",
            "article[data-turn='assistant']",
        ],
        "send": [
            "button[data-testid='send-button']",
            "button[aria-label*='Send prompt']",
            "button[aria-label*='发送']",
        ],
    },
}


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def write_status(
    run_dir: Path,
    status: str,
    message: str,
    platform_url: str = "",
    result: str = "",
) -> None:
    payload = {
        "status": status,
        "message": message,
        "platform_url": platform_url,
        "result": result,
        "updated_at": now(),
    }
    temp = run_dir / "status.tmp"
    temp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    temp.replace(run_dir / "status.json")


def first_visible(page, selectors: list[str]):
    for selector in selectors:
        try:
            locator = page.locator(selector)
            for index in range(min(locator.count(), 5)):
                item = locator.nth(index)
                if item.is_visible():
                    return item
        except Exception as exc:
            LOGGER.debug("选择器可见性探测失败（%s）：%s", selector, type(exc).__name__)
            continue
    return None


def response_locator(page, selectors: list[str]):
    for selector in selectors:
        try:
            locator = page.locator(selector)
            if locator.count():
                return locator
        except Exception as exc:
            LOGGER.debug("选择器计数探测失败（%s）：%s", selector, type(exc).__name__)
            continue
    return page.locator("__jicreate_no_response__")


def cookie_items(provider: str, raw: str) -> list[dict[str, Any]]:
    url = PROVIDERS[provider]["url"]
    result = []
    for part in raw.split(";"):
        if "=" not in part:
            continue
        name, value = part.strip().split("=", 1)
        if name:
            result.append(
                {
                    "name": name,
                    "value": value,
                    "url": url,
                    "secure": True,
                    "sameSite": "Lax",
                }
            )
    return result


def fill_editor(page, editor, prompt: str) -> None:
    editor.click()
    if editor.get_attribute("contenteditable") == "true":
        page.keyboard.press("Control+A")
        page.keyboard.insert_text(prompt)
    else:
        editor.fill(prompt)


def wait_for_answer(page, selectors: list[str], before_count: int, timeout: int) -> str:
    deadline = time.time() + timeout
    last_text = ""
    stable_cycles = 0
    while time.time() < deadline:
        locator = response_locator(page, selectors)
        count = locator.count()
        if count > before_count:
            text = locator.last.inner_text(timeout=5000).strip()
            if len(text) > 20:
                if text == last_text:
                    stable_cycles += 1
                else:
                    stable_cycles = 0
                    last_text = text
                if stable_cycles >= 3:
                    return text
        page.wait_for_timeout(2000)
    raise TimeoutError("等待网页模型回答超时")


def save_debug(page, run_dir: Path) -> None:
    try:
        page.screenshot(path=str(run_dir / "debug-page.png"), full_page=True)
        (run_dir / "debug-page.json").write_text(
            json.dumps(
                {
                    "url": page.url,
                    "title": page.title(),
                    "contenteditables": page.locator("[contenteditable='true']").count(),
                    "buttons": page.locator("button").all_text_contents()[:60],
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
    except Exception:  # noqa: BLE001 - 调试快照失败不影响主流程
        LOGGER.debug("调试快照写入失败", exc_info=True)


def main(run_id: str) -> None:
    from playwright.sync_api import sync_playwright

    run_dir = settings.web_model_runs_dir / run_id
    payload = json.loads((run_dir / "payload.json").read_text(encoding="utf-8"))
    provider = payload["provider"]
    meta = PROVIDERS[provider]
    profile_dir = settings.web_model_profiles_dir / provider
    profile_dir.mkdir(parents=True, exist_ok=True)
    write_status(run_dir, "opening", f"正在打开{provider}网页版")
    with sync_playwright() as playwright:
        launch_args: dict[str, Any] = {
            "user_data_dir": str(profile_dir),
            "headless": settings.web_model_headless,
            "viewport": {"width": 1440, "height": 960},
            "slow_mo": 50,
        }
        if settings.playwright_channel and settings.playwright_channel != "chromium":
            launch_args["channel"] = settings.playwright_channel
        context = playwright.chromium.launch_persistent_context(**launch_args)
        try:
            cookies = cookie_items(provider, settings.web_model_cookies(provider))
            if cookies:
                context.add_cookies(cookies)
            page = context.pages[0] if context.pages else context.new_page()
            page.goto(meta["url"], wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(1800)
            editor = first_visible(page, meta["editors"])
            if not editor:
                write_status(
                    run_dir,
                    "needs_login",
                    "请在打开的浏览器中完成登录；登录后任务会自动继续",
                    page.url,
                )
                login_deadline = time.time() + 600
                while time.time() < login_deadline and not editor:
                    page.wait_for_timeout(2000)
                    editor = first_visible(page, meta["editors"])
                if not editor:
                    raise TimeoutError("等待人工登录超时")

            responses = response_locator(page, meta["responses"])
            before_count = responses.count()
            write_status(run_dir, "submitting", "正在向网页模型提交内容任务", page.url)
            fill_editor(page, editor, payload["prompt"])
            send = first_visible(page, meta["send"])
            if send:
                send.click()
            else:
                editor.press("Enter")
            write_status(run_dir, "waiting_response", "任务已提交，正在等待完整回答", page.url)
            answer = wait_for_answer(
                page,
                meta["responses"],
                before_count,
                settings.web_model_timeout_seconds,
            )
            write_status(
                run_dir,
                "completed",
                "网页模型回答已取得",
                page.url,
                answer,
            )
            page.wait_for_timeout(1500)
        except TimeoutError as exc:
            save_debug(page, run_dir)
            write_status(run_dir, "timeout", str(exc), page.url)
        except Exception as exc:
            if "page" in locals():
                save_debug(page, run_dir)
            write_status(
                run_dir,
                "failed",
                f"网页模型自动化失败：{exc}",
                page.url if "page" in locals() else "",
            )
        finally:
            context.close()


if __name__ == "__main__":
    main(sys.argv[1])
