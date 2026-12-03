from __future__ import annotations

import json
import logging
import os
import re
from typing import Any, Callable
from app.db import connect, json_dump, json_load, row_dict, utc_now
from app.services.engagement import (
    METRIC_KEYS,
    MODEL_VERSION,
    get_stored_prediction,
    save_outcome,
    store_analysis,
)
from app.services import untrusted
from app.services.rag import rag_service
from app.services.signal_dedupe import collapse_signals

LOGGER = logging.getLogger(__name__)

from app.services.agent_ops.config import (
    TOPIC_LLM_MODEL,
    TOPIC_LLM_TIMEOUT,
)
from app.services.agent_ops.common import (
    _current_account_id,
    _report_progress,
    _short,
    _topic_score,
)
from app.services.agent_ops.profile import (
    get_profile,
    import_knowledge_as_signals,
    save_profile,
    suggest_profile,
)
from app.services.agent_ops.signals import (
    list_signals,
    save_signals,
)
from app.services.agent_ops.context import (
    _account_context_text,
    _fallback_topics,
    _recent_topic_titles,
    account_context,
)
from app.services.agent_ops.topics import (
    _generate_topics_with_llm,
    _parse_topic_json,
    _topic_signal_batch,
    generate_topics,
    list_topics,
)
from app.services.agent_ops.drafts import (
    _build_draft,
    _build_llm_draft,
)
from app.services.agent_ops.jobs import (
    create_job,
    create_jobs_batch,
    get_job,
    list_jobs,
    update_job,
)

import sys as _sys
import types as _types

from app.services.agent_ops import config as _m_config
from app.services.agent_ops import common as _m_common
from app.services.agent_ops import profile as _m_profile
from app.services.agent_ops import signals as _m_signals
from app.services.agent_ops import context as _m_context
from app.services.agent_ops import topics as _m_topics
from app.services.agent_ops import drafts as _m_drafts
from app.services.agent_ops import jobs as _m_jobs

_IMPL_MODULES = (_m_config, _m_common, _m_profile, _m_signals, _m_context, _m_topics, _m_drafts, _m_jobs,)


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
