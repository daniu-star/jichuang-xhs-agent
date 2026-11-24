"""Worker子进程：通过Playwright打开小红书官网，等待用户登录后自动提取Cookie。"""
from __future__ import annotations

import json
import logging
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.config import settings

LOGGER = logging.getLogger(__name__)


XHS_URL = "https://www.xiaohongshu.com"
LOGIN_TIMEOUT_SECONDS = 120  # 120秒
DETECT_INTERVAL_SECONDS = 2
LOGIN_GRACE_SECONDS = 8  # 启动后前8秒不检测，给用户时间看到页面


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def write_status(login_dir: Path, status: str, message: str) -> None:
    payload = {
        "status": status,
        "message": message,
        "updated_at": now(),
    }
    temp = login_dir / "status.tmp"
    temp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    temp.replace(login_dir / "status.json")


def detect_login(context) -> bool:
    """通过Cookie检测用户是否已完成登录——web_session存在且非空即为已登录"""
    try:
        cookies = context.cookies(["https://www.xiaohongshu.com"])
        for c in cookies:
            if c.get("name") == "web_session" and c.get("value", "").strip():
                return True
    except Exception:  # noqa: BLE001 - 读不到 Cookie 只能按未登录处理
        LOGGER.warning("读取登录 Cookie 失败，按未登录处理", exc_info=True)
    return False


def extract_cookies(context) -> str:
    """从Playwright context中提取xiaohongshu.com的Cookie"""
    cookies = context.cookies(["https://www.xiaohongshu.com", "https://creator.xiaohongshu.com"])
    parts = []
    for c in cookies:
        domain = c.get("domain", "")
        if "xiaohongshu.com" in domain:
            parts.append(f"{c['name']}={c['value']}")
    return "; ".join(parts)


def main() -> None:
    from playwright.sync_api import sync_playwright

    login_dir = settings.xhs_cookie_login_dir
    profile_dir = settings.xhs_login_profile_dir
    cookie_file = Path(settings.xhs_cookie_file)

    profile_dir.mkdir(parents=True, exist_ok=True)
    write_status(login_dir, "waiting_login", "请在打开的浏览器中完成小红书登录")

    with sync_playwright() as playwright:
        launch_args: dict[str, Any] = {
            "user_data_dir": str(profile_dir),
            "headless": False,
            "viewport": {"width": 1280, "height": 900},
            "slow_mo": 50,
        }
        if settings.playwright_channel and settings.playwright_channel != "chromium":
            launch_args["channel"] = settings.playwright_channel

        context = playwright.chromium.launch_persistent_context(**launch_args)
        try:
            page = context.pages[0] if context.pages else context.new_page()
            page.goto(XHS_URL, wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(1500)

            # 循环检测登录状态
            start_time = time.time()
            deadline = start_time + LOGIN_TIMEOUT_SECONDS
            logged_in = False
            while time.time() < deadline:
                elapsed = time.time() - start_time
                # 宽限期内不检测，给用户时间看到页面并操作
                if elapsed < LOGIN_GRACE_SECONDS:
                    remaining = int(deadline - time.time())
                    write_status(
                        login_dir,
                        "waiting_login",
                        f"请在浏览器中完成登录（剩余 {remaining} 秒）",
                    )
                    time.sleep(DETECT_INTERVAL_SECONDS)
                    continue
                try:
                    logged_in = detect_login(context)
                except Exception:  # noqa: BLE001 - 轮询检测失败留待下一轮
                    LOGGER.debug("登录轮询检测失败", exc_info=True)
                    logged_in = False
                if logged_in:
                    break
                # 检查页面是否还在（用户可能关闭了标签页）
                try:
                    _ = page.url
                except Exception as exc:
                    LOGGER.debug("登录轮询页面已不可用：%s", type(exc).__name__)
                    write_status(login_dir, "failed", "浏览器页面已关闭")
                    return
                remaining = int(deadline - time.time())
                write_status(
                    login_dir,
                    "waiting_login",
                    f"请在浏览器中完成登录（剩余 {remaining} 秒）",
                )
                time.sleep(DETECT_INTERVAL_SECONDS)

            if not logged_in:
                write_status(login_dir, "timeout", "等待登录超时，请重新启动")
                return

            write_status(login_dir, "login_detected", "已检测到登录成功，正在提取Cookie")
            page.wait_for_timeout(2000)

            # 提取Cookie
            write_status(login_dir, "saving_cookie", "正在提取并保存Cookie")
            cookie_string = extract_cookies(context)

            if not cookie_string:
                write_status(login_dir, "failed", "未能提取到小红书Cookie")
                return

            # 原子写入Cookie文件（DPAPI 密文：明文落盘等于把账号交给任何
            # 能读 data/ 的进程；加密失败抛错，本 worker 直接判定为失败，
            # 绝不降级写明文）。
            from app.services.secret_store import SecretStoreError, write_secret_text

            try:
                write_secret_text(cookie_file, cookie_string)
            except (OSError, SecretStoreError) as exc:
                write_status(
                    login_dir, "failed", f"Cookie 加密保存失败：{type(exc).__name__}"
                )
                return

            # 统计关键Cookie项
            key_names = {"web_session", "a1", "webId", "access-token-creator.xiaohongshu.com"}
            present = set()
            for part in cookie_string.split(";"):
                if "=" in part:
                    present.add(part.split("=", 1)[0].strip())
            found_keys = sorted(present & key_names)

            write_status(
                login_dir,
                "completed",
                f"Cookie已保存（包含 {len(present)} 项，关键项：{', '.join(found_keys) or '无'}）",
            )
            page.wait_for_timeout(3000)

        except Exception as exc:
            write_status(login_dir, "failed", f"浏览器自动化失败：{exc}")
        finally:
            context.close()


if __name__ == "__main__":
    main()
