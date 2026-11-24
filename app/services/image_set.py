"""把一篇笔记拆成 3-9 张同风格分镜，并给每张图独立提示词。

单张封面很容易“每张都像 AI 海报”，也不符合小红书图文笔记的阅读节奏。
这里不依赖一次请求里的 n 张相似图，而是先定一套视觉 bible，再按
封面/结果/细节/过程/对比/清单/收尾分配角色，逐张生成。
"""

from __future__ import annotations

import hashlib
import json
import logging
import re
from typing import Any

from app.db import connect, json_dump, json_load, utc_now
from app.services import image_direction, visual_summary
from app.services.agent import account_context, get_job

LOGGER = logging.getLogger(__name__)

CACHE_STEP = "image_set"
PLAN_VERSION = 6
MAX_COUNT = 9
MIN_COUNT = 1

ROLE_LABELS = {
    "cover": "封面主视觉",
    "result": "结果展示",
    "detail": "关键细节",
    "detail2": "第二处细节",
    "detail3": "第三处细节",
    "process": "操作过程",
    "compare": "前后对比",
    "checklist": "要点清单",
    "cta": "收尾/行动",
}

ROLE_TEXTS = {
    "cover": "点题",
    "result": "看结果",
    "detail": "看细节",
    "detail2": "看细节",
    "detail3": "看细节",
    "process": "看过程",
    "compare": "看对比",
    "checklist": "记要点",
    "cta": "下一步",
}

ROLE_SHOTS = {
    "cover": "封面镜头：一位年轻女生在真实室内环境里，把手机举到胸前，手机屏幕占画面约三分之一，屏幕内是同一张脸左右并排的修前/修后对比（左边素颜、有水肿和痘印，右边精致但仍有皮肤纹理）；人物半侧脸，不盯镜头，手指自然握住手机，屏幕有玻璃反光；不要单张自拍、不要海报拼贴。",
    "result": "结果镜头：人物侧身或低头看成片，不看镜头，旁边有相纸/画框/电脑屏幕展示成品；不要正面自拍、不要普通证件照。",
    "detail": "细节镜头：极近特写皮肤纹理或毛孔，画面只出现局部脸颊/鼻翼/下颌，不出现完整眼睛和睫毛，不要美妆试色。",
    "detail2": "细节镜头：85mm 微距，拍面颊和下颌局部；皮肤是修后状态，毛孔细但保留真实纹理，有轻微油光；画面边缘有一台虚化的手机，屏幕上显示同一张脸的原图；不出现完整眼睛、耳朵、颈侧或发丝；不要左右拼接、不要对比分界线、不要海报排版。",
    "detail3": "细节镜头：拍手机屏幕边缘或修图软件界面局部，屏幕内可以有人脸，但画面本体不出现完整人物脸；不要眼妆、睫毛膏、化妆刷、美妆镜。",
    "process": "过程镜头：从人物肩后俯拍，右手拇指在手机屏幕上拖动修图 App 的滑杆；手机斜放在桌面，屏幕内容轻微虚化，只能看到柔和的界面光斑和一条滑杆，不需要清晰可读的步骤文字；焦点在拇指、手机边框和桌面上；桌面只有手机、水杯和一支笔，背景是模糊的室内；手机有真实玻璃反光和边框；不要聊天/订单/收益类 UI、不要报纸杂志。",
    "compare": "对比镜头：同一人物、同一机位、同一光线下的修前/修后并排或上下对比，优先半脸、侧脸或局部，避免典型正面自拍左右拼图；左右人物姿势、机位和光线必须完全一致，差异只来自文案描述的修图效果。",
    "checklist": "清单镜头：桌面俯拍平铺，用 3-5 个物件或手写卡片形成阅读顺序，不要出现密集小字。",
    "cta": "收尾镜头：大远景或环境空镜，人物不超过画面三分之一、最好背对或侧对镜头，大面积留白；不要回眸看镜头。",
}


ROLE_SEQUENCE = {
    1: ["cover"],
    2: ["cover", "result"],
    3: ["cover", "result", "detail"],
    4: ["cover", "result", "detail", "compare"],
    5: ["cover", "result", "detail", "process", "compare"],
    6: ["cover", "result", "detail", "process", "compare", "checklist"],
    7: ["cover", "result", "detail", "process", "compare", "checklist", "cta"],
    8: [
        "cover",
        "result",
        "detail",
        "detail2",
        "process",
        "compare",
        "checklist",
        "cta",
    ],
    9: [
        "cover",
        "result",
        "detail",
        "detail2",
        "detail3",
        "process",
        "compare",
        "checklist",
        "cta",
    ],
}


def _clean(value: Any, limit: int = 400) -> str:
    text = re.sub(r"\s+", " ", str(value or "")).strip()
    return text[:limit]


def _text_list(value: Any, limit: int = 6, length: int = 160) -> list[str]:
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, (list, tuple)):
        return []
    result: list[str] = []
    for item in value:
        text = _clean(item, length)
        if text and text not in result:
            result.append(text)
        if len(result) >= limit:
            break
    return result


def _copy_hash(job: dict[str, Any]) -> str:
    return image_direction._copy_hash(job)


def _summary_meta() -> tuple[dict[str, Any], str]:
    try:
        outer = visual_summary.latest_summary()
    except Exception as exc:  # noqa: BLE001 - 视觉总结缺失不应阻断配图
        LOGGER.debug("读取视觉总结失败，按无总结继续：%s", type(exc).__name__)
        return {}, ""
    if not isinstance(outer, dict):
        return {}, ""
    summary = outer.get("summary")
    return (summary if isinstance(summary, dict) else {}), _clean(outer.get("run_id"), 80)


def _style_bible(
    job: dict[str, Any],
    base: dict[str, Any],
    summary: dict[str, Any],
    requested_style: str = "",
) -> dict[str, Any]:
    try:
        context = account_context()
    except Exception as exc:  # noqa: BLE001 - 账号语境读取失败时按空语境继续
        LOGGER.debug("读取账号语境失败，按空语境继续：%s", type(exc).__name__)
        context = {}
    requested = _clean(requested_style, 40)
    if requested and requested not in {"follow_batch", "跟随本批封面"}:
        visual_style = requested
    else:
        visual_style = _clean(
            context.get("visual_style") or job.get("visual_style") or "实拍质感", 40
        )
    colors = _clean(base.get("colors"), 140)
    composition = _clean(base.get("composition"), 160)
    visual_notes = ""
    try:
        visual_notes = _clean(visual_summary.prompt_context(), 700)
    except Exception as exc:  # noqa: BLE001 - 视觉提示读取失败时按无提示继续
        LOGGER.debug("读取视觉提示失败，按无提示继续：%s", type(exc).__name__)
        visual_notes = ""
    if requested.startswith("实拍") or requested in {"真实摄影", "写实摄影"}:
        visual_notes = "实拍质感：自然光、真实皮肤纹理、生活化场景。"
    # 旧批次可能混入动漫/AIGC 封面；这些词不能进入任何配图 prompt。
    chunks = [
        chunk.strip()
        for chunk in re.split(r"[；。]", visual_notes)
        if chunk.strip()
        and not re.search(r"动漫|二次元|插画|3D|CG|漫画|女仆|平涂|手绘|线稿|绘画|卡通|Q版", chunk)
        and not re.search(r"自拍|剪刀手|手持机|前置摄像头|手臂向右侧|面部大特写", chunk)
    ]
    visual_notes = "；".join(c for c in chunks if c)
    visual_notes = re.sub(r"（\d+/\d+）", "", visual_notes)
    visual_notes = re.sub(r"；{2,}", "；", visual_notes).strip("；")[:700]
    return {
        "visual_style": visual_style,
        "palette": colors,
        "lighting": "自然光或柔和侧光，保留真实阴影和皮肤纹理，不做塑料磨皮",
        "camera": "手机或微单真实拍摄质感，50mm 左右自然视角，轻微景深，不广角畸变",
        "composition": composition or "主体明确，留出手机缩略图可读的呼吸位",
        "visual_notes": visual_notes,
        "consistency": "同一篇的 3-9 张保持同一人物、同一场景色调、同一光线方向；只改变景别和动作",
        "negative": [
            "AI 插画",
            "二次元动漫",
            "3D 渲染",
            "CG 游戏建模",
            "塑料皮肤",
            "过度磨皮",
            "夸张美颜",
            "无关装饰",
            "文字乱码",
            "水印",
            "品牌 Logo",
            "畸形手",
        ],
    }


def _role_subject(role: str, title: str, base_subject: str) -> str:
    subject = base_subject or f"标题「{title or '当前笔记'}」指向的核心对象"
    if role == "cover":
        return "封面主视觉：一位年轻女生在真实室内举着手机，手机屏幕里是同一张脸左右并排的修前/修后对比"
    if role == "result":
        return f"结果/成品：{subject} 在文案描述的真实使用后的状态"
    if role == "detail2":
        return "面颊和下颌的极近局部，修后皮肤仍保留毛孔纹理；画面边缘有虚化手机显示同一张脸原图"
    if role in {"detail", "detail3"}:
        return f"关键细节特写：{subject} 的材质、局部动作或前后差异细节"
    if role == "process":
        return "肩后俯拍，一只手在手机修图 App 上拖动滑杆；手机斜放桌面，屏幕内容轻微虚化"
    if role == "compare":
        return f"同一对象的前后对比：{subject} 在文案描述的真实差异，不夸张、不伪造"
    if role == "checklist":
        return f"要点呈现：用 {subject} 相关的物件、手写卡片或场景排列承载文案里的 3-5 个要点"
    return f"收尾画面：{subject} 在真实场景中的完成状态，留白方便后加行动提示"


def _role_scene(role: str, base_scene: str) -> str:
    scene = base_scene or "与文案一致的真实生活场景，不要通用影棚背景"
    if role == "cover":
        return scene
    if role == "result":
        return f"{scene}；平视或略低机位，完整展示处理后的结果，和封面明显不同"
    if role.startswith("detail"):
        return f"{scene}；近景/特写，背景虚化"
    if role == "process":
        return f"{scene}；手部或工具正在操作的瞬间"
    if role == "compare":
        return f"{scene}；同一机位、同一光线，左右或上下对比"
    if role == "checklist":
        return f"{scene}；桌面俯拍或平铺，物件排列清晰"
    return f"{scene}；环境完整，留出文字呼吸位"


def _role_composition(role: str, base: str) -> str:
    composition = base or "主体明确，留出手机缩略图可读的呼吸位"
    if role.startswith("detail"):
        return "极近特写，只拍局部，背景明显虚化，不出现完整脸部"
    if role == "process":
        return "肩后俯视中近景，焦点落在拇指、手机边框与桌面，屏幕内容轻微虚化"
    if role == "compare":
        return "同机位左右/上下对比，比例一致，不做夸张变形"
    if role == "checklist":
        return "俯拍平铺，3-5 个物件形成清晰阅读顺序"
    if role == "result":
        return "半身或全身，平视机位，不持手机自拍，完整展示处理后的结果"
    if role == "cta":
        return "中景留白，主体偏左或偏右，给后加文字留空间"
    return composition


def _base_negative(role: str) -> list[str]:
    negative = [
        "AI 插画",
        "二次元动漫",
        "3D 渲染",
        "CG 游戏建模",
        "塑料皮肤",
        "过度磨皮",
        "无关装饰",
        "文字乱码",
        "水印",
        "品牌 Logo",
        "畸形手",
        "多余肢体",
        "塑料感",
        "油画感",
        "过度平滑",
        "穿帮手指",
        "贴图屏幕",
        "不自然关节",
        "美颜滤镜",
        "商业人像精修",
        "标准网红脸",
    ]
    if role == "compare":
        negative.extend(["夸张前后差异", "伪造效果", "虚假对比"])
    if role == "detail":
        negative.extend(["完整眼睛", "睫毛膏", "眼妆", "美妆试色", "化妆刷", "美妆镜"])
    if role == "detail2":
        negative.extend(["修图界面", "完整人脸", "左右拼接", "对比分界线", "海报排版"])
    if role == "detail3":
        negative.extend(["眼妆", "睫毛膏", "化妆刷", "美妆镜", "完整人脸", "自拍"])
    if role == "process":
        negative.extend(["清晰可读界面文字", "聊天界面", "订单界面", "收益界面", "报纸", "杂志", "虚构 UI"])
    if role == "result":
        negative.extend(["正面自拍", "看镜头", "证件照", "普通写真"])
    if role == "cta":
        negative.extend(["回眸", "看镜头", "人物特写", "近景", "大头照"])
    if role == "checklist":
        negative.extend(["伪造清单", "错误文字", "密集小字"])
    return negative


def _body_excerpt(body: str, limit: int = 220) -> str:
    """在句末截断正文，避免 prompt 停在半句话上。"""
    text = _clean(body, limit * 2)
    if len(text) <= limit:
        return text
    head = text[:limit]
    for sep in ("。", "！", "？", "；"):
        cut = head.rfind(sep)
        if cut >= int(limit * 0.55):
            return head[: cut + 1]
    return head.rstrip("，,、；; ") + "…"


def _image_prompt(
    title: str,
    body: str,
    role: str,
    subject: str,
    scene: str,
    composition: str,
    information: str,
    text_hint: str,
    style: dict[str, Any],
) -> str:
    """每张图都独立锚定当前文案，避免模型只按风格自由发挥。"""
    role_label = ROLE_LABELS.get(role, role)
    base = (
        f"为小红书图文笔记生成一张 3:4 竖版配图，第「{role_label}」张。"
        f"这篇笔记的标题是：{title or '未命名'}。"
        f"正文核心：{_body_excerpt(body) or '按标题表达的真实内容'}。"
        f"本张必须服务文案，不能画成与内容无关的装饰图。"
        f"画面主体：{subject}。"
        f"场景：{scene}。"
        f"构图：{composition}。"
        f"承载信息：{information}。"
        f"本张画面任务：{ROLE_SHOTS.get(role, '按文案角色拍出与其它图不同的信息。')}"
        f"整体风格：{style.get('visual_style', '实拍质感')}；"
        f"配色：{style.get('palette', '自然低饱和')}；"
        f"光线：{style.get('lighting', '自然光')}；"
        f"镜头：{style.get('camera', '真实拍摄质感')}。"
    )
    if style.get("visual_notes"):
        base += f"本批竞品视觉参考（只借鉴结构和气质，不照抄具体画面）：{style['visual_notes']}。"
    if text_hint:
        base += f"建议后期叠加的中文短句（不要直接生成在画面里）：{text_hint}。"
    base += (
        "写实摄影质感：皮肤可见毛孔、细纹和自然油光，手指结构自然；"
        "光线有方向，画面有生活痕迹；如出现手机/屏幕，屏幕有真实反光和边框，不能像贴图。"
        "不要 AI 插画、不要二次元、不要 3D/CG、不要过度磨皮、不要塑料感或油画感。"
        "画面里不要生成任何文字、水印、二维码、品牌 logo。"
    )
    base = re.sub(r"。[。]+", "。", base)
    base = re.sub(r"；[；]+", "；", base)
    return base


def _overlay_text(role: str, title: str) -> str:
    if role == "cover":
        return _clean(title, 20)
    if role == "compare":
        return "修前 / 修后"
    if role == "checklist":
        return "照着做 3 步"
    if role == "cta":
        return "收藏起来，慢慢照着调"
    return ROLE_TEXTS.get(role, "看这一张")


def _make_image(
    role: str,
    index: int,
    total: int,
    title: str,
    body: str,
    base: dict[str, Any],
    style: dict[str, Any],
) -> dict[str, Any]:
    subject = _role_subject(role, title, _clean(base.get("subject"), 180))
    scene = _role_scene(role, _clean(base.get("scene"), 160))
    composition = _role_composition(role, _clean(base.get("composition"), 160))
    information = _clean(
        f"让读者看懂「{title}」里{ROLE_LABELS.get(role, '这一张')}要传达的具体信息",
        180,
    )
    text_hint = _overlay_text(role, title)
    prompt = _image_prompt(
        title,
        body,
        role,
        subject,
        scene,
        composition,
        information,
        text_hint,
        style,
    )
    return {
        "index": index,
        "role": role,
        "role_label": ROLE_LABELS.get(role, role),
        "subject": subject,
        "scene": scene,
        "composition": composition,
        "information": information,
        "text": text_hint,
        "prompt": prompt,
        "negative": _base_negative(role),
    }


def _read_cache(job_id: int) -> dict[str, Any]:
    with connect() as conn:
        row = conn.execute(
            """
            SELECT payload FROM content_versions
            WHERE content_job_id = ? AND step = ?
            ORDER BY id DESC LIMIT 1
            """,
            (job_id, CACHE_STEP),
        ).fetchone()
    if not row:
        return {}
    payload = json_load(row["payload"], {})
    return payload if isinstance(payload, dict) else {}


def _write_cache(
    job_id: int,
    count: int,
    plan: dict[str, Any],
    copy_hash: str,
    summary_run_id: str,
    style: str = "",
) -> None:
    payload = {
        "version": PLAN_VERSION,
        "count": count,
        "style": style,
        "plan": plan,
        "copy_hash": copy_hash,
        "summary_run_id": summary_run_id,
        "generated_at": utc_now(),
    }
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO content_versions (content_job_id, step, payload, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (job_id, CACHE_STEP, json_dump(payload), utc_now()),
        )


def build_set(
    job_id: int, count: int = 3, refresh: bool = False, style: str = ""
) -> dict[str, Any]:
    """生成 1-9 张分镜计划；默认 3 张，最多 9 张。"""
    count = max(MIN_COUNT, min(int(count or 3), MAX_COUNT))
    job = get_job(job_id)
    title = _clean(job.get("selected_title") or job.get("working_title"), 80)
    body = _clean(job.get("body"), 900)
    copy_hash = _copy_hash(job)
    summary, summary_run_id = _summary_meta()

    style_key = _clean(style, 40)
    cached = _read_cache(job_id)
    if (
        not refresh
        and isinstance(cached.get("plan"), dict)
        and int(cached.get("version") or 0) == PLAN_VERSION
        and cached.get("copy_hash") == copy_hash
        and str(cached.get("summary_run_id") or "") == summary_run_id
        and int(cached.get("count") or 0) == count
        and str(cached.get("style") or "") == style_key
    ):
        return {
            "job_id": job_id,
            "count": count,
            "plan": cached["plan"],
            "mode": "image_set",
            "cached": True,
            "copy_hash": copy_hash,
            "summary_run_id": summary_run_id,
            "generated_at": cached.get("generated_at") or "",
        }

    base = image_direction.cached_direction(job_id, job)
    if not isinstance(base, dict) or not base:
        base = image_direction.rules_brief(job, summary)
    base_subject = _clean(base.get("subject"), 180)
    style_bible = _style_bible(job, base, summary, style)
    roles = ROLE_SEQUENCE.get(count) or ROLE_SEQUENCE[3]
    images = [
        _make_image(role, index + 1, len(roles), title, body, base, style_bible)
        for index, role in enumerate(roles)
    ]
    plan = {
        "title": title,
        "count": count,
        "style_bible": style_bible,
        "images": images,
    }
    _write_cache(job_id, count, plan, copy_hash, summary_run_id, style_key)
    return {
        "job_id": job_id,
        "count": count,
        "plan": plan,
        "mode": "image_set",
        "cached": False,
        "copy_hash": copy_hash,
        "summary_run_id": summary_run_id,
        "generated_at": utc_now(),
    }
