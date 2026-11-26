"""app.services.agent_ops.jobs：agent.py 拆分实现（R14 纯搬移）。"""

from __future__ import annotations

from typing import Any, Callable
from app.db import connect, json_dump, json_load, row_dict, utc_now
from app.services.engagement import (
    METRIC_KEYS,
    MODEL_VERSION,
    get_stored_prediction,
    save_outcome,
    store_analysis,
)
import os
import re
from app.services.agent_ops.common import (
    _current_account_id,
)
from app.services.agent_ops.profile import (
    get_profile,
)
from app.services.agent_ops.context import (
    account_context,
)
from app.services.agent_ops.drafts import (
    _build_draft,
    _build_llm_draft,
)


def create_job(
    topic_card_id: int, *, background: bool = False, account_id: str = ""
) -> dict[str, Any]:
    account_id = account_id or _current_account_id()
    with connect() as conn:
        topic_row = conn.execute(
            "SELECT * FROM topic_cards WHERE id = ?", (topic_card_id,)
        ).fetchone()
        if not topic_row:
            raise ValueError("选题卡不存在")
        topic = row_dict(topic_row)
        if str(topic.get("account_id") or "default") != account_id:
            raise ValueError("该选题不属于当前运营者账号")
        topic["knowledge_refs"] = json_load(topic["knowledge_refs"], [])
        topic["evidence_ids"] = json_load(topic["evidence_ids"], [])
        profile = get_profile() if account_id == "default" else None
        context = account_context(profile, account_id)
        draft = _build_draft(topic, profile, context)
        if os.getenv("JICHUANG_AUTO_COPY_LLM", "1") == "1" and not background:
            llm_draft = _build_llm_draft(topic, context)
            if llm_draft:
                draft = llm_draft
        packet = {
            "task": "为个人小红书账号生成图文内容",
            "rules": [
                "只使用提供的用户事实与证据，不编造经历、案例或数据",
                "输出 3 个标题、3 个钩子和 1 篇正文",
                "语气遵循品牌声音，避开内容禁区",
                "不把待核验规则表述为平台确认事实",
            ],
            "profile": {
                "theme": context["theme"],
                "audience": context["audience"],
                "goal": context["goal"],
                "brand_voice": context["tone"],
                "boundaries": context["boundaries"],
            },
            "topic": topic,
            "account_id": account_id,
            "expected_output": {
                "titles": ["", "", ""],
                "hooks": ["", "", ""],
                "body": "",
            },
        }
        now = utc_now()
        cursor = conn.execute(
            """
            INSERT INTO content_jobs
            (topic_card_id, status, selected_title, selected_hook, body,
             generation_packet, review, tags_json, created_at, updated_at, account_id)
            VALUES (?, 'drafting', ?, ?, ?, ?, '{}', ?, ?, ?, ?)
            """,
            (
                topic_card_id,
                draft["titles"][0],
                draft["hooks"][0],
                draft["body"],
                json_dump(packet),
                json_dump(draft.get("tags") or []),
                now,
                now,
                account_id,
            ),
        )
        job_id = cursor.lastrowid
        conn.execute(
            """
            INSERT INTO content_versions (content_job_id, step, payload, created_at)
            VALUES (?, 'initial_draft', ?, ?)
            """,
            (job_id, json_dump(draft), now),
        )
        conn.execute(
            "UPDATE topic_cards SET status = 'selected' WHERE id = ?",
            (topic_card_id,),
        )
    job = get_job(job_id)
    store_analysis(
        "job",
        job_id,
        {
            "platform": "xiaohongshu",
            "content_format": "image_text",
            "title": job["selected_title"],
            "hook": job["selected_hook"],
            "body": job["body"],
        },
        "draft",
    )
    if background and os.getenv("JICHUANG_AUTO_COPY_LLM", "1") == "1":
        from app.services import job_drafts

        job_drafts.start_job_draft(
            job_id,
            str(job.get("updated_at") or ""),
            account_id=str(job.get("account_id") or account_id or ""),
        )
        return get_job(job_id)
    return get_job(job_id)


def get_job(job_id: int, account_id: str | None = None) -> dict[str, Any]:
    with connect() as conn:
        row = conn.execute(
            """
            SELECT content_jobs.*, topic_cards.title AS topic_title
            FROM content_jobs
            LEFT JOIN topic_cards ON topic_cards.id = content_jobs.topic_card_id
            WHERE content_jobs.id = ?
            """,
            (job_id,),
        ).fetchone()
    if not row:
        raise ValueError("内容任务不存在")
    if account_id and str(row["account_id"] or "default") != account_id:
        raise ValueError("内容任务不存在")
    item = row_dict(row)
    item["generation_packet"] = json_load(item["generation_packet"], {})
    item["review"] = json_load(item["review"], {})
    item["tags"] = json_load(item.get("tags_json"), [])
    item["prediction"] = get_stored_prediction("job", item["id"])
    return item


def list_jobs(limit: int = 20, account_id: str = "") -> list[dict[str, Any]]:
    account_id = account_id or _current_account_id()
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT content_jobs.*, topic_cards.title AS topic_title
            FROM content_jobs LEFT JOIN topic_cards
              ON topic_cards.id = content_jobs.topic_card_id
            WHERE content_jobs.account_id = ?
            ORDER BY content_jobs.id DESC LIMIT ?
            """,
            (account_id, limit),
        ).fetchall()
    result = []
    for row in rows:
        item = row_dict(row)
        item["generation_packet"] = json_load(item["generation_packet"], {})
        item["review"] = json_load(item["review"], {})
        item["tags"] = json_load(item.get("tags_json"), [])
        item["prediction"] = get_stored_prediction("job", item["id"])
        result.append(item)
    return result


def update_job(job_id: int, payload: dict[str, Any]) -> dict[str, Any]:
    current = get_job(job_id)
    allowed_status = {
        "drafting",
        "review",
        "approved",
        "publish_ready",
        "published",
        "paused",
    }
    modes = {"text_image", "image_text"}
    publish_mode = payload.get("publish_mode") or current.get("publish_mode") or "text_image"
    if publish_mode not in modes:
        raise ValueError("无效的发布形态")
    raw_tags = payload.get("tags")
    tags = current.get("tags") or []
    if raw_tags is not None:
        if not isinstance(raw_tags, list):
            raise ValueError("标签必须是数组")
        tags = []
        for item in raw_tags:
            clean = re.sub(r"[#\s]+", "", str(item))[:20]
            if clean and clean not in tags:
                tags.append(clean)
    values = {
        "publish_mode": publish_mode,
        "selected_title": payload.get("selected_title")
        if payload.get("selected_title") is not None
        else current["selected_title"],
        "selected_hook": payload.get("selected_hook")
        if payload.get("selected_hook") is not None
        else current["selected_hook"],
        "body": payload.get("body")
        if payload.get("body") is not None
        else current["body"],
        "status": payload.get("status") or current["status"],
        "tags": tags[:10],
    }
    if values["status"] not in allowed_status:
        raise ValueError("无效的任务状态")
    now = utc_now()
    with connect() as conn:
        conn.execute(
            """
            UPDATE content_jobs SET selected_title = ?, selected_hook = ?,
            body = ?, status = ?, publish_mode = ?, tags_json = ?, updated_at = ?
            WHERE id = ?
            """,
            (
                values["selected_title"],
                values["selected_hook"],
                values["body"],
                values["status"],
                values["publish_mode"],
                json_dump(values["tags"]),
                now,
                job_id,
            ),
        )
        conn.execute(
            """
            INSERT INTO content_versions (content_job_id, step, payload, created_at)
            VALUES (?, 'manual_edit', ?, ?)
            """,
            (job_id, json_dump(values), now),
        )
    store_analysis(
        "job",
        job_id,
        {
            "platform": "xiaohongshu",
            "content_format": "image_text",
            "title": values["selected_title"],
            "hook": values["selected_hook"],
            "body": values["body"],
        },
        "draft",
    )
    return get_job(job_id)
