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
    JobBatchCreateInput,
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
    RecoverySkipInput,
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
    ProviderSelectionInput,
    ProviderTestInput,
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
    create_jobs_batch,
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


def _assert_task_visible(task: dict):
    account_id = str(task.get("account_id") or "")
    if account_id and account_id != owner_accounts.current_account_id():
        raise HTTPException(status_code=404, detail="任务不存在")


def _owned_job(job_id: int):
    """按当前运营者账号取任务；跨账号一律按不存在处理。"""
    try:
        return get_job(job_id, owner_accounts.current_account_id())
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="内容任务不存在") from exc


def _calendar_now() -> str:
    return datetime.now().astimezone().isoformat()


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


# --- 统一错误出口 ---------------------------------------------------------
# R3：路由层之前把 detail 直接写成 str(exc)，把 SQL、文件路径、第三方库报错
# 原样返回给客户端（既是信息泄漏，也让同一类失败在不同接口有不同形状）。
# 这里统一收敛：可读的中文领域消息给客户端，异常原文与调用栈只进服务端日志。

_CJK = re.compile(r"[\u4e00-\u9fff]")

_DEFAULT_ERROR_TEXT = {
    400: "请求参数不合法",
    401: "未通过身份校验",
    403: "没有权限执行该操作",
    404: "资源不存在",
    409: "当前状态不允许该操作",
    422: "请求参数不合法",
    429: "操作过于频繁，请稍后再试",
    500: "服务内部错误",
    502: "上游服务返回异常",
    503: "服务当前不可用",
}


def client_error_text(exc: BaseException, *, limit: int = 120) -> str:
    """异常信息里可以安全外发的那部分：只有短小的中文领域消息。"""
    text = str(exc).strip()
    if not text or len(text) > limit or "\n" in text or not _CJK.search(text):
        return ""
    return text


def api_error(
    status_code: int, exc: BaseException, *, prefix: str = "", detail: str = ""
) -> HTTPException:
    """构造对外 HTTPException：detail 可读、可定位，但绝不含内部异常原文。

    用法与原实现等价，只是把「HTTPException(status_code=400, detail=异常原文)」
    换成 `raise api_error(400, exc)`；领域异常（中文校验信息）仍原样透传，其余
    异常按状态码给通用文案，完整堆栈写服务端日志。
    """
    fallback = detail or _DEFAULT_ERROR_TEXT.get(status_code, "请求处理失败")
    reason = client_error_text(exc)
    if prefix:
        message = f"{prefix}：{reason}" if reason else f"{prefix}，{fallback}（详情见服务端日志）"
    elif reason:
        message = reason
    else:
        message = f"{fallback}（详情见服务端日志）"
    LOGGER.warning(
        "接口失败 status=%s detail=%s", status_code, exc, exc_info=exc if exc.__traceback__ else None
    )
    return HTTPException(status_code=status_code, detail=message)


__all__ = [name for name in globals() if not name.startswith("__")]
