"""迁移 v6：修补 access_audit.client_host 列漂移。

旧库的 v2 建表语句没有 client_host，但后来的迁移文本补进了该列；
由于 `CREATE TABLE IF NOT EXISTS` 不会修改已存在的表，审计写入一直在
报 `no such column: client_host`。本迁移显式补列（幂等）。
"""

from __future__ import annotations

import sqlite3

from app.db_ops.helpers import _add_column


def _migration_v6_access_audit_client_host(conn: sqlite3.Connection) -> None:
    _add_column(conn, "access_audit", "client_host", "TEXT NOT NULL DEFAULT ''")
