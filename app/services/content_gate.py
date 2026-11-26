"""发布前内容质量闸门（任务书 4.3）。

每个检查项都返回 pass / warn / block 与具体原因；block 项一律阻止发布。
这里只做规则检查与数据库对照，不产生副作用。
"""

from __future__ import annotations

import sys
import types

import hashlib
import logging
import re
from pathlib import Path
from typing import Any
from app.config import settings
from app.db import connect, json_dump, json_load, row_dict, utc_now
from app.services.agent import get_job
from app.services.normalize import COPY_GUARD_VERSION, make_excerpt, normalize_text, shingles, structure_signature, tag_signature, text_sha256

from app.services.content_gate_ops import config as _m_config
from app.services.content_gate_ops import assets as _m_assets
from app.services.content_gate_ops import copy as _m_copy
from app.services.content_gate_ops import evaluate as _m_evaluate
from app.services.content_gate_ops import record as _m_record

from app.services.content_gate_ops.config import (
    LOGGER,
    GATE_VERSION,
    TITLE_MAX,
    BODY_MIN,
    IMAGE_EXTS,
    VIDEO_EXTS,
    IMAGE_MAX_BYTES,
    VIDEO_MAX_BYTES,
    MAX_IMAGES,
    ABSOLUTE_CLAIM_TOKENS,
    MEDICAL_CLAIM_TOKENS,
    NUMBER_CLAIM_PATTERN,
    SOURCE_MARKERS,
    PASS,
    WARN,
    BLOCK,
    INSUFFICIENT,
    COPY_SHINGLE_SIZE,
    COPY_SIMILARITY_BLOCK,
    COPY_SIMILARITY_WARN,
    COPY_TAG_JACCARD,
    COPY_TAG_MIN_COUNT,
    COPY_MIN_SIMILARITY_CHARS,
    COPY_MIN_STRUCTURE_CHARS,
    COPY_OBSERVED_LIMIT,
    COPY_EVIDENCE_LIMIT,
    COPY_LEVEL_TITLE,
    COPY_LEVEL_BODY,
    COPY_LEVEL_SIMILARITY,
    COPY_LEVEL_TAGS,
    COPY_LEVEL_STRUCTURE,
    COPY_LEVEL_LABELS,
    _HASHTAG_PATTERN,
    ACTIVE_SESSION_STATUSES,
    PAUSED_SESSION_STATUSES,
    FINISHED_SESSION_STATUSES,
)
from app.services.content_gate_ops.assets import (
    MissingAssetFiles,
    _safe_size,
    _asset_files,
)
from app.services.content_gate_ops.copy import (
    compute_content_hash,
    _observed_titles_and_bodies,
    _jaccard,
    _copy_hit,
    _content_tags,
    _hit_sources,
    _copy_detail,
    detect_copy,
    _boundary_tokens,
)
from app.services.content_gate_ops.evaluate import (
    _check,
    _profile,
    _active_experiment,
    _sessions_today,
    _duplicate_of,
    evaluate,
    texts_rights_blocked,
)
from app.services.content_gate_ops.record import (
    record_gate_result,
)

_PATCH_TARGETS: dict[str, tuple[types.ModuleType, ...]] = {
    "ABSOLUTE_CLAIM_TOKENS": (_m_config, _m_evaluate),
    "ACTIVE_SESSION_STATUSES": (_m_config, _m_evaluate),
    "Any": (_m_copy, _m_evaluate, _m_record),
    "BLOCK": (_m_config, _m_copy, _m_evaluate),
    "BODY_MIN": (_m_config, _m_evaluate),
    "COPY_EVIDENCE_LIMIT": (_m_config, _m_copy, _m_evaluate),
    "COPY_GUARD_VERSION": (_m_copy,),
    "COPY_LEVEL_BODY": (_m_config, _m_copy, _m_evaluate),
    "COPY_LEVEL_LABELS": (_m_config, _m_copy),
    "COPY_LEVEL_SIMILARITY": (_m_config, _m_copy, _m_evaluate),
    "COPY_LEVEL_STRUCTURE": (_m_config, _m_copy),
    "COPY_LEVEL_TAGS": (_m_config, _m_copy),
    "COPY_LEVEL_TITLE": (_m_config, _m_copy, _m_evaluate),
    "COPY_MIN_SIMILARITY_CHARS": (_m_config, _m_copy),
    "COPY_MIN_STRUCTURE_CHARS": (_m_config, _m_copy),
    "COPY_OBSERVED_LIMIT": (_m_config, _m_copy),
    "COPY_SHINGLE_SIZE": (_m_config, _m_copy),
    "COPY_SIMILARITY_BLOCK": (_m_config, _m_copy),
    "COPY_SIMILARITY_WARN": (_m_config, _m_copy),
    "COPY_TAG_JACCARD": (_m_config, _m_copy),
    "COPY_TAG_MIN_COUNT": (_m_config, _m_copy),
    "FINISHED_SESSION_STATUSES": (_m_config,),
    "GATE_VERSION": (_m_config, _m_evaluate),
    "IMAGE_EXTS": (_m_config, _m_assets, _m_evaluate),
    "IMAGE_MAX_BYTES": (_m_config, _m_evaluate),
    "INSUFFICIENT": (_m_config, _m_copy, _m_evaluate),
    "LOGGER": (_m_config, _m_assets),
    "MAX_IMAGES": (_m_config, _m_evaluate),
    "MEDICAL_CLAIM_TOKENS": (_m_config, _m_evaluate),
    "MissingAssetFiles": (_m_assets, _m_evaluate),
    "NUMBER_CLAIM_PATTERN": (_m_config, _m_evaluate),
    "PASS": (_m_config, _m_copy, _m_evaluate),
    "PAUSED_SESSION_STATUSES": (_m_config,),
    "Path": (_m_assets, _m_copy),
    "SOURCE_MARKERS": (_m_config, _m_evaluate),
    "TITLE_MAX": (_m_config, _m_evaluate),
    "VIDEO_EXTS": (_m_config, _m_evaluate),
    "VIDEO_MAX_BYTES": (_m_config, _m_evaluate),
    "WARN": (_m_config, _m_copy, _m_evaluate),
    "_HASHTAG_PATTERN": (_m_config, _m_copy),
    "_active_experiment": (_m_evaluate,),
    "_asset_files": (_m_assets, _m_evaluate),
    "_boundary_tokens": (_m_copy, _m_evaluate),
    "_check": (_m_evaluate,),
    "_content_tags": (_m_copy, _m_evaluate),
    "_copy_detail": (_m_copy,),
    "_copy_hit": (_m_copy,),
    "_duplicate_of": (_m_evaluate,),
    "_hit_sources": (_m_copy, _m_evaluate),
    "_jaccard": (_m_copy,),
    "_observed_titles_and_bodies": (_m_copy,),
    "_profile": (_m_evaluate,),
    "_safe_size": (_m_assets, _m_copy, _m_evaluate),
    "_sessions_today": (_m_evaluate,),
    "compute_content_hash": (_m_copy, _m_evaluate),
    "connect": (_m_copy, _m_evaluate, _m_record),
    "detect_copy": (_m_copy, _m_evaluate),
    "evaluate": (_m_evaluate,),
    "get_job": (_m_evaluate,),
    "hashlib": (_m_copy,),
    "json_dump": (_m_record,),
    "json_load": (_m_evaluate, _m_record),
    "logging": (_m_config,),
    "make_excerpt": (_m_copy,),
    "normalize_text": (_m_copy,),
    "re": (_m_config, _m_copy),
    "record_gate_result": (_m_record,),
    "row_dict": (_m_copy, _m_evaluate),
    "settings": (_m_assets, _m_evaluate),
    "shingles": (_m_copy,),
    "structure_signature": (_m_copy,),
    "tag_signature": (_m_copy,),
    "text_sha256": (_m_copy,),
    "texts_rights_blocked": (_m_evaluate,),
    "utc_now": (_m_evaluate, _m_record),
}


class ContentGateShimModule(types.ModuleType):
    """把对 shim 的属性赋值转发到真正持有该名字的实现模块。"""

    def __setattr__(self, name: str, value: object) -> None:
        targets = _PATCH_TARGETS.get(name)
        if targets:
            for module in targets:
                setattr(module, name, value)
        super().__setattr__(name, value)


sys.modules[__name__].__class__ = ContentGateShimModule
