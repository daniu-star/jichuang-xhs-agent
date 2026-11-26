"""app.services.scheduler_ops.state：scheduler.py 拆分实现（R14 纯搬移）。"""

from __future__ import annotations

from typing import Any, Callable
from pathlib import Path
from app.db import connect, json_dump, json_load, row_dict
import json
from app.config import settings
import sqlite3
import threading
from app.services.scheduler_ops.config import (
    JOBS,
    STATUS_FAILED,
    STATUS_PENDING,
    _STATUS_FROM_LEGACY,
)
from app.services.scheduler_ops.common import (
    LOGGER,
)


# --- 旧 JSON 状态：只读迁移 -------------------------------------------------
def _state_path() -> Path:
    """旧 JSON 状态文件位置；仅用于一次性导入历史记录（保留以便测试与运维识别）。"""
    return settings.data_dir / "scheduler_state.json"


def load_state() -> dict[str, Any]:
    """读取旧 JSON 状态（损坏或缺失时返回空状态），仅供迁移使用。"""
    path = _state_path()
    if not path.exists():
        return {"jobs": {}}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"jobs": {}}
    if not isinstance(data, dict) or not isinstance(data.get("jobs"), dict):
        return {"jobs": {}}
    return {"jobs": data["jobs"]}


_legacy_import_lock = threading.Lock()


_legacy_imported = False


def _import_legacy_state() -> int:
    """把旧 JSON 的最后一次运行记录一次性导入 `scheduled_jobs`（幂等）。

    导入后调度状态只读写数据库；旧文件保留作审计，不再被更新。
    返回本次导入的行数（已导入或文件不存在时为 0）。
    """
    global _legacy_imported
    with _legacy_import_lock:
        if _legacy_imported:
            return 0
        jobs = load_state().get("jobs") or {}
        rows: list[tuple[Any, ...]] = []
        for job in JOBS:
            record = jobs.get(job.key)
            if not isinstance(record, dict):
                continue
            day = str(record.get("date") or "").strip()
            db_status = _STATUS_FROM_LEGACY.get(str(record.get("status") or ""))
            if not day or db_status is None:
                continue
            at = str(record.get("at") or "")
            stamp = f"{day}T{at}" if len(at) == 8 else f"{day}T00:00:00"
            detail = record.get("detail")
            result_json = json_dump(
                {
                    "detail": detail if isinstance(detail, dict) else {},
                    "imported_from": "scheduler_state.json",
                }
            )
            error = ""
            if db_status == STATUS_FAILED and isinstance(detail, dict):
                error = str(detail.get("error") or "")
            rows.append(
                (
                    job.key,
                    day,
                    db_status,
                    "legacy-import",
                    1,
                    "legacy-import",
                    stamp,
                    stamp,
                    error,
                    result_json,
                    stamp,
                    stamp,
                )
            )
        if rows:
            with connect() as conn:
                conn.executemany(
                    """
                    INSERT OR IGNORE INTO scheduled_jobs
                    (job_key, scheduled_for, status, claimed_by, attempt, run_id,
                     started_at, finished_at, error, result_json, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    rows,
                )
        _legacy_imported = True
        if rows:
            LOGGER.info("已从旧调度状态文件导入 %d 条历史记录", len(rows))
        return len(rows)


def _ensure_legacy_imported() -> None:
    try:
        _import_legacy_state()
    except sqlite3.Error:
        # 迁移失败不阻塞主流程，但要留痕，并在下一次调用时重试
        LOGGER.exception("旧调度状态迁移失败，本次以数据库记录为准")


# --- claim / lease（SQLite 事务） -------------------------------------------
def _insert_pending_row(
    conn: sqlite3.Connection, job_key: str, scheduled_for: str, stamp: str
) -> None:
    """任务当天第一次出现时补建 pending 行；已存在则不做任何事。"""
    conn.execute(
        """
        INSERT OR IGNORE INTO scheduled_jobs
        (job_key, scheduled_for, status, attempt, created_at, updated_at)
        VALUES (?, ?, ?, 0, ?, ?)
        """,
        (job_key, scheduled_for, STATUS_PENDING, stamp, stamp),
    )
