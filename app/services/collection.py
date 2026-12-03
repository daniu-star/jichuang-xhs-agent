"""采集任务状态机、原始数据留存、幂等快照与失败恢复。

本模块只负责持久化与口径，不发起任何网络请求；具体数据源适配放在阶段 2。
口径来源：《新媒体Agent后续推进任务文档.md》1.2、1.3、4.3、5.3、7.5、7.6。
"""
from __future__ import annotations

import sys
import types


import hashlib
import logging
import uuid
from typing import Any

from app.db import connect, json_dump, json_load, row_dict, utc_now
from app.services import run_context
from app.services.metrics import (
    COUNT_FIELDS,
    FIELD_MISSING,
    FIELD_PRESENT,
    bucket_start,
    count_or_none,
    coverage_ratio,
    field_status,
    normalize_timestamp,
    snapshot_delta,
)
from app.services.normalize import (
    make_excerpt,
    structure_signature,
    tag_signature,
    text_sha256,
)

from app.services.collection_ops import runs as _m_runs, actions as _m_actions, snapshots as _m_snapshots
from app.services.collection_ops.runs import (
    Any,
    COUNT_FIELDS,
    ERROR_POLICY,
    FAILURE_ALIASES,
    FAILURE_CLASSES,
    FATAL_FAILURE_CLASSES,
    FIELD_MISSING,
    FIELD_PRESENT,
    LOGGER,
    RUN_CANCELLED,
    RUN_COMPLETED,
    RUN_EMPTY,
    RUN_FAILED_RETRYABLE,
    RUN_FAILED_TERMINAL,
    RUN_PARTIAL,
    RUN_PAUSED_LOGIN,
    RUN_PAUSED_STRUCTURE,
    RUN_PAUSED_VERIFICATION,
    RUN_QUEUED,
    RUN_RUNNING,
    RUN_TERMINAL,
    STAGES,
    _CAPTCHA_TOKENS,
    _LOGIN_TOKENS,
    _NETWORK_TOKENS,
    _STRUCTURE_TOKENS,
    _idempotency_key,
    _run_payload,
    bucket_start,
    classify_failure,
    connect,
    count_or_none,
    coverage_ratio,
    create_run,
    failure_class,
    failure_policy,
    field_status,
    finish_run,
    get_run,
    hashlib,
    json_dump,
    json_load,
    logging,
    make_excerpt,
    normalize_timestamp,
    resolve_run,
    row_dict,
    run_context,
    set_stage,
    should_stop,
    snapshot_delta,
    structure_signature,
    tag_signature,
    text_sha256,
    utc_now,
    uuid,
)
from app.services.collection_ops.actions import (
    record_failure,
    record_run_action,
    resolve_failures,
    resume_plan,
    set_run_correlation,
)
from app.services.collection_ops.snapshots import (
    content_increment,
    count_rows,
    get_author,
    list_snapshots,
    save_author_snapshot,
    save_note_snapshot,
    save_raw_note,
    upsert_author,
)

_PATCH_TARGETS = {
    "Any": (_m_runs, _m_actions, _m_snapshots,),
    "COUNT_FIELDS": (_m_runs, _m_actions, _m_snapshots,),
    "ERROR_POLICY": (_m_runs,),
    "FAILURE_ALIASES": (_m_runs,),
    "FAILURE_CLASSES": (_m_runs,),
    "FATAL_FAILURE_CLASSES": (_m_runs,),
    "FIELD_MISSING": (_m_runs, _m_actions, _m_snapshots,),
    "FIELD_PRESENT": (_m_runs, _m_actions, _m_snapshots,),
    "LOGGER": (_m_runs, _m_actions,),
    "RUN_CANCELLED": (_m_runs,),
    "RUN_COMPLETED": (_m_runs,),
    "RUN_EMPTY": (_m_runs,),
    "RUN_FAILED_RETRYABLE": (_m_runs,),
    "RUN_FAILED_TERMINAL": (_m_runs,),
    "RUN_PARTIAL": (_m_runs,),
    "RUN_PAUSED_LOGIN": (_m_runs,),
    "RUN_PAUSED_STRUCTURE": (_m_runs,),
    "RUN_PAUSED_VERIFICATION": (_m_runs,),
    "RUN_QUEUED": (_m_runs,),
    "RUN_RUNNING": (_m_runs,),
    "RUN_TERMINAL": (_m_runs,),
    "STAGES": (_m_runs, _m_actions,),
    "_CAPTCHA_TOKENS": (_m_runs,),
    "_LOGIN_TOKENS": (_m_runs,),
    "_NETWORK_TOKENS": (_m_runs,),
    "_STRUCTURE_TOKENS": (_m_runs,),
    "_idempotency_key": (_m_runs,),
    "_run_payload": (_m_runs,),
    "bucket_start": (_m_runs, _m_actions, _m_snapshots,),
    "classify_failure": (_m_runs,),
    "connect": (_m_runs, _m_actions, _m_snapshots,),
    "content_increment": (_m_snapshots,),
    "count_or_none": (_m_runs, _m_actions, _m_snapshots,),
    "count_rows": (_m_snapshots,),
    "coverage_ratio": (_m_runs, _m_actions, _m_snapshots,),
    "create_run": (_m_runs,),
    "failure_class": (_m_runs,),
    "failure_policy": (_m_runs, _m_actions,),
    "field_status": (_m_runs, _m_actions, _m_snapshots,),
    "finish_run": (_m_runs,),
    "get_author": (_m_snapshots,),
    "get_run": (_m_runs, _m_actions,),
    "hashlib": (_m_runs, _m_actions, _m_snapshots,),
    "json_dump": (_m_runs, _m_actions, _m_snapshots,),
    "json_load": (_m_runs, _m_actions, _m_snapshots,),
    "list_snapshots": (_m_snapshots,),
    "logging": (_m_runs, _m_actions, _m_snapshots,),
    "make_excerpt": (_m_runs, _m_actions, _m_snapshots,),
    "normalize_timestamp": (_m_runs, _m_actions, _m_snapshots,),
    "record_failure": (_m_actions,),
    "record_run_action": (_m_actions,),
    "resolve_failures": (_m_actions,),
    "resolve_run": (_m_runs,),
    "resume_plan": (_m_actions,),
    "row_dict": (_m_runs, _m_actions, _m_snapshots,),
    "run_context": (_m_runs, _m_actions, _m_snapshots,),
    "save_author_snapshot": (_m_snapshots,),
    "save_note_snapshot": (_m_snapshots,),
    "save_raw_note": (_m_snapshots,),
    "set_run_correlation": (_m_actions,),
    "set_stage": (_m_runs,),
    "should_stop": (_m_runs,),
    "snapshot_delta": (_m_runs, _m_actions, _m_snapshots,),
    "structure_signature": (_m_runs, _m_actions, _m_snapshots,),
    "tag_signature": (_m_runs, _m_actions, _m_snapshots,),
    "text_sha256": (_m_runs, _m_actions, _m_snapshots,),
    "upsert_author": (_m_snapshots,),
    "utc_now": (_m_runs, _m_actions, _m_snapshots,),
    "uuid": (_m_runs, _m_actions, _m_snapshots,),
}

class CollectionShimModule(types.ModuleType):
    """R14 薄 shim：monkeypatch 写的名字同步转发到搬移后的实现模块。"""

    def __setattr__(self, name, value):
        targets = _PATCH_TARGETS.get(name)
        if targets:
            for target in targets:
                setattr(target, name, value)
        super().__setattr__(name, value)


sys.modules[__name__].__class__ = CollectionShimModule
