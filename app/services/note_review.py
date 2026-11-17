from __future__ import annotations

from collections import defaultdict
from typing import Any

from app.db import connect, row_dict
from app.services import owner_accounts


MIN_SAMPLES = 10


def _account(account_id: str = "") -> str:
    return account_id or owner_accounts.current_account_id()


def _number(value: Any) -> int:
    try:
        return int(value or 0)
    except (TypeError, ValueError):
        return 0


def _engagement(item: dict[str, Any]) -> int:
    return sum(_number(item.get(key)) for key in ("likes", "collects", "comments", "shares"))


def _confidence(samples: int) -> tuple[str, float, str]:
    if samples < MIN_SAMPLES:
        return "观察中", 0.2, "样本不足，仅作线索，不据此下结论"
    if samples < 30:
        return "低", 0.45, "样本较少，方向性参考"
    if samples < 100:
        return "中", 0.65, "可用于选题复盘，仍需持续观察"
    return "较高", 0.8, "样本较充分"


def _group(items: list[dict[str, Any]], key_name: str, label: str) -> list[dict[str, Any]]:
    buckets: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in items:
        key = item.get(key_name)
        if key is None or key == "":
            continue
        buckets[str(key)].append(item)
    groups: list[dict[str, Any]] = []
    for key, rows in buckets.items():
        views = [_number(row.get("views")) for row in rows]
        engagement = [_engagement(row) for row in rows]
        avg_views = round(sum(views) / len(views), 1) if views else 0
        avg_engagement = round(sum(engagement) / len(engagement), 1) if engagement else 0
        status, confidence, note = _confidence(len(rows))
        groups.append(
            {
                "key": key,
                "label": label,
                "samples": len(rows),
                "avg_views": avg_views,
                "avg_engagement": avg_engagement,
                "engagement_rate": round(avg_engagement / avg_views, 4) if avg_views else 0,
                "confidence": confidence,
                "confidence_note": note,
                "status": status,
                "job_ids": [row["job_id"] for row in rows],
            }
        )
    groups.sort(key=lambda item: (item["samples"], item["avg_views"]), reverse=True)
    return groups


def review(
    *, account_id: str = "", window_hours: int = 168, min_samples: int = MIN_SAMPLES
) -> dict[str, Any]:
    """按封面/标题/钩子做小样本复盘；只描述相关性，不宣称因果。"""
    account_id = _account(account_id)
    window_hours = int(window_hours)
    if window_hours not in (24, 72, 168):
        raise ValueError("复盘窗口只支持 24 / 72 / 168 小时")
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT m.*, j.selected_title AS job_title, j.selected_hook AS job_hook,
                   a.role AS cover_role
            FROM note_metrics m
            JOIN content_jobs j ON j.id = m.job_id
            LEFT JOIN content_assets a ON a.id = m.cover_asset_id
            WHERE j.account_id = ? AND m.window_hours = ?
            ORDER BY m.job_id, m.captured_at DESC, m.id DESC
            """,
            (account_id, window_hours),
        ).fetchall()
    latest: dict[int, dict[str, Any]] = {}
    for row in rows:
        item = row_dict(row)
        latest.setdefault(int(item["job_id"]), item)
    items = list(latest.values())
    for item in items:
        item["title"] = item.get("title") or item.get("job_title") or ""
        item["hook"] = item.get("hook") or item.get("job_hook") or ""
        item["cover"] = (
            f"封面#{item['cover_asset_id']}"
            if item.get("cover_asset_id")
            else ""
        )
    cover_groups = _group(items, "cover", "封面")
    for group in cover_groups:
        group["role"] = next(
            (
                item.get("cover_role") or ""
                for item in items
                if str(item.get("cover")) == group["key"]
            ),
            "",
        )
    title_groups = _group(items, "title", "标题")
    hook_groups = _group(items, "hook", "钩子")
    observations: list[str] = []
    if len(items) < int(min_samples):
        observations.append(
            f"当前仅 {len(items)} 篇有指标，少于 {int(min_samples)} 篇；先积累样本，不宣称规律。"
        )
    for group in cover_groups[:3]:
        if group["samples"] >= int(min_samples):
            observations.append(
                f"{group['key']}（{group['samples']} 篇）均值：观看 {group['avg_views']}，互动 {group['avg_engagement']}。"
            )
    return {
        "account_id": account_id,
        "window_hours": window_hours,
        "samples": len(items),
        "min_samples": int(min_samples),
        "groups": {
            "cover": cover_groups,
            "title": title_groups,
            "hook": hook_groups,
        },
        "observations": observations,
        "disclaimer": "以上为小样本相关性，不代表因果；发布前仍需人工判断。",
    }
