"""运营者账号（owner accounts）。

`watch_targets` 是选题时观察的同行账号；发布账号是浏览器里登录的 cookie
快照。两者都不是“我现在以谁的身份运营”。本模块只处理运营者账号：风格、
经营简报、浏览器 profile 目录与当前账号选择。
"""

from __future__ import annotations

import json
import re
import uuid
from typing import Any

from app.config import settings
from app.db import connect, json_dump, json_load, row_dict, utc_now

DEFAULT_ACCOUNT_ID = "default"
STYLE_KEYS = ("industry", "domain", "tone", "visual_style", "audience")
PROFILE_KEYS = (
    "long_term_theme",
    "audience",
    "ninety_day_goal",
    "capacity",
    "brand_voice",
    "content_boundaries",
)


def _clean_id(value: str) -> str:
    raw = re.sub(r"[^a-z0-9_-]+", "-", (value or "").strip().lower()).strip("-")
    return raw[:48]


def _account_row(conn, account_id: str):
    return conn.execute(
        """
        SELECT owner_accounts.*, account_profiles.style_json,
               account_profiles.profile_json, account_profiles.profile_dir,
               account_profiles.cookie_ref, account_profiles.updated_at AS profile_updated_at
        FROM owner_accounts
        LEFT JOIN account_profiles ON account_profiles.account_id = owner_accounts.id
        WHERE owner_accounts.id = ?
        """,
        (account_id,),
    ).fetchone()


def _account_dict(row) -> dict[str, Any]:
    data = row_dict(row)
    data["style"] = json_load(data.pop("style_json", "{}"), {})
    data["profile"] = json_load(data.pop("profile_json", "{}"), {})
    data.pop("profile_updated_at", None)
    return data


def _workspace_style() -> dict[str, Any]:
    from app.services.integrations import load_workspace

    style = (load_workspace().get("account_style") or {})
    return {key: str(style.get(key) or "").strip() for key in STYLE_KEYS}


def _global_profile() -> dict[str, Any]:
    with connect() as conn:
        row = conn.execute("SELECT * FROM profiles WHERE id = 1").fetchone()
    if not row:
        return {}
    data = row_dict(row)
    return {key: str(data.get(key) or "").strip() for key in PROFILE_KEYS}


def ensure_default_account() -> dict[str, Any]:
    """确保默认运营者账号存在，并用现有 workspace 风格补齐空风格。

    迁移只建表，不 import 集成配置；这里做一次惰性回填，旧用户升级后无需
    重新填写账号定位。
    """
    with connect() as conn:
        row = _account_row(conn, DEFAULT_ACCOUNT_ID)
        now = utc_now()
        if row is None:
            conn.execute(
                "INSERT INTO owner_accounts"
                " (id, display_name, status, is_default, created_at, updated_at)"
                " VALUES (?, '主账号', 'active', 1, ?, ?)",
                (DEFAULT_ACCOUNT_ID, now, now),
            )
            conn.execute(
                "INSERT INTO account_profiles"
                " (account_id, style_json, profile_json, profile_dir, cookie_ref, updated_at)"
                " VALUES (?, '{}', '{}', ?, '', ?)",
                (DEFAULT_ACCOUNT_ID, str(settings.account_browser_profile(DEFAULT_ACCOUNT_ID)), now),
            )
            row = _account_row(conn, DEFAULT_ACCOUNT_ID)
        current = _account_dict(row)
        style = current.get("style") or {}
        workspace_style = _workspace_style()
        if not any(style.get(key) for key in STYLE_KEYS) and any(
            workspace_style.get(key) for key in STYLE_KEYS
        ):
            conn.execute(
                "UPDATE account_profiles SET style_json = ?, updated_at = ? WHERE account_id = ?",
                (json_dump(workspace_style), now, DEFAULT_ACCOUNT_ID),
            )
        if not current.get("profile"):
            profile = _global_profile()
            if any(profile.get(key) for key in PROFILE_KEYS):
                conn.execute(
                    "UPDATE account_profiles SET profile_json = ?, updated_at = ? WHERE account_id = ?",
                    (json_dump(profile), now, DEFAULT_ACCOUNT_ID),
                )
        if not current.get("profile_dir"):
            conn.execute(
                "UPDATE account_profiles SET profile_dir = ?, updated_at = ? WHERE account_id = ?",
                (str(settings.account_browser_profile(DEFAULT_ACCOUNT_ID)), now, DEFAULT_ACCOUNT_ID),
            )
        row = _account_row(conn, DEFAULT_ACCOUNT_ID)
    return _account_dict(row)


def list_accounts() -> list[dict[str, Any]]:
    ensure_default_account()
    with connect() as conn:
        rows = conn.execute(
            "SELECT id FROM owner_accounts ORDER BY is_default DESC, created_at ASC"
        ).fetchall()
        return [_account_dict(_account_row(conn, row["id"])) for row in rows]


def get_account(account_id: str | None = None) -> dict[str, Any]:
    ensure_default_account()
    account_id = _clean_id(account_id or "") or DEFAULT_ACCOUNT_ID
    with connect() as conn:
        row = _account_row(conn, account_id)
    if row is None:
        raise ValueError("运营者账号不存在")
    return _account_dict(row)


def current_account_id() -> str:
    ensure_default_account()
    from app.services.integrations import load_workspace

    candidate = str(load_workspace().get("current_account_id") or "").strip()
    if candidate:
        try:
            get_account(candidate)
            return candidate
        except ValueError:
            pass
    return DEFAULT_ACCOUNT_ID


def set_current_account(account_id: str) -> dict[str, Any]:
    account = get_account(account_id)
    from app.services.integrations import update_workspace

    update_workspace({"current_account_id": account["id"]})
    return account


def create_account(display_name: str, style: dict[str, Any] | None = None) -> dict[str, Any]:
    name = (display_name or "").strip()[:80]
    if not name:
        raise ValueError("账号名称不能为空")
    account_id = f"acct-{uuid.uuid4().hex[:10]}"
    now = utc_now()
    clean_style = {
        key: str((style or {}).get(key) or "").strip()[:200] for key in STYLE_KEYS
    }
    with connect() as conn:
        conn.execute(
            "INSERT INTO owner_accounts"
            " (id, display_name, status, is_default, created_at, updated_at)"
            " VALUES (?, ?, 'active', 0, ?, ?)",
            (account_id, name, now, now),
        )
        conn.execute(
            "INSERT INTO account_profiles"
            " (account_id, style_json, profile_json, profile_dir, cookie_ref, updated_at)"
            " VALUES (?, ?, '{}', ?, '', ?)",
            (account_id, json_dump(clean_style), str(settings.account_browser_profile(account_id)), now),
        )
    return get_account(account_id)


def update_account(account_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    account = get_account(account_id)
    name = str(payload.get("display_name") or account["display_name"]).strip()[:80]
    status = str(payload.get("status") or account["status"]).strip()[:20]
    style = dict(account.get("style") or {})
    incoming_style = payload.get("style")
    if isinstance(incoming_style, dict):
        for key in STYLE_KEYS:
            if key in incoming_style:
                style[key] = str(incoming_style[key] or "").strip()[:200]
    profile = dict(account.get("profile") or {})
    incoming_profile = payload.get("profile")
    if isinstance(incoming_profile, dict):
        for key in PROFILE_KEYS:
            if key in incoming_profile:
                profile[key] = str(incoming_profile[key] or "").strip()[:500]
    now = utc_now()
    with connect() as conn:
        conn.execute(
            "UPDATE owner_accounts SET display_name = ?, status = ?, updated_at = ? WHERE id = ?",
            (name, status, now, account_id),
        )
        conn.execute(
            "UPDATE account_profiles SET style_json = ?, profile_json = ?, updated_at = ?"
            " WHERE account_id = ?",
            (json_dump(style), json_dump(profile), now, account_id),
        )
    return get_account(account_id)


def account_context(account_id: str | None = None) -> dict[str, Any]:
    account = get_account(account_id or current_account_id())
    style = account.get("style") or {}
    profile = account.get("profile") or {}
    domain = str(style.get("domain") or "").strip()
    industry = str(style.get("industry") or "").strip()
    theme = " · ".join(part for part in (domain, industry) if part)
    return {
        "account_id": account["id"],
        "account_name": account["display_name"],
        "theme": theme or "你的核心主题",
        "domain": domain or theme or "你的领域",
        "industry": industry,
        "audience": str(style.get("audience") or "").strip() or "正在解决具体问题的人",
        "tone": str(style.get("tone") or "").strip() or "朋友式分享",
        "visual_style": str(style.get("visual_style") or "").strip() or "实拍质感",
        "goal": str(profile.get("ninety_day_goal") or "").strip(),
        "boundaries": str(profile.get("content_boundaries") or "").strip(),
        "target_accounts": [],
    }


def style_for(account_id: str | None = None) -> dict[str, Any]:
    return dict(get_account(account_id or current_account_id()).get("style") or {})
