"""行为治理：任务级节奏、受控随机性、异常熔断与可回放动作日志。

对应任务书 5.2 与 5.5。设计原则：
- 等待、滚动、停留可以随机，但都被夹在配置上下界内；
- 登录检查、内容核对、发布确认、结果核对、异常停止是**关键步骤**，不可随机跳过；
- 任何熔断信号出现后只允许「停止 + 记录 + 转人工」，不允许静默重试；
- 动作日志入库前统一脱敏，Cookie 与令牌不会落库。
"""
from __future__ import annotations

import hashlib
import json
import logging
import random
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any

from app.config import settings
from app.db import connect, json_dump, json_load, row_dict, utc_now
from app.services import run_context
from app.services.metrics import parse_timestamp

LOGGER = logging.getLogger(__name__)

BEHAVIOR_VERSION = "behavior-v1.0"

# 5.2.C：随机性只能落在这些维度上
RANDOMIZABLE = ("wait", "scroll", "dwell", "interval", "browse_path")
# 5.2.C：这些步骤必须每次执行，不接受随机跳过
CRITICAL_STEPS = (
    "check_login",
    "content_review",
    "publish_confirm",
    "result_check",
    "abort_on_anomaly",
)

# 5.2.D：熔断信号 → 任务最终状态
CIRCUIT_SIGNALS: dict[str, dict[str, str]] = {
    "captcha": {"status": "paused_verification", "label": "出现验证码或人机校验"},
    "login_expired": {"status": "paused_login", "label": "登录态失效"},
    "account_abnormal": {"status": "failed_terminal", "label": "账号异常提示"},
    "structure_changed": {"status": "paused_structure", "label": "页面结构明显改变"},
    "rate_limited": {"status": "failed_retryable", "label": "连续 403/429 等等价异常"},
    "empty_suspicious": {"status": "failed_terminal", "label": "结果为空且与历史明显不一致"},
    "publish_state_unknown": {"status": "paused_verification", "label": "发布按钮状态无法确认"},
    "browser_crashed": {"status": "failed_retryable", "label": "浏览器页面崩溃"},
    "session_conflict": {"status": "failed_terminal", "label": "Cookie 失效或 Profile 被占用"},
}

TASK_TYPES = ("collect", "observe", "publish", "gray_readonly")

# 各任务类型的默认预算（5.2.A：采集/观察/发布使用不同预算）
DEFAULT_BUDGETS: dict[str, dict[str, int]] = {
    "collect": {"daily_limit": 24, "cooldown_minutes": 30, "max_attempts": 2, "backoff_minutes": 45},
    "observe": {"daily_limit": 48, "cooldown_minutes": 15, "max_attempts": 2, "backoff_minutes": 30},
    "publish": {"daily_limit": 2, "cooldown_minutes": 240, "max_attempts": 1, "backoff_minutes": 0},
    "gray_readonly": {"daily_limit": 12, "cooldown_minutes": 20, "max_attempts": 1, "backoff_minutes": 60},
}

# 稳定性指标：任一指标越过阈值即判定为恶化（5.3 / 5.5.11）
STABILITY_RULES = {
    "max_duplicate_publish": 0,
    "max_unknown_result_rate": 0.20,
    "max_login_failure_rate": 0.20,
    "max_anomaly_page_rate": 0.30,
    "max_interrupt_rate": 0.40,
    "max_human_takeover_rate": 0.50,
    "min_tasks_for_conclusion": 5,
    "observation_days": 1,
}

_SENSITIVE_KEYS = re.compile(
    r"(?i)^(web_?session|websession|a1|gid|xsec[-_]?appid|xsectoken|xsec[-_]?t|"
    r"access[-_]?token|refresh[-_]?token|authorization|bearer|cookie|"
    r"session[-_]?id|token|password|secret|signature)$"
)
_TOKENISH = re.compile(r"^[A-Za-z0-9\-_.%+=]{16,}$")
_LONG_HEX = re.compile(r"\b[0-9a-fA-F]{24,}\b")
_LONG_B64 = re.compile(r"\b[A-Za-z0-9+/]{32,}={0,2}\b")
_BEARER = re.compile(r"(?i)\bbearer\s+[A-Za-z0-9\-_.%+/]{8,}")
_KEY_VALUE = re.compile(r"([A-Za-z0-9_\-]+)\s*[=:]\s*[\"']?([^\s;,&\"']+)")
_COOKIE_HEAD = re.compile(r"(?i)\b(cookie|authorization|set-cookie)\s*[:=]\s*\S+")


def redact(text: str) -> str:
    """把 Cookie、令牌、会话号替换为占位符，其余内容保持原样。"""
    if not text:
        return ""
    result = str(text)
    result = _BEARER.sub("Bearer ***", result)
    result = _COOKIE_HEAD.sub(lambda m: f"{m.group(1)}=***", result)
    result = _LONG_HEX.sub("***", result)
    result = _LONG_B64.sub("***", result)

    def _pair(match: re.Match[str]) -> str:
        key, value = match.group(1), match.group(2)
        # URL 的协议头不能当作令牌处理，否则日志里会丢失跳转地址
        if value.startswith("//"):
            return match.group(0)
        if _SENSITIVE_KEYS.match(key) or _TOKENISH.match(value):
            return f"{key}=***"
        return match.group(0)

    return _KEY_VALUE.sub(_pair, result)


@dataclass(frozen=True)
class BehaviorProfile:
    """有限可配置的等待与滚动策略（5.5.9）。"""

    min_wait_ms: int = 600
    max_wait_ms: int = 2200
    min_dwell_ms: int = 800
    max_dwell_ms: int = 3500
    min_interval_ms: int = 400
    max_interval_ms: int = 1500
    max_scroll_rounds: int = 4
    scroll_step_px: int = 600
    scale: float = 1.0

    def clamp(self) -> "BehaviorProfile":
        def between(value: int, low: int, high: int) -> int:
            return max(low, min(high, int(value)))

        low_wait = between(self.min_wait_ms, 50, 10_000)
        high_wait = between(self.max_wait_ms, low_wait, 20_000)
        low_dwell = between(self.min_dwell_ms, 50, 20_000)
        high_dwell = between(self.max_dwell_ms, low_dwell, 30_000)
        low_interval = between(self.min_interval_ms, 50, 10_000)
        high_interval = between(self.max_interval_ms, low_interval, 15_000)
        return BehaviorProfile(
            min_wait_ms=low_wait,
            max_wait_ms=high_wait,
            min_dwell_ms=low_dwell,
            max_dwell_ms=high_dwell,
            min_interval_ms=low_interval,
            max_interval_ms=high_interval,
            max_scroll_rounds=between(self.max_scroll_rounds, 1, 20),
            scroll_step_px=between(self.scroll_step_px, 100, 3000),
            scale=max(0.05, min(1.0, float(self.scale))),
        )

    def _pick(self, low: int, high: int) -> int:
        value = random.randint(low, high) if high > low else low
        return max(1, int(round(value * self.scale)))

    def wait_ms(self) -> int:
        return self._pick(self.min_wait_ms, self.max_wait_ms)

    def dwell_ms(self) -> int:
        return self._pick(self.min_dwell_ms, self.max_dwell_ms)

    def interval_ms(self) -> int:
        return self._pick(self.min_interval_ms, self.max_interval_ms)

    def scroll_rounds(self) -> int:
        return max(1, min(self.max_scroll_rounds, random.randint(1, self.max_scroll_rounds)))

    def scroll_px(self) -> int:
        return max(100, int(self.scroll_step_px * random.uniform(0.6, 1.4)))

    def as_dict(self) -> dict[str, Any]:
        return {
            "version": BEHAVIOR_VERSION,
            "min_wait_ms": self.min_wait_ms,
            "max_wait_ms": self.max_wait_ms,
            "min_dwell_ms": self.min_dwell_ms,
            "max_dwell_ms": self.max_dwell_ms,
            "min_interval_ms": self.min_interval_ms,
            "max_interval_ms": self.max_interval_ms,
            "max_scroll_rounds": self.max_scroll_rounds,
            "scroll_step_px": self.scroll_step_px,
            "scale": self.scale,
            "randomizable": list(RANDOMIZABLE),
            "critical_steps": list(CRITICAL_STEPS),
        }


def behavior_profile(scale: float | None = None) -> BehaviorProfile:
    """沙盒模式按比例压缩等待，真实模式保持人类化区间。"""
    effective = settings.playwright_action_scale if scale is None else scale
    if settings.sandbox_publish:
        effective = min(effective, 0.05)
    return BehaviorProfile(scale=effective).clamp()


def action_scale_for(mode: str = "") -> float:
    """灰度模式可以进一步降低动作幅度（只读灰度更保守）。"""
    base = behavior_profile()
    if mode == "readonly":
        return base.scale * 1.0
    return base.scale


# --- 5.5.7 脱敏 -----------------------------------------------------------


def _redact_obj(value: Any) -> Any:
    if isinstance(value, str):
        return redact(value)
    if isinstance(value, dict):
        return {str(key): _redact_obj(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_redact_obj(item) for item in value]
    return value


# --- 5.5.1 动作日志 -------------------------------------------------------


def log_action(
    task_id: str,
    task_type: str,
    stage: str,
    action: str,
    *,
    account_id: str = "",
    target: str = "",
    ok: bool = True,
    elapsed_ms: int | None = None,
    detail: dict[str, Any] | None = None,
    run_id: str = "",
    correlation_id: str = "",
) -> dict[str, Any]:
    """写一条动作日志；``run_id`` / ``correlation_id`` 会一并落库（V2-5-02）。

    两个 ID 的取值顺序：显式参数 → 当前 ``run_context`` → 任务 ID（``task_id``）。
    采集、发布会话的 task_id 本身就是 run_id，所以默认值也能保证每条动作都能
    回溯到具体任务，不会出现「只写内存/只写空串」的情况。
    """
    ctx = run_context.current()
    resolved_run_id = str(run_id or ctx.run_id or task_id)
    resolved_correlation_id = str(correlation_id or ctx.correlation_id)
    payload = _redact_obj(detail or {})
    record = {
        "task_id": str(task_id),
        "task_type": task_type,
        "account_id": account_id,
        "stage": stage,
        "action": action,
        "target": redact(target)[:300],
        "ok": 1 if ok else 0,
        "elapsed_ms": elapsed_ms,
        "detail_json": json_dump(payload),
        "created_at": utc_now(),
        "run_id": resolved_run_id,
        "correlation_id": resolved_correlation_id,
    }
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO action_logs
            (task_id, task_type, account_id, stage, action, target, ok,
             elapsed_ms, detail_json, created_at, run_id, correlation_id)
            VALUES (:task_id, :task_type, :account_id, :stage, :action, :target,
                    :ok, :elapsed_ms, :detail_json, :created_at, :run_id,
                    :correlation_id)
            """,
            record,
        )
    log = LOGGER.warning if not ok else LOGGER.info
    log(
        "动作日志 task_type=%s stage=%s action=%s ok=%s",
        task_type,
        stage,
        action,
        ok,
        extra={
            "task_id": str(task_id),
            "run_id": resolved_run_id,
            "correlation_id": resolved_correlation_id,
        },
    )
    return {**record, "detail": payload}


def import_action_file(task_id: str, task_type: str, path, *, account_id: str = "") -> int:
    """把工作进程写的 actions.jsonl 增量导入数据库（可重复调用）。"""
    from pathlib import Path

    jsonl = Path(path)
    if not jsonl.exists():
        return 0
    counter = jsonl.with_suffix(".imported")
    already = 0
    if counter.exists():
        try:
            already = int(counter.read_text(encoding="utf-8").strip() or 0)
        except ValueError:
            already = 0
    lines = [
        line for line in jsonl.read_text(encoding="utf-8").splitlines() if line.strip()
    ]
    imported = 0
    for line in lines[already:]:
        try:
            item = json.loads(line)
        except json.JSONDecodeError:
            continue
        log_action(
            task_id,
            task_type,
            item.get("stage", ""),
            item.get("action", ""),
            account_id=account_id or item.get("account_id", ""),
            target=item.get("target", ""),
            ok=bool(item.get("ok", True)),
            elapsed_ms=item.get("elapsed_ms"),
            detail=item.get("detail") if isinstance(item.get("detail"), dict) else {},
            # 工作进程写在 actions.jsonl 里的链路 ID 原样带回，缺失时由 log_action 补默认值
            run_id=str(item.get("run_id") or ""),
            correlation_id=str(item.get("correlation_id") or ""),
        )
        imported += 1
    counter.write_text(str(len(lines)), encoding="utf-8")
    return imported


def list_actions(task_id: str = "", limit: int = 200, *, run_id: str = "") -> list[dict[str, Any]]:
    """按任务或 run_id 查动作日志；发布会话 / 采集任务都能用 run_id 直接定位。"""
    sql = "SELECT * FROM action_logs"
    clauses: list[str] = []
    params: list[Any] = []
    if task_id:
        clauses.append("task_id = ?")
        params.append(task_id)
    if run_id:
        clauses.append("run_id = ?")
        params.append(str(run_id))
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    sql += " ORDER BY id LIMIT ?"
    params.append(max(1, limit))
    with connect() as conn:
        rows = conn.execute(sql, tuple(params)).fetchall()
    result = []
    for row in rows:
        item = row_dict(row)
        item["detail"] = json_load(item["detail_json"], {})
        item["ok"] = bool(item["ok"])
        result.append(item)
    return result


def task_action_summary(task_id: str) -> dict[str, Any]:
    items = list_actions(task_id=task_id, limit=1000)
    if not items:
        return {
            "task_id": task_id,
            "action_count": 0,
            "avg_interval_ms": None,
            "failed_actions": 0,
            "stages": [],
            "final_stage": "",
        }
    with connect() as conn:
        events = [
            row_dict(row)
            for row in conn.execute(
                "SELECT stage, action, ok, created_at FROM action_logs"
                " WHERE task_id = ? ORDER BY id",
                (task_id,),
            ).fetchall()
        ]
    times = [parse_timestamp(item["created_at"]) for item in events]
    gaps = [
        (times[idx] - times[idx - 1]).total_seconds() * 1000
        for idx in range(1, len(times))
    ]
    return {
        "task_id": task_id,
        "action_count": len(items),
        "avg_interval_ms": round(sum(gaps) / len(gaps)) if gaps else None,
        "failed_actions": len([item for item in items if not item["ok"]]),
        "stages": [item["stage"] for item in items],
        "final_stage": items[-1]["stage"],
    }


# --- 5.2.A 任务锁 / 预算 / 退避 ------------------------------------------


class TaskBlocked(RuntimeError):
    """任务因预算、锁或冷却被拒绝启动。"""


def lock_key(task_type: str, account_id: str) -> str:
    return f"{task_type}:{account_id or 'global'}"


def acquire_task_lock(
    task_type: str, account_id: str, task_id: str, ttl_minutes: int = 30
) -> dict[str, Any]:
    """同一账号同一时间只允许一个主任务；过期锁可被接管。"""
    key = lock_key(task_type, account_id)
    now = datetime.now(timezone.utc)
    expires = (now + timedelta(minutes=ttl_minutes)).isoformat()
    with connect() as conn:
        conn.execute(
            "DELETE FROM task_locks WHERE expires_at <= ?", (now.isoformat(),)
        )
        existing = conn.execute(
            "SELECT * FROM task_locks WHERE lock_key = ?", (key,)
        ).fetchone()
        if existing and existing["task_id"] != str(task_id):
            raise TaskBlocked(
                f"该账号已有 {task_type} 任务在运行（{existing['task_id']}），不允许并发"
            )
        conn.execute(
            """
            INSERT INTO task_locks
            (lock_key, task_id, task_type, account_id, acquired_at, expires_at)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(lock_key) DO UPDATE SET
                task_id = excluded.task_id,
                acquired_at = excluded.acquired_at,
                expires_at = excluded.expires_at
            """,
            (key, str(task_id), task_type, account_id, now.isoformat(), expires),
        )
    return {"lock_key": key, "task_id": str(task_id), "expires_at": expires}


def release_task_lock(task_type: str, account_id: str, task_id: str) -> bool:
    key = lock_key(task_type, account_id)
    with connect() as conn:
        cursor = conn.execute(
            "DELETE FROM task_locks WHERE lock_key = ? AND task_id = ?",
            (key, str(task_id)),
        )
    return cursor.rowcount > 0


def budget_for(task_type: str) -> dict[str, int]:
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM behavior_budgets WHERE task_type = ?", (task_type,)
        ).fetchone()
    if row:
        return {
            "daily_limit": row["daily_limit"],
            "cooldown_minutes": row["cooldown_minutes"],
            "max_attempts": row["max_attempts"],
            "backoff_minutes": row["backoff_minutes"],
        }
    return dict(DEFAULT_BUDGETS.get(task_type, DEFAULT_BUDGETS["collect"]))


def set_budget(
    task_type: str,
    *,
    daily_limit: int,
    cooldown_minutes: int,
    max_attempts: int = 2,
    backoff_minutes: int = 30,
) -> dict[str, Any]:
    if task_type not in TASK_TYPES:
        raise ValueError(f"不支持的任务类型：{task_type}")
    if daily_limit < 0 or cooldown_minutes < 0 or max_attempts < 1:
        raise ValueError("预算参数不合法")
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO behavior_budgets
            (task_type, daily_limit, cooldown_minutes, max_attempts,
             backoff_minutes, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(task_type) DO UPDATE SET
                daily_limit = excluded.daily_limit,
                cooldown_minutes = excluded.cooldown_minutes,
                max_attempts = excluded.max_attempts,
                backoff_minutes = excluded.backoff_minutes,
                updated_at = excluded.updated_at
            """,
            (
                task_type,
                daily_limit,
                cooldown_minutes,
                max_attempts,
                backoff_minutes,
                utc_now(),
            ),
        )
    return {"task_type": task_type, **budget_for(task_type)}


def _task_rows(task_type: str, since_iso: str) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM action_logs WHERE task_type = ? AND created_at >= ?"
            " ORDER BY id DESC",
            (task_type, since_iso),
        ).fetchall()
    return [row_dict(row) for row in rows]


def daily_budget_status(
    task_type: str, account_id: str = "", *, enforce_cooldown: bool = True
) -> dict[str, Any]:
    """当天预算与冷却状态；只读。

    `enforce_cooldown=False` 用于采集/观察：这类任务的节奏由账号自身的刷新策略
    （`due_targets`）决定，再叠一层全局冷却会误伤多账号串行刷新。
    """
    budget = budget_for(task_type)
    now = datetime.now(timezone.utc)
    day_start = now.replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
    sql = """
        SELECT DISTINCT task_id, MIN(created_at) AS started_at
        FROM action_logs
        WHERE task_type = ? AND created_at >= ?
    """
    params: list[Any] = [task_type, day_start]
    if account_id:
        sql += " AND account_id = ?"
        params.append(account_id)
    sql += " GROUP BY task_id ORDER BY started_at"
    with connect() as conn:
        rows = [row_dict(row) for row in conn.execute(sql, tuple(params)).fetchall()]
    tasks_today = len(rows)
    last_started = rows[-1]["started_at"] if rows else None
    minutes_since_last = None
    if last_started:
        minutes_since_last = round(
            (now - parse_timestamp(last_started)).total_seconds() / 60, 1
        )
    allowed = True
    reason = "预算允许"
    if tasks_today >= budget["daily_limit"]:
        allowed = False
        reason = f"今日已运行 {tasks_today}/{budget['daily_limit']} 个 {task_type} 任务"
    elif (
        enforce_cooldown
        and minutes_since_last is not None
        and minutes_since_last < budget["cooldown_minutes"]
    ):
        allowed = False
        reason = (
            f"距上一次 {task_type} 任务仅 {minutes_since_last} 分钟，"
            f"冷却要求 {budget['cooldown_minutes']} 分钟"
        )
    return {
        "task_type": task_type,
        "account_id": account_id,
        "budget": budget,
        "tasks_today": tasks_today,
        "minutes_since_last": minutes_since_last,
        "cooldown_enforced": enforce_cooldown,
        "allowed": allowed,
        "reason": reason,
    }


def backoff_status(task_type: str, task_id: str) -> dict[str, Any]:
    """失败后的退避：不立即连续重试（5.2.A）。"""
    budget = budget_for(task_type)
    with connect() as conn:
        failures = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM action_logs WHERE task_id = ? AND ok = 0"
                " ORDER BY id DESC",
                (str(task_id),),
            ).fetchall()
        ]
    if not failures:
        return {
            "attempts": 0,
            "max_attempts": budget["max_attempts"],
            "exhausted": False,
            "retry_after_minutes": 0,
            "reason": "无失败动作",
        }
    last = parse_timestamp(failures[0]["created_at"])
    retry_after = budget["backoff_minutes"] * max(1, len(failures))
    deadline = last + timedelta(minutes=retry_after)
    now = datetime.now(timezone.utc)
    return {
        "attempts": len(failures),
        "max_attempts": budget["max_attempts"],
        "exhausted": len(failures) >= budget["max_attempts"],
        "retry_after_minutes": retry_after,
        "retry_at": deadline.isoformat(),
        "can_retry_now": now >= deadline,
        "reason": (
            f"已失败 {len(failures)} 次，达到上限 {budget['max_attempts']}，转人工处理"
            if len(failures) >= budget["max_attempts"]
            else f"失败后退避 {retry_after} 分钟"
        ),
    }


# --- 5.2.D 异常熔断 -------------------------------------------------------


def circuit_decision(signals: list[str]) -> dict[str, Any]:
    """把页面观察到的信号翻译成「停止并转人工」的判定。"""
    known = [item for item in signals if item in CIRCUIT_SIGNALS]
    unknown = [item for item in signals if item not in CIRCUIT_SIGNALS]
    if not known:
        return {
            "tripped": False,
            "status": "",
            "signals": unknown,
            "labels": [],
            "action": "continue",
        }
    status = CIRCUIT_SIGNALS[known[0]]["status"]
    return {
        "tripped": True,
        "status": status,
        "signals": known + unknown,
        "labels": [CIRCUIT_SIGNALS[item]["label"] for item in known],
        "action": "stop_and_hand_over",
        "allow_auto_retry": False,
    }


def log_anomaly(
    task_id: str, task_type: str, signals: list[str], *, account_id: str = "", stage: str = ""
) -> dict[str, Any]:
    decision = circuit_decision(signals)
    log_action(
        task_id,
        task_type,
        stage or "anomaly",
        "circuit_breaker",
        account_id=account_id,
        target=",".join(signals),
        ok=not decision["tripped"],
        detail=decision,
    )
    return decision


# --- 5.5.11 稳定性指标与扩频判定 -----------------------------------------


def stability_report(
    days: int = 1, *, now: datetime | None = None
) -> dict[str, Any]:
    """汇总 5.3 的观测指标；分母全部是已知任务数。"""
    moment = now or datetime.now(timezone.utc)
    start = (moment - timedelta(days=max(1, days))).isoformat()
    with connect() as conn:
        sessions = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM publish_sessions WHERE created_at >= ?", (start,)
            ).fetchall()
        ]
        actions = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM action_logs WHERE created_at >= ?", (start,)
            ).fetchall()
        ]
        failures = [
            row_dict(row)
            for row in conn.execute(
                "SELECT * FROM collection_failures WHERE occurred_at >= ?", (start,)
            ).fetchall()
        ]
    task_ids = {item["task_id"] for item in actions}
    action_count = len(actions)
    failed_actions = len([item for item in actions if not item["ok"]])
    with connect() as conn:
        ordered = [
            row_dict(row)
            for row in conn.execute(
                "SELECT task_id, created_at FROM action_logs WHERE created_at >= ?"
                " ORDER BY id",
                (start,),
            ).fetchall()
        ]
    per_task: dict[str, list[datetime]] = {}
    for item in ordered:
        per_task.setdefault(item["task_id"], []).append(parse_timestamp(item["created_at"]))
    intervals: list[float] = []
    for times in per_task.values():
        intervals.extend(
            (times[idx] - times[idx - 1]).total_seconds() * 1000
            for idx in range(1, len(times))
        )
    total_tasks = len(task_ids)
    published = [item for item in sessions if item["status"] == "published"]
    unknown = [item for item in sessions if item["status"] == "result_unknown"]
    login_failed = [item for item in sessions if item["status"] == "needs_login"]
    anomaly = [
        item
        for item in actions
        if item["action"] == "circuit_breaker" and not item["ok"]
    ]
    interrupted = [
        item
        for item in sessions
        if item["status"] in {"cancelled", "failed", "result_unknown", "needs_login"}
    ]
    hashes: dict[str, int] = {}
    for item in sessions:
        key = item.get("content_hash") or ""
        if key:
            hashes[key] = hashes.get(key, 0) + 1
    duplicates = sum(count - 1 for count in hashes.values() if count > 1)
    resolved = [item for item in unknown if item.get("resolved_at")]
    recoveries = [item for item in failures if item.get("resolved_at")]

    def ratio(part: int, whole: int) -> float | None:
        return round(part / whole, 4) if whole else None

    metrics = {
        "window_days": days,
        "window_start": start,
        "window_end": moment.isoformat(),
        "tasks": total_tasks,
        "actions": action_count,
        "actions_per_task": ratio(action_count, total_tasks),
        "avg_action_interval_ms": (
            round(sum(intervals) / len(intervals)) if intervals else None
        ),
        "failed_action_rate": ratio(failed_actions, action_count),
        "sessions": len(sessions),
        "duplicate_publish_count": duplicates,
        "unknown_result_rate": ratio(len(unknown), len(sessions)),
        "publish_success_rate": ratio(len(published), len(sessions)),
        "login_failure_rate": ratio(len(login_failed), len(sessions)),
        "anomaly_events": len(anomaly),
        "anomaly_page_rate": ratio(len(anomaly), max(1, total_tasks)),
        "interrupt_rate": ratio(len(interrupted), len(sessions)),
        "human_takeover_rate": ratio(len(resolved), len(unknown)),
        "recovery_rate": ratio(len(recoveries), len(failures)),
        "failure_stages": _failure_stage_distribution(actions),
        "denominator_note": "所有比率的分母都是已知任务/会话/动作数，不使用估算值",
    }
    checks: list[dict[str, Any]] = []
    reasons: list[str] = []

    def add(name: str, value, limit, *, max_required: bool) -> None:
        if value is None:
            checks.append(
                {"name": name, "value": None, "limit": limit, "status": "no_data"}
            )
            return
        bad = value > limit if max_required else value < limit
        checks.append(
            {
                "name": name,
                "value": value,
                "limit": limit,
                "status": "degraded" if bad else "ok",
            }
        )
        if bad:
            reasons.append(f"{name}={value} 越界（阈值 {limit}）")

    add("duplicate_publish_count", duplicates, STABILITY_RULES["max_duplicate_publish"], max_required=True)
    if len(sessions) >= STABILITY_RULES["min_tasks_for_conclusion"]:
        add("unknown_result_rate", metrics["unknown_result_rate"], STABILITY_RULES["max_unknown_result_rate"], max_required=True)
        add("login_failure_rate", metrics["login_failure_rate"], STABILITY_RULES["max_login_failure_rate"], max_required=True)
        add("interrupt_rate", metrics["interrupt_rate"], STABILITY_RULES["max_interrupt_rate"], max_required=True)
        add("human_takeover_rate", metrics["human_takeover_rate"], STABILITY_RULES["max_human_takeover_rate"], max_required=True)
        add("anomaly_page_rate", metrics["anomaly_page_rate"], STABILITY_RULES["max_anomaly_page_rate"], max_required=True)
    else:
        checks.append(
            {
                "name": "sample_size",
                "value": len(sessions),
                "limit": STABILITY_RULES["min_tasks_for_conclusion"],
                "status": "no_data",
            }
        )
    degraded = [item for item in checks if item["status"] == "degraded"]
    if degraded:
        status = "degraded"
    elif total_tasks == 0:
        status = "no_data"
    elif len(sessions) < STABILITY_RULES["min_tasks_for_conclusion"]:
        status = "insufficient"
    else:
        status = "stable"
    return {
        "behavior_version": BEHAVIOR_VERSION,
        "status": status,
        "metrics": metrics,
        "checks": checks,
        "reasons": reasons,
        "rules": dict(STABILITY_RULES),
    }


def _failure_stage_distribution(actions: list[dict[str, Any]]) -> dict[str, int]:
    distribution: dict[str, int] = {}
    for item in actions:
        if item["ok"]:
            continue
        distribution[item["stage"] or "unknown"] = (
            distribution.get(item["stage"] or "unknown", 0) + 1
        )
    return distribution


def record_stability_snapshot(days: int = 1) -> dict[str, Any]:
    report = stability_report(days=days)
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO stability_snapshots
            (window_start, window_end, metrics_json, status, reasons_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                report["metrics"]["window_start"],
                report["metrics"]["window_end"],
                json_dump(report["metrics"]),
                report["status"],
                json_dump(report["reasons"]),
                utc_now(),
            ),
        )
        snapshot_id = cursor.lastrowid
    return {**report, "snapshot_id": snapshot_id}


def list_stability_snapshots(limit: int = 20) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM stability_snapshots ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    result = []
    for row in rows:
        item = row_dict(row)
        item["metrics"] = json_load(item["metrics_json"], {})
        item["reasons"] = json_load(item["reasons_json"], [])
        result.append(item)
    return result


def frequency_expansion_allowed(now: datetime | None = None) -> dict[str, Any]:
    """5.5.11：连续一个观察周期不恶化，才允许扩大频率。

    判定需要「观察周期内的稳定性快照」：至少 2 条快照，且全部为 stable，
    并且最后一条快照距现在不超过一个观察周期。
    `insufficient`/`no_data` 表示样本不足、尚无结论：不能扩频，但也不等于恶化。
    """
    moment = now or datetime.now(timezone.utc)
    snapshots = list_stability_snapshots(limit=20)
    window = timedelta(days=STABILITY_RULES["observation_days"])
    recent = [
        item
        for item in snapshots
        if moment - parse_timestamp(item["created_at"]) <= window * 2
    ]
    if len(recent) < 2:
        return {
            "allowed": False,
            "reason": (
                "稳定性观察周期未完成：至少需要同一观察周期内 2 次快照，"
                f"当前 {len(recent)} 次"
            ),
            "snapshots": len(recent),
            "status": "insufficient",
        }
    degraded = [item for item in recent if item["status"] == "degraded"]
    if degraded:
        return {
            "allowed": False,
            "reason": f"最近一个观察周期存在 {len(degraded)} 次恶化快照，先修复再扩频",
            "snapshots": len(recent),
            "status": "degraded",
            "degraded_reasons": degraded[0]["reasons"],
        }
    inconclusive = [item for item in recent if item["status"] != "stable"]
    if inconclusive:
        return {
            "allowed": False,
            "reason": (
                f"最近一个观察周期有 {len(inconclusive)} 次快照样本不足，"
                "尚未形成稳定结论，暂不扩频"
            ),
            "snapshots": len(recent),
            "status": "insufficient",
        }
    return {
        "allowed": True,
        "reason": "连续观察周期内稳定性未恶化",
        "snapshots": len(recent),
        "status": "stable",
    }


def behavior_overview() -> dict[str, Any]:
    profile = behavior_profile()
    return {
        "behavior_version": BEHAVIOR_VERSION,
        "profile": profile.as_dict(),
        "sandbox": settings.sandbox_publish,
        "budgets": {name: budget_for(name) for name in TASK_TYPES},
        "stability": stability_report(days=STABILITY_RULES["observation_days"]),
        "frequency_expansion": frequency_expansion_allowed(),
        "circuit_signals": {
            key: value["label"] for key, value in CIRCUIT_SIGNALS.items()
        },
    }
