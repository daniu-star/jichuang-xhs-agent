"""collection 采集运行/快照 拆分模块（R14 纯搬移）：snapshots.py，自 app/services/collection.py:632-936 原样搬移。"""
from __future__ import annotations

import hashlib
import logging
import uuid
from typing import Any

from app.db import connect, json_dump, json_load, row_dict, utc_now
from app.services import run_context
from app.services.metrics import (
    COUNT_FIELDS,
    FIELD_MISSING,
    FIELD_PRESENT,
    bucket_start,
    count_or_none,
    coverage_ratio,
    field_status,
    normalize_timestamp,
    snapshot_delta,
)
from app.services.normalize import (
    make_excerpt,
    structure_signature,
    tag_signature,
    text_sha256,
)

def save_raw_note(
    *,
    run_id: str,
    source: str,
    source_id: str,
    payload: dict[str, Any],
    collected_at: Any = None,
) -> dict[str, Any]:
    """原始数据按任务留存，同一任务内重复写入不会产生第二条记录。"""
    payload_json = json_dump(payload)
    digest = hashlib.sha256(payload_json.encode("utf-8")).hexdigest()
    moment = normalize_timestamp(collected_at if collected_at else utc_now(), "collected_at")
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT OR IGNORE INTO raw_notes
            (run_id, source, source_id, payload_json, payload_hash, collected_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (run_id, source, source_id, payload_json, digest, moment),
        )
        created = cursor.rowcount == 1
        row = conn.execute(
            """
            SELECT id, payload_hash FROM raw_notes
            WHERE run_id = ? AND source = ? AND source_id = ?
            """,
            (run_id, source, source_id),
        ).fetchone()
    return {
        "created": created,
        "raw_note_id": int(row["id"]),
        "payload_hash": row["payload_hash"],
    }


def save_note_snapshot(
    *,
    content_id: str,
    source: str,
    counts: dict[str, Any],
    run_id: str | None = None,
    captured_at: Any = None,
    window_minutes: int = 1440,
    content_type: str | None = None,
    author_id: str | None = None,
    published_at: Any = None,
    title: str | None = None,
    body: str | None = None,
    source_tier: str = "A",
    topics: list[str] | None = None,
    music: dict[str, Any] | None = None,
    media_refs: list[str] | None = None,
    rights: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """写入不可覆盖的时间快照；同一时间窗重复执行不新增记录。

    同时落库复制检测所需的「最小必要指纹」（阶段 1-04）：
    `body_excerpt` / `body_sha256` / `title_sha256` / `tag_signature` /
    `structure_signature`。正文缺失时相关列保持 NULL，并在 field_status 里记
    `body: missing`——绝不用空串冒充「没有正文」，否则复制检测会把「没有正文」
    误读成「正文相同」。
    """
    if not content_id:
        raise ValueError("content_id 不能为空")
    moment = normalize_timestamp(captured_at if captured_at else utc_now(), "captured_at")
    bucket = bucket_start(moment, window_minutes)
    statuses = field_status(counts, COUNT_FIELDS)
    values = {name: count_or_none(counts.get(name)) for name in COUNT_FIELDS}
    published = (
        normalize_timestamp(published_at, "published_at") if published_at else None
    )
    body_text = str(body).strip() if body is not None else ""
    if body_text:
        statuses["body"] = FIELD_PRESENT
        body_excerpt: str | None = make_excerpt(body_text)
        body_sha: str | None = text_sha256(body_text) or None
        body_structure: str = structure_signature(body_text)
    else:
        statuses["body"] = FIELD_MISSING
        body_excerpt = None
        body_sha = None
        body_structure = ""
    title_sha = text_sha256(title) or None
    tags = tag_signature(topics)
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT OR IGNORE INTO note_snapshots
            (content_id, window_minutes, bucket_start, source, source_tier, run_id,
             content_type, author_id, published_at, title, likes, saves, comments,
             shares, impressions, views, field_status_json, captured_at,
             topics_json, music_json, media_refs_json, rights_json,
             body_excerpt, body_sha256, title_sha256, tag_signature,
             structure_signature)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                    ?, ?, ?, ?, ?, ?)
            """,
            (
                content_id,
                window_minutes,
                bucket,
                source,
                source_tier,
                run_id,
                content_type,
                author_id,
                published,
                title,
                values["likes"],
                values["saves"],
                values["comments"],
                values["shares"],
                values["impressions"],
                values["views"],
                json_dump(statuses),
                moment,
                json_dump(topics or []),
                json_dump(music) if music else None,
                json_dump(media_refs or []),
                json_dump(rights or {}),
                body_excerpt,
                body_sha,
                title_sha,
                tags,
                body_structure,
            ),
        )
        created = cursor.rowcount == 1
    return {
        "created": created,
        "content_id": content_id,
        "window_minutes": window_minutes,
        "bucket_start": bucket,
        "coverage": coverage_ratio(statuses),
        "field_status": statuses,
        "fingerprints": {
            "title_sha256": title_sha,
            "body_sha256": body_sha,
            "tag_signature": tags,
            "structure_signature": body_structure,
            "body_excerpt_length": len(body_excerpt) if body_excerpt else 0,
        },
    }


def list_snapshots(
    content_id: str, *, window_minutes: int = 1440, limit: int = 20
) -> list[dict[str, Any]]:
    """按时间倒序返回某内容的快照，最近一条即「当前值」。"""
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT * FROM note_snapshots
            WHERE content_id = ? AND window_minutes = ?
            ORDER BY bucket_start DESC LIMIT ?
            """,
            (content_id, window_minutes, max(1, limit)),
        ).fetchall()
    items = []
    for row in rows:
        item = row_dict(row)
        item["field_status"] = json_load(item.pop("field_status_json"), {})
        item["topics"] = json_load(item.pop("topics_json"), [])
        item["music"] = json_load(item.pop("music_json"), None)
        item["media_refs"] = json_load(item.pop("media_refs_json"), [])
        item["rights"] = json_load(item.pop("rights_json"), {})
        items.append(item)
    return items


def content_increment(
    content_id: str, *, field: str = "likes", window_minutes: int = 1440
) -> dict[str, Any]:
    """用最近两条相邻快照计算增量；不足两条时明确返回「等待增量」。"""
    if field not in COUNT_FIELDS:
        raise ValueError(f"不支持的计数字段：{field}")
    snapshots = list_snapshots(content_id, window_minutes=window_minutes, limit=2)
    if len(snapshots) < 2:
        return {
            "content_id": content_id,
            "field": field,
            "value": None,
            "status": "waiting_for_second_snapshot",
            "raw_delta": None,
        }
    latest, previous = snapshots[0], snapshots[1]
    result = snapshot_delta(latest.get(field), previous.get(field))
    result.update(
        {
            "content_id": content_id,
            "field": field,
            "from_bucket": previous["bucket_start"],
            "to_bucket": latest["bucket_start"],
        }
    )
    return result


def upsert_author(
    *,
    author_id: str,
    name: str = "",
    source: str = "spider_xhs",
    description: str = "",
    follower_count: Any = None,
    following_count: Any = None,
    note_count: Any = None,
    observed_at: Any = None,
) -> dict[str, Any]:
    moment = normalize_timestamp(observed_at if observed_at else utc_now(), "observed_at")
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO authors
            (author_id, name, source, description, follower_count,
             following_count, note_count, observed_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(author_id) DO UPDATE SET
                name = excluded.name,
                description = excluded.description,
                follower_count = COALESCE(excluded.follower_count, authors.follower_count),
                following_count = COALESCE(excluded.following_count, authors.following_count),
                note_count = COALESCE(excluded.note_count, authors.note_count),
                observed_at = excluded.observed_at
            """,
            (
                author_id,
                name,
                source,
                description,
                count_or_none(follower_count),
                count_or_none(following_count),
                count_or_none(note_count),
                moment,
            ),
        )
    return get_author(author_id)


def get_author(author_id: str) -> dict[str, Any]:
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM authors WHERE author_id = ?", (author_id,)
        ).fetchone()
    if not row:
        raise ValueError("作者不存在")
    return row_dict(row)


def save_author_snapshot(
    *,
    author_id: str,
    counts: dict[str, Any],
    source: str = "spider_xhs",
    run_id: str | None = None,
    captured_at: Any = None,
    window_minutes: int = 1440,
) -> dict[str, Any]:
    moment = normalize_timestamp(captured_at if captured_at else utc_now(), "captured_at")
    bucket = bucket_start(moment, window_minutes)
    fields = ("follower_count", "following_count", "note_count", "likes_total")
    statuses = field_status(counts, fields)
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT OR IGNORE INTO author_snapshots
            (author_id, window_minutes, bucket_start, source, run_id, follower_count,
             following_count, note_count, likes_total, field_status_json, captured_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                author_id,
                window_minutes,
                bucket,
                source,
                run_id,
                count_or_none(counts.get("follower_count")),
                count_or_none(counts.get("following_count")),
                count_or_none(counts.get("note_count")),
                count_or_none(counts.get("likes_total")),
                json_dump(statuses),
                moment,
            ),
        )
        created = cursor.rowcount == 1
    return {"created": created, "author_id": author_id, "bucket_start": bucket}


def count_rows(table: str) -> int:
    allowed = {
        "collection_runs",
        "raw_notes",
        "note_snapshots",
        "author_snapshots",
        "watch_targets",
        "collection_failures",
        "note_features",
        "trend_scores",
        "publish_outcomes",
    }
    if table not in allowed:
        raise ValueError(f"不允许统计的表：{table}")
    with connect() as conn:
        return int(conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0])
