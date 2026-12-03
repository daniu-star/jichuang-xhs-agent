"""迁移 v5：反反爬能力层——HTTP 观测账本、风控账本、发布真实性三态。

设计对应《反爬检测认知与应对能力建设》任务书 §4 T2（可观测）与 T3（真实性）：

- ``xhs_http_events``：每一条发往小红书的 HTTP 请求一行（状态码、重试头、
  风险分类、正文摘要）。只记录摘要，不落 Cookie、签名与完整响应。
- ``xhs_risk_events``：风控事件（461/471/300011/429/验证码/登录失效），
  是风险闸门与 canary 停止条件的唯一依据；人工确认后才算关闭。
- ``publish_sessions`` 增加 ``is_sandbox``、``result_state``、
  ``resolution_source``：发布结果拆成 confirmed / unknown_publish_state /
  unresolved / failed 四态，并把沙盒会话从稳定性指标里隔离出去。
  历史行无法可靠回填 ``is_sandbox``（沙盒是启动期全局开关，没有写入行），
  只在有 ``platform_url`` 时回填 result_state；无法判断的一律留空，
  由读取方按 unknown 处理，不猜测。
"""

from __future__ import annotations

import sqlite3

from app.db_ops.helpers import _add_column, _table_columns


def _migration_v5_xhs_capability(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS xhs_http_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            account_id TEXT NOT NULL DEFAULT '',
            method TEXT NOT NULL DEFAULT '',
            url TEXT NOT NULL DEFAULT '',
            status_code INTEGER,
            elapsed_ms INTEGER NOT NULL DEFAULT 0,
            category TEXT NOT NULL DEFAULT 'unknown',
            risk_signal TEXT NOT NULL DEFAULT '',
            retry_after_seconds INTEGER NOT NULL DEFAULT 0,
            body_snippet TEXT NOT NULL DEFAULT '',
            detail_json TEXT NOT NULL DEFAULT '{}'
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS xhs_risk_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            account_id TEXT NOT NULL DEFAULT '',
            signal TEXT NOT NULL,
            source TEXT NOT NULL DEFAULT '',
            http_event_id INTEGER,
            acknowledged INTEGER NOT NULL DEFAULT 0,
            acknowledged_at TEXT NOT NULL DEFAULT '',
            detail_json TEXT NOT NULL DEFAULT '{}'
        )
        """
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_xhs_http_events_created"
        " ON xhs_http_events (created_at)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_xhs_http_events_risk"
        " ON xhs_http_events (risk_signal, created_at)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_xhs_risk_events_open"
        " ON xhs_risk_events (acknowledged, created_at)"
    )

    _add_column(conn, "publish_sessions", "is_sandbox", "INTEGER NOT NULL DEFAULT 0")
    _add_column(conn, "publish_sessions", "result_state", "TEXT NOT NULL DEFAULT ''")
    _add_column(conn, "publish_sessions", "resolution_source", "TEXT NOT NULL DEFAULT ''")
    # 只补齐空值：历史行的 confirmed 无法证明（旧实现把「离开发布页/成功文案」
    # 也判成功），统一降级为 unknown_publish_state，并标出回填来源，避免把
    # 本次要删的启发式结果固化进新指标；result_unknown（API 成功但无 note_id）
    # 同属“结果未知”，publishing（请求发出后中断）才是 unresolved。
    conn.execute(
        """
        UPDATE publish_sessions
           SET result_state = CASE
                   WHEN status = 'published' THEN 'unknown_publish_state'
                   WHEN status = 'result_unknown' THEN 'unknown_publish_state'
                   WHEN status = 'publishing' THEN 'unresolved'
                   WHEN status IN ('failed', 'cancelled') THEN 'failed'
                   ELSE ''
               END,
               resolution_source = CASE
                   WHEN status IN ('published', 'result_unknown')
                       THEN 'legacy_backfill_unverified'
                   WHEN status = 'publishing' THEN 'legacy_backfill_unresolved'
                   WHEN status IN ('failed', 'cancelled') THEN 'legacy_backfill_failed'
                   ELSE resolution_source
               END
         WHERE result_state = ''
        """
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_publish_sessions_result_state"
        " ON publish_sessions (result_state, created_at)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_publish_sessions_sandbox"
        " ON publish_sessions (is_sandbox, created_at)"
    )
