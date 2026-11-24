"""热点趋势服务兼容层：实现已拆分到 app.services.trends_ops/*，本文件只做显式 re-export。

拆分原因（R12）：原 1678 行单文件承载配置/评分/时间窗/落库/模板/选题/采集七类职责；
实现按职责下沉后，本 shim 仅保留名字导出与 monkeypatch 转发（测试会 setattr 本模块的 _now）。
"""
from __future__ import annotations

import sys
import types

from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Iterable

from app.db import connect, json_dump, json_load, row_dict, utc_now
from app.services import collection, normalize
from app.services.metrics import COUNT_FIELDS, MetricError, interaction_rate, parse_timestamp

from app.services.trends_ops.config import (
    ALGORITHM_VERSION,
    CONFIG_VERSION,
    CONTENT_TYPES_ALLOWED,
    DECISIONS,
    DECISION_LABELS,
    FINAL_WEIGHTS,
    HEAT_WEIGHTS,
    MAX_KEYWORDS,
    MAX_NOTES_PER_KEYWORD,
    OBSERVATION_WINDOWS,
    REFRESH_POLICIES,
    SNAPSHOT_BUCKET_MINUTES,
    TEMPLATE_STATUSES,
    TIER_HIGH_VALUE,
    TIER_HOT_CANDIDATE,
    TIER_LABELS,
    TIER_LOW,
    TIER_OBSERVING,
    TIER_THRESHOLDS,
    TIME_WINDOWS,
    TrendConfigError,
    VALUE_WEIGHTS,
    build_task_config,
    create_task,)
from app.services.trends_ops.scoring import (
    _account_relevance,
    _clamp,
    _component,
    _confidence,
    _content_gap,
    _coverage,
    _interaction_depth,
    _keyword_hits,
    _new_interaction,
    _normalized_weights,
    _tier,
    _time_momentum,
    _topic_diffusion,
    _weighted,
    compute_trend_scores,)
from app.services.trends_ops.window import (
    _content_time_anchor,
    _iso,
    _latest_snapshot_at,
    _load_contents,
    _now,
    _positive_minutes,
    _resolve_time_window,
    _topic_author_map,
    _window_bounds,
    _within_window,
    window_label_to_minutes,
    window_minutes_to_label,)
from app.services.trends_ops.storage import (
    _candidate_report,
    _decision_for,
    _decorate_candidates,
    _no_candidate_reason,
    _persist,
    get_candidate_detail,
    list_candidates,
    record_decision,)
from app.services.trends_ops.templates import (
    _template_row,
    confirm_template_candidate,
    list_template_candidates,
    reject_template_candidate,)
from app.services.trends_ops.topics import (
    create_topic_from_candidate,
    daily_summary,)
from app.services.trends_ops.collect import (
    fetch_notes_via_spider,
    ingest_notes,
    run_task,)

# 实现模块别名：仅用于把 monkeypatch.setattr(trends, ...) 转发到真正持有全局名的模块。
from app.services.trends_ops import collect as _collect
from app.services.trends_ops import config as _config
from app.services.trends_ops import scoring as _scoring
from app.services.trends_ops import storage as _storage
from app.services.trends_ops import templates as _templates
from app.services.trends_ops import topics as _topics
from app.services.trends_ops import window as _window

# _now 被 tests/test_trend_time_window.py 固定时钟；调用点在 scoring/storage/window 三个模块。
_PATCH_TARGETS: dict[str, tuple[types.ModuleType, ...]] = {
    "_now": (_scoring, _storage, _window),
}


class _TrendsModule(types.ModuleType):
    """让 trends.<name> = value 同时落到真实实现模块的命名空间（monkeypatch 语义）。"""

    def __setattr__(self, name: str, value: object) -> None:
        targets = _PATCH_TARGETS.get(name)
        if targets:
            for target in targets:
                setattr(target, name, value)
        super().__setattr__(name, value)


sys.modules[__name__].__class__ = _TrendsModule
