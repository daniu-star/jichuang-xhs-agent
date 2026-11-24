"""选题交接：复制检测、提案生成与人工确认。"""

from __future__ import annotations

from typing import Any

from app.db import connect, json_dump, json_load, row_dict, utc_now
from app.services import content_gate
from app.services.accounts_ops.analytics import _account_notes, account_summary
from app.services.accounts_ops.config import COPY_GUARD_FIELDS, PROFILE_VERSION, PROPOSAL_SCORE_RULE, WatchTargetError
from app.services.accounts_ops.targets import _author_keys, get_watch_target

def _load_profile() -> dict[str, Any]:
    with connect() as conn:
        row = conn.execute("SELECT * FROM profiles WHERE id = 1").fetchone()
    return row_dict(row) if row else {}

# --- 选题交接（必须人工确认） ---------------------------------------------


# 与发布闸门 `source_copy` 同一口径：只有「整段原文」类命中才阻断（标签/结构只 warn）
COPY_GUARD_BLOCK_LEVELS = (
    content_gate.COPY_LEVEL_TITLE,
    content_gate.COPY_LEVEL_BODY,
    content_gate.COPY_LEVEL_SIMILARITY,
)

def _copy_guard(
    payload: dict[str, Any],
    account_id: str,
    *,
    target: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """选题复制检测：直接复用发布闸门的 `content_gate.detect_copy`（task 1-04）。

    - 选题不允许携带原文/图片/音乐字段（出现即拒绝），可比对的拟发布文本只有
      标题，因此正文层级必然缺失：检测结果标 `insufficient`，明确不算「通过」；
    - 阻断只看**目标账号自己**的原文命中；其它被观察账号的同名内容只计数提示，
      避免把「与目标账号无关的同题标题」误判成复制；
    - 只做检测与报告，绝不自动改写文案；`rule_version` 与来源 content_id
      随结果返回，便于事后审计。
    """
    copied = [name for name in COPY_GUARD_FIELDS if payload.get(name)]
    if copied:
        raise WatchTargetError(
            "不允许把目标账号的原文/图片/音乐直接复制进选题：" + ", ".join(copied)
        )
    title = str(payload.get("title") or "").strip()
    if not title:
        raise WatchTargetError("选题标题不能为空")

    report = content_gate.detect_copy(title=title, body="", tags=None)
    target_keys = set(_author_keys(target or get_watch_target(account_id)))
    hits = [
        item
        for item in report["hits"]
        if str(item.get("author_id") or "") in target_keys
    ]
    blocking = [
        item
        for item in hits
        if item["severity"] == content_gate.BLOCK
        and item["level"] in COPY_GUARD_BLOCK_LEVELS
    ]
    if blocking:
        levels = "、".join(sorted({item["level_label"] for item in blocking}))
        sources = "、".join(
            item["content_id"] or "(未知来源)" for item in blocking
        )
        raise WatchTargetError(
            f"选题与目标账号原文重复，已按复制检测阻断：{levels}"
            f"（来源 {sources}；rule_version={report['rule_version']}）"
        )
    if any(item["severity"] == content_gate.WARN for item in hits):
        status = content_gate.WARN
    elif report["data_status"] == content_gate.INSUFFICIENT:
        status = content_gate.INSUFFICIENT
    else:
        status = content_gate.PASS
    return {
        "rule_version": report["rule_version"],
        "status": status,
        "data_status": report["data_status"],
        "scope": "target_account",
        "hits": hits,
        "source_content_ids": sorted(
            {item["content_id"] for item in hits if item["content_id"]}
        ),
        "other_observed_hits": len(report["hits"]) - len(hits),
        "skipped_levels": report["skipped_levels"],
        "insufficient_reasons": report["insufficient_reasons"],
        "observed": report["observed"],
        "thresholds": report["thresholds"],
        "note": (
            "只做复制检测与报告，不自动改写文案；hits/来源只列目标账号，"
            "data_status=insufficient 表示正文层级未比对，不等于通过"
        ),
    }

def propose_topic(account_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    target = get_watch_target(account_id)
    if not target["analysis_allowed"]:
        raise WatchTargetError("该账号未开启分析权限")
    copy_report = _copy_guard(payload, account_id, target=target)
    summary = account_summary(account_id, days=int(payload.get("days", 30)))
    evidence = {
        "account_id": account_id,
        "window_days": summary["window"]["days"],
        "sample_size": summary["sample_size"],
        "source_topics": [item["topic"] for item in summary["topic_distribution"]["items"][:5]],
        "top_performers_sample": summary["top_performers"]["sample_size"],
        "content_ids": [note["content_id"] for note in _account_notes(account_id, 30)][:10],
        "profile_version": PROFILE_VERSION,
        "copied_text": False,
        "copy_guard": copy_report,
    }
    evidence_count = len(evidence["content_ids"])
    score = 70 + 5 * min(evidence_count, 4)
    if evidence_count < 2:
        score = min(score, 75)
    now = utc_now()
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO account_topic_proposals
            (account_id, title, angle, content_function, audience, user_problem,
             evidence_json, status, proposed_by, note, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'pending_confirmation', ?, ?, ?, ?)
            """,
            (
                account_id,
                str(payload["title"]).strip(),
                str(payload.get("angle") or "").strip(),
                str(payload.get("content_function") or "").strip(),
                str(payload.get("audience") or "").strip(),
                str(payload.get("user_problem") or "").strip(),
                json_dump(evidence),
                str(payload.get("proposed_by") or "system"),
                str(payload.get("note") or ""),
                now,
                now,
            ),
        )
        proposal_id = cursor.lastrowid
    return {
        "id": proposal_id,
        "account_id": account_id,
        "status": "pending_confirmation",
        "requires_human_confirmation": True,
        "score": score,
        "score_rule": PROPOSAL_SCORE_RULE,
        "evidence": evidence,
    }

def _proposal_row(proposal_id: int) -> dict[str, Any]:
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM account_topic_proposals WHERE id = ?", (proposal_id,)
        ).fetchone()
    if not row:
        raise WatchTargetError("选题提案不存在")
    item = row_dict(row)
    item["evidence"] = json_load(item.pop("evidence_json"), {})
    return item

def list_topic_proposals(
    account_id: str | None = None, status: str | None = None
) -> list[dict[str, Any]]:
    sql = "SELECT * FROM account_topic_proposals WHERE 1 = 1"
    params: list[Any] = []
    if account_id:
        sql += " AND account_id = ?"
        params.append(account_id)
    if status:
        sql += " AND status = ?"
        params.append(status)
    sql += " ORDER BY id DESC"
    with connect() as conn:
        rows = conn.execute(sql, tuple(params)).fetchall()
    items = []
    for row in rows:
        item = row_dict(row)
        item["evidence"] = json_load(item.pop("evidence_json"), {})
        items.append(item)
    return items

def confirm_topic_proposal(
    proposal_id: int, *, confirmed_by: str, note: str = ""
) -> dict[str, Any]:
    """人工确认后才写入选题库；未提供确认人视为未确认。"""
    if not (confirmed_by or "").strip():
        raise WatchTargetError("必须提供人工确认人，系统不会自动确认")
    proposal = _proposal_row(proposal_id)
    if proposal["status"] != "pending_confirmation":
        raise WatchTargetError(f"提案状态为 {proposal['status']}，不能再次确认")
    evidence = proposal["evidence"]
    evidence_ids = evidence.get("content_ids") or []
    evidence_mode = (
        "platform_evidence" if len(evidence_ids) >= 2 else "self_experience_required"
    )
    evidence_count = len(evidence_ids)
    score = 70 + 5 * min(evidence_count, 4)
    knowledge_refs = [
        {
            "source": "target_account_observation",
            "account_id": proposal["account_id"],
            "proposal_id": proposal_id,
            "profile_version": PROFILE_VERSION,
            "sample_size": evidence.get("sample_size"),
            "window_days": evidence.get("window_days"),
        }
    ]
    now = utc_now()
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO topic_cards
            (title, audience, user_problem, angle, content_function, score,
             evidence_ids, evidence_mode, knowledge_refs, status, created_at,
             source, source_ref, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'candidate', ?,
                    'account_observation', ?, ?)
            """,
            (
                proposal["title"],
                proposal["audience"],
                proposal["user_problem"],
                proposal["angle"],
                proposal["content_function"],
                float(score),
                json_dump(evidence_ids),
                evidence_mode,
                json_dump(knowledge_refs),
                now,
                f"proposal:{proposal_id}",
                confirmed_by.strip(),
            ),
        )
        topic_card_id = cursor.lastrowid
        conn.execute(
            """
            UPDATE account_topic_proposals
            SET status = 'confirmed', confirmed_by = ?, confirmed_at = ?,
                topic_card_id = ?, note = ?, updated_at = ?
            WHERE id = ?
            """,
            (confirmed_by.strip(), now, topic_card_id, note, now, proposal_id),
        )
    return {
        "proposal_id": proposal_id,
        "status": "confirmed",
        "topic_card_id": topic_card_id,
        "evidence_mode": evidence_mode,
        "confirmed_by": confirmed_by.strip(),
        "confirmed_at": now,
    }

def reject_topic_proposal(proposal_id: int, *, rejected_by: str, note: str = "") -> dict[str, Any]:
    if not (rejected_by or "").strip():
        raise WatchTargetError("必须提供人工处理人")
    proposal = _proposal_row(proposal_id)
    if proposal["status"] != "pending_confirmation":
        raise WatchTargetError(f"提案状态为 {proposal['status']}，不能再次处理")
    now = utc_now()
    with connect() as conn:
        conn.execute(
            """
            UPDATE account_topic_proposals
            SET status = 'rejected', confirmed_by = ?, confirmed_at = ?, note = ?,
                updated_at = ? WHERE id = ?
            """,
            (rejected_by.strip(), now, note, now, proposal_id),
        )
    return {"proposal_id": proposal_id, "status": "rejected", "rejected_by": rejected_by.strip()}
