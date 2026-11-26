from __future__ import annotations

import sys
import types


import hashlib
import json
import math
import re
from collections import Counter
from typing import Any, Iterable

from app.db import connect, json_dump, json_load, utc_now

from app.services.engagement_ops import features as _m_features, predictions as _m_predictions
from app.services.engagement_ops.features import (
    AROUSAL_WORDS,
    ASSET_WORDS,
    AUDIENCE_WORDS,
    Any,
    CONDITION_WORDS,
    Counter,
    EXAGGERATION_WORDS,
    EXAMPLE_WORDS,
    EXTRACTOR_VERSION,
    FEATURE_LABELS,
    FEATURE_VERSION,
    HOSTILITY_WORDS,
    INCENTIVE_WORDS,
    Iterable,
    METRIC_KEYS,
    METRIC_LABELS,
    MODEL_VERSION,
    NEGATIVE_WORDS,
    POSITIVE_WORDS,
    QUESTION_WORDS,
    SCENARIO_WORDS,
    SOURCE_WORDS,
    STEP_WORDS,
    _clamp,
    _contains,
    _content_goal,
    _count,
    _evidence_spans,
    _feature,
    _mean,
    _prompt_type,
    _ratio_slots,
    _sentences,
    _tokens,
    connect,
    extract_features,
    hashlib,
    json,
    json_dump,
    json_load,
    math,
    re,
    utc_now,
)
from app.services.engagement_ops.predictions import (
    _cohort_percentile,
    _content_hash,
    _feature_map,
    _numeric,
    _profile,
    _weighted_score,
    analysis_health,
    analyze,
    backfill_missing_signals,
    get_stored_prediction,
    predict,
    save_outcome,
    store_analysis,
)

_PATCH_TARGETS = {
    "AROUSAL_WORDS": (_m_features,),
    "ASSET_WORDS": (_m_features,),
    "AUDIENCE_WORDS": (_m_features,),
    "Any": (_m_features, _m_predictions,),
    "CONDITION_WORDS": (_m_features,),
    "Counter": (_m_features, _m_predictions,),
    "EXAGGERATION_WORDS": (_m_features,),
    "EXAMPLE_WORDS": (_m_features,),
    "EXTRACTOR_VERSION": (_m_features,),
    "FEATURE_LABELS": (_m_features, _m_predictions,),
    "FEATURE_VERSION": (_m_features, _m_predictions,),
    "HOSTILITY_WORDS": (_m_features,),
    "INCENTIVE_WORDS": (_m_features,),
    "Iterable": (_m_features, _m_predictions,),
    "METRIC_KEYS": (_m_features, _m_predictions,),
    "METRIC_LABELS": (_m_features, _m_predictions,),
    "MODEL_VERSION": (_m_features, _m_predictions,),
    "NEGATIVE_WORDS": (_m_features,),
    "POSITIVE_WORDS": (_m_features,),
    "QUESTION_WORDS": (_m_features,),
    "SCENARIO_WORDS": (_m_features,),
    "SOURCE_WORDS": (_m_features,),
    "STEP_WORDS": (_m_features,),
    "_clamp": (_m_features, _m_predictions,),
    "_cohort_percentile": (_m_predictions,),
    "_contains": (_m_features,),
    "_content_goal": (_m_features,),
    "_content_hash": (_m_predictions,),
    "_count": (_m_features,),
    "_evidence_spans": (_m_features,),
    "_feature": (_m_features,),
    "_feature_map": (_m_predictions,),
    "_mean": (_m_features, _m_predictions,),
    "_numeric": (_m_predictions,),
    "_profile": (_m_predictions,),
    "_prompt_type": (_m_features,),
    "_ratio_slots": (_m_features,),
    "_sentences": (_m_features,),
    "_tokens": (_m_features,),
    "_weighted_score": (_m_predictions,),
    "analysis_health": (_m_predictions,),
    "analyze": (_m_predictions,),
    "backfill_missing_signals": (_m_predictions,),
    "connect": (_m_features, _m_predictions,),
    "extract_features": (_m_features, _m_predictions,),
    "get_stored_prediction": (_m_predictions,),
    "hashlib": (_m_features, _m_predictions,),
    "json": (_m_features, _m_predictions,),
    "json_dump": (_m_features, _m_predictions,),
    "json_load": (_m_features, _m_predictions,),
    "math": (_m_features, _m_predictions,),
    "predict": (_m_predictions,),
    "re": (_m_features, _m_predictions,),
    "save_outcome": (_m_predictions,),
    "store_analysis": (_m_predictions,),
    "utc_now": (_m_features, _m_predictions,),
}

class EngagementShimModule(types.ModuleType):
    """R14 薄 shim：monkeypatch 写的名字同步转发到搬移后的实现模块。"""

    def __setattr__(self, name, value):
        targets = _PATCH_TARGETS.get(name)
        if targets:
            for target in targets:
                setattr(target, name, value)
        super().__setattr__(name, value)


sys.modules[__name__].__class__ = EngagementShimModule
