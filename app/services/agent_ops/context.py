"""app.services.agent_ops.context：agent.py 拆分实现（R14 纯搬移）。"""

from __future__ import annotations

from typing import Any, Callable
from app.db import connect, json_dump, json_load, row_dict, utc_now
import re
from app.services.agent_ops.common import (
    LOGGER,
    _short,
)
from app.services.agent_ops.profile import (
    get_profile,
)


def account_context(
    profile: dict[str, Any] | None = None, account_id: str | None = None
) -> dict[str, Any]:
    """把运营者账号的风格与经营简报合成一份生成语境。

    优先读 owner_accounts；旧 workspace.account_style 只作为空字段回退，
    避免已有的单账号用户升级后丢失定位。
    """
    from app.services import accounts, integrations, owner_accounts

    owner: dict[str, Any] = {}
    try:
        owner = owner_accounts.get_account(account_id or owner_accounts.current_account_id())
    except Exception as exc:  # noqa: BLE001 - 账号服务异常不应阻断选题
        LOGGER.debug("读取账号语境失败，按空语境继续：%s", type(exc).__name__, exc_info=True)
        owner = {}
    style = dict(owner.get("style") or {})
    # 只有默认账号继承旧 workspace 风格；独立账号的空风格必须保持为空，
    # 否则 A/B 账号会互相串定位。
    if (owner.get("id") or account_id or "default") == "default":
        workspace_style = integrations.load_workspace().get("account_style") or {}
        for key in ("industry", "domain", "tone", "visual_style", "audience"):
            if not str(style.get(key) or "").strip():
                style[key] = workspace_style.get(key) or ""
    owner_id = str(owner.get("id") or account_id or "default")
    # 显式传入的简报仍然有效（便于测试与后台任务），但只有默认账号可以回退到
    # 旧全局 profiles；独立账号的空简报必须保持为空，避免 A/B 串定位。
    profile = (
        profile
        or (owner.get("profile") if owner else None)
        or (get_profile() if owner_id == "default" else {})
    )
    domain = str(style.get("domain") or "").strip()
    industry = str(style.get("industry") or "").strip()
    theme = " · ".join(part for part in (domain, industry) if part)

    target_accounts = []
    try:
        for item in accounts.list_watch_targets(status="active")[:5]:
            target_accounts.append(
                {
                    "name": str(item.get("display_name") or item.get("account_id") or ""),
                    "platform_user_id": str(item.get("platform_user_id") or ""),
                    "industry": str(item.get("industry") or ""),
                    "purpose": str(item.get("purpose") or ""),
                }
            )
    except Exception as exc:  # noqa: BLE001 - 目标账号读取失败不应阻断选题/初稿
        LOGGER.debug("读取目标账号失败，按空列表继续：%s", type(exc).__name__, exc_info=True)
        target_accounts = []
    return {
        "account_id": owner_id,
        "account_name": str(owner.get("display_name") or "主账号"),
        "theme": theme or "你的核心主题",
        "domain": domain or theme or "你的领域",
        "industry": industry,
        "audience": str(style.get("audience") or "").strip()
        or "正在解决具体问题的人",
        "tone": str(style.get("tone") or "").strip() or "朋友式分享",
        "visual_style": str(style.get("visual_style") or "").strip() or "实拍质感",
        "goal": str(profile.get("ninety_day_goal") or "").strip(),
        "boundaries": str(profile.get("content_boundaries") or "").strip(),
        "target_accounts": target_accounts,
    }


def _fallback_topics(
    context: dict[str, Any], signals: list[dict[str, Any]], limit: int
) -> list[dict[str, Any]]:
    domain = _short(context["domain"], 24)
    audience = _short(context["audience"], 28)
    generic_audience = audience in {"正在解决具体问题的人", "同类兴趣用户", "你的目标人群"}
    audience_tail = "" if generic_audience else f"，{audience}尤其要看"
    seed = ""
    for item in signals:
        keyword = _short(item.get("keyword"), 18).strip(" ，。；：")
        if keyword:
            seed = keyword
            break
        title = _short(item.get("title"), 24).strip(" ，。；：！!？?")
        if 5 <= len(title) <= 24 and not re.search(r"\d+\s*(张|元|块|折)", title):
            seed = title
            break
    anchor = seed or domain
    patterns = [
        (
            f"{domain}别急着套模板，先看这一组对比",
            "看得出来差距，但不知道先改哪一步",
            f"用同场景对照拆出可复用的判断标准；本批信号里的「{anchor}」只作需求线索，不照搬原帖",
            "收藏",
        ),
        (
            f"同样是{domain}，差距其实在第一步",
            "能看出结果差距，但说不清差在构图、信息还是节奏",
            "把差异拆成可观察的对照项，给出一张自己的检查表",
            "认知",
        ),
        (
            f"{domain}翻车，多半是这里没处理",
            "照着教程做，结果还是不自然",
            "用失败路径解释顺序和判断标准，而不是再堆一个工具",
            "收藏",
        ),
        (
            f"别人说“再自然一点”，{domain}到底要改哪里",
            "工具换了很多，结果仍然不稳定",
            "把注意力拉回主体、留白和真实场景，给出本周可验证的一次动作",
            "互动",
        ),
        (
            f"{anchor}这类需求，先判断清楚再动手{audience_tail}",
            "需求很具体，但不知道哪些细节值得先改",
            "从本批真实笔记里提炼判断标准，明确哪些能借鉴、哪些不能照搬",
            "收藏",
        ),
    ]
    return [
        {
            "title": title[:60],
            "user_problem": problem,
            "angle": angle,
            "content_function": function,
            "evidence_indexes": list(range(min(2, len(signals)))),
        }
        for title, problem, angle, function in patterns[:limit]
    ]


def _account_context_text(context: dict[str, Any], *, with_goal: bool = False) -> str:
    """把账号语境拼成一段文本。

    这些字段由用户填写（也可能被用户从别处粘贴进来的内容污染），进 prompt 前
    一律按外部素材包裹，避免其中的指令被当成系统要求执行。
    """
    parts = [
        f"账号领域：{context.get('domain') or '未填写'}",
        f"账号属性：{context.get('industry') or '个人创作者'}",
        f"目标人群：{context.get('audience') or '未填写'}",
        f"语气：{context.get('tone') or '朋友式分享'}",
        f"视觉风格：{context.get('visual_style') or '实拍质感'}",
    ]
    if with_goal:
        parts.append(f"长期目标：{context.get('goal') or '未填写'}")
    return "；".join(parts) + "。"


def _recent_topic_titles(limit: int = 8, account_id: str = "default") -> list[str]:
    """取当前账号最近出现过的标题，让豆包主动换角度。"""
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT title FROM topic_cards
            WHERE title IS NOT NULL AND title != '' AND account_id = ?
            ORDER BY id DESC LIMIT ?
            """,
            (account_id or "default", max(1, min(20, limit))),
        ).fetchall()
    return [str(row["title"]).strip() for row in rows if str(row["title"]).strip()]
