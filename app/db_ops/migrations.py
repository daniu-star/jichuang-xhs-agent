"""迁移版本清单、handler 注册与迁移执行器。"""

from __future__ import annotations

from typing import Any
import sqlite3

from app.config import settings
from app.db_ops.core import connect
from app.db_ops.helpers import utc_now
from app.db_ops.migrations_stage1 import _migration_stage1_data_foundation, _migration_topic_evidence_mode
from app.db_ops.migrations_stage2 import _migration_stage2_template_candidates, _migration_stage2_trend_support, _migration_stage3_account_observation, _migration_stage4_publish_closure, _migration_stage4_publish_mode, _migration_stage5_behavior_governance, _migration_stage6_ops_loop
from app.db_ops.migrations_v2 import _migration_v2_access_audit, _migration_v2_account_identity, _migration_v2_copy_guard_fingerprints, _migration_v2_publish_account_binding, _migration_v2_publish_outcome_constraints, _migration_v2_run_correlation, _migration_v2_scheduled_job_correlation, _migration_v2_scheduler_claims, _migration_v2_trend_time_window
from app.db_ops.migrations_v3 import _migration_v3_publish_automation, _migration_v3_publish_workbench, _migration_v3_signal_collection_records, _migration_v3_signal_visual_summary
from app.db_ops.migrations_v4a import _migration_v4_asset_sets, _migration_v4_image_quality, _migration_v4_phase4_m1
from app.db_ops.migrations_v4b import _migration_v4_drop_asset_ai_label, _migration_v4_owner_accounts_tasks, _migration_v4_recovery_executor
from app.db_ops.migrations_v5 import _migration_v5_xhs_capability
from app.db_ops.migrations_v6 import _migration_v6_access_audit_client_host

SCHEMA_VERSION = 31

# 迁移必须幂等，且只能新增结构或补齐缺失列；不得删除历史数据。
# 例外：功能被整体移除后，允许删除其残留列（见 v29：content_assets.has_ai_label，
# R6 已移除 AI 标识功能）。此类迁移必须先判断列是否仍存在再 ALTER，保证重复执行幂等。
MIGRATIONS: tuple[tuple[int, str], ...] = (
    (1, "baseline_schema"),
    (2, "topic_cards.evidence_mode"),
    (3, "stage1_data_foundation"),
    (4, "stage2_trend_support"),
    (5, "stage3_account_observation"),
    (6, "stage4_publish_closure"),
    (7, "stage5_behavior_governance"),
    (8, "stage6_ops_loop"),
    (9, "stage2_template_candidates"),
    (10, "stage4_publish_mode"),
    (11, "v2_account_identity"),
    (12, "v2_publish_account_binding"),
    (13, "v2_publish_outcome_constraints"),
    (14, "v2_copy_guard_fingerprints"),
    (15, "v2_trend_time_window"),
    (16, "v2_run_correlation"),
    (17, "v2_scheduler_claims"),
    (18, "v2_access_audit"),
    (19, "v2_scheduled_job_correlation"),
    (20, "v3_signal_collection_records"),
    (21, "v3_signal_visual_summary"),
    (22, "v3_publish_workbench"),
    (23, "v3_publish_automation"),
    (24, "v4_asset_sets"),
    (25, "v4_owner_accounts_tasks"),
    (26, "v4_image_quality"),
    (27, "v4_phase4_m1"),
    (28, "v4_recovery_executor"),
    (29, "v4_drop_asset_ai_label"),
    (30, "v5_xhs_capability_ledger"),
    (31, "v6_access_audit_client_host"),
)

def _ensure_migrations_table(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS schema_migrations (
            version INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            applied_at TEXT NOT NULL
        )
        """
    )

def _applied_versions(conn: sqlite3.Connection) -> set[int]:
    return {
        int(row["version"])
        for row in conn.execute("SELECT version FROM schema_migrations").fetchall()
    }

_MIGRATION_HANDLERS = {
    2: _migration_topic_evidence_mode,
    3: _migration_stage1_data_foundation,
    4: _migration_stage2_trend_support,
    5: _migration_stage3_account_observation,
    6: _migration_stage4_publish_closure,
    7: _migration_stage5_behavior_governance,
    8: _migration_stage6_ops_loop,
    9: _migration_stage2_template_candidates,
    10: _migration_stage4_publish_mode,
    11: _migration_v2_account_identity,
    12: _migration_v2_publish_account_binding,
    13: _migration_v2_publish_outcome_constraints,
    14: _migration_v2_copy_guard_fingerprints,
    15: _migration_v2_trend_time_window,
    16: _migration_v2_run_correlation,
    17: _migration_v2_scheduler_claims,
    18: _migration_v2_access_audit,
    19: _migration_v2_scheduled_job_correlation,
    20: _migration_v3_signal_collection_records,
    21: _migration_v3_signal_visual_summary,
    22: _migration_v3_publish_workbench,
    23: _migration_v3_publish_automation,
    24: _migration_v4_asset_sets,
    25: _migration_v4_owner_accounts_tasks,
    26: _migration_v4_image_quality,
    27: _migration_v4_phase4_m1,
    28: _migration_v4_recovery_executor,
    29: _migration_v4_drop_asset_ai_label,
    30: _migration_v5_xhs_capability,
    31: _migration_v6_access_audit_client_host,
}

def _apply_migrations(conn: sqlite3.Connection) -> None:
    _ensure_migrations_table(conn)
    applied = _applied_versions(conn)
    for version, name in MIGRATIONS:
        if version in applied:
            continue
        try:
            handler = _MIGRATION_HANDLERS.get(version)
            if handler is not None:
                handler(conn)
            conn.execute(
                "INSERT INTO schema_migrations (version, name, applied_at) VALUES (?, ?, ?)",
                (version, name, utc_now()),
            )
        except Exception as exc:  # noqa: BLE001 - 迁移失败必须阻断启动并保留数据库
            raise RuntimeError(
                f"数据库迁移失败（version={version}, name={name}）：{exc}。"
                "数据库文件已保留，请修复后重新启动；系统不会删除或重建数据库。"
            ) from exc

def schema_version() -> dict[str, Any]:
    """返回当前数据库结构版本，供健康检查与诊断使用。"""
    if not settings.app_db.exists():
        return {"current": None, "target": SCHEMA_VERSION, "applied": []}
    with connect() as conn:
        exists = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='schema_migrations'"
        ).fetchone()
        if not exists:
            return {"current": None, "target": SCHEMA_VERSION, "applied": []}
        rows = conn.execute(
            "SELECT version, name, applied_at FROM schema_migrations ORDER BY version"
        ).fetchall()
    applied = [
        {
            "version": int(row["version"]),
            "name": row["name"],
            "applied_at": row["applied_at"],
        }
        for row in rows
    ]
    current = max((item["version"] for item in applied), default=None)
    return {"current": current, "target": SCHEMA_VERSION, "applied": applied}
