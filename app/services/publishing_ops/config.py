"""发布闭环常量与错误类型（频率实验、未知结果、回收任务口径）。"""

from __future__ import annotations

import logging

from app.services import content_gate

LOGGER = logging.getLogger(__name__)

EXPERIMENT_VERSION = "publish-frequency-v1.0"

DEFAULT_POSTS_PER_DAY = 1

MIN_INTERVAL_MINUTES = 360

RECOVERY_WINDOWS = (24, 72, 168)

PUBLISH_TERMINAL_STATUSES = content_gate.FINISHED_SESSION_STATUSES

GRAY_MODES = ("", "readonly", "publish")

UNKNOWN_RESOLUTIONS = ("published", "not_published", "cancelled")

# V2-1-02：真实发布必须绑定一个身份就绪的目标账号。
# 身份就绪 = 有平台用户 ID 且状态为 verified/resolved；unverified/unresolved/conflict 都不算。
ACCOUNT_READY_STATUSES = ("verified", "resolved")

# account_profile 是发布会话创建时的账号快照，用于事后核对"这条内容当时发给了谁"。
ACCOUNT_PROFILE_FIELDS = (
    "account_id",
    "display_name",
    "platform_user_id",
    "identity_status",
    "identity_source",
    "status",
    "purpose",
    "industry",
    "refresh_policy",
)

RESOLUTION_TARGET_STATUS = {
    "published": "published",
    "not_published": "failed",
    "cancelled": "cancelled",
}

class PublishError(ValueError):
    """发布流程前置条件或状态不合法。"""

# --- 4.6 复盘回收执行器（R4 / S-2）----------------------------------------
# 状态机只有四态；抓取失败不新增 failed，而是留在 overdue 用 attempts /
# last_error / next_due_at 表达；重试耗尽或人工放弃才进入 skipped。
RECOVERY_TASK_STATUSES = ("pending", "overdue", "done", "skipped")

RECOVERY_OPEN_STATUSES = ("pending", "overdue")

RECOVERY_SKIP_REASONS = ("no_data", "duplicate", "manual_skip")

RECOVERY_RETRY_EXHAUSTED = "retry_exhausted"

class RecoveryStateError(PublishError):
    """回收任务当前状态不允许该操作（HTTP 409）。"""

    http_status = 409
