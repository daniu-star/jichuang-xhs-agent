from __future__ import annotations

import json
import re
import sqlite3
from collections import defaultdict
from typing import Any

from app.config import settings
from app.db import connect, json_dump, utc_now


PLATFORM_TERMS = {
    "xhs": ["小红书", "xhs", "笔记"],
    "platform_agnostic": [],
}
STAGE_TERMS = {
    "title_hook": ["标题", "钩子", "开头", "前3秒"],
    "topic_planning": ["选题", "热点", "母题", "栏目"],
    "script_copy": ["正文", "文案", "脚本", "口播", "图文"],
    "publishing_distribution": ["发布", "推流", "推荐", "搜索流量"],
    "analytics_review": ["复盘", "数据", "指标", "实验"],
    "risk_compliance": ["合规", "风险", "版权", "隐私", "审核"],
    "automation_workflow": ["自动化", "agent", "工作流", "幂等", "重试"],
    "account_positioning": ["定位", "人设", "品牌声音"],
    "general": [],
}


def _detect(query: str, mapping: dict[str, list[str]], default: str) -> str:
    lower = query.lower()
    matches = [
        (sum(lower.count(term.lower()) for term in terms), key)
        for key, terms in mapping.items()
    ]
    matches = [item for item in matches if item[0] > 0]
    return max(matches)[1] if matches else default


def _safe_fts_query(query: str) -> str:
    tokens = {x.lower() for x in re.findall(r"[A-Za-z0-9_-]{2,}", query)}
    known: set[str] = set()
    for mapping in (PLATFORM_TERMS, STAGE_TERMS):
        for terms in mapping.values():
            for term in terms:
                if term.lower() in query.lower() and len(term) >= 2:
                    known.add(term)
    tokens.update(known)
    for segment in re.findall(r"[\u4e00-\u9fff]{3,}", query):
        if len(segment) <= 6:
            tokens.add(segment)
        else:
            tokens.update(segment[i : i + 3] for i in range(len(segment) - 2))
    ranked = sorted(tokens, key=lambda value: (value not in known, -len(value), value))
    return " OR ".join(f'"{term}"' for term in ranked[:30]) or f'"{query}"'


class RagService:
    def health(self) -> dict[str, Any]:
        if not settings.knowledge_db.exists():
            return {"ready": False, "reason": "知识库数据库不存在"}
        with sqlite3.connect(settings.knowledge_db) as conn:
            chunks = conn.execute("SELECT count(*) FROM chunks").fetchone()[0]
            titles = conn.execute("SELECT count(*) FROM title_nodes").fetchone()[0]
            version_row = conn.execute(
                "SELECT value FROM metadata WHERE key IN ('version', 'schema_version') LIMIT 1"
            ).fetchone()
        return {
            "ready": True,
            "chunks": chunks,
            "title_nodes": titles,
            "version": version_row[0] if version_row else "V1.0",
            "mode": "标题目录 + SQLite FTS5 + RRF；向量索引未构建时自动降级",
        }

    def search(
        self, query: str, top_k: int = 6, include_unverified: bool = False
    ) -> dict[str, Any]:
        if not settings.knowledge_db.exists():
            raise FileNotFoundError("知识库数据库不存在")
        platform = _detect(query, PLATFORM_TERMS, "xhs")
        stage = _detect(query, STAGE_TERMS, "general")
        scores: defaultdict[str, float] = defaultdict(float)
        fts_query = _safe_fts_query(query)
        conn = sqlite3.connect(settings.knowledge_db)
        conn.row_factory = sqlite3.Row
        try:
            title_rows = conn.execute(
                """
                SELECT node_id, bm25(titles_fts) AS score
                FROM titles_fts WHERE titles_fts MATCH ?
                ORDER BY score LIMIT 12
                """,
                (fts_query,),
            ).fetchall()
            routed_nodes = {row["node_id"] for row in title_rows}
            routed_chunks: set[str] = set()
            if routed_nodes:
                marks = ",".join("?" for _ in routed_nodes)
                for row in conn.execute(
                    f"SELECT chunk_ids FROM title_nodes WHERE node_id IN ({marks})",
                    tuple(routed_nodes),
                ):
                    routed_chunks.update(json.loads(row["chunk_ids"]))

            fts_rows = conn.execute(
                """
                SELECT chunk_id, bm25(chunks_fts) AS score
                FROM chunks_fts WHERE chunks_fts MATCH ?
                ORDER BY score LIMIT 48
                """,
                (fts_query,),
            ).fetchall()
            for rank, row in enumerate(fts_rows, 1):
                scores[row["chunk_id"]] += 1 / (60 + rank)
                if row["chunk_id"] in routed_chunks:
                    scores[row["chunk_id"]] += 1 / 55

            if stage != "general":
                rows = conn.execute(
                    """
                    SELECT chunk_id FROM chunks
                    WHERE stages LIKE ? AND content_type != 'source_index'
                    ORDER BY retrieval_boost DESC LIMIT 100
                    """,
                    (f'%"{stage}"%',),
                ).fetchall()
                for rank, row in enumerate(rows, 1):
                    scores[row["chunk_id"]] += 0.02 + 1 / (120 + rank)

            results: list[dict[str, Any]] = []
            for chunk_id, score in sorted(
                scores.items(), key=lambda item: item[1], reverse=True
            ):
                row = conn.execute(
                    "SELECT * FROM chunks WHERE chunk_id = ?", (chunk_id,)
                ).fetchone()
                if not row:
                    continue
                status = row["status"]
                if status == "historical_reference" and "历史" not in query:
                    continue
                if status == "verification_required" and not include_unverified:
                    continue
                if status == "blocked_reference" and stage != "risk_compliance":
                    continue
                stages = json.loads(row["stages"])
                platforms = json.loads(row["platforms"])
                final = score
                if stage in stages:
                    final += 0.04
                if platform in platforms or "platform_agnostic" in platforms:
                    final += 0.015
                final += row["retrieval_boost"] * 0.01
                results.append(
                    {
                        "chunk_id": chunk_id,
                        "score": round(final, 6),
                        "title": row["title"],
                        "title_path": json.loads(row["title_path"]),
                        "status": status,
                        "requires_verification": bool(row["requires_verification"]),
                        "source": {
                            "file": row["source_file"],
                            "lines": [row["source_start_line"], row["source_end_line"]],
                        },
                        "content": row["content"],
                    }
                )
            results.sort(key=lambda item: item["score"], reverse=True)
            results = results[:top_k]
        finally:
            conn.close()

        with connect() as app_conn:
            app_conn.execute(
                """
                INSERT INTO retrieval_traces
                (query, platform, stage, result_ids, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    query,
                    platform,
                    stage,
                    json_dump([item["chunk_id"] for item in results]),
                    utc_now(),
                ),
            )
        return {
            "query": query,
            "platform": platform,
            "stage": stage,
            "results": results,
            "trace": {
                "fts_query": fts_query,
                "title_nodes": len(routed_nodes),
                "policy": "active 默认；待核验需显式开启；风险知识仅用于合规任务",
            },
        }

    def get_chunks_by_ids(self, chunk_ids: list[str]) -> list[dict[str, Any]]:
        """根据chunk_id列表获取知识块详情，用于导入为信号"""
        if not settings.knowledge_db.exists():
            raise FileNotFoundError("知识库数据库不存在")
        conn = sqlite3.connect(settings.knowledge_db)
        conn.row_factory = sqlite3.Row
        try:
            marks = ",".join("?" for _ in chunk_ids)
            rows = conn.execute(
                f"SELECT * FROM chunks WHERE chunk_id IN ({marks})",
                tuple(chunk_ids),
            ).fetchall()
            result = []
            for row in rows:
                result.append({
                    "chunk_id": row["chunk_id"],
                    "title": row["title"],
                    "title_path": json.loads(row["title_path"]),
                    "content": row["content"],
                    "status": row["status"],
                    "stages": json.loads(row["stages"]),
                    "platforms": json.loads(row["platforms"]),
                    "source_file": row["source_file"],
                    "source_start_line": row["source_start_line"],
                    "source_end_line": row["source_end_line"],
                })
            return result
        finally:
            conn.close()


rag_service = RagService()

