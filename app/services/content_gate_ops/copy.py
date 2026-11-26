"""查重：内容指纹、历史标题/正文观察、shingle 相似度与结构比对。"""

from __future__ import annotations

from pathlib import Path
from typing import Any
import hashlib
import re

from app.db import connect, row_dict
from app.services.normalize import COPY_GUARD_VERSION, make_excerpt, normalize_text, shingles, structure_signature, tag_signature, text_sha256
from app.services.content_gate_ops.assets import _safe_size
from app.services.content_gate_ops.config import BLOCK, COPY_EVIDENCE_LIMIT, COPY_LEVEL_BODY, COPY_LEVEL_LABELS, COPY_LEVEL_SIMILARITY, COPY_LEVEL_STRUCTURE, COPY_LEVEL_TAGS, COPY_LEVEL_TITLE, COPY_MIN_SIMILARITY_CHARS, COPY_MIN_STRUCTURE_CHARS, COPY_OBSERVED_LIMIT, COPY_SHINGLE_SIZE, COPY_SIMILARITY_BLOCK, COPY_SIMILARITY_WARN, COPY_TAG_JACCARD, COPY_TAG_MIN_COUNT, INSUFFICIENT, PASS, WARN, _HASHTAG_PATTERN

def compute_content_hash(
    *, title: str, body: str, version_id: int | None, assets: list[Path]
) -> str:
    """点击发布前记录的内容哈希：标题 + 正文 + 版本 + 素材清单。"""
    digest = hashlib.sha256()
    digest.update((title or "").strip().encode("utf-8"))
    digest.update(b"\x00")
    digest.update((body or "").strip().encode("utf-8"))
    digest.update(b"\x00")
    digest.update(str(version_id if version_id is not None else "").encode("utf-8"))
    for path in assets:
        digest.update(b"\x00")
        digest.update(path.name.encode("utf-8"))
        digest.update(str(_safe_size(path)).encode("utf-8"))
    return digest.hexdigest()

def _observed_titles_and_bodies(
    limit: int = COPY_OBSERVED_LIMIT,
) -> tuple[set[str], dict[str, dict[str, Any]]]:
    """读取被观察内容的标题与正文指纹（真正读取 note_snapshots 的正文列）。

    - titles：规范化后的标题集合，用于快速判断标题是否重复；
    - bodies：content_id → 该内容最新一条快照的标题/正文指纹与来源信息
      （author_id、captured_at、source、source_tier），命中时可直接审计来源。

    同一个 content_id 在多个时间窗/分桶会有多条快照，这里只取最新一条，
    避免同一来源被重复计成多条命中。
    """
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT s.content_id, s.author_id, s.source, s.source_tier,
                   s.captured_at, s.title, s.title_sha256, s.body_excerpt,
                   s.body_sha256, s.tag_signature, s.structure_signature
            FROM note_snapshots AS s
            WHERE s.rowid = (
                SELECT t.rowid FROM note_snapshots AS t
                WHERE t.content_id = s.content_id
                ORDER BY t.captured_at DESC, t.bucket_start DESC
                LIMIT 1
            )
            ORDER BY s.captured_at DESC
            LIMIT ?
            """,
            (max(1, int(limit)),),
        ).fetchall()
    titles: set[str] = set()
    bodies: dict[str, dict[str, Any]] = {}
    for row in rows:
        record = row_dict(row)
        record["title_norm"] = normalize_text(record.get("title"))
        # 历史快照可能没有 title_sha256：用规范化标题现算，避免退化成永远不命中。
        record["title_sha"] = record.get("title_sha256") or (
            text_sha256(record.get("title")) or None
        )
        if record["title_norm"]:
            titles.add(record["title_norm"])
        bodies[str(record["content_id"])] = record
    return titles, bodies

def _jaccard(left: set[str], right: set[str]) -> float:
    """Jaccard 相似度；任一侧为空时返回 0.0（没有证据不下相似结论）。"""
    if not left or not right:
        return 0.0
    union = left | right
    return round(len(left & right) / len(union), 4) if union else 0.0

def _copy_hit(
    level: str,
    severity: str,
    record: dict[str, Any],
    *,
    score: float | None = None,
) -> dict[str, Any]:
    """一条可审计的复制命中：命中类型、严重级别、来源内容与采集时间。"""
    item: dict[str, Any] = {
        "level": level,
        "level_label": COPY_LEVEL_LABELS[level],
        "severity": severity,
        "content_id": str(record.get("content_id") or ""),
        "author_id": str(record.get("author_id") or ""),
        "captured_at": str(record.get("captured_at") or ""),
        "source": str(record.get("source") or ""),
        "source_tier": str(record.get("source_tier") or ""),
    }
    if score is not None:
        item["score"] = score
    return item

def _content_tags(packet: dict[str, Any], title: str, body: str) -> list[str]:
    """候选内容的标签集合：优先取生成包里的显式标签，其次解析正文 #话题#。

    内容任务表没有独立标签列，只能从生成包与正文推导；推导不到时返回空
    列表，由闸门标注「标签层级跳过」，绝不补默认标签来假装做过比对。
    """
    tags: list[str] = []
    for key in ("tags", "topics", "hashtags"):
        raw = packet.get(key) if isinstance(packet, dict) else None
        if isinstance(raw, list):
            tags.extend(str(item).strip() for item in raw if str(item).strip())
    for match in _HASHTAG_PATTERN.finditer(f"{title}\n{body}"):
        tags.append(match.group(1))
    return tags

def _hit_sources(hits: list[dict[str, Any]]) -> list[str]:
    """按命中顺序去重列出来源：content_id（author_id），便于人工追溯。"""
    sources: list[str] = []
    for item in hits:
        label = item["content_id"] or "(未知来源)"
        if item["author_id"]:
            label += f"（author {item['author_id']}）"
        if label not in sources:
            sources.append(label)
    return sources

def _copy_detail(
    *,
    hits: list[dict[str, Any]],
    observed: dict[str, Any],
    insufficient_reasons: list[str],
    skipped_levels: list[str],
) -> str:
    """把检测结论压成一行可读明细，供前端与审计日志直接展示。"""
    parts = [
        f"rule_version={COPY_GUARD_VERSION}",
        f"对照 {observed['count']} 条被观察内容",
    ]
    if hits:
        counters: dict[str, int] = {}
        for item in hits:
            counters[item["level_label"]] = counters.get(item["level_label"], 0) + 1
        parts.append(
            "命中：" + "、".join(f"{label}×{count}" for label, count in counters.items())
        )
        sources = _hit_sources(hits)
        listed = "、".join(sources[:COPY_EVIDENCE_LIMIT])
        if len(sources) > COPY_EVIDENCE_LIMIT:
            listed += f" 等 {len(sources)} 条"
        parts.append(f"来源：{listed}")
        parts.append("级别：" + "/".join(sorted({item["severity"] for item in hits})))
    else:
        parts.append("未命中标题/正文/相似/标签/结构任一规则")
    if skipped_levels:
        parts.append(
            "跳过：" + "、".join(COPY_LEVEL_LABELS[level] for level in skipped_levels)
        )
    if insufficient_reasons:
        parts.append(
            "检测数据不足（insufficient，不等于通过）：" + "；".join(insufficient_reasons)
        )
    return "；".join(parts)

def detect_copy(
    *,
    title: str,
    body: str,
    tags: list[str] | None = None,
    limit: int = COPY_OBSERVED_LIMIT,
) -> dict[str, Any]:
    """五级复制检测：标题 / 正文 / 长句相似 / 标签 / 结构。

    只做「比对与报告」，绝不改写文案；是否阻断由 severity 决定（a、b 与
    高相似 c 级 block；d、e 级 warn）。正文缺失时 data_status=insufficient，
    不会被当成「通过」。
    """
    titles, records = _observed_titles_and_bodies(limit)
    title_norm = normalize_text(title)
    body_norm = normalize_text(body)
    title_sha = text_sha256(title) if title_norm else ""
    body_sha = text_sha256(body) if body_norm else ""
    # 两侧都用摘要片段做相似度：长文搬运不会因长度差被稀释。
    candidate_excerpt = make_excerpt(body) if body_norm else ""
    candidate_shingles = (
        shingles(candidate_excerpt)
        if len(body_norm) >= COPY_MIN_SIMILARITY_CHARS
        else set()
    )
    candidate_tag_set = set(filter(None, tag_signature(tags).split("|")))
    signature = structure_signature(body)
    # 单段内容的结构信息量太低（p1），不参与结构比对，避免普遍误报。
    candidate_structure = (
        signature
        if len(body_norm) >= COPY_MIN_STRUCTURE_CHARS
        and not signature.startswith("v1:p1:")
        else ""
    )

    hits: list[dict[str, Any]] = []
    title_matched = bool(title_norm) and title_norm in titles
    for record in records.values():
        title_hit = False
        if title_matched and (
            (title_sha and record.get("title_sha") == title_sha)
            or record.get("title_norm") == title_norm
        ):
            hits.append(_copy_hit(COPY_LEVEL_TITLE, BLOCK, record))
            title_hit = True

        body_hit = False
        record_body_sha = str(record.get("body_sha256") or "")
        record_excerpt = str(record.get("body_excerpt") or "")
        if body_sha and record_body_sha and body_sha == record_body_sha:
            hits.append(_copy_hit(COPY_LEVEL_BODY, BLOCK, record))
            body_hit = True
        elif candidate_shingles and record_excerpt:
            similarity = _jaccard(candidate_shingles, shingles(record_excerpt))
            if similarity >= COPY_SIMILARITY_WARN:
                severity = BLOCK if similarity >= COPY_SIMILARITY_BLOCK else WARN
                hits.append(
                    _copy_hit(COPY_LEVEL_SIMILARITY, severity, record, score=similarity)
                )
                body_hit = True

        record_tag_set = set(
            filter(None, str(record.get("tag_signature") or "").split("|"))
        )
        if (
            len(candidate_tag_set) >= COPY_TAG_MIN_COUNT
            and len(record_tag_set) >= COPY_TAG_MIN_COUNT
        ):
            overlap = _jaccard(candidate_tag_set, record_tag_set)
            if overlap >= COPY_TAG_JACCARD:
                hits.append(_copy_hit(COPY_LEVEL_TAGS, WARN, record, score=overlap))

        # e 级只在「标题/正文均不相似」时提示，避免与更严重的命中重复计数。
        if (
            candidate_structure
            and str(record.get("structure_signature") or "") == candidate_structure
            and not (title_hit or body_hit)
        ):
            hits.append(_copy_hit(COPY_LEVEL_STRUCTURE, WARN, record))

    blocking = [item for item in hits if item["severity"] == BLOCK]
    warnings = [item for item in hits if item["severity"] == WARN]

    insufficient_reasons: list[str] = []
    if not body_norm:
        insufficient_reasons.append("当前内容正文为空，正文/标签/结构层级无法比对")
    elif not records:
        insufficient_reasons.append("尚无被观察内容快照，复制检测没有对照样本")
    elif not any(
        record.get("body_sha256") or record.get("body_excerpt")
        for record in records.values()
    ):
        insufficient_reasons.append("被观察内容都没有正文指纹（历史快照），正文层级无法比对")

    skipped_levels: list[str] = []
    if not candidate_tag_set:
        skipped_levels.append(COPY_LEVEL_TAGS)
    if not candidate_structure:
        skipped_levels.append(COPY_LEVEL_STRUCTURE)

    if blocking:
        status = BLOCK
    elif warnings:
        status = WARN
    elif insufficient_reasons:
        status = INSUFFICIENT
    else:
        status = PASS

    observed = {
        "count": len(records),
        # 有正文可比对：有精确哈希或摘要片段其一即可。
        "with_body": sum(
            1
            for record in records.values()
            if record.get("body_sha256") or record.get("body_excerpt")
        ),
        "titles": len(titles),
    }
    counts: dict[str, int] = {}
    for item in hits:
        counts[item["level"]] = counts.get(item["level"], 0) + 1

    return {
        "rule_version": COPY_GUARD_VERSION,
        "status": status,
        "data_status": INSUFFICIENT if insufficient_reasons else "ok",
        "insufficient_reasons": insufficient_reasons,
        "skipped_levels": skipped_levels,
        "hits": hits,
        "blocking": blocking,
        "warnings": warnings,
        "source_ids": sorted(
            {item["content_id"] for item in hits if item["content_id"]}
        ),
        "counts": counts,
        "observed": observed,
        "thresholds": {
            "shingle_size": COPY_SHINGLE_SIZE,
            "similarity_block": COPY_SIMILARITY_BLOCK,
            "similarity_warn": COPY_SIMILARITY_WARN,
            "tag_jaccard": COPY_TAG_JACCARD,
            "tag_min_count": COPY_TAG_MIN_COUNT,
            "min_similarity_chars": COPY_MIN_SIMILARITY_CHARS,
            "min_structure_chars": COPY_MIN_STRUCTURE_CHARS,
        },
        "detail": _copy_detail(
            hits=hits,
            observed=observed,
            insufficient_reasons=insufficient_reasons,
            skipped_levels=skipped_levels,
        ),
    }

def _boundary_tokens(text: str) -> list[str]:
    tokens: list[str] = []
    for chunk in re.split(r"[、,，;；\n]", text or ""):
        clean = chunk.strip()
        if not clean:
            continue
        for prefix in ("禁止", "不要", "避免", "不得"):
            if clean.startswith(prefix):
                token = clean[len(prefix) :].lstrip("：:").strip()
                if token:
                    tokens.append(token)
    return tokens
