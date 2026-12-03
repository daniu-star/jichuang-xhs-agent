"""发布会话生命周期：确认、切换账号、取消、未知结果处置。"""

from __future__ import annotations

from typing import Any
import json
from datetime import datetime, timedelta, timezone

from app.config import settings
from app.db import connect, utc_now
from app.services import behavior, publish_accounts, run_context, security_events
from app.services.publisher import cancel_publish, confirm_publish, get_publish_session
from app.services.publishing_ops.accounts_binding import _session_account_profile, _write_session_account_profile, account_identity_blockers
from app.services.publishing_ops.config import LOGGER, PublishError, RESOLUTION_TARGET_STATUS, UNKNOWN_RESOLUTIONS
from app.services.publishing_ops.prepare import _bind_session_run
from app.services.publishing_ops.recovery_tasks import create_recovery_tasks
from app.services.xhs_capability.contracts import RESULT_CONFIRMED, RESULT_FAILED

# 等待人工登录的会话最多占用账号 30 分钟；超时后转 failed，锁由会话终态回收。
WAITING_LOGIN_TIMEOUT_MINUTES = 30

def confirm(
    session_id: str, *, creator_confirmed: bool = False, creator_name: str = ""
) -> dict[str, Any]:
    session = get_publish_session(session_id)
    correlation_id = str(run_context.current().correlation_id or "")
    if not settings.allow_auto_publish:
        security_events.record(
            "publish_rejected",
            account_id=str(session.get("account_id") or ""),
            session_id=session_id,
            action="confirm",
            outcome="blocked",
            detail={"reason": "auto_publish_disabled"},
        )
        raise PublishError(
            "安全模式已关闭自动发布：请下载人工发布包，在手机/网页端由本人完成发布"
        )
    if session.get("mode") == "dry_run":
        raise PublishError("这是演练会话，只用于预览，不能提交真实发布")
    if session["status"] != "ready_for_confirmation":
        LOGGER.warning(
            "发布确认被拒绝 run_id=%s status=%s reason=状态不可确认 correlation_id=%s",
            session_id,
            session["status"],
            correlation_id,
            extra={"run_id": str(session_id), "correlation_id": correlation_id},
        )
        raise PublishError("当前会话尚未到达可确认发布状态")
    # 状态通过后才写 run_id，避免失败请求也产生数据库写入
    correlation_id = _bind_session_run(session_id)["correlation_id"]
    # V2-1-02 兜底：真实发布前再确认一次账号绑定，避免未绑定会话被确认（不会启动 worker）。
    # 浏览器确认过的账号没有 watch target/平台 ID，但用户已亲眼看过头像和昵称；
    # 这类会话以 account_profile.browser_confirmed 作为放行凭据，仍然要求名字一致。
    if not settings.sandbox_publish:
        bound = str(session.get("account_id") or "")
        browser_confirmed = bool(
            _session_account_profile(session).get("browser_confirmed")
        )
        if not bound and not browser_confirmed:
            LOGGER.warning(
                "发布确认被拒绝 run_id=%s reason=未绑定账号 correlation_id=%s",
                session_id,
                correlation_id,
                extra={"run_id": str(session_id), "correlation_id": correlation_id},
            )
            raise PublishError("该发布会话未绑定目标账号，禁止真实发布")
        if bound and not browser_confirmed:
            blockers = account_identity_blockers(bound)
            if blockers:
                LOGGER.warning(
                    "发布确认被拒绝 run_id=%s reason=账号身份未就绪 detail=%s correlation_id=%s",
                    session_id,
                    blockers,
                    correlation_id,
                    extra={"run_id": str(session_id), "correlation_id": correlation_id},
                )
                raise PublishError(
                    "目标账号身份未就绪，禁止真实发布：" + "；".join(blockers)
                )
    # 真实发布必须由用户确认“当前拉起的是我的账号”，且名字与页面读取一致。
    # 放在账号绑定校验之后：未绑定/身份未就绪时仍返回原有错误，不改变既有安全语义。
    if not settings.sandbox_publish:
        actual = str(session.get("creator_name") or "").strip()
        if not actual:
            raise PublishError("尚未读取到创作者账号，不能正式发布；请重新打开浏览器读取账号")
        if not creator_confirmed or creator_name.strip() != actual:
            raise PublishError("请先确认当前登录账号就是目标账号，再提交发布")
    if not settings.sandbox_publish:
        with connect() as conn:
            conn.execute(
                "UPDATE publish_sessions SET account_confirmed_at = ? WHERE id = ?",
                (utc_now(), session_id),
            )
    LOGGER.info(
        "发布确认 run_id=%s sandbox=%s correlation_id=%s",
        session_id,
        settings.sandbox_publish,
        correlation_id,
        extra={"run_id": str(session_id), "correlation_id": correlation_id},
    )
    confirmed = confirm_publish(session_id)
    security_events.record(
        "publish_confirmed",
        account_id=str(session.get("account_id") or ""),
        session_id=session_id,
        action="confirm",
        outcome="ok",
        detail={"creator_confirmed": bool(creator_confirmed)},
    )
    return confirmed

def confirm_browser_account(session_id: str, creator_name: str) -> dict[str, Any]:
    """用户确认浏览器里就是自己的账号后，保存 Cookie 并放行真实发布。

    发布页拿不到平台用户 ID，因此这里不创建 watch target，而是把
    ``browser_confirmed`` 快照写进会话；``confirm`` 见到该标记就跳过平台 ID
    校验，但仍要求确认名字与页面读取到的名字完全一致。
    """
    session = get_publish_session(session_id)
    if session.get("mode") != "live":
        raise PublishError("只有真实发布会话需要确认浏览器账号")
    if session["status"] != "ready_for_confirmation":
        raise PublishError("当前会话尚未到达确认账号状态")
    actual = str(session.get("creator_name") or "").strip()
    if not actual:
        raise PublishError("尚未读取到创作者账号，请等待浏览器登录完成")
    if str(creator_name or "").strip() != actual:
        raise PublishError("确认的账号与浏览器中登录的账号不一致")

    snapshot_path = settings.publish_sessions_dir / session_id / "account_cookies.json"
    # R2-2：会话快照是 DPAPI 密文（v1），统一走 read_cookies 解密，同时兼容
    # 历史明文快照。文件缺失与解密失败给同一条用户可读提示。
    cookies = publish_accounts.read_cookies(snapshot_path)
    if not cookies:
        raise PublishError("浏览器还没有保存登录状态，请稍后重试")
    meta = publish_accounts.read_cookie_meta(snapshot_path)
    avatar = str(meta.get("creator_avatar") or "")
    metadata = publish_accounts.save_snapshot(actual, avatar, cookies)

    current = _session_account_profile(session)
    profile = {
        **current,
        "browser_confirmed": True,
        "cookie_key": metadata["key"],
        "display_name": actual,
        "creator_name": actual,
        "creator_avatar": avatar,
        "identity_status": "verified",
        "identity_source": "creator_browser",
        "captured_at": meta.get("captured_at") or utc_now(),
        "confirmed_at": utc_now(),
    }
    _write_session_account_profile(session_id, profile)
    behavior.log_action(
        session_id,
        "publish",
        "account_confirmed",
        "browser_account",
        target=actual,
        detail={"cookie_key": metadata["key"], "cookie_count": metadata["cookie_count"]},
        run_id=session_id,
    )
    return get_publish_session(session_id)

def switch_browser_account(session_id: str) -> dict[str, Any]:
    """让 worker 保存当前账号 Cookie、清登录态并等待用户登录新账号。"""
    session = get_publish_session(session_id)
    if session.get("mode") != "live":
        raise PublishError("只有真实发布会话可以切换账号")
    if session["status"] != "ready_for_confirmation":
        raise PublishError("当前会话尚未到达可切换账号状态")
    command_path = settings.publish_sessions_dir / session_id / "command.json"
    if command_path.exists():
        raise PublishError("发布指令已经提交，不能再切换账号")
    command_path.parent.mkdir(parents=True, exist_ok=True)
    temp = command_path.with_name(f"{command_path.name}.tmp")
    temp.write_text(
        json.dumps(
            {"action": "switch_account", "issued_at": utc_now()},
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    temp.replace(command_path)
    with connect() as conn:
        conn.execute(
            "UPDATE publish_sessions SET status = 'waiting_login',"
            " account_profile = '{}',"
            " message = '正在保存当前账号，等待登录新账号', updated_at = ? WHERE id = ?",
            (utc_now(), session_id),
        )
    behavior.log_action(
        session_id,
        "publish",
        "account_switch",
        "switch_browser_account",
        target="waiting_login",
        run_id=session_id,
    )
    return get_publish_session(session_id)

def expire_waiting_login_sessions(
    *, timeout_minutes: int = WAITING_LOGIN_TIMEOUT_MINUTES
) -> int:
    """把超时未登录的 waiting_login 会话转成 failed，避免永久占账号与锁。"""
    minutes = max(1, int(timeout_minutes))
    cutoff = (datetime.now(timezone.utc) - timedelta(minutes=minutes)).isoformat()
    expired = 0
    with connect() as conn:
        rows = conn.execute(
            "SELECT id FROM publish_sessions WHERE status = 'waiting_login'"
            " AND COALESCE(updated_at, created_at) < ?",
            (cutoff,),
        ).fetchall()
        for row in rows:
            conn.execute(
                "UPDATE publish_sessions SET status = 'failed',"
                " message = '等待登录超时：请重新发起发布并登录账号',"
                " result_state = ?, resolution_source = 'waiting_login_timeout',"
                " updated_at = ? WHERE id = ?",
                (RESULT_FAILED, utc_now(), row["id"]),
            )
            expired += 1
    if expired:
        LOGGER.warning("回收了 %d 个等待登录超时的发布会话", expired)
    return expired


def cancel(session_id: str) -> dict[str, Any]:
    # 先取会话：不存在时保持既有 404 语义，也避免对未知会话写 run_id
    get_publish_session(session_id)
    binding = _bind_session_run(session_id)
    LOGGER.info(
        "发布会话取消 run_id=%s correlation_id=%s",
        session_id,
        binding["correlation_id"],
        extra={"run_id": binding["run_id"], "correlation_id": binding["correlation_id"]},
    )
    return cancel_publish(session_id)

def resolve_unknown(
    session_id: str,
    resolution: str,
    *,
    resolved_by: str,
    note: str = "",
) -> dict[str, Any]:
    """人工核对结果未知的会话；未确认前系统绝不会自动重发。"""
    correlation_id = str(run_context.current().correlation_id or "")
    if resolution not in UNKNOWN_RESOLUTIONS:
        raise PublishError(f"不支持的处置方式：{resolution}")
    if not (resolved_by or "").strip():
        raise PublishError("必须提供人工核对人")
    session = get_publish_session(session_id)
    if session["status"] != "result_unknown":
        raise PublishError(f"会话状态为 {session['status']}，只有 result_unknown 需要人工核对")
    if session.get("resolution"):
        raise PublishError("该会话已完成人工核对，不能重复处置")
    # 历史会话（迁移前创建）没有 run_id，这里补写，保证人工核对也落在同一条链路
    binding = _bind_session_run(session_id)
    correlation_id = binding["correlation_id"]
    now = utc_now()
    target = RESOLUTION_TARGET_STATUS[resolution]
    # 人工核对同样要落到四态，否则 status=published 而 result_state 仍为 unresolved，
    # 会让账本口径自相矛盾（v30 四态与 status 必须一致）。
    result_state = RESULT_CONFIRMED if resolution == "published" else RESULT_FAILED
    with connect() as conn:
        conn.execute(
            """
            UPDATE publish_sessions
            SET status = ?, resolution = ?, resolved_by = ?, resolved_at = ?,
                resolution_note = ?, message = ?, result_state = ?,
                resolution_source = ?, updated_at = ?
            WHERE id = ?
            """,
            (
                target,
                resolution,
                resolved_by.strip(),
                now,
                note,
                f"人工核对：{resolution}",
                result_state,
                "manual_verification",
                now,
                session_id,
            ),
        )
    behavior.log_action(
        session_id,
        "publish",
        "human_takeover",
        "resolve_unknown",
        target=resolution,
        detail={"resolved_by": resolved_by, "note": note},
        run_id=session_id,
        correlation_id=correlation_id,
    )
    LOGGER.info(
        "发布结果人工核对 run_id=%s resolution=%s resolved_by=%s correlation_id=%s",
        session_id,
        resolution,
        resolved_by,
        correlation_id,
        extra={"run_id": str(session_id), "correlation_id": correlation_id},
    )
    result = get_publish_session(session_id)
    if resolution == "published":
        create_recovery_tasks(session_id)
    return result
