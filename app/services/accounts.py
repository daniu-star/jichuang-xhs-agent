"""目标账号观察：观察列表、发布快照、可解释特征总结、对比分析与选题交接。

约束（任务书 3.2 / 3.3 / 7.2 / 7.4）：
- 不使用没有数据支持的「实时」承诺，只输出带时间范围与样本量的状态；
- 特征总结只是可解释统计，不写成「该账号的固定成功公式」；
- 互动只用计数与「占比」（分母已知），未提供曝光分母时不命名为互动率；
- 观察结论进入选题必须人工确认，系统不会自动复制目标账号的原文、图片或音乐。
"""

from __future__ import annotations

import sys
import types

import sqlite3
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Iterable
from app.db import connect, json_dump, json_load, row_dict, utc_now
from app.services import account_identity, behavior, collection, content_gate
from app.services.metrics import parse_timestamp

from app.services.accounts_ops import config as _m_config
from app.services.accounts_ops import targets as _m_targets
from app.services.accounts_ops import collection as _m_collection
from app.services.accounts_ops import analytics as _m_analytics
from app.services.accounts_ops import company as _m_company
from app.services.accounts_ops import proposals as _m_proposals

from app.services.accounts_ops.config import (
    PROFILE_VERSION,
    STATUS_ACTIVE,
    STATUS_PAUSED,
    REFRESH_POLICIES,
    DEFAULT_REFRESH_POLICY,
    DEFAULT_WINDOW_MINUTES,
    MAX_NOTES_PER_CAPTURE,
    FRESHNESS_LABELS,
    CONTENT_FUNCTION_RULES,
    OPENING_RULES,
    PROPOSAL_SCORE_RULE,
    COPY_GUARD_FIELDS,
    WatchTargetError,
    _freshness_for,
)
from app.services.accounts_ops.targets import (
    _normalise_target,
    _resolve_window,
    _normalise_identity,
    _platform_id_owner,
    _ensure_platform_id_available,
    _author_key,
    _author_keys,
    _identity_warning,
    create_watch_target,
    get_watch_target,
    list_watch_targets,
    _updated_identity,
    update_watch_target,
    _write_identity,
    resolve_identity,
    _set_status,
    pause_watch_target,
    resume_watch_target,
    delete_watch_target,
)
from app.services.accounts_ops.collection import (
    due_targets,
    _mark_result,
    _classify_error,
    capture_account,
    fetch_account_via_spider,
    collect_due_targets,
)
from app.services.accounts_ops.analytics import (
    _account_notes,
    _share,
    _classify,
    _title_structure,
    _interaction_mix,
    _total_interactions,
    _topic_distribution,
    _tag_cooccurrence,
    _publish_hours,
    _type_ratio,
    _top_performers,
    _window_change,
    account_summary,
)
from app.services.accounts_ops.company import (
    _company_texts,
    compare_with_company,
)
from app.services.accounts_ops.proposals import (
    _load_profile,
    COPY_GUARD_BLOCK_LEVELS,
    _copy_guard,
    propose_topic,
    _proposal_row,
    list_topic_proposals,
    confirm_topic_proposal,
    reject_topic_proposal,
)

_PATCH_TARGETS: dict[str, tuple[types.ModuleType, ...]] = {
    "Any": (_m_config, _m_targets, _m_collection, _m_analytics, _m_company, _m_proposals),
    "CONTENT_FUNCTION_RULES": (_m_config, _m_analytics),
    "COPY_GUARD_BLOCK_LEVELS": (_m_proposals,),
    "COPY_GUARD_FIELDS": (_m_config, _m_proposals),
    "Callable": (_m_collection,),
    "DEFAULT_REFRESH_POLICY": (_m_config, _m_targets),
    "DEFAULT_WINDOW_MINUTES": (_m_config, _m_targets),
    "FRESHNESS_LABELS": (_m_config,),
    "Iterable": (_m_analytics,),
    "MAX_NOTES_PER_CAPTURE": (_m_config, _m_collection),
    "OPENING_RULES": (_m_config, _m_analytics),
    "PROFILE_VERSION": (_m_config, _m_collection, _m_analytics, _m_company, _m_proposals),
    "PROPOSAL_SCORE_RULE": (_m_config, _m_proposals),
    "REFRESH_POLICIES": (_m_config, _m_targets),
    "STATUS_ACTIVE": (_m_config, _m_targets, _m_collection),
    "STATUS_PAUSED": (_m_config, _m_targets),
    "WatchTargetError": (_m_config, _m_targets, _m_collection, _m_analytics, _m_proposals),
    "_account_notes": (_m_analytics, _m_proposals),
    "_author_key": (_m_targets,),
    "_author_keys": (_m_targets, _m_collection, _m_analytics, _m_proposals),
    "_classify": (_m_analytics,),
    "_classify_error": (_m_collection,),
    "_company_texts": (_m_company,),
    "_copy_guard": (_m_proposals,),
    "_ensure_platform_id_available": (_m_targets,),
    "_freshness_for": (_m_config, _m_targets),
    "_identity_warning": (_m_targets, _m_collection),
    "_interaction_mix": (_m_analytics,),
    "_load_profile": (_m_company, _m_proposals),
    "_mark_result": (_m_collection,),
    "_normalise_identity": (_m_targets,),
    "_normalise_target": (_m_targets,),
    "_platform_id_owner": (_m_targets,),
    "_proposal_row": (_m_proposals,),
    "_publish_hours": (_m_analytics,),
    "_resolve_window": (_m_targets, _m_collection),
    "_set_status": (_m_targets,),
    "_share": (_m_analytics,),
    "_tag_cooccurrence": (_m_analytics,),
    "_title_structure": (_m_analytics,),
    "_top_performers": (_m_analytics,),
    "_topic_distribution": (_m_analytics,),
    "_total_interactions": (_m_analytics,),
    "_type_ratio": (_m_analytics,),
    "_updated_identity": (_m_targets,),
    "_window_change": (_m_analytics,),
    "_write_identity": (_m_targets, _m_collection),
    "account_identity": (_m_targets, _m_collection),
    "account_summary": (_m_analytics, _m_company, _m_proposals),
    "behavior": (_m_collection,),
    "capture_account": (_m_collection,),
    "collect_due_targets": (_m_collection,),
    "collection": (_m_collection,),
    "compare_with_company": (_m_company,),
    "confirm_topic_proposal": (_m_proposals,),
    "connect": (_m_targets, _m_collection, _m_analytics, _m_company, _m_proposals),
    "content_gate": (_m_proposals,),
    "create_watch_target": (_m_targets,),
    "datetime": (_m_config, _m_collection, _m_analytics),
    "delete_watch_target": (_m_targets,),
    "due_targets": (_m_collection,),
    "fetch_account_via_spider": (_m_collection,),
    "get_watch_target": (_m_targets, _m_collection, _m_analytics, _m_proposals),
    "json_dump": (_m_proposals,),
    "json_load": (_m_analytics, _m_proposals),
    "list_topic_proposals": (_m_proposals,),
    "list_watch_targets": (_m_targets, _m_collection),
    "parse_timestamp": (_m_config, _m_collection, _m_analytics),
    "pause_watch_target": (_m_targets, _m_collection),
    "propose_topic": (_m_proposals,),
    "reject_topic_proposal": (_m_proposals,),
    "resolve_identity": (_m_targets, _m_collection),
    "resume_watch_target": (_m_targets,),
    "row_dict": (_m_targets, _m_analytics, _m_proposals),
    "sqlite3": (_m_targets,),
    "timedelta": (_m_analytics,),
    "timezone": (_m_config, _m_collection, _m_analytics),
    "update_watch_target": (_m_targets,),
    "utc_now": (_m_targets, _m_collection, _m_analytics, _m_proposals),
}


class AccountsShimModule(types.ModuleType):
    """把对 shim 的属性赋值转发到真正持有该名字的实现模块。"""

    def __setattr__(self, name: str, value: object) -> None:
        targets = _PATCH_TARGETS.get(name)
        if targets:
            for module in targets:
                setattr(module, name, value)
        super().__setattr__(name, value)


sys.modules[__name__].__class__ = AccountsShimModule
