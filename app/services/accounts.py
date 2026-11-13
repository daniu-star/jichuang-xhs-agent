"""目标账号观察：观察列表、发布快照、可解释特征总结、对比分析与选题交接。

约束（任务书 3.2 / 3.3 / 7.2 / 7.4）：
- 不使用没有数据支持的「实时」承诺，只输出带时间范围与样本量的状态；
- 特征总结只是可解释统计，不写成「该账号的固定成功公式」；
- 互动只用计数与「占比」（分母已知），未提供曝光分母时不命名为互动率；
- 观察结论进入选题必须人工确认，系统不会自动复制目标账号的原文、图片或音乐。
"""
from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Iterable

from app.db import connect, json_dump, json_load, row_dict, utc_now
from app.services import account_identity, behavior, collection, content_gate
from app.services.metrics import parse_timestamp

PROFILE_VERSION = "account-profile-v1.0"

STATUS_ACTIVE = "active"
STATUS_PAUSED = "paused"

# manual 没有自动刷新间隔；其余为分钟数
REFRESH_POLICIES: dict[str, int | None] = {
    "manual": None,
    "hourly": 60,
    "every_6h": 360,
    "daily": 1440,
}
DEFAULT_REFRESH_POLICY = "daily"
DEFAULT_WINDOW_MINUTES = 1440
MAX_NOTES_PER_CAPTURE = 50

FRESHNESS_LABELS = {
    "realtime": "实时（延迟可测量）",
    "near_realtime": "近实时（1 小时内完成刷新）",
    "hourly": "小时级（1—6 小时刷新一次）",
    "daily": "日级（每日固定时间刷新）",
    "manual_import": "手动导入",
    "unavailable": "不可得（数据源无法稳定提供）",
}

CONTENT_FUNCTION_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("清单", ("清单", "个", "条", "合集", "整理", "/")),
    ("教程", ("教程", "步骤", "怎么做", "如何", "手把手", "流程")),
    ("测评", ("测评", "实测", "对比", "横评", "优缺点")),
    ("避坑", ("避坑", "踩坑", "别买", "别做", "后悔", "误区")),
    ("观点", ("我认为", "我觉得", "其实", "真相", "反常识")),
    ("记录", ("日常", "记录", "vlog", "一天", "打卡")),
)

OPENING_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("疑问开头", ("?", "？", "为什么", "怎么", "如何", "什么")),
    ("数字开头", tuple("0123456789一二三四五六七八九十")),
    ("对话开头", ('"', "“", "「", "：")),
    ("结论开头", ("一定", "必须", "千万别", "最", "建议")),
    ("时间开头", ("今天", "最近", "上周", "去年", "今年")),
)

PROPOSAL_SCORE_RULE = (
    "规则分：70 + 5×min(证据内容数, 4)，证据少于 2 条时上限 75；仅表示人工复核优先级，不预测效果"
)

COPY_GUARD_FIELDS = ("body", "content", "media_refs", "images", "music", "copy_text")


class WatchTargetError(ValueError):
    """观察账号配置或状态不合法。"""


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


# --- 3.2 时效状态 ----------------------------------------------------------


def _freshness_for(target: dict[str, Any], now: datetime | None = None) -> dict[str, Any]:
    now = now or datetime.now(timezone.utc)
    last = target.get("last_success_at")
    policy = target.get("refresh_policy") or DEFAULT_REFRESH_POLICY
    if not last:
        return {
            "state": "unavailable",
            "label": FRESHNESS_LABELS["unavailable"],
            "minutes_since_success": None,
            "explanation": "尚无成功刷新记录，不能声称数据可用",
        }
    age_minutes = (now - parse_timestamp(last)).total_seconds() / 60
    if policy == "manual":
        return {
            "state": "manual_import",
            "label": FRESHNESS_LABELS["manual_import"],
            "minutes_since_success": round(age_minutes, 1),
            "explanation": "手动导入账号，新鲜度取决于最近一次人工导入",
        }
    if age_minutes <= 10:
        state = "realtime"
    elif age_minutes <= 60:
        state = "near_realtime"
    elif age_minutes <= 6 * 60:
        state = "hourly"
    elif age_minutes <= 48 * 60:
        state = "daily"
    else:
        state = "unavailable"
    return {
        "state": state,
        "label": FRESHNESS_LABELS[state],
        "minutes_since_success": round(age_minutes, 1),
        "explanation": f"最近成功刷新于 {last}，距今 {age_minutes:.0f} 分钟",
    }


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


# --- 3-03 特征总结 ---------------------------------------------------------


def _account_notes(
    account_id: str, days: int, target: dict[str, Any] | None = None
) -> list[dict[str, Any]]:
    """取最近 days 天内采集到的该账号内容，每个 content_id 只取最新快照。

    读取时同时兼容「历史按内部账号键写入」与「按平台用户 ID 写入」两种归属，
    否则账号解析出平台 ID 之后会读不到升级前的历史快照。
    """
    cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
    keys = _author_keys(target or get_watch_target(account_id))
    placeholders = ",".join("?" for _ in keys) or "''"
    with connect() as conn:
        rows = conn.execute(
            f"""
            SELECT s.* FROM note_snapshots s
            JOIN (
                SELECT content_id, MAX(bucket_start) AS latest
                FROM note_snapshots WHERE author_id IN ({placeholders})
                GROUP BY content_id
            ) m ON m.content_id = s.content_id AND m.latest = s.bucket_start
            WHERE s.author_id IN ({placeholders}) AND s.captured_at >= ?
            ORDER BY s.published_at IS NULL, s.published_at DESC
            """,
            tuple(keys) + tuple(keys) + (cutoff,),
        ).fetchall()
    items = []
    for row in rows:
        item = row_dict(row)
        item["topics"] = json_load(item.pop("topics_json"), [])
        item["music"] = json_load(item.pop("music_json"), None)
        item["field_status"] = json_load(item.pop("field_status_json"), {})
        items.append(item)
    return items


def _share(count: int, total: int) -> float | None:
    if total <= 0:
        return None
    return round(count / total, 4)


def _classify(text: str, rules: Iterable[tuple[str, tuple[str, ...]]]) -> str:
    for label, tokens in rules:
        if any(token in text for token in tokens):
            return label
    return "其他"


def _title_structure(title: str) -> dict[str, Any]:
    return {
        "length": len(title),
        "opening": _classify(title[:10], OPENING_RULES),
        "has_number": any(char.isdigit() for char in title),
        "question": any(char in title for char in ("?", "？")),
    }


def _interaction_mix(notes: list[dict[str, Any]]) -> dict[str, Any]:
    totals = {name: 0 for name in ("likes", "saves", "comments", "shares")}
    present = {name: 0 for name in totals}
    for note in notes:
        for name in totals:
            value = note.get(name)
            if value is not None:
                totals[name] += value
                present[name] += 1
    grand = sum(totals.values())
    shares = {
        name: (round(value / grand, 4) if grand > 0 else None)
        for name, value in totals.items()
    }
    strongest = None
    known = {name: value for name, value in shares.items() if value is not None}
    if known:
        strongest = max(known, key=known.get)
    return {
        "totals": totals,
        "fields_present": present,
        "share_of_interactions": shares,
        "strongest_dimension": strongest,
        "denominator": grand,
        "note": "分母是已知的互动总量，因此命名为「占比」，不是互动率",
    }


def _total_interactions(note: dict[str, Any]) -> int:
    return sum(
        note.get(name) or 0 for name in ("likes", "saves", "comments", "shares")
    )


def _topic_distribution(notes: list[dict[str, Any]], top: int = 10) -> dict[str, Any]:
    counts: dict[str, int] = {}
    notes_with_topics = 0
    for note in notes:
        topics = note.get("topics") or []
        if topics:
            notes_with_topics += 1
        for topic in topics:
            counts[topic] = counts.get(topic, 0) + 1
    ranked = sorted(counts.items(), key=lambda kv: -kv[1])[:top]
    return {
        "sample_size": notes_with_topics,
        "items": [
            {"topic": topic, "count": count, "share": _share(count, notes_with_topics)}
            for topic, count in ranked
        ],
        "missing_reason": None if notes_with_topics else "所有内容都没有话题标签",
    }


def _tag_cooccurrence(notes: list[dict[str, Any]], top: int = 5) -> dict[str, Any]:
    pairs: dict[tuple[str, str], int] = {}
    for note in notes:
        topics = sorted(set(note.get("topics") or []))
        for index, first in enumerate(topics):
            for second in topics[index + 1 :]:
                pairs[(first, second)] = pairs.get((first, second), 0) + 1
    ranked = sorted(pairs.items(), key=lambda kv: -kv[1])[:top]
    return {
        "sample_size": sum(1 for note in notes if len(note.get("topics") or []) >= 2),
        "items": [
            {"pair": [first, second], "count": count} for (first, second), count in ranked
        ],
    }


def _publish_hours(notes: list[dict[str, Any]]) -> dict[str, Any]:
    hours: dict[int, int] = {}
    known = 0
    for note in notes:
        published = note.get("published_at")
        if not published:
            continue
        hours[parse_timestamp(published).hour] = (
            hours.get(parse_timestamp(published).hour, 0) + 1
        )
        known += 1
    ranked = sorted(hours.items(), key=lambda kv: -kv[1])
    return {
        "sample_size": known,
        "histogram": {str(hour): hours[hour] for hour in sorted(hours)},
        "top_hours": [hour for hour, _ in ranked[:3]],
        "missing_reason": None if known else "全部内容缺少发布时间",
    }


def _type_ratio(notes: list[dict[str, Any]]) -> dict[str, Any]:
    counts = {"image": 0, "video": 0, "unknown": 0}
    for note in notes:
        key = note.get("content_type") or "unknown"
        counts[key if key in counts else "unknown"] += 1
    total = len(notes)
    return {
        "counts": counts,
        "image_share": _share(counts["image"], total),
        "video_share": _share(counts["video"], total),
        "unknown_share": _share(counts["unknown"], total),
    }


def _top_performers(notes: list[dict[str, Any]]) -> dict[str, Any]:
    scored = [note for note in notes if note.get("likes") is not None]
    if len(scored) < 5:
        return {
            "sample_size": len(scored),
            "available": False,
            "reason": "有效样本少于 5 条，不做高表现特征归纳",
            "items": [],
        }
    ranked = sorted(scored, key=_total_interactions, reverse=True)
    cut = max(1, len(ranked) // 4)
    top = ranked[:cut]
    topics: dict[str, int] = {}
    types: dict[str, int] = {}
    lengths: list[int] = []
    hours: list[int] = []
    for note in top:
        for topic in note.get("topics") or []:
            topics[topic] = topics.get(topic, 0) + 1
        types[note.get("content_type") or "unknown"] = (
            types.get(note.get("content_type") or "unknown", 0) + 1
        )
        if note.get("title"):
            lengths.append(len(note["title"]))
        if note.get("published_at"):
            hours.append(parse_timestamp(note["published_at"]).hour)
    return {
        "sample_size": len(top),
        "available": True,
        "common_topics": [
            {"topic": topic, "count": count}
            for topic, count in sorted(topics.items(), key=lambda kv: -kv[1])[:3]
        ],
        "common_types": types,
        "avg_title_length": round(sum(lengths) / len(lengths), 1) if lengths else None,
        "common_hours": hours[:5],
        "note": "只描述高表现内容的共同特征，不构成成功公式",
    }


def _window_change(account_id: str, notes_30: list[dict[str, Any]]) -> dict[str, Any]:
    """近 7 天与近 30 天的计数变化，全部用计数，不用率。"""
    now = datetime.now(timezone.utc)
    cutoff_7 = now - timedelta(days=7)
    recent = [
        note
        for note in notes_30
        if note.get("captured_at") and parse_timestamp(note["captured_at"]) >= cutoff_7
    ]
    def average_total(items: list[dict[str, Any]]) -> float | None:
        values = [_total_interactions(note) for note in items if note.get("likes") is not None]
        if not values:
            return None
        return round(sum(values) / len(values), 2)

    return {
        "last_7_days": {
            "note_count": len(recent),
            "avg_interactions_per_note": average_total(recent),
        },
        "last_30_days": {
            "note_count": len(notes_30),
            "avg_interactions_per_note": average_total(notes_30),
        },
        "note": "用计数与均值描述变化；样本少于 5 条时不宜解读趋势",
    }


def account_summary(account_id: str, days: int = 30) -> dict[str, Any]:
    target = get_watch_target(account_id)
    if not target["analysis_allowed"]:
        raise WatchTargetError("该账号未开启分析权限")
    if days not in (7, 30):
        raise WatchTargetError("统计窗口只支持 7 天或 30 天")
    notes = _account_notes(account_id, days, target=target)
    missing_fields: list[str] = []
    if not notes:
        missing_fields.append("content_snapshots")
    elif not any(note.get("published_at") for note in notes):
        missing_fields.append("published_at")
    if notes and not any(note.get("topics") for note in notes):
        missing_fields.append("topics")
    if notes and not any(note.get("impressions") or note.get("views") for note in notes):
        missing_fields.append("impressions_or_views")

    titles = [note["title"] for note in notes if note.get("title")]
    structures = [_title_structure(title) for title in titles]
    lengths = [item["length"] for item in structures]
    openings: dict[str, int] = {}
    for item in structures:
        openings[item["opening"]] = openings.get(item["opening"], 0) + 1
    functions: dict[str, int] = {}
    for title in titles:
        label = _classify(title, CONTENT_FUNCTION_RULES)
        functions[label] = functions.get(label, 0) + 1

    span_days = days
    return {
        "account_id": account_id,
        "display_name": target["display_name"],
        "industry": target["industry"],
        "identity": target["identity"],
        "profile_version": PROFILE_VERSION,
        "window": {
            "days": days,
            "from": (datetime.now(timezone.utc) - timedelta(days=days)).isoformat(),
            "to": utc_now(),
            "basis": "按采集时间(captured_at)筛选的账号内容快照",
        },
        "sample_size": len(notes),
        "data_quality": {
            "last_success_at": target.get("last_success_at"),
            "last_error_at": target.get("last_error_at"),
            "last_error": target.get("last_error"),
            "missing_fields": missing_fields,
            "freshness": target["freshness"],
        },
        "topic_distribution": _topic_distribution(notes),
        "tag_cooccurrence": _tag_cooccurrence(notes),
        "title_profile": {
            "sample_size": len(titles),
            "avg_length": round(sum(lengths) / len(lengths), 2) if lengths else None,
            "min_length": min(lengths) if lengths else None,
            "max_length": max(lengths) if lengths else None,
            "opening_distribution": openings,
            "question_share": _share(sum(1 for item in structures if item["question"]), len(structures)),
            "number_share": _share(sum(1 for item in structures if item["has_number"]), len(structures)),
        },
        "content_functions": {
            "sample_size": len(titles),
            "distribution": functions,
            "method": "标题关键词规则匹配，属于可解释近似，不是内容主题定论",
        },
        "publish_hours": _publish_hours(notes),
        "publish_frequency": {
            "note_count": len(notes),
            "span_days": span_days,
            "notes_per_day": round(len(notes) / span_days, 3) if span_days else None,
            "note": "按采集窗口推算的频率，不代表平台后台的真实发布总数",
        },
        "type_ratio": _type_ratio(notes),
        "interaction_mix": _interaction_mix(notes),
        "top_performers": _top_performers(notes),
        "change": _window_change(account_id, notes),
        "limitations": [
            "统计只覆盖已采集到的内容，缺失内容不会被估算补齐",
            "无曝光/播放分母时不输出互动率",
            "互动占比的分母是已知互动总量",
            "观察结论不是该账号的固定成功公式，不能直接照搬",
        ],
    }


# --- 3-04 对比分析 ---------------------------------------------------------


def _company_texts(limit: int = 100) -> list[str]:
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT selected_title AS title FROM content_jobs
            ORDER BY id DESC LIMIT ?
            """,
            (limit,),
        ).fetchall()
        topics = conn.execute(
            "SELECT title FROM topic_cards ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    texts = [row["title"] for row in rows if row["title"]]
    texts.extend(row["title"] for row in topics if row["title"])
    return texts


def compare_with_company(account_id: str, days: int = 30) -> dict[str, Any]:
    summary = account_summary(account_id, days=days)
    profile = _load_profile()
    company_texts = _company_texts()
    account_topics = [
        item["topic"] for item in summary["topic_distribution"]["items"]
    ]
    covered = [topic for topic in account_topics if any(topic in text for text in company_texts)]
    gaps = [topic for topic in account_topics if topic not in covered]

    company_capabilities: list[str] = []
    if profile.get("long_term_theme"):
        company_capabilities.append(f"长期主题：{profile['long_term_theme']}")
    if profile.get("brand_voice"):
        company_capabilities.append(f"品牌语气已定义：{profile['brand_voice']}")
    if profile.get("content_boundaries"):
        company_capabilities.append(f"内容边界已定义：{profile['content_boundaries']}")
    if profile.get("capacity"):
        company_capabilities.append(f"产能：{profile['capacity']}")

    same_points = [
        f"共同话题：{topic}" for topic in covered[:5]
    ]
    differences: list[str] = []
    if summary["type_ratio"]["video_share"] is not None:
        differences.append(
            f"图文/视频结构：目标账号视频占比 {summary['type_ratio']['video_share']}"
        )
    if summary["publish_frequency"]["notes_per_day"] is not None:
        differences.append(
            f"发布频率：目标账号约 {summary['publish_frequency']['notes_per_day']} 条/天（按采集窗口）"
        )
    if summary["title_profile"]["avg_length"] is not None:
        differences.append(f"标题平均长度：目标账号 {summary['title_profile']['avg_length']} 字")
    if summary["publish_hours"]["top_hours"]:
        differences.append(f"高频发布时段：{summary['publish_hours']['top_hours']}")

    borrowable: list[str] = []
    if summary["title_profile"]["opening_distribution"]:
        top_opening = max(
            summary["title_profile"]["opening_distribution"].items(), key=lambda kv: kv[1]
        )
        borrowable.append(f"可借鉴的开头方式：{top_opening[0]}（占 {top_opening[1]} 条）")
    if summary["content_functions"]["distribution"]:
        top_function = max(summary["content_functions"]["distribution"].items(), key=lambda kv: kv[1])
        borrowable.append(f"可借鉴的内容功能：{top_function[0]}")
    if summary["tag_cooccurrence"]["items"]:
        pair = summary["tag_cooccurrence"]["items"][0]["pair"]
        borrowable.append(f"可借鉴的标签组合思路：{pair[0]} × {pair[1]}")
    if summary["publish_hours"]["top_hours"]:
        borrowable.append(f"可借鉴的发布时段：{summary['publish_hours']['top_hours'][:2]}")

    not_transferable: list[str] = [
        "原文、图片与音乐一律不迁移，只能作为结构参考",
    ]
    if summary["type_ratio"]["video_share"] and summary["type_ratio"]["video_share"] > 0.5:
        not_transferable.append("对方以视频为主，公司账号若无视频产能则不适合直接迁移")
    if summary.get("industry") and profile.get("content_boundaries"):
        not_transferable.append("对方赛道与公司内容边界可能冲突，需逐条核对")
    not_transferable.append("对方账号的人设与语气属于其自身资产，不能复制")

    opportunities: list[str] = []
    for topic in gaps[:3]:
        opportunities.append(
            f"「{topic}」在目标账号高频出现，但公司选题库尚未覆盖，可做差异化角度"
        )
    if not opportunities and gaps:
        opportunities.append("选题覆盖度暂时领先，可转向内容深度与形式差异")
    if not gaps and not opportunities:
        opportunities.append("对比样本不足，先补足目标账号快照再判断机会点")

    return {
        "account_id": account_id,
        "profile_version": PROFILE_VERSION,
        "baseline": {
            "account_sample_size": summary["sample_size"],
            "company_text_sample_size": len(company_texts),
            "window_days": days,
        },
        "same_points": same_points,
        "differences": differences,
        "borrowable": borrowable,
        "not_transferable": not_transferable,
        "company_capabilities": company_capabilities,
        "company_gaps": gaps,
        "differentiation_opportunities": opportunities,
        "note": "输出重点是差异化机会，不是复制清单；公司账号已有能力不会被覆盖",
    }


def _load_profile() -> dict[str, Any]:
    with connect() as conn:
        row = conn.execute("SELECT * FROM profiles WHERE id = 1").fetchone()
    return row_dict(row) if row else {}


# --- 选题交接（必须人工确认） ---------------------------------------------


# 与发布闸门 `source_copy` 同一口径：只有「整段原文」类命中才阻断（标签/结构只 warn）
COPY_GUARD_BLOCK_LEVELS = (
    content_gate.COPY_LEVEL_TITLE,
    content_gate.COPY_LEVEL_BODY,
    content_gate.COPY_LEVEL_SIMILARITY,
)


def _copy_guard(
    payload: dict[str, Any],
    account_id: str,
    *,
    target: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """选题复制检测：直接复用发布闸门的 `content_gate.detect_copy`（task 1-04）。

    - 选题不允许携带原文/图片/音乐字段（出现即拒绝），可比对的拟发布文本只有
      标题，因此正文层级必然缺失：检测结果标 `insufficient`，明确不算「通过」；
    - 阻断只看**目标账号自己**的原文命中；其它被观察账号的同名内容只计数提示，
      避免把「与目标账号无关的同题标题」误判成复制；
    - 只做检测与报告，绝不自动改写文案；`rule_version` 与来源 content_id
      随结果返回，便于事后审计。
    """
    copied = [name for name in COPY_GUARD_FIELDS if payload.get(name)]
    if copied:
        raise WatchTargetError(
            "不允许把目标账号的原文/图片/音乐直接复制进选题：" + ", ".join(copied)
        )
    title = str(payload.get("title") or "").strip()
    if not title:
        raise WatchTargetError("选题标题不能为空")

    report = content_gate.detect_copy(title=title, body="", tags=None)
    target_keys = set(_author_keys(target or get_watch_target(account_id)))
    hits = [
        item
        for item in report["hits"]
        if str(item.get("author_id") or "") in target_keys
    ]
    blocking = [
        item
        for item in hits
        if item["severity"] == content_gate.BLOCK
        and item["level"] in COPY_GUARD_BLOCK_LEVELS
    ]
    if blocking:
        levels = "、".join(sorted({item["level_label"] for item in blocking}))
        sources = "、".join(
            item["content_id"] or "(未知来源)" for item in blocking
        )
        raise WatchTargetError(
            f"选题与目标账号原文重复，已按复制检测阻断：{levels}"
            f"（来源 {sources}；rule_version={report['rule_version']}）"
        )
    if any(item["severity"] == content_gate.WARN for item in hits):
        status = content_gate.WARN
    elif report["data_status"] == content_gate.INSUFFICIENT:
        status = content_gate.INSUFFICIENT
    else:
        status = content_gate.PASS
    return {
        "rule_version": report["rule_version"],
        "status": status,
        "data_status": report["data_status"],
        "scope": "target_account",
        "hits": hits,
        "source_content_ids": sorted(
            {item["content_id"] for item in hits if item["content_id"]}
        ),
        "other_observed_hits": len(report["hits"]) - len(hits),
        "skipped_levels": report["skipped_levels"],
        "insufficient_reasons": report["insufficient_reasons"],
        "observed": report["observed"],
        "thresholds": report["thresholds"],
        "note": (
            "只做复制检测与报告，不自动改写文案；hits/来源只列目标账号，"
            "data_status=insufficient 表示正文层级未比对，不等于通过"
        ),
    }


def propose_topic(account_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    target = get_watch_target(account_id)
    if not target["analysis_allowed"]:
        raise WatchTargetError("该账号未开启分析权限")
    copy_report = _copy_guard(payload, account_id, target=target)
    summary = account_summary(account_id, days=int(payload.get("days", 30)))
    evidence = {
        "account_id": account_id,
        "window_days": summary["window"]["days"],
        "sample_size": summary["sample_size"],
        "source_topics": [item["topic"] for item in summary["topic_distribution"]["items"][:5]],
        "top_performers_sample": summary["top_performers"]["sample_size"],
        "content_ids": [note["content_id"] for note in _account_notes(account_id, 30)][:10],
        "profile_version": PROFILE_VERSION,
        "copied_text": False,
        "copy_guard": copy_report,
    }
    evidence_count = len(evidence["content_ids"])
    score = 70 + 5 * min(evidence_count, 4)
    if evidence_count < 2:
        score = min(score, 75)
    now = utc_now()
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO account_topic_proposals
            (account_id, title, angle, content_function, audience, user_problem,
             evidence_json, status, proposed_by, note, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'pending_confirmation', ?, ?, ?, ?)
            """,
            (
                account_id,
                str(payload["title"]).strip(),
                str(payload.get("angle") or "").strip(),
                str(payload.get("content_function") or "").strip(),
                str(payload.get("audience") or "").strip(),
                str(payload.get("user_problem") or "").strip(),
                json_dump(evidence),
                str(payload.get("proposed_by") or "system"),
                str(payload.get("note") or ""),
                now,
                now,
            ),
        )
        proposal_id = cursor.lastrowid
    return {
        "id": proposal_id,
        "account_id": account_id,
        "status": "pending_confirmation",
        "requires_human_confirmation": True,
        "score": score,
        "score_rule": PROPOSAL_SCORE_RULE,
        "evidence": evidence,
    }


def _proposal_row(proposal_id: int) -> dict[str, Any]:
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM account_topic_proposals WHERE id = ?", (proposal_id,)
        ).fetchone()
    if not row:
        raise WatchTargetError("选题提案不存在")
    item = row_dict(row)
    item["evidence"] = json_load(item.pop("evidence_json"), {})
    return item


def list_topic_proposals(
    account_id: str | None = None, status: str | None = None
) -> list[dict[str, Any]]:
    sql = "SELECT * FROM account_topic_proposals WHERE 1 = 1"
    params: list[Any] = []
    if account_id:
        sql += " AND account_id = ?"
        params.append(account_id)
    if status:
        sql += " AND status = ?"
        params.append(status)
    sql += " ORDER BY id DESC"
    with connect() as conn:
        rows = conn.execute(sql, tuple(params)).fetchall()
    items = []
    for row in rows:
        item = row_dict(row)
        item["evidence"] = json_load(item.pop("evidence_json"), {})
        items.append(item)
    return items


def confirm_topic_proposal(
    proposal_id: int, *, confirmed_by: str, note: str = ""
) -> dict[str, Any]:
    """人工确认后才写入选题库；未提供确认人视为未确认。"""
    if not (confirmed_by or "").strip():
        raise WatchTargetError("必须提供人工确认人，系统不会自动确认")
    proposal = _proposal_row(proposal_id)
    if proposal["status"] != "pending_confirmation":
        raise WatchTargetError(f"提案状态为 {proposal['status']}，不能再次确认")
    evidence = proposal["evidence"]
    evidence_ids = evidence.get("content_ids") or []
    evidence_mode = (
        "platform_evidence" if len(evidence_ids) >= 2 else "self_experience_required"
    )
    evidence_count = len(evidence_ids)
    score = 70 + 5 * min(evidence_count, 4)
    knowledge_refs = [
        {
            "source": "target_account_observation",
            "account_id": proposal["account_id"],
            "proposal_id": proposal_id,
            "profile_version": PROFILE_VERSION,
            "sample_size": evidence.get("sample_size"),
            "window_days": evidence.get("window_days"),
        }
    ]
    now = utc_now()
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO topic_cards
            (title, audience, user_problem, angle, content_function, score,
             evidence_ids, evidence_mode, knowledge_refs, status, created_at,
             source, source_ref, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'candidate', ?,
                    'account_observation', ?, ?)
            """,
            (
                proposal["title"],
                proposal["audience"],
                proposal["user_problem"],
                proposal["angle"],
                proposal["content_function"],
                float(score),
                json_dump(evidence_ids),
                evidence_mode,
                json_dump(knowledge_refs),
                now,
                f"proposal:{proposal_id}",
                confirmed_by.strip(),
            ),
        )
        topic_card_id = cursor.lastrowid
        conn.execute(
            """
            UPDATE account_topic_proposals
            SET status = 'confirmed', confirmed_by = ?, confirmed_at = ?,
                topic_card_id = ?, note = ?, updated_at = ?
            WHERE id = ?
            """,
            (confirmed_by.strip(), now, topic_card_id, note, now, proposal_id),
        )
    return {
        "proposal_id": proposal_id,
        "status": "confirmed",
        "topic_card_id": topic_card_id,
        "evidence_mode": evidence_mode,
        "confirmed_by": confirmed_by.strip(),
        "confirmed_at": now,
    }


def reject_topic_proposal(proposal_id: int, *, rejected_by: str, note: str = "") -> dict[str, Any]:
    if not (rejected_by or "").strip():
        raise WatchTargetError("必须提供人工处理人")
    proposal = _proposal_row(proposal_id)
    if proposal["status"] != "pending_confirmation":
        raise WatchTargetError(f"提案状态为 {proposal['status']}，不能再次处理")
    now = utc_now()
    with connect() as conn:
        conn.execute(
            """
            UPDATE account_topic_proposals
            SET status = 'rejected', confirmed_by = ?, confirmed_at = ?, note = ?,
                updated_at = ? WHERE id = ?
            """,
            (rejected_by.strip(), now, note, now, proposal_id),
        )
    return {"proposal_id": proposal_id, "status": "rejected", "rejected_by": rejected_by.strip()}
