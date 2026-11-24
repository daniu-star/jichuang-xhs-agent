"""数据库连接（WAL/busy_timeout/事务边界）。"""

from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
from typing import Iterator
import sqlite3

from app.config import settings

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
