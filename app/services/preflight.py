from __future__ import annotations

from typing import Any

from app.db import utc_now
from app.services import agent, asset_sets, content_gate, owner_accounts


PASS = "pass"
WARN = "warn"
BLOCK = "block"


def _check(check_id: str, label: str, status: str, detail: str) -> dict[str, Any]:
    return {"id": check_id, "label": label, "status": status, "detail": detail}


def check_job(job_id: int, *, account_id: str = "") -> dict[str, Any]:
    """单篇发布前检查单：复用 content_gate 的 preview 规则，不创建会话、不占档位。"""
    account_id = account_id or owner_accounts.current_account_id()
    job = agent.get_job(job_id, account_id)
    gate = content_gate.evaluate(job_id, account_id=account_id, preview=True)
    assets = asset_sets.selected_assets(job_id)
    selected_count = len(assets)
    ai_labeled_count = len([item for item in assets if item.get("has_ai_label")])
    cover_count = len([item for item in assets if item.get("is_cover")])
    checks = list(gate.get("checks") or [])
    blocking = list(gate.get("blocking") or [])
    warnings = list(gate.get("warnings") or [])

    if selected_count == 0:
        check = _check("selected_assets", "已选素材", BLOCK, "没有选中的发布素材")
        checks.append(check)
        blocking.append(check)
    else:
        checks.append(
            _check("selected_assets", "已选素材", PASS, f"已选 {selected_count} 张")
        )
    if selected_count and cover_count != 1:
        check = _check("cover_asset", "封面", BLOCK, "必须且只能有一张封面")
        checks.append(check)
        blocking.append(check)
    elif selected_count:
        checks.append(_check("cover_asset", "封面", PASS, "封面已设置"))

    if ai_labeled_count < selected_count:
        check = _check(
            "ai_labels",
            "AI 内容标识",
            BLOCK,
            f"{selected_count - ai_labeled_count} 张素材缺少 AI 标识",
        )
        checks.append(check)
        blocking.append(check)
    else:
        checks.append(
            _check("ai_labels", "AI 内容标识", PASS, f"{ai_labeled_count}/{selected_count} 已标识")
        )

    if job.get("status") == "published":
        warnings.append(_check("already_published", "发布状态", WARN, "该内容已标记发布"))

    return {
        "job_id": int(job_id),
        "account_id": account_id,
        "checked_at": utc_now(),
        "ready": bool(gate.get("can_publish")) and not blocking,
        "gate_version": gate.get("gate_version", ""),
        "content_hash": gate.get("content_hash", ""),
        "selected_count": selected_count,
        "ai_labeled_count": ai_labeled_count,
        "cover_count": cover_count,
        "checks": checks,
        "blocking": blocking,
        "warnings": warnings,
        "copy_guard": gate.get("copy_guard", {}),
        "daily_usage": gate.get("daily_usage", {}),
    }
