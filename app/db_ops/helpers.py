"""JSON/时间/行转换与幂等补列等基础辅助。"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
import json
import sqlite3

def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()

def json_dump(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False)

def json_load(value: str | None, default: Any = None) -> Any:
    if not value:
        return default
    return json.loads(value)

def _table_columns(conn: sqlite3.Connection, table: str) -> set[str]:
    return {row["name"] for row in conn.execute(f"PRAGMA table_info({table})").fetchall()}

def _add_column(
    conn: sqlite3.Connection, table: str, column: str, definition: str
) -> None:
    """幂等地补列；已存在则跳过。"""
    if column in _table_columns(conn, table):
        return
    conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")

def row_dict(row: sqlite3.Row) -> dict[str, Any]:
    return {key: row[key] for key in row.keys()}
