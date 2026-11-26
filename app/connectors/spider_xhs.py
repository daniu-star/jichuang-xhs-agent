"""spider_ops 兼容入口：实现已拆分到 app/connectors/spider_ops/。"""

from __future__ import annotations

import types

import importlib.util
import logging
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Any
from urllib.request import getproxies
from app.config import settings
from app.services.account_identity import IdentityError, looks_like_url, parse_platform_user_id
from app.services.collection import FAILURE_CLASSES, FATAL_FAILURE_CLASSES, classify_failure

from app.connectors.spider_ops import config as _m_config
from app.connectors.spider_ops import errors as _m_errors
from app.connectors.spider_ops import helpers as _m_helpers
from app.connectors.spider_ops import capability as _m_capability
from app.connectors.spider_ops import client as _m_client
from app.connectors.spider_ops import notes as _m_notes
from app.connectors.spider_ops import users as _m_users
from app.connectors.spider_ops import adapter as _m_adapter

from app.connectors.spider_ops.config import (
    CONNECTOR_VERSION,
    LOGGER,
    SPIDER_DEPENDENCIES,
    REQUIRED_COOKIE_NAMES,
    READ_ONLY_OPERATIONS,
    NETWORK_PROBE_URL,
    NETWORK_PROBE_TIMEOUT,
    _SENSITIVE_PAIR,
    _COOKIE_HEADER,
)
from app.connectors.spider_ops.errors import (
    ConnectorError,
)
from app.connectors.spider_ops.helpers import (
    _utc_now_iso,
    _safe_error_text,
    _pick,
    _legacy_profile_slug,
    _note_media_refs,
    _note_music,
)
from app.connectors.spider_ops.capability import (
    CapabilityMixin,
)
from app.connectors.spider_ops.client import (
    ClientMixin,
)
from app.connectors.spider_ops.notes import (
    NotesMixin,
)
from app.connectors.spider_ops.users import (
    UsersMixin,
)
from app.connectors.spider_ops.adapter import (
    SpiderXhsAdapter,
    spider_xhs,
)

_PATCH_TARGETS: dict[str, tuple[types.ModuleType, ...]] = {
    "Any": (_m_errors, _m_helpers, _m_capability, _m_client, _m_notes, _m_users),
    "CONNECTOR_VERSION": (_m_config, _m_capability),
    "ConnectorError": (_m_errors, _m_client, _m_notes),
    "FAILURE_CLASSES": (_m_errors,),
    "FATAL_FAILURE_CLASSES": (_m_errors, _m_client),
    "IdentityError": (_m_notes, _m_users),
    "LOGGER": (_m_config, _m_client),
    "NETWORK_PROBE_TIMEOUT": (_m_config, _m_capability),
    "NETWORK_PROBE_URL": (_m_config, _m_capability),
    "READ_ONLY_OPERATIONS": (_m_config, _m_capability),
    "REQUIRED_COOKIE_NAMES": (_m_config, _m_capability),
    "SPIDER_DEPENDENCIES": (_m_config, _m_capability),
    "SpiderXhsAdapter": (_m_adapter,),
    "_COOKIE_HEADER": (_m_config, _m_helpers),
    "_SENSITIVE_PAIR": (_m_config, _m_helpers),
    "_legacy_profile_slug": (_m_helpers, _m_notes),
    "_note_media_refs": (_m_helpers, _m_notes),
    "_note_music": (_m_helpers, _m_notes),
    "_pick": (_m_helpers, _m_notes, _m_users),
    "_safe_error_text": (_m_helpers, _m_capability, _m_client),
    "_utc_now_iso": (_m_helpers, _m_capability, _m_client, _m_users),
    "classify_failure": (_m_client,),
    "datetime": (_m_helpers,),
    "getproxies": (_m_capability,),
    "importlib": (_m_capability,),
    "logging": (_m_config,),
    "looks_like_url": (_m_notes, _m_users),
    "os": (_m_capability,),
    "parse_platform_user_id": (_m_notes,),
    "re": (_m_config, _m_helpers),
    "settings": (_m_capability, _m_client),
    "spider_xhs": (_m_adapter,),
    "sys": (_m_client,),
    "threading": (_m_client,),
    "time": (_m_notes,),
    "timezone": (_m_helpers,),
    "urllib": (_m_capability, _m_notes),
}


class SpiderXhsShimModule(types.ModuleType):
    """把对 shim 的属性赋值转发到真正持有该名字的实现模块。"""

    def __setattr__(self, name: str, value: object) -> None:
        targets = _PATCH_TARGETS.get(name)
        if targets:
            for module in targets:
                setattr(module, name, value)
        super().__setattr__(name, value)


sys.modules[__name__].__class__ = SpiderXhsShimModule
