"""迁移：趋势/观察/发布闭环等阶段二至阶段六结构。"""

from __future__ import annotations

import sqlite3

from app.db_ops.helpers import _add_column, _table_columns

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
