"""按账号保存浏览器登录 Cookie，供发布账号确认与切换复用。

发布页只能读取到昵称和头像，拿不到平台用户 ID；因此这里用「昵称 + 登录
Cookie 指纹」生成稳定键。Cookie 文件只落在本机 data 目录，不写日志、不返回
给前端，避免把登录态泄漏到页面或接口响应里。
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

from app.config import settings

COOKIE_FIELDS = (
    "name",
    "value",
    "domain",
    "path",
    "expires",
    "httpOnly",
    "secure",
    "sameSite",
)

ROLE_COLLECTION = "collection"
ROLE_PUBLISH = "publish"
ACCOUNT_ROLES = (ROLE_COLLECTION, ROLE_PUBLISH)


def normalise_roles(value: Any, *, default: Iterable[str] = (ROLE_PUBLISH,)) -> list[str]:
    """把角色元数据收敛成 collection/publish 列表；旧账号默认发布角色。"""
    if isinstance(value, str):
        value = [value]
    roles: list[str] = []
    for item in value or []:
        role = str(item or "").strip().lower()
        if role in ACCOUNT_ROLES and role not in roles:
            roles.append(role)
    if not roles:
        for item in default:
            role = str(item or "").strip().lower()
            if role in ACCOUNT_ROLES and role not in roles:
                roles.append(role)
    return roles


def _root() -> Path:
    return settings.data_dir / "publish_accounts"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _normalise_name(value: str) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()[:100]


def _cookie_session_value(cookies: Iterable[dict[str, Any]]) -> str:
    # a1 是小红书账号的长期标识；web_session 会轮换，不能单独用来判断“同一个账号”。
    by_name = {
        str(cookie.get("name") or ""): cookie
        for cookie in cookies
        if isinstance(cookie, dict)
    }
    for name in ("a1", "webId", "web_session"):
        cookie = by_name.get(name)
        if cookie and str(cookie.get("value") or ""):
            return str(cookie.get("value") or "")
    return ""


def key_for(name: str, cookies: Iterable[dict[str, Any]], *, account_id: str = "") -> str:
    """稳定但不可反推的账号键；优先内部 account_id，其次昵称+Cookie 指纹。"""
    clean_id = str(account_id or "").strip()
    if clean_id and re.fullmatch(r"[A-Za-z0-9_-]{4,80}", clean_id):
        return clean_id
    digest = hashlib.sha256(
        f"{_normalise_name(name)}|{_cookie_session_value(cookies)}".encode("utf-8")
    ).hexdigest()[:20]
    return f"browser-{digest}"


def _clean_cookies(cookies: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    for cookie in cookies:
        if not isinstance(cookie, dict):
            continue
        domain = str(cookie.get("domain") or "")
        if "xiaohongshu.com" not in domain:
            continue
        item = {field: cookie.get(field) for field in COOKIE_FIELDS if field in cookie}
        if not item.get("name"):
            continue
        result.append(item)
    return result


def _atomic_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(f"{path.name}.{uuid.uuid4().hex}.tmp")
    temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    try:
        os.chmod(temp, 0o600)
    except OSError:
        pass
    temp.replace(path)


def save_snapshot(
    name: str,
    avatar: str,
    cookies: Iterable[dict[str, Any]],
    *,
    account_id: str = "",
    roles: Iterable[str] = (ROLE_PUBLISH,),
) -> dict[str, Any]:
    """保存一次登录快照；返回不含 Cookie 值的元数据。"""
    clean_name = _normalise_name(name)
    if not clean_name:
        raise ValueError("账号昵称为空，不能保存登录状态")
    clean_cookies = _clean_cookies(cookies)
    if not clean_cookies:
        raise ValueError("没有可保存的小红书登录 Cookie")
    key = key_for(clean_name, clean_cookies, account_id=account_id)
    directory = _root() / key
    directory.mkdir(parents=True, exist_ok=True)
    existing_roles: list[str] = []
    try:
        existing = json.loads((directory / "account.json").read_text(encoding="utf-8"))
        if isinstance(existing, dict):
            existing_roles = normalise_roles(existing.get("roles"), default=())
    except (OSError, ValueError):
        existing_roles = []
    normalised = normalise_roles(roles, default=())
    merged_roles = normalise_roles([*existing_roles, *normalised], default=(ROLE_PUBLISH,))
    now = _now()
    _atomic_json(directory / "cookies.json", clean_cookies)
    metadata = {
        "key": key,
        "account_id": str(account_id or ""),
        "display_name": clean_name,
        "avatar": str(avatar or ""),
        "cookie_count": len(clean_cookies),
        "roles": merged_roles,
        "updated_at": now,
    }
    _atomic_json(directory / "account.json", metadata)

    index_path = _root() / "index.json"
    try:
        index = json.loads(index_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        index = {}
    if not isinstance(index, dict):
        index = {}
    index[key] = metadata
    _atomic_json(index_path, index)
    return metadata


def load_snapshot(key: str) -> dict[str, Any] | None:
    clean = str(key or "").strip()
    if not clean or not re.fullmatch(r"[A-Za-z0-9_-]{4,80}", clean):
        return None
    directory = _root() / clean
    try:
        metadata = json.loads((directory / "account.json").read_text(encoding="utf-8"))
        cookies = json.loads((directory / "cookies.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(metadata, dict) or not isinstance(cookies, list):
        return None
    return {
        **metadata,
        "roles": normalise_roles(metadata.get("roles")),
        "cookies": _clean_cookies(cookies),
    }


def load_cookie_items(key: str) -> list[dict[str, Any]]:
    snapshot = load_snapshot(key)
    return list(snapshot.get("cookies") or []) if snapshot else []


def list_accounts() -> list[dict[str, Any]]:
    try:
        index = json.loads((_root() / "index.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    if not isinstance(index, dict):
        return []
    items = []
    for value in index.values():
        if not isinstance(value, dict):
            continue
        items.append({**value, "roles": normalise_roles(value.get("roles"))})
    return sorted(items, key=lambda item: str(item.get("updated_at") or ""), reverse=True)


def cookie_string_to_items(cookie_string: str) -> list[dict[str, Any]]:
    """把浏览器导出的 `a=b; c=d` Cookie 串转成快照 Cookie 项。"""
    items: list[dict[str, Any]] = []
    for part in str(cookie_string or "").split(";"):
        if "=" not in part:
            continue
        name, value = part.strip().split("=", 1)
        name = name.strip()
        if not name:
            continue
        items.append(
            {
                "name": name,
                "value": value.strip(),
                "domain": ".xiaohongshu.com",
                "path": "/",
                "httpOnly": False,
                "secure": True,
                "sameSite": "Lax",
            }
        )
    return items
