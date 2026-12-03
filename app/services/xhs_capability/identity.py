"""采集身份就绪判定：只读、不生成、不伪造任何平台凭据（任务书 C3）。

判定依据是 Cookie 里是否同时存在 ``a1`` 与 ``web_session``：

- ``a1``：设备级标识，采集请求签名链依赖它；
- ``web_session``：登录态；缺失时任何采集都会先撞登录失效；
- ``gid``：webprofile 就绪标记；缺失只降级，不阻断（不主动补发 webprofile）。
"""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any

from app.config import settings

REQUIRED_COOKIE_NAMES: tuple[str, ...] = ("a1", "web_session")
OPTIONAL_COOKIE_NAMES: tuple[str, ...] = ("gid", "acw_tc")

_STORE_FILE = "collection_identity.json"
#: 未绑定采集账号时的落盘键：设备态照样持久化，避免“无账号=每次都新设备”。
_DEFAULT_ACCOUNT = "__default__"
_LOCAL_KEYS: tuple[str, ...] = ("dsllt", "p1", "sc", "last_tiga_update_time")


def _normalise_account(account_id: str) -> str:
    return str(account_id or "").strip() or _DEFAULT_ACCOUNT


def _cookie_pairs(cookie_string: str) -> dict[str, str]:
    pairs: dict[str, str] = {}
    for part in str(cookie_string or "").split(";"):
        name, sep, value = part.partition("=")
        if sep and name.strip():
            pairs[name.strip()] = value.strip()
    return pairs


def snapshot() -> dict[str, Any]:
    """返回采集身份是否就绪以及缺什么；不返回任何 Cookie 值。"""
    try:
        pairs = _cookie_pairs(settings.xhs_cookies)
    except Exception as exc:  # noqa: BLE001 - 读取失败要让调用方看到原因
        return {
            "ready": False,
            "state": "unreadable",
            "reason": f"读取 Cookie 失败：{type(exc).__name__}",
            "present": {name: False for name in REQUIRED_COOKIE_NAMES + OPTIONAL_COOKIE_NAMES},
            "missing": list(REQUIRED_COOKIE_NAMES),
        }
    present = {
        name: bool(pairs.get(name))
        for name in REQUIRED_COOKIE_NAMES + OPTIONAL_COOKIE_NAMES
    }
    missing = [name for name in REQUIRED_COOKIE_NAMES if not present[name]]
    ready = not missing
    if ready and present.get("gid"):
        state = "ready"
        reason = "a1 / web_session / gid 均存在"
    elif ready:
        state = "degraded"
        reason = "有 a1 与 web_session，但缺 gid（采集只读可用，webprofile 未就绪）"
    else:
        state = "missing"
        reason = "缺少采集必需 Cookie：" + "、".join(missing)
    return {
        "ready": ready,
        "state": state,
        "reason": reason,
        "present": present,
        "missing": missing,
    }


# --- 设备态持久化（T3.1） ---------------------------------------------------
#
# 这里只持久化 vendored 栈自己生成/使用的设备标识与会话计数，不生成、不补发
# 任何平台证明。目的不是“更像浏览器”，而是让同一 account 的采集身份前后一致：
# 旧实现每次重建 client 都 uuid4 新 device_id，服务端看到的是不断换设备的账号。


def _store_path() -> Path:
    return Path(settings.data_dir) / _STORE_FILE


def _read_store() -> dict[str, dict[str, Any]]:
    path = _store_path()
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    accounts = payload.get("accounts")
    return accounts if isinstance(accounts, dict) else {}


def _write_store(accounts: dict[str, dict[str, Any]]) -> None:
    path = _store_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=path.name, dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump({"accounts": accounts}, handle, ensure_ascii=False, indent=2)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass


def load_device_state(account_id: str) -> dict[str, Any]:
    """读取某个采集账号上次使用的设备态；不存在/损坏时返回空 dict。"""
    return dict(_read_store().get(_normalise_account(account_id)) or {})


def auth_storage(account_id: str) -> dict[str, Any]:
    """把持久化设备态转成 ``XHSPcAuth.from_cookie(..., **storage)`` 的参数。

    vendored 栈在 ``state.__post_init__`` 里分别从 local_storage / session_storage
    读取 dsllt、p1、sc 与 XHS_TAB_DEVICE_ID、XHS_RWP_FINGERPRINT；缺失时它自己
    uuid4 生成。这里只做“原样带回”，不新增任何字段。
    """
    state = load_device_state(account_id)
    if not state:
        return {}
    local = {
        key: state[key]
        for key in _LOCAL_KEYS
        if state.get(key) is not None
    }
    session: dict[str, str] = {}
    if state.get("tab_device_id"):
        session["XHS_TAB_DEVICE_ID"] = str(state["tab_device_id"])
    if state.get("rwp_fingerprint"):
        session["XHS_RWP_FINGERPRINT"] = str(state["rwp_fingerprint"])
    payload: dict[str, Any] = {}
    if local:
        payload["local_storage"] = local
    if session:
        payload["session_storage"] = session
    return payload


def save_device_state(account_id: str, session: Any) -> bool:
    """把 vendored 栈当前设备态写回；``session`` 为 ``PcSessionState`` 或 None。"""
    if session is None:
        return False
    state = {
        "tab_device_id": str(getattr(session, "tab_device_id", "") or ""),
        "rwp_fingerprint": str(getattr(session, "rwp_fingerprint", "") or ""),
        "dsllt": int(getattr(session, "dsllt", 0) or 0),
        "p1": int(getattr(session, "profile_count", 0) or 0),
        "sc": int(getattr(session, "sign_count", 0) or 0),
        "last_tiga_update_time": int(getattr(session, "last_tiga_update_time", 0) or 0),
        "updated_at": _now_iso(),
    }
    accounts = _read_store()
    accounts[_normalise_account(account_id)] = state
    _write_store(accounts)
    return True


def _now_iso() -> str:
    from datetime import datetime, timezone

    return datetime.now(timezone.utc).isoformat()
