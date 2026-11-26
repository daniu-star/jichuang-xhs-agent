"""behavior 行为/预算/稳定性 拆分模块（R14 纯搬移）：core.py，自 app/services/behavior.py:25-380 原样搬移。"""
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
