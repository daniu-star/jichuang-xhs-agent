"""app.services.scheduler_ops.config：scheduler.py 拆分实现（R14 纯搬移）。"""

from __future__ import annotations

from typing import Any, Callable
from dataclasses import dataclass


# 租约默认时长（秒）；执行期间由后台线程按 1/3 周期续租，长任务不会被误判为过期。
DEFAULT_LEASE_SECONDS = 300


# 任务行状态机：pending → claimed → running → done / failed / skipped；

# claimed/running 在租约过期后可被 recover_expired 标记为 expired，

# expired 与 failed 都允许下一次 claim 接管（attempt 自增）。
STATUS_PENDING = "pending"


STATUS_CLAIMED = "claimed"


STATUS_RUNNING = "running"


STATUS_DONE = "done"


STATUS_FAILED = "failed"


STATUS_SKIPPED = "skipped"


STATUS_EXPIRED = "expired"


ACTIVE_STATUSES = frozenset({STATUS_CLAIMED, STATUS_RUNNING})


FINISH_STATUSES = frozenset({STATUS_DONE, STATUS_FAILED, STATUS_SKIPPED})


# 对外（前端/旧测试）仍使用 ok / error 词汇，数据库使用 done / failed。
_LEGACY_STATUS: dict[str, str] = {
    STATUS_PENDING: "pending",
    STATUS_CLAIMED: "running",
    STATUS_RUNNING: "running",
    STATUS_DONE: "ok",
    STATUS_FAILED: "error",
    STATUS_SKIPPED: "skipped",
    STATUS_EXPIRED: "expired",
}


_STATUS_FROM_LEGACY: dict[str, str] = {
    "ok": STATUS_DONE,
    "skipped": STATUS_SKIPPED,
    "error": STATUS_FAILED,
}


# 5.5「采集与重试约束」：只有可安全重试的错误才允许自动重试，其余必须转人工。

# 字段沿用 collection.ERROR_POLICY 的约定（error_type / retryable / next_action）。
ERROR_POLICY: dict[str, dict[str, Any]] = {
    "network_transient": {
        "retryable": True,
        "human_required": False,
        "next_action": "按任务预算做一次有限重试，仍失败则停止",
    },
    "browser_crashed": {
        "retryable": True,
        "human_required": False,
        "next_action": "有限恢复浏览器；恢复失败则停止",
    },
    "db_busy": {
        "retryable": True,
        "human_required": False,
        "next_action": "等待下一轮调度重试，不要并发手工补跑",
    },
    "config_error": {
        "retryable": False,
        "human_required": True,
        "next_action": "补齐配置后手动补跑",
    },
    "permission_denied": {
        "retryable": False,
        "human_required": True,
        "next_action": "检查账号/文件权限并转人工",
    },
    "lease_lost": {
        "retryable": False,
        "human_required": True,
        "next_action": "检查是否多个 worker 复用了同一 worker_id",
    },
    "unknown": {
        "retryable": False,
        "human_required": True,
        "next_action": "停止自动重试并人工排查",
    },
}


@dataclass(frozen=True)
class DailyJob:
    key: str
    label: str
    at: str  # "HH:MM" 本地时间
    checkpoint: str  # 对应 ops.CHECKPOINTS 的 key


JOBS: tuple[DailyJob, ...] = (
    DailyJob("trend_collect", "每日热点采集", "08:30", "collect"),
    DailyJob("account_refresh", "目标账号到期刷新", "09:00", "review_candidates"),
    DailyJob("publish_recovery_scan", "发布复盘到期扫描", "10:00", "recover"),
    DailyJob("daily_report", "生成运营日报", "23:30", "report"),
    DailyJob("archive_prune", "诊断归档清理", "23:40", "service"),
)
