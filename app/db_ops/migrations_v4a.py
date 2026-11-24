"""迁移 v4：素材集、图片质量、阶段四 M1 结构。"""

from __future__ import annotations

import sqlite3

from app.db_ops.helpers import _add_column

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
