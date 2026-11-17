from __future__ import annotations

from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
import hashlib
import io
import json
import os
import re
import time
import zipfile
from urllib.parse import quote

from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

import logging

from app.config import settings
from app.connectors.spider_xhs import spider_xhs
from app.db import init_db
from app.schemas import (
    JobCreateInput,
    JobUpdateInput,
    EngagementPreviewInput,
    KnowledgeImportSignalInput,
    ProfileSuggestInput,
    PublishAccountDecisionInput,
    PublishConfirmInput,
    BehaviorBudgetInput,
    PublishExperimentInput,
    PublishOutcomeInput,
    PublishPrepareInput,
    PublishResolveInput,
    CopyPolishInput,
    ProfileInput,
    RetrievalInput,
    SignalImportInput,
    TopicGenerateInput,
    AccountCaptureInput,
    AccountRecommendInput,
    AccountTopicProposalInput,
    TrendDecisionInput,
    TrendIngestInput,
    TemplateConfirmInput,
    TemplateRejectInput,
    TrendScoreInput,
    TrendTaskInput,
    TrendTopicInput,
    TopicProposalConfirmInput,
    VisionAnalyzeInput,
    WatchTargetInput,
    WatchTargetUpdateInput,
    WebModelGenerateInput,
    WorkspaceUpdateInput,
    CreatorCookieInput,
    LoginAccountInput,
    LoginAccountCreateInput,
    ImageGenerateInput,
    ImageRegenerateInput,
    ImageQualityScoreInput,
    AssetSelectionInput,
    AssetOrderInput,
    AssetLabelInput,
    VisualDirectionInput,
    CalendarCreateInput,
    CalendarUpdateInput,
    MetricCaptureInput,
    MetricManualInput,
    XhsCookieInput,
    XhsCollectInput,
    XhsSearchInput,
    XhsUserSearchInput,
)
from app.services.engagement import analyze, backfill_missing_signals
from app.services import publish_center
from app.services import (
    account_recommend,
    creator_insights,
    asset_sets,
    image_direction,
    image_quality,
    image_set,
    job_drafts,
    content_calendar,
    note_metrics,
    note_review,
    preflight,
    usage_events,
    owner_accounts,
    login_accounts,
    task_runs,
    text_overlay,
    topic_tasks,
)
from app.services.agent import (
    create_job,
    generate_topics,
    get_job,
    get_profile,
    import_knowledge_as_signals,
    list_jobs,
    list_signals,
    list_topics,
    save_profile,
    save_signals,
    suggest_profile,
    update_job,
)
from app.services.signal_collection import (
    CollectionInputError,
    clear_runs as clear_collection_runs,
    collect_signals,
    create_manual_run,
    delete_run as delete_collection_run,
    get_visible_run,
    list_runs as list_collection_runs,
    run_is_visible,
)
from app.services.accounts import (
    WatchTargetError,
    account_summary,
    capture_account,
    collect_due_targets,
    compare_with_company,
    confirm_topic_proposal,
    create_watch_target,
    delete_watch_target,
    get_watch_target,
    list_topic_proposals,
    list_watch_targets,
    pause_watch_target,
    propose_topic,
    resolve_identity,
    reject_topic_proposal,
    resume_watch_target,
    update_watch_target,
)
from app.services.rag import rag_service
from app.services.trends import (
    TrendConfigError,
    compute_trend_scores,
    confirm_template_candidate,
    create_task,
    create_topic_from_candidate,
    daily_summary,
    get_candidate_detail,
    ingest_notes,
    list_candidates,
    list_template_candidates,
    record_decision,
    reject_template_candidate,
    run_task,
)
from app.services import behavior, content_gate, health, ops, publisher, publishing
from app.services import visual_summary
from app.logging_setup import install_file_logging
from app.services.access_control import install_access_control
from app.services.run_context import install_correlation
from app.services.scheduler import (
    Scheduler,
    list_runs,
    recover_expired,
    run_due,
    schedule_overview,
)
from app.services.publisher import (
    list_assets,
    publisher_health,
)
from app.services.web_models import (
    create_web_model_run,
    get_web_model_run,
    list_web_model_runs,
    web_model_health,
)
from app.services import integrations
from app.routers import health_router
from app.services.xhs_cookie import (
    get_cookie_status,
    get_login_status,
    save_cookie,
    start_login_browser,
)

AUTO_VISUAL_ANALYSIS = os.getenv("JICHUANG_AUTO_VISUAL_ANALYSIS", "1") != "0"


LOGGER = logging.getLogger(__name__)

# V2-1-05：业务窗口（24h/72h/7d）与快照分桶粒度分离。
# 旧调用方仍可只传 window_minutes；新调用方传 observation_window。
_OBSERVATION_WINDOW_MINUTES = {"24h": 1440, "72h": 4320, "7d": 10080}


def _resolve_window(payload: object) -> int:
    """把请求里的窗口字段解析成分钟数，供尚未迁移的服务函数使用。"""
    observation = getattr(payload, "observation_window", None)
    legacy = getattr(payload, "window_minutes", None)
    if legacy:
        return int(legacy)
    if observation:
        return _OBSERVATION_WINDOW_MINUTES[str(observation)]
    return 1440


@asynccontextmanager
async def lifespan(_: FastAPI):
    # V2-5-02：启动时安装按大小轮转的文件日志（默认 data/logs/app.log，可用
    # JICHUANG_LOG_DIR / JICHUANG_LOG_MAX_BYTES / JICHUANG_LOG_BACKUP_COUNT 覆盖）。
    # 放在 init_db 之前，保证迁移过程中的告警也能落盘。
    log_path = install_file_logging()
    LOGGER.info("文件日志已启用：%s", log_path)
    init_db()
    owner_accounts.ensure_default_account()
    interrupted = task_runs.recover_interrupted()
    if interrupted.get("recovered"):
        LOGGER.warning("启动时标记中断任务 %d 条", interrupted["recovered"])
    visual_recovered = visual_summary.recover_interrupted()
    if visual_recovered:
        LOGGER.warning("启动时标记中断视觉分析 %d 条", visual_recovered)
    backfill_missing_signals(limit=200)
    # V2-5-03：上次进程崩溃遗留的 claimed/running 租约在这里降级为 expired，
    # 否则当天的任务会被一条永远不过期的租约卡住。
    recovered = recover_expired()
    if recovered:
        LOGGER.warning("启动时恢复过期调度租约 %d 条", len(recovered))
    scheduler = None
    if settings.enable_scheduler:
        scheduler = Scheduler()
        scheduler.start()
    try:
        yield
    finally:
        if scheduler is not None:
            scheduler.stop()


app = FastAPI(
    title="即创 · 小红书自主化运营平台",
    version="0.2.0",
    lifespan=lifespan,
)
# V2-5-02：链路 ID 中间件先安装，后续中间件与路由都能拿到同一 correlation_id。
install_correlation(app)
# V2-0-04：本机边界与敏感接口保护必须在任何路由之前安装。
install_access_control(app)
# V2-0-01：健康/就绪路由独立成模块，main.py 不再承载具体探测逻辑。
app.include_router(health_router)
static_dir = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.middleware("http")
async def disable_stale_ui_cache(request, call_next):
    """本机界面更新后不能被浏览器旧缓存挡住；HTML/CSS/JS 每次都回源校验。"""
    response = await call_next(request)
    if request.url.path == "/" or request.url.path.startswith("/static/"):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
    return response


@app.get("/")
def index():
    return FileResponse(static_dir / "index.html")


@app.get("/api/profile")
def profile_get():
    return get_profile()


@app.put("/api/profile")
def profile_put(payload: ProfileInput):
    return save_profile(payload.model_dump())


@app.post("/api/profile/suggest")
def profile_suggest(payload: ProfileSuggestInput):
    try:
        return suggest_profile(payload.long_term_theme, payload.audience)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/rag/search")
def rag_search(payload: RetrievalInput):
    try:
        return rag_service.search(
            payload.query, payload.top_k, payload.include_unverified
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/api/rag/import-signals")
def rag_import_signals(payload: KnowledgeImportSignalInput):
    try:
        return import_knowledge_as_signals(payload.chunk_ids)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/xhs/status")
def xhs_status():
    return spider_xhs.status()


@app.get("/api/xhs/cookie")
def xhs_cookie_get():
    return get_cookie_status()


@app.put("/api/xhs/cookie")
def xhs_cookie_put(payload: XhsCookieInput):
    try:
        return save_cookie(payload.cookies)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/xhs/cookie/login")
def xhs_cookie_login():
    try:
        return start_login_browser()
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@app.get("/api/xhs/cookie/login/status")
def xhs_cookie_login_status():
    return get_login_status()


@app.get("/api/login-accounts")
def login_accounts_list():
    return login_accounts.list_pool()


@app.put("/api/login-accounts/collection")
def login_accounts_set_collection(payload: LoginAccountInput):
    try:
        return login_accounts.set_collection(payload.key)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.put("/api/login-accounts/publish")
def login_accounts_set_publish(payload: LoginAccountInput):
    try:
        return login_accounts.set_default_publish(payload.key)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/login-accounts/collection/login")
def login_accounts_start_login(payload: LoginAccountCreateInput):
    try:
        return start_login_browser(payload.label)
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@app.get("/api/login-accounts/collection/login/status")
def login_accounts_login_status():
    try:
        return login_accounts.finalize_collection_login()
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/xhs/search")
def xhs_search(payload: XhsSearchInput):
    try:
        return collect_signals(
            {
                "keyword": payload.keyword,
                "limit": payload.limit,
                "sort": payload.sort,
            }
        )
    except CollectionInputError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"小红书连接失败：{exc}") from exc


@app.post("/api/xhs/collect")
def xhs_collect(payload: XhsCollectInput):
    try:
        result = collect_signals(payload.model_dump())
        run_id = str((result.get("run") or {}).get("id") or "")
        if AUTO_VISUAL_ANALYSIS and run_id:
            # 采集接口只负责触发；VLM 在后台跑，页面用轮询拿状态。
            visual_summary.start_analysis(run_id)
        return result
    except CollectionInputError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"小红书组合采集失败：{exc}") from exc


@app.post("/api/xhs/users/search")
def xhs_users_search(payload: XhsUserSearchInput):
    """按用户搜索；精准模式只把昵称/小红书号完全命中的结果排到前面。"""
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
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"小红书用户搜索失败：{exc}") from exc


@app.post("/api/trends/tasks")
def trends_task_create(payload: TrendTaskInput):
    try:
        created = create_task(payload.model_dump())
    except TrendConfigError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return created


@app.post("/api/trends/tasks/{run_id}/run")
def trends_task_run(run_id: str):
    try:
        return run_task(run_id)
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"热点采集失败：{exc}") from exc


@app.post("/api/trends/tasks/{run_id}/ingest")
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
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/trends/score")
def trends_score(payload: TrendScoreInput):
    return compute_trend_scores(
        window_minutes=_resolve_window(payload),
        observation_window=payload.observation_window or None,
        snapshot_bucket_minutes=payload.snapshot_bucket_minutes,
        keywords=payload.keywords,
        account_theme=payload.account_theme,
        own_topics=payload.own_topics,
    )


@app.get("/api/trends/summary")
def trends_summary(
    window_minutes: int = Query(default=1440, ge=1, le=10080),
    observation_window: str = Query(default=""),
    snapshot_bucket_minutes: int = Query(default=1440, ge=1),
):
    return daily_summary(
        window_minutes=window_minutes,
        observation_window=observation_window or None,
    )


@app.get("/api/trends/templates")
def trends_templates(status: str = Query(default=""), limit: int = Query(default=50, ge=1, le=200)):
    try:
        return {"items": list_template_candidates(status=status, limit=limit)}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/trends")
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


@app.get("/api/trends/{content_id}")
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
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/trends/{content_id}/decision")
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
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/trends/{content_id}/topic")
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
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/trends/{content_id}/template")
def trends_template_confirm(content_id: str, payload: TemplateConfirmInput):
    try:
        return confirm_template_candidate(
            content_id,
            confirmed_by=payload.confirmed_by,
            window_minutes=_resolve_window(payload),
            note=payload.note,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/trends/templates/{candidate_id}/reject")
def trends_template_reject(candidate_id: int, payload: TemplateRejectInput):
    try:
        return reject_template_candidate(
            candidate_id, rejected_by=payload.rejected_by, note=payload.note
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/accounts/collect-due")
def accounts_collect_due(limit: int = Query(default=0, ge=0, le=50)):
    try:
        return collect_due_targets(limit=limit or None)
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@app.get("/api/accounts/topic-proposals")
def accounts_proposals_list(
    account_id: str = Query(default=""), status: str = Query(default="")
):
    return list_topic_proposals(account_id=account_id or None, status=status or None)


@app.post("/api/accounts/topic-proposals/{proposal_id}/confirm")
def accounts_proposal_confirm(proposal_id: int, payload: TopicProposalConfirmInput):
    try:
        return confirm_topic_proposal(
            proposal_id, confirmed_by=payload.confirmed_by, note=payload.note
        )
    except WatchTargetError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/accounts/topic-proposals/{proposal_id}/reject")
def accounts_proposal_reject(proposal_id: int, payload: TopicProposalConfirmInput):
    try:
        return reject_topic_proposal(
            proposal_id, rejected_by=payload.confirmed_by, note=payload.note
        )
    except WatchTargetError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/accounts")
def accounts_create(payload: WatchTargetInput):
    try:
        return create_watch_target(payload.model_dump())
    except WatchTargetError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/accounts")
def accounts_list(status: str = Query(default="")):
    return list_watch_targets(status=status or None)


@app.post("/api/accounts/recommend")
def accounts_recommend(payload: AccountRecommendInput):
    try:
        return account_recommend.recommend_accounts(payload.keyword, payload.limit)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001 - 外部搜索失败需要可读提示
        raise HTTPException(status_code=502, detail=f"账号推荐失败：{exc}") from exc


@app.post("/api/accounts/{account_id}/pause")
def accounts_pause(account_id: str, reason: str = Query(default="")):
    try:
        return pause_watch_target(account_id, reason=reason)
    except WatchTargetError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/accounts/{account_id}/resume")
def accounts_resume(account_id: str):
    try:
        return resume_watch_target(account_id)
    except WatchTargetError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/accounts/{account_id}/identity/resolve")
def account_identity_resolve(account_id: str):
    """重新解析目标账号的平台用户 ID（不猜测，解析失败只更新状态并说明原因）。

    账号不存在返回 404（与其它账号接口一致）；平台 ID 冲突等业务问题返回 400。
    """
    try:
        return resolve_identity(account_id)
    except WatchTargetError as exc:
        status_code = 404 if "不存在" in str(exc) else 400
        raise HTTPException(status_code=status_code, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/accounts/{account_id}/capture")
def accounts_capture(account_id: str, payload: AccountCaptureInput):
    try:
        return capture_account(
            account_id,
            {"notes": payload.notes, "account": payload.account},
            source=payload.source,
            captured_at=payload.captured_at,
        )
    except WatchTargetError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/accounts/{account_id}/topic-proposals")
def accounts_propose(account_id: str, payload: AccountTopicProposalInput):
    try:
        return propose_topic(account_id, payload.model_dump())
    except WatchTargetError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/accounts/{account_id}/summary")
def accounts_summary(account_id: str, days: int = Query(default=30)):
    try:
        return account_summary(account_id, days=days)
    except WatchTargetError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/accounts/{account_id}/compare")
def accounts_compare(account_id: str, days: int = Query(default=30)):
    try:
        return compare_with_company(account_id, days=days)
    except WatchTargetError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/accounts/{account_id}")
def accounts_get(account_id: str):
    try:
        return get_watch_target(account_id)
    except WatchTargetError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.put("/api/accounts/{account_id}")
def accounts_update(account_id: str, payload: WatchTargetUpdateInput):
    try:
        return update_watch_target(
            account_id, payload.model_dump(exclude_unset=True)
        )
    except WatchTargetError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.delete("/api/accounts/{account_id}")
def accounts_delete(account_id: str):
    try:
        return delete_watch_target(account_id)
    except WatchTargetError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/signals")
def signals_get(
    limit: int = Query(default=20, ge=1, le=100),
    sort_by: str = Query(default="latest"),
    source: str = Query(default="all"),
    run_id: str = Query(default=""),
):
    if run_id and not run_is_visible(run_id):
        return []
    try:
        return list_signals(limit=limit, sort_by=sort_by, source=source, run_id=run_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/signals/import")
def signals_import(payload: SignalImportInput):
    item = payload.model_dump()
    item["source"] = "manual"
    run_id = create_manual_run(item.get("title", ""))
    try:
        saved = save_signals([item], run_id=run_id)
    except Exception:
        delete_collection_run(run_id)
        raise
    return {"saved": saved, "run": get_visible_run(run_id)}


@app.get("/api/collection/runs")
def collection_runs_get(limit: int = Query(default=20, ge=1, le=100)):
    items = list_collection_runs(limit=limit)
    return {"items": items, "total": len(items)}


@app.get("/api/collection/runs/{run_id}/visual-summary")
def collection_visual_summary(run_id: str):
    if not run_is_visible(run_id):
        raise HTTPException(status_code=404, detail="采集记录不存在")
    return visual_summary.get_summary(run_id)


@app.post("/api/collection/runs/{run_id}/visual-analysis")
def collection_visual_analysis(run_id: str):
    if not run_is_visible(run_id):
        raise HTTPException(status_code=404, detail="采集记录不存在")
    return visual_summary.start_analysis(run_id)


@app.get("/api/visual-summary/latest")
def visual_summary_latest():
    return visual_summary.latest_summary()


@app.delete("/api/collection/runs/{run_id}")
def collection_run_delete(run_id: str):
    if not delete_collection_run(run_id):
        raise HTTPException(status_code=404, detail="采集记录不存在或已删除")
    return {"deleted": True, "run_id": run_id}


@app.delete("/api/collection/runs")
def collection_runs_clear():
    return {"deleted": clear_collection_runs()}


@app.post("/api/engagement/preview")
def engagement_preview(payload: EngagementPreviewInput):
    try:
        return analyze(payload.model_dump(), payload.stage)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"规则初评失败：{exc}") from exc


@app.get("/api/owner-accounts")
def owner_accounts_get():
    return {
        "items": owner_accounts.list_accounts(),
        "current_account_id": owner_accounts.current_account_id(),
    }


@app.get("/api/owner-accounts/current")
def owner_account_current_get():
    return owner_accounts.get_account(owner_accounts.current_account_id())


@app.post("/api/owner-accounts")
def owner_account_create(payload: dict):
    try:
        return owner_accounts.create_account(
            str(payload.get("display_name") or ""),
            payload.get("style") if isinstance(payload.get("style"), dict) else None,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.patch("/api/owner-accounts/{account_id}")
def owner_account_update(account_id: str, payload: dict):
    try:
        return owner_accounts.update_account(account_id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/owner-accounts/{account_id}/activate")
def owner_account_activate(account_id: str):
    try:
        account = owner_accounts.set_current_account(account_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    try:
        from app.services import security_events

        security_events.record(
            "account_switch",
            account_id=account["id"],
            action="activate",
            outcome="ok",
            detail={"display_name": account["display_name"]},
        )
    except Exception:  # noqa: BLE001 - 审计失败不阻断账号切换
        pass
    return account


def _assert_task_visible(task: dict):
    account_id = str(task.get("account_id") or "")
    if account_id and account_id != owner_accounts.current_account_id():
        raise HTTPException(status_code=404, detail="任务不存在")


@app.get("/api/tasks/{task_id}")
def task_status_get(task_id: str):
    task = task_runs.get(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="任务不存在")
    _assert_task_visible(task)
    return task


@app.get("/api/topics")
def topics_get():
    return list_topics(account_id=owner_accounts.current_account_id())


@app.post("/api/topics/generate")
def topics_generate(payload: TopicGenerateInput):
    if payload.background:
        return topic_tasks.start_generation(
            payload.focus,
            payload.limit,
            payload.target_metric,
            account_id=owner_accounts.current_account_id(),
        )
    try:
        return generate_topics(
            payload.focus,
            payload.limit,
            payload.target_metric,
            account_id=owner_accounts.current_account_id(),
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.get("/api/topics/generate/{task_id}")
def topics_generate_status(task_id: str):
    task = topic_tasks.get_generation_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="选题生成任务不存在或已过期")
    _assert_task_visible(task)
    return task


@app.get("/api/jobs")
def jobs_get():
    return list_jobs(account_id=owner_accounts.current_account_id())


def _owned_job(job_id: int):
    """按当前运营者账号取任务；跨账号一律按不存在处理。"""
    try:
        return get_job(job_id, owner_accounts.current_account_id())
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="内容任务不存在") from exc


@app.get("/api/jobs/{job_id}")
def jobs_detail(job_id: int):
    return _owned_job(job_id)


@app.post("/api/jobs")
def jobs_create(payload: JobCreateInput):
    try:
        return create_job(
            payload.topic_card_id,
            background=payload.background,
            account_id=owner_accounts.current_account_id(),
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/jobs/{job_id}/draft-status")
def job_draft_status(job_id: int):
    try:
        get_job(job_id, owner_accounts.current_account_id())
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return job_drafts.get_job_draft_status(job_id)


@app.patch("/api/jobs/{job_id}")
def jobs_update(job_id: int, payload: JobUpdateInput):
    _owned_job(job_id)
    try:
        return update_job(job_id, payload.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


def _calendar_now() -> str:
    return datetime.now().astimezone().isoformat()


@app.get("/api/calendar")
def calendar_range(start: str, end: str):
    try:
        return content_calendar.list_range(
            start, end, account_id=owner_accounts.current_account_id()
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/calendar/week")
def calendar_week(anchor: str = ""):
    try:
        return content_calendar.list_week(
            anchor or _calendar_now(), account_id=owner_accounts.current_account_id()
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/calendar/month")
def calendar_month(anchor: str = ""):
    try:
        return content_calendar.list_month(
            anchor or _calendar_now(), account_id=owner_accounts.current_account_id()
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/calendar/due")
def calendar_due(now: str = ""):
    try:
        return content_calendar.due_reminders(
            now=now or None, account_id=owner_accounts.current_account_id()
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/calendar")
def calendar_create(payload: CalendarCreateInput):
    try:
        return content_calendar.create(
            payload.job_id,
            account_id=owner_accounts.current_account_id(),
            planned_at=payload.planned_at,
            status=payload.status,
            channel=payload.channel,
            note=payload.note,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.patch("/api/calendar/{calendar_id}")
def calendar_update(calendar_id: str, payload: CalendarUpdateInput):
    try:
        return content_calendar.update(
            calendar_id,
            account_id=owner_accounts.current_account_id(),
            **payload.model_dump(exclude_unset=True),
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.delete("/api/calendar/{calendar_id}")
def calendar_delete(calendar_id: str):
    try:
        content_calendar.delete(
            calendar_id, account_id=owner_accounts.current_account_id()
        )
        return {"deleted": True}
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/calendar/{calendar_id}/remind")
def calendar_remind(calendar_id: str):
    try:
        return content_calendar.mark_reminded(
            calendar_id, account_id=owner_accounts.current_account_id()
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/jobs/{job_id}/metrics")
def job_metrics(job_id: int):
    try:
        return note_metrics.list_for_job(
            job_id, account_id=owner_accounts.current_account_id()
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/jobs/{job_id}/metrics/capture")
def job_metrics_capture(job_id: int, payload: MetricCaptureInput):
    try:
        return note_metrics.capture(
            job_id,
            account_id=owner_accounts.current_account_id(),
            window_hours=payload.window_hours,
            session_id=payload.session_id,
            note_url=payload.note_url,
            cover_asset_id=payload.cover_asset_id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/jobs/{job_id}/metrics/manual")
def job_metrics_manual(job_id: int, payload: MetricManualInput):
    try:
        return note_metrics.manual(
            job_id,
            account_id=owner_accounts.current_account_id(),
            window_hours=payload.window_hours,
            values=payload.values,
            note_url=payload.note_url,
            cover_asset_id=payload.cover_asset_id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/jobs/{job_id}/preflight")
def job_preflight(job_id: int):
    try:
        return preflight.check_job(
            job_id, account_id=owner_accounts.current_account_id()
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/usage/summary")
def usage_summary(days: int = Query(default=30, ge=1, le=365)):
    return usage_events.summary(
        account_id=owner_accounts.current_account_id(), days=days
    )


@app.get("/api/review")
def review(window_hours: int = Query(default=168)):
    try:
        return note_review.review(
            account_id=owner_accounts.current_account_id(),
            window_hours=window_hours,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/web-models/status")
def web_models_status():
    return web_model_health()


@app.get("/api/web-models/runs")
def web_model_runs():
    return list_web_model_runs()


@app.post("/api/web-models/generate")
def web_model_generate(payload: WebModelGenerateInput):
    _owned_job(payload.content_job_id)
    try:
        return create_web_model_run(payload.content_job_id, payload.provider)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@app.get("/api/web-models/runs/{run_id}")
def web_model_run_get(run_id: str):
    try:
        return get_web_model_run(run_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/jobs/{job_id}/assets")
def job_assets(job_id: int, set_id: str = Query(default="")):
    _owned_job(job_id)
    try:
        return asset_sets.list_assets(job_id, set_id=set_id or None)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/jobs/{job_id}/asset-summary")
def job_asset_summary(job_id: int):
    _owned_job(job_id)
    try:
        return {
            "summary": asset_sets.summary(job_id),
            "items": asset_sets.list_assets(job_id),
        }
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.patch("/api/jobs/{job_id}/assets/selection")
def job_assets_selection(job_id: int, payload: AssetSelectionInput):
    _owned_job(job_id)
    try:
        items = asset_sets.update_selection(
            job_id, payload.asset_ids, cover_asset_id=payload.cover_asset_id
        )
        return {"items": items, "summary": asset_sets.summary(job_id)}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.patch("/api/jobs/{job_id}/assets/order")
def job_assets_order(job_id: int, payload: AssetOrderInput):
    _owned_job(job_id)
    try:
        items = asset_sets.reorder(job_id, payload.asset_ids)
        return {"items": items, "summary": asset_sets.summary(job_id)}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.delete("/api/jobs/{job_id}/assets/{asset_id}")
def job_asset_delete(job_id: int, asset_id: int):
    _owned_job(job_id)
    try:
        return {"items": asset_sets.delete_asset(job_id, asset_id), "summary": asset_sets.summary(job_id)}
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/jobs/{job_id}/assets/cleanup")
def job_assets_cleanup(job_id: int):
    _owned_job(job_id)
    try:
        return asset_sets.cleanup_unselected(job_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/jobs/{job_id}/assets/apply-ai-labels")
def job_assets_apply_labels(job_id: int, payload: AssetLabelInput | None = None):
    _owned_job(job_id)
    try:
        return asset_sets.apply_ai_labels(job_id, payload.asset_ids if payload else None)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/jobs/{job_id}/publish-package")
def job_publish_package(job_id: int, set_id: str = Query(default="")):
    """导出人工发布包：只打包选中图片，按封面/顺序命名，并带 AI 声明。"""
    try:
        job = _owned_job(job_id)
        assets = asset_sets.package_assets(job_id, set_id=set_id or None)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="内容任务不存在") from exc
    if not assets:
        raise HTTPException(status_code=400, detail="当前任务没有选中的图片，请先在素材管理里选择")
    asset_sets.apply_ai_labels(job_id, [item["id"] for item in assets])
    assets = asset_sets.package_assets(job_id, set_id=set_id or None)
    title = str(job.get("selected_title") or job.get("working_title") or "").strip()
    body = str(job.get("body") or "").strip()
    tags = [str(tag).strip() for tag in (job.get("tags") or []) if str(tag).strip()]
    disclosure = "本包图片包含 AI 生成或 AI 辅助处理内容，发布时请按平台规则主动声明。"
    copy_text = (
        f"标题：{title or '（未填写）'}\n\n"
        f"正文：\n{body or '（未填写）'}\n\n"
        f"标签：{' '.join('#' + tag.lstrip('#') for tag in tags) or '（未填写）'}\n\n"
        f"AI 声明：{disclosure}\n"
    )
    readme = (
        "即创 · 小红书自主化运营平台 · 人工发布包\n"
        "====================================\n\n"
        "安全模式说明：平台默认不自动点击发布。请由本人打开小红书 App/网页端，\n"
        "上传本包图片，复制文案后人工核对、发布。\n\n"
        f"AI 标识说明：{disclosure}\n"
        "图片右下角已加“AI 生成”角标，文件元数据也写入了 AI 标记；\n"
        "发布时请同时使用平台的 AI 内容声明入口。\n\n"
        "发布前核对：\n1. 账号是目标账号\n2. 图片顺序与封面（01 为封面）\n"
        "3. 标题不超过 20 字\n4. 正文、标签、话题\n"
        "5. 不包含夸大承诺、绝对化用语或伪造效果\n\n"
        f"任务编号：{job_id}\n"
    )
    manifest = {
        "job_id": job_id,
        "title": title,
        "tags": tags,
        "set_id": set_id or (assets[0].get("set_id") if assets else ""),
        "publish_form": "image_text",
        "ai_disclosure": disclosure,
        "assets": [
            {
                "order": index,
                "file": "",
                "role": item.get("role") or "",
                "is_cover": bool(item.get("is_cover")),
                "has_ai_label": bool(item.get("has_ai_label")),
                "size": item.get("size") or 0,
                "sha256": hashlib.sha256(Path(item["path"]).read_bytes()).hexdigest(),
            }
            for index, item in enumerate(assets, 1)
        ],
    }
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as package:
        for index, asset in enumerate(assets, 1):
            suffix = Path(asset["path"]).suffix.lower()
            arcname = f"{index:02d}_封面{suffix}" if asset.get("is_cover") else f"{index:02d}_图片{suffix}"
            package.write(asset["path"], arcname=arcname)
            manifest["assets"][index - 1]["file"] = arcname
        package.writestr("发布文案.txt", copy_text)
        package.writestr("发布说明.txt", readme)
        package.writestr(
            "manifest.json",
            json.dumps(manifest, ensure_ascii=False, indent=2),
        )
    safe_title = re.sub(r'[\/:*?"<>|\s]+', "-", title).strip("-")[:30] or f"job-{job_id}"
    filename = f"{safe_title}-人工发布包.zip"
    headers = {"Content-Disposition": f"attachment; filename*=UTF-8''{quote(filename)}"}
    return StreamingResponse(iter([buffer.getvalue()]), media_type="application/zip", headers=headers)


@app.post("/api/jobs/{job_id}/assets")
async def job_assets_upload(
    job_id: int, files: list[UploadFile] = File(...)
):
    try:
        _owned_job(job_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="内容任务不存在") from exc
    if not files or len(files) > 18:
        raise HTTPException(status_code=400, detail="请上传 1—18 张图片")
    allowed = {".png", ".jpg", ".jpeg", ".webp"}
    asset_dir = settings.assets_dir / str(job_id)
    asset_dir.mkdir(parents=True, exist_ok=True)
    saved = []
    for index, file in enumerate(files, 1):
        suffix = Path(file.filename or "").suffix.lower()
        if suffix not in allowed:
            raise HTTPException(
                status_code=400, detail=f"不支持的图片格式：{suffix or '未知'}"
            )
        content = await file.read()
        if len(content) > 32 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="单张图片不能超过 32MB")
        stem = re.sub(r"[^A-Za-z0-9_-]+", "-", Path(file.filename or "image").stem)
        target = asset_dir / f"{index:02d}-{stem[:50]}{suffix}"
        target.write_bytes(content)
        saved.append(target.name)
    items = asset_sets.register_uploaded(job_id, saved)
    return {"saved": saved, "items": items, "summary": asset_sets.summary(job_id)}


@app.get("/api/jobs/{job_id}/assets/{filename}")
def job_asset_file(job_id: int, filename: str):
    _owned_job(job_id)
    safe_name = Path(filename).name
    path = settings.assets_dir / str(job_id) / safe_name
    if not path.exists() or not path.is_file():
        raise HTTPException(status_code=404, detail="图片不存在")
    return FileResponse(path)


@app.get("/api/workspace")
def workspace_get():
    return integrations.public_workspace()


@app.put("/api/workspace")
def workspace_update(payload: WorkspaceUpdateInput):
    try:
        return integrations.update_workspace(payload.model_dump())
    except integrations.IntegrationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


def _brief_sentence(value: object, fallback: str) -> str:
    """把简报字段压成一句，避免拼接后出现连续中文句号。"""
    return str(value or "").strip().rstrip("。；;") or fallback


def _image_prompt(
    job: dict, style: str, extra: str, brief: dict | None = None
) -> str:
    title = (
        str(job.get("selected_title") or job.get("working_title") or "")
        .strip()
        .rstrip("。；;")
    )
    body = str(job.get("body") or "")[:280].replace("\n", " ").strip().rstrip("。；;")
    extra_text = extra.strip()
    if brief:
        learning = _brief_sentence(brief.get("read"), "")
        learning_text = (
            f"本批采集封面的视觉学习总结（只借鉴结构与气质，不复制具体画面或作者）：{learning}。"
            if learning
            else ""
        )
        style_text = (
            "跟随本批图片已验证的构图、配色与光线"
            if not style.strip() or style.strip() == "follow_batch"
            else style.strip()
        )
        must_include = "；".join(
            _brief_sentence(item, "") for item in (brief.get("must_include") or [])[:5]
        ).strip("；")
        avoid = "；".join(
            _brief_sentence(item, "") for item in (brief.get("avoid") or [])[:5]
        ).strip("；")
        brief_subject = _brief_sentence(
            brief.get("subject"), "与文案直接相关的核心对象"
        )
        brief_composition = _brief_sentence(
            brief.get("composition"), "主体明确，留白充足"
        )
        comparison_requested = any(
            "对比" in text
            for text in (
                brief_subject,
                brief_composition,
                str(brief.get("image_prompt") or ""),
                must_include,
            )
        )
        comparison_guard = (
            "如果画面包含前后对比，对比必须严格对应文案描述的真实差异，不要夸张或伪造效果；"
            if comparison_requested
            else "不要生成与文案无关的装饰图；"
        )
        return (
            "为小红书笔记生成一张 3:4 竖版配图。"
            f"笔记标题：{title or '未命名'}。正文要点：{body or '暂无'}。"
            f"视觉风格：{style_text}。{learning_text}"
            f"画面主体：{brief_subject}。"
            f"场景：{_brief_sentence(brief.get('scene'), '与文案一致的真实场景')}。"
            f"构图：{brief_composition}。"
            f"配色与光线：{_brief_sentence(brief.get('colors'), '干净自然光，主色不超过三种')}。"
            f"必须出现：{must_include or '文案标题指向的核心对象'}。"
            f"避免：{avoid or '与文案无关的装饰元素'}。"
            "画面必须直接对应文案；"
            + comparison_guard
            + "不要伪造截图、销量或疗效。"
            + (f"补充要求：{extra_text}" if extra_text else "")
        )
    style_text = style.strip() or "干净克制的小红书信息图风格"
    learning = visual_summary.prompt_context()
    learning_text = (
        f"本批采集封面的视觉学习总结（只借鉴结构与气质，不复制具体画面或作者）：{learning}。"
        if learning
        else ""
    )
    return (
        "为小红书图文笔记生成一张 3:4 竖版配图。"
        f"笔记标题：{title or '未命名'}。正文要点：{body or '暂无'}。"
        f"视觉风格：{style_text}。{learning_text}"
        "要求：主体明确、留白充足、适合手机缩略图阅读；"
        "画面中不要生成任何文字、水印、二维码、品牌 logo 或人物正脸特写；"
        "不要伪造截图、销量、疗效或前后对比。"
        + (f"补充要求：{extra_text}" if extra_text else "")
    )


def _image_set_prompt(
    job: dict, image: dict, style_bible: dict, style: str = "", extra: str = ""
) -> str:
    """把一张分镜计划压成独立生图提示词；每张只画自己的角色。"""
    title = (
        str(job.get("selected_title") or job.get("working_title") or "")
        .strip()
        .rstrip("。；;")
    )
    body = str(job.get("body") or "")[:260].replace("\n", " ").strip().rstrip("。；;")
    negative = "；".join(
        _brief_sentence(item, "") for item in (image.get("negative") or [])[:10]
    ).strip("；")
    style_text = (
        style.strip()
        if style.strip() and style.strip() != "follow_batch"
        else str(style_bible.get("visual_style") or "实拍质感")
    )
    parts = [
        str(image.get("prompt") or "").strip(),
        f"笔记标题：{title or '未命名'}；正文核心：{body or '暂无'}。",
        f"本张角色：{image.get('role_label') or image.get('role') or '配图'}。",
        f"统一风格：{style_text}；整组一致性：{style_bible.get('consistency') or '保持同一人物、色调与光线方向'}。",
        f"负面提示词（不要出现）：{negative or 'AI 插画；3D；文字；水印；畸形手'}。",
        "只输出这一张画面，不要拼贴成多图海报；写实摄影质感，避免 AI 漫画/塑料皮肤。",
    ]
    if extra.strip():
        parts.append(f"补充要求：{extra.strip()}")
    return "\n".join(part for part in parts if part)


@app.post("/api/jobs/{job_id}/images/generate")
def job_images_generate(job_id: int, payload: ImageGenerateInput):
    job = _owned_job(job_id)
    if payload.mode == "image_set" and payload.count >= 2:
        try:
            built = image_set.build_set(job_id, payload.count, style=payload.style or "")
        except ValueError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        plan = built["plan"]
        style_bible = plan.get("style_bible") or {}
        items: list[dict] = []
        errors: list[dict] = []
        prompts: list[str] = []
        total_started = time.perf_counter()
        for image in plan.get("images") or []:
            prompt = _image_set_prompt(
                job, image, style_bible, payload.style, payload.prompt
            )
            prompts.append(prompt)
            started = time.perf_counter()
            try:
                generated = integrations.generate_images(
                    prompt,
                    count=1,
                    size="1024x1536",
                    job_id=job_id,
                    quality="high",
                )
            except Exception as exc:  # noqa: BLE001 - 单张失败不拖垮整组
                errors.append(
                    {
                        "index": image.get("index"),
                        "role": image.get("role"),
                        "role_label": image.get("role_label"),
                        "error": str(exc)[:240],
                    }
                )
                continue
            elapsed_ms = int((time.perf_counter() - started) * 1000)
            for item in generated:
                item["role"] = image.get("role")
                item["role_label"] = image.get("role_label")
                item["index"] = image.get("index")
                item["text"] = image.get("text")
                item["elapsed_ms"] = elapsed_ms
                if item.get("role") in text_overlay.TEXT_OVERLAY_ROLES and item.get("path"):
                    item["text_overlay"] = text_overlay.apply(
                        item["path"], image.get("text") or "", variant=str(item["role"])
                    )
                    if item["text_overlay"]:
                        item["size"] = Path(item["path"]).stat().st_size
                items.append(item)
        if not items:
            detail = errors[0]["error"] if errors else "图片服务没有返回图片"
            raise HTTPException(status_code=502, detail=f"配图生成失败：{detail}")
        try:
            asset_sets.register_generated(
                job_id,
                items,
                label=f"AI 分镜 {len(items)} 张",
                prompt_hash=asset_sets.prompt_hash(chr(10).join(prompts)),
            )
            asset_sets.apply_ai_labels(job_id)
            rows = {
                row["filename"]: row
                for row in asset_sets.list_assets(job_id)
                if row.get("selected")
            }
            for item in items:
                row = rows.get(Path(item.get("path") or "").name)
                if row:
                    item["asset_id"] = row["id"]
                    item["has_ai_label"] = bool(row.get("has_ai_label"))
        except Exception:  # noqa: BLE001 - 图片已生成，登记失败不要丢弃结果
            LOGGER.exception("配图登记失败 job=%s", job_id)
        return {
            "items": items,
            "plan": plan,
            "prompt": prompts[0] if prompts else "",
            "count": len(items),
            "errors": errors,
            "mode": "image_set",
            "elapsed_ms": int((time.perf_counter() - total_started) * 1000),
        }

    brief = image_direction.cached_direction(job_id, job) or image_direction.rules_brief(job)
    prompt = _image_prompt(job, payload.style, payload.prompt, brief=brief)
    try:
        images = integrations.generate_images(
            prompt, count=payload.count, size="1024x1536", job_id=job_id
        )
        try:
            asset_sets.register_generated(
                job_id,
                images,
                label=f"AI 配图 {len(images)} 张",
                prompt_hash=asset_sets.prompt_hash(prompt),
            )
            asset_sets.apply_ai_labels(job_id)
        except Exception:  # noqa: BLE001 - 图片已生成，登记失败不要丢弃结果
            LOGGER.exception("配图登记失败 job=%s", job_id)
        return {"items": images, "prompt": prompt, "count": len(images)}
    except integrations.IntegrationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001 - 外部服务错误只回可读信息
        raise HTTPException(status_code=502, detail=f"配图生成失败：{exc}") from exc


@app.post("/api/jobs/{job_id}/images/regenerate")
def job_images_regenerate(job_id: int, payload: ImageRegenerateInput):
    job = _owned_job(job_id)
    try:
        built = image_set.build_set(job_id, payload.count, style=payload.style or "")
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    plan = built.get("plan") or {}
    images = plan.get("images") or []
    target = next(
        (item for item in images if int(item.get("index") or 0) == payload.index),
        None,
    )
    if target is None:
        target = next((item for item in images if item.get("role") == payload.role), None)
    if target is None:
        raise HTTPException(status_code=404, detail="这一组分镜里没有对应的图片位置")
    prompt = _image_set_prompt(
        job,
        target,
        plan.get("style_bible") or {},
        payload.style,
        payload.prompt,
    )
    started = time.perf_counter()
    try:
        generated = integrations.generate_images(
            prompt,
            count=1,
            size="1024x1536",
            job_id=job_id,
            quality="high",
        )
    except Exception as exc:  # noqa: BLE001 - 单张重生成只回可读错误
        raise HTTPException(status_code=502, detail=f"单张重生成失败：{exc}") from exc
    if not generated:
        raise HTTPException(status_code=502, detail="图片服务没有返回可保存的图片")
    elapsed_ms = int((time.perf_counter() - started) * 1000)
    item = dict(generated[0])
    item["role"] = target.get("role")
    item["role_label"] = target.get("role_label")
    item["index"] = target.get("index")
    item["text"] = target.get("text")
    item["elapsed_ms"] = elapsed_ms
    item["prompt_hash"] = asset_sets.prompt_hash(prompt)
    if item.get("role") in text_overlay.TEXT_OVERLAY_ROLES and item.get("path"):
        item["text_overlay"] = text_overlay.apply(
            item["path"], target.get("text") or "", variant=str(item["role"])
        )
        if item["text_overlay"]:
            item["size"] = Path(item["path"]).stat().st_size
    try:
        asset = asset_sets.register_single_generated(
            job_id, item, replace_asset_id=payload.replace_asset_id
        )
        if asset:
            asset_sets.apply_ai_labels(job_id, [int(asset["id"])])
            asset = asset_sets.get_asset(job_id, int(asset["id"])) or asset
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {
        "item": item,
        "asset": asset,
        "plan_item": target,
        "elapsed_ms": elapsed_ms,
        "model": item.get("model") or "",
    }


@app.post("/api/jobs/{job_id}/assets/{asset_id}/evaluate")
def job_asset_evaluate(job_id: int, asset_id: int):
    _owned_job(job_id)
    try:
        return image_quality.evaluate_asset(job_id, asset_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001 - VLM 错误只回可读信息
        raise HTTPException(status_code=502, detail=f"质量评估失败：{exc}") from exc


@app.patch("/api/jobs/{job_id}/assets/{asset_id}/quality")
def job_asset_quality(job_id: int, asset_id: int, payload: ImageQualityScoreInput):
    _owned_job(job_id)
    try:
        return image_quality.set_manual_score(job_id, asset_id, payload.manual_score)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/jobs/{job_id}/visual-direction")
def job_visual_direction(job_id: int, payload: VisualDirectionInput):
    _owned_job(job_id)
    try:
        return image_direction.get_direction(
            job_id, refresh=payload.refresh, allow_llm=True
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="内容任务不存在") from exc
    except Exception as exc:  # noqa: BLE001 - 外部模型错误只回可读信息
        raise HTTPException(status_code=502, detail=f"配图方向生成失败：{exc}") from exc


@app.post("/api/vision/analyze")
def vision_analyze(payload: VisionAnalyzeInput):
    focus = payload.focus.strip() or "这张图为什么有效？适合什么账号借鉴？有哪些风险？"
    try:
        return integrations.analyze_image(
            payload.image_url, focus, job_id=payload.job_id
        )
    except integrations.IntegrationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=502, detail=f"图片分析失败：{exc}") from exc


@app.get("/api/creator/status")
def creator_status():
    return integrations.creator_status()


@app.put("/api/creator/cookie")
def creator_cookie_save(payload: CreatorCookieInput):
    try:
        result = integrations.save_creator_cookie(payload.cookie)
        from app.connectors import xhs_creator

        xhs_creator.clear_cache()
        return result
    except integrations.IntegrationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/creator/insights")
def creator_insights_api(
    account_key: str = Query(default=""),
    refresh: bool = Query(default=False),
):
    return creator_insights.get_insights(account_key, refresh=refresh)


@app.get("/api/creator/overview")
def creator_overview(refresh: bool = Query(default=False)):
    status = integrations.creator_status()
    if not status["configured"]:
        return {
            **status,
            "metrics": None,
            "items": [],
            "note": "创作者数据只从创作者平台读取；未配置 Cookie 时不展示任何本地推测值。",
        }
    try:
        from app.connectors import xhs_creator

        data = xhs_creator.fetch_overview(force=refresh)
        return {**status, **data, "items": data.get("notes", [])}
    except Exception as exc:  # noqa: BLE001 - 外部登录态/接口错误需可读返回
        return {
            **status,
            "status": "error",
            "metrics": None,
            "items": [],
            "message": str(exc),
            "note": "创作者 Cookie 已配置，但本次读取失败；不展示推测数据。",
        }


@app.get("/api/behavior/overview")
def behavior_overview_endpoint():
    return behavior.behavior_overview()


@app.get("/api/behavior/actions")
def behavior_actions(
    task_id: str = Query(default=""), limit: int = Query(default=200, ge=1, le=1000)
):
    return behavior.list_actions(task_id=task_id, limit=limit)


@app.get("/api/behavior/budgets")
def behavior_budgets():
    return {name: behavior.budget_for(name) for name in behavior.TASK_TYPES}


@app.post("/api/behavior/budgets")
def behavior_budget_set(payload: BehaviorBudgetInput):
    try:
        return behavior.set_budget(
            payload.task_type,
            daily_limit=payload.daily_limit,
            cooldown_minutes=payload.cooldown_minutes,
            max_attempts=payload.max_attempts,
            backoff_minutes=payload.backoff_minutes,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/behavior/stability")
def behavior_stability(days: int = Query(default=1, ge=1, le=30)):
    return {
        "report": behavior.stability_report(days=days),
        "expansion": behavior.frequency_expansion_allowed(),
        "snapshots": behavior.list_stability_snapshots(limit=10),
    }


@app.post("/api/behavior/stability")
def behavior_stability_record(days: int = Query(default=1, ge=1, le=30)):
    return behavior.record_stability_snapshot(days=days)


@app.get("/api/ops/overview")
def ops_overview_endpoint():
    return ops.ops_overview()


@app.get("/api/ops/daily")
def ops_daily(
    day: str = Query(default=""),
    persist: bool = Query(default=False),
):
    return ops.daily_report(day or None, persist=persist)


@app.get("/api/ops/checkpoints")
def ops_checkpoints(day: str = Query(default="")):
    return {"ops_version": ops.OPS_VERSION, "items": ops.checkpoints(day or None)}


@app.get("/api/ops/weekly")
def ops_weekly(days: int = Query(default=7, ge=1, le=90)):
    return ops.weekly_review(days=days)


@app.get("/api/ops/frequency")
def ops_frequency(days: int = Query(default=30, ge=1, le=180)):
    return ops.frequency_comparison(days=days)


@app.get("/api/ops/gate")
def ops_gate():
    return ops.gate_status()


@app.get("/api/ops/capabilities")
def ops_capabilities():
    return ops.capability_decisions()


@app.get("/api/ops/reports")
def ops_reports(kind: str = Query(default=""), limit: int = Query(default=30, ge=1, le=200)):
    return {"items": ops.list_reports(kind=kind, limit=limit)}


@app.get("/api/ops/schedule")
def ops_schedule():
    """每日定时任务：配置、今日是否到期、上次运行结果。"""
    return schedule_overview()


@app.post("/api/ops/schedule/run")
def ops_schedule_run(worker_id: str = Query(default="manual-api")):
    """立即执行到期任务，便于人工补跑或验证配置。

    走与常驻调度器相同的 claim/lease 状态机：已完成或正被其它 worker 持有的任务不会重复执行。
    """
    return {
        "executed": run_due(worker_id=worker_id),
        "storage": "sqlite:scheduled_jobs",
    }


@app.get("/api/ops/schedule/history")
def ops_schedule_history(
    job_key: str = Query(default=""), limit: int = Query(default=20, ge=1, le=200)
):
    """调度运行历史：含状态、尝试次数、run_id、错误与建议动作。"""
    return {"items": list_runs(job_key or None, limit=limit)}


@app.post("/api/ops/schedule/recover")
def ops_schedule_recover():
    """手动回收过期租约（启动时已自动执行一次）。"""
    recovered = recover_expired()
    return {"recovered": recovered, "count": len(recovered)}


@app.get("/api/publish/workbench")
def publish_workbench():
    """发布中心一屏所需：通道、账号、额度、可发布内容、当前会话。"""
    return publish_center.workbench()


@app.post("/api/jobs/{job_id}/copy/polish")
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
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except integrations.IntegrationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/publish/status")
def publish_status():
    return {
        **publisher_health(),
        "slot": publishing.slot_status(),
        "active_experiment": publishing.get_active_experiment(),
    }


@app.get("/api/publish/preflight")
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


@app.get("/api/publish/gate/{content_job_id}")
def publish_gate(content_job_id: int, account_id: str = Query(default="")):
    try:
        return content_gate.evaluate(content_job_id, account_id=account_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/publish/sessions")
def publish_sessions(
    status: str = Query(default=""), limit: int = Query(default=20, ge=1, le=100)
):
    return publishing.list_sessions(status=status, limit=limit)


@app.get("/api/publish/experiments")
def publish_experiments_list():
    return publishing.list_experiments()


@app.post("/api/publish/experiments")
def publish_experiments_set(payload: PublishExperimentInput):
    try:
        return publishing.set_experiment(
            payload.posts_per_day,
            reason=payload.reason,
            activated_by=payload.activated_by,
            min_interval_minutes=payload.min_interval_minutes,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/publish/report")
def publish_report(days: int = Query(default=7, ge=1, le=90)):
    return publishing.experiment_report(days=days)


@app.get("/api/publish/recovery")
def publish_recovery_list(
    status: str = Query(default=""), limit: int = Query(default=100, ge=1, le=500)
):
    return publishing.list_recovery_tasks(status=status, limit=limit)


@app.post("/api/publish/prepare")
def publish_prepare(payload: PublishPrepareInput):
    try:
        return publishing.prepare(
            payload.content_job_id,
            account_id=payload.account_id,
            mode=payload.mode,
            publish_form=payload.publish_form,
            allow_unbound=payload.browser_account_confirmation,
            account_key=payload.account_key,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@app.get("/api/publish/sessions/{session_id}")
def publish_session_get(session_id: str):
    try:
        return publishing.session_detail(session_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/publish/sessions/{session_id}/screenshot")
def publish_session_screenshot(session_id: str):
    """演练/发布后的页面截图，仅允许读取该会话目录内的文件。"""
    try:
        session = publisher.get_publish_session(session_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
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


@app.post("/api/publish/sessions/{session_id}/account")
def publish_session_account(session_id: str, payload: PublishAccountDecisionInput):
    try:
        if payload.decision == "confirm":
            return publishing.confirm_browser_account(session_id, payload.creator_name)
        return publishing.switch_browser_account(session_id)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@app.post("/api/publish/sessions/{session_id}/confirm")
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
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@app.post("/api/publish/sessions/{session_id}/cancel")
def publish_session_cancel(session_id: str):
    try:
        return publishing.cancel(session_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/publish/sessions/{session_id}/resolve")
def publish_session_resolve(session_id: str, payload: PublishResolveInput):
    try:
        return publishing.resolve_unknown(
            session_id,
            payload.resolution,
            resolved_by=payload.resolved_by,
            note=payload.note,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/publish/sessions/{session_id}/recovery")
def publish_session_recovery(session_id: str):
    try:
        return publishing.create_recovery_tasks(session_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/publish/sessions/{session_id}/outcome")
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
        raise HTTPException(status_code=400, detail=str(exc)) from exc
