from __future__ import annotations

import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

from app.config import Settings, _clean_cookie_text, settings
from app.connectors.spider_xhs import spider_xhs
from app.db import utc_now
from app.services import secret_store


KEY_COOKIE_NAMES = {
    "web_session",
    "a1",
    "webId",
    "access-token-creator.xiaohongshu.com",
}

LOGIN_NON_TERMINAL = {
    "starting",
    "waiting_login",
    "login_detected",
    "saving_cookie",
}

LOGIN_TERMINAL = {
    "completed",
    "failed",
    "timeout",
}


def _atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(content, encoding="utf-8")
    temp.replace(path)


def _atomic_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(path)


def _parse_cookie_names(raw: str) -> set[str]:
    names: set[str] = set()
    for part in raw.split(";"):
        if "=" not in part:
            continue
        name = part.split("=", 1)[0].strip()
        if name:
            names.add(name)
    return names


def _mask_cookie(raw: str) -> str:
    parts = []
    for part in raw.split(";"):
        if "=" not in part:
            continue
        name, value = part.strip().split("=", 1)
        if len(value) <= 6:
            masked = f"{value[:2]}***"
        else:
            masked = f"{value[:3]}...{value[-3:]}"
        parts.append(f"{name}={masked}")
    return "; ".join(parts[:8])


def _cookie_source_label() -> str:
    direct = os.getenv("XHS_COOKIES", "").strip()
    if direct:
        return "env"
    cookie_file = settings.xhs_cookie_file
    if cookie_file and Path(cookie_file).exists():
        return "file"
    return ""


def get_cookie_status() -> dict[str, Any]:
    """获取当前Cookie配置状态"""
    cookie = settings.xhs_cookies
    configured = bool(cookie)
    names = _parse_cookie_names(cookie) if cookie else set()
    key_present = sorted(names & KEY_COOKIE_NAMES)
    login_dir = settings.xhs_cookie_login_dir
    status_path = login_dir / "status.json"
    login_status = None
    login_browser_running = False
    if status_path.exists():
        try:
            state = json.loads(status_path.read_text(encoding="utf-8"))
            login_status = state
            login_browser_running = state.get("status") in LOGIN_NON_TERMINAL
        except (json.JSONDecodeError, OSError):
            pass
    source = _cookie_source_label()
    # 换机器 / 换 Windows 用户后 DPAPI 解不开：这不是「未登录」，而是登录态
    # 不可用，UI 必须提示重新扫码，否则用户只会看到一句莫名其妙的「未登录」。
    needs_reauth = (
        not configured
        and source == "file"
        and secret_store.secret_text_state(settings.xhs_cookie_file)
        == secret_store.STATE_UNDECRYPTABLE
    )
    return {
        "configured": configured,
        "cookie_source": source,
        "cookie_file": settings.xhs_cookie_file,
        "has_web_session": "web_session" in names,
        "has_access_token_creator": "access-token-creator.xiaohongshu.com" in names,
        "key_cookies": key_present,
        "cookie_length": len(cookie) if cookie else 0,
        "masked_preview": _mask_cookie(cookie) if cookie else "",
        "login_browser_running": login_browser_running,
        "login_status": login_status,
        "needs_reauth": needs_reauth,
        "reattach_hint": "登录态需要重新扫码（本机凭证换用户或机器后无法解密）"
        if needs_reauth
        else "",
    }


def save_cookie(cookies: str) -> dict[str, Any]:
    """手动保存Cookie"""
    cleaned = _clean_cookie_text(cookies)
    if not cleaned:
        raise ValueError("Cookie内容为空或格式不正确")
    # 写入Cookie文件。R3 起文件内容是 dpapi: 密文：Cookie 是本机最高价值的
    # 凭证，明文落盘等于任何能读 data/ 的进程都能接管账号。
    cookie_file = Path(settings.xhs_cookie_file)
    secret_store.write_secret_text(cookie_file, cleaned)
    # 不再把 Cookie 写进 os.environ：环境变量会被所有子进程（含 Node 签名器、
    # Playwright 浏览器进程）继承，等于把凭证广播给本机任意进程。
    # 文件（上一行）已是权威来源，settings.xhs_cookies 在 env 缺失时正好读它；
    # 这里顺手摘掉 .env 可能预置的旧值，避免它覆盖刚保存的新值。
    os.environ.pop("XHS_COOKIES", None)
    # 重置Spider_XHS客户端，强制下次使用新Cookie
    spider_xhs._reset_client()
    # 校验关键Cookie项
    names = _parse_cookie_names(cleaned)
    key_present = sorted(names & KEY_COOKIE_NAMES)
    return {
        "saved": True,
        "key_cookies": key_present,
        "has_web_session": "web_session" in names,
        "has_access_token_creator": "access-token-creator.xiaohongshu.com" in names,
        "message": "Cookie已保存，Spider_XHS客户端已重置",
    }


def _login_payload() -> dict[str, Any]:
    try:
        payload = json.loads(
            (settings.xhs_cookie_login_dir / "payload.json").read_text(encoding="utf-8")
        )
        return payload if isinstance(payload, dict) else {}
    except (OSError, ValueError):
        return {}


def start_login_browser(label: str = "") -> dict[str, Any]:
    """启动Playwright登录浏览器"""
    if not importlib.util.find_spec("playwright"):
        raise RuntimeError("Playwright 尚未安装")
    login_dir = settings.xhs_cookie_login_dir
    status_path = login_dir / "status.json"
    # 检查是否有正在运行的登录浏览器
    if status_path.exists():
        try:
            state = json.loads(status_path.read_text(encoding="utf-8"))
            if state.get("status") in LOGIN_NON_TERMINAL:
                raise RuntimeError("登录浏览器已在运行中")
        except (json.JSONDecodeError, OSError):
            pass
    # 创建运行目录和初始状态
    login_dir.mkdir(parents=True, exist_ok=True)
    _atomic_json(
        login_dir / "payload.json",
        {"started_at": utc_now(), "label": str(label or "").strip()[:80]},
    )
    _atomic_json(
        login_dir / "status.json",
        {
            "status": "starting",
            "message": "正在启动小红书登录浏览器",
            "updated_at": utc_now(),
        },
    )
    # 启动Worker子进程
    log_dir = settings.data_dir / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    stdout = (log_dir / "xhs-cookie-login.out.log").open("a", encoding="utf-8")
    stderr = (log_dir / "xhs-cookie-login.err.log").open("a", encoding="utf-8")
    creation_flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    subprocess.Popen(
        [sys.executable, "-m", "app.xhs_cookie_worker"],
        cwd=settings.root,
        stdout=stdout,
        stderr=stderr,
        creationflags=creation_flags,
        close_fds=True,
    )
    return {
        "started": True,
        "message": "登录浏览器已启动，请在浏览器中完成小红书登录",
    }


def mark_login_account(account_key: str, label: str) -> None:
    """把已保存的采集账号写回登录状态，避免轮询时重复创建快照。"""
    login_dir = settings.xhs_cookie_login_dir
    status_path = login_dir / "status.json"
    state: dict[str, Any] = {}
    if status_path.exists():
        try:
            state = json.loads(status_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            state = {}
    state.update(
        {
            "account_key": str(account_key or "").strip(),
            "account_label": str(label or "").strip()[:80],
            "updated_at": utc_now(),
        }
    )
    _atomic_json(status_path, state)


def get_login_status() -> dict[str, Any]:
    """获取登录浏览器状态"""
    login_dir = settings.xhs_cookie_login_dir
    status_path = login_dir / "status.json"
    if not status_path.exists():
        return {
            "status": "idle",
            "message": "登录浏览器未启动",
            "updated_at": None,
            "terminal": True,
            "cookie_saved": False,
        }
    try:
        state = json.loads(status_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {
            "status": "idle",
            "message": "登录浏览器未启动",
            "updated_at": None,
            "terminal": True,
            "cookie_saved": False,
        }
    payload = _login_payload()
    status = state.get("status", "unknown")
    terminal = status in LOGIN_TERMINAL
    cookie_saved = status == "completed"
    return {
        "status": status,
        "message": state.get("message", ""),
        "updated_at": state.get("updated_at"),
        "terminal": terminal,
        "cookie_saved": cookie_saved,
        "account_label": str(payload.get("label") or state.get("account_label") or ""),
        "account_key": str(state.get("account_key") or ""),
    }
