"""建表 DDL 与初始化入口（含初始化锁与瞬时错误重试）。"""

from __future__ import annotations

import sqlite3
import threading
import time

from app.config import settings
from app.db_ops.core import connect
from app.db_ops.helpers import utc_now
from app.db_ops.maintenance import pre_migration_backup
from app.db_ops.migrations import _apply_migrations

_INIT_LOCK = threading.Lock()

_TRANSIENT_DB_ERRORS = ("readonly", "locked", "busy")

def init_db() -> None:
    """建库与迁移。可重复调用；并发写入繁忙时做有限重试。

    API 启动、worker 与脚本可能同时触发初始化，因此用进程内锁串行化；
    初始化本身是幂等的，遇到瞬时锁冲突重试一次是安全的。
    """
    with _INIT_LOCK:
        for attempt in range(3):
            try:
                _init_db_schema()
                return
            except sqlite3.OperationalError as exc:
                message = str(exc).lower()
                if attempt == 2 or not any(
                    token in message for token in _TRANSIENT_DB_ERRORS
                ):
                    raise
                time.sleep(0.1 * (attempt + 1))

def _init_db_schema() -> None:
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    # V2-0-03：任何结构性迁移前必须有可回滚备份；首次建库无需备份。
    pre_migration_backup()
    with connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS profiles (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                accounts TEXT NOT NULL DEFAULT '[]',
                long_term_theme TEXT NOT NULL DEFAULT '',
                audience TEXT NOT NULL DEFAULT '',
                ninety_day_goal TEXT NOT NULL DEFAULT '',
                capacity TEXT NOT NULL DEFAULT '',
                brand_voice TEXT NOT NULL DEFAULT '',
                content_boundaries TEXT NOT NULL DEFAULT '',
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS signals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source TEXT NOT NULL,
                source_id TEXT,
                keyword TEXT NOT NULL DEFAULT '',
                title TEXT NOT NULL DEFAULT '',
                content TEXT NOT NULL DEFAULT '',
                author TEXT NOT NULL DEFAULT '',
                url TEXT NOT NULL DEFAULT '',
                metrics TEXT NOT NULL DEFAULT '{}',
                raw TEXT NOT NULL DEFAULT '{}',
                collected_at TEXT NOT NULL,
                UNIQUE(source, source_id)
            );

            CREATE TABLE IF NOT EXISTS topic_cards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                audience TEXT NOT NULL,
                user_problem TEXT NOT NULL,
                angle TEXT NOT NULL,
                content_function TEXT NOT NULL,
                score REAL NOT NULL,
                evidence_ids TEXT NOT NULL DEFAULT '[]',
                evidence_mode TEXT NOT NULL DEFAULT 'platform',
                knowledge_refs TEXT NOT NULL DEFAULT '[]',
                status TEXT NOT NULL DEFAULT 'candidate',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS content_jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic_card_id INTEGER REFERENCES topic_cards(id),
                status TEXT NOT NULL,
                selected_title TEXT NOT NULL DEFAULT '',
                selected_hook TEXT NOT NULL DEFAULT '',
                body TEXT NOT NULL DEFAULT '',
                generation_packet TEXT NOT NULL DEFAULT '{}',
                review TEXT NOT NULL DEFAULT '{}',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS content_versions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content_job_id INTEGER NOT NULL REFERENCES content_jobs(id),
                step TEXT NOT NULL,
                payload TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS retrieval_traces (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query TEXT NOT NULL,
                platform TEXT NOT NULL,
                stage TEXT NOT NULL,
                result_ids TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS publish_sessions (
                id TEXT PRIMARY KEY,
                content_job_id INTEGER NOT NULL REFERENCES content_jobs(id),
                status TEXT NOT NULL,
                image_paths TEXT NOT NULL DEFAULT '[]',
                message TEXT NOT NULL DEFAULT '',
                platform_url TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS web_model_runs (
                id TEXT PRIMARY KEY,
                content_job_id INTEGER NOT NULL REFERENCES content_jobs(id),
                provider TEXT NOT NULL,
                status TEXT NOT NULL,
                message TEXT NOT NULL DEFAULT '',
                result TEXT NOT NULL DEFAULT '',
                platform_url TEXT NOT NULL DEFAULT '',
                applied INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS content_feature_values (
                entity_type TEXT NOT NULL,
                entity_id INTEGER NOT NULL,
                content_hash TEXT NOT NULL,
                feature_version TEXT NOT NULL,
                feature_name TEXT NOT NULL,
                feature_value_json TEXT,
                confidence REAL NOT NULL,
                evidence_json TEXT NOT NULL DEFAULT '[]',
                missing_reason TEXT,
                extractor_version TEXT NOT NULL,
                extracted_at TEXT NOT NULL,
                PRIMARY KEY
                    (entity_type, entity_id, feature_version, feature_name)
            );

            CREATE TABLE IF NOT EXISTS engagement_predictions (
                entity_type TEXT NOT NULL,
                entity_id INTEGER NOT NULL,
                content_hash TEXT NOT NULL,
                model_version TEXT NOT NULL,
                feature_version TEXT NOT NULL,
                platform TEXT NOT NULL,
                content_format TEXT NOT NULL,
                stage TEXT NOT NULL,
                prediction_json TEXT NOT NULL,
                dominant_potential TEXT NOT NULL,
                save_potential REAL,
                like_potential REAL,
                comment_potential REAL,
                share_potential REAL,
                quality_score REAL,
                risk_score REAL,
                risk_level TEXT NOT NULL,
                prediction_confidence REAL NOT NULL,
                calibration_status TEXT NOT NULL,
                created_at TEXT NOT NULL,
                PRIMARY KEY (entity_type, entity_id, model_version)
            );

            CREATE TABLE IF NOT EXISTS content_outcomes (
                entity_type TEXT NOT NULL,
                entity_id INTEGER NOT NULL,
                likes INTEGER,
                saves INTEGER,
                comments INTEGER,
                shares INTEGER,
                impressions INTEGER,
                window_hours INTEGER,
                traffic_source TEXT,
                paid INTEGER NOT NULL DEFAULT 0,
                incentivised INTEGER NOT NULL DEFAULT 0,
                observed_at TEXT NOT NULL,
                source TEXT NOT NULL,
                PRIMARY KEY (entity_type, entity_id)
            );

            CREATE INDEX IF NOT EXISTS idx_predictions_signal_sort
                ON engagement_predictions
                (entity_type, model_version, save_potential, like_potential,
                 comment_potential, share_potential);

            CREATE INDEX IF NOT EXISTS idx_feature_values_name
                ON content_feature_values
                (feature_version, feature_name, entity_type);
            """
        )
        _apply_migrations(conn)
        conn.execute(
            """
            INSERT OR IGNORE INTO profiles
            (id, accounts, updated_at) VALUES (1, '["小红书"]', ?)
            """,
            (utc_now(),),
        )
