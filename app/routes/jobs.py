from __future__ import annotations

from fastapi import APIRouter

from app.routes.common import *  # noqa: F401,F403

router = APIRouter()


@router.get("/api/tasks/{task_id}")
def task_status_get(task_id: str):
    task = task_runs.get(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="任务不存在")
    _assert_task_visible(task)
    return task


@router.get("/api/topics")
def topics_get():
    return list_topics(account_id=owner_accounts.current_account_id())


@router.post("/api/topics/generate")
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
        raise api_error(500, exc) from exc


@router.get("/api/topics/generate/{task_id}")
def topics_generate_status(task_id: str):
    task = topic_tasks.get_generation_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="选题生成任务不存在或已过期")
    _assert_task_visible(task)
    return task


@router.get("/api/jobs")
def jobs_get():
    return list_jobs(account_id=owner_accounts.current_account_id())


@router.get("/api/jobs/{job_id}")
def jobs_detail(job_id: int):
    return _owned_job(job_id)


@router.post("/api/jobs")
def jobs_create(payload: JobCreateInput):
    try:
        return create_job(
            payload.topic_card_id,
            background=payload.background,
            account_id=owner_accounts.current_account_id(),
        )
    except ValueError as exc:
        raise api_error(404, exc) from exc


@router.post("/api/jobs/batch")
def jobs_batch_create(payload: JobBatchCreateInput):
    """批量从选题卡建草稿；来自身份与归属的冲突逐条跳过，不整体失败。"""
    try:
        return create_jobs_batch(
            payload.topic_card_ids,
            background=payload.background,
            account_id=owner_accounts.current_account_id(),
        )
    except ValueError as exc:
        raise api_error(400, exc) from exc


@router.get("/api/jobs/{job_id}/draft-status")
def job_draft_status(job_id: int):
    try:
        get_job(job_id, owner_accounts.current_account_id())
    except ValueError as exc:
        raise api_error(404, exc) from exc
    return job_drafts.get_job_draft_status(job_id)


@router.patch("/api/jobs/{job_id}")
def jobs_update(job_id: int, payload: JobUpdateInput):
    _owned_job(job_id)
    try:
        return update_job(job_id, payload.model_dump())
    except ValueError as exc:
        raise api_error(400, exc) from exc


@router.get("/api/jobs/{job_id}/metrics")
def job_metrics(job_id: int):
    try:
        return note_metrics.list_for_job(
            job_id, account_id=owner_accounts.current_account_id()
        )
    except ValueError as exc:
        raise api_error(404, exc) from exc


@router.post("/api/jobs/{job_id}/metrics/capture")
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
        raise api_error(400, exc) from exc


@router.post("/api/jobs/{job_id}/metrics/manual")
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
        raise api_error(400, exc) from exc


@router.get("/api/jobs/{job_id}/preflight")
def job_preflight(job_id: int):
    try:
        return preflight.check_job(
            job_id, account_id=owner_accounts.current_account_id()
        )
    except content_gate.MissingAssetFiles as exc:
        # 素材文件缺失属于用户侧数据不一致：409 + 可读文案，不要 500。
        raise api_error(409, exc) from exc
    except ValueError as exc:
        raise api_error(404, exc) from exc


@router.get("/api/usage/summary")
def usage_summary(days: int = Query(default=30, ge=1, le=365)):
    return usage_events.summary(
        account_id=owner_accounts.current_account_id(), days=days
    )


@router.get("/api/review")
def review(window_hours: int = Query(default=168)):
    try:
        return note_review.review(
            account_id=owner_accounts.current_account_id(),
            window_hours=window_hours,
        )
    except ValueError as exc:
        raise api_error(400, exc) from exc


@router.get("/api/web-models/status")
def web_models_status():
    return web_model_health()


@router.get("/api/web-models/runs")
def web_model_runs():
    return list_web_model_runs()


@router.post("/api/web-models/generate")
def web_model_generate(payload: WebModelGenerateInput):
    _owned_job(payload.content_job_id)
    try:
        return create_web_model_run(payload.content_job_id, payload.provider)
    except ValueError as exc:
        raise api_error(400, exc) from exc
    except RuntimeError as exc:
        raise api_error(409, exc) from exc


@router.get("/api/web-models/runs/{run_id}")
def web_model_run_get(run_id: str):
    try:
        return get_web_model_run(run_id)
    except ValueError as exc:
        raise api_error(404, exc) from exc


@router.get("/api/jobs/{job_id}/asset-summary")
def job_asset_summary(job_id: int):
    _owned_job(job_id)
    try:
        return {
            "summary": asset_sets.summary(job_id),
            "items": asset_sets.list_assets(job_id),
        }
    except ValueError as exc:
        raise api_error(404, exc) from exc


@router.get("/api/jobs/{job_id}/publish-package")
def job_publish_package(job_id: int, set_id: str = Query(default="")):
    """导出人工发布包：只打包选中图片，按封面/顺序命名，并带发布说明。"""
    try:
        job = _owned_job(job_id)
        assets = asset_sets.package_assets(job_id, set_id=set_id or None)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="内容任务不存在") from exc
    if not assets:
        raise HTTPException(status_code=400, detail="当前任务没有选中的图片，请先在素材管理里选择")
    title = str(job.get("selected_title") or job.get("working_title") or "").strip()
    body = str(job.get("body") or "").strip()
    tags = [str(tag).strip() for tag in (job.get("tags") or []) if str(tag).strip()]
    copy_text = (
        f"标题：{title or '（未填写）'}\n\n"
        f"正文：\n{body or '（未填写）'}\n\n"
        f"标签：{' '.join('#' + tag.lstrip('#') for tag in tags) or '（未填写）'}\n\n"
        f"图片数量：{len(assets)} 张\n"
    )
    readme = (
        "即创 · 小红书自主化运营平台 · 人工发布包\n"
        "====================================\n\n"
        "安全模式说明：平台默认不自动点击发布。请由本人打开小红书 App/网页端，\n"
        "上传本包图片，复制文案后人工核对、发布。\n\n"
        f"图片数量：{len(assets)} 张\n"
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
        "assets": [
            {
                "order": index,
                "file": "",
                "role": item.get("role") or "",
                "is_cover": bool(item.get("is_cover")),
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
