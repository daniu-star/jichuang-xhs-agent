"""安全事件审计。

只记录“谁在哪个账号上尝试了什么、结果如何”，不写 cookie、api key 或
完整文案。用于发布拒绝、账号切换、会话开关和提示注入拦截的追溯。
"""

from __future__ import annotations

from typing import Any

from app.db import connect, json_dump, utc_now


def record(
    event_type: str,
    *,
    account_id: str = "",
    session_id: str = "",
    action: str = "",
    outcome: str = "",
    detail: dict[str, Any] | None = None,
) -> None:
    safe_detail = _safe_detail(detail or {})
    with connect() as conn:
        conn.execute(
            "INSERT INTO security_events"
            " (event_type, account_id, session_id, action, outcome, detail_json, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                str(event_type)[:80],
                str(account_id or "")[:80],
                str(session_id or "")[:80],
                str(action or "")[:120],
                str(outcome or "")[:80],
                json_dump(safe_detail),
                utc_now(),
            ),
        )


def _safe_detail(value: Any, depth: int = 0) -> Any:
    if depth > 4:
        return "..."
    if isinstance(value, dict):
        return {
            str(key)[:80]: _safe_detail(item, depth + 1)
            for key, item in value.items()
            if str(key).lower() not in {"cookie", "cookies", "api_key", "authorization", "token"}
        }
    if isinstance(value, (list, tuple)):
        return [_safe_detail(item, depth + 1) for item in value[:20]]
    if isinstance(value, str):
        return value[:500]
    return value
