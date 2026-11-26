"""采集：到期判定、采集执行与错误分类、上游抓取。"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Callable

from app.db import connect, utc_now
from app.services import account_identity, behavior, collection
from app.services.metrics import parse_timestamp
from app.services.accounts_ops.config import MAX_NOTES_PER_CAPTURE, PROFILE_VERSION, STATUS_ACTIVE, WatchTargetError
from app.services.accounts_ops.targets import _author_keys, _identity_warning, _resolve_window, _write_identity, get_watch_target, list_watch_targets, pause_watch_target, resolve_identity
from app.services.error_logging import _log_suppressed_error

def due_targets(now: datetime | None = None) -> list[dict[str, Any]]:
    """按刷新频率找出到期的观察账号；manual 账号不会自动到期。"""
    now = now or datetime.now(timezone.utc)
    due: list[dict[str, Any]] = []
    for target in list_watch_targets(status=STATUS_ACTIVE):
        if target["refresh_policy"] == "manual":
            continue
        if not target["refresh_minutes"]:
            continue
        last = target.get("last_success_at")
        if not last:
            due.append(target)
            continue
        age_minutes = (now - parse_timestamp(last)).total_seconds() / 60
        if age_minutes >= target["refresh_minutes"]:
            due.append(target)
    return due

# --- 3-02 发布快照 ---------------------------------------------------------


def _mark_result(account_id: str, *, ok: bool, error: str = "") -> None:
    now = utc_now()
    with connect() as conn:
        if ok:
            conn.execute(
                """
                UPDATE watch_targets SET last_success_at = ?, last_error = NULL,
                    updated_at = ? WHERE account_id = ?
                """,
                (now, now, account_id),
            )
        else:
            conn.execute(
                """
                UPDATE watch_targets SET last_error_at = ?, last_error = ?,
                    updated_at = ? WHERE account_id = ?
                """,
                (now, error, now, account_id),
            )

def _classify_error(message: str) -> str:
    lower = (message or "").lower()
    if any(
        token in lower
        for token in ("平台用户 id", "platform_user_id", "账号身份", "identity")
    ):
        return "identity_unverified"
    if any(token in lower for token in ("登录", "cookie", "未配置", "鉴权", "401", "login")):
        return "login_expired"
    if any(token in lower for token in ("验证码", "captcha", "验证")):
        return "captcha"
    if any(token in lower for token in ("结构", "字段", "structure", "keyerror")):
        return "structure_changed"
    return "network_transient"

def capture_account(
    account_id: str,
    payload: dict[str, Any],
    *,
    source: str = "manual",
    captured_at: Any = None,
    refresh_policy: str | None = None,
) -> dict[str, Any]:
    """保存一次账号刷新结果：账号级指标 + 内容快照；相同内容不重复写入。"""
    from app.services import trends

    target = get_watch_target(account_id)
    window_minutes = _resolve_window(target["refresh_policy"])
    identity_note = _identity_warning(target)
    if (
        not identity_note["platform_user_id"]
        and identity_note["identity_status"]
        in (account_identity.IDENTITY_VERIFIED, account_identity.IDENTITY_RESOLVED)
    ):
        # 状态声称身份已确认、却没有平台用户 ID：按实际字段修正并保留原因
        _write_identity(
            account_id,
            platform_user_id="",
            identity_status=account_identity.IDENTITY_UNVERIFIED,
            identity_source=str(target.get("identity_source") or ""),
        )
        target = get_watch_target(account_id)
        identity_note = _identity_warning(target)
    author_key = identity_note["author_key"]
    author_keys = _author_keys(target)
    notes = list(payload.get("notes") or [])
    if len(notes) > MAX_NOTES_PER_CAPTURE:
        raise WatchTargetError(f"单次刷新最多 {MAX_NOTES_PER_CAPTURE} 条内容")
    for note in notes:
        if isinstance(note, dict):
            # 快照归属优先用平台用户 ID；没有时退回内部账号键（不用来源链接）
            note.setdefault("author_id", author_key)

    run = collection.create_run(
        task_type="account_watch",
        target_kind="account",
        target_value=account_id,
        config={
            "refresh_policy": refresh_policy or target["refresh_policy"],
            "profile_version": PROFILE_VERSION,
            "max_notes": MAX_NOTES_PER_CAPTURE,
        },
        requested_limit=MAX_NOTES_PER_CAPTURE,
        window_minutes=window_minutes,
    )["run"]
    run_id = run["id"]

    collection.set_stage(run_id, "normalize")
    placeholders = ",".join("?" for _ in author_keys) or "''"
    with connect() as conn:
        known = {
            row["content_id"]
            for row in conn.execute(
                "SELECT DISTINCT content_id FROM note_snapshots"
                f" WHERE author_id IN ({placeholders})",
                tuple(author_keys),
            ).fetchall()
        }
    ingested = trends.ingest_notes(
        run_id,
        notes,
        source=source,
        window_minutes=window_minutes,
        captured_at=captured_at,
        finish=False,
    )
    new_ids = [cid for cid in ingested["content_ids"] if cid not in known]

    account_counts = payload.get("account") or {}
    collection.upsert_author(
        author_id=author_key,
        name=str(account_counts.get("name") or target["display_name"] or author_key),
        source=source,
        description=str(account_counts.get("description") or ""),
        follower_count=account_counts.get("follower_count"),
        following_count=account_counts.get("following_count"),
        note_count=account_counts.get("note_count"),
        observed_at=captured_at,
    )
    author_snapshot = collection.save_author_snapshot(
        author_id=author_key,
        counts={
            "follower_count": account_counts.get("follower_count"),
            "following_count": account_counts.get("following_count"),
            "note_count": account_counts.get("note_count"),
            "likes_total": account_counts.get("likes_total"),
        },
        source=source,
        run_id=run_id,
        captured_at=captured_at,
        window_minutes=window_minutes,
    )

    collection.set_stage(run_id, "persist")
    collection.finish_run(
        run_id,
        collection.RUN_COMPLETED,
        collected_count=ingested["raw_saved"],
        new_count=ingested["new_snapshots"],
        updated_count=ingested["updated_snapshots"],
    )
    _mark_result(account_id, ok=True)
    return {
        "account_id": account_id,
        "run_id": run_id,
        "window_minutes": window_minutes,
        "new_contents": len(new_ids),
        "seen_again": len(ingested["content_ids"]) - len(new_ids),
        "new_snapshots": ingested["new_snapshots"],
        "rejected": ingested["rejected"],
        "account_snapshot": author_snapshot,
        "author_key": author_key,
        "identity": identity_note,
        "target": get_watch_target(account_id),
    }

def fetch_account_via_spider(account_id: str, limit: int) -> dict[str, Any]:
    """真实采集入口：必须有平台用户 ID；没有 Cookie 或依赖缺失时直接抛出，不伪造数据。"""
    from app.connectors.spider_xhs import spider_xhs

    target = get_watch_target(account_id)
    platform_user_id = str(target.get("platform_user_id") or "")
    if not platform_user_id:
        # 旧账号可能只有来源链接：先在本地解析一次，解析不出来就停止，不猜测
        resolved = resolve_identity(account_id)
        platform_user_id = str(resolved.get("platform_user_id") or "")
        if not platform_user_id:
            raise account_identity.IdentityError(
                "观察账号缺少平台用户 ID，无法采集："
                f"{resolved.get('reason') or '来源链接无法解析'}",
                code="platform_user_id_missing",
            )
        target = get_watch_target(account_id)
    notes = spider_xhs.fetch_user_notes(
        platform_user_id, limit, source_url=str(target.get("source_url") or "")
    )
    profile = spider_xhs.fetch_user_profile(platform_user_id)
    return {"notes": notes, "account": profile}

def collect_due_targets(
    *,
    fetcher: Callable[[str, int], dict[str, Any]] | None = None,
    limit: int | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    """串行刷新到期账号；单个账号异常只暂停该账号，不影响其他任务。"""
    fetch = fetcher or fetch_account_via_spider
    targets = due_targets(now=now)
    if limit:
        targets = targets[:limit]
    results: list[dict[str, Any]] = []
    paused: list[dict[str, Any]] = []
    succeeded = 0
    # 5.2.A：观察类任务独立预算，达到当日预算后自动停止；
    # 采集节奏由账号自身刷新策略决定，因此不叠加全局冷却
    budget = behavior.daily_budget_status("observe", enforce_cooldown=False)
    for target in targets:
        account_id = target["account_id"]
        account_budget = behavior.daily_budget_status(
            "observe", account_id, enforce_cooldown=False
        )
        if not budget["allowed"] or not account_budget["allowed"]:
            reason = budget["reason"] if not budget["allowed"] else account_budget["reason"]
            results.append(
                {
                    "account_id": account_id,
                    "ok": False,
                    "skipped": True,
                    "message": f"观察任务预算不允许：{reason}",
                }
            )
            continue
        task_id = f"observe-{account_id}-{utc_now()}"
        try:
            behavior.acquire_task_lock("observe", account_id, task_id, ttl_minutes=15)
        except behavior.TaskBlocked as exc:
            results.append(
                {"account_id": account_id, "ok": False, "skipped": True, "message": str(exc)}
            )
            continue
        try:
            payload = fetch(account_id, MAX_NOTES_PER_CAPTURE)
            outcome = capture_account(account_id, payload, source="spider_xhs")
            succeeded += 1
            behavior.log_action(
                task_id,
                "observe",
                "capture",
                "capture_account",
                account_id=account_id,
                target=account_id,
                detail={
                    "new_contents": outcome.get("new_contents"),
                    "new_snapshots": outcome.get("new_snapshots"),
                },
            )
            results.append({"account_id": account_id, "ok": True, "detail": outcome})
        except Exception as exc:  # noqa: BLE001 - 账号之间必须隔离
            # broad-except: 边界层，账号之间必须隔离；失败已写行为日志与 run 记录
            _log_suppressed_error("采集单个账号失败", exc)
            message = str(exc)
            error_type = _classify_error(message)
            behavior.log_action(
                task_id,
                "observe",
                "fetch_list",
                "capture_account",
                account_id=account_id,
                target=account_id,
                ok=False,
                detail={"error_type": error_type, "message": message},
            )
            behavior.log_anomaly(
                task_id,
                "observe",
                [error_type],
                account_id=account_id,
                stage="fetch_list",
            )
            run = collection.create_run(
                task_type="account_watch",
                target_kind="account",
                target_value=account_id,
                config={"refresh_policy": target["refresh_policy"], "failed": True},
                window_minutes=_resolve_window(target["refresh_policy"]),
            )["run"]
            collection.record_failure(
                run["id"], stage="fetch_list", error_type=error_type, message=message
            )
            _mark_result(account_id, ok=False, error=message)
            entry = {
                "account_id": account_id,
                "ok": False,
                "error_type": error_type,
                "message": message,
                "run_id": run["id"],
            }
            policy = collection.ERROR_POLICY.get(error_type, {})
            if not policy.get("retryable", False):
                pause_watch_target(account_id, f"{error_type}: {message}"[:400])
                entry["paused"] = True
                paused.append({"account_id": account_id, "reason": error_type})
            results.append(entry)
        finally:
            behavior.release_task_lock("observe", account_id, task_id)
    return {
        "attempted": len(targets),
        "succeeded": succeeded,
        "failed": len(targets) - succeeded,
        "paused": paused,
        "results": results,
    }
