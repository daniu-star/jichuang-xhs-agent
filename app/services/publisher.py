"""publisher_ops 兼容入口：实现已拆分到 app/services/publisher_ops/。"""

from __future__ import annotations

import types

import asyncio
import importlib.util
import json
import logging
import os
import shutil
import subprocess
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from app import proc
from app.config import settings
from app.db import connect, json_dump, json_load, row_dict, utc_now
from app.services.agent import get_job
from app.services import content_gate
from app.services.content_gate import ACTIVE_SESSION_STATUSES

from app.services.publisher_ops import config as _m_config
from app.services.publisher_ops import state as _m_state
from app.services.publisher_ops import io as _m_io
from app.services.publisher_ops import drain as _m_drain
from app.services.publisher_ops import recovery as _m_recovery
from app.services.publisher_ops import store as _m_store
from app.services.publisher_ops import workers as _m_workers
from app.services.publisher_ops import prepare as _m_prepare

from app.services.publisher_ops.config import (
    LOGGER,
    RECOVERY_LOG_FILENAME,
    PREPARE_REGISTRATION_GRACE_SECONDS,
    STALE_HEARTBEAT_AGE_SECONDS,
    STALE_SESSION_TIMESTAMP_WINDOW_SECONDS,
    _WORKER_ENV_FLAGS,
    _WORKER_ENV_STRINGS,
)
from app.services.publisher_ops.state import (
    _ACTIVE_WORKERS,
    _SHUTDOWN_REPORT,
)
from app.services.publisher_ops.io import (
    _session_dir,
    _append_cleanup_log,
    _atomic_json,
    _read_json_file,
    _seconds_since,
    _session_idle_seconds,
)
from app.services.publisher_ops.drain import (
    _DRAIN_PATCHED,
    install_playwright_exit_drain,
)
from app.services.publisher_ops.recovery import (
    _stale_evidence,
    _recovery_outcome,
    _apply_terminal_state,
    recover_stale_sessions,
    fail_session,
)
from app.services.publisher_ops.store import (
    _insert_active_session,
    publisher_health,
    list_assets,
    _sync_worker_status,
    get_publish_session,
    list_publish_sessions,
    confirm_publish,
    cancel_publish,
)
from app.services.publisher_ops.workers import (
    _worker_env,
    active_worker_pids,
    worker_exit_code,
    wait_workers_exit,
    last_shutdown_report,
    _last_worker_action,
    shutdown_workers,
    _kill_process_tree,
)
from app.services.publisher_ops.prepare import (
    prepare_publish,
)

_PATCH_TARGETS: dict[str, tuple[types.ModuleType, ...]] = {
    "ACTIVE_SESSION_STATUSES": (_m_recovery, _m_store),
    "Any": (_m_state, _m_io, _m_drain, _m_recovery, _m_store, _m_workers, _m_prepare),
    "LOGGER": (_m_config, _m_store),
    "PREPARE_REGISTRATION_GRACE_SECONDS": (_m_config, _m_recovery),
    "Path": (_m_io, _m_store),
    "RECOVERY_LOG_FILENAME": (_m_config, _m_recovery),
    "STALE_HEARTBEAT_AGE_SECONDS": (_m_config, _m_recovery),
    "STALE_SESSION_TIMESTAMP_WINDOW_SECONDS": (_m_config, _m_recovery),
    "_ACTIVE_WORKERS": (_m_state, _m_recovery, _m_store, _m_workers, _m_prepare),
    "_DRAIN_PATCHED": (_m_drain,),
    "_SHUTDOWN_REPORT": (_m_state, _m_workers),
    "_WORKER_ENV_FLAGS": (_m_config, _m_workers),
    "_WORKER_ENV_STRINGS": (_m_config, _m_workers),
    "_append_cleanup_log": (_m_io, _m_drain, _m_recovery, _m_workers),
    "_apply_terminal_state": (_m_recovery,),
    "_atomic_json": (_m_io, _m_store, _m_prepare),
    "_insert_active_session": (_m_store, _m_prepare),
    "_kill_process_tree": (_m_workers,),
    "_last_worker_action": (_m_workers,),
    "_read_json_file": (_m_io, _m_recovery),
    "_recovery_outcome": (_m_recovery,),
    "_seconds_since": (_m_io, _m_recovery),
    "_session_dir": (_m_io, _m_recovery, _m_store, _m_workers, _m_prepare),
    "_session_idle_seconds": (_m_io, _m_recovery),
    "_stale_evidence": (_m_recovery,),
    "_sync_worker_status": (_m_store,),
    "_worker_env": (_m_workers, _m_prepare),
    "active_worker_pids": (_m_workers,),
    "asyncio": (_m_drain,),
    "cancel_publish": (_m_store,),
    "confirm_publish": (_m_store,),
    "connect": (_m_recovery, _m_store),
    "content_gate": (_m_recovery, _m_store),
    "datetime": (_m_io,),
    "fail_session": (_m_recovery, _m_prepare),
    "get_job": (_m_prepare,),
    "get_publish_session": (_m_store, _m_prepare),
    "importlib": (_m_store,),
    "install_playwright_exit_drain": (_m_drain,),
    "json": (_m_io, _m_store, _m_workers),
    "json_dump": (_m_prepare,),
    "json_load": (_m_store,),
    "last_shutdown_report": (_m_workers,),
    "list_assets": (_m_store, _m_prepare),
    "list_publish_sessions": (_m_store,),
    "logging": (_m_config,),
    "os": (_m_recovery, _m_workers, _m_prepare),
    "prepare_publish": (_m_prepare,),
    "proc": (_m_recovery, _m_prepare),
    "publisher_health": (_m_store, _m_prepare),
    "recover_stale_sessions": (_m_recovery, _m_prepare),
    "row_dict": (_m_recovery, _m_store),
    "settings": (_m_io, _m_store, _m_workers, _m_prepare),
    "shutdown_workers": (_m_workers,),
    "shutil": (_m_prepare,),
    "subprocess": (_m_state, _m_workers, _m_prepare),
    "sys": (_m_io, _m_recovery, _m_prepare),
    "time": (_m_io, _m_recovery, _m_workers),
    "timezone": (_m_io,),
    "utc_now": (_m_drain, _m_recovery, _m_store, _m_workers),
    "uuid": (_m_store, _m_prepare),
    "wait_workers_exit": (_m_workers,),
    "worker_exit_code": (_m_workers,),
}


class PublisherShimModule(types.ModuleType):
    """把对 shim 的属性赋值转发到真正持有该名字的实现模块。"""

    def __setattr__(self, name: str, value: object) -> None:
        targets = _PATCH_TARGETS.get(name)
        if targets:
            for module in targets:
                setattr(module, name, value)
        super().__setattr__(name, value)


sys.modules[__name__].__class__ = PublisherShimModule
