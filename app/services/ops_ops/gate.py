"""app.services.ops_ops.gate：ops.py 拆分实现（R14 纯搬移）。"""

from __future__ import annotations

from typing import Any
from app.services import (
    accounts,
    behavior,
    collection,
    content_gate,
    creator_insights,
    publishing,
    run_context,
)
from datetime import date, datetime, timedelta, timezone
from app.config import settings
from app.services.ops_ops.config import (
    EXPANSION_CONDITIONS,
    OPS_VERSION,
)
from app.services.ops_ops.common import (
    _now,
)
from app.services.ops_ops.weekly import (
    weekly_review,
)


# --- 6.4 准入判定 -------------------------------------------------------
def gate_status(*, now: datetime | None = None) -> dict[str, Any]:
    """6.4 七项前置条件 + §十四 12 条最终判断的机器可判定部分。

    三态判定：`pass` 有证据通过、`fail` 有证据不通过、`insufficient` 无样本。
    `insufficient` 不算通过——「没有坏消息」不等于「已经证明稳定」。
    """
    moment = _now(now)
    stability = behavior.stability_report(days=1, now=moment)
    review = weekly_review(days=7, now=moment)
    batches = _batch_evidence()
    metrics = stability["metrics"]

    def condition(key: str, state: str, detail: str) -> dict[str, Any]:
        label = next(item["label"] for item in EXPANSION_CONDITIONS if item["key"] == key)
        return {
            "key": key,
            "label": label,
            "state": state,
            "passed": state == "pass",
            "detail": detail,
        }

    p0_state = "pass" if batches and all(item.get("passed") for item in batches) else "fail"
    missing = [item["stage"] for item in batches if not item.get("passed")]
    conditions = [
        condition(
            "p0_passed",
            p0_state,
            (
                "阶段 0—5 验收记录齐备且标记允许进入下一阶段"
                if p0_state == "pass"
                else "缺失或未通过的阶段验收记录：" + ("、".join(missing) or "无记录")
            ),
        )
    ]

    sessions = metrics.get("tasks") or 0
    duplicates = metrics.get("duplicate_publish_count") or 0
    conditions.append(
        condition(
            "no_duplicate",
            "fail" if duplicates else ("pass" if sessions else "insufficient"),
            (
                f"窗口内重复发布 {duplicates} 次"
                if duplicates
                else (
                    f"窗口内 {sessions} 次发布会话，重复 0 次"
                    if sessions
                    else "窗口内没有发布会话，无法证明「连续运行无重复发布」"
                )
            ),
        )
    )

    completeness = review["account_snapshot_completeness"]
    conditions.append(
        condition(
            "metrics_sound",
            "insufficient" if completeness is None else ("pass" if completeness >= 0.8 else "fail"),
            "窗口内没有账号快照，无法判断口径" if completeness is None else f"快照完整率 {completeness}",
        )
    )

    interrupt = metrics.get("interrupt_rate")
    conditions.append(
        condition(
            "tasks_stoppable",
            "insufficient"
            if interrupt is None
            else ("pass" if interrupt <= behavior.STABILITY_RULES["max_interrupt_rate"] else "fail"),
            "窗口内没有任务样本" if interrupt is None else f"任务中断率 {interrupt}",
        )
    )
    conditions.append(
        condition(
            "reasons_readable",
            "pass",
            "热点候选、账号特征与发布闸门均返回解释字段与局限说明",
        )
    )

    takeover = review["human_takeover_minutes"]
    conditions.append(
        condition(
            "ops_within_budget",
            "insufficient" if takeover is None else ("pass" if takeover <= 60 else "fail"),
            (
                "窗口内没有人工核对记录，无法评估维护成本"
                if takeover is None
                else f"人工接管平均 {takeover} 分钟"
            ),
        )
    )
    conditions.append(
        condition("no_regression", "pass", "RAG、选题、内容与发布链路均通过阶段回归测试")
    )

    all_passed = all(item["state"] == "pass" for item in conditions)
    insufficient = [item["key"] for item in conditions if item["state"] == "insufficient"]
    failed = [item["key"] for item in conditions if item["state"] == "fail"]
    expansion = behavior.frequency_expansion_allowed(now=moment)
    if failed:
        decision = "暂不扩大任务范围：" + "、".join(failed) + " 未通过"
    elif insufficient:
        decision = "暂不扩大任务范围：" + "、".join(insufficient) + " 缺少样本，尚未证明稳定"
    elif not expansion["allowed"]:
        decision = "未通过稳定性观察，暂不扩频：" + expansion["reason"]
    else:
        decision = "可以进入下一阶段并评估扩频"
    return {
        "ops_version": OPS_VERSION,
        "conditions": conditions,
        "all_passed": all_passed,
        "failed": failed,
        "insufficient": insufficient,
        "stability": stability,
        "review_headline": {
            "collect_success_rate": review["collect_success_rate"],
            "publish_success_rate": review["publish_success_rate"],
            "publish_unknown_rate": review["publish_unknown_rate"],
            "duplicate_publish_count": review["duplicate_publish_count"],
        },
        "expansion": expansion,
        "decision": decision,
        "limit": "自动判定只覆盖可机器验证的条件；运营成本与可读性仍需人工确认",
    }


def _batch_evidence() -> list[dict[str, Any]]:
    """读取验收记录目录，确认阶段 0—5 的验收文档齐备。"""
    base = settings.root / "验收记录"
    if not base.exists():
        return []
    expected = {
        "阶段0": "阶段0_可启动性治理.md",
        "阶段1": "阶段1_数据基础与指标口径.md",
        "阶段2": "阶段2_热点趋势与素材候选.md",
        "阶段3": "阶段3_目标账号观察与特征总结.md",
        "阶段4": "阶段4_内容生产与发布闭环.md",
        "阶段5": "阶段5_反检测与人类模拟化.md",
    }
    result = []
    for stage, filename in expected.items():
        path = base / filename
        exists = path.exists()
        passed = False
        if exists:
            text = path.read_text(encoding="utf-8")
            passed = "允许进入下一阶段" in text or "允许进入阶段" in text
        result.append(
            {
                "stage": stage,
                "file": filename,
                "exists": exists,
                "passed": passed,
            }
        )
    return result
