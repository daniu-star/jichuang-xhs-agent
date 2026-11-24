"""模板研究候选的列出、确认与拒绝。"""
from __future__ import annotations

from app.db import connect
from app.db import json_dump
from app.db import json_load
from app.db import row_dict
from app.db import utc_now
from app.services import normalize

from app.services.trends_ops.config import SNAPSHOT_BUCKET_MINUTES, TEMPLATE_STATUSES
from app.services.trends_ops.storage import get_candidate_detail, record_decision

def _template_row(row: Any) -> dict[str, Any]:
    item = row_dict(row)
    item["media_refs"] = json_load(item.pop("media_refs_json", None), [])
    item["evidence"] = json_load(item.pop("evidence_json", None), {})
    return item

def list_template_candidates(status: str = "", limit: int = 50) -> list[dict[str, Any]]:
    """模板候选列表；`confirmed` 才是允许作为产品更新模板的来源。"""
    query = "SELECT * FROM template_candidates"
    params: list[Any] = []
    if status:
        if status not in TEMPLATE_STATUSES:
            raise ValueError(f"不支持的模板状态：{status}")
        query += " WHERE status = ?"
        params.append(status)
    query += " ORDER BY updated_at DESC, id DESC LIMIT ?"
    params.append(max(1, min(int(limit), 200)))
    with connect() as conn:
        rows = conn.execute(query, params).fetchall()
    return [_template_row(row) for row in rows]

def confirm_template_candidate(
    content_id: str,
    *,
    confirmed_by: str,
    window_minutes: int = SNAPSHOT_BUCKET_MINUTES,
    note: str = "",
) -> dict[str, Any]:
    """人工确认「进入模板研究」。

    只有版权明确可商用、且不需要重新创作的素材才允许确认；
    其余只能作为趋势参考，确认动作会被拒绝并说明原因。
    """
    operator = (confirmed_by or "").strip()
    if not operator:
        raise ValueError("必须提供人工确认人，系统不会自动确认模板候选")
    detail = get_candidate_detail(content_id, window_minutes=window_minutes)
    rights = detail.get("rights") or {}
    if not rights:
        raise ValueError("该内容缺少版权信息，不能进入模板候选")
    if not normalize.can_enter_template_library(rights):
        raise ValueError(
            "版权状态不满足模板库要求（需明确可商用且无需重新创作），只能作为趋势参考"
        )
    snapshot = detail["snapshots"][0]
    content = (detail.get("content") or {})
    score = detail.get("score") or {}
    now = utc_now()
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO template_candidates
            (content_id, window_minutes, bucket_start, title, content_type, author_id,
             source_url, rights_status, media_refs_json, evidence_json, status,
             confirmed_by, note, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'confirmed', ?, ?, ?, ?)
            ON CONFLICT(content_id, window_minutes, bucket_start) DO UPDATE SET
                status = 'confirmed',
                confirmed_by = excluded.confirmed_by,
                note = excluded.note,
                updated_at = excluded.updated_at
            """,
            (
                content_id,
                window_minutes,
                snapshot["bucket_start"],
                str(content.get("title") or snapshot.get("title") or "")[:120],
                str(content.get("content_type") or ""),
                str(content.get("author_id") or ""),
                str(content.get("source_url") or snapshot.get("source_url") or ""),
                str(rights.get("status") or rights.get("rights_status") or ""),
                json_dump(content.get("media_refs") or snapshot.get("media_refs") or []),
                json_dump(
                    {
                        "tier": score.get("tier"),
                        "heat_score": score.get("heat_score"),
                        "value_score": score.get("value_score"),
                        "confidence_factor": score.get("confidence_factor"),
                        "algorithm_version": score.get("algorithm_version"),
                        "rights": rights,
                    }
                ),
                operator,
                note,
                now,
                now,
            ),
        )
        row = conn.execute(
            """
            SELECT * FROM template_candidates
            WHERE content_id = ? AND window_minutes = ? AND bucket_start = ?
            """,
            (content_id, window_minutes, snapshot["bucket_start"]),
        ).fetchone()
    record_decision(
        content_id,
        "to_template_research",
        window_minutes=window_minutes,
        note=note or "人工确认进入模板研究",
        decided_by=operator,
    )
    result = _template_row(row)
    result["note_message"] = "模板候选已确认；仅可用于产品更新与再创作参考，不得直接搬运素材"
    return result

def reject_template_candidate(candidate_id: int, *, rejected_by: str, note: str = "") -> dict[str, Any]:
    operator = (rejected_by or "").strip()
    if not operator:
        raise ValueError("必须提供人工操作人")
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM template_candidates WHERE id = ?", (candidate_id,)
        ).fetchone()
        if row is None:
            raise ValueError("模板候选不存在")
        conn.execute(
            """
            UPDATE template_candidates
            SET status = 'rejected', confirmed_by = ?, note = ?, updated_at = ?
            WHERE id = ?
            """,
            (operator, note, utc_now(), candidate_id),
        )
        updated = conn.execute(
            "SELECT * FROM template_candidates WHERE id = ?", (candidate_id,)
        ).fetchone()
    return _template_row(updated)
