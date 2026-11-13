#!/usr/bin/env python3
import argparse
import json
import re
import sqlite3
from collections import defaultdict
from pathlib import Path


PLATFORM_TERMS = {
    "xhs": ["小红书", "xhs", "笔记"],
    "douyin": ["抖音", "douyin"],
    "wechat_mp": ["微信公众号", "公众号"],
    "wechat_channels": ["微信视频号", "视频号"],
    "wechat_private": ["企微", "私域", "微信群", "朋友圈"],
}
STAGE_TERMS = {
    "title_hook": ["标题", "钩子", "开头", "前3秒"],
    "topic_planning": ["选题", "热点", "母题", "栏目"],
    "script_copy": ["正文", "文案", "脚本", "口播"],
    "publishing_distribution": ["发布", "推流", "推荐", "流量池", "算法", "ces", "cqs", "公式"],
    "analytics_review": ["复盘", "数据", "指标", "实验"],
    "risk_compliance": ["合规", "风险", "版权", "购买点赞", "购买评论", "刷量", "刷粉", "水军", "群控", "外挂"],
    "automation_workflow": ["自动化", "agent", "工作流", "幂等", "重试", "浏览器", "失败", "重复发布"],
    "knowledge_governance": ["rag", "知识库", "检索", "embedding", "切片"],
    "account_positioning": ["定位", "人设", "品牌声音"],
}


def detect(query, mapping, default):
    lower = query.lower()
    scores = [(sum(lower.count(x.lower()) for x in terms), key) for key, terms in mapping.items()]
    scores = [item for item in scores if item[0] > 0]
    return max(scores)[1] if scores else default


def safe_fts_query(query):
    tokens = set(x.lower() for x in re.findall(r"[A-Za-z0-9_-]{2,}", query))
    known_terms = set()
    for mapping in (PLATFORM_TERMS, STAGE_TERMS):
        for terms in mapping.values():
            for term in terms:
                if term.lower() in query.lower() and len(term) >= 2:
                    known_terms.add(term)
    tokens.update(known_terms)
    for segment in re.findall(r"[\u4e00-\u9fff]{3,}", query):
        if len(segment) <= 6:
            tokens.add(segment)
        else:
            tokens.update(segment[i : i + 3] for i in range(len(segment) - 2))
    ranked = sorted(tokens, key=lambda x: (x not in known_terms, -len(x), x))
    return " OR ".join(f'"{t}"' for t in ranked[:30]) or query


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", required=True)
    parser.add_argument("--top-k", type=int, default=6)
    parser.add_argument("--include-unverified", action="store_true")
    parser.add_argument("--use-vector", action="store_true")
    parser.add_argument("--model", default="BAAI/bge-m3")
    parser.add_argument("--collection", default="jichuang_ops_v1")
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    conn = sqlite3.connect(root / "data/hybrid_rag.sqlite")
    conn.row_factory = sqlite3.Row
    platform = detect(args.query, PLATFORM_TERMS, "platform_agnostic")
    stage = detect(args.query, STAGE_TERMS, "general")
    scores = defaultdict(float)

    fts_query = safe_fts_query(args.query)
    title_rows = conn.execute(
        "SELECT node_id, bm25(titles_fts) AS score FROM titles_fts WHERE titles_fts MATCH ? ORDER BY score LIMIT 12",
        (fts_query,),
    ).fetchall()
    routed_nodes = {row["node_id"] for row in title_rows}
    routed_chunks = set()
    if routed_nodes:
        placeholders = ",".join("?" for _ in routed_nodes)
        for row in conn.execute(f"SELECT chunk_ids FROM title_nodes WHERE node_id IN ({placeholders})", tuple(routed_nodes)):
            routed_chunks.update(json.loads(row["chunk_ids"]))

    if stage != "general":
        stage_like = f'%"{stage}"%'
        stage_rows = conn.execute(
            """
            SELECT chunk_id, title, title_path FROM chunks
            WHERE stages LIKE ? AND content_type != 'source_index'
            ORDER BY retrieval_boost DESC, source_start_line ASC LIMIT 120
            """,
            (stage_like,),
        ).fetchall()
        for rank, row in enumerate(stage_rows, start=1):
            path_text = (row["title"] + " " + row["title_path"]).lower()
            anchor_hits = sum(term.lower() in path_text for term in STAGE_TERMS.get(stage, []))
            query_terms = [term for term in STAGE_TERMS.get(stage, []) if term.lower() in args.query.lower()]
            leaf_hits = sum(term.lower() in row["title"].lower() for term in query_terms)
            scores[row["chunk_id"]] += (
                0.02
                + min(0.08, anchor_hits * 0.025)
                + min(0.08, leaf_hits * 0.05)
                + 1 / (120 + rank)
            )

    chunk_rows = conn.execute(
        "SELECT chunk_id, bm25(chunks_fts) AS score FROM chunks_fts WHERE chunks_fts MATCH ? ORDER BY score LIMIT 40",
        (fts_query,),
    ).fetchall()
    for rank, row in enumerate(chunk_rows, start=1):
        scores[row["chunk_id"]] += 1 / (60 + rank)
        if row["chunk_id"] in routed_chunks:
            scores[row["chunk_id"]] += 1 / 55

    if stage == "risk_compliance":
        safety_rows = conn.execute(
            """
            SELECT chunks_fts.chunk_id, bm25(chunks_fts) AS score
            FROM chunks_fts JOIN chunks ON chunks.chunk_id = chunks_fts.chunk_id
            WHERE chunks_fts MATCH ? AND chunks.status = 'blocked_reference'
            ORDER BY score LIMIT 20
            """,
            (fts_query,),
        ).fetchall()
        for rank, row in enumerate(safety_rows, start=1):
            scores[row["chunk_id"]] += 0.24 + 1 / (60 + rank)

    if args.include_unverified:
        unverified_rows = conn.execute(
            """
            SELECT chunks_fts.chunk_id, bm25(chunks_fts) AS score
            FROM chunks_fts JOIN chunks ON chunks.chunk_id = chunks_fts.chunk_id
            WHERE chunks_fts MATCH ? AND chunks.status = 'verification_required'
            ORDER BY score LIMIT 20
            """,
            (fts_query,),
        ).fetchall()
        for rank, row in enumerate(unverified_rows, start=1):
            scores[row["chunk_id"]] += 0.2 + 1 / (60 + rank)

    if args.use_vector:
        from qdrant_client import QdrantClient
        from sentence_transformers import SentenceTransformer

        model = SentenceTransformer(args.model, trust_remote_code=True)
        vector = model.encode([args.query], normalize_embeddings=True)[0].tolist()
        client = QdrantClient(path=str(root / "data/qdrant"))
        response = client.query_points(collection_name=args.collection, query=vector, limit=30, with_payload=True)
        for rank, point in enumerate(response.points, start=1):
            scores[point.payload["chunk_id"]] += 1 / (60 + rank)

    results = []
    for chunk_id, rrf in sorted(scores.items(), key=lambda x: x[1], reverse=True):
        row = conn.execute("SELECT * FROM chunks WHERE chunk_id = ?", (chunk_id,)).fetchone()
        if not row:
            continue
        if row["status"] == "historical_reference" and "历史" not in args.query:
            continue
        if row["status"] == "verification_required" and not args.include_unverified:
            continue
        if row["status"] == "blocked_reference" and stage != "risk_compliance":
            continue
        stages = json.loads(row["stages"])
        platforms = json.loads(row["platforms"])
        metadata_bonus = 0
        if stage in stages:
            metadata_bonus += 0.04
        if platform in platforms or "platform_agnostic" in platforms:
            metadata_bonus += 0.015
        if row["content_type"] == "source_index":
            metadata_bonus -= 0.06
        final_score = rrf + metadata_bonus + row["retrieval_boost"] * 0.01
        results.append(
            {
                "chunk_id": chunk_id,
                "score": round(final_score, 6),
                "title": row["title"],
                "title_path": json.loads(row["title_path"]),
                "status": row["status"],
                "requires_verification": bool(row["requires_verification"]),
                "source": {
                    "file": row["source_file"],
                    "lines": [row["source_start_line"], row["source_end_line"]],
                },
                "content": row["content"],
            }
        )
    results.sort(key=lambda x: x["score"], reverse=True)
    print(json.dumps({"query": args.query, "platform": platform, "stage": stage, "results": results[: args.top_k]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
