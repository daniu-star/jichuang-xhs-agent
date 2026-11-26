from __future__ import annotations

from fastapi import APIRouter

from app.routes.common import *  # noqa: F401,F403

router = APIRouter()


@router.post("/api/jobs/{job_id}/assets/{asset_id}/evaluate")
def job_asset_evaluate(job_id: int, asset_id: int):
    _owned_job(job_id)
    try:
        return image_quality.evaluate_asset(job_id, asset_id)
    except ValueError as exc:
        raise api_error(404, exc) from exc
    except Exception as exc:  # noqa: BLE001 - VLM 错误只回可读信息
        raise api_error(502, exc, prefix="质量评估失败") from exc


@router.patch("/api/jobs/{job_id}/assets/{asset_id}/quality")
def job_asset_quality(job_id: int, asset_id: int, payload: ImageQualityScoreInput):
    _owned_job(job_id)
    try:
        return image_quality.set_manual_score(job_id, asset_id, payload.manual_score)
    except ValueError as exc:
        raise api_error(404, exc) from exc


@router.post("/api/jobs/{job_id}/visual-direction")
def job_visual_direction(job_id: int, payload: VisualDirectionInput):
    _owned_job(job_id)
    try:
        return image_direction.get_direction(
            job_id, refresh=payload.refresh, allow_llm=True
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="内容任务不存在") from exc
    except Exception as exc:  # noqa: BLE001 - 外部模型错误只回可读信息
        raise api_error(502, exc, prefix="配图方向生成失败") from exc


@router.post("/api/vision/analyze")
def vision_analyze(payload: VisionAnalyzeInput):
    focus = payload.focus.strip() or "这张图为什么有效？适合什么账号借鉴？有哪些风险？"
    try:
        return integrations.analyze_image(
            payload.image_url, focus, job_id=payload.job_id
        )
    except integrations.IntegrationError as exc:
        raise api_error(400, exc) from exc
    except Exception as exc:  # noqa: BLE001
        raise api_error(502, exc, prefix="图片分析失败") from exc


@router.get("/api/creator/status")
def creator_status():
    return integrations.creator_status()


@router.put("/api/creator/cookie")
def creator_cookie_save(payload: CreatorCookieInput):
    try:
        result = integrations.save_creator_cookie(payload.cookie)
        from app.connectors import xhs_creator

        xhs_creator.clear_cache()
        return result
    except integrations.IntegrationError as exc:
        raise api_error(400, exc) from exc


@router.get("/api/creator/insights")
def creator_insights_api(
    account_key: str = Query(default=""),
    refresh: bool = Query(default=False),
):
    return creator_insights.get_insights(account_key, refresh=refresh)


@router.get("/api/creator/overview")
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
        # R14：连接器异常原文可能含 URL/本机路径/Cookie 文件位置，只回读文案。
        LOGGER.warning("创作者数据读取失败：%s", type(exc).__name__, exc_info=True)
        return {
            **status,
            "status": "error",
            "metrics": None,
            "items": [],
            "message": client_error_text(exc) or "创作者数据读取失败（详情见服务端日志）",
            "note": "创作者 Cookie 已配置，但本次读取失败；不展示推测数据。",
        }
