from __future__ import annotations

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


SCHEMA_VERSION = 28

# 迁移必须幂等，且只能新增结构或补齐缺失列；不得删除历史数据。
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
)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def json_dump(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False)


def json_load(value: str | None, default: Any = None) -> Any:
    if not value:
        return default
    return json.loads(value)


@contextmanager
def connect(path: Path | None = None) -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(path or settings.app_db, timeout=15)
    conn.row_factory = sqlite3.Row
    # 服务进程、发布 worker 与运营日报可能同时读写同一个库文件；
    # busy_timeout 让并发写入排队等待，而不是直接抛 "database is locked"。
    conn.execute("PRAGMA busy_timeout = 15000")
    conn.execute("PRAGMA foreign_keys = ON")
    # 切换日志模式需要短暂的排他访问；已经是 WAL 时不再重复切换。
    if str(conn.execute("PRAGMA journal_mode").fetchone()[0]).lower() != "wal":
        conn.execute("PRAGMA journal_mode = WAL")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def _table_columns(conn: sqlite3.Connection, table: str) -> set[str]:
    return {row["name"] for row in conn.execute(f"PRAGMA table_info({table})").fetchall()}


def _add_column(
    conn: sqlite3.Connection, table: str, column: str, definition: str
) -> None:
    """幂等地补列；已存在则跳过。"""
    if column in _table_columns(conn, table):
        return
    conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")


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


def _migration_stage2_trend_support(conn: sqlite3.Connection) -> None:
    """阶段 2：为标准层补齐话题/音乐/素材引用/版权字段，并新增人工确认动作表。"""
    additions = (
        ("topics_json", "TEXT NOT NULL DEFAULT '[]'"),
        ("music_json", "TEXT"),
        ("media_refs_json", "TEXT NOT NULL DEFAULT '[]'"),
        ("rights_json", "TEXT NOT NULL DEFAULT '{}'"),
    )
    existing = _table_columns(conn, "note_snapshots")
    for column, definition in additions:
        if column not in existing:
            conn.execute(f"ALTER TABLE note_snapshots ADD COLUMN {column} {definition}")

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS trend_decisions (
            content_id TEXT NOT NULL,
            window_minutes INTEGER NOT NULL,
            bucket_start TEXT NOT NULL,
            decision TEXT NOT NULL,
            decided_by TEXT NOT NULL DEFAULT 'human',
            note TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            PRIMARY KEY (content_id, window_minutes, bucket_start)
        )
        """
    )


def _migration_stage3_account_observation(conn: sqlite3.Connection) -> None:
    """阶段 3：观察结论进入选题必须先经过人工确认，因此单独记录提案状态。"""
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS account_topic_proposals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_id TEXT NOT NULL,
            title TEXT NOT NULL,
            angle TEXT NOT NULL,
            content_function TEXT NOT NULL DEFAULT '',
            audience TEXT NOT NULL DEFAULT '',
            user_problem TEXT NOT NULL DEFAULT '',
            evidence_json TEXT NOT NULL DEFAULT '{}',
            status TEXT NOT NULL DEFAULT 'pending_confirmation',
            proposed_by TEXT NOT NULL DEFAULT 'system',
            confirmed_by TEXT,
            confirmed_at TEXT,
            topic_card_id INTEGER,
            note TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """
    )


def _migration_stage4_publish_closure(conn: sqlite3.Connection) -> None:
    """阶段 4：发布会话补齐内容哈希、失败阶段、人工处置与频率实验。"""
    additions = (
        ("content_hash", "TEXT NOT NULL DEFAULT ''"),
        ("version_id", "INTEGER"),
        ("experiment_id", "INTEGER"),
        ("error_stage", "TEXT NOT NULL DEFAULT ''"),
        ("asset_manifest_json", "TEXT NOT NULL DEFAULT '[]'"),
        ("resolved_by", "TEXT"),
        ("resolved_at", "TEXT"),
        ("resolution", "TEXT NOT NULL DEFAULT ''"),
        ("resolution_note", "TEXT NOT NULL DEFAULT ''"),
    )
    existing = _table_columns(conn, "publish_sessions")
    for column, definition in additions:
        if column not in existing:
            conn.execute(
                f"ALTER TABLE publish_sessions ADD COLUMN {column} {definition}"
            )

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS publish_experiments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            posts_per_day INTEGER NOT NULL,
            min_interval_minutes INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'active',
            reason TEXT NOT NULL DEFAULT '',
            activated_by TEXT NOT NULL DEFAULT 'human',
            effective_at TEXT NOT NULL,
            retired_at TEXT,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS publish_recovery_tasks (
            session_id TEXT NOT NULL,
            window_hours INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            due_at TEXT NOT NULL,
            attempts INTEGER NOT NULL DEFAULT 0,
            last_error TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            PRIMARY KEY (session_id, window_hours)
        )
        """
    )


def _migration_stage5_behavior_governance(conn: sqlite3.Connection) -> None:
    """阶段 5：动作日志、任务锁、任务预算与稳定性快照。"""
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS action_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_id TEXT NOT NULL,
            task_type TEXT NOT NULL DEFAULT '',
            account_id TEXT NOT NULL DEFAULT '',
            stage TEXT NOT NULL DEFAULT '',
            action TEXT NOT NULL DEFAULT '',
            target TEXT NOT NULL DEFAULT '',
            ok INTEGER NOT NULL DEFAULT 1,
            elapsed_ms INTEGER,
            detail_json TEXT NOT NULL DEFAULT '{}',
            created_at TEXT NOT NULL
        )
        """
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_action_logs_task ON action_logs(task_id, id)"
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS task_locks (
            lock_key TEXT PRIMARY KEY,
            task_id TEXT NOT NULL,
            task_type TEXT NOT NULL,
            account_id TEXT NOT NULL DEFAULT '',
            acquired_at TEXT NOT NULL,
            expires_at TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS behavior_budgets (
            task_type TEXT PRIMARY KEY,
            daily_limit INTEGER NOT NULL,
            cooldown_minutes INTEGER NOT NULL,
            max_attempts INTEGER NOT NULL DEFAULT 2,
            backoff_minutes INTEGER NOT NULL DEFAULT 30,
            updated_at TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS stability_snapshots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            window_start TEXT NOT NULL,
            window_end TEXT NOT NULL,
            metrics_json TEXT NOT NULL DEFAULT '{}',
            status TEXT NOT NULL,
            reasons_json TEXT NOT NULL DEFAULT '[]',
            created_at TEXT NOT NULL
        )
        """
    )


def _migration_stage6_ops_loop(conn: sqlite3.Connection) -> None:
    """阶段 6：选题来源归因与每日/每周运营报告留档。"""
    _add_column(conn, "topic_cards", "source", "TEXT NOT NULL DEFAULT 'manual'")
    _add_column(conn, "topic_cards", "source_ref", "TEXT NOT NULL DEFAULT ''")
    _add_column(conn, "topic_cards", "created_by", "TEXT NOT NULL DEFAULT ''")
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS ops_reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            report_date TEXT NOT NULL,
            kind TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'ok',
            payload_json TEXT NOT NULL DEFAULT '{}',
            generated_by TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            UNIQUE(report_date, kind)
        )
        """
    )


def _migration_stage2_template_candidates(conn: sqlite3.Connection) -> None:
    """模板候选：只有人工确认后才落库，作为「产品更新用模板」的可查询来源。"""
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS template_candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content_id TEXT NOT NULL,
            window_minutes INTEGER NOT NULL,
            bucket_start TEXT NOT NULL,
            title TEXT NOT NULL DEFAULT '',
            content_type TEXT NOT NULL DEFAULT '',
            author_id TEXT NOT NULL DEFAULT '',
            source_url TEXT NOT NULL DEFAULT '',
            rights_status TEXT NOT NULL DEFAULT '',
            media_refs_json TEXT NOT NULL DEFAULT '[]',
            evidence_json TEXT NOT NULL DEFAULT '{}',
            status TEXT NOT NULL DEFAULT 'candidate',
            confirmed_by TEXT NOT NULL DEFAULT '',
            note TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            UNIQUE(content_id, window_minutes, bucket_start)
        )
        """
    )


def _migration_stage4_publish_mode(conn: sqlite3.Connection) -> None:
    """发布形态：text_image=平台文字配图（默认），image_text=上传自有图片素材。"""
    _add_column(
        conn, "content_jobs", "publish_mode", "TEXT NOT NULL DEFAULT 'text_image'"
    )


def _migration_v2_account_identity(conn: sqlite3.Connection) -> None:
    """阶段 1-01：目标账号身份规范化（内部键 / 平台用户 ID / 来源链接分离）。"""
    _add_column(conn, "watch_targets", "internal_account_key", "TEXT NOT NULL DEFAULT ''")
    _add_column(conn, "watch_targets", "platform_user_id", "TEXT NOT NULL DEFAULT ''")
    _add_column(conn, "watch_targets", "identity_status", "TEXT NOT NULL DEFAULT 'unverified'")
    _add_column(conn, "watch_targets", "identity_source", "TEXT NOT NULL DEFAULT ''")
    # 历史行：account_id 就是内部键；平台 ID 未知，保持空串（不猜测）。
    conn.execute(
        "UPDATE watch_targets SET internal_account_key = account_id "
        "WHERE internal_account_key = ''"
    )
    conn.execute(
        "UPDATE watch_targets SET identity_source = 'legacy' WHERE identity_source = ''"
    )
    conn.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS idx_watch_targets_platform_user "
        "ON watch_targets (platform_user_id) WHERE platform_user_id <> ''"
    )


def _migration_v2_publish_account_binding(conn: sqlite3.Connection) -> None:
    """阶段 1-02：发布会话按账号持久化，供活动会话隔离与错号防护使用。

    历史会话无法可靠反推账号，`account_id` 保持空串并置为 `unbound`；
    闸门会拒绝未绑定账号的会话进入真实发布，而不是假定它是某个账号。
    """
    _add_column(conn, "publish_sessions", "account_id", "TEXT NOT NULL DEFAULT ''")
    _add_column(conn, "publish_sessions", "account_profile", "TEXT NOT NULL DEFAULT ''")
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_publish_sessions_account_status "
        "ON publish_sessions (account_id, status)"
    )


def _migration_v2_publish_outcome_constraints(conn: sqlite3.Connection) -> None:
    """阶段 1-03：回收数据强约束（外键 / 窗口白名单 / 非负计数 / 来源等级）。

    重建表是唯一能给 SQLite 既有表补 CHECK 的方式。违反新约束的历史行不删除、
    不改写，迁入 `publish_outcomes_legacy` 保留证据并记录原因。
    """
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS publish_outcomes_legacy (
            publish_session_id TEXT NOT NULL,
            window_hours INTEGER NOT NULL,
            payload_json TEXT NOT NULL,
            invalid_reason TEXT NOT NULL DEFAULT '',
            migrated_at TEXT NOT NULL,
            PRIMARY KEY (publish_session_id, window_hours)
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS publish_outcomes_v2 (
            publish_session_id TEXT NOT NULL REFERENCES publish_sessions(id),
            window_hours INTEGER NOT NULL CHECK (window_hours IN (24, 72, 168)),
            account_id TEXT NOT NULL DEFAULT '',
            content_job_id INTEGER,
            content_id TEXT,
            likes INTEGER CHECK (likes IS NULL OR likes >= 0),
            saves INTEGER CHECK (saves IS NULL OR saves >= 0),
            comments INTEGER CHECK (comments IS NULL OR comments >= 0),
            shares INTEGER CHECK (shares IS NULL OR shares >= 0),
            impressions INTEGER CHECK (impressions IS NULL OR impressions >= 0),
            views INTEGER CHECK (views IS NULL OR views >= 0),
            metrics_source TEXT NOT NULL,
            source_tier TEXT NOT NULL DEFAULT 'A'
                CHECK (source_tier IN ('A', 'B', 'C', 'D')),
            field_status_json TEXT NOT NULL DEFAULT '{}',
            collected_at TEXT NOT NULL,
            run_id TEXT NOT NULL DEFAULT '',
            PRIMARY KEY (publish_session_id, window_hours)
        )
        """
    )
    sessions = {
        row["id"]: dict(row)
        for row in conn.execute(
            "SELECT id, content_job_id, account_id FROM publish_sessions"
        ).fetchall()
    }
    counters = ("likes", "saves", "comments", "shares", "impressions", "views")
    now = utc_now()
    for row in conn.execute("SELECT * FROM publish_outcomes").fetchall():
        item = dict(row)
        session = sessions.get(item["publish_session_id"])
        reason = ""
        if session is None:
            reason = "缺失发布会话"
        elif int(item["window_hours"]) not in (24, 72, 168):
            reason = "非法回收窗口"
        elif str(item["source_tier"] or "").upper() not in ("A", "B", "C", "D"):
            reason = "非法来源等级"
        elif any(item[name] is not None and int(item[name]) < 0 for name in counters):
            reason = "负数计数"
        if reason:
            conn.execute(
                "INSERT OR REPLACE INTO publish_outcomes_legacy "
                "(publish_session_id, window_hours, payload_json, invalid_reason, migrated_at) "
                "VALUES (?, ?, ?, ?, ?)",
                (
                    item["publish_session_id"],
                    int(item["window_hours"]),
                    json_dump(item),
                    reason,
                    now,
                ),
            )
            continue
        conn.execute(
            """
            INSERT OR REPLACE INTO publish_outcomes_v2 (
                publish_session_id, window_hours, account_id, content_job_id, content_id,
                likes, saves, comments, shares, impressions, views,
                metrics_source, source_tier, field_status_json, collected_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                item["publish_session_id"],
                int(item["window_hours"]),
                session.get("account_id") or "",
                session.get("content_job_id"),
                item["content_id"],
                item["likes"],
                item["saves"],
                item["comments"],
                item["shares"],
                item["impressions"],
                item["views"],
                item["metrics_source"],
                str(item["source_tier"] or "A").upper(),
                item["field_status_json"] or "{}",
                item["collected_at"],
            ),
        )
    conn.execute("DROP TABLE publish_outcomes")
    conn.execute("ALTER TABLE publish_outcomes_v2 RENAME TO publish_outcomes")
    # PRAGMA foreign_keys 是连接级开关，任何绕过 app.db.connect() 的写入都会失去保护。
    # 这里用触发器把「回收数据必须挂在真实发布会话上」下沉为库级约束。
    conn.execute(
        """
        CREATE TRIGGER IF NOT EXISTS trg_publish_outcomes_insert_session
        BEFORE INSERT ON publish_outcomes
        WHEN NOT EXISTS (
            SELECT 1 FROM publish_sessions WHERE id = NEW.publish_session_id
        )
        BEGIN
            SELECT RAISE(ABORT, 'publish_outcomes.publish_session_id 必须存在于 publish_sessions');
        END
        """
    )
    conn.execute(
        """
        CREATE TRIGGER IF NOT EXISTS trg_publish_outcomes_update_session
        BEFORE UPDATE ON publish_outcomes
        WHEN NOT EXISTS (
            SELECT 1 FROM publish_sessions WHERE id = NEW.publish_session_id
        )
        BEGIN
            SELECT RAISE(ABORT, 'publish_outcomes.publish_session_id 必须存在于 publish_sessions');
        END
        """
    )


def _migration_v2_copy_guard_fingerprints(conn: sqlite3.Connection) -> None:
    """阶段 1-04：正文/标签/结构指纹，供复制检测使用。

    全文可能受存储或合规限制，这里保存「最小必要指纹 + 摘要片段」：
    精确重复靠哈希，相似度靠摘要片段的分片重合，均可审计且不扩散原文。
    """
    _add_column(conn, "note_snapshots", "body_excerpt", "TEXT")
    _add_column(conn, "note_snapshots", "body_sha256", "TEXT")
    _add_column(conn, "note_snapshots", "title_sha256", "TEXT")
    _add_column(conn, "note_snapshots", "tag_signature", "TEXT NOT NULL DEFAULT ''")
    _add_column(
        conn, "note_snapshots", "structure_signature", "TEXT NOT NULL DEFAULT ''"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_note_snapshots_body_sha "
        "ON note_snapshots (body_sha256) WHERE body_sha256 IS NOT NULL"
    )


def _migration_v2_trend_time_window(conn: sqlite3.Connection) -> None:
    """阶段 1-05：把业务观察窗口与快照分桶粒度分开记录。

    历史数据用 window_minutes 同时承担两种语义，迁移时按旧语义回填：
    observation_window 由窗口分钟数换算，snapshot_bucket_minutes 沿用旧分桶值。
    """
    _add_column(
        conn, "trend_scores", "observation_window", "TEXT NOT NULL DEFAULT '24h'"
    )
    _add_column(
        conn, "trend_scores", "snapshot_bucket_minutes", "INTEGER NOT NULL DEFAULT 60"
    )
    _add_column(conn, "trend_scores", "published_at", "TEXT")
    _add_column(conn, "trend_scores", "latest_snapshot_at", "TEXT")
    conn.execute(
        """
        UPDATE trend_scores SET observation_window = CASE window_minutes
            WHEN 1440 THEN '24h'
            WHEN 4320 THEN '72h'
            WHEN 10080 THEN '7d'
            ELSE window_minutes || 'min'
        END
        """
    )
    conn.execute("UPDATE trend_scores SET snapshot_bucket_minutes = window_minutes")
    conn.execute(
        "UPDATE trend_scores SET latest_snapshot_at = bucket_start "
        "WHERE latest_snapshot_at IS NULL"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_trend_scores_observation_window "
        "ON trend_scores (observation_window, computed_at)"
    )


def _migration_v2_run_correlation(conn: sqlite3.Connection) -> None:
    """阶段 5-02：统一 run ID / correlation ID，供跨链路追溯。"""
    _add_column(conn, "action_logs", "run_id", "TEXT NOT NULL DEFAULT ''")
    _add_column(conn, "action_logs", "correlation_id", "TEXT NOT NULL DEFAULT ''")
    _add_column(conn, "publish_sessions", "run_id", "TEXT NOT NULL DEFAULT ''")
    _add_column(conn, "collection_runs", "correlation_id", "TEXT NOT NULL DEFAULT ''")
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_action_logs_run ON action_logs (run_id, id)"
    )


def _migration_v2_scheduler_claims(conn: sqlite3.Connection) -> None:
    """阶段 5-03：调度任务历史与 claim/lease，替代单文件 JSON 状态。"""
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS scheduled_jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_key TEXT NOT NULL,
            scheduled_for TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            claimed_by TEXT NOT NULL DEFAULT '',
            lease_until TEXT,
            attempt INTEGER NOT NULL DEFAULT 0,
            run_id TEXT NOT NULL DEFAULT '',
            started_at TEXT,
            finished_at TEXT,
            error TEXT NOT NULL DEFAULT '',
            result_json TEXT NOT NULL DEFAULT '{}',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            UNIQUE (job_key, scheduled_for)
        )
        """
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_scheduled_jobs_status "
        "ON scheduled_jobs (status, lease_until)"
    )


def _migration_v2_access_audit(conn: sqlite3.Connection) -> None:
    """阶段 0-04：敏感接口访问审计（谁、在什么时间、访问了什么、是否放行）。"""
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS access_audit (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            at TEXT NOT NULL,
            actor TEXT NOT NULL DEFAULT '',
            method TEXT NOT NULL,
            path TEXT NOT NULL,
            allowed INTEGER NOT NULL DEFAULT 0,
            reason TEXT NOT NULL DEFAULT '',
            client_host TEXT NOT NULL DEFAULT '',
            task_id TEXT NOT NULL DEFAULT ''
        )
        """
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_access_audit_at ON access_audit (at, id)"
    )


def _migration_v2_scheduled_job_correlation(conn: sqlite3.Connection) -> None:
    """V2-5-02：调度任务也要有可查的链路 ID。

    run_id 只是「这一次执行」的 ID，同一任务不同天、不同 worker 的 run_id 都不同；
    correlation_id 用来回答「这次执行是被哪个请求/哪条链路触发的」。
    旧行为空字符串（历史数据不猜测），新执行由 claim() 从当前上下文写入。
    """
    _add_column(conn, "scheduled_jobs", "correlation_id", "TEXT NOT NULL DEFAULT ''")
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_scheduled_jobs_correlation"
        " ON scheduled_jobs (correlation_id)"
    )


def _migration_v3_signal_collection_records(conn: sqlite3.Connection) -> None:
    """V3.1：信号必须能追溯到某一次采集，采集记录支持软删除。

    ``collection_run_id`` 为空的是旧版本遗留信号，不进入新的「本次采集」流；
    保留旧行是为了不破坏已有选题卡的 evidence_ids。
    """
    _add_column(conn, "signals", "collection_run_id", "TEXT")
    _add_column(conn, "signals", "matched_by", "TEXT NOT NULL DEFAULT '[]'")
    _add_column(conn, "collection_runs", "deleted_at", "TEXT NOT NULL DEFAULT ''")
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_signals_collection_run"
        " ON signals (collection_run_id, id)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_collection_runs_visible"
        " ON collection_runs (deleted_at, started_at)"
    )


def _migration_v3_signal_visual_summary(conn: sqlite3.Connection) -> None:
    """V3.2：采集后对封面做视觉学习，并把总结注入内容工厂。

    图片地址单独存列，避免让视觉分析依赖解析 ``signals.raw`` 的平台结构；
    采集批次额外记录原始条数与补全条数，页面可解释“为什么只剩几条”。
    """
    _add_column(conn, "signals", "media_refs_json", "TEXT NOT NULL DEFAULT '[]'")
    _add_column(conn, "collection_runs", "raw_count", "INTEGER NOT NULL DEFAULT 0")
    _add_column(
        conn, "collection_runs", "details_enriched", "INTEGER NOT NULL DEFAULT 0"
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS signal_visual_summaries (
            run_id TEXT PRIMARY KEY,
            status TEXT NOT NULL DEFAULT 'pending',
            analysis_mode TEXT NOT NULL DEFAULT '',
            summary_json TEXT NOT NULL DEFAULT '{}',
            item_count INTEGER NOT NULL DEFAULT 0,
            analyzed_count INTEGER NOT NULL DEFAULT 0,
            model TEXT NOT NULL DEFAULT '',
            error TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            finished_at TEXT NOT NULL DEFAULT ''
        )
        """
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_signal_visual_status"
        " ON signal_visual_summaries (status, updated_at)"
    )


def _migration_v3_publish_workbench(conn: sqlite3.Connection) -> None:
    """V3.3：发布工作台需要的轻量字段。

    ``tags_json`` 让标签在内容工厂、发布歌台和 worker 之间保持一致；
    发布会话补 ``mode`` / 截图 / 失败码，演练与正式发布共用同一张表，
    但确认接口会拒绝演练会话，避免把「只填表」误当成真实发布。
    """
    _add_column(conn, "content_jobs", "tags_json", "TEXT NOT NULL DEFAULT '[]'")
    _add_column(conn, "publish_sessions", "mode", "TEXT NOT NULL DEFAULT 'live'")
    _add_column(conn, "publish_sessions", "screenshot_path", "TEXT NOT NULL DEFAULT ''")
    _add_column(conn, "publish_sessions", "failure_code", "TEXT NOT NULL DEFAULT ''")
    _add_column(conn, "publish_sessions", "worker_version", "TEXT NOT NULL DEFAULT ''")
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_publish_sessions_mode_status "
        "ON publish_sessions (mode, status)"
    )


def _migration_v3_publish_automation(conn: sqlite3.Connection) -> None:
    """V3.4：把自动化发布需要的账号与发布形态信息落到会话。

    worker 会从真实创作者页读取当前登录账号，前端必须让用户确认后才允许
    正式发布；发布形态（图文/纯图）也随会话固化，避免演练时选图文、正式
    提交时又变成另一种形态。
    """
    _add_column(conn, "publish_sessions", "publish_form", "TEXT NOT NULL DEFAULT 'image_text'")
    _add_column(conn, "publish_sessions", "creator_name", "TEXT NOT NULL DEFAULT ''")
    _add_column(conn, "publish_sessions", "creator_avatar", "TEXT NOT NULL DEFAULT ''")
    _add_column(conn, "publish_sessions", "account_confirmed_at", "TEXT NOT NULL DEFAULT ''")


def _migration_v4_asset_sets(conn: sqlite3.Connection) -> None:
    """V4 阶段一：把文件系统里的图片变成可选择、可排序的素材清单。

    图片仍落在任务目录，数据库只记录清单与顺序；这样旧任务无需批量搬文件，
    首次访问时按自然序惰性回填即可。``selected`` 决定发布包与发布检查使用
    哪些图，``is_cover`` 只决定第一张封面。
    """
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS asset_sets (
            id TEXT PRIMARY KEY,
            job_id INTEGER NOT NULL REFERENCES content_jobs(id) ON DELETE CASCADE,
            label TEXT NOT NULL DEFAULT '',
            source TEXT NOT NULL DEFAULT 'legacy',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS content_assets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id INTEGER NOT NULL REFERENCES content_jobs(id) ON DELETE CASCADE,
            set_id TEXT NOT NULL REFERENCES asset_sets(id) ON DELETE CASCADE,
            filename TEXT NOT NULL,
            position INTEGER NOT NULL DEFAULT 0,
            role TEXT NOT NULL DEFAULT '',
            is_cover INTEGER NOT NULL DEFAULT 0,
            selected INTEGER NOT NULL DEFAULT 1,
            size INTEGER NOT NULL DEFAULT 0,
            width INTEGER NOT NULL DEFAULT 0,
            height INTEGER NOT NULL DEFAULT 0,
            model TEXT NOT NULL DEFAULT '',
            prompt_hash TEXT NOT NULL DEFAULT '',
            has_ai_label INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            UNIQUE(job_id, filename)
        )
        """
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_content_assets_job_position"
        " ON content_assets (job_id, position, id)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_content_assets_set_position"
        " ON content_assets (set_id, position, id)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_asset_sets_job"
        " ON asset_sets (job_id, created_at)"
    )


def _migration_v4_image_quality(conn: sqlite3.Connection) -> None:
    """V4 阶段三：记录每张生成图的模型、耗时与质量评分。"""
    _add_column(conn, "content_assets", "generation_ms", "INTEGER NOT NULL DEFAULT 0")
    _add_column(conn, "content_assets", "quality_score", "INTEGER NOT NULL DEFAULT 0")
    _add_column(conn, "content_assets", "quality_json", "TEXT NOT NULL DEFAULT '{}'")
    _add_column(conn, "content_assets", "manual_score", "INTEGER NOT NULL DEFAULT 0")


def _migration_v4_phase4_m1(conn: sqlite3.Connection) -> None:
    """V4 阶段四 M1：内容日历、笔记指标快照与用量事件。"""
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS content_calendar (
            id TEXT PRIMARY KEY,
            job_id INTEGER NOT NULL UNIQUE REFERENCES content_jobs(id) ON DELETE CASCADE,
            account_id TEXT NOT NULL DEFAULT 'default',
            planned_at TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'idea',
            channel TEXT NOT NULL DEFAULT 'xiaohongshu',
            note TEXT NOT NULL DEFAULT '',
            reminded_at TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_content_calendar_account_time"
        " ON content_calendar (account_id, planned_at)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_content_calendar_status"
        " ON content_calendar (status, planned_at)"
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS note_metrics (
            id TEXT PRIMARY KEY,
            job_id INTEGER REFERENCES content_jobs(id) ON DELETE CASCADE,
            publish_session_id TEXT NOT NULL,
            note_url TEXT NOT NULL DEFAULT '',
            captured_at TEXT NOT NULL,
            window_hours INTEGER NOT NULL CHECK (window_hours IN (24, 72, 168)),
            views INTEGER,
            likes INTEGER,
            collects INTEGER,
            comments INTEGER,
            shares INTEGER,
            cover_asset_id INTEGER,
            title TEXT NOT NULL DEFAULT '',
            hook TEXT NOT NULL DEFAULT '',
            source TEXT NOT NULL DEFAULT '',
            raw_json TEXT NOT NULL DEFAULT '{}',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            UNIQUE (publish_session_id, window_hours)
        )
        """
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_note_metrics_job"
        " ON note_metrics (job_id, captured_at)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_note_metrics_captured"
        " ON note_metrics (captured_at)"
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS usage_events (
            id TEXT PRIMARY KEY,
            job_id INTEGER REFERENCES content_jobs(id) ON DELETE SET NULL,
            account_id TEXT NOT NULL DEFAULT '',
            provider TEXT NOT NULL DEFAULT '',
            model TEXT NOT NULL DEFAULT '',
            operation TEXT NOT NULL DEFAULT '',
            images INTEGER NOT NULL DEFAULT 0,
            tokens_in INTEGER NOT NULL DEFAULT 0,
            tokens_out INTEGER NOT NULL DEFAULT 0,
            latency_ms INTEGER NOT NULL DEFAULT 0,
            retry INTEGER NOT NULL DEFAULT 0,
            cost_micros INTEGER,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_usage_events_account_time"
        " ON usage_events (account_id, created_at)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_usage_events_job"
        " ON usage_events (job_id, created_at)"
    )
    # 历史发布结果回填为指标快照；只补缺失的 (session, window)，不覆盖人工修正。
    conn.execute(
        """
        INSERT OR IGNORE INTO note_metrics
            (id, job_id, publish_session_id, note_url, captured_at, window_hours,
             views, likes, collects, comments, shares, cover_asset_id, title, hook,
             source, raw_json, created_at, updated_at)
        SELECT
            'nm-' || o.publish_session_id || '-' || o.window_hours,
            o.content_job_id,
            o.publish_session_id,
            COALESCE(s.platform_url, ''),
            COALESCE(o.collected_at, ''),
            o.window_hours,
            o.views, o.likes, o.saves, o.comments, o.shares,
            (SELECT a.id FROM content_assets a
              WHERE a.job_id = o.content_job_id AND a.selected = 1 AND a.is_cover = 1
              ORDER BY a.position, a.id LIMIT 1),
            COALESCE(j.selected_title, ''),
            COALESCE(j.selected_hook, ''),
            'backfill:' || COALESCE(o.metrics_source, 'unknown'),
            '{}',
            COALESCE(o.collected_at, ''),
            COALESCE(o.collected_at, '')
        FROM publish_outcomes o
        LEFT JOIN publish_sessions s ON s.id = o.publish_session_id
        LEFT JOIN content_jobs j ON j.id = o.content_job_id
        """
    )


def _migration_v4_owner_accounts_tasks(conn: sqlite3.Connection) -> None:
    """V4 阶段二：运营者账号、持久任务、安全审计。

    ``watch_targets`` 是选题时观察的同行账号，不能拿来当运营者账号；这里
    另建 owner_accounts，避免把“看别人”和“我是谁”混成一张表。
    """
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS owner_accounts (
            id TEXT PRIMARY KEY,
            display_name TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL DEFAULT 'active',
            is_default INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS account_profiles (
            account_id TEXT PRIMARY KEY REFERENCES owner_accounts(id) ON DELETE CASCADE,
            style_json TEXT NOT NULL DEFAULT '{}',
            profile_json TEXT NOT NULL DEFAULT '{}',
            profile_dir TEXT NOT NULL DEFAULT '',
            cookie_ref TEXT NOT NULL DEFAULT '',
            updated_at TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS task_runs (
            id TEXT PRIMARY KEY,
            task_type TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'queued',
            progress INTEGER NOT NULL DEFAULT 0,
            message TEXT NOT NULL DEFAULT '',
            payload_json TEXT NOT NULL DEFAULT '{}',
            result_json TEXT NOT NULL DEFAULT '{}',
            error TEXT NOT NULL DEFAULT '',
            account_id TEXT NOT NULL DEFAULT '',
            job_id INTEGER,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            finished_at TEXT NOT NULL DEFAULT ''
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS security_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_type TEXT NOT NULL,
            account_id TEXT NOT NULL DEFAULT '',
            session_id TEXT NOT NULL DEFAULT '',
            action TEXT NOT NULL DEFAULT '',
            outcome TEXT NOT NULL DEFAULT '',
            detail_json TEXT NOT NULL DEFAULT '{}',
            created_at TEXT NOT NULL
        )
        """
    )
    _add_column(conn, "content_jobs", "account_id", "TEXT NOT NULL DEFAULT 'default'")
    _add_column(conn, "topic_cards", "account_id", "TEXT NOT NULL DEFAULT 'default'")
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_task_runs_type_status"
        " ON task_runs (task_type, status, updated_at)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_task_runs_account"
        " ON task_runs (account_id, created_at)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_security_events_created"
        " ON security_events (created_at)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_content_jobs_account"
        " ON content_jobs (account_id, created_at)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_topic_cards_account"
        " ON topic_cards (account_id, created_at)"
    )
    now = utc_now()
    conn.execute(
        "INSERT OR IGNORE INTO owner_accounts"
        " (id, display_name, status, is_default, created_at, updated_at)"
        " VALUES ('default', '主账号', 'active', 1, ?, ?)",
        (now, now),
    )
    conn.execute(
        "INSERT OR IGNORE INTO account_profiles"
        " (account_id, style_json, profile_json, profile_dir, cookie_ref, updated_at)"
        " VALUES ('default', '{}', '{}', ?, '', ?)",
        (str(settings.data_dir / "browser-profiles" / "default"), now),
    )


def _migration_v4_recovery_executor(conn: sqlite3.Connection) -> None:
    """V4 复盘回收执行器：补齐任务调度字段（纯增量，可重复执行）。

    只补列与回填，不改既有列、不改历史行状态：
    - next_due_at 由既有的 due_at 推出（due_at 本身就是计划时间 + 档位），
      逾期任务保持 pending/overdue 原状，不回填成 done；
    - resolved_by 只给历史 done 行补 ``manual``，其余留空由代码派生。
    迁移用 SAVEPOINT 包起来，避免 ALTER 逐条自动提交造成半迁移。
    """
    table = "publish_recovery_tasks"
    columns = (
        ("last_attempt_at", "TEXT NOT NULL DEFAULT ''"),
        ("next_due_at", "TEXT NOT NULL DEFAULT ''"),
        ("skipped_reason", "TEXT NOT NULL DEFAULT ''"),
        ("resolved_by", "TEXT NOT NULL DEFAULT ''"),
    )
    conn.execute("SAVEPOINT migration_v4_recovery_executor")
    try:
        for column, definition in columns:
            _add_column(conn, table, column, definition)
        conn.execute(
            "UPDATE publish_recovery_tasks SET next_due_at = due_at"
            " WHERE next_due_at = '' AND due_at <> ''"
            " AND status IN ('pending', 'overdue')"
        )
        conn.execute(
            "UPDATE publish_recovery_tasks SET resolved_by = 'manual'"
            " WHERE resolved_by = '' AND status = 'done'"
        )
        conn.execute("RELEASE SAVEPOINT migration_v4_recovery_executor")
    except BaseException:
        conn.execute("ROLLBACK TO SAVEPOINT migration_v4_recovery_executor")
        conn.execute("RELEASE SAVEPOINT migration_v4_recovery_executor")
        raise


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


def row_dict(row: sqlite3.Row) -> dict[str, Any]:
    return {key: row[key] for key in row.keys()}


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
