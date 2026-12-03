"""db_ops 兼容入口：实现已拆分到 app/db_ops/（R13 起 schema/迁移入口见 db_ops.schema / db_ops.migrations）。"""

from __future__ import annotations

import sys
import types

import json
import shutil
import sqlite3
import threading
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator
from app.config import settings

from app.db_ops import helpers as _m_helpers
from app.db_ops import core as _m_core
from app.db_ops import maintenance as _m_maintenance
from app.db_ops import schema as _m_schema
from app.db_ops import migrations as _m_migrations
from app.db_ops import migrations_stage1 as _m_migrations_stage1
from app.db_ops import migrations_stage2 as _m_migrations_stage2
from app.db_ops import migrations_v2 as _m_migrations_v2
from app.db_ops import migrations_v3 as _m_migrations_v3
from app.db_ops import migrations_v4a as _m_migrations_v4a
from app.db_ops import migrations_v4b as _m_migrations_v4b
from app.db_ops import migrations_v5 as _m_migrations_v5
from app.db_ops import migrations_v6 as _m_migrations_v6

from app.db_ops.helpers import (
    utc_now,
    json_dump,
    json_load,
    row_dict,
    _table_columns,
    _add_column,
)
from app.db_ops.core import (
    connect,
)
from app.db_ops.maintenance import (
    pre_migration_backup,
    integrity_check,
    REQUIRED_TABLES,
)
from app.db_ops.schema import (
    _INIT_LOCK,
    _TRANSIENT_DB_ERRORS,
    init_db,
    _init_db_schema,
)
from app.db_ops.migrations import (
    SCHEMA_VERSION,
    MIGRATIONS,
    _MIGRATION_HANDLERS,
    _ensure_migrations_table,
    _applied_versions,
    _apply_migrations,
    schema_version,
)
from app.db_ops.migrations_stage1 import (
    _migration_baseline,
    _migration_topic_evidence_mode,
    _migration_stage1_data_foundation,
)
from app.db_ops.migrations_stage2 import (
    _migration_stage2_trend_support,
    _migration_stage3_account_observation,
    _migration_stage4_publish_closure,
    _migration_stage5_behavior_governance,
    _migration_stage6_ops_loop,
    _migration_stage2_template_candidates,
    _migration_stage4_publish_mode,
)
from app.db_ops.migrations_v2 import (
    _migration_v2_account_identity,
    _migration_v2_publish_account_binding,
    _migration_v2_publish_outcome_constraints,
    _migration_v2_copy_guard_fingerprints,
    _migration_v2_trend_time_window,
    _migration_v2_run_correlation,
    _migration_v2_scheduler_claims,
    _migration_v2_access_audit,
    _migration_v2_scheduled_job_correlation,
)
from app.db_ops.migrations_v3 import (
    _migration_v3_signal_collection_records,
    _migration_v3_signal_visual_summary,
    _migration_v3_publish_workbench,
    _migration_v3_publish_automation,
)
from app.db_ops.migrations_v4a import (
    _migration_v4_asset_sets,
    _migration_v4_image_quality,
    _migration_v4_phase4_m1,
)
from app.db_ops.migrations_v4b import (
    _migration_v4_owner_accounts_tasks,
    _migration_v4_recovery_executor,
    _migration_v4_drop_asset_ai_label,
)
from app.db_ops.migrations_v5 import (
    _migration_v5_xhs_capability,
)
from app.db_ops.migrations_v6 import (
    _migration_v6_access_audit_client_host,
)

_PATCH_TARGETS: dict[str, tuple[types.ModuleType, ...]] = {
    "Any": (_m_helpers, _m_maintenance, _m_migrations),
    "Iterator": (_m_core,),
    "MIGRATIONS": (_m_migrations,),
    "Path": (_m_core, _m_maintenance),
    "REQUIRED_TABLES": (_m_maintenance,),
    "SCHEMA_VERSION": (_m_maintenance, _m_migrations),
    "_INIT_LOCK": (_m_schema,),
    "_MIGRATION_HANDLERS": (_m_migrations,),
    "_TRANSIENT_DB_ERRORS": (_m_schema,),
    "_add_column": (_m_helpers, _m_migrations_stage2, _m_migrations_v2, _m_migrations_v3, _m_migrations_v4a, _m_migrations_v4b, _m_migrations_v5, _m_migrations_v6),
    "_applied_versions": (_m_migrations,),
    "_apply_migrations": (_m_schema, _m_migrations),
    "_ensure_migrations_table": (_m_migrations,),
    "_init_db_schema": (_m_schema,),
    "_migration_baseline": (_m_migrations_stage1,),
    "_migration_stage1_data_foundation": (_m_migrations, _m_migrations_stage1),
    "_migration_stage2_template_candidates": (_m_migrations, _m_migrations_stage2),
    "_migration_stage2_trend_support": (_m_migrations, _m_migrations_stage2),
    "_migration_stage3_account_observation": (_m_migrations, _m_migrations_stage2),
    "_migration_stage4_publish_closure": (_m_migrations, _m_migrations_stage2),
    "_migration_stage4_publish_mode": (_m_migrations, _m_migrations_stage2),
    "_migration_stage5_behavior_governance": (_m_migrations, _m_migrations_stage2),
    "_migration_stage6_ops_loop": (_m_migrations, _m_migrations_stage2),
    "_migration_topic_evidence_mode": (_m_migrations, _m_migrations_stage1),
    "_migration_v2_access_audit": (_m_migrations, _m_migrations_v2),
    "_migration_v2_account_identity": (_m_migrations, _m_migrations_v2),
    "_migration_v2_copy_guard_fingerprints": (_m_migrations, _m_migrations_v2),
    "_migration_v2_publish_account_binding": (_m_migrations, _m_migrations_v2),
    "_migration_v2_publish_outcome_constraints": (_m_migrations, _m_migrations_v2),
    "_migration_v2_run_correlation": (_m_migrations, _m_migrations_v2),
    "_migration_v2_scheduled_job_correlation": (_m_migrations, _m_migrations_v2),
    "_migration_v2_scheduler_claims": (_m_migrations, _m_migrations_v2),
    "_migration_v2_trend_time_window": (_m_migrations, _m_migrations_v2),
    "_migration_v3_publish_automation": (_m_migrations, _m_migrations_v3),
    "_migration_v3_publish_workbench": (_m_migrations, _m_migrations_v3),
    "_migration_v3_signal_collection_records": (_m_migrations, _m_migrations_v3),
    "_migration_v3_signal_visual_summary": (_m_migrations, _m_migrations_v3),
    "_migration_v4_asset_sets": (_m_migrations, _m_migrations_v4a),
    "_migration_v4_drop_asset_ai_label": (_m_migrations, _m_migrations_v4b),
    "_migration_v4_image_quality": (_m_migrations, _m_migrations_v4a),
    "_migration_v4_owner_accounts_tasks": (_m_migrations, _m_migrations_v4b),
    "_migration_v4_phase4_m1": (_m_migrations, _m_migrations_v4a),
    "_migration_v4_recovery_executor": (_m_migrations, _m_migrations_v4b),
    "_migration_v5_xhs_capability": (_m_migrations, _m_migrations_v5),
    "_migration_v6_access_audit_client_host": (_m_migrations, _m_migrations_v6),
    "_table_columns": (_m_helpers, _m_migrations_stage1, _m_migrations_stage2, _m_migrations_v4b),
    "connect": (_m_core, _m_maintenance, _m_schema, _m_migrations),
    "contextmanager": (_m_core,),
    "datetime": (_m_helpers, _m_maintenance),
    "init_db": (_m_schema,),
    "integrity_check": (_m_maintenance,),
    "json": (_m_helpers,),
    "json_dump": (_m_helpers, _m_migrations_v2),
    "json_load": (_m_helpers,),
    "pre_migration_backup": (_m_maintenance, _m_schema),
    "row_dict": (_m_helpers,),
    "schema_version": (_m_maintenance, _m_migrations),
    "settings": (_m_core, _m_maintenance, _m_schema, _m_migrations, _m_migrations_v4b),
    "shutil": (_m_maintenance,),
    "sqlite3": (_m_helpers, _m_core, _m_schema, _m_migrations, _m_migrations_stage1, _m_migrations_stage2, _m_migrations_v2, _m_migrations_v3, _m_migrations_v4a, _m_migrations_v4b, _m_migrations_v5, _m_migrations_v6),
    "threading": (_m_schema,),
    "time": (_m_schema,),
    "timezone": (_m_helpers, _m_maintenance),
    "utc_now": (_m_helpers, _m_schema, _m_migrations, _m_migrations_v2, _m_migrations_v4b),
}


class DBShimModule(types.ModuleType):
    """把对 shim 的属性赋值转发到真正持有该名字的实现模块。"""

    def __setattr__(self, name: str, value: object) -> None:
        targets = _PATCH_TARGETS.get(name)
        if targets:
            for module in targets:
                setattr(module, name, value)
        super().__setattr__(name, value)


sys.modules[__name__].__class__ = DBShimModule
