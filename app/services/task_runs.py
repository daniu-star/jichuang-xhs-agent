"""持久任务记录。

后台选题/初稿仍由进程内线程执行；这里只负责把任务状态落库，保证服务
重启后前端能拿到“已中断、可重试”，而不是轮询一个永远 404 的 task_id。
"""

from __future__ import annotations

from typing import Any

from app.db import connect, json_dump, json_load, row_dict, utc_now

ACTIVE_STATUSES = ("queued", "running")
TERMINAL_STATUSES = ("completed", "failed", "cancelled")


def create(
    task_id: str,
    task_type: str,
    *,
    payload: dict[str, Any] | None = None,
    account_id: str = "",
    job_id: int | None = None,
    status: str = "queued",
    progress: int = 0,
    message: str = "",
) -> dict[str, Any]:
    now = utc_now()
    with connect() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO task_runs"
            " (id, task_type, status, progress, message, payload_json, result_json,"
            "  error, account_id, job_id, created_at, updated_at, finished_at)"
            " VALUES (?, ?, ?, ?, ?, ?, '{}', '', ?, ?, ?, ?, '')",
            (
                task_id,
                task_type,
                status,
                max(0, min(100, int(progress))),
                message,
                json_dump(payload or {}),
                account_id,
                job_id,
                now,
                now,
            ),
        )
    return get(task_id) or {}


def update(task_id: str, **fields: Any) -> dict[str, Any] | None:
    allowed = {"status", "progress", "message", "result", "error", "finished_at"}
    updates: list[str] = []
    values: list[Any] = []
    if "status" in fields:
        updates.append("status = ?")
        values.append(str(fields["status"]))
    if "progress" in fields:
        updates.append("progress = ?")
        values.append(max(0, min(100, int(fields["progress"]))))
    if "message" in fields:
        updates.append("message = ?")
        values.append(str(fields["message"])[:500])
    if "result" in fields:
        updates.append("result_json = ?")
        values.append(json_dump(fields["result"]))
    if "error" in fields:
        updates.append("error = ?")
        values.append(str(fields["error"])[:2000])
    if "finished_at" in fields:
        updates.append("finished_at = ?")
        values.append(str(fields["finished_at"]))
    if not updates:
        return get(task_id)
    updates.append("updated_at = ?")
    values.append(utc_now())
    values.append(task_id)
    with connect() as conn:
        conn.execute(f"UPDATE task_runs SET {', '.join(updates)} WHERE id = ?", values)
    return get(task_id)


def finish(
    task_id: str,
    *,
    status: str = "completed",
    result: dict[str, Any] | None = None,
    error: str = "",
    message: str = "",
) -> dict[str, Any] | None:
    return update(
        task_id,
        status=status,
        progress=100 if status == "completed" else 0,
        result=result or {},
        error=error,
        message=message,
        finished_at=utc_now(),
    )


def get(task_id: str) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM task_runs WHERE id = ?", (task_id,)).fetchone()
    return _public(row) if row else None


def list_runs(
    *, task_type: str = "", account_id: str = "", limit: int = 50
) -> list[dict[str, Any]]:
    clauses: list[str] = []
    values: list[Any] = []
    if task_type:
        clauses.append("task_type = ?")
        values.append(task_type)
    if account_id:
        clauses.append("account_id = ?")
        values.append(account_id)
    where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
    values.append(max(1, min(200, int(limit))))
    with connect() as conn:
        rows = conn.execute(
            f"SELECT * FROM task_runs{where} ORDER BY created_at DESC LIMIT ?", values
        ).fetchall()
    return [_public(row) for row in rows]


def public(row) -> dict[str, Any]:
    return _public(row)


def _public(row) -> dict[str, Any]:
    data = row_dict(row)
    data["payload"] = json_load(data.pop("payload_json", "{}"), {})
    data["result"] = json_load(data.pop("result_json", "{}"), {})
    return data


def recover_interrupted() -> dict[str, Any]:
    """启动时把上次进程留下的未完成任务标记为可重试。"""
    now = utc_now()
    message = "服务重启中断，可重试"
    placeholders = ", ".join("?" for _ in ACTIVE_STATUSES)
    with connect() as conn:
        rows = conn.execute(
            f"SELECT id FROM task_runs WHERE status IN ({placeholders})", ACTIVE_STATUSES
        ).fetchall()
        conn.execute(
            f"UPDATE task_runs SET status = 'failed', error = ?, message = ?,"
            f" updated_at = ?, finished_at = ? WHERE status IN ({placeholders})",
            (message, message, now, now, *ACTIVE_STATUSES),
        )
    return {"recovered": len(rows), "message": message}
