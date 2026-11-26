"""门禁结果落库。"""

from __future__ import annotations

from typing import Any

from app.db import connect, json_dump, json_load, utc_now

def record_gate_result(result: dict[str, Any]) -> None:
    """把闸门结果写入内容任务的 review 字段，便于事后追溯。"""
    with connect() as conn:
        row = conn.execute(
            "SELECT review FROM content_jobs WHERE id = ?", (result["content_job_id"],)
        ).fetchone()
        if not row:
            return
        review = json_load(row["review"], {})
        copy_report = result.get("copy_guard") or {}
        review["publish_gate"] = {
            "gate_version": result["gate_version"],
            "checked_at": result["checked_at"],
            "can_publish": result["can_publish"],
            "blocking": result["blocking"],
            "warnings": result["warnings"],
            "content_hash": result["content_hash"],
            # 复制检测单独留档：规则版本、命中类型与来源 content_id 都可回溯。
            "copy_guard": {
                "rule_version": copy_report.get("rule_version", ""),
                "status": copy_report.get("status", ""),
                "data_status": copy_report.get("data_status", ""),
                "counts": copy_report.get("counts", {}),
                "source_ids": copy_report.get("source_ids", []),
                "hits": copy_report.get("hits", []),
            },
        }
        conn.execute(
            "UPDATE content_jobs SET review = ?, updated_at = ? WHERE id = ?",
            (json_dump(review), utc_now(), result["content_job_id"]),
        )
