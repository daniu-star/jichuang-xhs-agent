"""按账号保存浏览器登录 Cookie，供发布账号确认与切换复用。

发布页只能读取到昵称和头像，拿不到平台用户 ID；因此这里用「昵称 + 登录
Cookie 指纹」生成稳定键。Cookie 文件只落在本机 data 目录，不写日志、不返回
给前端，避免把登录态泄漏到页面或接口响应里。
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

from app.config import settings
from app.services import secret_store

LOGGER = logging.getLogger(__name__)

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
    """原子写 JSON：同目录临时文件 → chmod 0600 → 替换。

    任何一步失败都要删掉临时文件：凭证内容即使加密过，残留的 `.tmp` 仍是
    可被同一用户解密的密文，没有任何理由把它留在磁盘上。
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(f"{path.name}.{uuid.uuid4().hex}.tmp")
    try:
        temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        try:
            os.chmod(temp, 0o600)
        except OSError:
            pass
        temp.replace(path)
    except BaseException:
        try:
            temp.unlink(missing_ok=True)
        except OSError:
            pass
        raise


# Cookie 落盘格式 v1：整个 Cookie 列表用 DPAPI 加密成一个 `dpapi:` 字符串，
# 与元数据（采集时间、昵称、头像）同放一个 JSON。加密失败时
# `secret_store.protect` 抛 SecretStoreError，写入直接中断——绝不落明文。
COOKIE_SCHEMA = 1
COOKIE_PAYLOAD_FIELD = "protected"
COOKIE_META_FIELDS = ("captured_at", "creator_name", "creator_avatar")


def atomic_write_cookies(
    path: Path,
    cookies: Iterable[dict[str, Any]],
    *,
    meta: dict[str, Any] | None = None,
) -> None:
    """把 Cookie 列表加密后原子写盘（0600 + 临时名替换）。"""
    clean = _clean_cookies(cookies)
    payload: dict[str, Any] = {"schema": COOKIE_SCHEMA, "cookie_count": len(clean)}
    for field in COOKIE_META_FIELDS:
        value = (meta or {}).get(field)
        if value not in (None, ""):
            payload[field] = value
    payload[COOKIE_PAYLOAD_FIELD] = secret_store.protect(
        json.dumps(clean, ensure_ascii=False)
    )
    _atomic_json(path, payload)


def _load_json_object(path: Path) -> dict[str, Any] | None:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return raw if isinstance(raw, dict) else None


def read_cookie_meta(path: Path) -> dict[str, str]:
    """读 Cookie 文件里的非凭证元数据（采集时间/昵称/头像）。

    v1 密文格式与历史明文快照都把元数据放在顶层，所以两种都能读到；
    返回的字典只含 `COOKIE_META_FIELDS` 中的字符串字段，绝不包含 Cookie 值。
    """
    raw = _load_json_object(path)
    if not raw:
        return {}
    return {
        field: raw[field]
        for field in COOKIE_META_FIELDS
        if isinstance(raw.get(field), str) and raw[field]
    }


def _migrate_plaintext_cookies(
    path: Path, cookies: list[dict[str, Any]], raw: dict[str, Any] | None
) -> None:
    """把历史明文快照就地加密重写（懒迁移）。

    这是 best-effort：只读文件系统、权限不足、DPAPI 不可用都只记一条
    warning，**读到的数据照常返回**。「写不了」不等于「读不到」，否则一次
    迁移失败就会表现成「掉登录」。
    """
    if not cookies:
        return
    meta = {
        field: raw[field]
        for field in COOKIE_META_FIELDS
        if isinstance(raw, dict) and isinstance(raw.get(field), str)
    }
    try:
        atomic_write_cookies(path, cookies, meta=meta)
    except Exception as exc:  # noqa: BLE001 - 迁移失败不得影响读取
        LOGGER.warning(
            "历史明文 Cookie 快照就地加密失败，本次仍按明文使用：%s（%s）",
            path.name,
            type(exc).__name__,
        )
        return
    LOGGER.info("历史明文 Cookie 快照已就地加密：%s", path.name)


def read_cookies(path: Path) -> list[dict[str, Any]]:
    """读 Cookie 文件，兼容历史明文格式。

    支持三种形状：
    - v1：`{"schema":1,"protected":"dpapi:..."}`（当前写入格式）
    - 旧会话快照：`{"cookies":[...]}`（明文列表）
    - 最旧格式：顶层就是明文列表
    读到历史明文时会**顺手**加密重写（懒迁移），这样已装旧版本的机器不必
    停服手工迁移。解密失败返回空列表（fail-closed），调用方拿不到 Cookie
    就不会发起认证请求。
    """
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    if isinstance(raw, list):
        cookies = _clean_cookies(raw)
        _migrate_plaintext_cookies(path, cookies, None)
        return cookies
    if not isinstance(raw, dict):
        return []
    protected = raw.get(COOKIE_PAYLOAD_FIELD)
    if isinstance(protected, str) and protected.strip():
        plain = secret_store.unprotect(protected)
        if not plain:
            return []
        try:
            decoded = json.loads(plain)
        except ValueError:
            return []
        return _clean_cookies(decoded) if isinstance(decoded, list) else []
    legacy = raw.get("cookies")
    if isinstance(legacy, list):
        cookies = _clean_cookies(legacy)
        _migrate_plaintext_cookies(path, cookies, raw)
        return cookies
    return []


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
    atomic_write_cookies(directory / "cookies.json", clean_cookies)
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
    cookie_file = directory / "cookies.json"
    if not cookie_file.exists():
        return None
    try:
        metadata = json.loads((directory / "account.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(metadata, dict):
        return None
    return {
        **metadata,
        "roles": normalise_roles(metadata.get("roles")),
        "cookies": read_cookies(cookie_file),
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
