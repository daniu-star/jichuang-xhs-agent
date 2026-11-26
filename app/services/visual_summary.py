"""采集封面的批量视觉学习与内容工厂总结。

采集完成后由后台任务读取本批去重信号的封面，调用 VLM 逐张提取可复用的
视觉结构，再汇总成「共性 + 可借鉴动作 + 不要照搬」的工厂摘要。没有有效
Key 或没有封面时明确标注阻断/规则兜底，不伪造“已分析”。
"""
from __future__ import annotations

import json
import logging
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from collections import Counter
from typing import Any

from app.db import connect, json_dump, json_load, row_dict, utc_now
from app.services import integrations, untrusted
from app.services.error_logging import _log_suppressed_error

LOGGER = logging.getLogger(__name__)

VERSION = 1
MAX_COVERS = 20
MAX_NOTE_IMAGES = 6
MAX_NOTES = 5
VLM_MAX_ATTEMPTS = 3
VLM_WORKERS = 3
VLM_RETRYABLE = re.compile(r"空内容|连接失败|timed out|超时|不是 JSON|无法解析|HTTP 5\d\d|429|限流|频繁")
SENSITIVE_AUDIENCE = re.compile(r"女生|女孩|少女|未成年|学生|萝莉|美女|颜值|年轻女")
ANALYSIS_FIELDS = (
    ("subject", "主体"),
    ("scene", "场景"),
    ("composition", "构图"),
    ("lighting", "光线"),
    ("colors", "配色"),
    ("text_overlay", "封面文字"),
    ("layout", "版式"),
    ("typography", "文字排版"),
    ("information_density", "信息密度"),
    ("sequence_role", "图片角色"),
)
SUMMARY_STATUSES = ("pending", "running", "completed", "failed", "blocked", "skipped")


def _style() -> dict[str, Any]:
    try:
        style = integrations.public_workspace().get("account_style") or {}
    except Exception as exc:  # noqa: BLE001 - 画像读取失败不阻断视觉分析
        LOGGER.debug("读取账号画像失败，按空画像继续：%s", type(exc).__name__)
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
        "medium",
        "layout",
        "typography",
        "information_density",
        "sequence_role",
        "realism_score",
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


def _gallery_covers(signals: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """整篇笔记分析：只取有多张图的图文笔记，每篇最多 6 张。

    视频笔记在采集端通常只有一张封面，这里跳过；若本批全是单图，
    调用方会回退到 _covers，保持旧行为。
    """
    covers: list[dict[str, Any]] = []
    seen: set[str] = set()
    notes = 0
    for signal in signals:
        refs = [
            str(ref or "").strip()
            for ref in (signal.get("media_refs") or [])
            if re.match(r"^https?://", str(ref or "").strip())
        ]
        refs = list(dict.fromkeys(refs))
        if len(refs) < 2:
            continue
        notes += 1
        for index, url in enumerate(refs[:MAX_NOTE_IMAGES], start=1):
            if url in seen:
                continue
            seen.add(url)
            covers.append(
                {
                    "signal": signal,
                    "url": url,
                    "image_index": index,
                    "image_total": len(refs),
                }
            )
        if notes >= MAX_NOTES or len(covers) >= MAX_COVERS:
            break
    return covers[:MAX_COVERS]


def _safe_audience(value: Any) -> str:
    """视觉分析不需要未成年/性别化受众标签；这类词会触发网关空响应。"""
    audience = _clean(value or "", 80)
    if not audience or SENSITIVE_AUDIENCE.search(audience):
        return "目标用户"
    return audience


def _prompt(
    signal: dict[str, Any],
    style: dict[str, Any],
    image_index: int = 1,
    image_total: int = 1,
) -> str:
    audience = _safe_audience(style.get("audience"))
    tone = _clean(style.get("tone") or "朋友式分享", 40)
    visual = _clean(style.get("visual_style") or "实拍质感", 40)
    return (
        "只分析这张小红书笔记配图，不要分析正文或猜测作者经历。\n"
        f"这是同一篇笔记的第 {image_index}/{image_total} 张图。\n"
        f"笔记标题：\n{untrusted.wrap_untrusted('笔记标题', _clean(signal.get('title'), 120), limit=200)}\n"
        f"账号目标人群：{audience}；语气：{tone}；偏好视觉：{visual}\n"
        "请返回严格 JSON（不要 Markdown 代码块），字段："
        "subject（主体）、scene（场景）、composition（构图与机位）、"
        "lighting（光线）、colors（配色）、text_overlay（封面文字版式，没有就写“无”）、"
        "medium（实拍/插画/动漫/3D/CG/拼图）、realism_score（0-100 写实程度）、"
        "layout（版式，如居中大字/上下对比/九宫格/拼图/无字）、"
        "typography（文字字体/字号/位置）、"
        "information_density（低/中/高）、"
        "sequence_role（封面/结果/细节/过程/对比/清单/CTA）、"
        "why_it_works（为什么有效，40 字内）、"
        "borrowable（可借鉴动作，40 字内）、"
        "avoid（不要照搬的点，30 字内）。"
    )


def _item(
    signal: dict[str, Any],
    source: str,
    visual: dict[str, str],
    image_index: int = 1,
    image_total: int = 1,
) -> dict[str, Any]:
    return {
        "signal_id": signal.get("id"),
        "title": _clean(signal.get("title"), 120),
        "source": source,
        "image_index": image_index,
        "image_total": image_total,
        **visual,
    }


NOISE_VISUAL = re.compile(r"正在呼叫|视频通话|聊天气泡|系统提示|通话界面|微信聊天|手机截图")


def _top_values(items: list[dict[str, Any]], field: str, limit: int = 2) -> list[tuple[str, int]]:
    counter = Counter(
        _clean(item.get(field), 60)
        for item in items
        if _clean(item.get(field), 60) and not NOISE_VISUAL.search(_clean(item.get(field), 60))
    )
    return counter.most_common(limit)


def _style_mismatch(visual: dict[str, str], style: dict[str, Any]) -> bool:
    preferred = _clean(style.get("visual_style") or "", 40)
    if not any(word in preferred for word in ("实拍", "自然", "真实")):
        return False
    medium = _clean(visual.get("medium") or "", 40).lower()
    if any(word in medium for word in ("动漫", "插画", "二次元", "3d", "cg", "漫画")):
        return True
    try:
        score = int(float(visual.get("realism_score") or 100))
    except (TypeError, ValueError):
        score = 100
    return score < 45


def _common_patterns(items: list[dict[str, Any]]) -> list[str]:
    usable = [item for item in items if not item.get("style_mismatch")] or items
    patterns: list[str] = []
    items = usable
    for field, label in ANALYSIS_FIELDS:
        values = _top_values(items, field)
        if values:
            text = "、".join(
                f"{value}（{count}/{len(items)}）" for value, count in values
            )
            patterns.append(f"{label}：{text}")
    media = _top_values(items, "medium", 3)
    if media:
        text = "、".join(
            f"{value}（{count}/{len(items)}）" for value, count in media
        )
        patterns.append(f"媒介占比：{text}")
    return patterns[:10]


def _unique(items: list[str], limit: int = 4) -> list[str]:
    result: list[str] = []
    for item in items:
        value = _clean(item, 160)
        if value and value not in result:
            result.append(value)
        if len(result) >= limit:
            break
    return result


def _note_summaries(
    items: list[dict[str, Any]],
    covers: list[dict[str, Any]],
    style: dict[str, Any],
    limit: int = MAX_NOTES,
) -> list[dict[str, Any]]:
    """按篇聚合逐图分析，保留这一篇的图序与角色，而不是只给全批均值。"""
    grouped: dict[Any, list[dict[str, Any]]] = {}
    for item in items:
        grouped.setdefault(item.get("signal_id"), []).append(item)
    total_by_signal = {
        cover["signal"].get("id"): int(cover.get("image_total") or 0)
        for cover in covers
    }
    result: list[dict[str, Any]] = []
    for signal_id, note_items in grouped.items():
        note_items = sorted(
            note_items,
            key=lambda item: (int(item.get("image_index") or 0), int(item.get("signal_id") or 0)),
        )
        sequence = [
            {
                "index": item.get("image_index"),
                "role": _clean(item.get("sequence_role") or "", 30),
                "subject": _clean(item.get("subject") or "", 80),
                "layout": _clean(item.get("layout") or "", 60),
            }
            for item in note_items
        ]
        result.append(
            {
                "signal_id": signal_id,
                "title": _clean(note_items[0].get("title"), 120),
                "image_count": total_by_signal.get(signal_id) or len(note_items),
                "analyzed_count": len(note_items),
                "sequence": sequence,
                "borrowable": _unique([item.get("borrowable", "") for item in note_items], 3),
                "avoid": _unique([item.get("avoid", "") for item in note_items], 3),
            }
        )
        if len(result) >= limit:
            break
    return result


def _style_dna(items: list[dict[str, Any]], style: dict[str, Any]) -> dict[str, Any]:
    """把账号定位与本批真实视觉证据合并成可复用的风格 DNA。"""
    usable = [item for item in items if not item.get("style_mismatch")] or items
    preferred = _clean(style.get("visual_style") or "实拍质感", 40)

    def top(field: str, limit: int = 2) -> list[str]:
        return [value for value, _ in _top_values(usable, field, limit)]

    sequences = [
        _clean(item.get("sequence_role") or "", 30)
        for item in sorted(usable, key=lambda row: int(row.get("image_index") or 0))
        if _clean(item.get("sequence_role") or "", 30)
    ]
    sequence_pattern = " → ".join(dict.fromkeys(sequences))
    return {
        "visual_style": preferred,
        "medium": top("medium", 2),
        "palette": top("colors", 3),
        "lighting": top("lighting", 2),
        "composition": top("composition", 2),
        "layout": top("layout", 2),
        "typography": top("typography", 2),
        "information_density": top("information_density", 2),
        "sequence_pattern": sequence_pattern[:160],
        "borrowable": _unique([item.get("borrowable", "") for item in usable], 4),
        "avoid": _unique([item.get("avoid", "") for item in usable], 4),
    }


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
        "note_count": len({item.get("id") for item in signals}),
        "image_count": len(covers),
        "analyzed_count": 0,
        "common_patterns": patterns,
        "recommended_directions": directions,
        "note_summaries": [],
        "style_dna": {
            **_style_dna([], style),
            "borrowable": directions[:2],
            "avoid": ["不照搬标题和封面文字，只保留结构"],
        },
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
        "note_count": len({item.get("signal_id") for item in items}),
        "image_count": len(covers),
        "analyzed_count": len(items),
        "common_patterns": _common_patterns(items),
        "recommended_directions": directions,
        "note_summaries": _note_summaries(items, covers, style),
        "style_dna": _style_dna(items, style),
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
        gallery = _gallery_covers(signals)
        covers = gallery or _covers(signals)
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
        if gallery:
            skipped = len(signals) - len({cover["signal"].get("id") for cover in gallery})
            if skipped:
                warnings.append(
                    f"已跳过 {skipped} 条单图/视频笔记，只分析有多图的图文笔记。"
                )
        def analyze_one(index: int, cover: dict[str, Any]) -> tuple[int, dict[str, Any] | None, list[str]]:
            signal = cover["signal"]
            image_index = int(cover.get("image_index") or 1)
            image_total = int(cover.get("image_total") or 1)
            local_warnings: list[str] = []
            last_error: Exception | None = None
            for attempt in range(1, VLM_MAX_ATTEMPTS + 1):
                try:
                    result = integrations.analyze_image(
                        cover["url"],
                        _prompt(signal, style, image_index, image_total),
                    )
                    analysis_text = str(result.get("analysis") or "").strip()
                    if not analysis_text:
                        raise integrations.IntegrationError("模型返回了空内容")
                    visual = _parse_visual_json(analysis_text)
                    if not visual.get("subject") and not visual.get("medium"):
                        raise integrations.IntegrationError("模型返回内容无法解析")
                    if _style_mismatch(visual, style):
                        visual["style_mismatch"] = "与账号实拍风格不一致"
                        local_warnings.append(
                            f"第 {index} 张图媒介与账号实拍风格不一致，已标记但不参与共性总结。"
                        )
                    return index, _item(signal, cover["url"], visual, image_index, image_total), local_warnings
                except Exception as exc:  # noqa: BLE001 - 单张失败保留其余结果
                    # broad-except: 边界层，外部模型调用，失败保留其余结果
                    _log_suppressed_error("单张图片 VLM 分析失败", exc)
                    last_error = exc
                    if attempt < VLM_MAX_ATTEMPTS and VLM_RETRYABLE.search(str(exc)):
                        time.sleep(1.8 * attempt)
                        continue
                    break
            return index, None, [f"第 {index} 张图分析失败：{_clean(last_error, 160)}"]

        # VLM 单张约 30-60 秒；2 路并发控制网关压力，单张失败由重试兜底。
        results: list[tuple[int, dict[str, Any] | None, list[str]]] = []
        with ThreadPoolExecutor(max_workers=min(VLM_WORKERS, len(covers))) as pool:
            futures = [pool.submit(analyze_one, index, cover) for index, cover in enumerate(covers, start=1)]
            for future in as_completed(futures):
                results.append(future.result())
        for _, item, local_warnings in sorted(results, key=lambda row: row[0]):
            warnings.extend(local_warnings)
            if item is not None:
                items.append(item)
        if not items:
            summary = _rules_summary(
                run_id,
                signals,
                covers,
                warnings
                + [
                    "所有图片分析均失败，可能是图片地址已过期；请重新采集本批内容后再分析。"
                ],
                style,
            )
            return _update(
                run_id,
                status="failed",
                mode="rules",
                summary=summary,
                item_count=len(signals),
                model=model,
                error="；".join(warnings)[:1000]
                or "所有图片分析均失败，请重新采集后再试",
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
        # broad-except: 边界层，后台任务边界，失败必须落 failed 状态
        _log_suppressed_error("视觉总结后台任务失败", exc)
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


def recover_interrupted() -> int:
    """把服务重启前遗留的 pending/running 标记为失败，避免永久“分析中”。"""
    now = utc_now()
    with connect() as conn:
        rows = conn.execute(
            "SELECT run_id FROM signal_visual_summaries WHERE status IN ('pending', 'running')"
        ).fetchall()
        for row in rows:
            conn.execute(
                "UPDATE signal_visual_summaries SET status = 'failed',"
                " error = ?, finished_at = ?, updated_at = ? WHERE run_id = ?",
                (
                    "服务重启导致分析中断；请重新分析本批内容。",
                    now,
                    now,
                    row["run_id"],
                ),
            )
    return len(rows)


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
    except Exception as exc:  # noqa: BLE001 - 视觉总结缺失不应阻断生图
        LOGGER.debug("读取视觉总结失败，按无总结继续：%s", type(exc).__name__)
        return ""
    if data.get("status") not in {"completed", "blocked"}:
        return ""
    summary = data.get("summary") or {}
    parts: list[str] = []
    patterns = summary.get("common_patterns") or []
    directions = summary.get("recommended_directions") or []
    notes = summary.get("copy_notes") or []
    dna = summary.get("style_dna") or {}
    if patterns:
        parts.append("共性：" + "；".join(str(item) for item in patterns[:4]))
    if dna:
        dna_parts = []
        for key, label in (
            ("visual_style", "风格"),
            ("palette", "配色"),
            ("lighting", "光线"),
            ("layout", "版式"),
            ("sequence_pattern", "图序"),
        ):
            value = dna.get(key)
            if isinstance(value, list):
                value = "、".join(str(item) for item in value[:2])
            if value:
                dna_parts.append(f"{label}：{value}")
        if dna_parts:
            parts.append("风格 DNA：" + "；".join(dna_parts))
    if directions:
        parts.append("可借鉴：" + "；".join(str(item) for item in directions[:3]))
    if notes:
        parts.append("账号适配：" + "；".join(str(item) for item in notes[:3]))
    return "。".join(parts)[:1400]
