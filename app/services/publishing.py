"""发布闭环编排：频率实验、未知结果处置、发布后数据回收与沙盒演练。

任务书 4.4 / 4.5 / 4.6：
- 默认 1 次/日；升到 2 次/日必须有原因、最小间隔与生效时间记录；
- 结果未知（publish_unknown）必须人工核对，未确认前禁止自动重发；
- 发布后生成 24h / 72h / 7d 回收任务。
"""
from __future__ import annotations

import json
import logging
from datetime import datetime, timedelta, timezone
from typing import Any, Iterable

from app.config import settings
from app.db import connect, json_dump, json_load, row_dict, utc_now
from app.services import (
    archive_retention,
    behavior,
    content_gate,
    publish_accounts,
    run_context,
    security_events,
)
from app.services.agent import get_job
from app.services.metrics import COUNT_FIELDS, field_status, normalize_timestamp, parse_timestamp
from app.services.publisher import (
    cancel_publish,
    confirm_publish,
    fail_session,
    get_publish_session,
    list_publish_sessions,
    prepare_publish,
)

LOGGER = logging.getLogger(__name__)

EXPERIMENT_VERSION = "publish-frequency-v1.0"
DEFAULT_POSTS_PER_DAY = 1
MIN_INTERVAL_MINUTES = 360
RECOVERY_WINDOWS = (24, 72, 168)

PUBLISH_TERMINAL_STATUSES = content_gate.FINISHED_SESSION_STATUSES

GRAY_MODES = ("", "readonly", "publish")

UNKNOWN_RESOLUTIONS = ("published", "not_published", "cancelled")



# V2-1-02：真实发布必须绑定一个身份就绪的目标账号。
# 身份就绪 = 有平台用户 ID 且状态为 verified/resolved；unverified/unresolved/conflict 都不算。
ACCOUNT_READY_STATUSES = ("verified", "resolved")

# account_profile 是发布会话创建时的账号快照，用于事后核对"这条内容当时发给了谁"。
ACCOUNT_PROFILE_FIELDS = (
    "account_id",
    "display_name",
    "platform_user_id",
    "identity_status",
    "identity_source",
    "status",
    "purpose",
    "industry",
    "refresh_policy",
)


def account_identity_blockers(account_id: str) -> list[str]:
    """返回目标账号不能用于真实发布的原因；空列表表示身份就绪。

    只做判定，不修改账号数据（重新解析由 accounts.resolve_identity 负责）。
    """
    if not account_id:
        return ["未指定目标账号"]
    # 延迟导入：accounts 依赖 collection/content_gate，避免模块导入期的循环引用。
    from app.services import accounts

    try:
        target = accounts.get_watch_target(account_id)
    except accounts.WatchTargetError as exc:
        return [f"目标账号不可用：{exc}"]
    blockers: list[str] = []
    platform_id = str(target.get("platform_user_id") or "")
    identity_status = str(target.get("identity_status") or "")
    if str(target.get("status") or "active") != "active":
        blockers.append(f"目标账号状态为 {target.get('status')}，不能发布")
    if not platform_id:
        blockers.append(f"目标账号缺少平台用户 ID（identity_status={identity_status or '空'}）")
    elif identity_status not in ACCOUNT_READY_STATUSES:
        blockers.append(
            f"目标账号身份状态为 {identity_status}，需要 verified 或 resolved 才能真实发布"
        )
    return blockers


def resolve_publish_account(account_id: str) -> dict[str, Any]:
    """确定本次发布绑定的账号。

    - 沙盒模式：允许不绑定账号（本地演练不接触真实站点），但明确记录 bound=False；
    - 非沙盒模式：必须绑定账号，且身份就绪，否则拒绝（不启动浏览器/worker）。
    """
    clean = (account_id or "").strip()
    if not clean:
        if settings.sandbox_publish:
            return {
                "account_id": "",
                "bound": False,
                "sandbox": True,
                "reason": "沙盒模式允许不绑定账号（本地演练不接触真实站点）",
                "blockers": [],
            }
        raise PublishError("真实发布必须绑定目标账号：prepare 时传入 account_id")
    blockers = account_identity_blockers(clean)
    if blockers and not settings.sandbox_publish:
        raise PublishError("目标账号身份未就绪，禁止真实发布：" + "；".join(blockers))
    return {
        "account_id": clean,
        "bound": True,
        "sandbox": settings.sandbox_publish,
        "reason": "" if not blockers else "沙盒模式下仅记录身份问题：" + "；".join(blockers),
        "blockers": blockers,
    }


def _write_account_binding(
    session_id: str, account_id: str
) -> dict[str, Any] | None:
    """把账号绑定与快照写回发布会话。

    `publisher.prepare_publish` 的 INSERT 没有带 account 相关列（发布器只管会话本身），
    因此绑定信息在编排层落库：`account_id` 供真实发布前的会话级校验使用，
    `account_profile` 是当时的账号快照，避免账号后续改名/换 ID 后无法追溯。
    """
    if not account_id:
        return None
    from app.services import accounts

    try:
        target = accounts.get_watch_target(account_id)
    except accounts.WatchTargetError:
        return None
    profile = {field: target.get(field) for field in ACCOUNT_PROFILE_FIELDS}
    profile["captured_at"] = utc_now()
    with connect() as conn:
        conn.execute(
            "UPDATE publish_sessions SET account_id = ?, account_profile = ? WHERE id = ?",
            (account_id, json_dump(profile), session_id),
        )
    return profile


def _session_account_profile(session: dict[str, Any]) -> dict[str, Any]:
    raw = session.get("account_profile")
    if isinstance(raw, dict):
        return raw
    value = json_load(raw, {}) if raw else {}
    return value if isinstance(value, dict) else {}


def _write_session_account_profile(
    session_id: str, profile: dict[str, Any]
) -> dict[str, Any]:
    with connect() as conn:
        conn.execute(
            "UPDATE publish_sessions SET account_profile = ?, updated_at = ? WHERE id = ?",
            (json_dump(profile), utc_now(), session_id),
        )
    return profile


RESOLUTION_TARGET_STATUS = {
    "published": "published",
    "not_published": "failed",
    "cancelled": "cancelled",
}


class PublishError(ValueError):
    """发布流程前置条件或状态不合法。"""


# --- 4.6 复盘回收执行器（R4 / S-2）----------------------------------------
# 状态机只有四态；抓取失败不新增 failed，而是留在 overdue 用 attempts /
# last_error / next_due_at 表达；重试耗尽或人工放弃才进入 skipped。
RECOVERY_TASK_STATUSES = ("pending", "overdue", "done", "skipped")
RECOVERY_OPEN_STATUSES = ("pending", "overdue")
RECOVERY_SKIP_REASONS = ("no_data", "duplicate", "manual_skip")
RECOVERY_RETRY_EXHAUSTED = "retry_exhausted"


class RecoveryStateError(PublishError):
    """回收任务当前状态不允许该操作（HTTP 409）。"""

    http_status = 409


def _recovery_now(now: datetime | None) -> datetime:
    return now or datetime.now(timezone.utc)


def _recovery_due(row: dict[str, Any]) -> datetime | None:
    try:
        return parse_timestamp(row.get("due_at") or "")
    except (TypeError, ValueError):
        return None


def _recovery_derived(
    row: dict[str, Any],
    *,
    now: datetime | None = None,
    session_status: str = "",
    account_id: str = "",
) -> dict[str, Any]:
    """派生逾期字段；不落库，避免时间冗余列与状态漂移。"""
    moment = _recovery_now(now)
    due = _recovery_due(row)
    status = str(row.get("status") or "")
    overdue_seconds = max(0, int((moment - due).total_seconds())) if due else 0
    is_overdue = (
        bool(due) and status in RECOVERY_OPEN_STATUSES and due <= moment
    )
    if not is_overdue:
        overdue_seconds = 0
    overdue_days = overdue_seconds // 86400
    if overdue_days > 3:
        reminder_level = "critical"
    elif overdue_days >= 1:
        reminder_level = "warning"
    else:
        reminder_level = "info"
    item = dict(row)
    item.update(
        {
            "is_overdue": is_overdue,
            "overdue_seconds": overdue_seconds,
            "overdue_days": overdue_days,
            "reminder_level": reminder_level,
            "session_status": session_status,
            "account_id": account_id,
        }
    )
    return item


def _recovery_summary(
    rows: Iterable[dict[str, Any]], *, now: datetime | None = None
) -> dict[str, Any]:
    moment = _recovery_now(now)
    counts = {status: 0 for status in RECOVERY_TASK_STATUSES}
    oldest_overdue_days = 0
    critical_overdue = 0
    for row in rows:
        status = str(row.get("status") or "")
        if status in counts:
            counts[status] += 1
        item = _recovery_derived(row, now=moment)
        if item["is_overdue"]:
            oldest_overdue_days = max(oldest_overdue_days, item["overdue_days"])
            if item["reminder_level"] == "critical":
                critical_overdue += 1
    return {
        **counts,
        "oldest_overdue_days": oldest_overdue_days,
        "critical_overdue": critical_overdue,
    }


# --- 4.4 频率实验 ---------------------------------------------------------


def get_active_experiment() -> dict[str, Any]:
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM publish_experiments WHERE status = 'active'"
            " ORDER BY id DESC LIMIT 1"
        ).fetchone()
    if row:
        return row_dict(row)
    return {
        "id": None,
        "name": "default-1-per-day",
        "posts_per_day": DEFAULT_POSTS_PER_DAY,
        "min_interval_minutes": MIN_INTERVAL_MINUTES,
        "status": "default",
        "reason": "尚未建立实验档位，按默认 1 次/日执行",
        "effective_at": "",
    }


def set_experiment(
    posts_per_day: int, *, reason: str, activated_by: str = "human", min_interval_minutes: int | None = None
) -> dict[str, Any]:
    """调整发布档位；任何调整都必须记录原因与生效时间。

    5.5.11：把档位从更低值提升到 2 次/日时，必须先通过稳定性观察周期判定。
    沙盒模式不访问真实账号，因此只记录不阻断。
    """
    if posts_per_day not in (0, 1, 2):
        raise PublishError("只支持 0 / 1 / 2 次每日档位")
    if not (reason or "").strip():
        raise PublishError("调整发布频率必须说明原因")
    interval = min_interval_minutes or MIN_INTERVAL_MINUTES
    if posts_per_day == 2 and interval < 240:
        raise PublishError("2 次/日的最小间隔不得小于 240 分钟，避免连续点击")
    current = get_active_experiment()
    stability: dict[str, Any] = {}
    if posts_per_day > int(current["posts_per_day"]):
        stability = behavior.frequency_expansion_allowed()
        if not stability["allowed"] and not settings.sandbox_publish:
            raise PublishError(f"稳定性观察未通过，暂不允许扩频：{stability['reason']}")
    now = utc_now()
    with connect() as conn:
        conn.execute(
            "UPDATE publish_experiments SET status = 'retired', retired_at = ?"
            " WHERE status = 'active'",
            (now,),
        )
        cursor = conn.execute(
            """
            INSERT INTO publish_experiments
            (name, posts_per_day, min_interval_minutes, status, reason,
             activated_by, effective_at, created_at)
            VALUES (?, ?, ?, 'active', ?, ?, ?, ?)
            """,
            (
                f"freq-{posts_per_day}-per-day",
                posts_per_day,
                interval,
                (reason.strip() if not stability else f"{reason.strip()}｜稳定性判定：{stability.get('status')}"),
                activated_by,
                now,
                now,
            ),
        )
        experiment_id = cursor.lastrowid
    result = get_experiment(experiment_id)
    result["stability"] = stability or {"status": "not_required", "allowed": None}
    result["sandbox"] = settings.sandbox_publish
    return result


def get_experiment(experiment_id: int) -> dict[str, Any]:
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM publish_experiments WHERE id = ?", (experiment_id,)
        ).fetchone()
    if not row:
        raise PublishError("实验档位不存在")
    return row_dict(row)


def list_experiments(limit: int = 20) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM publish_experiments ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [row_dict(row) for row in rows]


def slot_status(now: datetime | None = None) -> dict[str, Any]:
    """当日档位与最小间隔检查，只读。"""
    experiment = get_active_experiment()
    moment = now or datetime.now(timezone.utc)
    day = moment.date().isoformat()
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT id, status, created_at, mode FROM publish_sessions
            WHERE substr(created_at, 1, 10) = ? ORDER BY created_at
            """,
            (day,),
        ).fetchall()
    sessions = [row_dict(row) for row in rows]
    # 演练会话不占用真实账号的每日发布档位，也不参与最小间隔。
    sessions = [item for item in sessions if item.get("mode") != "dry_run"]
    used = [item for item in sessions if item["status"] not in {"cancelled", "failed"}]
    last = sessions[-1]["created_at"] if sessions else None
    minutes_since_last = None
    if last:
        minutes_since_last = round(
            (moment - parse_timestamp(last)).total_seconds() / 60, 1
        )
    cap = int(experiment["posts_per_day"])
    interval = int(experiment["min_interval_minutes"])
    allowed = True
    reason = "档位允许"
    if cap <= 0:
        allowed = False
        reason = "当前档位为 0 次/日"
    elif len(used) >= cap:
        allowed = False
        reason = f"今日已发布 {len(used)}/{cap} 次"
    elif minutes_since_last is not None and minutes_since_last < interval:
        allowed = False
        reason = (
            f"距上次发布会话仅 {minutes_since_last} 分钟，"
            f"小于最小间隔 {interval} 分钟"
        )
    return {
        "experiment_id": experiment["id"],
        "posts_per_day": cap,
        "min_interval_minutes": interval,
        "used": len(used),
        "remaining": max(0, cap - len(used)),
        "last_session_at": last,
        "minutes_since_last": minutes_since_last,
        "allowed": allowed,
        "reason": reason,
    }


# --- 4.5 发布会话编排 -----------------------------------------------------


def _release_finished_publish_locks() -> int:
    """清掉对应会话已结束的发布锁，避免历史锁阻塞新任务。"""
    released = 0
    with connect() as conn:
        rows = conn.execute(
            "SELECT lock_key, task_id FROM task_locks WHERE task_type = 'publish'"
        ).fetchall()
        for row in rows:
            placeholders = ",".join("?" for _ in content_gate.ACTIVE_SESSION_STATUSES)
            active = conn.execute(
                f"SELECT status FROM publish_sessions WHERE id = ?"
                f" AND status IN ({placeholders})",
                (row["task_id"], *content_gate.ACTIVE_SESSION_STATUSES),
            ).fetchone()
            if not active:
                conn.execute(
                    "DELETE FROM task_locks WHERE lock_key = ?", (row["lock_key"],)
                )
                released += 1
    return released


def _bind_session_run(session_id: str) -> dict[str, str]:
    """把一次发布绑定成可追踪的 run：``publish_sessions.run_id`` = 会话 ID。

    run_id 复用会话 ID 而不是另生成 UUID：动作日志、截图目录、状态文件本来就
    以会话 ID 命名，同一个值才能从任意一处反查发布会话（V2-5-02 第 3 条）。
    """
    correlation_id = str(run_context.current().correlation_id or "")
    with connect() as conn:
        conn.execute(
            "UPDATE publish_sessions SET run_id = ? WHERE id = ?",
            (str(session_id), session_id),
        )
    LOGGER.info(
        "发布会话绑定链路 run_id=%s correlation_id=%s",
        session_id,
        correlation_id,
        extra={"run_id": str(session_id), "correlation_id": correlation_id},
    )
    return {"run_id": str(session_id), "correlation_id": correlation_id}


def prepare(
    content_job_id: int,
    *,
    account_id: str = "",
    mode: str = "live",
    publish_form: str = "",
    allow_unbound: bool = False,
    account_key: str = "",
) -> dict[str, Any]:
    """闸门 → 灰度 → 预算 → 锁 → 启动发布会话；任何一项不通过都不启动浏览器。

    ``mode="dry_run"`` 只填表、截图，不点最终发布，也不消耗当日发布档位；
    ``mode="live"`` 默认必须绑定身份就绪的账号。``allow_unbound=True`` 时允许
    先启动浏览器、由用户在手机预览里确认“是不是这个账号”，确认后才真正发布；
    此时内容闸门用预览口径（不预先要求账号/Cookie），发布确认阶段再做校验。
    频率档位是保护真实账号的手段，沙盒模式不访问真实站点，因此不施放档位限制，
    但内容级闸门（含重复发布）在沙盒下同样强制。
    """
    # R12：发布会话开始前顺手清理诊断归档（launch_errors / publish-*.log）。
    # best-effort：prune_all 内部吞掉异常，这里的 try 只是防止将来改动把它变成
    # 会抛的函数时伤到发布主链路。
    try:
        archive_retention.prune_all()
    except Exception:  # noqa: BLE001 - 清理失败绝不能阻止发布
        LOGGER.warning("发布会话开始前的归档清理失败（不影响发布）", exc_info=True)

    if mode not in ("dry_run", "live"):
        raise PublishError("未知的发布模式")
    if mode == "live" and not settings.allow_auto_publish:
        security_events.record(
            "publish_rejected",
            account_id=account_id,
            action="prepare",
            outcome="blocked",
            detail={"reason": "auto_publish_disabled", "mode": mode, "job_id": content_job_id},
        )
        raise PublishError(
            "安全模式已关闭自动发布：请下载人工发布包，在手机/网页端由本人完成发布"
        )
    if publish_form not in ("", "image_text", "image_only"):
        raise PublishError("视频发布尚未支持，只能选择图文或纯图")
    correlation_id = str(run_context.current().correlation_id or "")
    if settings.gray_mode not in GRAY_MODES:
        LOGGER.warning(
            "发布会话被阻断 content_job_id=%s reason=未知灰度模式 correlation_id=%s",
            content_job_id,
            correlation_id,
            extra={"correlation_id": correlation_id},
        )
        raise PublishError(f"未知的灰度模式：{settings.gray_mode}")
    if settings.gray_mode == "readonly" and mode == "live":
        LOGGER.warning(
            "发布会话被阻断 content_job_id=%s reason=只读灰度 correlation_id=%s",
            content_job_id,
            correlation_id,
            extra={"correlation_id": correlation_id},
        )
        raise PublishError("只读灰度期间只能演练，不能正式发布")
    unbound_browser = bool(mode == "live" and allow_unbound and not account_id.strip())
    saved_account_key = str(account_key or "").strip() if unbound_browser else ""
    if saved_account_key:
        saved_snapshot = publish_accounts.load_snapshot(saved_account_key)
        if saved_snapshot is None:
            raise PublishError("选择的已保存账号不存在，请刷新后重新选择")
        if not saved_snapshot.get("cookies"):
            raise PublishError("选择的已保存账号登录状态不完整，请重新登录后选择")
    if mode == "live" and not unbound_browser:
        binding = resolve_publish_account(account_id)
        account_id = binding["account_id"] or account_id
    else:
        binding = {
            "account_id": account_id,
            "bound": bool(account_id),
            "sandbox": settings.sandbox_publish,
            "reason": (
                "启动浏览器后由用户确认账号"
                if unbound_browser
                else "演练模式不校验账号身份"
            ),
            "blockers": [],
        }
    gate = content_gate.evaluate(
        content_job_id,
        account_id=account_id,
        preview=(mode == "dry_run" or unbound_browser),
        publish_form=publish_form,
        allow_unbound=unbound_browser,
    )
    content_gate.record_gate_result(gate)
    if not gate["can_publish"]:
        LOGGER.warning(
            "发布会话被阻断 content_job_id=%s reason=闸门未通过 blocking=%s correlation_id=%s",
            content_job_id,
            [item.get("key") for item in gate["blocking"]],
            correlation_id,
            extra={"correlation_id": correlation_id},
        )
        raise PublishError(
            "发布前检查未通过：" + "；".join(item["detail"] for item in gate["blocking"])
        )
    slot = slot_status()
    # 账号还没确认时没有稳定的 account_id，先不做频率/预算判定；确认账号后再发布。
    frequency_enforced = (
        not settings.sandbox_publish and mode == "live" and not unbound_browser
    )
    if frequency_enforced and not slot["allowed"]:
        LOGGER.warning(
            "发布会话被阻断 content_job_id=%s reason=档位不允许 detail=%s correlation_id=%s",
            content_job_id,
            slot["reason"],
            correlation_id,
            extra={"correlation_id": correlation_id},
        )
        raise PublishError(f"发布档位不允许：{slot['reason']}")
    # 5.2.A：同一账号同一时间只允许一个主任务；任务级预算单独计算
    _release_finished_publish_locks()
    budget = behavior.daily_budget_status("publish", account_id)
    if not budget["allowed"] and frequency_enforced:
        LOGGER.warning(
            "发布会话被阻断 content_job_id=%s reason=预算不允许 detail=%s correlation_id=%s",
            content_job_id,
            budget["reason"],
            correlation_id,
            extra={"correlation_id": correlation_id},
        )
        raise PublishError(f"发布任务预算不允许：{budget['reason']}")
    lock = behavior.acquire_task_lock("publish", account_id, f"pending-{content_job_id}")
    try:
        session = prepare_publish(
            content_job_id,
            account_id=account_id,
            mode=mode,
            publish_form=gate.get("publish_form") or "image_text",
            allow_unbound=unbound_browser,
            account_key=saved_account_key,
        )
    except Exception as exc:
        behavior.release_task_lock("publish", account_id, f"pending-{content_job_id}")
        LOGGER.warning(
            "发布会话创建失败 content_job_id=%s error=%s correlation_id=%s",
            content_job_id,
            f"{type(exc).__name__}: {exc}",
            correlation_id,
            extra={"correlation_id": correlation_id},
        )
        raise
    behavior.release_task_lock("publish", account_id, f"pending-{content_job_id}")
    behavior.acquire_task_lock("publish", account_id, session["id"])
    # 锁已获取：后续任一步失败都必须显式释放，否则锁会挂到 TTL 到期
    # （30 分钟），并与全局单活跃闸门联动成死锁。
    try:
        with connect() as conn:
            conn.execute(
                "UPDATE publish_sessions SET mode = ? WHERE id = ?",
                (mode, session["id"]),
            )
        session["mode"] = mode
        run_binding = _bind_session_run(session["id"])
        behavior.log_action(
            session["id"],
            "publish",
            "prepare",
            "gate_passed",
            account_id=account_id,
            target=f"job-{content_job_id}",
            detail={
                "content_hash": gate["content_hash"],
                "slot": slot,
                "gray_mode": settings.gray_mode,
                "sandbox": settings.sandbox_publish,
                "lock": lock,
                "budget": budget,
            },
            run_id=run_binding["run_id"],
            correlation_id=run_binding["correlation_id"],
        )
        LOGGER.info(
            "发布会话已创建 run_id=%s content_job_id=%s account_id=%s sandbox=%s correlation_id=%s",
            session["id"],
            content_job_id,
            account_id,
            settings.sandbox_publish,
            run_binding["correlation_id"],
            extra={
                "run_id": run_binding["run_id"],
                "correlation_id": run_binding["correlation_id"],
            },
        )
        profile = _write_account_binding(session["id"], account_id)
        session["account_binding"] = {
            "account_id": binding["account_id"],
            "bound": binding["bound"],
            "identity_blockers": binding["blockers"],
            "reason": binding["reason"],
            "profile": profile,
        }
        session["run_id"] = run_binding["run_id"]
        session["correlation_id"] = run_binding["correlation_id"]
        session["slot"] = slot
        session["frequency_enforced"] = frequency_enforced
        session["sandbox"] = settings.sandbox_publish
        session["gray_mode"] = settings.gray_mode
        security_events.record(
            "publish_session_started",
            account_id=account_id,
            session_id=session["id"],
            action="prepare",
            outcome="ok",
            detail={"job_id": content_job_id, "mode": mode, "publish_form": publish_form},
        )
        return session
    except BaseException:
        behavior.release_task_lock("publish", account_id, session["id"])
        # 会话行已经写库了：不置终态就会永久占用「全局单活跃会话」闸门，
        # 之后所有发布都会以「已有发布会话正在运行」失败（用户只能重启）。
        # 收尾统一走 publisher.fail_session()（R3 运行时组的恢复入口），
        # 保证 error_stage/failure_code 口径与自动恢复完全一致。
        try:
            fail_session(
                session["id"],
                "发布会话准备失败，已自动关闭，请重新发起发布",
                stage="prepare",
                failure_code="prepare_failed",
            )
        except Exception:  # noqa: BLE001 - 清理失败不能盖住原始异常
            LOGGER.warning("发布会话准备失败后置终态也失败：%s", session.get("id"))
        raise


def confirm(
    session_id: str, *, creator_confirmed: bool = False, creator_name: str = ""
) -> dict[str, Any]:
    session = get_publish_session(session_id)
    correlation_id = str(run_context.current().correlation_id or "")
    if not settings.allow_auto_publish:
        security_events.record(
            "publish_rejected",
            account_id=str(session.get("account_id") or ""),
            session_id=session_id,
            action="confirm",
            outcome="blocked",
            detail={"reason": "auto_publish_disabled"},
        )
        raise PublishError(
            "安全模式已关闭自动发布：请下载人工发布包，在手机/网页端由本人完成发布"
        )
    if session.get("mode") == "dry_run":
        raise PublishError("这是演练会话，只用于预览，不能提交真实发布")
    if session["status"] != "ready_for_confirmation":
        LOGGER.warning(
            "发布确认被拒绝 run_id=%s status=%s reason=状态不可确认 correlation_id=%s",
            session_id,
            session["status"],
            correlation_id,
            extra={"run_id": str(session_id), "correlation_id": correlation_id},
        )
        raise PublishError("当前会话尚未到达可确认发布状态")
    # 状态通过后才写 run_id，避免失败请求也产生数据库写入
    correlation_id = _bind_session_run(session_id)["correlation_id"]
    # V2-1-02 兜底：真实发布前再确认一次账号绑定，避免未绑定会话被确认（不会启动 worker）。
    # 浏览器确认过的账号没有 watch target/平台 ID，但用户已亲眼看过头像和昵称；
    # 这类会话以 account_profile.browser_confirmed 作为放行凭据，仍然要求名字一致。
    if not settings.sandbox_publish:
        bound = str(session.get("account_id") or "")
        browser_confirmed = bool(
            _session_account_profile(session).get("browser_confirmed")
        )
        if not bound and not browser_confirmed:
            LOGGER.warning(
                "发布确认被拒绝 run_id=%s reason=未绑定账号 correlation_id=%s",
                session_id,
                correlation_id,
                extra={"run_id": str(session_id), "correlation_id": correlation_id},
            )
            raise PublishError("该发布会话未绑定目标账号，禁止真实发布")
        if bound and not browser_confirmed:
            blockers = account_identity_blockers(bound)
            if blockers:
                LOGGER.warning(
                    "发布确认被拒绝 run_id=%s reason=账号身份未就绪 detail=%s correlation_id=%s",
                    session_id,
                    blockers,
                    correlation_id,
                    extra={"run_id": str(session_id), "correlation_id": correlation_id},
                )
                raise PublishError(
                    "目标账号身份未就绪，禁止真实发布：" + "；".join(blockers)
                )
    # 真实发布必须由用户确认“当前拉起的是我的账号”，且名字与页面读取一致。
    # 放在账号绑定校验之后：未绑定/身份未就绪时仍返回原有错误，不改变既有安全语义。
    if not settings.sandbox_publish:
        actual = str(session.get("creator_name") or "").strip()
        if not actual:
            raise PublishError("尚未读取到创作者账号，不能正式发布；请重新打开浏览器读取账号")
        if not creator_confirmed or creator_name.strip() != actual:
            raise PublishError("请先确认当前登录账号就是目标账号，再提交发布")
    if not settings.sandbox_publish:
        with connect() as conn:
            conn.execute(
                "UPDATE publish_sessions SET account_confirmed_at = ? WHERE id = ?",
                (utc_now(), session_id),
            )
    LOGGER.info(
        "发布确认 run_id=%s sandbox=%s correlation_id=%s",
        session_id,
        settings.sandbox_publish,
        correlation_id,
        extra={"run_id": str(session_id), "correlation_id": correlation_id},
    )
    confirmed = confirm_publish(session_id)
    security_events.record(
        "publish_confirmed",
        account_id=str(session.get("account_id") or ""),
        session_id=session_id,
        action="confirm",
        outcome="ok",
        detail={"creator_confirmed": bool(creator_confirmed)},
    )
    return confirmed


def confirm_browser_account(session_id: str, creator_name: str) -> dict[str, Any]:
    """用户确认浏览器里就是自己的账号后，保存 Cookie 并放行真实发布。

    发布页拿不到平台用户 ID，因此这里不创建 watch target，而是把
    ``browser_confirmed`` 快照写进会话；``confirm`` 见到该标记就跳过平台 ID
    校验，但仍要求确认名字与页面读取到的名字完全一致。
    """
    session = get_publish_session(session_id)
    if session.get("mode") != "live":
        raise PublishError("只有真实发布会话需要确认浏览器账号")
    if session["status"] != "ready_for_confirmation":
        raise PublishError("当前会话尚未到达确认账号状态")
    actual = str(session.get("creator_name") or "").strip()
    if not actual:
        raise PublishError("尚未读取到创作者账号，请等待浏览器登录完成")
    if str(creator_name or "").strip() != actual:
        raise PublishError("确认的账号与浏览器中登录的账号不一致")

    snapshot_path = settings.publish_sessions_dir / session_id / "account_cookies.json"
    # R2-2：会话快照是 DPAPI 密文（v1），统一走 read_cookies 解密，同时兼容
    # 历史明文快照。文件缺失与解密失败给同一条用户可读提示。
    cookies = publish_accounts.read_cookies(snapshot_path)
    if not cookies:
        raise PublishError("浏览器还没有保存登录状态，请稍后重试")
    meta = publish_accounts.read_cookie_meta(snapshot_path)
    avatar = str(meta.get("creator_avatar") or "")
    metadata = publish_accounts.save_snapshot(actual, avatar, cookies)

    current = _session_account_profile(session)
    profile = {
        **current,
        "browser_confirmed": True,
        "cookie_key": metadata["key"],
        "display_name": actual,
        "creator_name": actual,
        "creator_avatar": avatar,
        "identity_status": "verified",
        "identity_source": "creator_browser",
        "captured_at": meta.get("captured_at") or utc_now(),
        "confirmed_at": utc_now(),
    }
    _write_session_account_profile(session_id, profile)
    behavior.log_action(
        session_id,
        "publish",
        "account_confirmed",
        "browser_account",
        target=actual,
        detail={"cookie_key": metadata["key"], "cookie_count": metadata["cookie_count"]},
        run_id=session_id,
    )
    return get_publish_session(session_id)


def switch_browser_account(session_id: str) -> dict[str, Any]:
    """让 worker 保存当前账号 Cookie、清登录态并等待用户登录新账号。"""
    session = get_publish_session(session_id)
    if session.get("mode") != "live":
        raise PublishError("只有真实发布会话可以切换账号")
    if session["status"] != "ready_for_confirmation":
        raise PublishError("当前会话尚未到达可切换账号状态")
    command_path = settings.publish_sessions_dir / session_id / "command.json"
    if command_path.exists():
        raise PublishError("发布指令已经提交，不能再切换账号")
    command_path.parent.mkdir(parents=True, exist_ok=True)
    temp = command_path.with_name(f"{command_path.name}.tmp")
    temp.write_text(
        json.dumps(
            {"action": "switch_account", "issued_at": utc_now()},
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    temp.replace(command_path)
    with connect() as conn:
        conn.execute(
            "UPDATE publish_sessions SET status = 'waiting_login',"
            " account_profile = '{}',"
            " message = '正在保存当前账号，等待登录新账号', updated_at = ? WHERE id = ?",
            (utc_now(), session_id),
        )
    behavior.log_action(
        session_id,
        "publish",
        "account_switch",
        "switch_browser_account",
        target="waiting_login",
        run_id=session_id,
    )
    return get_publish_session(session_id)


def cancel(session_id: str) -> dict[str, Any]:
    # 先取会话：不存在时保持既有 404 语义，也避免对未知会话写 run_id
    get_publish_session(session_id)
    binding = _bind_session_run(session_id)
    LOGGER.info(
        "发布会话取消 run_id=%s correlation_id=%s",
        session_id,
        binding["correlation_id"],
        extra={"run_id": binding["run_id"], "correlation_id": binding["correlation_id"]},
    )
    return cancel_publish(session_id)


def resolve_unknown(
    session_id: str,
    resolution: str,
    *,
    resolved_by: str,
    note: str = "",
) -> dict[str, Any]:
    """人工核对结果未知的会话；未确认前系统绝不会自动重发。"""
    correlation_id = str(run_context.current().correlation_id or "")
    if resolution not in UNKNOWN_RESOLUTIONS:
        raise PublishError(f"不支持的处置方式：{resolution}")
    if not (resolved_by or "").strip():
        raise PublishError("必须提供人工核对人")
    session = get_publish_session(session_id)
    if session["status"] != "result_unknown":
        raise PublishError(f"会话状态为 {session['status']}，只有 result_unknown 需要人工核对")
    if session.get("resolution"):
        raise PublishError("该会话已完成人工核对，不能重复处置")
    # 历史会话（迁移前创建）没有 run_id，这里补写，保证人工核对也落在同一条链路
    binding = _bind_session_run(session_id)
    correlation_id = binding["correlation_id"]
    now = utc_now()
    target = RESOLUTION_TARGET_STATUS[resolution]
    with connect() as conn:
        conn.execute(
            """
            UPDATE publish_sessions
            SET status = ?, resolution = ?, resolved_by = ?, resolved_at = ?,
                resolution_note = ?, message = ?, updated_at = ?
            WHERE id = ?
            """,
            (
                target,
                resolution,
                resolved_by.strip(),
                now,
                note,
                f"人工核对：{resolution}",
                now,
                session_id,
            ),
        )
    behavior.log_action(
        session_id,
        "publish",
        "human_takeover",
        "resolve_unknown",
        target=resolution,
        detail={"resolved_by": resolved_by, "note": note},
        run_id=session_id,
        correlation_id=correlation_id,
    )
    LOGGER.info(
        "发布结果人工核对 run_id=%s resolution=%s resolved_by=%s correlation_id=%s",
        session_id,
        resolution,
        resolved_by,
        correlation_id,
        extra={"run_id": str(session_id), "correlation_id": correlation_id},
    )
    result = get_publish_session(session_id)
    if resolution == "published":
        create_recovery_tasks(session_id)
    return result


# --- 4.6.9 发布后回收任务 -------------------------------------------------


def create_recovery_tasks(session_id: str, *, now: datetime | None = None) -> dict[str, Any]:
    session = get_publish_session(session_id)
    if session["status"] != "published":
        raise PublishError("只有发布成功的会话才创建回收任务")
    base = parse_timestamp(session["updated_at"] or utc_now())
    moment = now or datetime.now(timezone.utc)
    created: list[dict[str, Any]] = []
    created_count = 0
    with connect() as conn:
        stamp = utc_now()
        before_changes = conn.total_changes
        for hours in RECOVERY_WINDOWS:
            due = (base + timedelta(hours=hours)).isoformat()
            conn.execute(
                """
                INSERT INTO publish_recovery_tasks
                (session_id, window_hours, status, due_at, next_due_at,
                 created_at, updated_at)
                VALUES (?, ?, 'pending', ?, ?, ?, ?)
                ON CONFLICT(session_id, window_hours) DO NOTHING
                """,
                (session_id, hours, due, due, stamp, stamp),
            )
            created.append({"window_hours": hours, "due_at": due})
        created_count = conn.total_changes - before_changes
        tasks = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM publish_recovery_tasks WHERE session_id = ?"
                " ORDER BY window_hours",
                (session_id,),
            ).fetchall()
        ]
    LOGGER.info(
        "发布回收任务创建 run_id=%s windows=%s created=%s correlation_id=%s",
        session_id,
        [item["window_hours"] for item in created],
        created_count,
        run_context.current().correlation_id,
        extra={
            "run_id": str(session_id),
            "correlation_id": str(run_context.current().correlation_id or ""),
        },
    )
    return {
        "session_id": session_id,
        "tasks": tasks,
        "created_count": created_count,
        "windows": created,
        "pending": len([item for item in created if parse_timestamp(item["due_at"]) > moment]),
    }


def list_recovery_tasks(
    status: str = "", limit: int = 100, session_id: str = ""
) -> list[dict[str, Any]]:
    """旧版裸数组视图（``?format=legacy``）；``session_id`` 与新版列表同义。"""
    sql = "SELECT * FROM publish_recovery_tasks"
    params: list[Any] = []
    where: list[str] = []
    if status:
        where.append("status = ?")
        params.append(status)
    if session_id:
        where.append("session_id = ?")
        params.append(session_id)
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY due_at LIMIT ?"
    params.append(max(1, limit))
    with connect() as conn:
        rows = conn.execute(sql, tuple(params)).fetchall()
    return [row_dict(row) for row in rows]


def due_recovery_tasks(now: datetime | None = None) -> list[dict[str, Any]]:
    """到期未闭环任务：pending 已到点，或 status=overdue（可能仍在退避）。"""
    moment = _recovery_now(now).isoformat()
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT * FROM publish_recovery_tasks
            WHERE status IN ('pending', 'overdue') AND due_at <= ?
            ORDER BY due_at
            """,
            (moment,),
        ).fetchall()
    return [row_dict(row) for row in rows]


def get_recovery_task(session_id: str, window_hours: int) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM publish_recovery_tasks"
            " WHERE session_id = ? AND window_hours = ?",
            (session_id, int(window_hours)),
        ).fetchone()
    return row_dict(row) if row else None


def recovery_list(
    status: str = "",
    session_id: str = "",
    limit: int = 100,
    *,
    now: datetime | None = None,
) -> dict[str, Any]:
    """列表接口的新形状：items + summary；非法状态直接拒绝（不静默返回空）。"""
    if status and status not in RECOVERY_TASK_STATUSES:
        raise ValueError(
            f"status 只支持 {'/'.join(RECOVERY_TASK_STATUSES)}"
        )
    sql = (
        "SELECT t.*, s.status AS session_status, s.account_id AS account_id"
        " FROM publish_recovery_tasks t"
        " LEFT JOIN publish_sessions s ON s.id = t.session_id"
    )
    params: list[Any] = []
    where: list[str] = []
    if status:
        where.append("t.status = ?")
        params.append(status)
    if session_id:
        where.append("t.session_id = ?")
        params.append(session_id)
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY t.due_at LIMIT ?"
    params.append(max(1, int(limit)))
    with connect() as conn:
        rows = [row_dict(row) for row in conn.execute(sql, tuple(params)).fetchall()]
        all_rows = [row_dict(row) for row in conn.execute(
            "SELECT status, due_at FROM publish_recovery_tasks"
        ).fetchall()]
    moment = _recovery_now(now)
    return {
        "items": [
            _recovery_derived(
                row,
                now=moment,
                session_status=str(row.get("session_status") or ""),
                account_id=str(row.get("account_id") or ""),
            )
            for row in rows
        ],
        "summary": _recovery_summary(all_rows, now=moment),
    }


def scan_due_recovery(now: datetime | None = None) -> dict[str, Any]:
    """把到点的 pending 任务推进为 overdue；幂等，返回本次推进结果。

    能力边界（R5 口径，勿误读为「自动回收」）：本函数**只做逾期标记**——
    - 不写 `attempts` / `last_attempt_at` / `last_error`：这三个字段只在
      `recovery_executor.attempt_recovery()` 真正执行过一次抓取后才写入；
    - 不抓取任何指标、不写 `publish_outcomes`，因此不会伪造「已回收」；
    - 真正的抓取只能由人工触发 `POST /api/publish/recovery/{session_id}/{window}/attempt`
      （且 `JICHUANG_RECOVERY_EXECUTOR` 默认 off；live 通道未接入前 fail-closed）。
    调度器的 `publish_recovery_scan`（每天 10:00）只调用本函数。
    """
    moment = _recovery_now(now)
    stamp = moment.isoformat()
    with connect() as conn:
        pending_total = conn.execute(
            "SELECT COUNT(*) FROM publish_recovery_tasks WHERE status = 'pending'"
        ).fetchone()[0]
        due_rows = conn.execute(
            """
            SELECT session_id, window_hours FROM publish_recovery_tasks
            WHERE status = 'pending' AND due_at <= ?
            ORDER BY due_at
            """,
            (stamp,),
        ).fetchall()
        ids = [f"{row['session_id']}:{int(row['window_hours'])}" for row in due_rows]
        for row in due_rows:
            # 只改状态：attempts/指标由 attempt_recovery 独占写入，此处绝不触碰。
            conn.execute(
                """
                UPDATE publish_recovery_tasks
                SET status = 'overdue', updated_at = ?
                WHERE session_id = ? AND window_hours = ? AND status = 'pending'
                """,
                (stamp, row["session_id"], int(row["window_hours"])),
            )
    if ids:
        LOGGER.info("复盘回收扫描：%d 个任务转 overdue", len(ids))
    return {"checked": int(pending_total), "overdue": len(ids), "ids": ids}


def skip_recovery(
    session_id: str,
    window_hours: int,
    reason: str,
    *,
    note: str = "",
    now: datetime | None = None,
) -> dict[str, Any]:
    """人工放弃某个回收窗口；已 done 的任务不允许再 skip。"""
    if int(window_hours) not in RECOVERY_WINDOWS:
        raise ValueError(f"回收窗口只支持 {RECOVERY_WINDOWS}")
    if reason not in RECOVERY_SKIP_REASONS:
        raise ValueError(f"跳过原因只支持 {'/'.join(RECOVERY_SKIP_REASONS)}")
    moment = _recovery_now(now)
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM publish_recovery_tasks"
            " WHERE session_id = ? AND window_hours = ?",
            (session_id, int(window_hours)),
        ).fetchone()
        if not row:
            raise ValueError("回收任务不存在")
        if str(row["status"]) == "done":
            raise RecoveryStateError("已完成的回收任务不能跳过")
        conn.execute(
            """
            UPDATE publish_recovery_tasks
            SET status = 'skipped', skipped_reason = ?, next_due_at = '',
                updated_at = ?
            WHERE session_id = ? AND window_hours = ?
            """,
            (reason, moment.isoformat(), session_id, int(window_hours)),
        )
    if note:
        LOGGER.info(
            "复盘回收跳过 run_id=%s window_hours=%s reason=%s note=%s",
            session_id,
            window_hours,
            reason,
            note,
        )
    return {
        "session_id": session_id,
        "window_hours": int(window_hours),
        "status": "skipped",
        "skipped_reason": reason,
        "next_due_at": "",
    }


def record_outcome(
    session_id: str,
    window_hours: int,
    counts: dict[str, Any],
    *,
    metrics_source: str = "manual",
    source_tier: str = "C",
    content_id: str | None = None,
    account_id: str | None = None,
    resolved_by: str = "manual",
) -> dict[str, Any]:
    """写入某回收窗口的互动计数；缺失字段保持 NULL。

    账号与内容一律从发布会话派生：客户端传入的值只作为一致性校验输入，
    与绑定的会话不一致时直接拒绝，避免错号、错内容写入运营数据。
    """
    if window_hours not in RECOVERY_WINDOWS:
        raise PublishError(f"回收窗口只支持 {RECOVERY_WINDOWS}")
    session = get_publish_session(session_id)
    bound_account = str(session.get("account_id") or "")
    if account_id and bound_account and account_id != bound_account:
        raise PublishError(
            f"回收数据的账号（{account_id}）与发布会话绑定的账号（{bound_account}）不一致"
        )
    if account_id and not bound_account:
        raise PublishError(
            "发布会话未绑定账号，不能按指定账号写入回收数据；请先补全会话账号绑定"
        )
    statuses = field_status(counts, COUNT_FIELDS)
    values = {
        name: (None if counts.get(name) is None else int(counts[name]))
        for name in COUNT_FIELDS
    }
    now = utc_now()
    session_job_id = session.get("content_job_id")
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO publish_outcomes
            (publish_session_id, window_hours, content_id, account_id, content_job_id,
             likes, saves, comments, shares, impressions, views, metrics_source,
             source_tier, field_status_json, collected_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(publish_session_id, window_hours) DO UPDATE SET
                likes = excluded.likes,
                saves = excluded.saves,
                comments = excluded.comments,
                shares = excluded.shares,
                impressions = excluded.impressions,
                views = excluded.views,
                metrics_source = excluded.metrics_source,
                source_tier = excluded.source_tier,
                field_status_json = excluded.field_status_json,
                collected_at = excluded.collected_at
            """,
            (
                session_id,
                window_hours,
                content_id or session.get("content_id"),
                bound_account,
                session_job_id,
                values["likes"],
                values["saves"],
                values["comments"],
                values["shares"],
                values["impressions"],
                values["views"],
                metrics_source,
                source_tier,
                json_dump(statuses),
                now,
            ),
        )
        conn.execute(
            """
            UPDATE publish_recovery_tasks
            SET status = 'done', resolved_by = ?, next_due_at = '',
                updated_at = ?
            WHERE session_id = ? AND window_hours = ?
            """,
            (resolved_by or "manual", now, session_id, window_hours),
        )
    LOGGER.info(
        "发布回收数据写入 run_id=%s window_hours=%s metrics_source=%s correlation_id=%s",
        session_id,
        window_hours,
        metrics_source,
        run_context.current().correlation_id,
        extra={
            "run_id": str(session_id),
            "correlation_id": str(run_context.current().correlation_id or ""),
        },
    )
    return {
        "session_id": session_id,
        "window_hours": window_hours,
        "counts": values,
        "field_status": statuses,
        "collected_at": now,
    }


# --- 4.4 实验指标 ---------------------------------------------------------


def experiment_report(days: int = 7) -> dict[str, Any]:
    """发布实验观测指标；率的分母全部来自已知计数。"""
    now = datetime.now(timezone.utc)
    cutoff = (now - timedelta(days=days)).isoformat()
    with connect() as conn:
        sessions = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM publish_sessions WHERE created_at >= ?", (cutoff,)
            ).fetchall()
        ]
        jobs = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM content_jobs WHERE created_at >= ?", (cutoff,)
            ).fetchall()
        ]
        outcomes = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM publish_outcomes WHERE collected_at >= ?", (cutoff,)
            ).fetchall()
        ]
    total = len(sessions)
    published = [item for item in sessions if item["status"] == "published"]
    unknown = [item for item in sessions if item["status"] == "result_unknown"]
    failed = [item for item in sessions if item["status"] in {"failed", "needs_login"}]
    cancelled = [item for item in sessions if item["status"] == "cancelled"]
    reviewed = [job for job in jobs if (job.get("review") or "{}") != "{}"]
    approved = [
        job
        for job in reviewed
        if isinstance(json_load(job["review"], {}), dict)
        and json_load(job["review"], {}).get("approved") is not False
    ]
    hashes: dict[str, int] = {}
    for item in sessions:
        key = item.get("content_hash") or ""
        if key:
            hashes[key] = hashes.get(key, 0) + 1
    duplicates = sum(count - 1 for count in hashes.values() if count > 1)
    def ratio(part: int, whole: int) -> float | None:
        return round(part / whole, 4) if whole else None

    return {
        "experiment_version": EXPERIMENT_VERSION,
        "window_days": days,
        "active_experiment": get_active_experiment(),
        "published_count": len(published),
        "session_total": total,
        "review_pass_rate": ratio(len(approved), len(reviewed)),
        "publish_success_rate": ratio(len(published), total),
        "unknown_result_rate": ratio(len(unknown), total),
        "duplicate_publish_count": duplicates,
        "duplicate_publish_rate": ratio(duplicates, total),
        "account_anomaly_rate": ratio(len(failed), total),
        "cancelled_count": len(cancelled),
        "outcomes_collected": len(outcomes),
        "denominator_note": "所有比率的分母都是已知会话数或已知审核数，不使用估算值",
        "frequency_rule": "默认 1 次/日；只有质量与稳定性达标后才可升到 2 次/日，且最小间隔 ≥240 分钟",
    }


def list_sessions(status: str = "", limit: int = 20) -> list[dict[str, Any]]:
    return list_publish_sessions(limit=limit, status=status)


def session_detail(session_id: str) -> dict[str, Any]:
    session = get_publish_session(session_id)
    with connect() as conn:
        outcomes = [
            {**row_dict(row), "field_status": json_load(row["field_status_json"], {})}
            for row in conn.execute(
                "SELECT * FROM publish_outcomes WHERE publish_session_id = ?"
                " ORDER BY window_hours",
                (session_id,),
            ).fetchall()
        ]
        tasks = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM publish_recovery_tasks WHERE session_id = ?"
                " ORDER BY window_hours",
                (session_id,),
            ).fetchall()
        ]
    moment = datetime.now(timezone.utc)
    tasks = [_recovery_derived(item, now=moment) for item in tasks]
    session_dir = settings.publish_sessions_dir / session_id
    artifacts = (
        sorted(path.name for path in session_dir.iterdir() if path.is_file())
        if session_dir.exists()
        else []
    )
    account_profile = _session_account_profile(session)
    session["account_browser_confirmed"] = bool(account_profile.get("browser_confirmed"))
    session["account_cookie_key"] = str(account_profile.get("cookie_key") or "")
    return {
        "session": session,
        "outcomes": outcomes,
        "recovery_tasks": tasks,
        "artifacts": artifacts,
        # 5.5.1：动作阶段与最终状态可回放
        "actions": behavior.list_actions(task_id=session_id, limit=500),
        "action_summary": behavior.task_action_summary(session_id),
        "anomaly": behavior.circuit_decision(
            [
                item["target"]
                for item in behavior.list_actions(task_id=session_id, limit=500)
                if item["action"] == "abort_on_anomaly" and item["target"]
            ]
        ),
        "gray_mode": settings.gray_mode,
        "sandbox": settings.sandbox_publish,
    }
