"""发布前内容质量闸门（任务书 4.3）。

每个检查项都返回 pass / warn / block 与具体原因；block 项一律阻止发布。
这里只做规则检查与数据库对照，不产生副作用。
"""
from __future__ import annotations

import hashlib
import logging
import re
from pathlib import Path
from typing import Any

from app.config import settings
from app.db import connect, json_dump, json_load, row_dict, utc_now
from app.services.agent import get_job
from app.services.normalize import (
    COPY_GUARD_VERSION,
    make_excerpt,
    normalize_text,
    shingles,
    structure_signature,
    tag_signature,
    text_sha256,
)

LOGGER = logging.getLogger(__name__)

GATE_VERSION = "publish-gate-v1.1"

TITLE_MAX = 20
BODY_MIN = 10
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".heic"}
VIDEO_EXTS = {".mp4", ".mov", ".m4v"}
IMAGE_MAX_BYTES = 32 * 1024 * 1024
VIDEO_MAX_BYTES = 512 * 1024 * 1024
MAX_IMAGES = 18

ABSOLUTE_CLAIM_TOKENS = (
    "100%",
    "百分百",
    "保证",
    "绝对",
    "唯一",
    "国家级",
    "顶级",
    "史上最",
    "第一品牌",
)
MEDICAL_CLAIM_TOKENS = ("治疗", "治愈", "疗效", "药效", "消炎", "根治")
NUMBER_CLAIM_PATTERN = re.compile(r"\d{2,}(?:\.\d+)?\s*%")
SOURCE_MARKERS = ("来源", "数据来源", "据", "调研", "样本")

PASS = "pass"
WARN = "warn"
BLOCK = "block"
# 检测数据不足（不等于通过）：正文缺失或缺少对照样本时使用，沿用项目既有三态口径。
INSUFFICIENT = "insufficient"

# --- 复制检测（阶段 1-04）--------------------------------------------------
#
# 阈值一律写成常量并说明理由，禁止在运行期按结果调参放行：
# a) 标题精确重复：规范化标题哈希相等 → block；
# b) 正文精确重复：规范化正文哈希相等 → block；
# c) 长句/段落高相似：12 字分片 Jaccard ≥ 0.85 视为整段搬运 → block；
#    0.60—0.85 为高度相似、需人工确认 → warn。低于 0.60 的重合通常只是
#    同主题常用表达（如「第一步先明确目标」），继续放宽会把正常原创判成复制；
# d) 标签集合高重合：Jaccard ≥ 0.80 且双方标签数都 ≥ 3 → warn。同一垂类的
#    正常选题天然共用标签，阻断会大面积误伤，所以标签只提示、不阻断；
# e) 内容结构高度重合：结构签名完全相同且标题/正文均不相似 → warn。
COPY_SHINGLE_SIZE = 12  # 分片长度（字符），与 normalize.shingles 默认值一致
COPY_SIMILARITY_BLOCK = 0.85  # 整段搬运的 Jaccard 下限 → block
COPY_SIMILARITY_WARN = 0.60  # 高度相似的 Jaccard 下限 → warn
COPY_TAG_JACCARD = 0.80  # 标签集合重合度下限 → warn
COPY_TAG_MIN_COUNT = 3  # 少于 3 个标签时 Jaccard 不稳定，不做判定
COPY_MIN_SIMILARITY_CHARS = 60  # 正文短于 60 字时表达高度同质，不做相似度判定
COPY_MIN_STRUCTURE_CHARS = 80  # 正文短于 80 字时结构信息量不足，不做结构判定
COPY_OBSERVED_LIMIT = 500  # 单次比对读取的最近被观察内容条数上限
COPY_EVIDENCE_LIMIT = 3  # 明细里最多列举的来源条数

COPY_LEVEL_TITLE = "title_exact"
COPY_LEVEL_BODY = "body_exact"
COPY_LEVEL_SIMILARITY = "body_similar"
COPY_LEVEL_TAGS = "tag_overlap"
COPY_LEVEL_STRUCTURE = "structure_overlap"
COPY_LEVEL_LABELS = {
    COPY_LEVEL_TITLE: "标题精确重复",
    COPY_LEVEL_BODY: "正文精确重复",
    COPY_LEVEL_SIMILARITY: "长句/段落高相似",
    COPY_LEVEL_TAGS: "标签集合高重合",
    COPY_LEVEL_STRUCTURE: "内容结构高度重合",
}

# 正文中解析 #话题# 的标签；XHS 常见 "#话题[话题]#" 形态，遇到 [ 即截断。
_HASHTAG_PATTERN = re.compile(r"#([^#\s\[\]]{1,24})")

# 允许发布的会话状态；防止同一内容并发发布
ACTIVE_SESSION_STATUSES = (
    "starting",
    "opening_creator",
    "filling",
    "ready_for_confirmation",
    "publishing",
)

# 需要人工接管的暂停状态：动作已停止，但账号或页面需要人处理
PAUSED_SESSION_STATUSES = (
    "paused_login",
    "paused_verification",
    "paused_structure",
)

# 会话已结束（含暂停待人工），不会再有任何自动化动作
FINISHED_SESSION_STATUSES = (
    "published",
    "failed",
    "failed_retryable",
    "failed_terminal",
    "cancelled",
    "result_unknown",
    "needs_login",
) + PAUSED_SESSION_STATUSES


def _check(
    code: str, label: str, status: str, detail: str = "", **extra: Any
) -> dict[str, Any]:
    """检查项。``extra`` 用来挂结构化补救动作（action/allowed_actions/...），

    前端据此渲染按钮，而不是解析中文文案；不传时返回结构与旧版完全一致。
    """
    return {"code": code, "label": label, "status": status, "detail": detail, **extra}


class MissingAssetFiles(ValueError):
    """选中的素材行还在库/清单里，但磁盘上的文件已经缺失。

    素材被手工删除是真实场景；这属于"数据与文件不一致"的用户错误，调用方
    应该回 409/422 与可读文案，而不是把 FileNotFoundError 冒成 500。
    """


def _safe_size(path: Path) -> int:
    """取文件字节数；文件缺失/不可读时返回 0，让检查项给出可读结论而不抛异常。"""
    try:
        return int(path.stat().st_size)
    except OSError:
        return 0


def _asset_files(content_job_id: int) -> tuple[list[Path], str]:
    """发布闸门检查用户选中的图片，同时保留目录里的视频/未知文件用于拦截。

    返回 ``(素材路径, 清单读取失败原因)``。读不到素材清单时不能静默降级成
    「没有图片」：那会让 ``text_image`` 被放行、``image_text`` 报出误导性的
    「没有选中图片」，真实原因（DB 锁/权限/迁移）被吞掉。失败原因交给
    ``evaluate()`` 转成结构化 BLOCK 项。
    """
    from app.services.asset_sets import package_assets

    selected: list[Path] = []
    manifest_error = ""
    try:
        selected = [Path(item["path"]) for item in package_assets(content_job_id)]
    except Exception:  # noqa: BLE001 - 记日志后由闸门给出可读拦截，不静默降级
        LOGGER.exception("发布闸门读取素材清单失败 content_job_id=%s", content_job_id)
        manifest_error = "素材清单读取失败，请重试或检查 data 目录权限（详情见服务端日志）"
    asset_dir = settings.assets_dir / str(content_job_id)
    if not asset_dir.exists():
        return selected, manifest_error
    # package_assets 只收图片；视频/未知文件不进入发布包，但必须让闸门明确拦截。
    selected_names = {path.name for path in selected}
    extras = sorted(
        path
        for path in asset_dir.iterdir()
        if path.is_file()
        and path.name not in selected_names
        and not path.name.lower().endswith(".ai.json")
        and path.suffix.lower() not in IMAGE_EXTS
    )
    return selected + extras, manifest_error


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


def _profile() -> dict[str, Any]:
    with connect() as conn:
        row = conn.execute("SELECT * FROM profiles WHERE id = 1").fetchone()
    return row_dict(row) if row else {}


def _active_experiment() -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM publish_experiments WHERE status = 'active'"
            " ORDER BY id DESC LIMIT 1"
        ).fetchone()
    return row_dict(row) if row else None


def _sessions_today(now_iso: str) -> list[dict[str, Any]]:
    day = now_iso[:10]
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT id, status, created_at, content_hash, mode FROM publish_sessions
            WHERE substr(created_at, 1, 10) = ?
            ORDER BY created_at
            """,
            (day,),
        ).fetchall()
    # 演练会话不占用真实账号的每日发布档位，也不参与最小间隔。
    return [row_dict(row) for row in rows if row["mode"] != "dry_run"]


def _duplicate_of(content_hash: str) -> dict[str, Any] | None:
    placeholders = ",".join("?" for _ in ACTIVE_SESSION_STATUSES)
    with connect() as conn:
        row = conn.execute(
            f"""
            SELECT id, status FROM publish_sessions
            WHERE content_hash = ? AND content_hash != ''
              AND status IN ({placeholders}, 'published', 'result_unknown')
            ORDER BY created_at DESC LIMIT 1
            """,
            (content_hash, *ACTIVE_SESSION_STATUSES),
        ).fetchone()
    return row_dict(row) if row else None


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


def evaluate(
    content_job_id: int,
    *,
    account_id: str = "",
    visibility_account_id: str = "",
    now: str | None = None,
    preview: bool = False,
    publish_form: str = "",
    allow_unbound: bool = False,
) -> dict[str, Any]:
    """执行 4.3 的发布前检查（含阶段 1-04 的五级复制检测），返回可否发布与全部原因。

    ``preview=True`` 用于演练：不检查“发布开关”，也不占用当日档位；
    Playwright 与 Cookie 仍然检查，因为演练也要真的打开创作者页面。

    ``visibility_account_id`` 是「调用者账号」，只用于防跨账号探测；``account_id``
    只作为网关结果里的账号标记。两者不可混用：发布会话绑定的是「发布账号」，
    与内容任务的属主账号是不同概念，用它过滤会把任务误判为不存在。
    """
    # P2：闸门按账号取任务，防止 A 账号探测 B 账号的内容/素材信息（get_job 带
    # 账号时不属于该账号会按“任务不存在”处理）。
    job = get_job(content_job_id, visibility_account_id or None)
    publish_mode = job.get("publish_mode") or "text_image"
    # 新自动化链路按“发布形态”判断；未显式传参时沿用旧 publish_mode，
    # 保证 sandbox 的文字配图/自有图片两条回归链路行为不变。
    form = publish_form or ("image_text" if publish_mode == "image_text" else "text_image")
    if form not in {"text_image", "image_text", "image_only"}:
        form = "image_text"
    title = (job.get("selected_title") or "").strip()
    body = (job.get("body") or "").strip()
    assets, asset_manifest_error = _asset_files(content_job_id)
    images = [path for path in assets if path.suffix.lower() in IMAGE_EXTS]
    videos = [path for path in assets if path.suffix.lower() in VIDEO_EXTS]
    unknown_assets = [
        path
        for path in assets
        if path.suffix.lower() not in IMAGE_EXTS | VIDEO_EXTS
    ]
    # 数据库/清单里还有这行素材、磁盘上文件却没了：用户手工删文件就会这样。
    # 必须在闸门里明确拦截，不能等 compute_content_hash 抛 FileNotFoundError。
    missing_assets = [path for path in assets if not path.is_file()]
    now_iso = now or utc_now()
    version_id = job.get("version_id")
    content_hash = compute_content_hash(
        title=title, body=body, version_id=version_id, assets=assets
    )
    checks: list[dict[str, Any]] = []

    # 1 标题长度（纯图可以不填标题）
    if not title and form == "image_only":
        checks.append(_check("title_length", "标题长度", PASS, "纯图笔记不要求标题"))
    elif not title:
        checks.append(_check("title_length", "标题长度", BLOCK, "标题为空"))
    elif len(title) > TITLE_MAX:
        checks.append(
            _check("title_length", "标题长度", WARN, f"{len(title)} 字，超过 {TITLE_MAX} 字会被截断")
        )
    else:
        checks.append(_check("title_length", "标题长度", PASS, f"{len(title)} 字"))

    # 2 正文（纯图可以不填正文）
    if not body and form == "image_only":
        checks.append(_check("body_present", "正文", PASS, "纯图笔记不要求正文"))
    elif not body:
        checks.append(_check("body_present", "正文", BLOCK, "正文为空"))
    elif len(body) < BODY_MIN:
        checks.append(_check("body_present", "正文", WARN, f"正文仅 {len(body)} 字，偏短"))
    else:
        checks.append(_check("body_present", "正文", PASS, f"{len(body)} 字"))

    # 2.5 素材文件本体：文件被手工删掉时给可读结论，而不是让 500 冒到接口层
    if missing_assets:
        names = "、".join(path.name for path in missing_assets[:5])
        checks.append(
            _check(
                "asset_files",
                "素材文件",
                BLOCK,
                f"素材文件缺失：{names}（可能已被手动删除，请重新生成或替换后再发布）",
            )
        )
        if not preview:
            raise MissingAssetFiles(f"素材文件缺失，请重新生成或替换后再发布：{names}")

    # 2.6 素材清单读取失败：不能当成「没有图片」放行，否则 text_image 会被静默
    # 放行为可发布，image_text 又会把原因误报成「没有选中图片」。
    if asset_manifest_error:
        checks.append(
            _check(
                "asset_manifest",
                "素材清单",
                BLOCK,
                asset_manifest_error,
                action="retry",
                allowed_actions=["retry"],
            )
        )

    # 3 图片
    if len(images) > MAX_IMAGES:
        checks.append(
            _check("image_assets", "图片素材", BLOCK, f"{len(images)} 张，超过上限 {MAX_IMAGES}")
        )
    elif images and any(_safe_size(path) > IMAGE_MAX_BYTES for path in images):
        oversized = [
            path.name for path in images if _safe_size(path) > IMAGE_MAX_BYTES
        ]
        checks.append(
            _check("image_assets", "图片素材", BLOCK, f"超过体积上限：{oversized}")
        )
    elif images:
        checks.append(
            _check("image_assets", "图片素材", PASS, f"{len(images)} 张，格式与体积正常")
        )
    elif form in {"image_text", "image_only"}:
        checks.append(
            _check(
                "image_assets",
                "图片素材",
                BLOCK,
                f"发布形态为「{'纯图' if form == 'image_only' else '图文'}」，但没有可用图片素材",
            )
        )
    else:
        checks.append(
            _check(
                "image_assets",
                "图片素材",
                PASS,
                "未上传图片，按「文字配图」由平台生成（发布形态：文字配图）",
            )
        )

    # 4 视频
    if not videos:
        checks.append(_check("video_assets", "视频素材", PASS, "无视频素材"))
    else:
        bad_ext = [path.name for path in videos if path.suffix.lower() not in VIDEO_EXTS]
        too_big = [path.name for path in videos if _safe_size(path) > VIDEO_MAX_BYTES]
        if bad_ext or too_big:
            checks.append(
                _check("video_assets", "视频素材", BLOCK, f"格式或体积不合规：{bad_ext + too_big}")
            )
        else:
            # 视频上传尚未实现（只有图文/文字配图两条链路），必须明示而不是假装通过
            checks.append(
                _check(
                    "video_assets",
                    "视频素材",
                    BLOCK,
                    f"{len(videos)} 个视频素材存在，但当前版本不支持视频发布，请移除后改发图文",
                )
            )

    # 未识别素材
    if unknown_assets:
        checks.append(
            _check(
                "unknown_assets",
                "未知类型素材",
                BLOCK,
                f"存在非图片/视频文件：{[p.name for p in unknown_assets]}",
            )
        )

    # 5 未经证实的数据
    text = f"{title}\n{body}"
    medical = [token for token in MEDICAL_CLAIM_TOKENS if token in text]
    absolute = [token for token in ABSOLUTE_CLAIM_TOKENS if token in text]
    numbers = NUMBER_CLAIM_PATTERN.findall(text)
    has_source = any(marker in text for marker in SOURCE_MARKERS)
    if medical:
        checks.append(
            _check("claim_check", "未证实数据", BLOCK, f"含医疗功效表述：{medical}")
        )
    elif absolute:
        checks.append(
            _check("claim_check", "未证实数据", BLOCK, f"含绝对化表述：{absolute}")
        )
    elif numbers and not has_source:
        checks.append(
            _check(
                "claim_check",
                "未证实数据",
                WARN,
                f"含数据表述 {numbers} 但未标注来源",
            )
        )
    else:
        checks.append(_check("claim_check", "未证实数据", PASS, "未发现绝对化或医疗表述"))

    # 6 复制检测：标题 / 正文 / 长句相似 / 标签 / 结构（阶段 1-04）
    packet = job.get("generation_packet")
    if not isinstance(packet, dict):
        packet = json_load(packet or "{}", {})
    copy_report = detect_copy(
        title=title, body=body, tags=_content_tags(packet, title, body)
    )
    copy_check = _check(
        "copy_guard", "复制检测", copy_report["status"], copy_report["detail"]
    )
    # 明细里必须能直接看到规则版本、命中类型与来源 content_id，便于事后审计。
    copy_check.update(
        {
            "rule_version": copy_report["rule_version"],
            "data_status": copy_report["data_status"],
            "hits": copy_report["hits"],
            "source_content_ids": copy_report["source_ids"],
            "thresholds": copy_report["thresholds"],
        }
    )
    checks.append(copy_check)

    # 兼容既有发布口径：source_copy 只看「目标账号原文」级别的命中。
    original_blocking = [
        item
        for item in copy_report["blocking"]
        if item["level"] in {COPY_LEVEL_TITLE, COPY_LEVEL_BODY, COPY_LEVEL_SIMILARITY}
    ]
    if original_blocking:
        sources = "、".join(_hit_sources(original_blocking)[:COPY_EVIDENCE_LIMIT])
        checks.append(
            _check(
                "source_copy",
                "目标账号原文",
                BLOCK,
                f"标题或正文与被观察内容重合，来源：{sources}",
            )
        )
    elif copy_report["data_status"] == INSUFFICIENT:
        checks.append(
            _check(
                "source_copy",
                "目标账号原文",
                WARN,
                "被观察内容正文指纹不足或当前正文为空，原文比对不完整（insufficient）",
            )
        )
    else:
        checks.append(_check("source_copy", "目标账号原文", PASS, "未与被观察内容重合"))

    # 7 版权不明的音乐/图片
    job_packet = job.get("generation_packet")
    if not isinstance(job_packet, dict):
        job_packet = json_load(job_packet or "{}", {})
    music = job_packet.get("music") if isinstance(job_packet, dict) else None
    rights = job_packet.get("rights") if isinstance(job_packet, dict) else None
    if music and not (rights or {}).get("commercial_use_confirmed"):
        checks.append(
            _check("copyright", "版权状态", BLOCK, "素材含未确认授权的音乐")
        )
    elif texts_rights_blocked(job_packet):
        checks.append(
            _check("copyright", "版权状态", BLOCK, "素材版权标记为仅供趋势参考，不可商用")
        )
    else:
        checks.append(_check("copyright", "版权状态", PASS, "未发现版权不明的素材"))

    # 8 重复发布
    duplicate = _duplicate_of(content_hash)
    if duplicate:
        checks.append(
            _check(
                "duplicate",
                "重复发布",
                BLOCK,
                f"相同内容哈希已存在会话 {duplicate['id']}（状态 {duplicate['status']}）",
            )
        )
    else:
        checks.append(_check("duplicate", "重复发布", PASS, f"内容哈希 {content_hash[:12]}… 未发布过"))

    # 9 内容边界
    profile = _profile()
    boundaries = _boundary_tokens(profile.get("content_boundaries") or "")
    hit = [token for token in boundaries if token in text]
    if hit:
        checks.append(
            _check("content_boundary", "内容边界", BLOCK, f"触碰已定义边界：{hit}")
        )
    elif not boundaries:
        checks.append(
            _check("content_boundary", "内容边界", WARN, "尚未配置公司内容边界，人工核对")
        )
    else:
        checks.append(_check("content_boundary", "内容边界", PASS, "未触碰已定义边界"))

    # 10 账号是否允许发布
    from app.services.publisher import publisher_health

    health = publisher_health()
    if not health["playwright_installed"]:
        checks.append(_check("account_ready", "账号发布状态", BLOCK, "Playwright 未安装"))
    elif (
        not health["sandbox"]
        and not health["creator_cookie_ready"]
        and not allow_unbound
    ):
        checks.append(
            _check("account_ready", "账号发布状态", BLOCK, "Creator Cookie 不完整或已失效")
        )
    elif not preview and not health["publish_enabled"]:
        checks.append(
            _check("account_ready", "账号发布状态", BLOCK, "ENABLE_XHS_PUBLISH=false，发布通道关闭")
        )
    else:
        detail = (
            "演练预览（不提交发布）"
            if preview
            else (
                "沙盒演练模式（不访问小红书）"
                if health["sandbox"]
                else (
                    "启动浏览器后由用户确认账号"
                    if allow_unbound and not health["creator_cookie_ready"]
                    else "发布通道与 Cookie 就绪"
                )
            )
        )
        checks.append(_check("account_ready", "账号发布状态", PASS, detail))

    # 12 当日发布次数与最小间隔
    experiment = _active_experiment()
    cap = int(experiment["posts_per_day"]) if experiment else 1
    min_interval = int(experiment["min_interval_minutes"]) if experiment else 360
    sessions = _sessions_today(now_iso)
    used = len([item for item in sessions if item["status"] not in {"cancelled", "failed"}])
    if preview:
        checks.append(
            _check("daily_limit", "当日发布档位", PASS, "演练预览不占用当日发布档位")
        )
    elif used >= cap:
        # 档位限制保护的是真实账号；沙盒模式不访问真实站点，因此只提示不阻断
        status = WARN if settings.sandbox_publish else BLOCK
        detail = f"今日已使用 {used}/{cap} 次（实验档位 {cap} 次/日）"
        if settings.sandbox_publish:
            detail += "；沙盒模式不施放档位限制"
        checks.append(_check("daily_limit", "当日发布档位", status, detail))
    else:
        checks.append(
            _check("daily_limit", "当日发布档位", PASS, f"今日 {used}/{cap} 次")
        )

    blocking = [item for item in checks if item["status"] == BLOCK]
    warnings = [item for item in checks if item["status"] == WARN]
    return {
        "gate_version": GATE_VERSION,
        "content_job_id": content_job_id,
        "account_id": account_id,
        "checked_at": now_iso,
        "content_hash": content_hash,
        "publish_mode": publish_mode,
        "publish_form": form,
        "version_id": version_id,
        "assets": {
            "images": [path.name for path in images],
            "videos": [path.name for path in videos],
            "manifest": [
                {"name": path.name, "size": _safe_size(path)} for path in assets
            ],
        },
        "checks": checks,
        "blocking": blocking,
        "warnings": warnings,
        "can_publish": not blocking,
        # 与 can_publish 同义的显式布尔：调用方（与验收测试）直接读 blocked，
        # 避免依赖「not can_publish」的双重否定。
        "blocked": bool(blocking),
        # 复制检测的完整报告：规则版本、五级命中、来源 content_id 与阈值，
        # 前端与审计日志可直接读取，不依赖 checks 里的一行明细字符串。
        "copy_guard": copy_report,
        "experiment": experiment,
        "daily_usage": {
            "used": used,
            "cap": cap,
            "min_interval_minutes": min_interval,
        },
    }


def texts_rights_blocked(packet: dict[str, Any]) -> bool:
    rights = packet.get("rights") if isinstance(packet, dict) else None
    if not isinstance(rights, dict):
        return False
    return bool(rights.get("trend_reference_only")) or bool(rights.get("requires_recreation"))


def record_gate_result(result: dict[str, Any]) -> None:
    """把闸门结果写入内容任务的 review 字段，便于事后追溯。"""
    with connect() as conn:
        row = conn.execute(
            "SELECT review FROM content_jobs WHERE id = ?", (result["content_job_id"],)
        ).fetchone()
        if not row:
            return
        review = json_load(row["review"], {})
        copy_report = result.get("copy_guard") or {}
        review["publish_gate"] = {
            "gate_version": result["gate_version"],
            "checked_at": result["checked_at"],
            "can_publish": result["can_publish"],
            "blocking": result["blocking"],
            "warnings": result["warnings"],
            "content_hash": result["content_hash"],
            # 复制检测单独留档：规则版本、命中类型与来源 content_id 都可回溯。
            "copy_guard": {
                "rule_version": copy_report.get("rule_version", ""),
                "status": copy_report.get("status", ""),
                "data_status": copy_report.get("data_status", ""),
                "counts": copy_report.get("counts", {}),
                "source_ids": copy_report.get("source_ids", []),
                "hits": copy_report.get("hits", []),
            },
        }
        conn.execute(
            "UPDATE content_jobs SET review = ?, updated_at = ? WHERE id = ?",
            (json_dump(review), utc_now(), result["content_job_id"]),
        )
