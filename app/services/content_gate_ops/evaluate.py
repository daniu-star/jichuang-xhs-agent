"""主门禁：evaluate 及 profile/实验/当日会话/重复稿等上下文查询。"""

from __future__ import annotations

from typing import Any

from app.config import settings
from app.db import connect, json_load, row_dict, utc_now
from app.services.agent import get_job
from app.services.content_gate_ops.assets import MissingAssetFiles, _asset_files, _safe_size
from app.services.content_gate_ops.config import ABSOLUTE_CLAIM_TOKENS, ACTIVE_SESSION_STATUSES, BLOCK, BODY_MIN, COPY_EVIDENCE_LIMIT, COPY_LEVEL_BODY, COPY_LEVEL_SIMILARITY, COPY_LEVEL_TITLE, GATE_VERSION, IMAGE_EXTS, IMAGE_MAX_BYTES, INSUFFICIENT, MAX_IMAGES, MEDICAL_CLAIM_TOKENS, NUMBER_CLAIM_PATTERN, PASS, SOURCE_MARKERS, TITLE_MAX, VIDEO_EXTS, VIDEO_MAX_BYTES, WARN
from app.services.content_gate_ops.copy import _boundary_tokens, _content_tags, _hit_sources, compute_content_hash, detect_copy

def _check(
    code: str, label: str, status: str, detail: str = "", **extra: Any
) -> dict[str, Any]:
    """检查项。``extra`` 用来挂结构化补救动作（action/allowed_actions/...），

    前端据此渲染按钮，而不是解析中文文案；不传时返回结构与旧版完全一致。
    """
    return {"code": code, "label": label, "status": status, "detail": detail, **extra}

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
    # dry_run 是演练预览：不提交发布、也不应阻塞同一内容随后的真实发布
    # （否则「先演练再发布」的标准流程会被自己挡住）。
    placeholders = ",".join("?" for _ in ACTIVE_SESSION_STATUSES)
    with connect() as conn:
        row = conn.execute(
            f"""
            SELECT id, status FROM publish_sessions
            WHERE content_hash = ? AND content_hash != ''
              AND mode != 'dry_run'
              AND status IN ({placeholders}, 'published', 'result_unknown')
            ORDER BY created_at DESC LIMIT 1
            """,
            (content_hash, *ACTIVE_SESSION_STATUSES),
        ).fetchone()
    return row_dict(row) if row else None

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
