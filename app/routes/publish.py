from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.routes.common import *  # noqa: F401,F403
from app.services import recovery_executor


router = APIRouter()


@router.get("/api/publish/workbench")
def publish_workbench():
    """发布中心一屏所需：通道、账号、额度、可发布内容、当前会话。"""
    return publish_center.workbench()


@router.post("/api/jobs/{job_id}/copy/polish")
def job_copy_polish(job_id: int, payload: CopyPolishInput):
    """豆包二次校对：只返回建议，用户确认后才通过 PATCH 写回。"""
    _owned_job(job_id)
    try:
        return publish_center.polish_copy(
            job_id,
            goal=payload.goal,
            preserve_facts=payload.preserve_facts,
        )
    except ValueError as exc:
        raise api_error(400, exc) from exc
    except integrations.IntegrationError as exc:
        raise api_error(400, exc) from exc


@router.get("/api/publish/status")
def publish_status():
    return {
        **publisher_health(),
        "slot": publishing.slot_status(),
        "active_experiment": publishing.get_active_experiment(),
    }


@router.get("/api/publish/preflight")
def publish_preflight():
    """真实发布前置检查：只读，直接说明当前为什么不能（或可以）对外发布。

    与 `/api/publish/gate/{job}` 的区别：gate 针对单条内容做 12 项审查，
    这里回答的是"这台机器现在具不具备真实发布能力"（Cookie、依赖、门禁、沙盒模式）。
    """
    blockers = health.publish_blocking_reasons()
    snapshot = health.readiness_snapshot()
    return {
        "can_publish_for_real": not blockers,
        "blocking_reasons": blockers,
        "mode": snapshot.get("mode"),
        "status": snapshot.get("status"),
        "components": snapshot.get("components", {}),
        "note": "沙盒模式下可以演练发布流程，但不会连接真实小红书站点。",
    }


@router.get("/api/publish/gate/{content_job_id}")
def publish_gate(content_job_id: int, account_id: str = Query(default="")):
    try:
        return content_gate.evaluate(
            content_job_id,
            account_id=account_id,
            visibility_account_id=account_id,
        )
    except content_gate.MissingAssetFiles as exc:
        # 素材文件被手工删掉是用户侧数据不一致，回 409 与可读文案，不要 500。
        raise api_error(409, exc) from exc
    except ValueError as exc:
        raise api_error(404, exc) from exc


@router.get("/api/publish/sessions")
def publish_sessions(
    status: str = Query(default=""), limit: int = Query(default=20, ge=1, le=100)
):
    return publishing.list_sessions(status=status, limit=limit)


@router.get("/api/publish/experiments")
def publish_experiments_list():
    return publishing.list_experiments()


@router.post("/api/publish/experiments")
def publish_experiments_set(payload: PublishExperimentInput):
    try:
        return publishing.set_experiment(
            payload.posts_per_day,
            reason=payload.reason,
            activated_by=payload.activated_by,
            min_interval_minutes=payload.min_interval_minutes,
        )
    except ValueError as exc:
        raise api_error(400, exc) from exc


@router.get("/api/publish/report")
def publish_report(days: int = Query(default=7, ge=1, le=90)):
    return publishing.experiment_report(days=days)


@router.get("/api/publish/recovery")
def publish_recovery_list(
    status: str = Query(default=""),
    session_id: str = Query(default=""),
    limit: int = Query(default=100, ge=1, le=500),
    format: str = Query(default=""),
):
    """复盘回收任务列表。

    默认返回 ``{items, summary}``（含 is_overdue/overdue_seconds 派生字段）；
    ``?format=legacy`` 返回旧版裸数组，给尚未迁移的前端一个版本缓冲。
    """
    if format == "legacy":
        return publishing.list_recovery_tasks(
            status=status, limit=limit, session_id=session_id
        )
    try:
        return publishing.recovery_list(
            status=status, session_id=session_id, limit=limit
        )
    except ValueError as exc:
        raise api_error(400, exc) from exc


def _recovery_error(exc: recovery_executor.RecoveryError) -> JSONResponse:
    """把执行器受控异常转成带 error_type/next_action 的 JSON（而不是笼统 500）。

    R14：受控异常的消息里可能拼着底层异常原文（执行器用 ``f"{type}: {exc}"``
    包装过），这里再过一道 ``client_error_text``：只放行短中文领域消息，
    其余给固定文案；``error_type``/``next_action`` 契约不变。
    """
    LOGGER.warning("回收执行失败：%s", type(exc).__name__, exc_info=exc)
    content = {
        "detail": client_error_text(exc) or "回收执行失败（详情见服务端日志）",
        "error_type": exc.error_type,
    }
    if exc.next_action:
        content["next_action"] = exc.next_action
    if exc.retry_after_seconds:
        content["retry_after_seconds"] = exc.retry_after_seconds
    return JSONResponse(status_code=exc.http_status, content=content)


@router.post(
    "/api/publish/recovery/{session_id}/{window_hours}/attempt", status_code=202
)
def publish_recovery_attempt(session_id: str, window_hours: int):
    """手动触发一次回收尝试；开关/登录态/限流等失败都按契约返回可读错误。"""
    try:
        return recovery_executor.attempt_recovery(session_id, window_hours)
    except recovery_executor.RecoveryError as exc:
        return _recovery_error(exc)


@router.post("/api/publish/recovery/{session_id}/{window_hours}/skip")
def publish_recovery_skip(
    session_id: str, window_hours: int, payload: RecoverySkipInput
):
    """人工跳过某个回收窗口；已 done 的窗口不允许再跳过。"""
    try:
        return publishing.skip_recovery(
            session_id, window_hours, payload.reason, note=payload.note
        )
    except publishing.RecoveryStateError as exc:
        return JSONResponse(
            status_code=409,
            content={
                "detail": client_error_text(exc) or "当前状态不允许该操作（详情见服务端日志）",
                "error_type": "terminal_state",
            },
        )
    except ValueError as exc:
        return JSONResponse(
            status_code=400,
            content={
                "detail": client_error_text(exc) or "请求参数不合法（详情见服务端日志）",
                "error_type": "invalid_request",
            },
        )


@router.post("/api/publish/prepare")
def publish_prepare(payload: PublishPrepareInput):
    try:
        # 跨账号一律按不存在处理：闸门内部不再按「发布账号」过滤任务，
        # 属主校验挡在这一层（发布账号 ≠ 内容任务属主）。
        _owned_job(payload.content_job_id)
        return publishing.prepare(
            payload.content_job_id,
            account_id=payload.account_id,
            mode=payload.mode,
            publish_form=payload.publish_form,
            allow_unbound=payload.browser_account_confirmation,
            account_key=payload.account_key,
        )
    except content_gate.MissingAssetFiles as exc:
        raise api_error(409, exc) from exc
    except ValueError as exc:
        raise api_error(400, exc) from exc
    except RuntimeError as exc:
        raise api_error(409, exc) from exc


@router.get("/api/publish/sessions/{session_id}")
def publish_session_get(session_id: str):
    try:
        return publishing.session_detail(session_id)
    except ValueError as exc:
        raise api_error(404, exc) from exc


@router.get("/api/publish/sessions/{session_id}/screenshot")
def publish_session_screenshot(session_id: str):
    """演练/发布后的页面截图，仅允许读取该会话目录内的文件。"""
    try:
        session = publisher.get_publish_session(session_id)
    except ValueError as exc:
        raise api_error(404, exc) from exc
    raw = str(session.get("screenshot_path") or "").strip()
    if not raw:
        raise HTTPException(status_code=404, detail="当前会话还没有截图")
    root = settings.publish_sessions_dir.resolve()
    path = Path(raw).resolve()
    try:
        path.relative_to(root)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="截图路径不合法") from exc
    if not path.is_file():
        raise HTTPException(status_code=404, detail="截图文件不存在")
    return FileResponse(path)


@router.post("/api/publish/sessions/{session_id}/account")
def publish_session_account(session_id: str, payload: PublishAccountDecisionInput):
    try:
        if payload.decision == "confirm":
            return publishing.confirm_browser_account(session_id, payload.creator_name)
        return publishing.switch_browser_account(session_id)
    except ValueError as exc:
        raise api_error(409, exc) from exc


@router.post("/api/publish/sessions/{session_id}/confirm")
def publish_session_confirm(session_id: str, payload: PublishConfirmInput):
    # 一次性确认口令：未携带 CONFIRM_PUBLISH 时不会触发点击发布
    if payload.confirmation != "CONFIRM_PUBLISH":
        raise HTTPException(status_code=400, detail="确认口令不正确")
    try:
        return publishing.confirm(
            session_id,
            creator_confirmed=payload.creator_confirmed,
            creator_name=payload.creator_name,
        )
    except ValueError as exc:
        raise api_error(409, exc) from exc


@router.post("/api/publish/sessions/{session_id}/cancel")
def publish_session_cancel(session_id: str):
    try:
        return publishing.cancel(session_id)
    except ValueError as exc:
        raise api_error(404, exc) from exc


@router.post("/api/publish/sessions/{session_id}/resolve")
def publish_session_resolve(session_id: str, payload: PublishResolveInput):
    try:
        return publishing.resolve_unknown(
            session_id,
            payload.resolution,
            resolved_by=payload.resolved_by,
            note=payload.note,
        )
    except ValueError as exc:
        raise api_error(400, exc) from exc


@router.post("/api/publish/sessions/{session_id}/recovery")
def publish_session_recovery(session_id: str):
    try:
        return publishing.create_recovery_tasks(session_id)
    except ValueError as exc:
        raise api_error(400, exc) from exc


@router.post("/api/publish/sessions/{session_id}/outcome")
def publish_session_outcome(session_id: str, payload: PublishOutcomeInput):
    try:
        return publishing.record_outcome(
            session_id,
            payload.window_hours,
            payload.counts,
            metrics_source=payload.metrics_source,
            source_tier=payload.source_tier,
            content_id=payload.content_id,
            account_id=payload.account_id,
        )
    except ValueError as exc:
        raise api_error(400, exc) from exc
