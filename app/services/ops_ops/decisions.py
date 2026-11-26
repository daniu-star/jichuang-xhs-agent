"""app.services.ops_ops.decisions：ops.py 拆分实现（R14 纯搬移）。"""

from __future__ import annotations

from typing import Any
from app.db import connect, json_dump, json_load, row_dict, utc_now
from app.config import settings
from app.services.ops_ops.config import (
    CHECKPOINTS,
    OPS_VERSION,
)
from app.services.ops_ops.reports import (
    daily_report,
)
from app.services.ops_ops.weekly import (
    weekly_review,
)
from app.services.ops_ops.gate import (
    gate_status,
)


def list_reports(kind: str = "", limit: int = 30) -> list[dict[str, Any]]:
    sql = "SELECT * FROM ops_reports"
    params: list[Any] = []
    if kind:
        sql += " WHERE kind = ?"
        params.append(kind)
    sql += " ORDER BY report_date DESC LIMIT ?"
    params.append(max(1, limit))
    with connect() as conn:
        rows = conn.execute(sql, tuple(params)).fetchall()
    result = []
    for row in rows:
        item = row_dict(row)
        item["payload"] = json_load(item["payload_json"], {})
        result.append(item)
    return result


def capability_decisions() -> dict[str, Any]:
    """6.1 最后一条：哪些能力进入正式版本、哪些继续暂缓。"""
    return {
        "ops_version": OPS_VERSION,
        "production": [
            {"name": "每日热点趋势采集与候选池", "reason": "有任务、快照、来源与失败恢复", "stage": "阶段 2"},
            {"name": "目标账号观察与特征总结", "reason": "可追溯统计，不复制原文与素材", "stage": "阶段 3"},
            {"name": "内容任务、审核与发布闸门", "reason": "人工确认 + 幂等 + 未知结果不重发", "stage": "阶段 4"},
            {"name": "发布会话与结果回收", "reason": "24h/72h/7d 回收任务已落库", "stage": "阶段 4"},
            {"name": "行为节流、熔断与动作审计", "reason": "任务锁、预算、熔断与脱敏动作日志", "stage": "阶段 5"},
            {"name": "运营日报与周复盘", "reason": "分母可追溯，缺数据不填 0", "stage": "阶段 6"},
        ],
        "deferred": [
            {"name": "多账号并发运营", "reason": "任务书 8.1 明确暂缓，先保证单账号稳定"},
            {"name": "自动评论、私信、关注、点赞", "reason": "平台风险高且不属于产品目标"},
            {"name": "2 次/日作为长期默认", "reason": "需真实数据支撑，当前仅作为实验档位"},
            {"name": "正式效果模型（CatBoost/LightGBM）", "reason": "缺少真实历史样本，规则基线不可升级为承诺"},
            {"name": "视频抽帧、OCR、ASR、视觉特征", "reason": "依赖尚未接入的模态能力"},
            {"name": "全平台统一采集", "reason": "先单平台跑通闭环"},
            {"name": "自动排程发布日历", "reason": "需先有稳定的频率实验结论"},
        ],
        "hard_stop": [
            "无人工确认的自动发布",
            "绕过验证码或安全校验",
            "复制目标账号文案、图片或音乐",
            "把计数当比率、把规则基线当训练模型",
        ],
    }


def ops_overview() -> dict[str, Any]:
    return {
        "ops_version": OPS_VERSION,
        "gray_mode": settings.gray_mode,
        "sandbox": settings.sandbox_publish,
        "checkpoints": CHECKPOINTS,
        "daily": daily_report(),
        "weekly": weekly_review(days=7),
        "gate": gate_status(),
        "capabilities": capability_decisions(),
        "reports": list_reports(limit=5),
    }
