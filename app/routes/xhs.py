from __future__ import annotations

from fastapi import APIRouter

from app.routes.common import *  # noqa: F401,F403
from app.services.xhs_capability import gate as capability_gate

router = APIRouter()


def _collection_gate(task_type: str = "collect"):
    decision = capability_gate.check_collection_gate(task_type=task_type)
    if decision.blocked:
        raise api_error(409, RuntimeError(decision.reason))
    return decision


def _login_gate():
    decision = capability_gate.check_login_gate()
    if decision.blocked:
        raise api_error(409, RuntimeError(decision.reason))
    return decision


@router.get("/api/xhs/status")
def xhs_status():
    return spider_xhs.status()


@router.get("/api/xhs/cookie")
def xhs_cookie_get():
    return get_cookie_status()


@router.put("/api/xhs/cookie")
def xhs_cookie_put(payload: XhsCookieInput):
    try:
        return save_cookie(payload.cookies)
    except ValueError as exc:
        raise api_error(400, exc) from exc


@router.post("/api/xhs/cookie/login")
def xhs_cookie_login():
    _login_gate()
    try:
        return start_login_browser()
    except RuntimeError as exc:
        raise api_error(409, exc) from exc


@router.get("/api/xhs/cookie/login/status")
def xhs_cookie_login_status():
    return get_login_status()


@router.get("/api/login-accounts")
def login_accounts_list():
    return login_accounts.list_pool()


@router.put("/api/login-accounts/collection")
def login_accounts_set_collection(payload: LoginAccountInput):
    try:
        return login_accounts.set_collection(payload.key)
    except ValueError as exc:
        raise api_error(400, exc) from exc


@router.put("/api/login-accounts/publish")
def login_accounts_set_publish(payload: LoginAccountInput):
    try:
        return login_accounts.set_default_publish(payload.key)
    except ValueError as exc:
        raise api_error(400, exc) from exc


@router.post("/api/login-accounts/collection/login")
def login_accounts_start_login(payload: LoginAccountCreateInput):
    _login_gate()
    try:
        return start_login_browser(payload.label)
    except RuntimeError as exc:
        raise api_error(409, exc) from exc


@router.get("/api/login-accounts/collection/login/status")
def login_accounts_login_status():
    try:
        return login_accounts.collection_login_status()
    except ValueError as exc:
        raise api_error(400, exc) from exc


@router.post("/api/login-accounts/collection/login/confirm")
def login_accounts_confirm_login():
    """登录完成后显式确认：保存 Cookie 快照并切换采集账号（写操作只走 POST）。"""
    _login_gate()
    try:
        return login_accounts.finalize_collection_login()
    except ValueError as exc:
        raise api_error(400, exc) from exc


@router.post("/api/xhs/search")
def xhs_search(payload: XhsSearchInput):
    # 闸门必须在 try 之外：它抛的是 HTTPException(409)，不能被下面的 502 兜底吞掉。
    _collection_gate("search")
    try:
        return collect_signals(
            {
                "keyword": payload.keyword,
                "limit": payload.limit,
                "sort": payload.sort,
            }
        )
    except CollectionInputError as exc:
        raise api_error(400, exc) from exc
    except RuntimeError as exc:
        raise api_error(409, exc) from exc
    except Exception as exc:
        raise api_error(502, exc, prefix="小红书连接失败") from exc


@router.post("/api/xhs/collect")
def xhs_collect(payload: XhsCollectInput):
    _collection_gate("collect")
    try:
        result = collect_signals(payload.model_dump())
        run_id = str((result.get("run") or {}).get("id") or "")
        if AUTO_VISUAL_ANALYSIS and run_id:
            # 采集接口只负责触发；VLM 在后台跑，页面用轮询拿状态。
            visual_summary.start_analysis(run_id)
        return result
    except CollectionInputError as exc:
        raise api_error(400, exc) from exc
    except RuntimeError as exc:
        raise api_error(409, exc) from exc
    except Exception as exc:
        raise api_error(502, exc, prefix="小红书组合采集失败") from exc


@router.post("/api/xhs/users/search")
def xhs_users_search(payload: XhsUserSearchInput):
    """按用户搜索；精准模式只把昵称/小红书号完全命中的结果排到前面。"""
    _collection_gate("search")
    try:
        items = spider_xhs.search_users(payload.query, payload.limit)
        query = payload.query.strip().lower()
        for item in items:
            exact = query in {
                str(item.get("nickname") or "").strip().lower(),
                str(item.get("red_id") or "").strip().lower(),
                str(item.get("user_id") or "").strip().lower(),
            }
            item["match"] = "exact" if exact else "related"
        if payload.mode == "exact":
            items.sort(key=lambda item: 0 if item.get("match") == "exact" else 1)
        return {
            "items": items,
            "mode": payload.mode,
            "query": payload.query,
            "exact_count": sum(1 for item in items if item.get("match") == "exact"),
            "note": (
                "平台只按关键词检索用户；精准模式优先展示昵称/小红书号完全一致的结果，"
                "不保证一定存在完全匹配。"
            ),
        }
    except RuntimeError as exc:
        raise api_error(409, exc) from exc
    except Exception as exc:
        raise api_error(502, exc, prefix="小红书用户搜索失败") from exc


@router.post("/api/trends/tasks")
def trends_task_create(payload: TrendTaskInput):
    try:
        created = create_task(payload.model_dump())
    except TrendConfigError as exc:
        raise api_error(400, exc) from exc
    return created


@router.post("/api/trends/tasks/{run_id}/run")
def trends_task_run(run_id: str):
    try:
        return run_task(run_id)
    except RuntimeError as exc:
        raise api_error(409, exc) from exc
    except ValueError as exc:
        raise api_error(404, exc) from exc
    except Exception as exc:
        raise api_error(502, exc, prefix="热点采集失败") from exc


@router.post("/api/trends/tasks/{run_id}/ingest")
def trends_task_ingest(run_id: str, payload: TrendIngestInput):
    try:
        return ingest_notes(
            run_id,
            payload.notes,
            source="manual",
            window_minutes=payload.window_minutes,
            captured_at=payload.captured_at,
        )
    except ValueError as exc:
        raise api_error(404, exc) from exc


@router.post("/api/trends/score")
def trends_score(payload: TrendScoreInput):
    return compute_trend_scores(
        window_minutes=_resolve_window(payload),
        observation_window=payload.observation_window or None,
        snapshot_bucket_minutes=payload.snapshot_bucket_minutes,
        keywords=payload.keywords,
        account_theme=payload.account_theme,
        own_topics=payload.own_topics,
    )


@router.get("/api/trends/summary")
def trends_summary(
    window_minutes: int = Query(default=1440, ge=1, le=10080),
    observation_window: str = Query(default=""),
    snapshot_bucket_minutes: int = Query(default=1440, ge=1),
):
    return daily_summary(
        window_minutes=window_minutes,
        observation_window=observation_window or None,
    )


@router.get("/api/trends/templates")
def trends_templates(status: str = Query(default=""), limit: int = Query(default=50, ge=1, le=200)):
    try:
        return {"items": list_template_candidates(status=status, limit=limit)}
    except ValueError as exc:
        raise api_error(400, exc) from exc


@router.get("/api/trends")
def trends_list(
    tier: str = Query(default=""),
    window_minutes: int = Query(default=1440, ge=1, le=10080),
    observation_window: str = Query(default=""),
    snapshot_bucket_minutes: int = Query(default=1440, ge=1),
    limit: int = Query(default=50, ge=1, le=200),
):
    """候选列表。

    显式传 `observation_window`（24h/72h/7d）时走 V2 窗口契约：返回
    `{items, reason, observation_window, ...}`，只有落在业务窗口内的内容出现；
    只传 `window_minutes` 时保持旧契约（直接返回列表），避免破坏既有前端。
    """
    if observation_window:
        return list_candidates(
            window_minutes=window_minutes,
            observation_window=observation_window,
            tier=tier or None,
            limit=limit,
        )
    return list_candidates(
        window_minutes=window_minutes, tier=tier or None, limit=limit
    )


@router.get("/api/trends/{content_id}")
def trends_detail(
    content_id: str,
    window_minutes: int = Query(default=1440, ge=1, le=10080),
    observation_window: str = Query(default=""),
    snapshot_bucket_minutes: int = Query(default=1440, ge=1),
):
    try:
        return get_candidate_detail(
            content_id,
            window_minutes=window_minutes,
            observation_window=observation_window or None,
            snapshot_bucket_minutes=snapshot_bucket_minutes,
        )
    except ValueError as exc:
        raise api_error(404, exc) from exc


@router.post("/api/trends/{content_id}/decision")
def trends_decide(content_id: str, payload: TrendDecisionInput):
    try:
        return record_decision(
            content_id,
            payload.decision,
            window_minutes=_resolve_window(payload),
            note=payload.note,
            decided_by=payload.decided_by,
        )
    except ValueError as exc:
        raise api_error(400, exc) from exc


@router.post("/api/trends/{content_id}/topic")
def trends_topic_create(content_id: str, payload: TrendTopicInput):
    try:
        result = create_topic_from_candidate(
            content_id,
            confirmed_by=payload.confirmed_by,
            window_minutes=_resolve_window(payload),
            angle=payload.angle,
            note=payload.note,
        )
        result["note"] = f"已创建选题卡 #{result['topic_card_id']}，热点只作主题参考，内容需重新创作"
        return result
    except ValueError as exc:
        raise api_error(400, exc) from exc


@router.post("/api/trends/{content_id}/template")
def trends_template_confirm(content_id: str, payload: TemplateConfirmInput):
    try:
        return confirm_template_candidate(
            content_id,
            confirmed_by=payload.confirmed_by,
            window_minutes=_resolve_window(payload),
            note=payload.note,
        )
    except ValueError as exc:
        raise api_error(400, exc) from exc


@router.post("/api/trends/templates/{candidate_id}/reject")
def trends_template_reject(candidate_id: int, payload: TemplateRejectInput):
    try:
        return reject_template_candidate(
            candidate_id, rejected_by=payload.rejected_by, note=payload.note
        )
    except ValueError as exc:
        raise api_error(400, exc) from exc
