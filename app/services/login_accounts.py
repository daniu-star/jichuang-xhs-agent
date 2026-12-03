"""采集/发布账号池：复用发布账号的 Cookie 快照，按角色隔离职责。

账号快照仍存放在 data/publish_accounts，不复制登录态；采集账号只是把某个
快照的 Cookie 写入全局采集 Cookie 文件，发布账号则由发布中心显式选择。
"""
from __future__ import annotations

from typing import Any, Iterable

from app.config import settings
from app.services import integrations, publish_accounts, xhs_cookie


def _items() -> list[dict[str, Any]]:
    return publish_accounts.list_accounts()


def _find(key: str) -> dict[str, Any] | None:
    return publish_accounts.load_snapshot(key)


def _require(key: str, role: str, *, blocked_key: str = "") -> dict[str, Any]:
    clean = str(key or "").strip()
    if not clean:
        raise ValueError("请选择账号")
    snapshot = _find(clean)
    if not snapshot:
        raise ValueError("账号不存在，请刷新账号列表")
    if blocked_key and snapshot["key"] == blocked_key:
        raise ValueError("采集与发布不能使用同一账号，请分别选择")
    if role not in publish_accounts.normalise_roles(snapshot.get("roles")):
        raise ValueError("该账号没有此用途权限")
    return snapshot


def _active(key: str) -> dict[str, Any] | None:
    clean = str(key or "").strip()
    if not clean:
        return None
    return publish_accounts.load_snapshot(clean)


def list_pool() -> dict[str, Any]:
    workspace = integrations.load_workspace()
    collection_key = str(workspace.get("collection_account_key") or "")
    publish_key = str(workspace.get("default_publish_account_key") or "")
    items = _items()
    for item in items:
        item["is_collection"] = item.get("key") == collection_key
        item["is_publish"] = item.get("key") == publish_key
    return {
        "items": items,
        "collection_key": collection_key,
        "publish_key": publish_key,
        "collection_label": (_active(collection_key) or {}).get("display_name", ""),
        "publish_label": (_active(publish_key) or {}).get("display_name", ""),
    }


def set_collection(key: str) -> dict[str, Any]:
    publish_key = str(integrations.load_workspace().get("default_publish_account_key") or "")
    snapshot = _require(
        key, publish_accounts.ROLE_COLLECTION, blocked_key=publish_key
    )
    cookies = snapshot.get("cookies") or []
    cookie_string = "; ".join(
        f"{item.get('name')}={item.get('value')}"
        for item in cookies
        if item.get("name")
    )
    xhs_cookie.save_cookie(cookie_string)
    integrations.update_workspace({"collection_account_key": snapshot["key"]})
    return {
        "key": snapshot["key"],
        "display_name": snapshot.get("display_name", ""),
        "cookie_count": len(cookies),
        "message": "采集账号已切换",
    }


def set_default_publish(key: str) -> dict[str, Any]:
    collection_key = str(integrations.load_workspace().get("collection_account_key") or "")
    snapshot = _require(
        key, publish_accounts.ROLE_PUBLISH, blocked_key=collection_key
    )
    integrations.update_workspace({"default_publish_account_key": snapshot["key"]})
    return {
        "key": snapshot["key"],
        "display_name": snapshot.get("display_name", ""),
        "message": "默认发布账号已设置",
    }


def import_cookie_snapshot(
    label: str,
    cookie_string: str,
    *,
    roles: Iterable[str] = (publish_accounts.ROLE_COLLECTION,),
) -> dict[str, Any]:
    clean_label = str(label or "").strip()
    if not clean_label:
        raise ValueError("请填写账号名称")
    items = publish_accounts.cookie_string_to_items(cookie_string)
    if not items:
        raise ValueError("没有可保存的小红书 Cookie")
    metadata = publish_accounts.save_snapshot(
        clean_label, "", items, roles=roles
    )
    return metadata


def collection_login_status() -> dict[str, Any]:
    """只读轮询登录浏览器状态：不写快照、不改激活账号（副作用拆到 confirm）。"""
    return xhs_cookie.get_login_status()


def finalize_collection_login() -> dict[str, Any]:
    """登录浏览器完成后，把全局 Cookie 保存为采集快照并立即启用。"""
    status = xhs_cookie.get_login_status()
    if status.get("status") != "completed":
        return status
    label = str(status.get("account_label") or "采集账号").strip() or "采集账号"
    existing_key = str(status.get("account_key") or "").strip()
    if existing_key and publish_accounts.load_snapshot(existing_key):
        return {
            **status,
            "account_key": existing_key,
            "account_label": label,
            "activated": True,
            "message": "采集账号已保存并切换",
        }
    cookie_string = settings.xhs_cookies
    if not cookie_string:
        return {**status, "activated": False, "message": "登录已完成，但未读到 Cookie"}
    metadata = import_cookie_snapshot(
        label, cookie_string, roles=(publish_accounts.ROLE_COLLECTION,)
    )
    set_collection(metadata["key"])
    xhs_cookie.mark_login_account(metadata["key"], label)
    return {
        **status,
        "account_key": metadata["key"],
        "account_label": label,
        "activated": True,
        "message": "采集账号已保存并切换",
    }
