"""目标账号观察：常量与错误类型（由 accounts.py 拆出）。"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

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
