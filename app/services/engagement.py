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


def _feature_map(features: list[dict[str, Any]]) -> dict[str, Any]:
    return {item["feature_name"]: item["value"] for item in features}


def _numeric(value: Any, default: float = 0.0) -> float:
    if value is None:
        return default
    if isinstance(value, bool):
        return 1.0 if value else 0.0
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, (list, dict, tuple, set)):
        return 1.0 if len(value) else 0.0
    return default


def _weighted_score(values: dict[str, Any], weights: dict[str, float], transforms: dict[str, Any] | None = None) -> tuple[float, dict[str, float]]:
    transforms = transforms or {}
    contributions: dict[str, float] = {}
    total_weight = 0.0
    for name, weight in weights.items():
        value = _numeric(values.get(name))
        if name in transforms:
            value = transforms[name](value)
        value = _clamp(value)
        contributions[name] = value * weight
        total_weight += weight
    return _clamp(sum(contributions.values()) / max(total_weight, 0.001)), contributions


def _cohort_percentile(metric: str, score: float, platform: str, content_format: str) -> tuple[float | None, int]:
    column = {
        "save_rate": "save_potential",
        "like_rate": "like_potential",
        "valid_comment_rate": "comment_potential",
        "share_rate": "share_potential",
    }[metric]
    with connect() as conn:
        rows = conn.execute(
            f"""
            SELECT {column} AS score FROM engagement_predictions
            WHERE entity_type = 'signal' AND platform = ? AND content_format = ?
              AND model_version = ? AND {column} IS NOT NULL
            """,
            (platform, content_format, MODEL_VERSION),
        ).fetchall()
    cohort = [float(row["score"]) for row in rows]
    if len(cohort) < 10:
        return None, len(cohort)
    percentile = (sum(value < score for value in cohort) + 0.5 * sum(value == score for value in cohort)) / len(cohort)
    return round(percentile, 3), len(cohort)


def predict(
    features: list[dict[str, Any]],
    platform: str,
    content_format: str,
    stage: str,
) -> dict[str, Any]:
    values = _feature_map(features)
    save_score, save_contrib = _weighted_score(
        values,
        {
            "reusable_asset_presence": 1.2, "procedure_completeness": 1.1,
            "decision_rule_coverage": 0.8, "reference_unit_density": 0.7,
            "retrieval_granularity": 1.0, "shelf_life": 0.7,
            "application_example_coverage": 0.8, "scanability": 0.8,
            "title_body_alignment": 0.7, "evidence_coverage": 0.6,
        },
        {
            "reference_unit_density": lambda x: x / 3,
            "shelf_life": lambda x: x / 4,
        },
    )
    like_score, like_contrib = _weighted_score(
        values,
        {
            "emotional_valence": 0.7, "emotional_arousal": 0.7,
            "self_relevance": 1.0, "identity_resonance": 1.0,
            "comprehension_fluency": 1.0, "reward_resolution_speed": 0.8,
            "problem_promise_specificity": 0.7, "title_body_alignment": 0.7,
        },
        {
            "emotional_valence": lambda x: (x + 1) / 2,
            "emotional_arousal": lambda x: 1 - abs(x - 0.6),
        },
    )
    comment_score, comment_contrib = _weighted_score(
        values,
        {
            "response_scope_clarity": 1.1, "estimated_response_effort": 0.9,
            "answer_space_openness": 0.9, "experience_disclosure_affordance": 0.9,
            "stance_divergence": 0.8, "knowledge_gap_affordance": 0.8,
            "dialogic_commitment": 0.6, "self_relevance": 0.7,
        },
        {
            "estimated_response_effort": lambda x: 1 - abs(x - 0.35) / 0.65,
            "answer_space_openness": lambda x: x / 3,
        },
    )
    share_score, share_contrib = _weighted_score(
        values,
        {
            "recipient_specificity": 1.1, "recipient_benefit_clarity": 1.1,
            "identity_signaling": 0.8, "standalone_interpretability": 0.9,
            "quotability": 0.7, "rhetorical_surprise": 0.8,
            "relationship_utility": 0.9, "evidence_coverage": 0.5,
        },
    )

    risk_values = [
        _numeric(values.get("interaction_incentive")),
        _numeric(values.get("absolute_claim_without_support")),
        _numeric(values.get("outgroup_hostility")),
        _numeric(values.get("toxicity_score")),
        _numeric(values.get("factual_risk_level")),
        _numeric(values.get("policy_risk_tags")),
    ]
    risk_score = _clamp(max(risk_values) * 0.65 + _mean(risk_values) * 0.35)
    quality_score = _clamp(
        _mean(
            [
                _numeric(values.get("title_body_alignment")),
                _numeric(values.get("comprehension_fluency")),
                _numeric(values.get("evidence_coverage")),
                1 - _numeric(values.get("reading_cost")),
            ]
        )
    )

    stages = {"topic": 0.47, "title": 0.53, "draft": 0.64, "final": 0.72, "signal": 0.62}
    measured = [item for item in features if item["value"] is not None]
    confidence = _clamp(
        stages.get(stage, 0.58)
        + min(0.08, len(measured) / max(1, len(features)) * 0.1)
        - (0.08 if content_format in {"image_text", "video"} else 0)
    )

    specs = {
        "save_rate": (save_score, save_contrib, 0.003, 0.058),
        "like_rate": (like_score, like_contrib, 0.010, 0.085),
        "valid_comment_rate": (comment_score, comment_contrib, 0.0005, 0.011),
        "share_rate": (share_score, share_contrib, 0.0005, 0.015),
    }
    predictions: dict[str, Any] = {}
    combined_contributions: dict[str, float] = {}
    for metric, (score, contributions, floor, span) in specs.items():
        expected = floor + span * score
        uncertainty = 0.34 + (1 - confidence) * 0.55
        percentile, cohort_size = _cohort_percentile(metric, score, platform, content_format)
        predictions[metric] = {
            "expected": round(expected, 4),
            "low": round(max(0.0, expected * (1 - uncertainty)), 4),
            "high": round(expected * (1 + uncertainty), 4),
            "potential_score": round(score, 3),
            "cohort_percentile": percentile,
            "cohort_size": cohort_size,
        }
        for name, contribution in contributions.items():
            combined_contributions[name] = max(combined_contributions.get(name, 0.0), contribution)

    dominant = max(METRIC_KEYS, key=lambda key: predictions[key]["potential_score"])
    sorted_positive = sorted(combined_contributions.items(), key=lambda item: item[1], reverse=True)
    top_positive = [
        {
            "feature_name": name,
            "label": FEATURE_LABELS.get(name, name),
            "value": values.get(name),
            "evidence_spans": next((item["evidence_spans"] for item in features if item["feature_name"] == name), []),
        }
        for name, _ in sorted_positive[:3]
    ]
    improvement_candidates = [
        name for name, _ in sorted(combined_contributions.items(), key=lambda item: item[1])
        if name in FEATURE_LABELS
    ]
    top_negative = [
        {"feature_name": name, "label": FEATURE_LABELS[name], "value": values.get(name)}
        for name in improvement_candidates[:2]
    ]
    missing = [
        item["feature_name"] for item in features
        if item["value"] is None and item["feature_name"] in {
            "claim_evidence_alignment", "subject_salience", "edge_density",
            "color_entropy", "text_area_ratio", "cut_rate", "speech_rate",
        }
    ]
    risk_level = "high" if risk_score >= 0.65 else "medium" if risk_score >= 0.35 else "low"
    return {
        "model_version": MODEL_VERSION,
        "feature_version": FEATURE_VERSION,
        "platform": platform,
        "content_format": content_format,
        "stage": stage,
        "estimate_kind": "uncalibrated_rules_baseline",
        "calibration_status": "cold_start_untrained",
        "predictions": predictions,
        "dominant_potential": dominant,
        "dominant_potential_label": METRIC_LABELS[dominant],
        "quality_score": round(quality_score, 3),
        "risk_score": round(risk_score, 3),
        "risk_level": risk_level,
        "prediction_confidence": round(confidence, 3),
        "top_positive_features": top_positive,
        "top_negative_features": top_negative,
        "missing_critical_features": missing,
        "disclaimer": "当前为未校准规则基线，仅用于同队列排序与内容修改比较，不构成实际效果承诺。",
    }


def _profile() -> dict[str, Any]:
    with connect() as conn:
        row = conn.execute("SELECT * FROM profiles WHERE id = 1").fetchone()
    return dict(row) if row else {}


def analyze(payload: dict[str, Any], stage: str = "draft") -> dict[str, Any]:
    platform = str(payload.get("platform") or "xiaohongshu")
    content_format = str(payload.get("content_format") or "image_text")
    features = extract_features(payload, _profile())
    prediction = predict(features, platform, content_format, stage)
    return {"features": features, "prediction": prediction}


def _content_hash(payload: dict[str, Any]) -> str:
    stable = json.dumps(payload, ensure_ascii=False, sort_keys=True, default=str)
    return hashlib.sha256(stable.encode("utf-8")).hexdigest()


def store_analysis(
    entity_type: str,
    entity_id: int,
    payload: dict[str, Any],
    stage: str,
) -> dict[str, Any]:
    result = analyze(payload, stage)
    prediction = result["prediction"]
    content_hash = _content_hash(payload)
    now = utc_now()
    with connect() as conn:
        for item in result["features"]:
            conn.execute(
                """
                INSERT INTO content_feature_values
                (entity_type, entity_id, content_hash, feature_version, feature_name,
                 feature_value_json, confidence, evidence_json, missing_reason,
                 extractor_version, extracted_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(entity_type, entity_id, feature_version, feature_name)
                DO UPDATE SET
                    content_hash = excluded.content_hash,
                    feature_value_json = excluded.feature_value_json,
                    confidence = excluded.confidence,
                    evidence_json = excluded.evidence_json,
                    missing_reason = excluded.missing_reason,
                    extractor_version = excluded.extractor_version,
                    extracted_at = excluded.extracted_at
                """,
                (
                    entity_type, entity_id, content_hash, FEATURE_VERSION,
                    item["feature_name"], json_dump(item["value"]), item["confidence"],
                    json_dump(item["evidence_spans"]), item["missing_reason"],
                    item["extractor_version"], now,
                ),
            )
        p = prediction["predictions"]
        conn.execute(
            """
            INSERT INTO engagement_predictions
            (entity_type, entity_id, content_hash, model_version, feature_version,
             platform, content_format, stage, prediction_json, dominant_potential,
             save_potential, like_potential, comment_potential, share_potential,
             quality_score, risk_score, risk_level, prediction_confidence,
             calibration_status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(entity_type, entity_id, model_version)
            DO UPDATE SET
                content_hash = excluded.content_hash,
                feature_version = excluded.feature_version,
                platform = excluded.platform,
                content_format = excluded.content_format,
                stage = excluded.stage,
                prediction_json = excluded.prediction_json,
                dominant_potential = excluded.dominant_potential,
                save_potential = excluded.save_potential,
                like_potential = excluded.like_potential,
                comment_potential = excluded.comment_potential,
                share_potential = excluded.share_potential,
                quality_score = excluded.quality_score,
                risk_score = excluded.risk_score,
                risk_level = excluded.risk_level,
                prediction_confidence = excluded.prediction_confidence,
                calibration_status = excluded.calibration_status,
                created_at = excluded.created_at
            """,
            (
                entity_type, entity_id, content_hash, MODEL_VERSION, FEATURE_VERSION,
                prediction["platform"], prediction["content_format"], stage,
                json_dump(prediction), prediction["dominant_potential"],
                p["save_rate"]["potential_score"], p["like_rate"]["potential_score"],
                p["valid_comment_rate"]["potential_score"], p["share_rate"]["potential_score"],
                prediction["quality_score"], prediction["risk_score"],
                prediction["risk_level"], prediction["prediction_confidence"],
                prediction["calibration_status"], now,
            ),
        )
    return result


def get_stored_prediction(entity_type: str, entity_id: int) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute(
            """
            SELECT prediction_json FROM engagement_predictions
            WHERE entity_type = ? AND entity_id = ? AND model_version = ?
            """,
            (entity_type, entity_id, MODEL_VERSION),
        ).fetchone()
    return json_load(row["prediction_json"], {}) if row else None


def save_outcome(entity_type: str, entity_id: int, metrics: dict[str, Any]) -> None:
    aliases = {
        "likes": ("likes", "liked", "liked_count"),
        "saves": ("saves", "collected", "collected_count"),
        "comments": ("comments", "comment_count"),
        "shares": ("shares", "shared", "share_count"),
        "impressions": ("impressions", "exposures", "views"),
    }

    def pick(keys: tuple[str, ...]) -> int | None:
        for key in keys:
            value = metrics.get(key)
            if value is None or value == "":
                continue
            try:
                return int(str(value).replace(",", ""))
            except (TypeError, ValueError):
                return None
        return None

    values = {name: pick(keys) for name, keys in aliases.items()}
    if all(value is None for value in values.values()):
        return
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO content_outcomes
            (entity_type, entity_id, likes, saves, comments, shares, impressions,
             observed_at, source)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'crawler')
            ON CONFLICT(entity_type, entity_id)
            DO UPDATE SET
                likes = excluded.likes, saves = excluded.saves,
                comments = excluded.comments, shares = excluded.shares,
                impressions = excluded.impressions, observed_at = excluded.observed_at
            """,
            (
                entity_type, entity_id, values["likes"], values["saves"],
                values["comments"], values["shares"], values["impressions"], utc_now(),
            ),
        )


def analysis_health() -> dict[str, Any]:
    with connect() as conn:
        feature_count = conn.execute(
            "SELECT COUNT(*) AS count FROM content_feature_values WHERE feature_version = ?",
            (FEATURE_VERSION,),
        ).fetchone()["count"]
        prediction_count = conn.execute(
            "SELECT COUNT(*) AS count FROM engagement_predictions WHERE model_version = ?",
            (MODEL_VERSION,),
        ).fetchone()["count"]
    return {
        "ready": True,
        "feature_version": FEATURE_VERSION,
        "model_version": MODEL_VERSION,
        "stored_features": feature_count,
        "stored_predictions": prediction_count,
        "calibration_status": "cold_start_untrained",
    }


def backfill_missing_signals(limit: int = 200) -> int:
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT signals.* FROM signals
            LEFT JOIN engagement_predictions
              ON engagement_predictions.entity_type = 'signal'
             AND engagement_predictions.entity_id = signals.id
             AND engagement_predictions.model_version = ?
            WHERE engagement_predictions.entity_id IS NULL
            ORDER BY signals.id DESC
            LIMIT ?
            """,
            (MODEL_VERSION, max(1, min(1000, limit))),
        ).fetchall()
    completed = 0
    for row in rows:
        item = dict(row)
        raw = json_load(item.get("raw"), {}) or {}
        card = raw.get("note_card") or raw.get("note") or raw
        content_format = (
            "video"
            if str(card.get("type") or card.get("note_type") or "").lower() == "video"
            else "image_text"
        )
        store_analysis(
            "signal",
            int(item["id"]),
            {
                "platform": "xiaohongshu",
                "content_format": content_format,
                "title": item.get("title", ""),
                "body": item.get("content", ""),
            },
            "signal",
        )
        save_outcome("signal", int(item["id"]), json_load(item.get("metrics"), {}) or {})
        completed += 1
    return completed
