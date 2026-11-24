"""迁移前备份、必选表清单与完整性自检。"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import shutil

from app.config import settings
from app.db_ops.core import connect
from app.db_ops.migrations import SCHEMA_VERSION, schema_version

def pre_migration_backup() -> dict[str, Any]:
    """迁移前强制备份（V2-0-03）。

    库文件存在、且库内版本落后于代码目标版本时，先把 db/-wal/-shm 复制到
    `data/backups/pre-migration-<UTC 时间戳>/`。备份失败直接抛错阻断迁移——
    V2 明确要求"迁移前必须可以回滚"，不能带着未备份的库继续改结构。
    """
    db_path = settings.app_db
    if not db_path.exists() or db_path.stat().st_size == 0:
        return {"created": False, "reason": "数据库尚不存在，无需备份"}
    current = schema_version().get("current")
    if current is not None and int(current) >= SCHEMA_VERSION:
        return {"created": False, "reason": f"已是最新结构版本 {current}"}
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    target = settings.data_dir / "backups" / f"pre-migration-{stamp}"
    try:
        target.mkdir(parents=True, exist_ok=True)
        copied: list[str] = []
        for suffix in ("", "-wal", "-shm"):
            source = Path(str(db_path) + suffix)
            if source.exists():
                shutil.copy2(source, target / source.name)
                copied.append(source.name)
    except OSError as exc:
        raise RuntimeError(
            f"迁移前备份失败，已中止迁移（库未改动）：{exc}"
        ) from exc
    return {
        "created": True,
        "dir": str(target),
        "files": copied,
        "from_version": current,
        "target_version": SCHEMA_VERSION,
    }

REQUIRED_TABLES: tuple[str, ...] = (
    "profiles",
    "signals",
    "topic_cards",
    "content_jobs",
    "content_versions",
    "retrieval_traces",
    "publish_sessions",
    "web_model_runs",
    "content_feature_values",
    "engagement_predictions",
    "content_outcomes",
    "schema_migrations",
    "collection_runs",
    "raw_notes",
    "authors",
    "author_snapshots",
    "watch_targets",
    "note_snapshots",
    "note_features",
    "trend_scores",
    "collection_failures",
    "publish_outcomes",
    "trend_decisions",
    "account_topic_proposals",
    "publish_experiments",
    "publish_recovery_tasks",
    "action_logs",
    "task_locks",
    "behavior_budgets",
    "stability_snapshots",
    "ops_reports",
    "template_candidates",
    "scheduled_jobs",
    "access_audit",
    "asset_sets",
    "content_assets",
    "owner_accounts",
    "account_profiles",
    "task_runs",
    "security_events",
    "content_calendar",
    "note_metrics",
    "usage_events",
)

def integrity_check() -> dict[str, Any]:
    """数据库完整性检查，供诊断与阶段门禁使用。"""
    if not settings.app_db.exists():
        return {
            "status": "failed",
            "reason": "数据库文件不存在",
            "database": str(settings.app_db),
        }
    with connect() as conn:
        pragma = conn.execute("PRAGMA integrity_check").fetchone()[0]
        violations = conn.execute("PRAGMA foreign_key_check").fetchall()
        existing = {
            row["name"]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
    missing = [name for name in REQUIRED_TABLES if name not in existing]
    ok = pragma == "ok" and not violations and not missing
    return {
        "status": "ok" if ok else "failed",
        "pragma": pragma,
        "foreign_key_violations": len(violations),
        "missing_tables": missing,
        "database": str(settings.app_db),
    }
