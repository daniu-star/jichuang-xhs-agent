"""迁移 v3：信号采集、视觉摘要、发布工作台。"""

from __future__ import annotations

import sqlite3

from app.db_ops.helpers import _add_column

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
