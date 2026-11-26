"""运营闭环：每日检查点、日报、周复盘、频率对比与能力准入判定。

对应任务书 6.1—6.4 与 §十四 最终判断。设计原则：
- 日报与复盘只汇总已有记录，分母全部可追溯，缺数据一律显示为缺失而不是 0；
- 每条结论都带「证据 / 局限」，不把规则基线写成效果承诺；
- 准入判定不依赖人工印象，能机器判断的项直接给出通过/未通过；
- 报告落库幂等（同一日期同一类型只保留一条）。
"""
from __future__ import annotations

import contextvars
import logging
from datetime import date, datetime, timedelta, timezone
from typing import Any
from app.config import settings
from app.db import connect, json_dump, json_load, row_dict, utc_now
from app.services import (
    accounts,
    behavior,
    collection,
    content_gate,
    creator_insights,
    publishing,
    run_context,
)
from app.services.metrics import parse_timestamp
from app.services.publisher import publisher_health

LOGGER = logging.getLogger(__name__)

from app.services.ops_ops.config import (
    CHECKPOINTS,
    EXPANSION_CONDITIONS,
    OPS_VERSION,
    TOPIC_SOURCES,
    WEEKLY_METRICS,
)
from app.services.ops_ops.common import (
    _count_by,
    _day_bounds,
    _json_dict,
    _now,
    _ratio,
    _status_of,
)
from app.services.ops_ops.checkpoints import (
    _db_integrity,
    _sanitize_health,
    checkpoints,
)
from app.services.ops_ops.reports import (
    _creator_snapshot,
    _duplicate_publish_count,
    _failure_items,
    _latest_action_correlations,
    _target_account_snapshot,
    daily_report,
    record_report,
)
from app.services.ops_ops.weekly import (
    _human_takeover_minutes,
    _topic_performance,
    weekly_review,
)
from app.services.ops_ops.analytics import (
    _spearman,
    frequency_comparison,
    rights_risk_events,
    scoring_deviation,
)
from app.services.ops_ops.gate import (
    _batch_evidence,
    gate_status,
)
from app.services.ops_ops.decisions import (
    capability_decisions,
    list_reports,
    ops_overview,
)
from app.services.ops_ops.jobs import (
    run_scheduled_job,
)

import sys as _sys
import types as _types

from app.services.ops_ops import config as _m_config
from app.services.ops_ops import common as _m_common
from app.services.ops_ops import checkpoints as _m_checkpoints
from app.services.ops_ops import reports as _m_reports
from app.services.ops_ops import weekly as _m_weekly
from app.services.ops_ops import analytics as _m_analytics
from app.services.ops_ops import gate as _m_gate
from app.services.ops_ops import decisions as _m_decisions
from app.services.ops_ops import jobs as _m_jobs

_IMPL_MODULES = (_m_config, _m_common, _m_checkpoints, _m_reports, _m_weekly, _m_analytics, _m_gate, _m_decisions, _m_jobs,)


class ShimModule(_types.ModuleType):
    """把对 shim 的属性赋值转发到真正持有该名字的实现模块。"""

    def __setattr__(self, name: str, value: object) -> None:
        for _module in _IMPL_MODULES:
            if name in vars(_module):
                setattr(_module, name, value)
        super().__setattr__(name, value)


_self = _sys.modules.get(__name__)
if _self is not None:
    _self.__class__ = ShimModule
