"""笔记采集入库与任务执行入口。"""
from __future__ import annotations

from app.services import collection
from app.services import normalize

from app.services.trends_ops.config import MAX_NOTES_PER_KEYWORD, SNAPSHOT_BUCKET_MINUTES
from app.services.trends_ops.scoring import compute_trend_scores
from app.services.error_logging import _log_suppressed_error

def ingest_notes(
    run_id: str,
    raw_notes: Iterable[dict[str, Any]],
    *,
    source: str = "manual",
    window_minutes: int = SNAPSHOT_BUCKET_MINUTES,
    captured_at: Any = None,
    content_types: Iterable[str] | None = None,
    finish: bool = True,
) -> dict[str, Any]:
    """把一批原始笔记写入原始层与标准层；幂等，重复导入不新增快照。"""
    run = collection.get_run(run_id)
    allowed_types = set(content_types) if content_types else None
    created_snapshots = 0
    raw_saved = 0
    content_ids: list[str] = []
    rejected: list[dict[str, str]] = []
    for raw in raw_notes:
        try:
            standard = normalize.standardize_note(
                raw, source=source, collected_at=captured_at
            )
        except Exception as exc:  # noqa: BLE001 - 单条失败不影响整批
            _log_suppressed_error("单条笔记标准化失败", exc)
            rejected.append({"reason": str(exc), "keys": ",".join(sorted(raw)[:6])})
            continue
        if allowed_types is not None and standard["content_type"] not in allowed_types:
            rejected.append(
                {
                    "reason": f"content_type_filtered:{standard['content_type']}",
                    "keys": standard["content_id"],
                }
            )
            continue
        collection.save_raw_note(
            run_id=run_id,
            source=source,
            source_id=standard["content_id"],
            payload=raw,
            collected_at=standard["collected_at"],
        )
        raw_saved += 1
        content_ids.append(standard["content_id"])
        if standard.get("author_id"):
            collection.upsert_author(
                author_id=standard["author_id"],
                name=standard.get("author_name") or "",
                source=source,
                observed_at=standard["collected_at"],
            )
        result = collection.save_note_snapshot(
            content_id=standard["content_id"],
            source=source,
            counts=standard["counts"],
            run_id=run_id,
            captured_at=standard["collected_at"],
            window_minutes=window_minutes,
            content_type=standard["content_type"],
            author_id=standard["author_id"],
            published_at=standard["published_at"],
            title=standard["title"],
            # V2-1-04：把正文交给快照层计算复制检测指纹（正文缺失时传 None，
            # 由快照层落 NULL 并记 field_status["body"]="missing"，不补空串）。
            body=standard.get("body"),
            topics=standard["topics"],
            music=standard["music"],
            media_refs=standard["media_refs"],
            rights=standard["rights_status"],
        )
        if result["created"]:
            created_snapshots += 1
    if finish:
        collection.finish_run(
            run_id,
            collection.RUN_COMPLETED,
            collected_count=raw_saved,
            new_count=created_snapshots,
            updated_count=raw_saved - created_snapshots,
        )
    return {
        "run_id": run["id"],
        "raw_saved": raw_saved,
        "new_snapshots": created_snapshots,
        "updated_snapshots": raw_saved - created_snapshots,
        "content_ids": content_ids,
        "rejected": rejected,
    }

def fetch_notes_via_spider(
    keywords: Iterable[str], limit: int
) -> list[dict[str, Any]]:
    """真实采集入口：串行调用 Spider_XHS，单关键词不超过上限。

    没有 Cookie 或依赖缺失时由适配层抛出 RuntimeError，调用方必须停手，
    不允许改用手工数据伪装成真实采集。
    """
    from app.connectors.spider_xhs import spider_xhs

    notes: list[dict[str, Any]] = []
    for keyword in keywords:
        batch = spider_xhs.search(keyword, min(limit, MAX_NOTES_PER_KEYWORD), 0)
        for item in batch:
            item.setdefault("keyword", keyword)
        notes.extend(batch)
    return notes

def run_task(
    run_id: str,
    *,
    fetcher: Callable[[list[str], int], list[dict[str, Any]]] | None = None,
) -> dict[str, Any]:
    """执行每日趋势任务：采集 → 标准化入库 → 打分。"""
    run = collection.get_run(run_id)
    config = run["config"]
    keywords = config.get("keywords") or []
    limit = int(config.get("limit") or MAX_NOTES_PER_KEYWORD)
    bucket = int(config.get("snapshot_bucket_minutes") or SNAPSHOT_BUCKET_MINUTES)
    fetch = fetcher or fetch_notes_via_spider

    collection.set_stage(run_id, "fetch_list")
    try:
        notes = fetch(keywords, limit)
    except RuntimeError as exc:
        collection.record_failure(
            run_id, stage="fetch_list", error_type="login_expired", message=str(exc)
        )
        raise
    except Exception as exc:  # noqa: BLE001 - 采集层未知错误一律停止
        collection.record_failure(
            run_id, stage="fetch_list", error_type="network_transient", message=str(exc)
        )
        raise

    if not notes:
        collection.record_failure(
            run_id,
            stage="fetch_list",
            error_type="empty_result",
            message="采集结果为空，与历史行为不一致时需人工核对",
        )
        return {"run_id": run_id, "status": collection.RUN_PARTIAL, "collected": 0}

    collection.set_stage(run_id, "snapshot")
    ingested = ingest_notes(
        run_id,
        notes,
        source="spider_xhs",
        window_minutes=bucket,
        content_types=config.get("content_types") or None,
        finish=False,
    )
    collection.set_stage(run_id, "persist")
    scored = compute_trend_scores(
        window_minutes=bucket,
        keywords=keywords,
        account_theme=config.get("account_theme") or "",
        content_ids=ingested["content_ids"],
    )
    collection.finish_run(
        run_id,
        collection.RUN_COMPLETED,
        collected_count=ingested["raw_saved"],
        new_count=ingested["new_snapshots"],
        updated_count=ingested["updated_snapshots"],
    )
    return {
        "run_id": run_id,
        "status": collection.RUN_COMPLETED,
        "collected": ingested["raw_saved"],
        "new_snapshots": ingested["new_snapshots"],
        "rejected": ingested["rejected"],
        "scored": scored["scored"],
        "tier_counts": scored["tier_counts"],
    }
