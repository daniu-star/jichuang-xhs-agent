"""统一指标口径：数量与率分离、缺失不补零、增量只由相邻快照计算。

本模块只做纯函数计算，不写数据库，便于单元测试与后续替换为训练模型。
口径来源：《新媒体Agent后续推进任务文档.md》1.3、7.4、7.5。
"""
from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import Any, Iterable

# 数据来源等级：任何派生指标都必须带上其中之一。
SOURCE_TIERS: dict[str, str] = {
    "A": "平台直接返回",
    "B": "多个时间快照计算",
    "C": "有限样本代理",
    "D": "不可稳定获取",
}

# 只允许作为「数量」出现的字段；它们不得被直接命名为「率」。
COUNT_FIELDS: tuple[str, ...] = (
    "likes",
    "saves",
    "comments",
    "shares",
    "impressions",
    "views",
)

# 互动率必须用到的暴露/播放分母。
DENOMINATOR_FIELDS: tuple[str, ...] = ("impressions", "views")

FIELD_PRESENT = "present"
FIELD_MISSING = "missing"
FIELD_INVALID = "invalid"


class MetricError(ValueError):
    """指标口径被破坏时抛出，避免把错误静默成一个数字。"""


def parse_timestamp(value: Any, field: str = "timestamp") -> datetime:
    """解析为带时区的 UTC 时间；不带时区的时间视为错误，不做本地时区猜测。"""
    if isinstance(value, datetime):
        moment = value
    elif isinstance(value, str) and value.strip():
        text = value.strip()
        if text.endswith("Z"):
            text = text[:-1] + "+00:00"
        try:
            moment = datetime.fromisoformat(text)
        except ValueError as exc:
            raise MetricError(f"{field} 不是合法的 ISO 时间：{value!r}") from exc
    else:
        raise MetricError(f"{field} 为空或类型不支持：{value!r}")

    if moment.tzinfo is None or moment.utcoffset() is None:
        raise MetricError(
            f"{field} 缺少时区信息：{value!r}；系统内所有时间必须带时区"
        )
    return moment.astimezone(timezone.utc)


def normalize_timestamp(value: Any, field: str = "timestamp") -> str:
    """把任意合法时间统一成 UTC 的 ISO 字符串。"""
    return parse_timestamp(value, field).isoformat()


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def bucket_start(value: Any, window_minutes: int) -> str:
    """向下取整到时间窗起点，作为快照幂等键的一部分。"""
    if not isinstance(window_minutes, int) or window_minutes <= 0:
        raise MetricError(f"window_minutes 必须为正整数：{window_minutes!r}")
    moment = parse_timestamp(value, "bucket 基准时间")
    window_seconds = window_minutes * 60
    epoch = moment.timestamp()
    floored = math.floor(epoch / window_seconds) * window_seconds
    return datetime.fromtimestamp(floored, tz=timezone.utc).isoformat()


def count_or_none(value: Any) -> int | None:
    """把平台返回的计数规范化为非负整数；无法确定时返回 None，绝不返回 0 兜底。"""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value if value >= 0 else None
    if isinstance(value, float):
        if value < 0 or not float(value).is_integer():
            return None
        return int(value)
    if isinstance(value, str):
        text = value.strip().replace(",", "")
        if not text:
            return None
        if text.isdigit():
            return int(text)
        # "1.2万" 这类中文计数需要在采集层按平台规则解析，这里不做猜测。
        return None
    return None


def interaction_rate(numerator: Any, denominator: Any) -> dict[str, Any]:
    """互动率 = 互动数量 / 已知曝光或播放分母。

    分母缺失或为零时返回 None 并给出原因，不允许用互动数量冒充互动率。
    """
    count = count_or_none(numerator)
    base = count_or_none(denominator)
    if count is None:
        return {"value": None, "reason": "missing_numerator", "source_tier": "D"}
    if base is None:
        return {"value": None, "reason": "missing_denominator", "source_tier": "D"}
    if base == 0:
        return {"value": None, "reason": "zero_denominator", "source_tier": "D"}
    return {
        "value": round(count / base, 6),
        "reason": "",
        "source_tier": "B",
        "numerator": count,
        "denominator": base,
    }


def snapshot_delta(current: Any, previous: Any) -> dict[str, Any]:
    """增量只能由相邻快照计算；计数回退视为异常，不当作 0 或正增量传播。"""
    current_value = count_or_none(current)
    previous_value = count_or_none(previous)
    if current_value is None:
        return {"value": None, "status": "missing_current", "raw_delta": None}
    if previous_value is None:
        return {"value": None, "status": "missing_previous", "raw_delta": None}
    delta = current_value - previous_value
    if delta < 0:
        return {
            "value": None,
            "status": "counter_regression",
            "raw_delta": delta,
            "reason": "当前计数小于上一次快照，平台计数可能被修正或采集错乱",
        }
    return {"value": delta, "status": "ok", "raw_delta": delta}


def field_status(payload: dict[str, Any], fields: Iterable[str]) -> dict[str, str]:
    """逐字段记录 present / missing / invalid，供前端展示字段完整度。"""
    status: dict[str, str] = {}
    for name in fields:
        raw = payload.get(name)
        if raw is None or (isinstance(raw, str) and not raw.strip()):
            status[name] = FIELD_MISSING
            continue
        status[name] = (
            FIELD_PRESENT if count_or_none(raw) is not None else FIELD_INVALID
        )
    return status


def coverage_ratio(status: dict[str, str]) -> float:
    """字段完整度（0—1），用于降低低覆盖样本的置信度。"""
    if not status:
        return 0.0
    present = sum(1 for value in status.values() if value == FIELD_PRESENT)
    return round(present / len(status), 4)
