"""采集任务状态机、原始数据留存、幂等快照与失败恢复。

本模块只负责持久化与口径，不发起任何网络请求；具体数据源适配放在阶段 2。
口径来源：《新媒体Agent后续推进任务文档.md》1.2、1.3、4.3、5.3、7.5、7.6。
"""
from __future__ import annotations

import hashlib
import logging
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
    "人机验证",
    "verify code",
    "verify_code",
)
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


def record_failure(
    run_id: str,
    *,
    stage: str,
    error_type: str,
    message: str = "",
) -> dict[str, Any]:
    """记录失败并落到对应状态；未知错误类型按不可自动重试处理。"""
    if stage not in STAGES:
        raise ValueError(f"未知采集阶段：{stage}")
    policy = failure_policy(error_type)
    now = utc_now()
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO collection_failures
            (run_id, stage, error_type, retryable, next_action, message, occurred_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run_id,
                stage,
                error_type,
                1 if policy["retryable"] else 0,
                policy["next_action"],
                message,
                now,
            ),
        )
        failure_id = int(cursor.lastrowid)
        conn.execute(
            """
            UPDATE collection_runs SET status = ?, current_stage = ?, updated_at = ?
            WHERE id = ?
            """,
            (policy["status"], stage, now, run_id),
        )
    run = get_run(run_id)
    LOGGER.warning(
        "采集失败 run_id=%s correlation_id=%s stage=%s error_type=%s status=%s",
        run_id,
        run.get("correlation_id") or "",
        stage,
        error_type,
        policy["status"],
        extra={
            "run_id": str(run_id),
            "correlation_id": str(run.get("correlation_id") or ""),
        },
    )
    return {
        "failure_id": failure_id,
        "error_type": error_type,
        "category": policy["category"],
        "status": policy["status"],
        "retryable": policy["retryable"],
        "next_action": policy["next_action"],
    }


def resolve_failures(run_id: str, stage: str | None = None) -> int:
    """把未解决的失败标记为已解决，返回受影响行数。"""
    now = utc_now()
    with connect() as conn:
        if stage is None:
            cursor = conn.execute(
                """
                UPDATE collection_failures SET resolved_at = ?
                WHERE run_id = ? AND resolved_at IS NULL
                """,
                (now, run_id),
            )
        else:
            cursor = conn.execute(
                """
                UPDATE collection_failures SET resolved_at = ?
                WHERE run_id = ? AND stage = ? AND resolved_at IS NULL
                """,
                (now, run_id, stage),
            )
        return int(cursor.rowcount)


def resume_plan(run_id: str) -> dict[str, Any]:
    """给出可从哪一步继续；不可自动重试的失败返回 resume_stage=None。"""
    run = get_run(run_id)
    with connect() as conn:
        row = conn.execute(
            """
            SELECT stage, error_type, retryable, next_action, message
            FROM collection_failures
            WHERE run_id = ? AND resolved_at IS NULL
            ORDER BY id DESC LIMIT 1
            """,
            (run_id,),
        ).fetchone()
    if not row:
        return {
            "run_id": run_id,
            "status": run["status"],
            "resume_stage": "open",
            "retryable": True,
            "reason": "没有未解决的失败记录",
            "next_action": "从任务起点开始",
        }
    retryable = bool(row["retryable"])
    return {
        "run_id": run_id,
        "status": run["status"],
        "resume_stage": row["stage"] if retryable else None,
        "retryable": retryable,
        "reason": row["error_type"],
        "next_action": row["next_action"],
        "message": row["message"],
    }


def set_run_correlation(run_id: str, correlation_id: str) -> dict[str, Any]:
    """把本次运行的链路 ID 写进采集任务，便于与 action_logs / 快照关联。

    只接受非空值；重复写入同一值不会改变任务 ID 或状态。
    """
    value = str(correlation_id or "").strip()
    if not value:
        return get_run(run_id)
    with connect() as conn:
        conn.execute(
            "UPDATE collection_runs SET correlation_id = ?, updated_at = ? WHERE id = ?",
            (value, utc_now(), run_id),
        )
    payload = get_run(run_id)
    LOGGER.info(
        "采集任务绑定链路 run_id=%s correlation_id=%s",
        run_id,
        value,
        extra={"run_id": str(run_id), "correlation_id": value},
    )
    return payload


def record_run_action(
    *,
    run_id: str,
    correlation_id: str = "",
    task_id: str = "",
    task_type: str = "collection",
    stage: str = "",
    action: str = "",
    account_id: str = "",
    target: str = "",
    ok: bool = True,
    elapsed_ms: int | None = None,
    detail: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """写入带 run_id / correlation_id 的动作日志（迁移 v16 已提供这两列）。

    与 `behavior.log_action` 的区别只有两点：显式绑定采集任务链路，
    且不经过行为治理模块，避免采集脚本为了写一行日志而依赖发布相关服务。
    调用方必须保证 detail 里不含 Cookie、令牌等敏感值。
    """
    record = {
        "task_id": str(task_id or run_id),
        "task_type": task_type,
        "account_id": account_id,
        "stage": stage,
        "action": action,
        "target": str(target)[:300],
        "ok": 1 if ok else 0,
        "elapsed_ms": elapsed_ms,
        "detail_json": json_dump(detail or {}),
        "created_at": utc_now(),
        "run_id": str(run_id),
        "correlation_id": str(correlation_id or ""),
    }
    with connect() as conn:
        cursor = conn.execute(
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
        record["id"] = int(cursor.lastrowid)
    return record


def save_raw_note(
    *,
    run_id: str,
    source: str,
    source_id: str,
    payload: dict[str, Any],
    collected_at: Any = None,
) -> dict[str, Any]:
    """原始数据按任务留存，同一任务内重复写入不会产生第二条记录。"""
    payload_json = json_dump(payload)
    digest = hashlib.sha256(payload_json.encode("utf-8")).hexdigest()
    moment = normalize_timestamp(collected_at if collected_at else utc_now(), "collected_at")
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT OR IGNORE INTO raw_notes
            (run_id, source, source_id, payload_json, payload_hash, collected_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (run_id, source, source_id, payload_json, digest, moment),
        )
        created = cursor.rowcount == 1
        row = conn.execute(
            """
            SELECT id, payload_hash FROM raw_notes
            WHERE run_id = ? AND source = ? AND source_id = ?
            """,
            (run_id, source, source_id),
        ).fetchone()
    return {
        "created": created,
        "raw_note_id": int(row["id"]),
        "payload_hash": row["payload_hash"],
    }


def save_note_snapshot(
    *,
    content_id: str,
    source: str,
    counts: dict[str, Any],
    run_id: str | None = None,
    captured_at: Any = None,
    window_minutes: int = 1440,
    content_type: str | None = None,
    author_id: str | None = None,
    published_at: Any = None,
    title: str | None = None,
    body: str | None = None,
    source_tier: str = "A",
    topics: list[str] | None = None,
    music: dict[str, Any] | None = None,
    media_refs: list[str] | None = None,
    rights: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """写入不可覆盖的时间快照；同一时间窗重复执行不新增记录。

    同时落库复制检测所需的「最小必要指纹」（阶段 1-04）：
    `body_excerpt` / `body_sha256` / `title_sha256` / `tag_signature` /
    `structure_signature`。正文缺失时相关列保持 NULL，并在 field_status 里记
    `body: missing`——绝不用空串冒充「没有正文」，否则复制检测会把「没有正文」
    误读成「正文相同」。
    """
    if not content_id:
        raise ValueError("content_id 不能为空")
    moment = normalize_timestamp(captured_at if captured_at else utc_now(), "captured_at")
    bucket = bucket_start(moment, window_minutes)
    statuses = field_status(counts, COUNT_FIELDS)
    values = {name: count_or_none(counts.get(name)) for name in COUNT_FIELDS}
    published = (
        normalize_timestamp(published_at, "published_at") if published_at else None
    )
    body_text = str(body).strip() if body is not None else ""
    if body_text:
        statuses["body"] = FIELD_PRESENT
        body_excerpt: str | None = make_excerpt(body_text)
        body_sha: str | None = text_sha256(body_text) or None
        body_structure: str = structure_signature(body_text)
    else:
        statuses["body"] = FIELD_MISSING
        body_excerpt = None
        body_sha = None
        body_structure = ""
    title_sha = text_sha256(title) or None
    tags = tag_signature(topics)
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT OR IGNORE INTO note_snapshots
            (content_id, window_minutes, bucket_start, source, source_tier, run_id,
             content_type, author_id, published_at, title, likes, saves, comments,
             shares, impressions, views, field_status_json, captured_at,
             topics_json, music_json, media_refs_json, rights_json,
             body_excerpt, body_sha256, title_sha256, tag_signature,
             structure_signature)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                    ?, ?, ?, ?, ?, ?)
            """,
            (
                content_id,
                window_minutes,
                bucket,
                source,
                source_tier,
                run_id,
                content_type,
                author_id,
                published,
                title,
                values["likes"],
                values["saves"],
                values["comments"],
                values["shares"],
                values["impressions"],
                values["views"],
                json_dump(statuses),
                moment,
                json_dump(topics or []),
                json_dump(music) if music else None,
                json_dump(media_refs or []),
                json_dump(rights or {}),
                body_excerpt,
                body_sha,
                title_sha,
                tags,
                body_structure,
            ),
        )
        created = cursor.rowcount == 1
    return {
        "created": created,
        "content_id": content_id,
        "window_minutes": window_minutes,
        "bucket_start": bucket,
        "coverage": coverage_ratio(statuses),
        "field_status": statuses,
        "fingerprints": {
            "title_sha256": title_sha,
            "body_sha256": body_sha,
            "tag_signature": tags,
            "structure_signature": body_structure,
            "body_excerpt_length": len(body_excerpt) if body_excerpt else 0,
        },
    }


def list_snapshots(
    content_id: str, *, window_minutes: int = 1440, limit: int = 20
) -> list[dict[str, Any]]:
    """按时间倒序返回某内容的快照，最近一条即「当前值」。"""
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT * FROM note_snapshots
            WHERE content_id = ? AND window_minutes = ?
            ORDER BY bucket_start DESC LIMIT ?
            """,
            (content_id, window_minutes, max(1, limit)),
        ).fetchall()
    items = []
    for row in rows:
        item = row_dict(row)
        item["field_status"] = json_load(item.pop("field_status_json"), {})
        item["topics"] = json_load(item.pop("topics_json"), [])
        item["music"] = json_load(item.pop("music_json"), None)
        item["media_refs"] = json_load(item.pop("media_refs_json"), [])
        item["rights"] = json_load(item.pop("rights_json"), {})
        items.append(item)
    return items


def content_increment(
    content_id: str, *, field: str = "likes", window_minutes: int = 1440
) -> dict[str, Any]:
    """用最近两条相邻快照计算增量；不足两条时明确返回「等待增量」。"""
    if field not in COUNT_FIELDS:
        raise ValueError(f"不支持的计数字段：{field}")
    snapshots = list_snapshots(content_id, window_minutes=window_minutes, limit=2)
    if len(snapshots) < 2:
        return {
            "content_id": content_id,
            "field": field,
            "value": None,
            "status": "waiting_for_second_snapshot",
            "raw_delta": None,
        }
    latest, previous = snapshots[0], snapshots[1]
    result = snapshot_delta(latest.get(field), previous.get(field))
    result.update(
        {
            "content_id": content_id,
            "field": field,
            "from_bucket": previous["bucket_start"],
            "to_bucket": latest["bucket_start"],
        }
    )
    return result


def upsert_author(
    *,
    author_id: str,
    name: str = "",
    source: str = "spider_xhs",
    description: str = "",
    follower_count: Any = None,
    following_count: Any = None,
    note_count: Any = None,
    observed_at: Any = None,
) -> dict[str, Any]:
    moment = normalize_timestamp(observed_at if observed_at else utc_now(), "observed_at")
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO authors
            (author_id, name, source, description, follower_count,
             following_count, note_count, observed_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(author_id) DO UPDATE SET
                name = excluded.name,
                description = excluded.description,
                follower_count = COALESCE(excluded.follower_count, authors.follower_count),
                following_count = COALESCE(excluded.following_count, authors.following_count),
                note_count = COALESCE(excluded.note_count, authors.note_count),
                observed_at = excluded.observed_at
            """,
            (
                author_id,
                name,
                source,
                description,
                count_or_none(follower_count),
                count_or_none(following_count),
                count_or_none(note_count),
                moment,
            ),
        )
    return get_author(author_id)


def get_author(author_id: str) -> dict[str, Any]:
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM authors WHERE author_id = ?", (author_id,)
        ).fetchone()
    if not row:
        raise ValueError("作者不存在")
    return row_dict(row)


def save_author_snapshot(
    *,
    author_id: str,
    counts: dict[str, Any],
    source: str = "spider_xhs",
    run_id: str | None = None,
    captured_at: Any = None,
    window_minutes: int = 1440,
) -> dict[str, Any]:
    moment = normalize_timestamp(captured_at if captured_at else utc_now(), "captured_at")
    bucket = bucket_start(moment, window_minutes)
    fields = ("follower_count", "following_count", "note_count", "likes_total")
    statuses = field_status(counts, fields)
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT OR IGNORE INTO author_snapshots
            (author_id, window_minutes, bucket_start, source, run_id, follower_count,
             following_count, note_count, likes_total, field_status_json, captured_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                author_id,
                window_minutes,
                bucket,
                source,
                run_id,
                count_or_none(counts.get("follower_count")),
                count_or_none(counts.get("following_count")),
                count_or_none(counts.get("note_count")),
                count_or_none(counts.get("likes_total")),
                json_dump(statuses),
                moment,
            ),
        )
        created = cursor.rowcount == 1
    return {"created": created, "author_id": author_id, "bucket_start": bucket}


def count_rows(table: str) -> int:
    allowed = {
        "collection_runs",
        "raw_notes",
        "note_snapshots",
        "author_snapshots",
        "watch_targets",
        "collection_failures",
        "note_features",
        "trend_scores",
        "publish_outcomes",
    }
    if table not in allowed:
        raise ValueError(f"不允许统计的表：{table}")
    with connect() as conn:
        return int(conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0])
