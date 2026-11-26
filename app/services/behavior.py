"""行为治理：任务级节奏、受控随机性、异常熔断与可回放动作日志。

对应任务书 5.2 与 5.5。设计原则：
- 等待、滚动、停留可以随机，但都被夹在配置上下界内；
- 登录检查、内容核对、发布确认、结果核对、异常停止是**关键步骤**，不可随机跳过；
- 任何熔断信号出现后只允许「停止 + 记录 + 转人工」，不允许静默重试；
- 动作日志入库前统一脱敏，Cookie 与令牌不会落库。
"""
from __future__ import annotations

import sys
import types


import hashlib
import json
import logging
import random
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any

from app.config import settings
from app.db import connect, json_dump, json_load, row_dict, utc_now
from app.services import run_context
from app.services.metrics import parse_timestamp

from app.services.behavior_ops import core as _m_core, limits as _m_limits, stability as _m_stability
from app.services.behavior_ops.core import (
    Any,
    BEHAVIOR_VERSION,
    BehaviorProfile,
    CIRCUIT_SIGNALS,
    CRITICAL_STEPS,
    DEFAULT_BUDGETS,
    LOGGER,
    RANDOMIZABLE,
    STABILITY_RULES,
    TASK_TYPES,
    _BEARER,
    _COOKIE_HEAD,
    _KEY_VALUE,
    _LONG_B64,
    _LONG_HEX,
    _SENSITIVE_KEYS,
    _TOKENISH,
    _redact_obj,
    action_scale_for,
    behavior_profile,
    connect,
    dataclass,
    datetime,
    field,
    hashlib,
    import_action_file,
    json,
    json_dump,
    json_load,
    list_actions,
    log_action,
    logging,
    parse_timestamp,
    random,
    re,
    redact,
    row_dict,
    run_context,
    settings,
    task_action_summary,
    timedelta,
    timezone,
    utc_now,
)
from app.services.behavior_ops.limits import (
    TaskBlocked,
    _task_rows,
    acquire_task_lock,
    backoff_status,
    budget_for,
    daily_budget_status,
    lock_key,
    release_task_lock,
    set_budget,
)
from app.services.behavior_ops.stability import (
    _failure_stage_distribution,
    behavior_overview,
    circuit_decision,
    frequency_expansion_allowed,
    list_stability_snapshots,
    log_anomaly,
    record_stability_snapshot,
    stability_report,
)

_PATCH_TARGETS = {
    "Any": (_m_core, _m_limits, _m_stability,),
    "BEHAVIOR_VERSION": (_m_core, _m_stability,),
    "BehaviorProfile": (_m_core,),
    "CIRCUIT_SIGNALS": (_m_core, _m_stability,),
    "CRITICAL_STEPS": (_m_core,),
    "DEFAULT_BUDGETS": (_m_core, _m_limits,),
    "LOGGER": (_m_core,),
    "RANDOMIZABLE": (_m_core,),
    "STABILITY_RULES": (_m_core, _m_stability,),
    "TASK_TYPES": (_m_core, _m_limits, _m_stability,),
    "TaskBlocked": (_m_limits,),
    "_BEARER": (_m_core,),
    "_COOKIE_HEAD": (_m_core,),
    "_KEY_VALUE": (_m_core,),
    "_LONG_B64": (_m_core,),
    "_LONG_HEX": (_m_core,),
    "_SENSITIVE_KEYS": (_m_core,),
    "_TOKENISH": (_m_core,),
    "_failure_stage_distribution": (_m_stability,),
    "_redact_obj": (_m_core,),
    "_task_rows": (_m_limits,),
    "acquire_task_lock": (_m_limits,),
    "action_scale_for": (_m_core,),
    "backoff_status": (_m_limits,),
    "behavior_overview": (_m_stability,),
    "behavior_profile": (_m_core, _m_stability,),
    "budget_for": (_m_limits, _m_stability,),
    "circuit_decision": (_m_stability,),
    "connect": (_m_core, _m_limits, _m_stability,),
    "daily_budget_status": (_m_limits,),
    "dataclass": (_m_core, _m_limits, _m_stability,),
    "datetime": (_m_core, _m_limits, _m_stability,),
    "field": (_m_core, _m_limits, _m_stability,),
    "frequency_expansion_allowed": (_m_stability,),
    "hashlib": (_m_core, _m_limits, _m_stability,),
    "import_action_file": (_m_core,),
    "json": (_m_core, _m_limits, _m_stability,),
    "json_dump": (_m_core, _m_limits, _m_stability,),
    "json_load": (_m_core, _m_limits, _m_stability,),
    "list_actions": (_m_core,),
    "list_stability_snapshots": (_m_stability,),
    "lock_key": (_m_limits,),
    "log_action": (_m_core, _m_stability,),
    "log_anomaly": (_m_stability,),
    "logging": (_m_core, _m_limits, _m_stability,),
    "parse_timestamp": (_m_core, _m_limits, _m_stability,),
    "random": (_m_core, _m_limits, _m_stability,),
    "re": (_m_core, _m_limits, _m_stability,),
    "record_stability_snapshot": (_m_stability,),
    "redact": (_m_core,),
    "release_task_lock": (_m_limits,),
    "row_dict": (_m_core, _m_limits, _m_stability,),
    "run_context": (_m_core, _m_limits, _m_stability,),
    "set_budget": (_m_limits,),
    "settings": (_m_core, _m_limits, _m_stability,),
    "stability_report": (_m_stability,),
    "task_action_summary": (_m_core,),
    "timedelta": (_m_core, _m_limits, _m_stability,),
    "timezone": (_m_core, _m_limits, _m_stability,),
    "utc_now": (_m_core, _m_limits, _m_stability,),
}

class BehaviorShimModule(types.ModuleType):
    """R14 薄 shim：monkeypatch 写的名字同步转发到搬移后的实现模块。"""

    def __setattr__(self, name, value):
        targets = _PATCH_TARGETS.get(name)
        if targets:
            for target in targets:
                setattr(target, name, value)
        super().__setattr__(name, value)


sys.modules[__name__].__class__ = BehaviorShimModule
