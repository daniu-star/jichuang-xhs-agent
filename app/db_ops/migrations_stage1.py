"""迁移 v1-v1.x：基础数据模型（阶段一）。"""

from __future__ import annotations

import sqlite3

from app.db_ops.helpers import _table_columns

def _migration_baseline(conn: sqlite3.Connection) -> None:
    """基线结构由 init_db 的建表语句保证，此处只做占位登记。"""

def _migration_topic_evidence_mode(conn: sqlite3.Connection) -> None:
    if "evidence_mode" not in _table_columns(conn, "topic_cards"):
        conn.execute(
            """
            ALTER TABLE topic_cards
            ADD COLUMN evidence_mode TEXT NOT NULL DEFAULT 'platform'
            """
        )

def _migration_stage1_data_foundation(conn: sqlite3.Connection) -> None:
    """阶段 1：原始层、标准层、快照层与派生层分离，并统一指标口径载体。

    设计约束：
    - 原始数据（raw_notes）按采集任务保留，不被后续采集覆盖；
    - 标准与快照（note_snapshots / author_snapshots）按时间窗分桶，主键即幂等键；
    - 派生指标（note_features / trend_scores）必须带版本号，可回溯到快照；
    - 缺失一律写 NULL，不写 0。
    """
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS collection_runs (
            id TEXT PRIMARY KEY,
            idempotency_key TEXT NOT NULL UNIQUE,
            task_type TEXT NOT NULL,
            target_kind TEXT NOT NULL,
            target_value TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL,
            config_json TEXT NOT NULL DEFAULT '{}',
            requested_limit INTEGER,
            collected_count INTEGER NOT NULL DEFAULT 0,
            new_count INTEGER NOT NULL DEFAULT 0,
            updated_count INTEGER NOT NULL DEFAULT 0,
            current_stage TEXT NOT NULL DEFAULT '',
            started_at TEXT NOT NULL,
            finished_at TEXT,
            updated_at TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_collection_runs_status
            ON collection_runs (status, started_at);

        CREATE TABLE IF NOT EXISTS raw_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT NOT NULL REFERENCES collection_runs(id),
            source TEXT NOT NULL,
            source_id TEXT NOT NULL,
            payload_json TEXT NOT NULL,
            payload_hash TEXT NOT NULL,
            collected_at TEXT NOT NULL,
            UNIQUE (run_id, source, source_id)
        );

        CREATE TABLE IF NOT EXISTS authors (
            author_id TEXT PRIMARY KEY,
            name TEXT NOT NULL DEFAULT '',
            source TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            follower_count INTEGER,
            following_count INTEGER,
            note_count INTEGER,
            observed_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS author_snapshots (
            author_id TEXT NOT NULL REFERENCES authors(author_id),
            window_minutes INTEGER NOT NULL,
            bucket_start TEXT NOT NULL,
            source TEXT NOT NULL,
            run_id TEXT,
            follower_count INTEGER,
            following_count INTEGER,
            note_count INTEGER,
            likes_total INTEGER,
            field_status_json TEXT NOT NULL DEFAULT '{}',
            captured_at TEXT NOT NULL,
            PRIMARY KEY (author_id, window_minutes, bucket_start)
        );

        CREATE TABLE IF NOT EXISTS watch_targets (
            account_id TEXT PRIMARY KEY,
            display_name TEXT NOT NULL DEFAULT '',
            source_url TEXT NOT NULL DEFAULT '',
            purpose TEXT NOT NULL DEFAULT '',
            industry TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL DEFAULT 'active',
            refresh_policy TEXT NOT NULL DEFAULT 'daily',
            refresh_minutes INTEGER NOT NULL DEFAULT 1440,
            analysis_allowed INTEGER NOT NULL DEFAULT 1,
            last_success_at TEXT,
            last_error_at TEXT,
            last_error TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS note_snapshots (
            content_id TEXT NOT NULL,
            window_minutes INTEGER NOT NULL,
            bucket_start TEXT NOT NULL,
            source TEXT NOT NULL,
            source_tier TEXT NOT NULL DEFAULT 'A',
            run_id TEXT,
            content_type TEXT,
            author_id TEXT,
            published_at TEXT,
            title TEXT,
            likes INTEGER,
            saves INTEGER,
            comments INTEGER,
            shares INTEGER,
            impressions INTEGER,
            views INTEGER,
            field_status_json TEXT NOT NULL DEFAULT '{}',
            captured_at TEXT NOT NULL,
            PRIMARY KEY (content_id, window_minutes, bucket_start)
        );

        CREATE INDEX IF NOT EXISTS idx_note_snapshots_content
            ON note_snapshots (content_id, bucket_start);

        CREATE TABLE IF NOT EXISTS note_features (
            content_id TEXT NOT NULL,
            snapshot_bucket TEXT NOT NULL,
            feature_name TEXT NOT NULL,
            feature_version TEXT NOT NULL,
            feature_value_json TEXT,
            evidence_json TEXT NOT NULL DEFAULT '[]',
            missing_reason TEXT,
            computed_at TEXT NOT NULL,
            PRIMARY KEY (content_id, snapshot_bucket, feature_version, feature_name)
        );

        CREATE TABLE IF NOT EXISTS trend_scores (
            content_id TEXT NOT NULL,
            window_minutes INTEGER NOT NULL,
            bucket_start TEXT NOT NULL,
            algorithm_version TEXT NOT NULL,
            heat_score REAL,
            value_score REAL,
            confidence_factor REAL NOT NULL,
            final_priority REAL,
            tier TEXT NOT NULL,
            explanation_json TEXT NOT NULL DEFAULT '{}',
            computed_at TEXT NOT NULL,
            PRIMARY KEY (content_id, window_minutes, bucket_start, algorithm_version)
        );

        CREATE TABLE IF NOT EXISTS collection_failures (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT NOT NULL REFERENCES collection_runs(id),
            stage TEXT NOT NULL,
            error_type TEXT NOT NULL,
            retryable INTEGER NOT NULL DEFAULT 0,
            next_action TEXT NOT NULL DEFAULT '',
            message TEXT NOT NULL DEFAULT '',
            occurred_at TEXT NOT NULL,
            resolved_at TEXT
        );

        CREATE INDEX IF NOT EXISTS idx_collection_failures_open
            ON collection_failures (run_id, resolved_at);

        CREATE TABLE IF NOT EXISTS publish_outcomes (
            publish_session_id TEXT NOT NULL,
            window_hours INTEGER NOT NULL,
            content_id TEXT,
            account_id TEXT,
            likes INTEGER,
            saves INTEGER,
            comments INTEGER,
            shares INTEGER,
            impressions INTEGER,
            views INTEGER,
            metrics_source TEXT NOT NULL,
            source_tier TEXT NOT NULL DEFAULT 'A',
            field_status_json TEXT NOT NULL DEFAULT '{}',
            collected_at TEXT NOT NULL,
            PRIMARY KEY (publish_session_id, window_hours)
        );
        """
    )
