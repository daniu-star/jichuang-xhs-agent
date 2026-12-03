"""反反爬能力层的数据契约：纯常量与纯函数，不碰数据库、不碰 vendor。

本层只回答三个问题（任务书 §3 C1–C6）：

1. 这次响应算不算风控/验证码/登录失效？（``classify_http_response``）
2. 发布结果到底是 confirmed / unknown / unresolved / failed？（结果四态）
3. 采集/发布现在应该 allow / degraded / block？（``RiskDecision``）

注意：这里不生成、不伪造任何平台凭据；分类只用于「看见并停下来」。
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

# --- 发布结果四态（任务书 T3.2） -----------------------------------------
RESULT_CONFIRMED = "confirmed"
RESULT_UNKNOWN = "unknown_publish_state"
RESULT_UNRESOLVED = "unresolved"
RESULT_FAILED = "failed"

PUBLISH_RESULT_STATES: tuple[str, ...] = (
    RESULT_CONFIRMED,
    RESULT_UNKNOWN,
    RESULT_UNRESOLVED,
    RESULT_FAILED,
)

# --- 风控信号（账本 signal 字段） ----------------------------------------
RISK_461 = "risk_461"
RISK_471 = "risk_471"
RISK_300011 = "risk_300011"
RISK_429 = "rate_limited_429"
RISK_CAPTCHA = "captcha"
RISK_LOGIN_REQUIRED = "login_required"
RISK_FORBIDDEN = "forbidden"

#: 强风控：出现即停止采集/发布，需人工确认后才能恢复（T1.5 / T2.6）。
HARD_RISK_SIGNALS: frozenset[str] = frozenset({RISK_461, RISK_471, RISK_300011})

#: 弱风控：按冷却窗口自动恢复；login_required 需重新登录并人工确认。
SOFT_RISK_COOLDOWN_MINUTES: dict[str, int] = {
    RISK_CAPTCHA: 30,
    RISK_429: 15,
    RISK_FORBIDDEN: 30,
}

HARD_RISK_COOLDOWN_HOURS = 24

RISK_LABELS: dict[str, str] = {
    RISK_461: "平台风控（461）",
    RISK_471: "平台风控（471）",
    RISK_300011: "平台风控（300011）",
    RISK_429: "请求被限流（429）",
    RISK_CAPTCHA: "验证码/人机验证页",
    RISK_LOGIN_REQUIRED: "登录失效",
    RISK_FORBIDDEN: "请求被拒绝（403）",
}

#: 响应体里的业务码（HTTP 200 也可能返回风控）。只认明确的 code 字段，
#: 不做裸数字匹配，避免把正文里的普通数字误判成风控。
RISK_CODE_RE = re.compile(
    r"""["']?(?:code|status_code|error_code)["']?\s*[:=]\s*["']?(461|471|300011)\b"""
)

CAPTCHA_TOKENS: tuple[str, ...] = (
    "验证码",
    "要求完成验证",
    "请完成验证",
    "安全验证",
    "人机验证",
    "拖动滑块",
    "滑块验证",
    "verify code",
    "verify_code",
    "captcha",
)

LOGIN_TOKENS: tuple[str, ...] = (
    "登录已失效",
    "登录失效",
    "请先登录",
    "未登录",
    "登录过期",
    "请重新登录",
    "login expired",
    "not logged in",
    "300012",
)

# --- 闸门判定 -----------------------------------------------------------


@dataclass(frozen=True)
class RiskDecision:
    """一次闸门判定的结果。``blocked`` 为真时调用方必须停止。"""

    blocked: bool
    status: str  # allow | degraded | blocked
    reason: str
    retry_after_seconds: int = 0
    next_allowed_at: str = ""
    details: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "blocked": self.blocked,
            "status": self.status,
            "reason": self.reason,
            "retry_after_seconds": self.retry_after_seconds,
            "next_allowed_at": self.next_allowed_at,
            "details": dict(self.details),
        }


DECISION_ALLOW = "allow"
DECISION_DEGRADED = "degraded"
DECISION_BLOCKED = "blocked"


@dataclass(frozen=True)
class ResultTruth:
    """发布结果的真实三态；``source`` 记录判定依据，便于事后复核。"""

    state: str
    note_id: str = ""
    platform_url: str = ""
    source: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "state": self.state,
            "note_id": self.note_id,
            "platform_url": self.platform_url,
            "source": self.source,
        }


# --- 响应分类 -----------------------------------------------------------


def classify_http_response(
    status_code: int | None, body: str | None
) -> tuple[str, str, int]:
    """把一次 HTTP 响应归类成 (category, risk_signal, retry_after_seconds)。

    category 取值：ok / risk / captcha / login_required / rate_limited /
    forbidden / transport_error / server_error / client_error。
    risk_signal 为空表示无风控信号。
    """
    if status_code is None:
        return "transport_error", "", 0
    # 小红书风控也可能直接以 HTTP 461/471/300011 返回；必须先于通用 4xx 分支，
    # 否则会落成 client_error，hard 风控「看不见」。
    if status_code in (461, 471, 300011):
        signal = {461: RISK_461, 471: RISK_471, 300011: RISK_300011}[status_code]
        return "risk", signal, 0
    text = str(body or "")[:8000]

    match = RISK_CODE_RE.search(text)
    if match is not None:
        code = int(match.group(1))
        signal = {
            461: RISK_461,
            471: RISK_471,
            300011: RISK_300011,
        }[code]
        return "risk", signal, 0

    if any(token in text for token in CAPTCHA_TOKENS):
        return "captcha", RISK_CAPTCHA, SOFT_RISK_COOLDOWN_MINUTES[RISK_CAPTCHA] * 60

    if status_code == 401 or any(token in text for token in LOGIN_TOKENS):
        return "login_required", RISK_LOGIN_REQUIRED, 0

    if status_code == 429:
        return "rate_limited", RISK_429, SOFT_RISK_COOLDOWN_MINUTES[RISK_429] * 60

    if status_code == 403:
        return "forbidden", RISK_FORBIDDEN, SOFT_RISK_COOLDOWN_MINUTES[RISK_FORBIDDEN] * 60

    if 500 <= status_code < 600:
        return "server_error", "", 0

    if 400 <= status_code < 500:
        return "client_error", "", 0

    return "ok", "", 0


def is_risk_category(category: str) -> bool:
    return category in {
        "risk",
        "captcha",
        "login_required",
        "rate_limited",
        "forbidden",
    }
