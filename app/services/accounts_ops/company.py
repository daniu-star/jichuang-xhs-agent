"""对比分析：与公司内容/目标账号的差异。"""

from __future__ import annotations

from typing import Any

from app.db import connect
from app.services.accounts_ops.analytics import account_summary
from app.services.accounts_ops.config import PROFILE_VERSION
from app.services.accounts_ops.proposals import _load_profile

# --- 3-04 对比分析 ---------------------------------------------------------


def _company_texts(limit: int = 100) -> list[str]:
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT selected_title AS title FROM content_jobs
            ORDER BY id DESC LIMIT ?
            """,
            (limit,),
        ).fetchall()
        topics = conn.execute(
            "SELECT title FROM topic_cards ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    texts = [row["title"] for row in rows if row["title"]]
    texts.extend(row["title"] for row in topics if row["title"])
    return texts

def compare_with_company(account_id: str, days: int = 30) -> dict[str, Any]:
    summary = account_summary(account_id, days=days)
    profile = _load_profile()
    company_texts = _company_texts()
    account_topics = [
        item["topic"] for item in summary["topic_distribution"]["items"]
    ]
    covered = [topic for topic in account_topics if any(topic in text for text in company_texts)]
    gaps = [topic for topic in account_topics if topic not in covered]

    company_capabilities: list[str] = []
    if profile.get("long_term_theme"):
        company_capabilities.append(f"长期主题：{profile['long_term_theme']}")
    if profile.get("brand_voice"):
        company_capabilities.append(f"品牌语气已定义：{profile['brand_voice']}")
    if profile.get("content_boundaries"):
        company_capabilities.append(f"内容边界已定义：{profile['content_boundaries']}")
    if profile.get("capacity"):
        company_capabilities.append(f"产能：{profile['capacity']}")

    same_points = [
        f"共同话题：{topic}" for topic in covered[:5]
    ]
    differences: list[str] = []
    if summary["type_ratio"]["video_share"] is not None:
        differences.append(
            f"图文/视频结构：目标账号视频占比 {summary['type_ratio']['video_share']}"
        )
    if summary["publish_frequency"]["notes_per_day"] is not None:
        differences.append(
            f"发布频率：目标账号约 {summary['publish_frequency']['notes_per_day']} 条/天（按采集窗口）"
        )
    if summary["title_profile"]["avg_length"] is not None:
        differences.append(f"标题平均长度：目标账号 {summary['title_profile']['avg_length']} 字")
    if summary["publish_hours"]["top_hours"]:
        differences.append(f"高频发布时段：{summary['publish_hours']['top_hours']}")

    borrowable: list[str] = []
    if summary["title_profile"]["opening_distribution"]:
        top_opening = max(
            summary["title_profile"]["opening_distribution"].items(), key=lambda kv: kv[1]
        )
        borrowable.append(f"可借鉴的开头方式：{top_opening[0]}（占 {top_opening[1]} 条）")
    if summary["content_functions"]["distribution"]:
        top_function = max(summary["content_functions"]["distribution"].items(), key=lambda kv: kv[1])
        borrowable.append(f"可借鉴的内容功能：{top_function[0]}")
    if summary["tag_cooccurrence"]["items"]:
        pair = summary["tag_cooccurrence"]["items"][0]["pair"]
        borrowable.append(f"可借鉴的标签组合思路：{pair[0]} × {pair[1]}")
    if summary["publish_hours"]["top_hours"]:
        borrowable.append(f"可借鉴的发布时段：{summary['publish_hours']['top_hours'][:2]}")

    not_transferable: list[str] = [
        "原文、图片与音乐一律不迁移，只能作为结构参考",
    ]
    if summary["type_ratio"]["video_share"] and summary["type_ratio"]["video_share"] > 0.5:
        not_transferable.append("对方以视频为主，公司账号若无视频产能则不适合直接迁移")
    if summary.get("industry") and profile.get("content_boundaries"):
        not_transferable.append("对方赛道与公司内容边界可能冲突，需逐条核对")
    not_transferable.append("对方账号的人设与语气属于其自身资产，不能复制")

    opportunities: list[str] = []
    for topic in gaps[:3]:
        opportunities.append(
            f"「{topic}」在目标账号高频出现，但公司选题库尚未覆盖，可做差异化角度"
        )
    if not opportunities and gaps:
        opportunities.append("选题覆盖度暂时领先，可转向内容深度与形式差异")
    if not gaps and not opportunities:
        opportunities.append("对比样本不足，先补足目标账号快照再判断机会点")

    return {
        "account_id": account_id,
        "profile_version": PROFILE_VERSION,
        "baseline": {
            "account_sample_size": summary["sample_size"],
            "company_text_sample_size": len(company_texts),
            "window_days": days,
        },
        "same_points": same_points,
        "differences": differences,
        "borrowable": borrowable,
        "not_transferable": not_transferable,
        "company_capabilities": company_capabilities,
        "company_gaps": gaps,
        "differentiation_opportunities": opportunities,
        "note": "输出重点是差异化机会，不是复制清单；公司账号已有能力不会被覆盖",
    }
