"""迁移 v4：任务/所有者账号、恢复执行器、清理遗留 AI 标识列。"""

from __future__ import annotations

import sqlite3

from app.config import settings
from app.db_ops.helpers import _add_column, _table_columns, utc_now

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

def _migration_v4_drop_asset_ai_label(conn: sqlite3.Connection) -> None:
    """R13：删除 content_assets.has_ai_label（R6 已整体移除 AI 标识功能）。

    幂等约定：
    - 列已不存在（新库、或已迁移过的库）→ 直接返回，不报错；
    - 表不存在（早于 v24 的库）→ ``PRAGMA table_info`` 返回空集，同样直接返回；
    - SQLite < 3.35 不支持 ``DROP COLUMN``：保留残留列并记一条 warning（代码已不再
      读写该列，残留不影响功能），迁移仍登记为已应用，避免每次启动都重试。

    只删列、不删任何行：历史图片素材的数据完整性由其余列原样保留。
    """
    table = "content_assets"
    column = "has_ai_label"
    if column not in _table_columns(conn, table):
        return
    if sqlite3.sqlite_version_info < (3, 35, 0):
        import logging

        logging.getLogger(__name__).warning(
            "SQLite %s 不支持 DROP COLUMN，保留 content_assets.%s 残留列（代码已不再使用）",
            sqlite3.sqlite_version,
            column,
        )
        return
    conn.execute("SAVEPOINT migration_v4_drop_asset_ai_label")
    try:
        conn.execute(f"ALTER TABLE {table} DROP COLUMN {column}")
        conn.execute("RELEASE SAVEPOINT migration_v4_drop_asset_ai_label")
    except BaseException:
        conn.execute("ROLLBACK TO SAVEPOINT migration_v4_drop_asset_ai_label")
        conn.execute("RELEASE SAVEPOINT migration_v4_drop_asset_ai_label")
        raise
