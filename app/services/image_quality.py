"""逐张生成图的质量评估：用 VLM 对角色、真实感、文字和伪 UI 做 rubric。"""
from __future__ import annotations

import json
import re
from typing import Any

from app.db import utc_now
from app.services import asset_sets, integrations

ROLE_LABELS = {
    "cover": "封面：第一眼交代主题，人物与环境都要出现，不能只是换表情自拍",
    "result": "结果：展示处理后的成片，人物侧身或低头，不看镜头",
    "detail": "细节：局部或屏幕细节，画面主体不是一张完整自拍脸",
    "detail2": "细节二：另一个使用场景或局部，避免与上一张重复",
    "detail3": "细节三：手机/软件界面局部，避免眼妆和美妆产品",
    "process": "过程：操作中的手部或工作台，体现步骤感",
    "compare": "对比：同一人物、同一机位的前后对比，不伪造夸大",
    "checklist": "清单：信息图或步骤卡，文字少而清楚",
    "cta": "收尾：大远景/环境空镜，大面积留白，人物不超过三分之一",
}
QUALITY_FIELDS = (
    ("role_fit", "角色符合"),
    ("realism", "真实感"),
    ("text_accuracy", "文字准确"),
    ("no_repeat_selfie", "无重复自拍"),
    ("no_fake_ui", "无伪 UI"),
)
DEFAULT_ISSUES = ("角色不清", "AI 塑料感", "文字错误", "重复自拍", "伪造界面")


def _prompt(job: dict[str, Any], asset: dict[str, Any]) -> str:
    role = str(asset.get("role") or "")
    expected = ROLE_LABELS.get(role, "按内容任务生成的小红书配图")
    title = str(job.get("selected_title") or job.get("title") or "")
    body = str(job.get("body") or "")[:500]
    return (
        "评审这张 AI 生成的小红书配图，只根据画面可见内容打分，不要客气。\n"
        f"任务标题：{title}\n正文核心：{body}\n"
        f"本张角色要求：{expected}\n"
        "请返回严格 JSON（不要 Markdown）："
        "role_fit（0-100，是否符合角色要求）、"
        "realism（0-100，是否像真实手机摄影，皮肤/手指/屏幕是否自然）、"
        "text_accuracy（0-100，画面中文字是否清楚正确；没有文字给 100）、"
        "no_repeat_selfie（0-100，是否避免重复正面自拍）、"
        "no_fake_ui（0-100，是否没有伪造聊天/订单/收益界面）、"
        "issues（最多 3 条具体问题）、"
        "summary（30 字内结论）。"
    )


def _parse(text: str) -> dict[str, Any]:
    raw = (text or "").strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)
    try:
        data = json.loads(raw)
    except ValueError:
        match = re.search(r"\{.*\}", raw, re.S)
        data = json.loads(match.group(0)) if match else {}
    if not isinstance(data, dict):
        data = {}
    result: dict[str, Any] = {}
    for key, _ in QUALITY_FIELDS:
        try:
            score = int(float(data.get(key) if data.get(key) is not None else 60))
        except (TypeError, ValueError):
            score = 60
        result[key] = max(0, min(100, score))
    issues = data.get("issues")
    if isinstance(issues, list):
        issues = [str(item).strip() for item in issues if str(item).strip()]
    else:
        issues = [str(issues).strip()] if issues else []
    result["issues"] = issues[:3]
    result["summary"] = str(data.get("summary") or "")[:80]
    if not data:
        result["issues"] = ["模型没有返回可解析评分"]
        result["summary"] = "评分失败，请重试"
    scores = [result[key] for key, _ in QUALITY_FIELDS]
    result["score"] = int(round(sum(scores) / len(scores)))
    return result


def evaluate_asset(job_id: int, asset_id: int) -> dict[str, Any]:
    from app.services.agent import get_job

    job = get_job(job_id)
    asset = asset_sets.get_asset(job_id, asset_id)
    if asset is None:
        raise ValueError("图片不存在")
    result = integrations.analyze_image(
        asset["name"], _prompt(job, asset), job_id=job_id, timeout=240
    )
    quality = _parse(str(result.get("analysis") or ""))
    quality["evaluated_at"] = utc_now()
    updated = asset_sets.update_quality(
        job_id,
        asset_id,
        quality_score=int(quality["score"]),
        quality_json=quality,
    )
    return {"asset": updated, "quality": quality}


def set_manual_score(job_id: int, asset_id: int, score: int) -> dict[str, Any]:
    return asset_sets.update_quality(job_id, asset_id, manual_score=int(score))
