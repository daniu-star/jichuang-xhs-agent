"""观察目标：创建/更新/暂停/恢复/删除、身份与作者键。"""

from __future__ import annotations

from typing import Any
import sqlite3

from app.db import connect, row_dict, utc_now
from app.services import account_identity
from app.services.accounts_ops.config import DEFAULT_REFRESH_POLICY, DEFAULT_WINDOW_MINUTES, REFRESH_POLICIES, STATUS_ACTIVE, STATUS_PAUSED, WatchTargetError, _freshness_for

# --- 3-01 观察列表 ---------------------------------------------------------


def _normalise_target(row: dict[str, Any]) -> dict[str, Any]:
    item = dict(row)
    item["analysis_allowed"] = bool(item.get("analysis_allowed"))
    item["freshness"] = _freshness_for(item)
    # 历史行在迁移时已回填 internal_account_key = account_id（旧库没有该列时兜底）
    item["internal_account_key"] = str(
        item.get("internal_account_key") or item.get("account_id") or ""
    )
    item["platform_user_id"] = str(item.get("platform_user_id") or "")
    item["identity"] = account_identity.identity_summary(
        internal_account_key=item["internal_account_key"],
        platform_user_id=item["platform_user_id"],
        source_url=str(item.get("source_url") or ""),
        identity_status=str(item.get("identity_status") or ""),
        identity_source=str(item.get("identity_source") or ""),
    )
    return item

def _resolve_window(refresh_policy: str) -> int:
    minutes = REFRESH_POLICIES.get(refresh_policy)
    return minutes if minutes else DEFAULT_WINDOW_MINUTES

# --- 1-01 账号身份 ---------------------------------------------------------


def _normalise_identity(
    *,
    internal_account_key: str,
    platform_user_id: str = "",
    source_url: str = "",
    identity_source: str = "",
) -> dict[str, str]:
    """归一化身份字段；身份不合法时转成服务层可返回 400 的异常。"""
    try:
        return account_identity.normalise_account_ref(
            internal_account_key=internal_account_key,
            platform_user_id=platform_user_id,
            source_url=source_url,
            identity_source=identity_source,
        )
    except account_identity.IdentityError as exc:
        raise WatchTargetError(str(exc)) from exc

def _platform_id_owner(
    conn: sqlite3.Connection, platform_user_id: str, *, exclude_account_id: str = ""
) -> str:
    """返回已绑定该平台用户 ID 的其它内部账号（没有则空串）。"""
    if not platform_user_id:
        return ""
    row = conn.execute(
        "SELECT account_id FROM watch_targets"
        " WHERE platform_user_id = ? AND account_id <> ?",
        (platform_user_id, exclude_account_id),
    ).fetchone()
    return str(row["account_id"]) if row else ""

def _ensure_platform_id_available(
    conn: sqlite3.Connection, platform_user_id: str, *, exclude_account_id: str = ""
) -> None:
    """同一个平台用户 ID 只能绑定一个内部账号：冲突时拒绝，不静默覆盖。"""
    if not platform_user_id:
        return
    owner = _platform_id_owner(
        conn, platform_user_id, exclude_account_id=exclude_account_id
    )
    if owner:
        raise WatchTargetError(
            f"平台用户 ID {platform_user_id} 已绑定内部账号 {owner}，"
            "同一平台账号不能绑定两个内部账号"
        )

def _author_key(target: dict[str, Any]) -> str:
    """写入快照/作者时使用的归属键：优先平台用户 ID，缺失时退回内部账号键。"""
    platform_id = str(target.get("platform_user_id") or "").strip()
    if platform_id:
        return platform_id
    return str(target.get("internal_account_key") or target.get("account_id") or "")

def _author_keys(target: dict[str, Any]) -> list[str]:
    """读取归属键：兼容历史上按内部账号键写入的快照，避免升级后丢历史数据。"""
    internal_key = str(target.get("internal_account_key") or target.get("account_id") or "")
    platform_id = str(target.get("platform_user_id") or "").strip()
    keys = [internal_key] if internal_key else []
    if platform_id and platform_id not in keys:
        keys.append(platform_id)
    return keys

def _identity_warning(target: dict[str, Any]) -> dict[str, Any]:
    """采集落库前的身份说明：缺平台用户 ID 时记录原因，不允许把链接当 ID。"""
    platform_id = str(target.get("platform_user_id") or "").strip()
    warning = ""
    if not platform_id:
        warning = (
            "账号缺少平台用户 ID，快照按内部账号键归属；"
            "来源链接只用于解析，不会当作平台用户 ID"
        )
    return {
        "author_key": _author_key(target),
        "platform_user_id": platform_id,
        "identity_status": str(target.get("identity_status") or ""),
        "requires_manual_review": not platform_id,
        "warning": warning,
    }

def create_watch_target(payload: dict[str, Any]) -> dict[str, Any]:
    account_id = str(payload.get("account_id") or "").strip()
    if not account_id:
        raise WatchTargetError("account_id 不能为空")
    refresh_policy = str(payload.get("refresh_policy") or DEFAULT_REFRESH_POLICY)
    if refresh_policy not in REFRESH_POLICIES:
        raise WatchTargetError(
            f"不支持的刷新频率：{refresh_policy}（可选 {', '.join(REFRESH_POLICIES)}）"
        )
    source_url = str(payload.get("source_url") or "").strip()
    raw_platform_id = str(payload.get("platform_user_id") or "").strip()
    if not source_url and account_identity.looks_like_url(raw_platform_id):
        # 用户把链接填进了平台 ID 字段：链接仍要作为来源链接留存，便于回溯
        source_url = raw_platform_id
    identity = _normalise_identity(
        internal_account_key=account_id,
        platform_user_id=raw_platform_id,
        source_url=source_url,
        identity_source=str(payload.get("identity_source") or ""),
    )
    if identity["identity_status"] == account_identity.IDENTITY_CONFLICT:
        raise WatchTargetError(
            "显式平台用户 ID 与来源链接中的用户 ID 不一致，请核对后重新提交"
        )
    now = utc_now()
    with connect() as conn:
        existing = conn.execute(
            "SELECT account_id FROM watch_targets WHERE account_id = ?", (account_id,)
        ).fetchone()
        if existing:
            raise WatchTargetError("该账号已在观察列表中")
        _ensure_platform_id_available(conn, identity["platform_user_id"])
        try:
            conn.execute(
                """
                INSERT INTO watch_targets
                (account_id, internal_account_key, platform_user_id, identity_status,
                 identity_source, display_name, source_url, purpose, industry, status,
                 refresh_policy, refresh_minutes, analysis_allowed, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    account_id,
                    identity["internal_account_key"] or account_id,
                    identity["platform_user_id"],
                    identity["identity_status"],
                    identity["identity_source"],
                    str(payload.get("display_name") or ""),
                    source_url,
                    str(payload.get("purpose") or ""),
                    str(payload.get("industry") or ""),
                    STATUS_ACTIVE,
                    refresh_policy,
                    _resolve_window(refresh_policy),
                    1 if payload.get("analysis_allowed", True) else 0,
                    now,
                    now,
                ),
            )
        except sqlite3.IntegrityError as exc:  # 唯一索引兜底，仍然拒绝而不是覆盖
            raise WatchTargetError(
                "平台用户 ID 已绑定其它观察账号，不能重复绑定"
            ) from exc
    return get_watch_target(account_id)

def get_watch_target(account_id: str) -> dict[str, Any]:
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM watch_targets WHERE account_id = ?", (account_id,)
        ).fetchone()
    if not row:
        raise WatchTargetError("观察账号不存在")
    return _normalise_target(row_dict(row))

def list_watch_targets(status: str | None = None) -> list[dict[str, Any]]:
    sql = "SELECT * FROM watch_targets"
    params: tuple[Any, ...] = ()
    if status:
        sql += " WHERE status = ?"
        params = (status,)
    sql += " ORDER BY created_at DESC"
    with connect() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [_normalise_target(row_dict(row)) for row in rows]

def _updated_identity(
    current: dict[str, Any], payload: dict[str, Any], source_url: str
) -> dict[str, str]:
    """计算更新后的身份字段：显式平台 ID 优先，已确认的平台 ID 不被链接覆盖。"""
    internal_key = str(current.get("internal_account_key") or current.get("account_id") or "")
    current_source = str(current.get("identity_source") or "")
    provided = payload.get("platform_user_id", None)
    if provided is not None and str(provided).strip():
        identity = _normalise_identity(
            internal_account_key=internal_key,
            platform_user_id=str(provided),
            source_url=source_url,
            identity_source="manual",
        )
        if identity["identity_status"] == account_identity.IDENTITY_CONFLICT:
            raise WatchTargetError(
                "显式平台用户 ID 与来源链接中的用户 ID 不一致，请核对后重新提交"
            )
        return identity
    current_platform = str(current.get("platform_user_id") or "")
    if not current_platform:
        # 平台 ID 仍未知：允许用新的来源链接补一次解析；历史来源标记（legacy）保留
        identity = _normalise_identity(
            internal_account_key=internal_key,
            source_url=source_url,
            identity_source="",
        )
        if not identity["identity_source"] and current_source:
            identity["identity_source"] = current_source
        return identity
    # 已有平台 ID：来源链接只是线索，不覆盖已确认身份；指向其它账号则拒绝
    parsed = account_identity.parse_platform_user_id(source_url)
    if parsed and parsed != current_platform:
        raise WatchTargetError(
            f"新的来源链接指向平台用户 ID {parsed}，与已确认的 {current_platform} 不一致；"
            "如需更换请显式提交新的平台用户 ID"
        )
    return {
        "internal_account_key": internal_key,
        "platform_user_id": current_platform,
        "identity_status": str(
            current.get("identity_status") or account_identity.IDENTITY_VERIFIED
        ),
        "identity_source": current_source,
    }

def update_watch_target(account_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    """更新观察配置；平台用户 ID 冲突时整条更新被拒绝，原记录保持不变。

    `platform_user_id` 显式传空串视为「本次不改」，避免误清空已确认的身份。
    """
    current = get_watch_target(account_id)
    refresh_policy = str(payload.get("refresh_policy") or current["refresh_policy"])
    if refresh_policy not in REFRESH_POLICIES:
        raise WatchTargetError(f"不支持的刷新频率：{refresh_policy}")
    source_url = str(payload.get("source_url", current["source_url"]) or "").strip()
    raw_platform_id = str(payload.get("platform_user_id") or "").strip()
    if account_identity.looks_like_url(raw_platform_id) and (
        not source_url or not account_identity.parse_platform_user_id(source_url)
    ):
        # 把链接填进平台 ID 字段时，链接要作为来源链接留存；旧的解析不出的
        # 短链被替换成这条可解析的主页链接，便于回溯
        source_url = raw_platform_id
    identity = _updated_identity(current, payload, source_url)
    fields = {
        "display_name": payload.get("display_name", current["display_name"]),
        "purpose": payload.get("purpose", current["purpose"]),
        "industry": payload.get("industry", current["industry"]),
        "refresh_policy": refresh_policy,
        "refresh_minutes": _resolve_window(refresh_policy),
        "analysis_allowed": 1
        if payload.get("analysis_allowed", current["analysis_allowed"])
        else 0,
    }
    with connect() as conn:
        _ensure_platform_id_available(
            conn, identity["platform_user_id"], exclude_account_id=account_id
        )
        try:
            conn.execute(
                """
                UPDATE watch_targets SET display_name = ?, source_url = ?, purpose = ?,
                    industry = ?, refresh_policy = ?, refresh_minutes = ?,
                    analysis_allowed = ?, platform_user_id = ?, identity_status = ?,
                    identity_source = ?, updated_at = ?
                WHERE account_id = ?
                """,
                (
                    fields["display_name"],
                    source_url,
                    fields["purpose"],
                    fields["industry"],
                    fields["refresh_policy"],
                    fields["refresh_minutes"],
                    fields["analysis_allowed"],
                    identity["platform_user_id"],
                    identity["identity_status"],
                    identity["identity_source"],
                    utc_now(),
                    account_id,
                ),
            )
        except sqlite3.IntegrityError as exc:  # 唯一索引兜底，仍然拒绝而不是覆盖
            raise WatchTargetError(
                "平台用户 ID 已绑定其它观察账号，不能重复绑定"
            ) from exc
    return get_watch_target(account_id)

def _write_identity(
    account_id: str,
    *,
    platform_user_id: str,
    identity_status: str,
    identity_source: str,
) -> None:
    with connect() as conn:
        conn.execute(
            """
            UPDATE watch_targets SET platform_user_id = ?, identity_status = ?,
                identity_source = ?, updated_at = ?
            WHERE account_id = ?
            """,
            (platform_user_id, identity_status, identity_source, utc_now(), account_id),
        )

def resolve_identity(account_id: str) -> dict[str, Any]:
    """对单个账号尝试重新解析平台用户 ID，并更新 `identity_status`。

    - 已有平台用户 ID：不覆盖；来源链接指向别的 ID 时只提示人工核对；
    - 解析成功：写入 platform_user_id（`resolved` / `url`）；
    - 解析失败：只更新状态（`unresolved` / `unverified`），不写入任何猜测的 ID；
    - 与其它账号冲突：标记 `conflict`，不覆盖任何一方，等待人工确认。
    """
    target = get_watch_target(account_id)
    internal_key = str(target.get("internal_account_key") or account_id)
    platform_id = str(target.get("platform_user_id") or "")
    source_url = str(target.get("source_url") or "")
    current_status = str(target.get("identity_status") or "")
    current_source = str(target.get("identity_source") or "")
    parsed = account_identity.parse_platform_user_id(source_url)
    base = {
        "account_id": account_id,
        "internal_account_key": internal_key,
        "source_url": source_url,
        "previous_platform_user_id": platform_id,
        "previous_identity_status": current_status,
        "candidate_platform_user_id": parsed,
    }
    if platform_id:
        conflict = bool(parsed) and parsed != platform_id
        reason = "已存在平台用户 ID，解析结果不覆盖已确认身份"
        if conflict:
            reason += f"；来源链接指向 {parsed}，需要人工核对"
        return {
            **base,
            "platform_user_id": platform_id,
            "identity_status": current_status
            or account_identity.IDENTITY_VERIFIED,
            "identity_source": current_source,
            "updated": False,
            "requires_manual_review": conflict,
            "reason": reason,
        }
    if not parsed:
        has_url = bool(source_url.strip())
        status = (
            account_identity.IDENTITY_UNRESOLVED
            if has_url
            else account_identity.IDENTITY_UNVERIFIED
        )
        _write_identity(
            account_id,
            platform_user_id="",
            identity_status=status,
            identity_source=current_source,
        )
        reason = (
            "来源链接无法解析出平台用户 ID，需要人工提供"
            if has_url
            else "账号没有来源链接，也没有平台用户 ID"
        )
        return {
            **base,
            "platform_user_id": "",
            "identity_status": status,
            "identity_source": current_source,
            "updated": status != current_status,
            "requires_manual_review": True,
            "reason": reason,
        }
    with connect() as conn:
        owner = _platform_id_owner(conn, parsed, exclude_account_id=account_id)
    if owner:
        _write_identity(
            account_id,
            platform_user_id="",
            identity_status=account_identity.IDENTITY_CONFLICT,
            identity_source="",
        )
        return {
            **base,
            "platform_user_id": "",
            "identity_status": account_identity.IDENTITY_CONFLICT,
            "identity_source": "",
            "updated": current_status != account_identity.IDENTITY_CONFLICT,
            "conflict_with": owner,
            "requires_manual_review": True,
            "reason": (
                f"解析出的平台用户 ID {parsed} 已绑定内部账号 {owner}，需要人工确认归属"
            ),
        }
    try:
        _write_identity(
            account_id,
            platform_user_id=parsed,
            identity_status=account_identity.IDENTITY_RESOLVED,
            identity_source="url",
        )
    except sqlite3.IntegrityError as exc:  # 唯一索引兜底
        raise WatchTargetError(
            "平台用户 ID 已绑定其它观察账号，不能重复绑定"
        ) from exc
    return {
        **base,
        "platform_user_id": parsed,
        "identity_status": account_identity.IDENTITY_RESOLVED,
        "identity_source": "url",
        "updated": True,
        "requires_manual_review": False,
        "reason": "已从来源链接解析并写入平台用户 ID",
    }

def _set_status(account_id: str, status: str, reason: str = "") -> dict[str, Any]:
    get_watch_target(account_id)
    now = utc_now()
    with connect() as conn:
        conn.execute(
            """
            UPDATE watch_targets SET status = ?, last_error = ?, updated_at = ?
            WHERE account_id = ?
            """,
            (status, reason, now, account_id),
        )
    return get_watch_target(account_id)

def pause_watch_target(account_id: str, reason: str = "") -> dict[str, Any]:
    return _set_status(account_id, STATUS_PAUSED, reason or "人工暂停")

def resume_watch_target(account_id: str) -> dict[str, Any]:
    return _set_status(account_id, STATUS_ACTIVE, "")

def delete_watch_target(account_id: str) -> dict[str, Any]:
    """只移除观察列表条目；历史快照与账号数据保留，便于追溯。"""
    target = get_watch_target(account_id)
    keys = _author_keys(target)
    placeholders = ",".join("?" for _ in keys) or "''"
    with connect() as conn:
        conn.execute("DELETE FROM watch_targets WHERE account_id = ?", (account_id,))
        snapshots = conn.execute(
            f"SELECT COUNT(*) AS n FROM note_snapshots WHERE author_id IN ({placeholders})",
            tuple(keys),
        ).fetchone()["n"]
    return {
        "account_id": account_id,
        "deleted": True,
        "retained_snapshots": int(snapshots),
        "note": "历史快照保留，不做删除",
    }
