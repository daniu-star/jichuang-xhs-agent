"""发布账号解析与账号上下文绑定（身份阻塞项、会话账号画像）。"""

from __future__ import annotations

from typing import Any

from app.config import settings
from app.db import connect, json_dump, json_load, utc_now
from app.services.publishing_ops.config import ACCOUNT_PROFILE_FIELDS, ACCOUNT_READY_STATUSES, PublishError

def account_identity_blockers(account_id: str) -> list[str]:
    """返回目标账号不能用于真实发布的原因；空列表表示身份就绪。

    只做判定，不修改账号数据（重新解析由 accounts.resolve_identity 负责）。
    """
    if not account_id:
        return ["未指定目标账号"]
    # 延迟导入：accounts 依赖 collection/content_gate，避免模块导入期的循环引用。
    from app.services import accounts

    try:
        target = accounts.get_watch_target(account_id)
    except accounts.WatchTargetError as exc:
        return [f"目标账号不可用：{exc}"]
    blockers: list[str] = []
    platform_id = str(target.get("platform_user_id") or "")
    identity_status = str(target.get("identity_status") or "")
    if str(target.get("status") or "active") != "active":
        blockers.append(f"目标账号状态为 {target.get('status')}，不能发布")
    if not platform_id:
        blockers.append(f"目标账号缺少平台用户 ID（identity_status={identity_status or '空'}）")
    elif identity_status not in ACCOUNT_READY_STATUSES:
        blockers.append(
            f"目标账号身份状态为 {identity_status}，需要 verified 或 resolved 才能真实发布"
        )
    return blockers

def resolve_publish_account(account_id: str) -> dict[str, Any]:
    """确定本次发布绑定的账号。

    - 沙盒模式：允许不绑定账号（本地演练不接触真实站点），但明确记录 bound=False；
    - 非沙盒模式：必须绑定账号，且身份就绪，否则拒绝（不启动浏览器/worker）。
    """
    clean = (account_id or "").strip()
    if not clean:
        if settings.sandbox_publish:
            return {
                "account_id": "",
                "bound": False,
                "sandbox": True,
                "reason": "沙盒模式允许不绑定账号（本地演练不接触真实站点）",
                "blockers": [],
            }
        raise PublishError("真实发布必须绑定目标账号：prepare 时传入 account_id")
    blockers = account_identity_blockers(clean)
    if blockers and not settings.sandbox_publish:
        raise PublishError("目标账号身份未就绪，禁止真实发布：" + "；".join(blockers))
    return {
        "account_id": clean,
        "bound": True,
        "sandbox": settings.sandbox_publish,
        "reason": "" if not blockers else "沙盒模式下仅记录身份问题：" + "；".join(blockers),
        "blockers": blockers,
    }

def _write_account_binding(
    session_id: str, account_id: str
) -> dict[str, Any] | None:
    """把账号绑定与快照写回发布会话。

    `publisher.prepare_publish` 的 INSERT 没有带 account 相关列（发布器只管会话本身），
    因此绑定信息在编排层落库：`account_id` 供真实发布前的会话级校验使用，
    `account_profile` 是当时的账号快照，避免账号后续改名/换 ID 后无法追溯。
    """
    if not account_id:
        return None
    from app.services import accounts

    try:
        target = accounts.get_watch_target(account_id)
    except accounts.WatchTargetError:
        return None
    profile = {field: target.get(field) for field in ACCOUNT_PROFILE_FIELDS}
    profile["captured_at"] = utc_now()
    with connect() as conn:
        conn.execute(
            "UPDATE publish_sessions SET account_id = ?, account_profile = ? WHERE id = ?",
            (account_id, json_dump(profile), session_id),
        )
    return profile

def _session_account_profile(session: dict[str, Any]) -> dict[str, Any]:
    raw = session.get("account_profile")
    if isinstance(raw, dict):
        return raw
    value = json_load(raw, {}) if raw else {}
    return value if isinstance(value, dict) else {}

def _write_session_account_profile(
    session_id: str, profile: dict[str, Any]
) -> dict[str, Any]:
    with connect() as conn:
        conn.execute(
            "UPDATE publish_sessions SET account_profile = ?, updated_at = ? WHERE id = ?",
            (json_dump(profile), utc_now(), session_id),
        )
    return profile
