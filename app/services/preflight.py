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
    gate = content_gate.evaluate(
        job_id, account_id=account_id, visibility_account_id=account_id, preview=True
    )
    # 素材文件在磁盘上缺失：不把它混进「发布前 12 项检查」，直接给出可读的 409，
    # 否则用户只看到一堆莫名其妙的其他检查结果。
    missing_assets = [
        item for item in (gate.get("checks") or []) if item.get("code") == "asset_files"
    ]
    if missing_assets:
        raise content_gate.MissingAssetFiles(
            str(missing_assets[0].get("detail") or "素材文件缺失，请重新生成或替换后再发布")
        )
    assets = asset_sets.selected_assets(job_id)
    selected_count = len(assets)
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
        "cover_count": cover_count,
        "checks": checks,
        "blocking": blocking,
        "warnings": warnings,
        "copy_guard": gate.get("copy_guard", {}),
        "daily_usage": gate.get("daily_usage", {}),
    }
