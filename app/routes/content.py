from __future__ import annotations

from fastapi import APIRouter

from app.routes.common import *  # noqa: F401,F403

router = APIRouter()


@router.get("/api/profile")
def profile_get():
    return get_profile()


@router.put("/api/profile")
def profile_put(payload: ProfileInput):
    return save_profile(payload.model_dump())


@router.post("/api/profile/suggest")
def profile_suggest(payload: ProfileSuggestInput):
    try:
        return suggest_profile(payload.long_term_theme, payload.audience)
    except ValueError as exc:
        raise api_error(400, exc) from exc


@router.post("/api/rag/search")
def rag_search(payload: RetrievalInput):
    try:
        return rag_service.search(
            payload.query, payload.top_k, payload.include_unverified
        )
    except Exception as exc:
        raise api_error(500, exc) from exc


@router.post("/api/rag/import-signals")
def rag_import_signals(payload: KnowledgeImportSignalInput):
    try:
        return import_knowledge_as_signals(payload.chunk_ids)
    except ValueError as exc:
        raise api_error(400, exc) from exc


@router.get("/api/signals")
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
        raise api_error(400, exc) from exc


@router.post("/api/signals/import")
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


@router.get("/api/collection/runs")
def collection_runs_get(limit: int = Query(default=20, ge=1, le=100)):
    items = list_collection_runs(limit=limit)
    return {"items": items, "total": len(items)}


@router.get("/api/collection/runs/{run_id}/visual-summary")
def collection_visual_summary(run_id: str):
    if not run_is_visible(run_id):
        raise HTTPException(status_code=404, detail="采集记录不存在")
    return visual_summary.get_summary(run_id)


@router.post("/api/collection/runs/{run_id}/visual-analysis")
def collection_visual_analysis(run_id: str):
    if not run_is_visible(run_id):
        raise HTTPException(status_code=404, detail="采集记录不存在")
    return visual_summary.start_analysis(run_id)


@router.get("/api/visual-summary/latest")
def visual_summary_latest():
    return visual_summary.latest_summary()


@router.delete("/api/collection/runs/{run_id}")
def collection_run_delete(run_id: str):
    if not delete_collection_run(run_id):
        raise HTTPException(status_code=404, detail="采集记录不存在或已删除")
    return {"deleted": True, "run_id": run_id}


@router.delete("/api/collection/runs")
def collection_runs_clear():
    return {"deleted": clear_collection_runs()}


@router.post("/api/engagement/preview")
def engagement_preview(payload: EngagementPreviewInput):
    try:
        return analyze(payload.model_dump(), payload.stage)
    except Exception as exc:
        raise api_error(500, exc, prefix="规则初评失败") from exc


@router.get("/api/owner-accounts")
def owner_accounts_get():
    return {
        "items": owner_accounts.list_accounts(),
        "current_account_id": owner_accounts.current_account_id(),
    }


@router.get("/api/owner-accounts/current")
def owner_account_current_get():
    return owner_accounts.get_account(owner_accounts.current_account_id())


@router.post("/api/owner-accounts")
def owner_account_create(payload: dict):
    try:
        return owner_accounts.create_account(
            str(payload.get("display_name") or ""),
            payload.get("style") if isinstance(payload.get("style"), dict) else None,
        )
    except ValueError as exc:
        raise api_error(400, exc) from exc


@router.patch("/api/owner-accounts/{account_id}")
def owner_account_update(account_id: str, payload: dict):
    try:
        return owner_accounts.update_account(account_id, payload)
    except ValueError as exc:
        raise api_error(404, exc) from exc


@router.post("/api/owner-accounts/{account_id}/activate")
def owner_account_activate(account_id: str):
    try:
        account = owner_accounts.set_current_account(account_id)
    except ValueError as exc:
        raise api_error(404, exc) from exc
    try:
        from app.services import security_events

        security_events.record(
            "account_switch",
            account_id=account["id"],
            action="activate",
            outcome="ok",
            detail={"display_name": account["display_name"]},
        )
    except Exception:  # noqa: BLE001 - 审计失败不阻断账号切换，但必须留痕
        LOGGER.exception("账号切换审计写入失败 account_id=%s", account["id"])
    return account
