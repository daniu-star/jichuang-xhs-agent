from __future__ import annotations

from fastapi import APIRouter

from app.routes.common import *  # noqa: F401,F403

router = APIRouter()


@router.get("/api/jobs/{job_id}/assets")
def job_assets(job_id: int, set_id: str = Query(default="")):
    _owned_job(job_id)
    try:
        return asset_sets.list_assets(job_id, set_id=set_id or None)
    except ValueError as exc:
        raise api_error(404, exc) from exc


@router.patch("/api/jobs/{job_id}/assets/selection")
def job_assets_selection(job_id: int, payload: AssetSelectionInput):
    _owned_job(job_id)
    try:
        items = asset_sets.update_selection(
            job_id, payload.asset_ids, cover_asset_id=payload.cover_asset_id
        )
        return {"items": items, "summary": asset_sets.summary(job_id)}
    except ValueError as exc:
        raise api_error(400, exc) from exc


@router.patch("/api/jobs/{job_id}/assets/order")
def job_assets_order(job_id: int, payload: AssetOrderInput):
    _owned_job(job_id)
    try:
        items = asset_sets.reorder(job_id, payload.asset_ids)
        return {"items": items, "summary": asset_sets.summary(job_id)}
    except ValueError as exc:
        raise api_error(400, exc) from exc


@router.delete("/api/jobs/{job_id}/assets/{asset_id}")
def job_asset_delete(job_id: int, asset_id: int):
    _owned_job(job_id)
    try:
        return {"items": asset_sets.delete_asset(job_id, asset_id), "summary": asset_sets.summary(job_id)}
    except ValueError as exc:
        raise api_error(404, exc) from exc


@router.post("/api/jobs/{job_id}/assets/cleanup")
def job_assets_cleanup(job_id: int):
    _owned_job(job_id)
    try:
        return asset_sets.cleanup_unselected(job_id)
    except ValueError as exc:
        raise api_error(404, exc) from exc


@router.post("/api/jobs/{job_id}/assets")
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


@router.get("/api/jobs/{job_id}/assets/{filename}")
def job_asset_file(job_id: int, filename: str):
    _owned_job(job_id)
    safe_name = Path(filename).name
    path = settings.assets_dir / str(job_id) / safe_name
    if not path.exists() or not path.is_file():
        raise HTTPException(status_code=404, detail="图片不存在")
    return FileResponse(path)


@router.get("/api/workspace")
def workspace_get():
    return integrations.public_workspace()


@router.put("/api/workspace")
def workspace_update(payload: WorkspaceUpdateInput):
    try:
        return integrations.update_workspace(payload.model_dump())
    except integrations.IntegrationError as exc:
        raise api_error(400, exc) from exc


@router.post("/api/workspace/providers/{kind}/test")
def workspace_provider_test(kind: str, payload: ProviderTestInput):
    """测试连接：始终返回 200 结构（ok=false 便于前端展示，不弹 4xx）。"""
    return integrations.test_provider(
        kind,
        payload.preset,
        payload.model,
        api_key=payload.api_key,
        base_url=payload.base_url,
        allow_insecure=payload.allow_insecure,
    )


@router.post("/api/jobs/{job_id}/images/generate")
def job_images_generate(job_id: int, payload: ImageGenerateInput):
    job = _owned_job(job_id)
    if payload.mode == "image_set" and payload.count >= 2:
        try:
            built = image_set.build_set(job_id, payload.count, style=payload.style or "")
        except ValueError as exc:
            raise api_error(404, exc) from exc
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
                # R14：异常原文可能含上游响应/本机路径，返回前统一收敛。
                LOGGER.warning("单张图片生成失败：%s", type(exc).__name__, exc_info=True)
                errors.append(
                    {
                        "index": image.get("index"),
                        "role": image.get("role"),
                        "role_label": image.get("role_label"),
                        "error": client_error_text(exc) or "生成失败（详情见服务端日志）",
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
            # 上游异常原文只进日志：对外给固定、可行动的文案，避免把上游返回体/
            # URL/模型名透给前端（R10-3）。
            LOGGER.error("配图生成失败 job=%s errors=%s", job_id, errors[:5])
            raise HTTPException(
                status_code=502,
                detail="配图生成失败：图片服务没有返回可用图片，请稍后重试",
            )
        try:
            asset_sets.register_generated(
                job_id,
                items,
                label=f"AI 分镜 {len(items)} 张",
                prompt_hash=asset_sets.prompt_hash(chr(10).join(prompts)),
            )
            rows = {
                row["filename"]: row
                for row in asset_sets.list_assets(job_id)
                if row.get("selected")
            }
            for item in items:
                row = rows.get(Path(item.get("path") or "").name)
                if row:
                    item["asset_id"] = row["id"]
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
        except Exception:  # noqa: BLE001 - 图片已生成，登记失败不要丢弃结果
            LOGGER.exception("配图登记失败 job=%s", job_id)
        return {"items": images, "prompt": prompt, "count": len(images)}
    except integrations.IntegrationError as exc:
        raise api_error(400, exc) from exc
    except Exception as exc:  # noqa: BLE001 - 外部服务错误只回可读信息
        raise api_error(502, exc, prefix="配图生成失败") from exc


@router.post("/api/jobs/{job_id}/images/regenerate")
def job_images_regenerate(job_id: int, payload: ImageRegenerateInput):
    job = _owned_job(job_id)
    try:
        built = image_set.build_set(job_id, payload.count, style=payload.style or "")
    except ValueError as exc:
        raise api_error(404, exc) from exc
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
        raise api_error(502, exc, prefix="单张重生成失败") from exc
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
            asset = asset_sets.get_asset(job_id, int(asset["id"])) or asset
    except ValueError as exc:
        raise api_error(400, exc) from exc
    return {
        "item": item,
        "asset": asset,
        "plan_item": target,
        "elapsed_ms": elapsed_ms,
        "model": item.get("model") or "",
    }
