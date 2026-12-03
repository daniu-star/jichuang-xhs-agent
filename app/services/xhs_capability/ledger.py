"""风险与请求账本：反反爬能力的唯一事实来源（任务书 T2）。

只记录可审计的摘要：状态码、耗时、分类、正文前 N 字节。**不记录** Cookie、
签名头（x-s/x-t/x-s-common/x-s-common）、完整响应体，避免把凭据二次泄漏。
"""

from __future__ import annotations

import json
import random
from datetime import datetime, timedelta, timezone
from typing import Any

from app.db import connect, row_dict, utc_now
from app.services.xhs_capability import contracts

MAX_SNIPPET_CHARS = 400
RETENTION_DAYS = 14


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _cutoff_iso(*, hours: int = 0, days: int = 0) -> str:
    return (_now() - timedelta(hours=hours, days=days)).isoformat()


def _parse_iso(value: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(str(value))
    except (TypeError, ValueError):
        return _now()
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed


def _snippet(value: str) -> str:
    text = str(value or "").replace("\x00", "")
    return text[:MAX_SNIPPET_CHARS]


def _detail_json(detail: dict[str, Any] | None) -> str:
    try:
        return json.dumps(detail or {}, ensure_ascii=False)
    except (TypeError, ValueError):
        return "{}"


def record_http_event(
    *,
    method: str,
    url: str,
    status_code: int | None,
    elapsed_ms: int,
    category: str,
    risk_signal: str = "",
    retry_after_seconds: int = 0,
    body_snippet: str = "",
    detail: dict[str, Any] | None = None,
    account_id: str = "",
) -> int:
    """写入一条 HTTP 观测事件，返回事件 id。账本失败不能反过来打断请求。"""
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO xhs_http_events
            (created_at, account_id, method, url, status_code, elapsed_ms,
             category, risk_signal, retry_after_seconds, body_snippet, detail_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                utc_now(),
                str(account_id or ""),
                str(method or "").upper()[:16],
                str(url or "")[:2000],
                status_code,
                max(0, int(elapsed_ms)),
                str(category or "unknown")[:32],
                str(risk_signal or "")[:32],
                max(0, int(retry_after_seconds)),
                _snippet(body_snippet),
                _detail_json(detail),
            ),
        )
        event_id = int(cursor.lastrowid or 0)
        # 低成本的保留期清理：约每 100 条事件触发一次，不影响写入延迟。
        if event_id and random.random() < 0.01:
            conn.execute(
                "DELETE FROM xhs_http_events WHERE created_at < ?",
                (_cutoff_iso(days=RETENTION_DAYS),),
            )
    return event_id


def record_risk_event(
    *,
    signal: str,
    account_id: str = "",
    source: str = "http_observer",
    http_event_id: int | None = None,
    detail: dict[str, Any] | None = None,
) -> int:
    if signal not in contracts.RISK_LABELS:
        # 未登记的信号也保留，避免丢证据；标签缺失只影响展示文案。
        pass
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO xhs_risk_events
            (created_at, account_id, signal, source, http_event_id, detail_json)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                utc_now(),
                str(account_id or ""),
                str(signal or "unknown")[:64],
                str(source or "")[:64],
                http_event_id,
                _detail_json(detail),
            ),
        )
        return int(cursor.lastrowid or 0)


def open_risk_events(
    *, account_id: str = "", limit: int = 50, window_hours: int = 24
) -> list[dict[str, Any]]:
    sql = (
        "SELECT * FROM xhs_risk_events"
        " WHERE acknowledged = 0 AND created_at >= ?"
    )
    params: list[Any] = [_cutoff_iso(hours=window_hours)]
    if account_id:
        sql += " AND (account_id = ? OR account_id = '')"
        params.append(account_id)
    sql += " ORDER BY id DESC LIMIT ?"
    params.append(max(1, int(limit)))
    with connect() as conn:
        return [row_dict(row) for row in conn.execute(sql, tuple(params)).fetchall()]


def risk_status(account_id: str = "") -> dict[str, Any]:
    """当前账号是否存在未关闭的风控事件；blocked=True 时禁止继续请求。"""
    events = open_risk_events(account_id=account_id)
    now = _now()
    for event in events:
        signal = str(event.get("signal") or "")
        if signal in contracts.HARD_RISK_SIGNALS:
            created = _parse_iso(str(event.get("created_at") or ""))
            deadline = created + timedelta(hours=contracts.HARD_RISK_COOLDOWN_HOURS)
            retry_after = max(0, int((deadline - now).total_seconds()))
            return {
                "blocked": True,
                "status": "capture_required",
                "signal": signal,
                "reason": (
                    f"{contracts.RISK_LABELS.get(signal, signal)}：已停止自动请求，"
                    "需人工确认（可能是账号/出口/IP 被标记）"
                ),
                "retry_after_seconds": retry_after,
                "next_allowed_at": deadline.isoformat(),
                "event_id": event.get("id"),
                "requires_ack": True,
                "label": contracts.RISK_LABELS.get(signal, signal),
            }
    for event in events:
        signal = str(event.get("signal") or "")
        if signal == contracts.RISK_LOGIN_REQUIRED:
            return {
                "blocked": True,
                "status": "login_required",
                "signal": signal,
                "reason": "登录已失效：请重新扫码登录后再继续",
                "retry_after_seconds": 0,
                "next_allowed_at": "",
                "event_id": event.get("id"),
                "requires_ack": True,
                "label": contracts.RISK_LABELS.get(signal, signal),
            }
        minutes = contracts.SOFT_RISK_COOLDOWN_MINUTES.get(signal)
        if minutes is None:
            continue
        created = _parse_iso(str(event.get("created_at") or ""))
        deadline = created + timedelta(minutes=minutes)
        if now < deadline:
            retry_after = max(1, int((deadline - now).total_seconds()))
            return {
                "blocked": True,
                "status": "cooldown",
                "signal": signal,
                "reason": (
                    f"{contracts.RISK_LABELS.get(signal, signal)}：冷却中，"
                    f"{minutes} 分钟内不再请求"
                ),
                "retry_after_seconds": retry_after,
                "next_allowed_at": deadline.isoformat(),
                "event_id": event.get("id"),
                "requires_ack": False,
                "label": contracts.RISK_LABELS.get(signal, signal),
            }
    return {
        "blocked": False,
        "status": "clear",
        "signal": "",
        "reason": "风险账本无未关闭事件",
        "retry_after_seconds": 0,
        "next_allowed_at": "",
        "event_id": None,
        "requires_ack": False,
        "label": "",
    }


def acknowledge_risk_events(
    *,
    account_id: str = "",
    event_id: int | None = None,
    signals: tuple[str, ...] | None = None,
) -> int:
    """人工确认风险事件（恢复采集的前提）；返回关闭条数。

    软冷却事件（captcha/429/403）会随窗口自然过期，不应被人工一键清空；
    未指定 ``event_id`` 时调用方应传 ``signals`` 限定为需要确认的硬信号。
    """
    sql = "UPDATE xhs_risk_events SET acknowledged = 1, acknowledged_at = ? WHERE acknowledged = 0"
    params: list[Any] = [utc_now()]
    if event_id is not None:
        # 指定事件 id 时按 id 精确关闭：账号归属可能为空/已切换，不该影响幂等收口。
        sql += " AND id = ?"
        params.append(int(event_id))
    elif account_id:
        # 未指定事件 id 时按账号关闭；空账号写入的全局事件也要一并确认。
        sql += " AND (account_id = ? OR account_id = '')"
        params.append(account_id)
    if signals:
        placeholders = ",".join("?" for _ in signals)
        sql += f" AND signal IN ({placeholders})"
        params.extend(signals)
    with connect() as conn:
        cursor = conn.execute(sql, tuple(params))
        return int(cursor.rowcount or 0)


def http_summary(*, account_id: str = "", hours: int = 24) -> dict[str, Any]:
    """近期 HTTP 观测汇总；``total == 0`` 表示这条链路还没有被记录过。"""
    sql = "SELECT * FROM xhs_http_events WHERE created_at >= ?"
    params: list[Any] = [_cutoff_iso(hours=hours)]
    if account_id:
        sql += " AND (account_id = ? OR account_id = '')"
        params.append(account_id)
    sql += " ORDER BY id DESC LIMIT 500"
    with connect() as conn:
        rows = [row_dict(row) for row in conn.execute(sql, tuple(params)).fetchall()]
    by_category: dict[str, int] = {}
    for row in rows:
        key = str(row.get("category") or "unknown")
        by_category[key] = by_category.get(key, 0) + 1
    risks = [
        {
            "id": row.get("id"),
            "created_at": row.get("created_at"),
            "status_code": row.get("status_code"),
            "category": row.get("category"),
            "risk_signal": row.get("risk_signal"),
            "url": row.get("url"),
        }
        for row in rows
        if row.get("risk_signal") or contracts.is_risk_category(str(row.get("category")))
    ][:20]
    last = rows[0] if rows else None
    return {
        "total": len(rows),
        "category_counts": by_category,
        "risk_events": risks,
        "last_event": {
            "id": last.get("id"),
            "created_at": last.get("created_at"),
            "status_code": last.get("status_code"),
            "category": last.get("category"),
            "url": last.get("url"),
        }
        if last
        else None,
        "observed": bool(rows),
        "window_hours": hours,
    }


def publish_snapshot() -> dict[str, Any]:
    """发布结果的真实性汇总；沙盒会话不计入。"""
    with connect() as conn:
        rows = [
            row_dict(row)
            for row in conn.execute(
                "SELECT is_sandbox, result_state, status, COUNT(*) AS total"
                " FROM publish_sessions GROUP BY is_sandbox, result_state, status"
            ).fetchall()
        ]
    live = [row for row in rows if not row.get("is_sandbox")]
    sandbox = [row for row in rows if row.get("is_sandbox")]
    states: dict[str, int] = {}
    for row in live:
        key = str(row.get("result_state") or "unrecorded")
        states[key] = states.get(key, 0) + int(row.get("total") or 0)
    return {
        "live_total": sum(int(row.get("total") or 0) for row in live),
        "sandbox_total": sum(int(row.get("total") or 0) for row in sandbox),
        "states": states,
        "unresolved": states.get(contracts.RESULT_UNRESOLVED, 0)
        + states.get(contracts.RESULT_UNKNOWN, 0),
        "confirmed": states.get(contracts.RESULT_CONFIRMED, 0),
        "failed": states.get(contracts.RESULT_FAILED, 0),
    }
