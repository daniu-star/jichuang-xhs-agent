"""阶段 1-04 验收：标题/正文/长句相似/标签/结构五级复制检测。

这些用例证明发布闸门真正读取 `note_snapshots` 的正文指纹（修复前
`_observed_titles_and_bodies()` 返回空正文集合，等于从未检测正文），
并覆盖：只提示不阻断的级别、正文缺失记为 insufficient、历史快照缺正文
指纹时如实报告、以及完全不同来源的正常原创不被误拦。
"""
from __future__ import annotations

import json

from app.db import connect, utc_now
from app.services import agent, collection, content_gate, normalize

# --- 夹具正文 -------------------------------------------------------------
# 每条都带唯一的表述，避免与其他测试模块写入的快照互相干扰。

_BASE_BODY = (
    "先把所有同类物品集中摊开，再决定哪些要留下。\n\n"
    "第一步只做分类，不做取舍，避免一边整理一边纠结。\n\n"
    "第二步把过去半年没用过的东西放进待定箱，箱子上写日期。\n\n"
    "第三步给留下来的物品安排固定位置，每个位置贴一张手写标签。\n\n"
    "最后一步是维护：每次拿取后放回原处，每周花十分钟归位一次。"
)

_STRUCT_BODY_A = (
    "秋天到了，很多人开始整理衣柜。先把去年的外套按厚度排好顺序。\n\n"
    "通勤场景优先选中性色，周末再考虑亮色搭配。面料别只看手感，还要看成分标签。\n\n"
    "预算有限时先买能穿三季的款式。剩下的预算留给一双好走路的鞋。"
)

_STRUCT_BODY_B = (
    "春天出门总会带一件薄外套。早晚温差大的时候别急着收衣服。\n\n"
    "地铁里空调很足，披肩比围巾更灵活一些。包里放一件也不会占地方。\n\n"
    "下班临时约饭也不用担心着凉。回家记得把外套挂起来通风。"
)

_TAG_BODY = (
    "聊聊通勤穿搭的取舍，先用场景排除法，再按预算排优先级。\n\n"
    "#职场穿搭[话题]# #通勤穿搭# #小个子穿搭# #显高技巧#"
)

_ORIGINAL_TITLE = "海边落日拍照参数分享丁"
_ORIGINAL_BODY = (
    "海边落日的拍摄参数其实很简单。先把白平衡固定住，再压低半档曝光。\n\n"
    "- 光圈优先，开到 f8 保证景深\n"
    "- 逆光时用反光板补一点面部细节\n"
    "- 拍完立即回看直方图，避免过曝\n\n"
    "这三条比滤镜更有用，剩下的交给现场光线。\n\n"
    "#落日拍照# #海边出片#"
)

_SNAPSHOT_AT = "2026-11-03T08:05:00+00:00"
_snapshot_counter = 0


def _make_job(title: str, body: str) -> dict:
    """创建一个内容任务（与 test_stage4 的夹具同构，避免把发布链拉进来）。"""
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO topic_cards
            (title, audience, user_problem, angle, content_function, score,
             evidence_ids, evidence_mode, knowledge_refs, status, created_at)
            VALUES (?, '测试人群', '测试问题', '测试角度', '教程', 80.0, '[]',
                    'self_experience_required', '[]', 'candidate', ?)
            """,
            (f"选题-{title}", utc_now()),
        )
        topic_id = cursor.lastrowid
    job = agent.create_job(topic_id)
    return agent.update_job(job["id"], {"selected_title": title, "body": body})


def _save_snapshot(
    *,
    title: str | None = None,
    body: str | None = None,
    topics: list[str] | None = None,
    author_id: str = "copy-guard-author",
) -> str:
    """写入一条被观察内容快照，返回 content_id（作为命中来源的审计依据）。"""
    global _snapshot_counter
    _snapshot_counter += 1
    content_id = f"copy-guard-fixture-{_snapshot_counter:02d}"
    collection.save_note_snapshot(
        content_id=content_id,
        source="manual",
        counts={"likes": 12},
        captured_at=_SNAPSHOT_AT,
        window_minutes=1440,
        author_id=author_id,
        title=title,
        body=body,
        topics=topics,
    )
    return content_id


def _replace_tail(text: str, keep_ratio: float) -> str:
    """保留前 keep_ratio 的原字符，其余替换成等长的改写文字。"""
    cut = int(len(text) * keep_ratio)
    pool = "换个说法看完这段就不要照搬原创内容需要自己重新组织表达。"
    tail = (pool * 4)[: max(1, len(text) - cut)]
    return text[:cut] + tail


def _similarity(left: str, right: str) -> float:
    """按闸门同一口径（摘要片段 + 12 字分片）复算 Jaccard，用于核对阈值。"""
    left_shingles = normalize.shingles(normalize.make_excerpt(left))
    right_shingles = normalize.shingles(normalize.make_excerpt(right))
    union = left_shingles | right_shingles
    if not union:
        return 0.0
    return len(left_shingles & right_shingles) / len(union)


def _copy_check(gate: dict) -> dict:
    return next(item for item in gate["checks"] if item["code"] == "copy_guard")


def _levels(report: dict) -> set[str]:
    return {item["level"] for item in report["hits"]}


# --- 规范化与指纹纯函数 ---------------------------------------------------


def test_normalize_fingerprint_functions_are_stable():
    # 全角转半角、去零宽/emoji、去空白、小写化：同文不同排版得到同一结果。
    assert normalize.normalize_text("  全角ＡＢＣ　表情🎉\u200b ") == "全角abc表情"
    assert normalize.text_sha256("你好 世界") == normalize.text_sha256("你好世界")
    assert normalize.text_sha256("") == ""
    assert normalize.text_sha256("   ") == ""

    # 摘要只在句末截断，不出现半个句子。
    excerpt = normalize.make_excerpt("甲乙丙丁。戊己庚辛。壬癸子丑。", limit=8)
    assert excerpt == "甲乙丙丁。"
    assert normalize.make_excerpt("短文本", limit=8) == "短文本"
    assert normalize.make_excerpt("", limit=8) == ""

    # 标签签名：去 #、去重、排序后稳定（按码位排序）。
    assert normalize.tag_signature(["#穿搭", "穿搭", "美妆", "穿搭"]) == "穿搭|美妆"
    assert normalize.tag_signature([]) == ""

    # 结构签名可复现，且只包含可解释的结构量。
    signature = normalize.structure_signature(_STRUCT_BODY_A)
    assert signature == normalize.structure_signature(_STRUCT_BODY_A)
    assert signature == "v1:p3:s6:l0:e0"

    # 分片：12 字窗口，长度 14 的文本应得到 3 个分片。
    pieces = normalize.shingles("一二三四五六七八九十甲乙丙丁")
    assert len(pieces) == 3
    assert all(len(piece) == content_gate.COPY_SHINGLE_SIZE for piece in pieces)


def test_save_note_snapshot_persists_fingerprints_and_marks_missing_body():
    body = "第一段正文内容。第二段正文内容，用于验证指纹落库。"
    content_id = _save_snapshot(
        title="指纹落库测试标题丙",
        body=body,
        topics=["标签甲", "标签乙"],
        author_id="fingerprint-author",
    )
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM note_snapshots WHERE content_id = ?", (content_id,)
        ).fetchone()
    assert row["body_sha256"] == normalize.text_sha256(body)
    assert row["title_sha256"] == normalize.text_sha256("指纹落库测试标题丙")
    assert row["tag_signature"] == normalize.tag_signature(["标签甲", "标签乙"])
    assert row["structure_signature"] == normalize.structure_signature(body)
    assert row["body_excerpt"] == normalize.make_excerpt(body)
    assert row["body_excerpt"], "正文指纹必须真实落库，不能是空串"

    # 正文缺失：相关列保持 NULL，field_status 明确记 missing（不是补空串）。
    missing_id = _save_snapshot(title="无正文快照测试丁")
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM note_snapshots WHERE content_id = ?", (missing_id,)
        ).fetchone()
    assert row["body_sha256"] is None
    assert row["body_excerpt"] is None
    assert row["structure_signature"] == ""
    assert json.loads(row["field_status_json"])["body"] == "missing"


# --- a) 标题精确重复 ------------------------------------------------------


def test_title_only_copy_blocks_title_level_not_body_level():
    observed_title = "通勤时间利用清单甲"
    observed_body = (
        "先记录一下自己的通勤路线，再把沿途能利用的时间段列出来。"
        "地铁上的四十分钟适合听播客，走路换乘的十分钟适合整理当天要做的事。"
        "剩下的时间留给休息，不要全部塞满。"
    )
    content_id = _save_snapshot(
        title=observed_title, body=observed_body, author_id="title-source-author"
    )
    job = _make_job(
        observed_title,
        "周末整理冰箱的时候顺手做一份清单，把临期的食材放在最外层。"
        "采购只按清单来，避免被促销带走。做完这些再考虑添置收纳盒。",
    )
    gate = content_gate.evaluate(job["id"])
    report = gate["copy_guard"]

    assert report["status"] == content_gate.BLOCK
    assert _levels(report) == {content_gate.COPY_LEVEL_TITLE}
    assert "body_exact" not in _levels(report)
    assert "body_similar" not in _levels(report)
    assert content_id in report["source_ids"]
    hit = report["hits"][0]
    assert hit["content_id"] == content_id
    assert hit["author_id"] == "title-source-author"
    assert hit["captured_at"] == _SNAPSHOT_AT
    assert hit["severity"] == content_gate.BLOCK
    assert gate["can_publish"] is False


# --- b) 正文精确重复 ------------------------------------------------------


def test_body_only_copy_blocks_body_level_without_title_hit():
    content_id = _save_snapshot(
        title="收纳流程对照标题戊", body=_BASE_BODY, author_id="body-source-author"
    )
    job = _make_job("春季衣橱整理思路己", _BASE_BODY)
    gate = content_gate.evaluate(job["id"])
    report = gate["copy_guard"]

    assert report["status"] == content_gate.BLOCK
    assert content_gate.COPY_LEVEL_BODY in _levels(report)
    assert content_gate.COPY_LEVEL_TITLE not in _levels(report)
    body_hits = [
        item for item in report["hits"] if item["level"] == content_gate.COPY_LEVEL_BODY
    ]
    assert any(item["content_id"] == content_id for item in body_hits)
    assert all(item["severity"] == content_gate.BLOCK for item in body_hits)
    assert gate["can_publish"] is False


# --- c) 长句/段落高相似 ---------------------------------------------------


def test_high_similarity_blocks():
    base = _BASE_BODY
    _save_snapshot(title="高相似对照标题庚", body=base)
    candidate = _replace_tail(base, keep_ratio=0.98)
    expected = _similarity(candidate, base)
    # 先证明构造出的样本确实落在「整段搬运」区间，阈值才有意义。
    assert expected >= content_gate.COPY_SIMILARITY_BLOCK, expected

    gate = content_gate.evaluate(_make_job("高相似检测标题辛", candidate)["id"])
    report = gate["copy_guard"]
    assert report["status"] == content_gate.BLOCK
    similarity_hits = [
        item
        for item in report["hits"]
        if item["level"] == content_gate.COPY_LEVEL_SIMILARITY
    ]
    assert similarity_hits
    assert all(item["severity"] == content_gate.BLOCK for item in similarity_hits)
    assert any(
        abs(item["score"] - round(expected, 4)) < 1e-6 for item in similarity_hits
    )


def test_similarity_between_thresholds_warns_only():
    base = _BASE_BODY
    _save_snapshot(title="中相似对照标题壬", body=base)
    candidate = _replace_tail(base, keep_ratio=0.85)
    expected = _similarity(candidate, base)
    # 0.60 ≤ J < 0.85：高度相似但未到整段搬运，只告警。
    assert content_gate.COPY_SIMILARITY_WARN <= expected < content_gate.COPY_SIMILARITY_BLOCK

    gate = content_gate.evaluate(_make_job("中相似检测标题癸", candidate)["id"])
    report = gate["copy_guard"]
    assert report["status"] == content_gate.WARN
    similarity_hits = [
        item
        for item in report["hits"]
        if item["level"] == content_gate.COPY_LEVEL_SIMILARITY
    ]
    assert similarity_hits
    assert all(item["severity"] == content_gate.WARN for item in similarity_hits)
    assert gate["copy_guard"]["blocking"] == []


# --- d) 标签集合高重合 ----------------------------------------------------


def test_tag_overlap_warns_with_source():
    tags = ["职场穿搭", "通勤穿搭", "小个子穿搭", "显高技巧"]
    content_id = _save_snapshot(
        title="标签对照标题子",
        body="这段正文只用于构造标签对照样本，与候选正文完全不同。",
        topics=tags,
    )
    job = _make_job("通勤穿搭取舍参考丑", _TAG_BODY)
    report = content_gate.evaluate(job["id"])["copy_guard"]

    assert content_gate.COPY_LEVEL_TAGS in _levels(report)
    assert report["status"] == content_gate.WARN
    tag_hits = [
        item for item in report["hits"] if item["level"] == content_gate.COPY_LEVEL_TAGS
    ]
    assert any(item["content_id"] == content_id for item in tag_hits)
    assert all(item["severity"] == content_gate.WARN for item in tag_hits)
    assert all(item["score"] == 1.0 for item in tag_hits)


# --- e) 结构高度重合（只提示）--------------------------------------------


def test_structure_overlap_warns_only():
    # 先确认两个正文结构签名相同但内容不同，否则用例本身没有意义。
    assert normalize.structure_signature(_STRUCT_BODY_A) == (
        normalize.structure_signature(_STRUCT_BODY_B)
    )
    assert normalize.shingles(_STRUCT_BODY_A) != normalize.shingles(_STRUCT_BODY_B)
    _save_snapshot(title="结构对照标题寅", body=_STRUCT_BODY_A)

    job = _make_job("结构对照候选标题卯", _STRUCT_BODY_B)
    report = content_gate.evaluate(job["id"])["copy_guard"]

    assert content_gate.COPY_LEVEL_STRUCTURE in _levels(report)
    assert report["status"] == content_gate.WARN
    structure_hits = [
        item
        for item in report["hits"]
        if item["level"] == content_gate.COPY_LEVEL_STRUCTURE
    ]
    assert all(item["severity"] == content_gate.WARN for item in structure_hits)


# --- 误报控制：正常原创内容不能被拦 --------------------------------------


def test_original_content_is_not_flagged():
    job = _make_job(_ORIGINAL_TITLE, _ORIGINAL_BODY)
    gate = content_gate.evaluate(job["id"])
    report = gate["copy_guard"]

    assert report["status"] == content_gate.PASS
    assert report["hits"] == []
    assert "copy_guard" not in {item["code"] for item in gate["blocking"]}
    assert "source_copy" not in {item["code"] for item in gate["blocking"]}


# --- 正文缺失：insufficient，不是通过 -------------------------------------


def test_missing_candidate_body_is_insufficient_not_pass():
    job = _make_job("空正文复制检测辰", "")
    gate = content_gate.evaluate(job["id"])
    report = gate["copy_guard"]

    assert report["status"] == content_gate.INSUFFICIENT
    assert report["data_status"] == content_gate.INSUFFICIENT
    assert report["insufficient_reasons"]
    assert "正文为空" in report["detail"]
    assert "insufficient" in report["detail"]
    assert "copy_guard" not in {item["code"] for item in gate["blocking"]}


def test_missing_observed_body_is_insufficient(monkeypatch):
    """历史快照只有标题、没有正文指纹时，正文层级必须明确 insufficient。"""
    legacy_record = {
        "content_id": "legacy-title-only",
        "author_id": "legacy-author",
        "source": "manual",
        "source_tier": "A",
        "captured_at": _SNAPSHOT_AT,
        "title": "历史标题巳",
        "title_norm": normalize.normalize_text("历史标题巳"),
        "title_sha": None,
        "body_sha256": None,
        "body_excerpt": None,
        "tag_signature": "",
        "structure_signature": "",
    }
    monkeypatch.setattr(
        content_gate,
        "_observed_titles_and_bodies",
        lambda limit=0: ({"历史标题巳"}, {"legacy-title-only": legacy_record}),
    )
    report = content_gate.detect_copy(
        title="另一条完全不同的候选午",
        body="这是一段足够长的候选正文，用于验证历史快照缺少正文指纹时的处置方式。",
    )
    assert report["data_status"] == content_gate.INSUFFICIENT
    assert report["status"] == content_gate.INSUFFICIENT
    assert any("正文指纹" in reason for reason in report["insufficient_reasons"])


# --- 审计字段：规则版本 + 来源 content_id ---------------------------------


def test_gate_result_exposes_rule_version_and_source_ids():
    content_id = _save_snapshot(
        title="审计用对照标题未", body=_BASE_BODY, author_id="audit-author"
    )
    job = _make_job("审计用候选标题申", _BASE_BODY)
    gate = content_gate.evaluate(job["id"])

    assert normalize.COPY_GUARD_VERSION == content_gate.COPY_GUARD_VERSION
    assert gate["copy_guard"]["rule_version"] == normalize.COPY_GUARD_VERSION
    check = _copy_check(gate)
    assert check["rule_version"] == normalize.COPY_GUARD_VERSION
    assert content_id in gate["copy_guard"]["source_ids"]
    assert content_id in check["source_content_ids"]

    source_hits = [
        item for item in check["hits"] if item["content_id"] == content_id
    ]
    assert source_hits
    assert source_hits[0]["author_id"] == "audit-author"
    assert source_hits[0]["captured_at"] == _SNAPSHOT_AT
    assert check["data_status"] == "ok"

    # 旧口径 source_copy 仍保留：命中原文时阻断，明细给出可追溯来源。
    source_copy = next(
        item for item in gate["checks"] if item["code"] == "source_copy"
    )
    assert source_copy["status"] == content_gate.BLOCK
    assert "来源" in source_copy["detail"]
    assert content_id in gate["copy_guard"]["source_ids"]


def test_copy_guard_never_rewrites_content():
    """5.6：检测只做阻断/提示，不得自动改写文案去规避检测。"""
    copied_body = _BASE_BODY
    _save_snapshot(title="不可改写对照标题酉", body=copied_body)
    original_title = "不可改写候选标题戌"
    job = _make_job(original_title, copied_body)

    gate = content_gate.evaluate(job["id"])
    assert gate["can_publish"] is False
    assert gate["copy_guard"]["status"] == content_gate.BLOCK

    after = agent.get_job(job["id"])
    assert after["selected_title"] == original_title
    assert after["body"] == copied_body
