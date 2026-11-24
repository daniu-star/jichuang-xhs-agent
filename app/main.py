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
from fastapi.middleware.gzip import GZipMiddleware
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
from app.services.local_guard import install_local_guard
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
from app.routes import register_routers
from app.routes.common import (  # noqa: F401 - 保留 main 模块属性，兼容旧引用
    _assert_task_visible,
    _brief_sentence,
    _calendar_now,
    _image_prompt,
    _image_set_prompt,
    _owned_job,
    _resolve_window,
)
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
    # 发布会话恢复：上次进程崩溃/重启可能把 publish_sessions 留在 starting 等
    # 进行中状态，而 prepare_publish 的全局闸门会因此永久拒绝新发布。启动时先
    # 按证据（worker 心跳、命令文件、超时）收敛一次；prepare_publish 内部也会自愈。
    stale = publisher.recover_stale_sessions(reason="startup")
    if stale.get("recovered"):
        LOGGER.warning("启动时收敛残留发布会话 %d 条", len(stale["recovered"]))
    scheduler = None
    if settings.enable_scheduler:
        scheduler = Scheduler()
        scheduler.start()
    try:
        yield
    finally:
        # 关闭顺序（runtime.md §1.4）：先收发布通道，再停调度器。
        # 若先停调度器，关闭期间仍在跑的 worker 可能刚好写回终态，被后面的
        # 收敛逻辑当成残留会话误收；同时全局发布闸门必须在进程还活着时释放。
        try:
            killed = publisher.shutdown_workers()
            if killed:
                LOGGER.warning("关闭时强制终止发布 worker %d 个", killed)
        except Exception:  # noqa: BLE001 - 关闭阶段的清理失败只能记日志，不能掩盖退出
            LOGGER.exception("关闭发布 worker 失败")
        try:
            publisher.recover_stale_sessions(reason="shutdown", shutdown=True)
        except Exception:  # noqa: BLE001 - 同上，关闭阶段不再向外抛
            LOGGER.exception("关闭时收敛发布会话失败")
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
# R2-1：本机边界（Host/Origin 校验）必须装在后，Starlette 后加的中间件更靠外、先执行。
install_local_guard(app)
# V2-0-01：健康/就绪路由独立成模块，main.py 不再承载具体探测逻辑。
app.include_router(health_router)
# R3：业务路由按域拆分到 app/routes/*，main.py 只保留装配与基础设施。
register_routers(app)
static_dir = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")
# R2-2：静态资源与 JSON 响应在传输层压缩；StreamingResponse（发布包 zip）本身已压缩，
# GZip 会因已有 content-encoding/压缩收益为负而跳过，不重复压。
app.add_middleware(GZipMiddleware, minimum_size=1024)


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


















































































































































































































































































































