"""app.services.agent_ops.profile：agent.py 拆分实现（R14 纯搬移）。"""

from __future__ import annotations

from typing import Any, Callable
from app.db import connect, json_dump, json_load, row_dict, utc_now
from app.services.rag import rag_service
from app.services.agent_ops.signals import (
    save_signals,
)


def import_knowledge_as_signals(chunk_ids: list[str]) -> dict[str, Any]:
    """将知识库搜索结果导入为信号"""
    chunks = rag_service.get_chunks_by_ids(chunk_ids)
    if not chunks:
        raise ValueError("未找到对应的知识块")
    signals = []
    for chunk in chunks:
        signals.append({
            "source": "knowledge",
            "source_id": chunk["chunk_id"],
            "title": chunk["title"],
            "content": chunk["content"][:2000],
            "author": "",
            "url": f"知识库://{chunk['source_file']}#L{chunk['source_start_line']}-{chunk['source_end_line']}",
            "metrics": {
                "knowledge_status": chunk["status"],
                "stages": chunk["stages"],
                "platforms": chunk["platforms"],
            },
        })
    saved = save_signals(signals)
    return {"saved": saved, "total": len(signals)}


def suggest_profile(long_term_theme: str, audience: str) -> dict[str, Any]:
    """基于核心字段，用知识库RAG搜索自动补全其余字段的建议值"""
    if not long_term_theme.strip() or not audience.strip():
        raise ValueError("核心主题和目标人群不能为空")

    # 搜索知识库获取相关运营知识
    rag = rag_service.search(
        f"小红书运营策略，主题是{long_term_theme}，目标人群是{audience}",
        top_k=4,
    )

    # 从知识库搜索结果中提取关键信息
    knowledge_snippets = []
    for item in rag["results"][:3]:
        content = item["content"][:200]
        knowledge_snippets.append(content)

    # 生成90天目标建议
    ninety_day_goal = f"建立{long_term_theme}领域的专业影响力，持续吸引{audience}关注并形成互动习惯"
    if knowledge_snippets:
        # 从知识库中提取更具体的目标描述
        for snippet in knowledge_snippets:
            if any(kw in snippet for kw in ["目标", "结果", "指标", "增长"]):
                ninety_day_goal = f"建立{long_term_theme}领域的专业影响力，持续吸引{audience}关注并形成互动习惯。参考知识：{snippet[:80]}"
                break

    # 生成品牌声音建议
    brand_voice = f"专业可信、贴近{audience}的日常表达，避免过度包装"

    # 生成内容禁区建议
    content_boundaries = "不编造未经验证的数据和案例，不模仿竞品逐字搬运，不使用未经授权的图片素材"

    return {
        "ninety_day_goal": ninety_day_goal,
        "brand_voice": brand_voice,
        "content_boundaries": content_boundaries,
        "knowledge_refs": len(knowledge_snippets),
    }


def get_profile() -> dict[str, Any]:
    with connect() as conn:
        row = conn.execute("SELECT * FROM profiles WHERE id = 1").fetchone()
    result = row_dict(row)
    result["accounts"] = json_load(result["accounts"], [])
    return result


def save_profile(payload: dict[str, Any]) -> dict[str, Any]:
    with connect() as conn:
        conn.execute(
            """
            UPDATE profiles SET
                accounts = ?, long_term_theme = ?, audience = ?,
                ninety_day_goal = ?, capacity = ?, brand_voice = ?,
                content_boundaries = ?, updated_at = ?
            WHERE id = 1
            """,
            (
                json_dump(payload["accounts"]),
                payload["long_term_theme"],
                payload["audience"],
                payload["ninety_day_goal"],
                payload["capacity"],
                payload["brand_voice"],
                payload["content_boundaries"],
                utc_now(),
            ),
        )
    return get_profile()
