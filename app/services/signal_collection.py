"""信号采集：用户、关键词、领域三条线并列取回，并记录为一次可回看的采集。

平台搜索接口一次只接受一个检索词，所以「并列」在这里的实现是：
每条非空条件各发一次请求（用户先解析再取其笔记），结果按笔记 ID 去重后合并。
这不是把三个条件拼成一个查询串，也不会因为只填其中一项而拒绝采集。
"""
from __future__ import annotations

import logging
import os
import uuid
from typing import Any

from app.connectors.spider_xhs import spider_xhs
from app.db import connect, json_dump, json_load, row_dict, utc_now
from app.services import collection, run_context
from app.services.agent import save_signals
from app.services.signal_dedupe import collapse_signals

LOGGER = logging.getLogger(__name__)

TASK_SIGNAL_COLLECT = "signal_collect"
TASK_MANUAL_EVIDENCE = "manual_evidence"
VISIBLE_TASK_TYPES = (TASK_SIGNAL_COLLECT, TASK_MANUAL_EVIDENCE)
MAX_LIMIT = 100
MAX_USER_CANDIDATES = 2
MAX_DETAIL_ENRICH = 20
ENRICH_DETAILS = os.getenv("JICHUANG_ENRICH_SIGNAL_DETAILS", "1") == "1"


class CollectionInputError(ValueError):
    """用户输入不足或不匹配；调用方应返回 400，而不是 502。"""


def _text(value: Any, limit: int = 200) -> str:
    return str(value or "").strip()[:limit]


def _condition_labels(conditions: dict[str, Any]) -> list[str]:
    labels: list[str] = []
    if conditions.get("user"):
        mode = "精准" if conditions.get("user_mode") == "exact" else "模糊"
        labels.append(f"用户：{conditions['user']}（{mode}）")
    if conditions.get("keyword"):
        labels.append(f"关键词：{conditions['keyword']}")
    if conditions.get("domain"):
        labels.append(f"领域：{conditions['domain']}")
    return labels


def _normalise_conditions(payload: dict[str, Any]) -> dict[str, Any]:
    conditions = {
        "user": _text(payload.get("user"), 80),
        "user_mode": "fuzzy" if payload.get("user_mode") == "fuzzy" else "exact",
        "keyword": _text(payload.get("keyword"), 100),
        "domain": _text(payload.get("domain"), 100),
    }
    if not any(conditions[key] for key in ("user", "keyword", "domain")):
        raise CollectionInputError("至少填写用户、关键词、领域中的一项")
    return conditions


def _run_payload(row: Any) -> dict[str, Any]:
    item = row_dict(row)
    config = json_load(item.pop("config_json", None), {}) or {}
    conditions = {
        "user": config.get("user", ""),
        "user_mode": config.get("user_mode", "exact"),
        "keyword": config.get("keyword", ""),
        "domain": config.get("domain", ""),
    }
    item["conditions"] = conditions
    item["labels"] = _condition_labels(conditions)
    item["is_manual"] = item.get("task_type") == TASK_MANUAL_EVIDENCE
    item["error"] = config.get("error", "")
    item["requested_limit"] = int(item.get("requested_limit") or 0)
    item["collected_count"] = int(item.get("collected_count") or 0)
    item["raw_count"] = int(item.get("raw_count") or item["collected_count"])
    item["details_enriched"] = int(item.get("details_enriched") or 0)
    item["new_count"] = int(item.get("new_count") or 0)
    item.pop("idempotency_key", None)
    item.pop("correlation_id", None)
    return item


def _insert_run(
    *,
    task_type: str,
    target_kind: str,
    target_value: str,
    config: dict[str, Any],
    limit: int,
    status: str = "running",
    current_stage: str = "fetch_list",
    collected_count: int = 0,
    new_count: int = 0,
    finished_at: str | None = None,
) -> str:
    run_id = uuid.uuid4().hex
    now = utc_now()
    correlation_id = str(run_context.current().correlation_id or "")
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO collection_runs
            (id, idempotency_key, task_type, target_kind, target_value, status,
             config_json, requested_limit, collected_count, new_count, current_stage,
             started_at, finished_at, updated_at, correlation_id, deleted_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, '')
            """,
            (
                run_id,
                f"{task_type}#{run_id}",
                task_type,
                target_kind,
                target_value,
                status,
                json_dump(config),
                limit,
                collected_count,
                new_count,
                current_stage,
                now,
                finished_at,
                now,
                correlation_id,
            ),
        )
    return run_id


def _finish_run(
    run_id: str,
    *,
    collected_count: int,
    new_count: int,
    raw_count: int | None = None,
    details_enriched: int = 0,
    status: str = collection.RUN_COMPLETED,
    error: str = "",
    config: dict[str, Any] | None = None,
) -> None:
    """按真实结果落状态：有结果记 completed，0 条记 empty 并把原因写进 config.error。

    状态与 collected_count 必须一致，不允许把「0 条」写成 completed。
    """
    now = utc_now()
    error_text = _text(error, 300)
    config_json = json_dump({**(config or {}), "error": error_text}) if error_text else None
    with connect() as conn:
        conn.execute(
            """
            UPDATE collection_runs
            SET status = ?, current_stage = 'done',
                collected_count = ?, new_count = ?, raw_count = ?,
                details_enriched = ?, finished_at = ?, updated_at = ?,
                config_json = COALESCE(?, config_json)
            WHERE id = ?
            """,
            (
                status,
                collected_count,
                new_count,
                raw_count if raw_count is not None else collected_count,
                details_enriched,
                now,
                now,
                config_json,
                run_id,
            ),
        )


def _fail_run(run_id: str, error: str, config: dict[str, Any]) -> None:
    now = utc_now()
    failed_config = {**config, "error": _text(error, 300)}
    with connect() as conn:
        conn.execute(
            """
            UPDATE collection_runs
            SET status = 'failed', current_stage = 'error', config_json = ?,
                finished_at = ?, updated_at = ?
            WHERE id = ?
            """,
            (json_dump(failed_config), now, now, run_id),
        )


def get_visible_run(run_id: str) -> dict[str, Any] | None:
    if not run_id:
        return None
    with connect() as conn:
        row = conn.execute(
            """
            SELECT * FROM collection_runs
            WHERE id = ? AND deleted_at = ''
              AND task_type IN (?, ?)
            """,
            (run_id, *VISIBLE_TASK_TYPES),
        ).fetchone()
    return _run_payload(row) if row else None


def run_is_visible(run_id: str) -> bool:
    return get_visible_run(run_id) is not None


def list_runs(limit: int = 20) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT * FROM collection_runs
            WHERE deleted_at = '' AND task_type IN (?, ?)
            ORDER BY started_at DESC, id DESC
            LIMIT ?
            """,
            (*VISIBLE_TASK_TYPES, max(1, min(100, limit))),
        ).fetchall()
    return [_run_payload(row) for row in rows]


def delete_run(run_id: str) -> bool:
    """软删除采集记录。

    对应信号仍保留在库里，已有选题卡的 evidence_ids 不会因此断链；
    新的「本次采集」流只按未删除的 run_id 查询，所以不会再展示。
    """
    now = utc_now()
    with connect() as conn:
        cursor = conn.execute(
            """
            UPDATE collection_runs SET deleted_at = ?, updated_at = ?
            WHERE id = ? AND deleted_at = '' AND task_type IN (?, ?)
            """,
            (now, now, run_id, *VISIBLE_TASK_TYPES),
        )
    return cursor.rowcount > 0


def clear_runs() -> int:
    now = utc_now()
    with connect() as conn:
        cursor = conn.execute(
            """
            UPDATE collection_runs SET deleted_at = ?, updated_at = ?
            WHERE deleted_at = '' AND task_type IN (?, ?)
            """,
            (now, now, *VISIBLE_TASK_TYPES),
        )
    return int(cursor.rowcount or 0)


def create_manual_run(title: str) -> str:
    return _insert_run(
        task_type=TASK_MANUAL_EVIDENCE,
        target_kind="manual",
        target_value=_text(title, 120),
        config={"manual": True},
        limit=1,
        status="completed",
        current_stage="done",
        collected_count=1,
        new_count=1,
        finished_at=utc_now(),
    )


def _choose_users(
    users: list[dict[str, Any]], query: str, mode: str
) -> list[dict[str, Any]]:
    query_key = query.strip().lstrip("@").lower()
    exact = [
        user
        for user in users
        if query_key
        and query_key
        in {
            str(user.get("nickname") or "").strip().lower(),
            str(user.get("red_id") or "").strip().lower(),
            str(user.get("user_id") or "").strip().lower(),
        }
    ]
    if mode == "exact":
        if not exact:
            raise CollectionInputError(
                f"没有找到与「{query}」完全匹配的用户，请改用模糊搜索或检查昵称/小红书号"
            )
        return exact[:1]
    return [user for user in users if user.get("user_id")][:MAX_USER_CANDIDATES]


def _tag(note: dict[str, Any], tag: str, value: str) -> dict[str, Any]:
    tags = list(note.get("matched_by") or [])
    if tag not in tags:
        tags.append(tag)
    note["matched_by"] = tags
    note.setdefault("matched_value", value)
    return note


def _needs_detail(note: dict[str, Any]) -> bool:
    metrics = note.get("metrics") or {}
    return (
        not str(note.get("content") or "").strip()
        or any(metrics.get(key) in (None, "") for key in ("collected", "comments", "shares"))
    )


def _merge_detail(note: dict[str, Any], detail: dict[str, Any]) -> None:
    for key in ("title", "content", "author", "author_id", "published_at", "media_refs", "raw"):
        if detail.get(key):
            note[key] = detail[key]
    target_metrics = note.setdefault("metrics", {})
    for key in ("liked", "collected", "comments", "shares"):
        value = (detail.get("metrics") or {}).get(key)
        if value not in (None, ""):
            target_metrics[key] = value


def _enrich_details(notes: list[dict[str, Any]]) -> int:
    """对去重后的少量结果补详情；单篇失败只跳过，不拖垮整次采集。"""
    if not notes or not ENRICH_DETAILS:
        return 0
    try:
        if not spider_xhs.status().get("ready"):
            return 0
    except Exception as exc:  # noqa: BLE001 - 状态探测失败时保留列表数据
        LOGGER.debug("采集器状态探测失败，跳过详情补全：%s", type(exc).__name__)
        return 0
    enriched = 0
    for note in notes[:MAX_DETAIL_ENRICH]:
        if not _needs_detail(note) or not note.get("url"):
            continue
        try:
            detail = spider_xhs.fetch_note_detail(str(note["url"]))
        except Exception as exc:  # noqa: BLE001 - 详情失败时继续用搜索列表字段
            LOGGER.debug("笔记详情采集失败（%s），继续用列表字段：%s", note.get("url", ""), type(exc).__name__)
            continue
        if not detail:
            continue
        _merge_detail(note, detail)
        enriched += 1
    return enriched


def _dedupe(notes: list[dict[str, Any]], limit: int) -> list[dict[str, Any]]:
    merged: dict[str, dict[str, Any]] = {}
    for note in notes:
        key = str(note.get("source_id") or note.get("content_id") or note.get("url") or "")
        if not key:
            continue
        if key not in merged:
            merged[key] = dict(note)
            continue
        current = merged[key]
        tags = list(current.get("matched_by") or [])
        for tag in note.get("matched_by") or []:
            if tag not in tags:
                tags.append(tag)
        current["matched_by"] = tags
        for field in ("title", "content", "author", "url", "keyword", "matched_value"):
            if not current.get(field) and note.get(field):
                current[field] = note[field]
    return collapse_signals(list(merged.values()))[:limit]


def collect_signals(payload: dict[str, Any]) -> dict[str, Any]:
    conditions = _normalise_conditions(payload)
    limit = max(1, min(MAX_LIMIT, int(payload.get("limit") or 10)))
    sort = max(0, min(4, int(payload.get("sort") or 0)))
    user = conditions["user"]
    keyword = conditions["keyword"]
    domain = conditions["domain"]
    labels = _condition_labels(conditions)
    config = {**conditions, "sort": sort, "limit": limit}
    run_id = _insert_run(
        task_type=TASK_SIGNAL_COLLECT,
        target_kind="combined",
        target_value=" · ".join(labels),
        config=config,
        limit=limit,
    )

    matched = {"user": 0, "keyword": 0, "domain": 0}
    notes: list[dict[str, Any]] = []
    try:
        if user:
            users = spider_xhs.search_users(user, limit=8)
            chosen = _choose_users(users, user, conditions["user_mode"])
            for candidate in chosen:
                user_id = str(candidate.get("user_id") or "")
                if not user_id:
                    continue
                nickname = str(candidate.get("nickname") or user)
                user_notes = spider_xhs.fetch_user_notes(user_id, limit=limit)
                for note in user_notes:
                    _tag(note, "user", nickname)
                matched["user"] += len(user_notes)
                notes.extend(user_notes)

        if keyword:
            keyword_notes = spider_xhs.search(keyword, limit=limit, sort=sort)
            for note in keyword_notes:
                _tag(note, "keyword", keyword)
            matched["keyword"] = len(keyword_notes)
            notes.extend(keyword_notes)

        if domain:
            domain_notes = spider_xhs.search(domain, limit=limit, sort=sort)
            for note in domain_notes:
                _tag(note, "domain", domain)
            matched["domain"] = len(domain_notes)
            notes.extend(domain_notes)

        display_value = keyword or domain or (f"用户：{user}" if user else "")
        for note in notes:
            if not str(note.get("keyword") or "").strip():
                note["keyword"] = display_value
        merged = _dedupe(notes, limit)
        enriched = _enrich_details(merged)
        saved = save_signals(merged, run_id=run_id)
        # 0 条不是成功：写 empty + 可执行的原因，避免 UI 显示「采集完成」。
        empty_reason = ""
        if not merged:
            empty_reason = (
                "本次采集没有取回任何内容（0 条）：可能是关键词/领域过窄、排序条件过严，"
                "也可能是登录状态失效或平台限流。建议放宽条件后重试；若反复为空，先重新登录并检查采集通道"
            )
        _finish_run(
            run_id,
            collected_count=len(merged),
            new_count=saved,
            raw_count=len(notes),
            details_enriched=enriched,
            status=collection.RUN_EMPTY if empty_reason else collection.RUN_COMPLETED,
            error=empty_reason,
            config=config,
        )
    except CollectionInputError:
        _fail_run(run_id, "用户条件未匹配到可采集账号", config)
        raise
    except Exception as exc:  # noqa: BLE001 - 记录失败原因后交给 API 统一映射
        _fail_run(run_id, f"{type(exc).__name__}: {exc}", config)
        raise

    run = get_visible_run(run_id)
    return {
        "run": run,
        "items": merged,
        "saved": saved,
        "matched": matched,
        "raw_count": len(notes),
        "unique_count": len(merged),
        "details_enriched": enriched,
        "status": (run or {}).get("status") or "",
        "reason": empty_reason,
    }
