from __future__ import annotations

from fastapi import APIRouter

from app.routes.common import *  # noqa: F401,F403

router = APIRouter()


@router.post("/api/accounts/collect-due")
def accounts_collect_due(limit: int = Query(default=0, ge=0, le=50)):
    try:
        return collect_due_targets(limit=limit or None)
    except RuntimeError as exc:
        raise api_error(409, exc) from exc


@router.get("/api/accounts/topic-proposals")
def accounts_proposals_list(
    account_id: str = Query(default=""), status: str = Query(default="")
):
    return list_topic_proposals(account_id=account_id or None, status=status or None)


@router.post("/api/accounts/topic-proposals/{proposal_id}/confirm")
def accounts_proposal_confirm(proposal_id: int, payload: TopicProposalConfirmInput):
    try:
        return confirm_topic_proposal(
            proposal_id, confirmed_by=payload.confirmed_by, note=payload.note
        )
    except WatchTargetError as exc:
        raise api_error(400, exc) from exc


@router.post("/api/accounts/topic-proposals/{proposal_id}/reject")
def accounts_proposal_reject(proposal_id: int, payload: TopicProposalConfirmInput):
    try:
        return reject_topic_proposal(
            proposal_id, rejected_by=payload.confirmed_by, note=payload.note
        )
    except WatchTargetError as exc:
        raise api_error(400, exc) from exc


@router.post("/api/accounts")
def accounts_create(payload: WatchTargetInput):
    try:
        return create_watch_target(payload.model_dump())
    except WatchTargetError as exc:
        raise api_error(400, exc) from exc


@router.get("/api/accounts")
def accounts_list(status: str = Query(default="")):
    return list_watch_targets(status=status or None)


@router.post("/api/accounts/recommend")
def accounts_recommend(payload: AccountRecommendInput):
    try:
        return account_recommend.recommend_accounts(payload.keyword, payload.limit)
    except ValueError as exc:
        raise api_error(400, exc) from exc
    except Exception as exc:  # noqa: BLE001 - 外部搜索失败需要可读提示
        raise api_error(502, exc, prefix="账号推荐失败") from exc


@router.post("/api/accounts/{account_id}/pause")
def accounts_pause(account_id: str, reason: str = Query(default="")):
    try:
        return pause_watch_target(account_id, reason=reason)
    except WatchTargetError as exc:
        raise api_error(404, exc) from exc


@router.post("/api/accounts/{account_id}/resume")
def accounts_resume(account_id: str):
    try:
        return resume_watch_target(account_id)
    except WatchTargetError as exc:
        raise api_error(404, exc) from exc


@router.post("/api/accounts/{account_id}/identity/resolve")
def account_identity_resolve(account_id: str):
    """重新解析目标账号的平台用户 ID（不猜测，解析失败只更新状态并说明原因）。

    账号不存在返回 404（与其它账号接口一致）；平台 ID 冲突等业务问题返回 400。
    """
    try:
        return resolve_identity(account_id)
    except WatchTargetError as exc:
        status_code = 404 if "不存在" in str(exc) else 400
        raise api_error(status_code, exc) from exc
    except ValueError as exc:
        raise api_error(404, exc) from exc


@router.post("/api/accounts/{account_id}/capture")
def accounts_capture(account_id: str, payload: AccountCaptureInput):
    try:
        return capture_account(
            account_id,
            {"notes": payload.notes, "account": payload.account},
            source=payload.source,
            captured_at=payload.captured_at,
        )
    except WatchTargetError as exc:
        raise api_error(400, exc) from exc


@router.post("/api/accounts/{account_id}/topic-proposals")
def accounts_propose(account_id: str, payload: AccountTopicProposalInput):
    try:
        return propose_topic(account_id, payload.model_dump())
    except WatchTargetError as exc:
        raise api_error(400, exc) from exc


@router.get("/api/accounts/{account_id}/summary")
def accounts_summary(account_id: str, days: int = Query(default=30)):
    try:
        return account_summary(account_id, days=days)
    except WatchTargetError as exc:
        raise api_error(404, exc) from exc


@router.get("/api/accounts/{account_id}/compare")
def accounts_compare(account_id: str, days: int = Query(default=30)):
    try:
        return compare_with_company(account_id, days=days)
    except WatchTargetError as exc:
        raise api_error(404, exc) from exc


@router.get("/api/accounts/{account_id}")
def accounts_get(account_id: str):
    try:
        return get_watch_target(account_id)
    except WatchTargetError as exc:
        raise api_error(404, exc) from exc


@router.put("/api/accounts/{account_id}")
def accounts_update(account_id: str, payload: WatchTargetUpdateInput):
    try:
        return update_watch_target(
            account_id, payload.model_dump(exclude_unset=True)
        )
    except WatchTargetError as exc:
        raise api_error(400, exc) from exc


@router.delete("/api/accounts/{account_id}")
def accounts_delete(account_id: str):
    try:
        return delete_watch_target(account_id)
    except WatchTargetError as exc:
        raise api_error(404, exc) from exc
