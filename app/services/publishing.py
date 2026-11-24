"""发布闭环编排：频率实验、未知结果处置、发布后数据回收与沙盒演练。

任务书 4.4 / 4.5 / 4.6：
- 默认 1 次/日；升到 2 次/日必须有原因、最小间隔与生效时间记录；
- 结果未知（publish_unknown）必须人工核对，未确认前禁止自动重发；
- 发布后生成 24h / 72h / 7d 回收任务。
"""

from __future__ import annotations

import sys
import types

import json
import logging
from datetime import datetime, timedelta, timezone
from typing import Any, Iterable
from app.config import settings
from app.db import connect, json_dump, json_load, row_dict, utc_now
from app.services import behavior, content_gate, publish_accounts, run_context, security_events
from app.services.agent import get_job
from app.services.metrics import COUNT_FIELDS, field_status, normalize_timestamp, parse_timestamp
from app.services.publisher import cancel_publish, confirm_publish, fail_session, get_publish_session, list_publish_sessions, prepare_publish

from app.services.publishing_ops import config as _m_config
from app.services.publishing_ops import accounts_binding as _m_accounts_binding
from app.services.publishing_ops import recovery as _m_recovery
from app.services.publishing_ops import experiments as _m_experiments
from app.services.publishing_ops import prepare as _m_prepare
from app.services.publishing_ops import lifecycle as _m_lifecycle
from app.services.publishing_ops import recovery_tasks as _m_recovery_tasks
from app.services.publishing_ops import reports as _m_reports

from app.services.publishing_ops.config import (
    LOGGER,
    EXPERIMENT_VERSION,
    DEFAULT_POSTS_PER_DAY,
    MIN_INTERVAL_MINUTES,
    RECOVERY_WINDOWS,
    PUBLISH_TERMINAL_STATUSES,
    GRAY_MODES,
    UNKNOWN_RESOLUTIONS,
    ACCOUNT_READY_STATUSES,
    ACCOUNT_PROFILE_FIELDS,
    RESOLUTION_TARGET_STATUS,
    PublishError,
    RECOVERY_TASK_STATUSES,
    RECOVERY_OPEN_STATUSES,
    RECOVERY_SKIP_REASONS,
    RECOVERY_RETRY_EXHAUSTED,
    RecoveryStateError,
)
from app.services.publishing_ops.accounts_binding import (
    account_identity_blockers,
    resolve_publish_account,
    _write_account_binding,
    _session_account_profile,
    _write_session_account_profile,
)
from app.services.publishing_ops.recovery import (
    _recovery_now,
    _recovery_due,
    _recovery_derived,
    _recovery_summary,
)
from app.services.publishing_ops.experiments import (
    get_active_experiment,
    set_experiment,
    get_experiment,
    list_experiments,
    slot_status,
)
from app.services.publishing_ops.prepare import (
    _release_finished_publish_locks,
    _bind_session_run,
    prepare,
)
from app.services.publishing_ops.lifecycle import (
    confirm,
    confirm_browser_account,
    switch_browser_account,
    cancel,
    resolve_unknown,
)
from app.services.publishing_ops.recovery_tasks import (
    create_recovery_tasks,
    list_recovery_tasks,
    due_recovery_tasks,
    get_recovery_task,
    recovery_list,
    scan_due_recovery,
    skip_recovery,
    record_outcome,
)
from app.services.publishing_ops.reports import (
    experiment_report,
    list_sessions,
    session_detail,
)

_PATCH_TARGETS: dict[str, tuple[types.ModuleType, ...]] = {
    "ACCOUNT_PROFILE_FIELDS": (_m_config, _m_accounts_binding),
    "ACCOUNT_READY_STATUSES": (_m_config, _m_accounts_binding),
    "Any": (_m_accounts_binding, _m_recovery, _m_experiments, _m_prepare, _m_lifecycle, _m_recovery_tasks, _m_reports),
    "COUNT_FIELDS": (_m_recovery_tasks,),
    "DEFAULT_POSTS_PER_DAY": (_m_config, _m_experiments),
    "EXPERIMENT_VERSION": (_m_config, _m_reports),
    "GRAY_MODES": (_m_config, _m_prepare),
    "Iterable": (_m_recovery,),
    "LOGGER": (_m_config, _m_prepare, _m_lifecycle, _m_recovery_tasks),
    "MIN_INTERVAL_MINUTES": (_m_config, _m_experiments),
    "PUBLISH_TERMINAL_STATUSES": (_m_config,),
    "PublishError": (_m_config, _m_accounts_binding, _m_experiments, _m_prepare, _m_lifecycle, _m_recovery_tasks),
    "RECOVERY_OPEN_STATUSES": (_m_config, _m_recovery),
    "RECOVERY_RETRY_EXHAUSTED": (_m_config,),
    "RECOVERY_SKIP_REASONS": (_m_config, _m_recovery_tasks),
    "RECOVERY_TASK_STATUSES": (_m_config, _m_recovery, _m_recovery_tasks),
    "RECOVERY_WINDOWS": (_m_config, _m_recovery_tasks),
    "RESOLUTION_TARGET_STATUS": (_m_config, _m_lifecycle),
    "RecoveryStateError": (_m_config, _m_recovery_tasks),
    "UNKNOWN_RESOLUTIONS": (_m_config, _m_lifecycle),
    "_bind_session_run": (_m_prepare, _m_lifecycle),
    "_recovery_derived": (_m_recovery, _m_recovery_tasks, _m_reports),
    "_recovery_due": (_m_recovery,),
    "_recovery_now": (_m_recovery, _m_recovery_tasks),
    "_recovery_summary": (_m_recovery, _m_recovery_tasks),
    "_release_finished_publish_locks": (_m_prepare,),
    "_session_account_profile": (_m_accounts_binding, _m_lifecycle, _m_reports),
    "_write_account_binding": (_m_accounts_binding, _m_prepare),
    "_write_session_account_profile": (_m_accounts_binding, _m_lifecycle),
    "account_identity_blockers": (_m_accounts_binding, _m_lifecycle),
    "behavior": (_m_experiments, _m_prepare, _m_lifecycle, _m_reports),
    "cancel": (_m_lifecycle,),
    "cancel_publish": (_m_lifecycle,),
    "confirm": (_m_lifecycle,),
    "confirm_browser_account": (_m_lifecycle,),
    "confirm_publish": (_m_lifecycle,),
    "connect": (_m_accounts_binding, _m_experiments, _m_prepare, _m_lifecycle, _m_recovery_tasks, _m_reports),
    "content_gate": (_m_config, _m_prepare),
    "create_recovery_tasks": (_m_lifecycle, _m_recovery_tasks),
    "datetime": (_m_recovery, _m_experiments, _m_recovery_tasks, _m_reports),
    "due_recovery_tasks": (_m_recovery_tasks,),
    "experiment_report": (_m_reports,),
    "fail_session": (_m_prepare,),
    "field_status": (_m_recovery_tasks,),
    "get_active_experiment": (_m_experiments, _m_reports),
    "get_experiment": (_m_experiments,),
    "get_publish_session": (_m_lifecycle, _m_recovery_tasks, _m_reports),
    "get_recovery_task": (_m_recovery_tasks,),
    "json": (_m_lifecycle,),
    "json_dump": (_m_accounts_binding, _m_recovery_tasks),
    "json_load": (_m_accounts_binding, _m_reports),
    "list_experiments": (_m_experiments,),
    "list_publish_sessions": (_m_reports,),
    "list_recovery_tasks": (_m_recovery_tasks,),
    "list_sessions": (_m_reports,),
    "logging": (_m_config,),
    "parse_timestamp": (_m_recovery, _m_experiments, _m_recovery_tasks),
    "prepare": (_m_prepare,),
    "prepare_publish": (_m_prepare,),
    "publish_accounts": (_m_prepare, _m_lifecycle),
    "record_outcome": (_m_recovery_tasks,),
    "recovery_list": (_m_recovery_tasks,),
    "resolve_publish_account": (_m_accounts_binding, _m_prepare),
    "resolve_unknown": (_m_lifecycle,),
    "row_dict": (_m_experiments, _m_recovery_tasks, _m_reports),
    "run_context": (_m_prepare, _m_lifecycle, _m_recovery_tasks),
    "scan_due_recovery": (_m_recovery_tasks,),
    "security_events": (_m_prepare, _m_lifecycle),
    "session_detail": (_m_reports,),
    "set_experiment": (_m_experiments,),
    "settings": (_m_accounts_binding, _m_experiments, _m_prepare, _m_lifecycle, _m_reports),
    "skip_recovery": (_m_recovery_tasks,),
    "slot_status": (_m_experiments, _m_prepare),
    "switch_browser_account": (_m_lifecycle,),
    "timedelta": (_m_recovery_tasks, _m_reports),
    "timezone": (_m_recovery, _m_experiments, _m_recovery_tasks, _m_reports),
    "utc_now": (_m_accounts_binding, _m_experiments, _m_lifecycle, _m_recovery_tasks),
}


class PublishingShimModule(types.ModuleType):
    """把对 shim 的属性赋值转发到真正持有该名字的实现模块。"""

    def __setattr__(self, name: str, value: object) -> None:
        targets = _PATCH_TARGETS.get(name)
        if targets:
            for module in targets:
                setattr(module, name, value)
        super().__setattr__(name, value)


sys.modules[__name__].__class__ = PublishingShimModule
