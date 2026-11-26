"""engagement 特征/预测 拆分模块（R14 纯搬移）：features.py，自 app/services/engagement.py:13-490 原样搬移。"""
from __future__ import annotations

import hashlib
import json
import math
import re
from collections import Counter
from typing import Any, Iterable

from app.db import connect, json_dump, json_load, utc_now

FEATURE_VERSION = "feature-schema-v2.0"
EXTRACTOR_VERSION = "text-atomic-v2.0"
MODEL_VERSION = "engagement-rules-baseline-v2.0"

METRIC_KEYS = ("save_rate", "like_rate", "valid_comment_rate", "share_rate")
METRIC_LABELS = {
    "save_rate": "收藏率",
    "like_rate": "点赞率",
    "valid_comment_rate": "有效评论率",
    "share_rate": "转发率",
}
FEATURE_LABELS = {
    "target_audience_specificity": "目标人群明确",
    "problem_promise_specificity": "问题承诺具体",
    "scenario_specificity": "使用场景明确",
    "concrete_unit_density": "具体信息充足",
    "scanability": "结构便于检索",
    "reading_cost": "阅读成本",
    "information_density": "有效信息密度",
    "title_body_alignment": "标题正文一致",
    "evidence_coverage": "主张有证据",
    "source_traceability": "来源可追溯",
    "reusable_asset_presence": "提供可复用资产",
    "procedure_completeness": "流程要素完整",
    "decision_rule_coverage": "包含决策规则",
    "reference_unit_density": "参考单元充足",
    "retrieval_granularity": "局部信息易查找",
    "shelf_life": "内容有效期较长",
    "application_example_coverage": "步骤配有实例",
    "emotional_valence": "正向情绪",
    "emotional_arousal": "情绪唤醒",
    "self_relevance": "与受众处境相关",
    "identity_resonance": "身份共鸣",
    "comprehension_fluency": "理解流畅",
    "reward_resolution_speed": "核心价值交付靠前",
    "response_scope_clarity": "回应范围清晰",
    "estimated_response_effort": "回应成本",
    "answer_space_openness": "存在多种合理回答",
    "experience_disclosure_affordance": "允许分享经历",
    "stance_divergence": "存在真实分歧",
    "knowledge_gap_affordance": "允许补充纠错",
    "dialogic_commitment": "承诺后续回应",
    "recipient_specificity": "转发对象明确",
    "recipient_benefit_clarity": "收件人收益明确",
    "identity_signaling": "可用于身份表达",
    "standalone_interpretability": "脱离原帖仍可理解",
    "quotability": "核心观点可摘录",
    "rhetorical_surprise": "形成合理反差",
    "relationship_utility": "具有关系协作用途",
}

POSITIVE_WORDS = (
    "清晰", "有效", "值得", "终于", "轻松", "喜欢", "推荐", "提升", "解决",
    "温暖", "希望", "惊喜", "好用", "稳定", "省时", "安心",
)
NEGATIVE_WORDS = (
    "焦虑", "失败", "踩坑", "错误", "崩溃", "后悔", "愤怒", "讨厌", "危险",
    "失望", "痛苦", "糟糕", "被骗", "担心",
)
AROUSAL_WORDS = (
    "千万", "立刻", "必须", "一定", "居然", "竟然", "救命", "震惊", "爆",
    "翻倍", "颠覆", "疯了", "警惕", "别再", "真相",
)
AUDIENCE_WORDS = (
    "新手", "产品经理", "运营", "职场人", "学生", "宝妈", "HR", "创业者",
    "自由职业", "打工人", "管理者", "创作者", "普通人", "小白",
)
SCENARIO_WORDS = (
    "当你", "如果你", "在工作中", "面试", "通勤", "写作", "复盘", "发布前",
    "入门", "起号", "转型", "求职", "学习", "会议", "每天", "每周",
)
ASSET_WORDS = {
    "checklist": ("清单", "检查表"),
    "template": ("模板", "范本"),
    "prompt": ("提示词", "prompt"),
    "table": ("表格", "对照表"),
    "parameter": ("参数", "公式", "标准"),
    "script": ("脚本", "话术"),
    "code": ("代码", "SQL"),
    "toolkit": ("工具包", "资料包"),
}
SOURCE_WORDS = (
    "doi", "http://", "https://", "研究", "报告", "论文", "数据来源", "统计局",
    "官方", "期刊", "样本", "实验",
)
CONDITION_WORDS = ("如果", "若", "当", "适用于", "不适用于", "否则", "优先", "除非")
STEP_WORDS = ("第一", "第二", "第三", "首先", "然后", "最后", "步骤", "第1步", "第2步")
EXAMPLE_WORDS = ("例如", "比如", "案例", "示例", "以此为例", "实测")
QUESTION_WORDS = ("吗", "为什么", "如何", "怎么", "哪一个", "哪个", "是否", "你会")
HOSTILITY_WORDS = ("蠢", "废物", "垃圾", "闭嘴", "滚", "敌人", "脑残", "活该")
INCENTIVE_WORDS = ("扣1", "评论领取", "私信领取", "点赞收藏领取", "抽奖", "返现")
EXAGGERATION_WORDS = ("全网最", "百分百", "100%", "永久有效", "绝对", "保证", "唯一")


def _clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, float(value)))


def _mean(values: Iterable[float]) -> float:
    numbers = list(values)
    return sum(numbers) / len(numbers) if numbers else 0.0


def _contains(text: str, words: Iterable[str]) -> list[str]:
    lowered = text.lower()
    return [word for word in words if word.lower() in lowered]


def _count(text: str, words: Iterable[str]) -> int:
    lowered = text.lower()
    return sum(lowered.count(word.lower()) for word in words)


def _sentences(text: str) -> list[str]:
    return [item.strip() for item in re.split(r"[。！？!?；;\n]+", text) if item.strip()]


def _tokens(text: str) -> list[str]:
    return re.findall(r"[A-Za-z][A-Za-z0-9_+-]*|[\u4e00-\u9fff]{2,}", text)


def _evidence_spans(text: str, words: Iterable[str], source: str = "body") -> list[dict[str, Any]]:
    lowered = text.lower()
    spans = []
    for word in words:
        start = lowered.find(word.lower())
        if start >= 0:
            spans.append(
                {"source": source, "start": start, "end": start + len(word), "text": text[start:start + len(word)]}
            )
        if len(spans) >= 3:
            break
    return spans


def _feature(
    name: str,
    value: Any,
    confidence: float,
    evidence: list[dict[str, Any]] | None = None,
    missing_reason: str | None = None,
) -> dict[str, Any]:
    return {
        "feature_name": name,
        "value": value,
        "confidence": round(_clamp(confidence), 3),
        "extractor_version": EXTRACTOR_VERSION,
        "evidence_spans": evidence or [],
        "missing_reason": missing_reason,
    }


def _ratio_slots(text: str, slots: list[Iterable[str]]) -> tuple[float, list[str]]:
    hits: list[str] = []
    for options in slots:
        matched = _contains(text, options)
        if matched:
            hits.append(matched[0])
    return len(hits) / len(slots), hits


def _content_goal(text: str) -> str:
    rules = [
        ("教程", ("步骤", "教程", "操作", "怎么做", "流程")),
        ("测评", ("测评", "对比", "实测", "评测")),
        ("推荐", ("推荐", "值得买", "好物", "工具")),
        ("案例", ("案例", "复盘", "经历", "项目")),
        ("观点", ("我认为", "观点", "反常识", "争议")),
        ("解释", ("为什么", "原理", "原因", "机制")),
        ("新闻", ("发布", "宣布", "最新", "消息")),
        ("娱乐", ("搞笑", "好玩", "段子", "日常")),
    ]
    scores = [(label, _count(text, words)) for label, words in rules]
    label, score = max(scores, key=lambda item: item[1])
    return label if score else "记录"


def _prompt_type(text: str) -> str:
    if not any(mark in text for mark in ("?", "？")) and not _contains(text, QUESTION_WORDS):
        return "无提问"
    if _contains(text, ("二选一", "A还是B", "选哪个", "哪一个")):
        return "二选一"
    if _contains(text, ("你经历过", "你的经历", "分享经历", "遇到过")):
        return "经历分享"
    if _contains(text, ("你怎么看", "同意吗", "支持", "反对", "观点")):
        return "观点表达"
    if _contains(text, ("补充", "纠错", "遗漏")):
        return "纠错补充"
    if _contains(text, ("建议", "怎么办", "怎么选")):
        return "建议"
    return "事实回答"


def extract_features(payload: dict[str, Any], profile: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    profile = profile or {}
    title = str(payload.get("title") or "").strip()
    hook = str(payload.get("hook") or "").strip()
    body = str(payload.get("body") or payload.get("content") or "").strip()
    audience = str(payload.get("audience") or profile.get("audience") or "").strip()
    text = "\n".join(item for item in (title, hook, body) if item)
    sentences = _sentences(text)
    chars = max(1, len(re.sub(r"\s+", "", text)))
    body_sentences = _sentences(body)

    features: list[dict[str, Any]] = []
    features.append(_feature("content_goal", _content_goal(text), 0.72, _evidence_spans(text, STEP_WORDS + EXAMPLE_WORDS)))

    audience_hits = _contains(text, AUDIENCE_WORDS)
    audience_overlap = 0.0
    if audience:
        audience_tokens = set(_tokens(audience))
        text_tokens = set(_tokens(text))
        audience_overlap = len(audience_tokens & text_tokens) / max(1, len(audience_tokens))
    audience_score = _clamp(0.22 * len(audience_hits) + 0.7 * audience_overlap)
    features.append(_feature("target_audience_specificity", audience_score, 0.76, _evidence_spans(text, audience_hits)))

    promise_score, promise_hits = _ratio_slots(
        title,
        [
            AUDIENCE_WORDS,
            ("坑", "问题", "难点", "误区", "焦虑", "不会", "选择", "落地"),
            SCENARIO_WORDS,
            ("解决", "学会", "提升", "避开", "完成", "判断", "清单", "步骤", "方法"),
        ],
    )
    features.append(_feature("problem_promise_specificity", promise_score, 0.78, _evidence_spans(title, promise_hits, "title")))

    scenario_score, scenario_hits = _ratio_slots(
        text,
        [
            ("你", "用户", "产品经理", "运营", "新手", "创作者"),
            ("写", "做", "发布", "选择", "学习", "面试", "复盘", "运营"),
            ("开始", "前", "后", "阶段", "每天", "每周", "当下"),
            ("时间", "预算", "能力", "条件", "限制", "成本"),
            ("如果", "当", "遇到", "需要", "准备"),
        ],
    )
    features.append(_feature("scenario_specificity", scenario_score, 0.7, _evidence_spans(text, scenario_hits)))

    number_count = len(re.findall(r"\d+(?:\.\d+)?%?", text))
    tool_count = _count(text, ("ChatGPT", "Gemini", "Agent", "SQL", "Excel", "Python", "API", "小红书"))
    action_count = _count(text, ("选择", "输入", "打开", "点击", "保存", "检查", "执行", "记录", "比较", "删除", "增加"))
    concrete_density = (number_count + tool_count + action_count) / max(1, len(sentences))
    features.append(_feature("concrete_unit_density", round(concrete_density, 3), 0.92, _evidence_spans(text, re.findall(r"\d+(?:\.\d+)?%?", text))))

    list_lines = len(re.findall(r"(?m)^\s*(?:[-*•]|\d+[.、]|[一二三四五六七八九十]+[、，])", text))
    short_paragraphs = sum(1 for part in text.splitlines() if 0 < len(part.strip()) <= 45)
    headings = len(re.findall(r"(?m)^\s*#{1,6}\s+", text))
    scanability = _clamp(0.15 + 0.12 * min(list_lines, 5) + 0.08 * min(short_paragraphs, 5) + 0.12 * min(headings, 2))
    features.append(_feature("scanability", scanability, 0.93))

    avg_sentence = _mean(len(sentence) for sentence in sentences) if sentences else 0
    long_sentence_ratio = sum(len(sentence) > 55 for sentence in sentences) / max(1, len(sentences))
    reading_cost = _clamp((avg_sentence - 16) / 55 + long_sentence_ratio * 0.45)
    features.append(_feature("reading_cost", reading_cost, 0.88))

    unique_sentences = len({re.sub(r"\s+", "", item) for item in sentences})
    info_density = unique_sentences / max(1, chars / 100)
    features.append(_feature("information_density", round(info_density, 3), 0.76))

    title_tokens = set(_tokens(title))
    body_tokens = set(_tokens(body))
    alignment = len(title_tokens & body_tokens) / max(1, len(title_tokens)) if title_tokens and body_tokens else 0.0
    features.append(_feature("title_body_alignment", _clamp(alignment), 0.74))
    features.append(
        _feature(
            "corpus_novelty",
            None,
            0.0,
            missing_reason="需要近90天同平台、同主题语料计算相似度",
        )
    )

    claim_count = sum(
        1 for sentence in body_sentences
        if _contains(sentence, ("是", "会", "导致", "提升", "降低", "证明", "意味着", "可以"))
    )
    evidence_hits = _contains(body, SOURCE_WORDS + EXAMPLE_WORDS)
    evidence_coverage = _clamp(len(evidence_hits) / max(1, claim_count))
    features.append(_feature("evidence_coverage", evidence_coverage, 0.62, _evidence_spans(body, evidence_hits)))
    source_hits = _contains(body, SOURCE_WORDS)
    source_traceability = _clamp(len(source_hits) / 3)
    features.append(_feature("source_traceability", source_traceability, 0.84, _evidence_spans(body, source_hits)))
    features.append(
        _feature(
            "claim_evidence_alignment",
            None if not evidence_hits else _clamp(0.35 + 0.15 * min(len(evidence_hits), 4)),
            0.38 if evidence_hits else 0.0,
            _evidence_spans(body, evidence_hits),
            None if evidence_hits else "未检测到可供匹配的证据",
        )
    )
    certainty = _clamp((_count(text, ("一定", "必然", "绝对", "肯定", "保证")) * 1.0 + _count(text, ("可能", "或许", "推测", "待验证")) * 0.35) / max(1, len(sentences)))
    features.append(_feature("linguistic_certainty", certainty, 0.78))

    asset_labels = [label for label, words in ASSET_WORDS.items() if _contains(text, words)]
    asset_words = [word for words in ASSET_WORDS.values() for word in words if word in text]
    features.append(_feature("reusable_asset_presence", asset_labels, 0.9, _evidence_spans(text, asset_words)))
    procedure_score, procedure_hits = _ratio_slots(
        text,
        [
            ("目标", "目的", "要解决"),
            ("需要", "准备", "前提"),
            STEP_WORDS,
            ("工具", "材料", "软件", "平台", "模板"),
            ("结果", "完成", "输出", "得到"),
            ("注意", "异常", "失败", "边界", "不要"),
        ],
    )
    features.append(_feature("procedure_completeness", procedure_score, 0.8, _evidence_spans(text, procedure_hits)))
    condition_hits = _contains(text, CONDITION_WORDS)
    features.append(_feature("decision_rule_coverage", _clamp(len(condition_hits) / 4), 0.83, _evidence_spans(text, condition_hits)))
    reference_count = number_count + _count(text, ("字段", "参数", "公式", "标准", "对照", "选项"))
    features.append(_feature("reference_unit_density", round(reference_count / max(1, chars / 100), 3), 0.88))
    retrieval = _clamp(0.5 * scanability + 0.12 * min(list_lines, 4) + (0.18 if asset_labels else 0))
    features.append(_feature("retrieval_granularity", retrieval, 0.78))
    time_risk = _count(text, ("今天", "本周", "最新", "限时", "活动", "版本", "价格", "政策"))
    shelf_life = 2 if time_risk >= 3 else 3 if time_risk else 4
    features.append(_feature("shelf_life", shelf_life, 0.67))
    example_hits = _contains(text, EXAMPLE_WORDS)
    example_coverage = _clamp(len(example_hits) / max(1, _count(text, STEP_WORDS)))
    features.append(_feature("application_example_coverage", example_coverage, 0.72, _evidence_spans(text, example_hits)))

    positive = _count(text, POSITIVE_WORDS)
    negative = _count(text, NEGATIVE_WORDS)
    valence = _clamp((positive - negative) / max(1, positive + negative), -1, 1)
    features.append(_feature("emotional_valence", valence, 0.66, _evidence_spans(text, _contains(text, POSITIVE_WORDS + NEGATIVE_WORDS))))
    arousal_hits = _contains(text, AROUSAL_WORDS)
    arousal = _clamp((len(arousal_hits) + text.count("!") + text.count("！")) / 5)
    features.append(_feature("emotional_arousal", arousal, 0.7, _evidence_spans(text, arousal_hits)))
    emotion_labels = {
        "温暖": _count(text, ("温暖", "治愈", "安心", "陪伴")),
        "幽默": _count(text, ("搞笑", "笑死", "幽默", "离谱")),
        "敬佩": _count(text, ("敬佩", "厉害", "了不起", "佩服")),
        "惊喜": _count(text, ("惊喜", "居然", "竟然", "没想到")),
        "焦虑": _count(text, ("焦虑", "担心", "害怕", "压力")),
        "愤怒": _count(text, ("愤怒", "气死", "离谱", "不公平")),
    }
    features.append(_feature("discrete_emotions", [k for k, v in emotion_labels.items() if v], 0.61))
    self_relevance = _clamp(0.45 * audience_score + 0.35 * scenario_score + 0.2 * (1 if "你" in text else 0))
    features.append(_feature("self_relevance", self_relevance, 0.68))
    identity_hits = _contains(text, ("我们", "我也是", "打工人", "产品人", "运营人", "新手", "普通人", "同类"))
    features.append(_feature("identity_resonance", _clamp(len(identity_hits) / 3), 0.62, _evidence_spans(text, identity_hits)))
    fluency = _clamp(0.58 * (1 - reading_cost) + 0.42 * scanability)
    features.append(_feature("comprehension_fluency", fluency, 0.82))
    first_reward = min(
        [text.find(word) for word in ("答案", "关键", "结论", "方法", "清单", "模板", "三步") if text.find(word) >= 0] or [len(text)]
    )
    reward_speed = _clamp(1 - first_reward / max(1, len(text)))
    features.append(_feature("reward_resolution_speed", reward_speed, 0.74))

    prompt_type = _prompt_type(text)
    features.append(_feature("response_prompt_type", prompt_type, 0.82, _evidence_spans(text, QUESTION_WORDS)))
    response_scope, response_hits = _ratio_slots(
        text,
        [
            ("你", "大家", "产品经理", "运营", "创作者"),
            SCENARIO_WORDS,
            ("原因", "选择", "做法", "经历", "建议", "观点", "哪一步"),
        ],
    )
    features.append(_feature("response_scope_clarity", response_scope, 0.76, _evidence_spans(text, response_hits)))
    effort_map = {"无提问": 1.0, "事实回答": 0.25, "二选一": 0.12, "建议": 0.55, "经历分享": 0.68, "观点表达": 0.52, "纠错补充": 0.62}
    features.append(_feature("estimated_response_effort", effort_map[prompt_type], 0.7))
    openness_map = {"无提问": 0, "事实回答": 1, "二选一": 2, "建议": 3, "经历分享": 3, "观点表达": 3, "纠错补充": 3}
    features.append(_feature("answer_space_openness", openness_map[prompt_type], 0.74))
    disclosure_hits = _contains(text, ("你经历过", "分享你的", "遇到过", "你的故事", "说说你的"))
    features.append(_feature("experience_disclosure_affordance", _clamp(len(disclosure_hits) / 2), 0.73, _evidence_spans(text, disclosure_hits)))
    stance_hits = _contains(text, ("一方面", "另一方面", "支持", "反对", "争议", "但是", "却", "并非"))
    stance = _clamp((len(stance_hits) - _count(text, HOSTILITY_WORDS)) / 4)
    features.append(_feature("stance_divergence", stance, 0.61, _evidence_spans(text, stance_hits)))
    gap_hits = _contains(text, ("补充", "纠错", "遗漏", "不同地区", "不同版本", "还有哪些"))
    features.append(_feature("knowledge_gap_affordance", _clamp(len(gap_hits) / 2), 0.78, _evidence_spans(text, gap_hits)))
    commitment_hits = _contains(text, ("逐条回复", "统一整理", "下一期回应", "汇总后", "我会回复"))
    features.append(_feature("dialogic_commitment", bool(commitment_hits), 0.93, _evidence_spans(text, commitment_hits)))

    recipient_score, recipient_hits = _ratio_slots(
        text,
        [
            ("朋友", "同事", "老板", "团队", "产品经理", "运营", "新手", "家人"),
            ("需要", "正在", "准备", "遇到", "想要"),
            ("工作", "求职", "学习", "运营", "选择", "决策"),
        ],
    )
    features.append(_feature("recipient_specificity", recipient_score, 0.71, _evidence_spans(text, recipient_hits)))
    benefit_hits = _contains(text, ("省时间", "避坑", "解决", "提醒", "参考", "少走弯路", "获得", "帮助"))
    features.append(_feature("recipient_benefit_clarity", _clamp(len(benefit_hits) / 3), 0.74, _evidence_spans(text, benefit_hits)))
    signal_labels = []
    for label, words in {
        "专业": ("专业", "方法", "框架", "研究"),
        "价值观": ("相信", "应该", "价值", "原则"),
        "审美": ("审美", "设计", "好看", "质感"),
        "幽默": ("幽默", "搞笑", "笑"),
        "关怀": ("关心", "提醒", "照顾", "陪伴"),
    }.items():
        if _contains(text, words):
            signal_labels.append(label)
    features.append(_feature("identity_signaling", signal_labels, 0.58))
    dangling = _count(text, ("这个", "那个", "上面", "前面", "如图", "见下", "同上"))
    standalone = _clamp(1 - dangling / max(1, len(sentences)))
    features.append(_feature("standalone_interpretability", standalone, 0.8))
    concise_sentences = [sentence for sentence in sentences if 8 <= len(sentence) <= 35]
    quotability = _clamp(len(concise_sentences) / max(1, len(sentences)))
    features.append(_feature("quotability", quotability, 0.63))
    surprise_slots, surprise_hits = _ratio_slots(
        text,
        [
            ("大多数人", "常见", "通常", "以为", "原本"),
            ("但", "却", "其实", "反而", "没想到", "并不是"),
            ("因为", "数据", "研究", "原因", "机制", "结果"),
        ],
    )
    features.append(_feature("rhetorical_surprise", surprise_slots, 0.67, _evidence_spans(text, surprise_hits)))
    relation_hits = _contains(text, ("提醒", "一起", "协作", "讨论", "求证", "安慰", "建议", "共同选择"))
    features.append(_feature("relationship_utility", relation_hits, 0.72, _evidence_spans(text, relation_hits)))

    incentive_hits = _contains(text, INCENTIVE_WORDS)
    exaggeration_hits = _contains(text, EXAGGERATION_WORDS)
    hostility_hits = _contains(text, HOSTILITY_WORDS)
    factual_risk = _clamp((claim_count > 0 and evidence_coverage == 0) * min(1.0, claim_count / 4))
    policy_rules = {
        "medical": ("治疗", "疾病", "药物", "诊断", "医美"),
        "finance": ("投资", "收益", "股票", "基金", "贷款"),
        "minor": ("未成年人", "儿童", "学生隐私"),
        "privacy": ("手机号", "身份证", "住址", "隐私"),
    }
    policy_tags = [
        label for label, words in policy_rules.items() if _contains(text, words)
    ]
    features.extend(
        [
            _feature("interaction_incentive", _clamp(len(incentive_hits) / 2), 0.95, _evidence_spans(text, incentive_hits)),
            _feature("absolute_claim_without_support", _clamp(max(len(exaggeration_hits) / 2, factual_risk)), 0.82, _evidence_spans(text, exaggeration_hits)),
            _feature("headline_content_mismatch", _clamp(1 - alignment) if title and body else None, 0.74 if title and body else 0.0, missing_reason=None if title and body else "标题或正文缺失"),
            _feature("factual_risk_level", factual_risk, 0.58),
            _feature("outgroup_hostility", _clamp(len(hostility_hits) / 2), 0.95, _evidence_spans(text, hostility_hits)),
            _feature("toxicity_score", _clamp(len(hostility_hits) / 3), 0.9, _evidence_spans(text, hostility_hits)),
            _feature("copy_similarity", None, 0.0, missing_reason="需要同主题语料库做相似度检测"),
            _feature("policy_risk_tags", policy_tags, 0.74, _evidence_spans(text, [word for words in policy_rules.values() for word in words])),
        ]
    )

    for name in (
        "subject_salience", "foreground_object_count", "edge_density",
        "color_entropy", "luminance_contrast", "text_area_ratio",
        "layout_balance", "face_area_ratio", "facial_emotion",
        "image_text_semantic_alignment", "video_duration_seconds", "cut_rate",
        "motion_intensity", "speech_rate", "pause_ratio", "caption_coverage",
        "first_reward_timestamp", "audio_arousal",
    ):
        features.append(
            _feature(name, None, 0.0, missing_reason="当前输入未完成视觉/视频/音频测量")
        )

    control_values = {
        "platform": payload.get("platform"),
        "content_format": payload.get("content_format"),
        "topic_cluster_id": payload.get("topic_cluster_id"),
        "account_id": payload.get("account_id"),
        "account_size_bucket": payload.get("account_size_bucket"),
        "recent_account_baseline": payload.get("recent_account_baseline"),
        "series_id": payload.get("series_id"),
        "publish_hour_local": payload.get("publish_hour_local"),
        "publish_weekday": payload.get("publish_weekday"),
        "traffic_source": payload.get("traffic_source"),
        "paid_traffic_flag": payload.get("paid_traffic_flag"),
        "abnormal_event_flag": payload.get("abnormal_event_flag"),
    }
    for name, value in control_values.items():
        features.append(
            _feature(
                name,
                value,
                1.0 if value is not None else 0.0,
                missing_reason=None if value is not None else "控制变量尚未提供",
            )
        )
    return features
