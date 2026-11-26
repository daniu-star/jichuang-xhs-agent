"""app.services.ops_ops.config：ops.py 拆分实现（R14 纯搬移）。"""

from __future__ import annotations

OPS_VERSION = "ops-v1.0"


# 6.2 每日运营检查点：时间可配置，但检查点与负责人必须固定
CHECKPOINTS: tuple[dict[str, str], ...] = (
    {"time": "08:00", "key": "service", "name": "服务、Cookie、数据库与任务队列", "owner": "值班运营"},
    {"time": "08:30", "key": "collect", "name": "执行热点趋势采集", "owner": "值班运营"},
    {"time": "09:30", "key": "review_candidates", "name": "查看趋势候选与目标账号变化", "owner": "内容策划"},
    {"time": "10:00", "key": "confirm_topic", "name": "确认当天选题", "owner": "内容负责人"},
    {"time": "发布前", "key": "pre_publish", "name": "内容审核与素材检查", "owner": "内容负责人"},
    {"time": "发布后", "key": "post_publish", "name": "核对发布结果并记录会话", "owner": "值班运营"},
    {"time": "晚间", "key": "recover", "name": "回收异常、审核失败与数据缺失", "owner": "值班运营"},
    {"time": "次日", "key": "report", "name": "形成日报并调整任务预算", "owner": "运营负责人"},
)


# 6.3 每周复盘必须覆盖的指标
WEEKLY_METRICS: tuple[str, ...] = (
    "collect_success_rate",
    "trend_confirm_rate",
    "trend_topic_performance",
    "account_snapshot_completeness",
    "publish_success_rate",
    "publish_unknown_rate",
    "duplicate_publish_count",
    "anomaly_page_count",
    "human_takeover_minutes",
    "frequency_comparison",
    "scoring_deviation",
    "rights_risk_events",
)


TOPIC_SOURCES = ("manual", "knowledge", "trend", "account_observation")


# 6.4 扩大任务范围的前置条件
EXPANSION_CONDITIONS: tuple[dict[str, str], ...] = (
    {"key": "p0_passed", "label": "当前阶段全部 P0 验收通过"},
    {"key": "no_duplicate", "label": "连续运行期间无重复发布"},
    {"key": "metrics_sound", "label": "数据口径没有系统性错误"},
    {"key": "tasks_stoppable", "label": "任务失败能够停止和恢复"},
    {"key": "reasons_readable", "label": "人工能看懂每条推荐的原因"},
    {"key": "ops_within_budget", "label": "运营人员能在规定时间内完成每日维护"},
    {"key": "no_regression", "label": "新功能没有破坏既有 RAG、选题、内容与发布流程"},
)
