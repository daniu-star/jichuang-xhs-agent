"""content_gate 常量：门禁版本、阈值、判定级别、会话状态集合。"""

from __future__ import annotations

import logging
import re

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

# 允许发布的会话状态；防止同一内容并发发布。
# waiting_login：登录浏览器还开着，会话仍占用账号，不能当成已结束。
ACTIVE_SESSION_STATUSES = (
    "starting",
    "opening_creator",
    "filling",
    "ready_for_confirmation",
    "publishing",
    "waiting_login",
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
