"""采集封面的批量视觉学习与内容工厂总结。

采集完成后由后台任务读取本批去重信号的封面，调用 VLM 逐张提取可复用的
视觉结构，再汇总成「共性 + 可借鉴动作 + 不要照搬」的工厂摘要。没有有效
Key 或没有封面时明确标注阻断/规则兜底，不伪造“已分析”。
"""
from __future__ import annotations

import json
import re
import threading
from collections import Counter
from typing import Any

from app.db import connect, json_dump, json_load, row_dict, utc_now
from app.services import integrations

VERSION = 1
MAX_COVERS = 20
ANALYSIS_FIELDS = (
    ("subject", "主体"),
    ("scene", "场景"),
    ("composition", "构图"),
    ("lighting", "光线"),
    ("colors", "配色"),
    ("text_overlay", "封面文字"),
)
SUMMARY_STATUSES = ("pending", "running", "completed", "failed", "blocked", "skipped")


def _style() -> dict[str, Any]:
    try:
        style = integrations.public_workspace().get("account_style") or {}
    except Exception:  # noqa: BLE001 - 画像读取失败不阻断视觉分析
        style = {}
    if not isinstance(style, dict):
        return {}
    return style


def _model_name(workspace: dict[str, Any]) -> str:
    providers = workspace.get("providers") or {}
    for kind in ("vlm", "llm"):
        model = (providers.get(kind) or {}).get("model")
        if model:
            return str(model)
    return ""


def _clean(value: Any, limit: int = 160) -> str:
    text = re.sub(r"\s+", " ", str(value or "")).strip()
    return text[:limit]


def _parse_visual_json(text: str) -> dict[str, str]:
    raw = (text or "").strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)
    try:
        data = json.loads(raw)
    except ValueError:
        match = re.search(r"\{.*\}", raw, re.S)
        if not match:
            return {"notes": _clean(raw, 500)}
        try:
            data = json.loads(match.group(0))
        except ValueError:
            return {"notes": _clean(raw, 500)}
    if not isinstance(data, dict):
        return {"notes": _clean(raw, 500)}
    result: dict[str, str] = {}
    for key in (
        "subject",
        "scene",
        "composition",
        "lighting",
        "colors",
        "text_overlay",
        "why_it_works",
        "borrowable",
        "avoid",
    ):
        value = data.get(key)
        if isinstance(value, list):
            value = "；".join(str(item) for item in value if item)
        if value:
            result[key] = _clean(value)
    if not result:
        result["notes"] = _clean(raw, 500)
    return result


def _signals(run_id: str) -> list[dict[str, Any]]:
    from app.services.agent import list_signals

    return list_signals(run_id=run_id, limit=100)


def _covers(signals: list[dict[str, Any]]) -> list[dict[str, Any]]:
    covers: list[dict[str, Any]] = []
    seen: set[str] = set()
    for signal in signals:
        for ref in signal.get("media_refs") or []:
            url = str(ref or "").strip()
            if not re.match(r"^https?://", url) or url in seen:
                continue
            seen.add(url)
            covers.append({"signal": signal, "url": url})
            break
        if len(covers) >= MAX_COVERS:
            break
    return covers


def _prompt(signal: dict[str, Any], style: dict[str, Any]) -> str:
    audience = _clean(style.get("audience") or "同类兴趣用户", 80)
    tone = _clean(style.get("tone") or "朋友式分享", 40)
    visual = _clean(style.get("visual_style") or "实拍质感", 40)
    return (
        "只分析这张小红书笔记封面，不要分析正文或猜测作者经历。\n"
        f"笔记标题：{_clean(signal.get('title'), 120)}\n"
        f"账号目标人群：{audience}；语气：{tone}；偏好视觉：{visual}\n"
        "请返回严格 JSON（不要 Markdown 代码块），字段："
        "subject（主体）、scene（场景）、composition（构图与机位）、"
        "lighting（光线）、colors（配色）、text_overlay（封面文字版式，没有就写“无”）、"
        "why_it_works（为什么有效，40 字内）、"
        "borrowable（可借鉴动作，40 字内）、"
        "avoid（不要照搬的点，30 字内）。"
    )


def _item(signal: dict[str, Any], source: str, visual: dict[str, str]) -> dict[str, Any]:
    return {
        "signal_id": signal.get("id"),
        "title": _clean(signal.get("title"), 120),
        "source": source,
        **visual,
    }


def _top_values(items: list[dict[str, Any]], field: str, limit: int = 2) -> list[tuple[str, int]]:
    counter = Counter(
        _clean(item.get(field), 60)
        for item in items
        if _clean(item.get(field), 60)
    )
    return counter.most_common(limit)


def _common_patterns(items: list[dict[str, Any]]) -> list[str]:
    patterns: list[str] = []
    for field, label in ANALYSIS_FIELDS:
        values = _top_values(items, field)
        if values:
            text = "、".join(
                f"{value}（{count}/{len(items)}）" for value, count in values
            )
            patterns.append(f"{label}：{text}")
    return patterns[:6]


def _unique(items: list[str], limit: int = 4) -> list[str]:
    result: list[str] = []
    for item in items:
        value = _clean(item, 160)
        if value and value not in result:
            result.append(value)
        if len(result) >= limit:
            break
    return result


def _rules_summary(
    run_id: str,
    signals: list[dict[str, Any]],
    covers: list[dict[str, Any]],
    warnings: list[str],
    style: dict[str, Any],
) -> dict[str, Any]:
    titles = [
        _clean(item.get("title"), 80)
        for item in signals
        if item.get("title")
        and not re.search(r"\d+\s*(张|元|块|折)", _clean(item.get("title"), 80))
    ]
    audience = _clean(style.get("audience") or "账号目标人群", 80)
    tone = _clean(style.get("tone") or "朋友式分享", 40)
    visual = _clean(style.get("visual_style") or "实拍质感", 40)
    domain = _clean(style.get("domain") or style.get("industry") or "当前领域", 60)
    patterns = []
    if titles:
        patterns.append("本批标题主线：" + "；".join(titles[:3]))
    else:
        patterns.append(f"账号领域：{domain}；本批标题没有形成可用主线。")
    patterns.append("结构信号：先给具体结果或人群限定，再补方法，不先讲概念。")
    if titles:
        directions = [
            f"把「{title}」改写成你自己的实测过程，保留结果感，不保留原句"
            for title in titles[:2]
        ]
    else:
        directions = [
            f"先用自己的真实场景补一张{visual}封面，主体只保留一个",
            "标题先写具体结果或人群限定，再给方法，不先讲概念",
        ]
    return {
        "version": VERSION,
        "run_id": run_id,
        "mode": "rules",
        "cover_count": len(covers),
        "analyzed_count": 0,
        "common_patterns": patterns,
        "recommended_directions": directions,
        "copy_notes": [
            f"目标人群：{audience}",
            f"语气：{tone}",
            f"视觉：{visual}",
            "封面建议保留一个明确主体和一块留白，不堆叠多个卖点。",
        ],
        "warnings": warnings,
        "items": [
            {
                "signal_id": item.get("id"),
                "title": _clean(item.get("title"), 120),
                "source": next(
                    (cover["url"] for cover in covers if cover["signal"].get("id") == item.get("id")),
                    "",
                ),
                "notes": "本批未完成逐张视觉分析，以下为标题与账号属性推导",
            }
            for item in signals
        ],
    }


def _vlm_summary(
    run_id: str,
    items: list[dict[str, Any]],
    covers: list[dict[str, Any]],
    warnings: list[str],
    style: dict[str, Any],
) -> dict[str, Any]:
    audience = _clean(style.get("audience") or "账号目标人群", 80)
    tone = _clean(style.get("tone") or "朋友式分享", 40)
    visual = _clean(style.get("visual_style") or "实拍质感", 40)
    directions = _unique([item.get("borrowable", "") for item in items], 4)
    if not directions:
        directions = ["先固定一个主体和机位，再按标题换场景，不频繁换视觉语言。"]
    text_modes = _top_values(items, "text_overlay", 1)
    copy_notes = [
        f"目标人群：{audience}",
        f"语气：{tone}",
        f"视觉：{visual}",
    ]
    if text_modes:
        copy_notes.append(f"封面文字：本批最常见的是「{text_modes[0][0]}」，可保留同位置但缩短字数。")
    return {
        "version": VERSION,
        "run_id": run_id,
        "mode": "vlm",
        "cover_count": len(covers),
        "analyzed_count": len(items),
        "common_patterns": _common_patterns(items),
        "recommended_directions": directions,
        "copy_notes": copy_notes,
        "warnings": warnings,
        "items": items,
    }


def _ensure_row(run_id: str) -> None:
    now = utc_now()
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO signal_visual_summaries
            (run_id, status, analysis_mode, summary_json, created_at, updated_at)
            VALUES (?, 'pending', '', '{}', ?, ?)
            ON CONFLICT(run_id) DO NOTHING
            """,
            (run_id, now, now),
        )


def _update(
    run_id: str,
    *,
    status: str,
    mode: str = "",
    summary: dict[str, Any] | None = None,
    item_count: int = 0,
    analyzed_count: int = 0,
    model: str = "",
    error: str = "",
    finished: bool = False,
) -> dict[str, Any]:
    now = utc_now()
    with connect() as conn:
        conn.execute(
            """
            UPDATE signal_visual_summaries SET
                status = ?, analysis_mode = ?, summary_json = ?,
                item_count = ?, analyzed_count = ?, model = ?, error = ?,
                updated_at = ?, finished_at = CASE WHEN ? THEN ? ELSE finished_at END
            WHERE run_id = ?
            """,
            (
                status,
                mode,
                json_dump(summary or {}),
                item_count,
                analyzed_count,
                model,
                error,
                now,
                finished,
                now,
                run_id,
            ),
        )
    return get_summary(run_id)


def run_analysis(run_id: str) -> dict[str, Any]:
    """同步执行一批封面的视觉学习；调用方负责放到后台线程。"""
    _ensure_row(run_id)
    _update(run_id, status="running")
    try:
        signals = _signals(run_id)
        if not signals:
            return _update(
                run_id,
                status="skipped",
                error="本批没有可分析的信号",
                finished=True,
            )
        style = _style()
        covers = _covers(signals)
        workspace = integrations.public_workspace()
        model = _model_name(workspace)
        if not covers:
            summary = _rules_summary(
                run_id,
                signals,
                covers,
                ["本批没有取到可用的封面图；以下总结只基于标题与账号属性，不含视觉结论。"],
                style,
            )
            return _update(
                run_id,
                status="completed",
                mode="rules",
                summary=summary,
                item_count=len(signals),
                model=model,
                finished=True,
            )
        if not workspace.get("configured") or workspace.get("api_key_valid") is False:
            error = (
                integrations.invalid_api_key_message()
                if workspace.get("needs_key_fix")
                else "请先填写有效的 360 智图 API Key，再进行视觉学习"
            )
            summary = _rules_summary(
                run_id,
                signals,
                covers,
                ["视觉分析未执行：" + error],
                style,
            )
            return _update(
                run_id,
                status="blocked",
                mode="rules",
                summary=summary,
                item_count=len(signals),
                analyzed_count=0,
                model=model,
                error=error,
                finished=True,
            )

        items: list[dict[str, Any]] = []
        warnings: list[str] = []
        for index, cover in enumerate(covers, start=1):
            signal = cover["signal"]
            try:
                result = integrations.analyze_image(
                    cover["url"],
                    _prompt(signal, style),
                )
                visual = _parse_visual_json(str(result.get("analysis") or ""))
                items.append(_item(signal, cover["url"], visual))
            except Exception as exc:  # noqa: BLE001 - 单张失败保留其余结果
                warnings.append(f"第 {index} 张封面分析失败：{_clean(exc, 160)}")
        if not items:
            summary = _rules_summary(
                run_id,
                signals,
                covers,
                warnings + ["所有封面分析均失败，已降级为标题总结。"],
                style,
            )
            return _update(
                run_id,
                status="completed",
                mode="rules",
                summary=summary,
                item_count=len(signals),
                model=model,
                error="；".join(warnings)[:1000],
                finished=True,
            )

        summary = _vlm_summary(run_id, items, covers, warnings, style)
        return _update(
            run_id,
            status="completed",
            mode="vlm",
            summary=summary,
            item_count=len(signals),
            analyzed_count=len(items),
            model=model,
            error="；".join(warnings)[:1000],
            finished=True,
        )
    except Exception as exc:  # noqa: BLE001 - 后台任务必须留下可诊断状态
        return _update(
            run_id,
            status="failed",
            error=f"{type(exc).__name__}: {exc}",
            finished=True,
        )


def start_analysis(run_id: str) -> dict[str, Any]:
    """把分析放到守护线程，接口立即返回 pending。"""
    _ensure_row(run_id)
    thread = threading.Thread(
        target=run_analysis,
        args=(run_id,),
        name=f"visual-summary-{run_id[:8]}",
        daemon=True,
    )
    thread.start()
    return get_summary(run_id)


def get_summary(run_id: str) -> dict[str, Any]:
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM signal_visual_summaries WHERE run_id = ?", (run_id,)
        ).fetchone()
    if not row:
        return {
            "run_id": run_id,
            "status": "none",
            "analysis_mode": "",
            "summary": {},
            "item_count": 0,
            "analyzed_count": 0,
            "model": "",
            "error": "",
            "created_at": "",
            "updated_at": "",
            "finished_at": "",
        }
    item = row_dict(row)
    item["summary"] = json_load(item.pop("summary_json", None), {})
    return item


def latest_summary() -> dict[str, Any]:
    with connect() as conn:
        row = conn.execute(
            """
            SELECT run_id FROM signal_visual_summaries
            ORDER BY updated_at DESC, finished_at DESC
            LIMIT 1
            """
        ).fetchone()
    if not row:
        return {
            "run_id": "",
            "status": "none",
            "analysis_mode": "",
            "summary": {},
            "item_count": 0,
            "analyzed_count": 0,
            "model": "",
            "error": "",
            "created_at": "",
            "updated_at": "",
            "finished_at": "",
        }
    return get_summary(str(row["run_id"]))


def prompt_context() -> str:
    """给生图提示词使用的压缩版总结；没有数据时返回空串。"""
    try:
        data = latest_summary()
    except Exception:  # noqa: BLE001 - 视觉总结缺失不应阻断生图
        return ""
    if data.get("status") not in {"completed", "blocked"}:
        return ""
    summary = data.get("summary") or {}
    parts: list[str] = []
    patterns = summary.get("common_patterns") or []
    directions = summary.get("recommended_directions") or []
    notes = summary.get("copy_notes") or []
    if patterns:
        parts.append("共性：" + "；".join(str(item) for item in patterns[:4]))
    if directions:
        parts.append("可借鉴：" + "；".join(str(item) for item in directions[:3]))
    if notes:
        parts.append("账号适配：" + "；".join(str(item) for item in notes[:3]))
    return "。".join(parts)[:1400]
