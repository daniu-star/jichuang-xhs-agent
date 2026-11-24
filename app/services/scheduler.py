"""每日运营定时任务（任务书 6.2 / V2-5-03 可恢复任务执行器）。

只做三件事：到点采集、到点刷新目标账号、到点生成日报。
判定逻辑抽成纯函数 `due_jobs`；运行状态落在 SQLite `scheduled_jobs` 表（v17 迁移），
而不是单文件 JSON：

- claim/lease：`BEGIN IMMEDIATE` 事务里用一条带状态条件的 UPDATE 抢占，
  `rowcount == 1` 才算成功；`UNIQUE (job_key, scheduled_for)` 保证同一任务同一天只有一行；
- 同一任务同一天只允许一个有效 claim；租约过期后下一个 claim 才能接管（attempt 自增）；
- finish 校验 run_id，旧 claim 无法覆盖新执行结果；
- 失败落库（status=failed + error + result_json 里的分类与 next_action），
  单个任务失败不会中断同一轮其它任务；
- 旧 `data/scheduler_state.json` 只做一次性导入，导入后调度状态完全以数据库为准，
  不再写回 JSON。
"""
from __future__ import annotations

import json
import logging
import os
import sqlite3
import contextvars
import threading
import uuid

from app.services import run_context
from dataclasses import dataclass
from datetime import datetime, timedelta, time as clock_time, timezone
from pathlib import Path
from typing import Any, Callable

from app.config import settings
from app.db import connect, json_dump, json_load, row_dict

LOGGER = logging.getLogger(__name__)

# 租约默认时长（秒）；执行期间由后台线程按 1/3 周期续租，长任务不会被误判为过期。
DEFAULT_LEASE_SECONDS = 300

# 任务行状态机：pending → claimed → running → done / failed / skipped；
# claimed/running 在租约过期后可被 recover_expired 标记为 expired，
# expired 与 failed 都允许下一次 claim 接管（attempt 自增）。
STATUS_PENDING = "pending"
STATUS_CLAIMED = "claimed"
STATUS_RUNNING = "running"
STATUS_DONE = "done"
STATUS_FAILED = "failed"
STATUS_SKIPPED = "skipped"
STATUS_EXPIRED = "expired"

ACTIVE_STATUSES = frozenset({STATUS_CLAIMED, STATUS_RUNNING})
FINISH_STATUSES = frozenset({STATUS_DONE, STATUS_FAILED, STATUS_SKIPPED})

# 对外（前端/旧测试）仍使用 ok / error 词汇，数据库使用 done / failed。
_LEGACY_STATUS: dict[str, str] = {
    STATUS_PENDING: "pending",
    STATUS_CLAIMED: "running",
    STATUS_RUNNING: "running",
    STATUS_DONE: "ok",
    STATUS_FAILED: "error",
    STATUS_SKIPPED: "skipped",
    STATUS_EXPIRED: "expired",
}
_STATUS_FROM_LEGACY: dict[str, str] = {
    "ok": STATUS_DONE,
    "skipped": STATUS_SKIPPED,
    "error": STATUS_FAILED,
}

# 5.5「采集与重试约束」：只有可安全重试的错误才允许自动重试，其余必须转人工。
# 字段沿用 collection.ERROR_POLICY 的约定（error_type / retryable / next_action）。
ERROR_POLICY: dict[str, dict[str, Any]] = {
    "network_transient": {
        "retryable": True,
        "human_required": False,
        "next_action": "按任务预算做一次有限重试，仍失败则停止",
    },
    "browser_crashed": {
        "retryable": True,
        "human_required": False,
        "next_action": "有限恢复浏览器；恢复失败则停止",
    },
    "db_busy": {
        "retryable": True,
        "human_required": False,
        "next_action": "等待下一轮调度重试，不要并发手工补跑",
    },
    "config_error": {
        "retryable": False,
        "human_required": True,
        "next_action": "补齐配置后手动补跑",
    },
    "permission_denied": {
        "retryable": False,
        "human_required": True,
        "next_action": "检查账号/文件权限并转人工",
    },
    "lease_lost": {
        "retryable": False,
        "human_required": True,
        "next_action": "检查是否多个 worker 复用了同一 worker_id",
    },
    "unknown": {
        "retryable": False,
        "human_required": True,
        "next_action": "停止自动重试并人工排查",
    },
}


@dataclass(frozen=True)
class DailyJob:
    key: str
    label: str
    at: str  # "HH:MM" 本地时间
    checkpoint: str  # 对应 ops.CHECKPOINTS 的 key


JOBS: tuple[DailyJob, ...] = (
    DailyJob("trend_collect", "每日热点采集", "08:30", "collect"),
    DailyJob("account_refresh", "目标账号到期刷新", "09:00", "review_candidates"),
    DailyJob("publish_recovery_scan", "发布复盘到期扫描", "10:00", "recover"),
    DailyJob("daily_report", "生成运营日报", "23:30", "report"),
    DailyJob("archive_prune", "诊断归档清理", "23:40", "service"),
)


def _job_time(job: DailyJob) -> clock_time:
    hour, minute = job.at.split(":")
    return clock_time(int(hour), int(minute))


# --- 时间与错误分类 ---------------------------------------------------------


def _now() -> datetime:
    """调度时钟：本机时区的当前时间（与旧实现的 datetime.now() 语义一致）。"""
    return datetime.now()


def _as_utc(moment: datetime) -> datetime:
    """把调度时刻换算成 UTC；朴素时间按本机时区解释（与 datetime.now() 一致）。"""
    return moment.astimezone(timezone.utc)


def _utc_iso(moment: datetime) -> str:
    """租约等跨进程比较的字段统一存 UTC ISO8601（微秒定长，可直接字符串比较）。"""
    return _as_utc(moment).isoformat(timespec="microseconds")


def _local_iso(moment: datetime) -> str:
    """运行历史存本机时间，便于按天幂等键与前端展示。"""
    local = moment.astimezone().replace(tzinfo=None) if moment.tzinfo else moment
    return local.isoformat(timespec="microseconds")


def _display_time(value: str | None) -> str:
    """把库里的本地时间戳截成 HH:MM:SS，保持旧 JSON 记录里的 at 字段格式。"""
    if not value:
        return ""
    text = str(value)
    return text[11:19] if len(text) >= 19 else text


def _scheduled_for(moment: datetime) -> str:
    """按天幂等键，使用本机日期（与旧 JSON 状态文件里的 date 语义一致）。"""
    return _local_iso(moment)[:10]


def classify_error(exc: BaseException) -> dict[str, Any]:
    """给任务异常分类，返回错误类型、是否可重试与下一步动作（5.5）。"""
    message = str(exc)
    lowered = message.lower()
    kind = "unknown"
    if isinstance(exc, PermissionError):
        kind = "permission_denied"
    if isinstance(exc, (TimeoutError, ConnectionError)) or any(
        token in lowered
        for token in (
            "timed out",
            "timeout",
            "connection refused",
            "connection reset",
            "temporary failure in name resolution",
            "network is unreachable",
        )
    ):
        kind = "network_transient"
    if isinstance(exc, sqlite3.OperationalError) and any(
        token in lowered for token in ("locked", "busy")
    ):
        kind = "db_busy"
    if isinstance(exc, FileNotFoundError) or "未配置" in message or "not configured" in lowered:
        kind = "config_error"
    if isinstance(exc, KeyError):
        kind = "config_error"
    if any(
        token in lowered
        for token in ("playwright", "target closed", "page crashed", "browser has been closed")
    ):
        kind = "browser_crashed"
    policy = ERROR_POLICY[kind]
    return {
        "error_type": kind,
        "message": message,
        "retryable": policy["retryable"],
        "human_required": policy["human_required"],
        "next_action": policy["next_action"],
    }


# --- 运行器 -----------------------------------------------------------------


def _run_trend_collect() -> dict[str, Any]:
    from app.services import collection, trends

    keywords = [item.strip() for item in settings.trend_keywords.split(",") if item.strip()]
    if not keywords:
        return {"skipped": "未配置 TREND_KEYWORDS，热点任务不执行"}
    task = trends.create_task({"keywords": keywords, "time_window": "24h", "limit": 20})
    run_id = task["run"]["id"]
    if not task.get("created", False):
        return {"skipped": "当日任务已存在（幂等复用）", "run_id": run_id}
    trends.run_task(run_id)
    return {"run_id": run_id, "status": collection.get_run(run_id)["status"]}


def _run_account_refresh() -> dict[str, Any]:
    from app.services import accounts

    result = accounts.collect_due_targets()
    return {
        "attempted": result["attempted"],
        "succeeded": result["succeeded"],
        "failed": result["failed"],
        "paused": [item["account_id"] for item in result["paused"]],
    }


def _run_daily_report() -> dict[str, Any]:
    from app.services import ops

    report = ops.daily_report(persist=True)
    return {"report_date": report["report_date"], "status": report["status"]}


def _run_publish_recovery_scan() -> dict[str, Any]:
    from app.services import publishing

    result = publishing.scan_due_recovery()
    return {
        "checked": result["checked"],
        "overdue": result["overdue"],
        "ids": result["ids"],
    }


def _run_archive_prune() -> dict[str, Any]:
    """每日清理诊断归档（launch_errors / publish-*.log）。

    R13 从 ``publishing.prepare()`` 主链路挪到这里：发布准备不再顺手做文件清理，
    维护动作按固定周期执行；``prune_all`` 内部永不抛异常，外面仍兜一层，避免
    单次维护失败拖垮整轮调度。
    """
    from app.services import archive_retention

    try:
        result = archive_retention.prune_all()
    except Exception:  # noqa: BLE001 - 维护动作失败不能影响其它定时任务
        LOGGER.warning("定时归档清理失败（不影响发布）", exc_info=True)
        return {"ok": False, "deleted": 0, "errors": 0}
    return {
        "ok": bool(result.get("ok")),
        "deleted": int(result.get("deleted") or 0),
        "errors": int(result.get("errors") or 0),
    }


RUNNERS: dict[str, Callable[[], dict[str, Any]]] = {
    "trend_collect": _run_trend_collect,
    "account_refresh": _run_account_refresh,
    "publish_recovery_scan": _run_publish_recovery_scan,
    "daily_report": _run_daily_report,
    "archive_prune": _run_archive_prune,
}


# --- 旧 JSON 状态：只读迁移 -------------------------------------------------


def _state_path() -> Path:
    """旧 JSON 状态文件位置；仅用于一次性导入历史记录（保留以便测试与运维识别）。"""
    return settings.data_dir / "scheduler_state.json"


def load_state() -> dict[str, Any]:
    """读取旧 JSON 状态（损坏或缺失时返回空状态），仅供迁移使用。"""
    path = _state_path()
    if not path.exists():
        return {"jobs": {}}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"jobs": {}}
    if not isinstance(data, dict) or not isinstance(data.get("jobs"), dict):
        return {"jobs": {}}
    return {"jobs": data["jobs"]}


_legacy_import_lock = threading.Lock()
_legacy_imported = False


def _import_legacy_state() -> int:
    """把旧 JSON 的最后一次运行记录一次性导入 `scheduled_jobs`（幂等）。

    导入后调度状态只读写数据库；旧文件保留作审计，不再被更新。
    返回本次导入的行数（已导入或文件不存在时为 0）。
    """
    global _legacy_imported
    with _legacy_import_lock:
        if _legacy_imported:
            return 0
        jobs = load_state().get("jobs") or {}
        rows: list[tuple[Any, ...]] = []
        for job in JOBS:
            record = jobs.get(job.key)
            if not isinstance(record, dict):
                continue
            day = str(record.get("date") or "").strip()
            db_status = _STATUS_FROM_LEGACY.get(str(record.get("status") or ""))
            if not day or db_status is None:
                continue
            at = str(record.get("at") or "")
            stamp = f"{day}T{at}" if len(at) == 8 else f"{day}T00:00:00"
            detail = record.get("detail")
            result_json = json_dump(
                {
                    "detail": detail if isinstance(detail, dict) else {},
                    "imported_from": "scheduler_state.json",
                }
            )
            error = ""
            if db_status == STATUS_FAILED and isinstance(detail, dict):
                error = str(detail.get("error") or "")
            rows.append(
                (
                    job.key,
                    day,
                    db_status,
                    "legacy-import",
                    1,
                    "legacy-import",
                    stamp,
                    stamp,
                    error,
                    result_json,
                    stamp,
                    stamp,
                )
            )
        if rows:
            with connect() as conn:
                conn.executemany(
                    """
                    INSERT OR IGNORE INTO scheduled_jobs
                    (job_key, scheduled_for, status, claimed_by, attempt, run_id,
                     started_at, finished_at, error, result_json, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    rows,
                )
        _legacy_imported = True
        if rows:
            LOGGER.info("已从旧调度状态文件导入 %d 条历史记录", len(rows))
        return len(rows)


def _ensure_legacy_imported() -> None:
    try:
        _import_legacy_state()
    except sqlite3.Error:
        # 迁移失败不阻塞主流程，但要留痕，并在下一次调用时重试
        LOGGER.exception("旧调度状态迁移失败，本次以数据库记录为准")


# --- claim / lease（SQLite 事务） -------------------------------------------


def _insert_pending_row(
    conn: sqlite3.Connection, job_key: str, scheduled_for: str, stamp: str
) -> None:
    """任务当天第一次出现时补建 pending 行；已存在则不做任何事。"""
    conn.execute(
        """
        INSERT OR IGNORE INTO scheduled_jobs
        (job_key, scheduled_for, status, attempt, created_at, updated_at)
        VALUES (?, ?, ?, 0, ?, ?)
        """,
        (job_key, scheduled_for, STATUS_PENDING, stamp, stamp),
    )


def claim(
    job_key: str,
    scheduled_for: str,
    worker_id: str,
    lease_seconds: int = DEFAULT_LEASE_SECONDS,
    *,
    now: datetime | None = None,
) -> dict[str, Any] | None:
    """原子抢占某天某任务；已被有效租约占用时返回 None。

    并发安全依赖三点：`BEGIN IMMEDIATE` 写锁、带状态条件的单条 UPDATE、
    `UNIQUE (job_key, scheduled_for)`；`rowcount == 1` 才算抢占成功。
    可抢占的状态：pending / failed / expired，以及租约已过期的 claimed / running。
    """
    job_key = str(job_key).strip()
    scheduled_for = str(scheduled_for).strip()
    if not job_key or not scheduled_for:
        raise ValueError("job_key 与 scheduled_for 不能为空")
    moment = now or _now()
    lease = max(1, int(lease_seconds))
    worker = str(worker_id or "local").strip() or "local"
    stamp = _local_iso(moment)
    lease_until = _utc_iso(moment + timedelta(seconds=lease))
    run_id = uuid.uuid4().hex
    # 链路 ID：人工补跑沿用请求的 correlation_id，后台定时任务生成新的，
    # 这样「接口 → scheduled_jobs → 日志」三处能对齐同一个值。
    correlation_id = run_context.current().correlation_id or run_context.new_id()
    _ensure_legacy_imported()
    with connect() as conn:
        conn.execute("BEGIN IMMEDIATE")
        _insert_pending_row(conn, job_key, scheduled_for, stamp)
        cursor = conn.execute(
            """
            UPDATE scheduled_jobs
               SET status = ?, claimed_by = ?, lease_until = ?, attempt = attempt + 1,
                   run_id = ?, correlation_id = ?, started_at = ?, finished_at = NULL,
                   error = '', result_json = '{}', updated_at = ?
             WHERE job_key = ? AND scheduled_for = ?
               AND (
                    status IN (?, ?, ?)
                    OR (status IN (?, ?) AND (lease_until IS NULL OR lease_until < ?))
               )
            """,
            (
                STATUS_CLAIMED,
                worker,
                lease_until,
                run_id,
                correlation_id,
                stamp,
                stamp,
                job_key,
                scheduled_for,
                STATUS_PENDING,
                STATUS_FAILED,
                STATUS_EXPIRED,
                STATUS_CLAIMED,
                STATUS_RUNNING,
                _utc_iso(moment),
            ),
        )
        if cursor.rowcount != 1:
            return None
        row = conn.execute(
            "SELECT * FROM scheduled_jobs WHERE job_key = ? AND scheduled_for = ?",
            (job_key, scheduled_for),
        ).fetchone()
        payload = row_dict(row)
    payload["lease_seconds"] = lease
    return payload


def heartbeat(
    run_id: str,
    lease_seconds: int = DEFAULT_LEASE_SECONDS,
    *,
    now: datetime | None = None,
) -> bool:
    """续租；run_id 已不是所有者（被接管或已结束）时返回 False。"""
    moment = now or _now()
    lease = max(1, int(lease_seconds))
    with connect() as conn:
        cursor = conn.execute(
            """
            UPDATE scheduled_jobs
               SET lease_until = ?, updated_at = ?
             WHERE run_id = ? AND status IN (?, ?)
            """,
            (
                _utc_iso(moment + timedelta(seconds=lease)),
                _local_iso(moment),
                str(run_id),
                STATUS_CLAIMED,
                STATUS_RUNNING,
            ),
        )
        updated = cursor.rowcount == 1
    return updated


def finish(
    run_id: str,
    status: str,
    result: dict[str, Any] | None = None,
    error: str = "",
    *,
    now: datetime | None = None,
) -> dict[str, Any] | None:
    """落最终状态；run_id 已被接管时返回 None，绝不覆盖新执行者的结果。"""
    if status not in FINISH_STATUSES:
        raise ValueError(f"finish 不接受状态：{status}")
    moment = now or _now()
    stamp = _local_iso(moment)
    with connect() as conn:
        cursor = conn.execute(
            """
            UPDATE scheduled_jobs
               SET status = ?, result_json = ?, error = ?, finished_at = ?,
                   updated_at = ?, lease_until = NULL
             WHERE run_id = ? AND status IN (?, ?)
            """,
            (
                status,
                json_dump(result or {}),
                str(error or ""),
                stamp,
                stamp,
                str(run_id),
                STATUS_CLAIMED,
                STATUS_RUNNING,
            ),
        )
        if cursor.rowcount != 1:
            return None
        row = conn.execute(
            "SELECT * FROM scheduled_jobs WHERE run_id = ?", (str(run_id),)
        ).fetchone()
        payload = row_dict(row)
    return payload


def _mark_running(run_id: str, moment: datetime) -> bool:
    """claim → running；刚抢到租约后执行前调用，供状态机与审计区分。"""
    with connect() as conn:
        cursor = conn.execute(
            "UPDATE scheduled_jobs SET status = ?, updated_at = ?"
            " WHERE run_id = ? AND status = ?",
            (STATUS_RUNNING, _local_iso(moment), str(run_id), STATUS_CLAIMED),
        )
        marked = cursor.rowcount == 1
    return marked


def recover_expired(now: datetime | None = None) -> list[dict[str, Any]]:
    """把租约过期的 claimed/running 标记为 expired，返回被回收的任务。

    服务启动时调用一次即可；函数本身可重复调用，标记后由下一次 claim 接管
    （attempt 自增，旧 run_id 的 finish 会被拒绝）。
    """
    moment = now or _now()
    now_utc = _utc_iso(moment)
    stamp = _local_iso(moment)
    _ensure_legacy_imported()
    # 先只读探测，绝大多数 tick 没有过期租约，避免无谓地占用写锁
    with connect() as conn:
        candidate = conn.execute(
            """
            SELECT id FROM scheduled_jobs
             WHERE status IN (?, ?) AND (lease_until IS NULL OR lease_until < ?)
             LIMIT 1
            """,
            (STATUS_CLAIMED, STATUS_RUNNING, now_utc),
        ).fetchone()
    if candidate is None:
        return []
    with connect() as conn:
        conn.execute("BEGIN IMMEDIATE")
        rows = conn.execute(
            """
            SELECT * FROM scheduled_jobs
             WHERE status IN (?, ?) AND (lease_until IS NULL OR lease_until < ?)
             ORDER BY id
            """,
            (STATUS_CLAIMED, STATUS_RUNNING, now_utc),
        ).fetchall()
        if not rows:
            return []
        ids = [int(row["id"]) for row in rows]
        placeholders = ",".join("?" for _ in ids)
        policy = ERROR_POLICY["lease_lost"]
        result_json = json_dump(
            {
                "error_type": "lease_lost",
                "retryable": True,
                "human_required": policy["human_required"],
                "next_action": "由下一个 claim 接管重试",
                "recovered_at": stamp,
            }
        )
        error = "租约已过期：执行进程可能异常退出，任务待接管"
        conn.execute(
            f"""
            UPDATE scheduled_jobs
               SET status = ?, error = ?, result_json = ?, finished_at = ?,
                   updated_at = ?
             WHERE id IN ({placeholders}) AND status IN (?, ?)
            """,
            (STATUS_EXPIRED, error, result_json, stamp, stamp, *ids, *ACTIVE_STATUSES),
        )
    recovered: list[dict[str, Any]] = []
    for row in rows:
        item = row_dict(row)
        item.update(
            {
                "status": STATUS_EXPIRED,
                "error": error,
                "result_json": result_json,
                "finished_at": stamp,
                "updated_at": stamp,
                "next_action": "由下一个 claim 接管重试",
            }
        )
        recovered.append(item)
    return recovered


# --- 判定与执行 -------------------------------------------------------------


def due_jobs(now: datetime, state: dict[str, Any]) -> list[DailyJob]:
    """返回「今天该跑但还没跑」的任务；同一任务同一天只跑一次。

    纯函数，`state` 既可以是旧 JSON 结构，也可以由 `_daily_state` 从数据库投影，
    这样判定规则只有一份。failed/expired 不算完成，允许当天重试。
    """
    today = now.date().isoformat()
    last = state.get("jobs") or {}
    due: list[DailyJob] = []
    for job in JOBS:
        if now.time() < _job_time(job):
            continue
        record = last.get(job.key) or {}
        if record.get("date") == today and record.get("status") in {"ok", "skipped"}:
            continue
        due.append(job)
    return due


def _daily_state(moment: datetime) -> dict[str, Any]:
    """把当天数据库状态投影成旧版 state dict，复用 due_jobs 的纯判定。"""
    day = _scheduled_for(moment)
    with connect() as conn:
        rows = conn.execute(
            "SELECT job_key, status FROM scheduled_jobs WHERE scheduled_for = ?",
            (day,),
        ).fetchall()
    jobs: dict[str, Any] = {}
    for row in rows:
        jobs[str(row["job_key"])] = {
            "date": day,
            "status": _LEGACY_STATUS.get(str(row["status"]), str(row["status"])),
        }
    return {"jobs": jobs}


def _lease_keeper(run_id: str, lease_seconds: int, stopped: threading.Event) -> None:
    """执行期间按租约 1/3 的周期续租，避免长任务被别的 worker 误判为过期。"""
    interval = max(2.0, float(lease_seconds) / 3.0)
    while not stopped.wait(interval):
        try:
            if not heartbeat(run_id, lease_seconds):
                LOGGER.warning(
                    "调度任务续租失败：run_id=%s 已被接管或已结束", run_id
                )
                return
        except sqlite3.Error:
            # 数据库瞬时锁冲突等错误允许下一轮继续续租，但必须留痕
            LOGGER.exception("调度任务续租出错：run_id=%s（下一轮继续尝试）", run_id)


def _execute(
    job: DailyJob, claimed: dict[str, Any], moment: datetime
) -> dict[str, Any]:
    """执行已抢到租约的任务，并把最终状态写回数据库。"""
    run_id = str(claimed["run_id"])
    attempt = int(claimed["attempt"])
    lease_seconds = int(claimed.get("lease_seconds") or DEFAULT_LEASE_SECONDS)
    record: dict[str, Any] = {
        "key": job.key,
        "label": job.label,
        "date": str(claimed["scheduled_for"]),
        "at": _display_time(_local_iso(moment)),
        "run_id": run_id,
        "attempt": attempt,
        "worker_id": str(claimed["claimed_by"]),
        "state": STATUS_CLAIMED,
        "status": "running",
        "detail": {},
    }
    if not _mark_running(run_id, moment):
        record.update(status="error", state=STATUS_FAILED)
        record["detail"] = {
            "error": "抢占后状态已变化，拒绝执行",
            "error_type": "lease_lost",
            "next_action": ERROR_POLICY["lease_lost"]["next_action"],
        }
        LOGGER.error("调度任务 %s 抢占后失去租约：run_id=%s", job.key, run_id)
        return record

    detail: dict[str, Any] = {}
    failure: Exception | None = None
    stopped = threading.Event()
    keeper = threading.Thread(
        target=_lease_keeper,
        args=(run_id, lease_seconds, stopped),
        name=f"ops-lease-{job.key}",
        daemon=True,
    )
    keeper.start()
    try:
        # 在上下文副本里执行运行器：后台调度线程与人工补跑共用同一条链路信息，
        # 且不会把本次执行的 ID 残留到下一轮 tick。
        correlation_id = str(claimed.get("correlation_id") or "")

        def _run() -> dict[str, Any]:
            if correlation_id:
                run_context.bind(
                    run_id=run_id, correlation_id=correlation_id, task_id=run_id
                )
            return RUNNERS[job.key]() or {}

        detail = contextvars.copy_context().run(_run)
        if not isinstance(detail, dict):
            raise TypeError(f"运行器返回结构非法：{type(detail).__name__}")
    except Exception as exc:  # noqa: BLE001 - 任务失败必须落库，不能拖垮整轮调度
        failure = exc
    finally:
        stopped.set()
        keeper.join(timeout=1.0)

    if failure is not None:
        error_text = f"{type(failure).__name__}: {failure}"
        policy = classify_error(failure)
        result = {
            "error": error_text,
            "error_type": policy["error_type"],
            "retryable": policy["retryable"],
            "human_required": policy["human_required"],
            "next_action": policy["next_action"],
            "attempt": attempt,
            "worker_id": record["worker_id"],
            "run_id": run_id,
        }
        finished = finish(run_id, STATUS_FAILED, result, error_text, now=moment)
        record.update(status="error", state=STATUS_FAILED)
        record["detail"] = {
            "error": error_text,
            "error_type": policy["error_type"],
            "retryable": policy["retryable"],
            "next_action": policy["next_action"],
        }
        LOGGER.warning("调度任务 %s 执行失败（attempt=%s）：%s", job.key, attempt, error_text)
    elif detail.get("skipped"):
        reason = str(detail.get("skipped") or "未说明跳过原因")
        result = {
            "detail": detail,
            "skipped_reason": reason,
            "attempt": attempt,
            "worker_id": record["worker_id"],
            "run_id": run_id,
        }
        finished = finish(run_id, STATUS_SKIPPED, result, "", now=moment)
        record.update(status="skipped", state=STATUS_SKIPPED, detail=detail)
    else:
        result = {
            "detail": detail,
            "attempt": attempt,
            "worker_id": record["worker_id"],
            "run_id": run_id,
        }
        finished = finish(run_id, STATUS_DONE, result, "", now=moment)
        record.update(status="ok", state=STATUS_DONE, detail=detail)

    if finished is None:
        # 任务执行期间租约被接管：结果不得覆盖新执行者，只在本轮返回值里报告
        record.update(status="error", state=STATUS_FAILED)
        record["detail"] = {
            "error": "任务执行完成后租约已被接管，本次结果未写入数据库",
            "error_type": "lease_lost",
            "retryable": False,
            "next_action": ERROR_POLICY["lease_lost"]["next_action"],
        }
        LOGGER.error(
            "调度任务 %s 完成时租约已被接管，结果未落库：run_id=%s", job.key, run_id
        )
    else:
        record["finished_at"] = finished["finished_at"]
    return record


def run_job(
    job: DailyJob,
    now: datetime | None = None,
    *,
    worker_id: str = "local",
    lease_seconds: int = DEFAULT_LEASE_SECONDS,
) -> dict[str, Any]:
    """执行单个任务：先 claim 再执行，最终状态落库（失败只记录，不抛出）。

    未抢到租约（其它 worker 正在执行或当天已完成）时返回 status="busy"，
    不会重复执行任务。
    """
    moment = now or _now()
    _ensure_legacy_imported()
    day = _scheduled_for(moment)
    claimed = claim(job.key, day, worker_id, lease_seconds, now=moment)
    if claimed is None:
        return {
            "key": job.key,
            "label": job.label,
            "date": day,
            "at": _display_time(_local_iso(moment)),
            "status": "busy",
            "state": "leased",
            "detail": {"reason": "该任务当天已被其它 worker 持有有效租约或已完成"},
        }
    return _execute(job, claimed, moment)


def run_due(
    now: datetime | None = None,
    worker_id: str = "local",
    *,
    lease_seconds: int = DEFAULT_LEASE_SECONDS,
) -> list[dict[str, Any]]:
    """按到期任务逐个 claim → 执行 → finish；单个任务失败不影响其它任务。"""
    moment = now or _now()
    _ensure_legacy_imported()
    try:
        recover_expired(moment)
    except sqlite3.Error:
        LOGGER.exception("回收过期租约失败，本轮继续尝试执行到期任务")
    executed: list[dict[str, Any]] = []
    for job in due_jobs(moment, _daily_state(moment)):
        try:
            claimed = claim(
                job.key, _scheduled_for(moment), worker_id, lease_seconds, now=moment
            )
        except sqlite3.Error:
            LOGGER.exception("抢占任务 %s 失败，跳过本轮", job.key)
            continue
        if claimed is None:
            # 已有其它 worker 持有有效租约，交给对方执行
            continue
        try:
            executed.append(_execute(job, claimed, moment))
        except sqlite3.Error:
            # 落库失败属于基础设施异常：留痕后继续执行其它任务，避免整轮中断
            LOGGER.exception("任务 %s 执行期间数据库异常，本轮跳过", job.key)
            continue
    return executed


# --- 总览 -------------------------------------------------------------------


def _latest_row(job_key: str, day: str) -> dict[str, Any] | None:
    """任务最近一次运行（不晚于查询当天，避免读到未来日期）。"""
    with connect() as conn:
        row = conn.execute(
            """
            SELECT * FROM scheduled_jobs
             WHERE job_key = ? AND scheduled_for <= ?
             ORDER BY scheduled_for DESC, id DESC LIMIT 1
            """,
            (job_key, day),
        ).fetchone()
        payload = row_dict(row) if row else None
    return payload


def _recoverable_rows(moment: datetime) -> list[dict[str, Any]]:
    """当前仍处于 claimed/running 但租约已过期的任务（等待 recover/接管）。"""
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT * FROM scheduled_jobs
             WHERE status IN (?, ?) AND (lease_until IS NULL OR lease_until < ?)
             ORDER BY id
            """,
            (STATUS_CLAIMED, STATUS_RUNNING, _utc_iso(moment)),
        ).fetchall()
        items = [row_dict(row) for row in rows]
    return items


def _leased_keys(day: str, moment: datetime) -> set[str]:
    """当天仍被有效租约占用的任务（正在执行），不会被重复列为 due_now。"""
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT job_key FROM scheduled_jobs
             WHERE scheduled_for = ? AND status IN (?, ?)
               AND (lease_until IS NULL OR lease_until >= ?)
            """,
            (day, STATUS_CLAIMED, STATUS_RUNNING, _utc_iso(moment)),
        ).fetchall()
    return {str(row["job_key"]) for row in rows}


def list_runs(job_key: str = "", limit: int = 20) -> list[dict[str, Any]]:
    """按天查询任务运行历史（最新在前），供 API 展示失败原因与恢复轨迹。

    P1-07 要求保留失败历史：每条记录包含 status / attempt / run_id / correlation_id / error，
    以及 result_json 解析后的错误分类与 next_action。
    """
    _ensure_legacy_imported()
    size = max(1, min(200, int(limit)))
    sql = "SELECT * FROM scheduled_jobs"
    params: list[Any] = []
    if job_key:
        sql += " WHERE job_key = ?"
        params.append(str(job_key))
    sql += " ORDER BY scheduled_for DESC, id DESC LIMIT ?"
    params.append(size)
    with connect() as conn:
        rows = conn.execute(sql, tuple(params)).fetchall()
        items = [row_dict(row) for row in rows]
    history: list[dict[str, Any]] = []
    for item in items:
        result = json_load(str(item.get("result_json") or ""), {})
        item["result"] = result if isinstance(result, dict) else {}
        item["status_label"] = _LEGACY_STATUS.get(
            str(item.get("status")), str(item.get("status"))
        )
        history.append(item)
    return history


def _legacy_last(row: dict[str, Any]) -> dict[str, Any]:
    """把数据库行投影成旧版 last 记录（date/at/status/detail），并补充审计字段。"""
    result = json_load(str(row.get("result_json") or ""), {})
    if not isinstance(result, dict):
        result = {}
    detail = result.get("detail")
    return {
        "date": row.get("scheduled_for"),
        "at": _display_time(row.get("started_at") or row.get("finished_at")),
        "status": _LEGACY_STATUS.get(str(row.get("status")), str(row.get("status"))),
        "detail": detail if detail is not None else result,
        "state": row.get("status"),
        "run_id": row.get("run_id"),
        "attempt": row.get("attempt"),
        "claimed_by": row.get("claimed_by"),
        "error": row.get("error"),
        "finished_at": row.get("finished_at"),
        "next_action": result.get("next_action", ""),
        "retryable": result.get("retryable"),
    }


def _next_run_at(job: DailyJob, moment: datetime) -> str:
    """下一次计划执行时间（本地墙钟，ISO8601）。"""
    candidate = datetime.combine(moment.date(), _job_time(job))
    if moment.tzinfo is not None:
        candidate = candidate.replace(tzinfo=moment.tzinfo)
    if candidate <= moment:
        candidate += timedelta(days=1)
    return candidate.isoformat(timespec="seconds")


_last_tick_error: dict[str, Any] | None = None


def _record_tick_error(exc: BaseException) -> dict[str, Any]:
    """记录调度循环级异常（数据库不可用等），供总览接口查询。"""
    global _last_tick_error
    policy = classify_error(exc)
    _last_tick_error = {
        "at": _local_iso(_now()),
        "error": f"{type(exc).__name__}: {exc}",
        "error_type": policy["error_type"],
        "retryable": policy["retryable"],
        "next_action": policy["next_action"],
    }
    return _last_tick_error


def schedule_overview(now: datetime | None = None) -> dict[str, Any]:
    """调度总览：配置 + 每个任务最近一次运行/错误/attempt/run_id + 下次执行时间。

    完全由 `scheduled_jobs` 驱动，不再读取 JSON 状态文件。
    """
    moment = now or _now()
    _ensure_legacy_imported()
    day = _scheduled_for(moment)
    due = {job.key for job in due_jobs(moment, _daily_state(moment))}
    leased = _leased_keys(day, moment)
    recoverable = _recoverable_rows(moment)
    recoverable_keys = {str(item["job_key"]) for item in recoverable}
    jobs_payload: list[dict[str, Any]] = []
    for job in JOBS:
        row = _latest_row(job.key, day)
        due_now = job.key in due and job.key not in leased
        jobs_payload.append(
            {
                "key": job.key,
                "label": job.label,
                "at": job.at,
                "checkpoint": job.checkpoint,
                "due_now": due_now,
                "running": job.key in leased,
                "next_run_at": _local_iso(moment)
                if due_now
                else _next_run_at(job, moment),
                "last": _legacy_last(row) if row else None,
                "last_run": row,
                "lease_expired": job.key in recoverable_keys,
            }
        )
    return {
        "enabled": settings.enable_scheduler,
        "tick_seconds": settings.scheduler_tick_seconds,
        "storage": "sqlite:scheduled_jobs",
        "recoverable": {"pending": len(recoverable), "items": recoverable},
        "last_tick_error": _last_tick_error,
        "jobs": jobs_payload,
    }


class Scheduler:
    """守护线程：每 tick 秒检查一次是否有到期任务。"""

    def __init__(
        self,
        interval: int | None = None,
        *,
        worker_id: str | None = None,
        lease_seconds: int = DEFAULT_LEASE_SECONDS,
    ) -> None:
        self.interval = max(5, int(interval or settings.scheduler_tick_seconds))
        self.worker_id = worker_id or f"process-{os.getpid()}"
        self.lease_seconds = max(1, int(lease_seconds))
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def tick(self, now: datetime | None = None) -> list[dict[str, Any]]:
        return run_due(
            now, worker_id=self.worker_id, lease_seconds=self.lease_seconds
        )

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        # 启动时回收上一进程崩溃遗留的过期租约，之后由本轮 tick 接管重试
        try:
            recovered = recover_expired()
        except sqlite3.Error:
            LOGGER.exception("启动时回收过期租约失败，调度线程仍会继续启动")
        else:
            if recovered:
                LOGGER.warning("启动时回收了 %d 个过期租约", len(recovered))
        self._stop.clear()
        self._thread = threading.Thread(target=self._loop, name="ops-scheduler", daemon=True)
        self._thread.start()

    def stop(self, timeout: float = 2.0) -> None:
        self._stop.set()
        if self._thread:
            self._thread.join(timeout)

    def _loop(self) -> None:
        while not self._stop.is_set():
            try:
                self.tick()
            except Exception as exc:  # noqa: BLE001 - 调度线程必须比单个任务活得久
                # P1-07：循环异常不能静默吞掉，要记录并可从总览接口查到
                _record_tick_error(exc)
                LOGGER.exception("调度循环执行失败")
            self._stop.wait(self.interval)
