"""每日运营定时任务（任务书 6.2 / V2-5-03 可恢复任务执行器）。

只做三件事：到点采集、到点刷新目标账号、到点生成日报。
判定逻辑抽成纯函数 `due_jobs`；运行状态落在 SQLite `scheduled_jobs` 表（v17 迁移），
而不是单文件 JSON：

- claim/lease：`BEGIN IMMEDIATE` 事务里用一条带状态条件的 UPDATE 抢占，
  `rowcount == 1` 才算成功；`UNIQUE (job_key, scheduled_for)` 保证同一任务同一天只有一行；
- 同一任务同一天只允许一个有效 claim；租约过期后下一个 claim 才能接管（attempt 自增）；
- finish 校验 run_id，旧 claim 无法覆盖新执行结果；
- 失败落库（status=failed + error + result_json 里的分类与 next_action），
  单个任务失败不会中断同一轮其它任务；
- 旧 `data/scheduler_state.json` 只做一次性导入，导入后调度状态完全以数据库为准，
  不再写回 JSON。
"""
from __future__ import annotations

import json
import logging
import os
import sqlite3
import contextvars
import threading
import uuid
from app.services import run_context
from dataclasses import dataclass
from datetime import datetime, timedelta, time as clock_time, timezone
from pathlib import Path
from typing import Any, Callable
from app.config import settings
from app.db import connect, json_dump, json_load, row_dict

LOGGER = logging.getLogger(__name__)

from app.services.scheduler_ops.config import (
    ACTIVE_STATUSES,
    DEFAULT_LEASE_SECONDS,
    DailyJob,
    ERROR_POLICY,
    FINISH_STATUSES,
    JOBS,
    STATUS_CLAIMED,
    STATUS_DONE,
    STATUS_EXPIRED,
    STATUS_FAILED,
    STATUS_PENDING,
    STATUS_RUNNING,
    STATUS_SKIPPED,
    _LEGACY_STATUS,
    _STATUS_FROM_LEGACY,
)
from app.services.scheduler_ops.common import (
    _as_utc,
    _display_time,
    _job_time,
    _local_iso,
    _now,
    _scheduled_for,
    _utc_iso,
    classify_error,
)
from app.services.scheduler_ops.runners import (
    RUNNERS,
    _run_account_refresh,
    _run_archive_prune,
    _run_daily_report,
    _run_publish_recovery_scan,
    _run_trend_collect,
    due_jobs,
)
from app.services.scheduler_ops.state import (
    _ensure_legacy_imported,
    _import_legacy_state,
    _insert_pending_row,
    _legacy_import_lock,
    _legacy_imported,
    _state_path,
    load_state,
)
from app.services.scheduler_ops.claims import (
    _mark_running,
    claim,
    finish,
    heartbeat,
    recover_expired,
)
from app.services.scheduler_ops.execution import (
    _daily_state,
    _execute,
    _lease_keeper,
    run_due,
    run_job,
)
from app.services.scheduler_ops.views import (
    Scheduler,
    _last_tick_error,
    _latest_row,
    _leased_keys,
    _legacy_last,
    _next_run_at,
    _record_tick_error,
    _recoverable_rows,
    list_runs,
    schedule_overview,
)

import sys as _sys
import types as _types

from app.services.scheduler_ops import config as _m_config
from app.services.scheduler_ops import common as _m_common
from app.services.scheduler_ops import runners as _m_runners
from app.services.scheduler_ops import state as _m_state
from app.services.scheduler_ops import claims as _m_claims
from app.services.scheduler_ops import execution as _m_execution
from app.services.scheduler_ops import views as _m_views

_IMPL_MODULES = (_m_config, _m_common, _m_runners, _m_state, _m_claims, _m_execution, _m_views,)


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
