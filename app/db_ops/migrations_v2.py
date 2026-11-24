"""迁移 v2：账号身份、发布结果约束、调度租约、审计。"""

from __future__ import annotations

import sqlite3

from app.db_ops.helpers import _add_column, json_dump, utc_now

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
