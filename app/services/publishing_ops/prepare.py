"""发布会话准备：闸门 → 灰度 → 预算 → 锁 → 启动浏览器（含锁释放与状态回填）。"""

from __future__ import annotations

from typing import Any

from app.config import settings
from app.db import connect
from app.services import behavior, content_gate, publish_accounts, run_context, security_events
from app.services.publisher import fail_session, prepare_publish
from app.services.xhs_capability import gate as capability_gate
from app.services.publishing_ops.accounts_binding import _write_account_binding, resolve_publish_account
from app.services.publishing_ops.config import GRAY_MODES, LOGGER, PublishError
from app.services.publishing_ops.experiments import slot_status

# --- 4.5 发布会话编排 -----------------------------------------------------


def _release_finished_publish_locks() -> int:
    """清掉对应会话已「终态结束」的发布锁，避免历史锁阻塞新任务。

    旧实现把所有不在 ACTIVE 列表里的状态都当成已结束，waiting_login /
    paused_login / result_unknown 也会被提前删锁，导致同一账号并发发布。
    """
    released = 0
    with connect() as conn:
        rows = conn.execute(
            "SELECT lock_key, task_id FROM task_locks WHERE task_type = 'publish'"
        ).fetchall()
        for row in rows:
            session = conn.execute(
                "SELECT status FROM publish_sessions WHERE id = ?", (row["task_id"],)
            ).fetchone()
            if session and str(session["status"]) not in content_gate.FINISHED_SESSION_STATUSES:
                continue
            conn.execute(
                "DELETE FROM task_locks WHERE lock_key = ?", (row["lock_key"],)
            )
            released += 1
    return released

def _bind_session_run(session_id: str) -> dict[str, str]:
    """把一次发布绑定成可追踪的 run：``publish_sessions.run_id`` = 会话 ID。

    run_id 复用会话 ID 而不是另生成 UUID：动作日志、截图目录、状态文件本来就
    以会话 ID 命名，同一个值才能从任意一处反查发布会话（V2-5-02 第 3 条）。
    """
    correlation_id = str(run_context.current().correlation_id or "")
    with connect() as conn:
        conn.execute(
            "UPDATE publish_sessions SET run_id = ? WHERE id = ?",
            (str(session_id), session_id),
        )
    LOGGER.info(
        "发布会话绑定链路 run_id=%s correlation_id=%s",
        session_id,
        correlation_id,
        extra={"run_id": str(session_id), "correlation_id": correlation_id},
    )
    return {"run_id": str(session_id), "correlation_id": correlation_id}

def prepare(
    content_job_id: int,
    *,
    account_id: str = "",
    mode: str = "live",
    publish_form: str = "",
    allow_unbound: bool = False,
    account_key: str = "",
) -> dict[str, Any]:
    """闸门 → 灰度 → 预算 → 锁 → 启动发布会话；任何一项不通过都不启动浏览器。

    ``mode="dry_run"`` 只填表、截图，不点最终发布，也不消耗当日发布档位；
    ``mode="live"`` 默认必须绑定身份就绪的账号。``allow_unbound=True`` 时允许
    先启动浏览器、由用户在手机预览里确认“是不是这个账号”，确认后才真正发布；
    此时内容闸门用预览口径（不预先要求账号/Cookie），发布确认阶段再做校验。
    频率档位是保护真实账号的手段，沙盒模式不访问真实站点，因此不施放档位限制，
    但内容级闸门（含重复发布）在沙盒下同样强制。
    """
    if mode not in ("dry_run", "live"):
        raise PublishError("未知的发布模式")
    if mode == "live" and not settings.allow_auto_publish:
        security_events.record(
            "publish_rejected",
            account_id=account_id,
            action="prepare",
            outcome="blocked",
            detail={"reason": "auto_publish_disabled", "mode": mode, "job_id": content_job_id},
        )
        raise PublishError(
            "安全模式已关闭自动发布：请下载人工发布包，在手机/网页端由本人完成发布"
        )
    if publish_form not in ("", "image_text", "image_only"):
        raise PublishError("视频发布尚未支持，只能选择图文或纯图")
    correlation_id = str(run_context.current().correlation_id or "")
    if settings.gray_mode not in GRAY_MODES:
        LOGGER.warning(
            "发布会话被阻断 content_job_id=%s reason=未知灰度模式 correlation_id=%s",
            content_job_id,
            correlation_id,
            extra={"correlation_id": correlation_id},
        )
        raise PublishError(f"未知的灰度模式：{settings.gray_mode}")
    if settings.gray_mode == "readonly" and mode == "live":
        LOGGER.warning(
            "发布会话被阻断 content_job_id=%s reason=只读灰度 correlation_id=%s",
            content_job_id,
            correlation_id,
            extra={"correlation_id": correlation_id},
        )
        raise PublishError("只读灰度期间只能演练，不能正式发布")
    # 演练（dry_run）只填表截图、不点击发布，允许沿用本机已登录浏览器，不应被
    # Creator Cookie 检查挡住（T2.3 验收时 dry_run 因只对 live 放行而不可达）。
    unbound_browser = bool(
        mode in {"dry_run", "live"} and allow_unbound and not account_id.strip()
    )
    saved_account_key = str(account_key or "").strip() if unbound_browser else ""
    if saved_account_key:
        saved_snapshot = publish_accounts.load_snapshot(saved_account_key)
        if saved_snapshot is None:
            raise PublishError("选择的已保存账号不存在，请刷新后重新选择")
        if not saved_snapshot.get("cookies"):
            raise PublishError("选择的已保存账号登录状态不完整，请重新登录后选择")
    if mode == "live" and not unbound_browser:
        binding = resolve_publish_account(account_id)
        account_id = binding["account_id"] or account_id
    else:
        binding = {
            "account_id": account_id,
            "bound": bool(account_id),
            "sandbox": settings.sandbox_publish,
            "reason": (
                "演练预览：沿用本机已登录浏览器，不提交发布"
                if unbound_browser and mode == "dry_run"
                else (
                    "启动浏览器后由用户确认账号"
                    if unbound_browser
                    else "演练模式不校验账号身份"
                )
            ),
            "blockers": [],
        }
    gate = content_gate.evaluate(
        content_job_id,
        account_id=account_id,
        preview=(mode == "dry_run" or unbound_browser),
        publish_form=publish_form,
        allow_unbound=unbound_browser,
    )
    content_gate.record_gate_result(gate)
    if not gate["can_publish"]:
        LOGGER.warning(
            "发布会话被阻断 content_job_id=%s reason=闸门未通过 blocking=%s correlation_id=%s",
            content_job_id,
            [item.get("key") for item in gate["blocking"]],
            correlation_id,
            extra={"correlation_id": correlation_id},
        )
        raise PublishError(
            "发布前检查未通过：" + "；".join(item["detail"] for item in gate["blocking"])
        )
    # 能力层：未关闭的风控/冷却期间不允许继续自动发布（任务书 C2/T2.4）。
    # 这里只拦真实发布；dry_run 预览与沙盒演练不触发真实平台请求。
    if not settings.sandbox_publish and mode != "dry_run":
        risk = capability_gate.check_publish_gate(account_id=account_id)
        if risk.blocked:
            LOGGER.warning(
                "发布会话被风控账本阻断 content_job_id=%s account_id=%s detail=%s correlation_id=%s",
                content_job_id,
                account_id,
                risk.details.get("risk", {}),
                correlation_id,
                extra={"correlation_id": correlation_id},
            )
            raise PublishError("风控未关闭，已阻止发布：" + risk.reason)
    slot = slot_status()
    # 账号还没确认时没有稳定的 account_id，先不做频率/预算判定；确认账号后再发布。
    frequency_enforced = (
        not settings.sandbox_publish and mode == "live" and not unbound_browser
    )
    if frequency_enforced and not slot["allowed"]:
        LOGGER.warning(
            "发布会话被阻断 content_job_id=%s reason=档位不允许 detail=%s correlation_id=%s",
            content_job_id,
            slot["reason"],
            correlation_id,
            extra={"correlation_id": correlation_id},
        )
        raise PublishError(f"发布档位不允许：{slot['reason']}")
    # 5.2.A：同一账号同一时间只允许一个主任务；任务级预算单独计算
    _release_finished_publish_locks()
    budget = behavior.daily_budget_status("publish", account_id)
    if not budget["allowed"] and frequency_enforced:
        LOGGER.warning(
            "发布会话被阻断 content_job_id=%s reason=预算不允许 detail=%s correlation_id=%s",
            content_job_id,
            budget["reason"],
            correlation_id,
            extra={"correlation_id": correlation_id},
        )
        raise PublishError(f"发布任务预算不允许：{budget['reason']}")
    lock = behavior.acquire_task_lock("publish", account_id, f"pending-{content_job_id}")
    try:
        session = prepare_publish(
            content_job_id,
            account_id=account_id,
            mode=mode,
            publish_form=gate.get("publish_form") or "image_text",
            allow_unbound=unbound_browser,
            account_key=saved_account_key,
        )
    except Exception as exc:
        behavior.release_task_lock("publish", account_id, f"pending-{content_job_id}")
        LOGGER.warning(
            "发布会话创建失败 content_job_id=%s error=%s correlation_id=%s",
            content_job_id,
            f"{type(exc).__name__}: {exc}",
            correlation_id,
            extra={"correlation_id": correlation_id},
        )
        raise
    behavior.release_task_lock("publish", account_id, f"pending-{content_job_id}")
    behavior.acquire_task_lock("publish", account_id, session["id"])
    # 锁已获取：后续任一步失败都必须显式释放，否则锁会挂到 TTL 到期
    # （30 分钟），并与全局单活跃闸门联动成死锁。
    try:
        with connect() as conn:
            conn.execute(
                "UPDATE publish_sessions SET mode = ? WHERE id = ?",
                (mode, session["id"]),
            )
        session["mode"] = mode
        run_binding = _bind_session_run(session["id"])
        behavior.log_action(
            session["id"],
            "publish",
            "prepare",
            "gate_passed",
            account_id=account_id,
            target=f"job-{content_job_id}",
            detail={
                "content_hash": gate["content_hash"],
                "slot": slot,
                "gray_mode": settings.gray_mode,
                "sandbox": settings.sandbox_publish,
                "lock": lock,
                "budget": budget,
            },
            run_id=run_binding["run_id"],
            correlation_id=run_binding["correlation_id"],
        )
        LOGGER.info(
            "发布会话已创建 run_id=%s content_job_id=%s account_id=%s sandbox=%s correlation_id=%s",
            session["id"],
            content_job_id,
            account_id,
            settings.sandbox_publish,
            run_binding["correlation_id"],
            extra={
                "run_id": run_binding["run_id"],
                "correlation_id": run_binding["correlation_id"],
            },
        )
        profile = _write_account_binding(session["id"], account_id)
        session["account_binding"] = {
            "account_id": binding["account_id"],
            "bound": binding["bound"],
            "identity_blockers": binding["blockers"],
            "reason": binding["reason"],
            "profile": profile,
        }
        session["run_id"] = run_binding["run_id"]
        session["correlation_id"] = run_binding["correlation_id"]
        session["slot"] = slot
        session["frequency_enforced"] = frequency_enforced
        session["sandbox"] = settings.sandbox_publish
        session["gray_mode"] = settings.gray_mode
        security_events.record(
            "publish_session_started",
            account_id=account_id,
            session_id=session["id"],
            action="prepare",
            outcome="ok",
            detail={"job_id": content_job_id, "mode": mode, "publish_form": publish_form},
        )
        return session
    except BaseException:
        behavior.release_task_lock("publish", account_id, session["id"])
        # 会话行已经写库了：不置终态就会永久占用「全局单活跃会话」闸门，
        # 之后所有发布都会以「已有发布会话正在运行」失败（用户只能重启）。
        # 收尾统一走 publisher.fail_session()（R3 运行时组的恢复入口），
        # 保证 error_stage/failure_code 口径与自动恢复完全一致。
        try:
            fail_session(
                session["id"],
                "发布会话准备失败，已自动关闭，请重新发起发布",
                stage="prepare",
                failure_code="prepare_failed",
            )
        except Exception:  # noqa: BLE001 - 清理失败不能盖住原始异常
            LOGGER.warning("发布会话准备失败后置终态也失败：%s", session.get("id"))
        raise
