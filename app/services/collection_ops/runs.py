"""collection 采集运行/快照 拆分模块（R14 纯搬移）：runs.py，自 app/services/collection.py:33-439 原样搬移。"""
from __future__ import annotations

import hashlib
import logging
import re
import uuid
from typing import Any

from app.db import connect, json_dump, json_load, row_dict, utc_now
from app.services import run_context
from app.services.metrics import (
    COUNT_FIELDS,
    FIELD_MISSING,
    FIELD_PRESENT,
    bucket_start,
    count_or_none,
    coverage_ratio,
    field_status,
    normalize_timestamp,
    snapshot_delta,
)
from app.services.normalize import (
    make_excerpt,
    structure_signature,
    tag_signature,
    text_sha256,
)

LOGGER = logging.getLogger(__name__)

RUN_QUEUED = "queued"
RUN_RUNNING = "running"
RUN_PARTIAL = "partial_success"
RUN_COMPLETED = "completed"
# 采集流程正常跑完、但一条结果也没取回：不是 completed，也不是失败。
# 单独立状态，避免「0 条」被当成「采集成功」展示。
RUN_EMPTY = "empty"
RUN_CANCELLED = "cancelled"

RUN_PAUSED_LOGIN = "paused_login"
RUN_PAUSED_VERIFICATION = "paused_verification"
RUN_PAUSED_STRUCTURE = "paused_structure_change"
RUN_FAILED_RETRYABLE = "failed_retryable"
RUN_FAILED_TERMINAL = "failed_terminal"

RUN_TERMINAL = {
    RUN_COMPLETED,
    RUN_EMPTY,
    RUN_PARTIAL,
    RUN_CANCELLED,
    RUN_FAILED_TERMINAL,
}

STAGES: tuple[str, ...] = (
    "open",
    "authenticate",
    "fetch_list",
    "fetch_detail",
    "normalize",
    "snapshot",
    "persist",
)

# 阶段 7.6「重试约束」：状态、是否自动重试与下一步动作。
ERROR_POLICY: dict[str, dict[str, Any]] = {
    "network_transient": {
        "status": RUN_FAILED_RETRYABLE,
        "retryable": True,
        "next_action": "按任务预算做一次有限重试，仍失败则停止",
    },
    "browser_crashed": {
        "status": RUN_FAILED_RETRYABLE,
        "retryable": True,
        "next_action": "有限恢复浏览器；恢复失败则停止",
    },
    "login_expired": {
        "status": RUN_PAUSED_LOGIN,
        "retryable": False,
        "next_action": "暂停任务并等待人工重新登录",
    },
    "captcha": {
        "status": RUN_PAUSED_VERIFICATION,
        "retryable": False,
        "next_action": "停止当前任务，人工处理验证",
    },
    "rate_limited": {
        "status": RUN_PAUSED_VERIFICATION,
        "retryable": False,
        "next_action": "进入冷却，降低频率后由人工恢复",
    },
    "structure_changed": {
        "status": RUN_PAUSED_STRUCTURE,
        "retryable": False,
        "next_action": "保存现场并等待适配页面结构",
    },
    "empty_result": {
        "status": RUN_PARTIAL,
        "retryable": False,
        "next_action": "结果与历史明显不一致，保留已成功结果并人工核对",
    },
    "field_missing": {
        "status": RUN_PARTIAL,
        "retryable": False,
        "next_action": "标记缺失并降低置信度，不对同一动作重试",
    },
    # V2-2-01：连接器必须把失败归入六类之一。下面三个是新增的规范名称，
    # 与历史名称（network_transient / login_expired）共用同一套策略，
    # 历史记录里的原值不会被改写，别名只用于分类和查询。
    "network": {
        "status": RUN_FAILED_RETRYABLE,
        "retryable": True,
        "next_action": "按任务预算做一次有限重试，仍失败则停止",
    },
    "login_required": {
        "status": RUN_PAUSED_LOGIN,
        "retryable": False,
        "next_action": "暂停任务并等待人工重新登录",
    },
    "unknown": {
        "status": RUN_FAILED_TERMINAL,
        "retryable": False,
        "next_action": "未知错误类型，停止并人工排查",
    },
}

# 任务书 V2-2-01 规定的六类失败；空结果单独成类，不计入失败重试。
FAILURE_CLASSES: tuple[str, ...] = (
    "network",
    "login_required",
    "captcha",
    "structure_changed",
    "empty_result",
    "unknown",
)

# 这三类一旦出现就必须立即停止当前账号的后续请求，不允许重试。
FATAL_FAILURE_CLASSES: tuple[str, ...] = (
    "login_required",
    "captcha",
    "structure_changed",
)

# 历史 error_type → 规范类别。保留历史名称是为了不回写、不丢失既有失败记录。
FAILURE_ALIASES: dict[str, str] = {
    "network_transient": "network",
    "browser_crashed": "network",
    "login_expired": "login_required",
    "rate_limited": "captcha",
}

_CAPTCHA_TOKENS: tuple[str, ...] = (
    "captcha",
    "验证码",
    "要求完成验证",
    "请完成验证",
    "安全验证",
    "人机验证",
    "拖动滑块",
    "滑块验证",
    "verify code",
    "verify_code",
)

# 平台风控业务码：只认 code/status_code/error_code 字段或「风控/拦截 + 数字」组合，
# 避免把笔记 ID 里恰好的 461/471 当风控。
_RISK_CODE_RE = re.compile(
    r'(?i)"?(?:code|status_code|error_code)"?\s*[:=]\s*(461|471|300011)\b'
)
_RISK_BARE_RE = re.compile(r"(?:风控|风险|拦截|限制)[^\n]{0,24}\b(461|471|300011)\b")
_LOGIN_TOKENS: tuple[str, ...] = (
    "login",
    "cookie",
    "unauthorized",
    "forbidden",
    "30001",
    "300012",
    "登录",
    "未登录",
    "web_session",
    "登录状态",
)
_STRUCTURE_TOKENS: tuple[str, ...] = (
    "structure",
    "keyerror",
    "jsondecode",
    "页面结构",
    "结构可能已变化",
    "字段缺失",
    "键缺失",
    "unexpected payload",
    "missing key",
    "响应结构",
)
_NETWORK_TOKENS: tuple[str, ...] = (
    "timeout",
    "timed out",
    "failed to perform",
    "connection",
    "resolve",
    "dns",
    "proxy",
    "ssl",
    "network",
    "bootstrap",
    "eof",
    "reset by peer",
    "网络",
    "超时",
    "连接",
)


def failure_class(error_type: str) -> str:
    """把 error_type 归一化为六类之一；未知名称按 unknown 处理。"""
    name = str(error_type or "").strip().lower()
    if name in FAILURE_CLASSES:
        return name
    return FAILURE_ALIASES.get(name, "unknown")


def classify_failure(message: str | Exception) -> str:
    """把原始错误文本归入六类之一。

    顺序遵循「越具体越先匹配」：验证码 → 登录 → 结构 → 网络 → 未知。
    验证码必须优先于登录，因为部分上游把验证码也写成 300012。
    """
    raw = str(message or "")
    lower = raw.lower()
    if _RISK_CODE_RE.search(raw) or _RISK_BARE_RE.search(raw):
        return "captcha"
    if any(token in lower for token in _CAPTCHA_TOKENS):
        return "captcha"
    if any(token in lower or token in raw for token in _LOGIN_TOKENS):
        return "login_required"
    if any(token in lower or token in raw for token in _STRUCTURE_TOKENS):
        return "structure_changed"
    if any(token in lower or token in raw for token in _NETWORK_TOKENS):
        return "network"
    return "unknown"


def failure_policy(error_type: str) -> dict[str, Any]:
    """返回失败类别的处理策略，同时带上规范类别与原始名称。"""
    name = str(error_type or "").strip()
    category = failure_class(name)
    policy = ERROR_POLICY.get(name) or ERROR_POLICY.get(category)
    if policy is None:
        policy = {
            "status": RUN_FAILED_TERMINAL,
            "retryable": False,
            "next_action": "未知错误类型，停止并人工排查",
        }
    return {**policy, "error_type": name or "unknown", "category": category}


def should_stop(error_type: str) -> bool:
    """登录失效、验证码、结构变化都必须立即停止，不允许继续请求。"""
    return failure_class(error_type) in FATAL_FAILURE_CLASSES


def _idempotency_key(
    task_type: str,
    target_kind: str,
    target_value: str,
    config: dict[str, Any],
    window_minutes: int,
) -> str:
    payload = json_dump(
        {
            "task_type": task_type,
            "target_kind": target_kind,
            "target_value": target_value,
            "config": config,
            "window_minutes": window_minutes,
        }
    )
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:32]
    return f"{bucket_start(utc_now(), window_minutes)}#{digest}"


def create_run(
    *,
    task_type: str,
    target_kind: str,
    target_value: str = "",
    config: dict[str, Any] | None = None,
    requested_limit: int | None = None,
    window_minutes: int = 1440,
) -> dict[str, Any]:
    """创建采集任务；同一窗口内相同配置重复创建会复用已有任务。

    V2-5-02：创建时就把当前请求的 ``correlation_id`` 写进任务行，
    这样即使调用方忘记再调 ``set_run_correlation``，链路也不会断。
    """
    config = config or {}
    correlation_id = str(run_context.current().correlation_id or "")
    key = _idempotency_key(task_type, target_kind, target_value, config, window_minutes)
    with connect() as conn:
        existing = conn.execute(
            "SELECT * FROM collection_runs WHERE idempotency_key = ?", (key,)
        ).fetchone()
        if existing:
            payload = _run_payload(existing)
            LOGGER.info(
                "采集任务复用 run_id=%s correlation_id=%s task_type=%s",
                payload["id"],
                payload.get("correlation_id") or correlation_id,
                task_type,
                extra={
                    "run_id": str(payload["id"]),
                    "correlation_id": str(payload.get("correlation_id") or correlation_id),
                },
            )
            return {"created": False, "run": payload}
        run_id = uuid.uuid4().hex
        now = utc_now()
        conn.execute(
            """
            INSERT INTO collection_runs
            (id, idempotency_key, task_type, target_kind, target_value, status,
             config_json, requested_limit, current_stage, started_at, updated_at,
             correlation_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, '', ?, ?, ?)
            """,
            (
                run_id,
                key,
                task_type,
                target_kind,
                target_value,
                RUN_QUEUED,
                json_dump(config),
                requested_limit,
                now,
                now,
                correlation_id,
            ),
        )
        row = conn.execute(
            "SELECT * FROM collection_runs WHERE id = ?", (run_id,)
        ).fetchone()
    LOGGER.info(
        "采集任务创建 run_id=%s correlation_id=%s task_type=%s target_kind=%s",
        run_id,
        correlation_id,
        task_type,
        target_kind,
        extra={"run_id": run_id, "correlation_id": correlation_id},
    )
    return {"created": True, "run": _run_payload(row)}


def _run_payload(row: Any) -> dict[str, Any]:
    item = row_dict(row)
    item["config"] = json_load(item.pop("config_json"), {})
    return item


def get_run(run_id: str) -> dict[str, Any]:
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM collection_runs WHERE id = ?", (run_id,)
        ).fetchone()
    if not row:
        raise ValueError("采集任务不存在")
    return _run_payload(row)


def set_stage(run_id: str, stage: str, status: str = RUN_RUNNING) -> dict[str, Any]:
    if stage not in STAGES:
        raise ValueError(f"未知采集阶段：{stage}")
    if status not in {RUN_RUNNING, RUN_QUEUED}:
        raise ValueError(f"阶段推进不允许设置状态：{status}")
    now = utc_now()
    with connect() as conn:
        conn.execute(
            """
            UPDATE collection_runs
            SET status = ?, current_stage = ?, updated_at = ?
            WHERE id = ?
            """,
            (status, stage, now, run_id),
        )
    payload = get_run(run_id)
    LOGGER.info(
        "采集阶段推进 run_id=%s stage=%s status=%s correlation_id=%s",
        run_id,
        stage,
        status,
        payload.get("correlation_id") or "",
        extra={
            "run_id": str(run_id),
            "correlation_id": str(payload.get("correlation_id") or ""),
        },
    )
    return payload


def finish_run(
    run_id: str,
    status: str,
    *,
    collected_count: int | None = None,
    new_count: int | None = None,
    updated_count: int | None = None,
) -> dict[str, Any]:
    if status not in RUN_TERMINAL and status not in {
        RUN_PAUSED_LOGIN,
        RUN_PAUSED_VERIFICATION,
        RUN_PAUSED_STRUCTURE,
        RUN_FAILED_RETRYABLE,
    }:
        raise ValueError(f"不支持的任务结束状态：{status}")
    now = utc_now()
    current = get_run(run_id)
    with connect() as conn:
        conn.execute(
            """
            UPDATE collection_runs
            SET status = ?, finished_at = ?, updated_at = ?,
                collected_count = ?, new_count = ?, updated_count = ?
            WHERE id = ?
            """,
            (
                status,
                now if status in RUN_TERMINAL else None,
                now,
                current["collected_count"] if collected_count is None else collected_count,
                current["new_count"] if new_count is None else new_count,
                current["updated_count"] if updated_count is None else updated_count,
                run_id,
            ),
        )
    payload = get_run(run_id)
    LOGGER.log(
        logging.INFO if status in RUN_TERMINAL else logging.WARNING,
        "采集任务结束 run_id=%s status=%s stage=%s collected=%s correlation_id=%s",
        run_id,
        status,
        payload.get("current_stage") or "",
        payload.get("collected_count"),
        payload.get("correlation_id") or "",
        extra={
            "run_id": str(run_id),
            "correlation_id": str(payload.get("correlation_id") or ""),
        },
    )
    return payload


def resolve_run(run_id: str, *, note: str = "") -> dict[str, Any]:
    """人工确认采集结果已处理：把非终态任务收口为 completed，并留审计事件。

    采集失败/暂停后页面只能重跑或删除，「发没发出去、要不要重试」长期悬空；
    这里给一个人工收口入口，结论写入 security_events 便于事后复核。
    """
    current = get_run(run_id)
    previous_status = str(current.get("status") or "")
    if previous_status in RUN_TERMINAL:
        return current
    now = utc_now()
    with connect() as conn:
        conn.execute(
            "UPDATE collection_runs SET status = ?, finished_at = ?, updated_at = ?"
            " WHERE id = ?",
            (RUN_COMPLETED, now, now, run_id),
        )
        conn.execute(
            """
            INSERT INTO security_events
            (event_type, account_id, session_id, action, outcome, detail_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                "collection_run_resolved",
                "",
                run_id,
                "resolve",
                "completed",
                json_dump({"note": note, "previous_status": previous_status}),
                now,
            ),
        )
    payload = get_run(run_id)
    LOGGER.info(
        "采集任务人工收口 run_id=%s previous_status=%s",
        run_id,
        previous_status,
        extra={"run_id": str(run_id)},
    )
    return payload
