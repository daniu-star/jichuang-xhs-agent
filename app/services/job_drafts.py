"""内容任务的后台豆包初稿补全。

建任务时先落模板初稿并立刻返回，让前端能跳进内容工厂；豆包初稿在后台补全，
前端轮询进度。用户如果已经手动改过正文，后台结果不会覆盖人工修改。
"""

from __future__ import annotations

import copy
import logging
import threading
import time
from typing import Any

from app.db import connect, json_dump, utc_now
from app.services import task_runs

LOGGER = logging.getLogger(__name__)

_LOCK = threading.Lock()
_TASKS: dict[int, dict[str, Any]] = {}
_MAX_TASKS = 40
_MAX_AGE_SECONDS = 3600


def _now() -> float:
    return time.time()


def _prune_locked() -> None:
    cutoff = _now() - _MAX_AGE_SECONDS
    for job_id in [
        job_id
        for job_id, task in _TASKS.items()
        if float(task.get("_created_ts") or 0) < cutoff
    ]:
        _TASKS.pop(job_id, None)
    if len(_TASKS) > _MAX_TASKS:
        oldest = sorted(
            _TASKS.items(), key=lambda pair: float(pair[1].get("_created_ts") or 0)
        )
        for job_id, _ in oldest[: len(_TASKS) - _MAX_TASKS]:
            _TASKS.pop(job_id, None)


def _public(task: dict[str, Any]) -> dict[str, Any]:
    result = copy.deepcopy(task)
    result.pop("_created_ts", None)
    result["elapsed_seconds"] = round(_now() - float(task.get("_created_ts") or 0), 1)
    return result


def _update(job_id: int, **changes: Any) -> None:
    with _LOCK:
        task = _TASKS.get(job_id)
        if task is not None:
            task.update(changes)
    task_runs.update(f"draft-{job_id}", **changes)


def start_job_draft(
    job_id: int, expected_updated_at: str = "", account_id: str = ""
) -> dict[str, Any]:
    with _LOCK:
        existing = _TASKS.get(job_id)
        if existing and existing.get("status") in {"queued", "running"}:
            return _public(existing)
        _prune_locked()
        _TASKS[job_id] = {
            "job_id": job_id,
            "status": "queued",
            "progress": 0,
            "message": "模板初稿已就绪，正在排队补全豆包初稿",
            "account_id": account_id,
            "_created_ts": _now(),
        }
    task_runs.create(
        f"draft-{job_id}",
        "job_draft",
        payload={"job_id": job_id, "expected_updated_at": expected_updated_at},
        account_id=account_id,
        job_id=job_id,
        status="queued",
        message="模板初稿已就绪，正在排队补全豆包初稿",
    )
    thread = threading.Thread(
        target=_run_draft,
        args=(job_id, expected_updated_at, account_id),
        name=f"job-draft-{job_id}",
        daemon=True,
    )
    thread.start()
    return get_job_draft_status(job_id)


def _run_draft(job_id: int, expected_updated_at: str, account_id: str = "") -> None:
    from app.services import agent

    _update(job_id, status="running", progress=8, message="豆包正在读选题和账号语境")
    task_runs.update(
        f"draft-{job_id}", status="running", progress=8, message="豆包正在读选题和账号语境"
    )
    try:
        job = agent.get_job(job_id)
        if expected_updated_at and job.get("updated_at") != expected_updated_at:
            _update(
                job_id,
                status="skipped",
                progress=100,
                message="正文已被修改，未覆盖人工编辑",
            )
            return
        packet = job.get("generation_packet") or {}
        topic = packet.get("topic") or {"title": job.get("topic_title") or ""}
        draft_account_id = account_id or str(job.get("account_id") or "")
        context = agent.account_context(
            agent.get_profile() if draft_account_id == "default" else None,
            draft_account_id,
        )
        _update(job_id, status="running", progress=18, message="豆包正在写标题、正文和标签")
        task_runs.update(
            f"draft-{job_id}", status="running", progress=18, message="豆包正在写标题、正文和标签"
        )
        draft = agent._build_llm_draft(topic, context)
        if not draft:
            _update(
                job_id,
                status="failed",
                progress=100,
                message="豆包初稿没有返回可用内容，已保留模板初稿",
            )
            return
        current = agent.get_job(job_id)
        if expected_updated_at and current.get("updated_at") != expected_updated_at:
            _update(
                job_id,
                status="skipped",
                progress=100,
                message="正文已被修改，未覆盖人工编辑",
            )
            return
        _update(job_id, status="running", progress=86, message="正在写入初稿并做四维初评")
        now = utc_now()
        params: list[Any] = [
            (draft.get("titles") or [current.get("selected_title") or ""])[0],
            (draft.get("hooks") or [current.get("selected_hook") or ""])[0],
            draft.get("body") or current.get("body") or "",
            json_dump(draft.get("tags") or []),
            now,
            job_id,
        ]
        where = "id = ?"
        if expected_updated_at:
            where += " AND updated_at = ?"
            params.append(expected_updated_at)
        with connect() as conn:
            cursor = conn.execute(
                f"""
                UPDATE content_jobs
                SET selected_title = ?, selected_hook = ?, body = ?,
                    tags_json = ?, updated_at = ?
                WHERE {where}
                """,
                params,
            )
            if cursor.rowcount == 0:
                _update(
                    job_id,
                    status="skipped",
                    progress=100,
                    message="正文已被修改，未覆盖人工编辑",
                )
                return
            conn.execute(
                """
                INSERT INTO content_versions (content_job_id, step, payload, created_at)
                VALUES (?, 'llm_draft', ?, ?)
                """,
                (job_id, json_dump(draft), now),
            )
        updated = agent.get_job(job_id)
        try:
            agent.store_analysis(
                "job",
                job_id,
                {
                    "platform": "xiaohongshu",
                    "content_format": "image_text",
                    "title": updated["selected_title"],
                    "hook": updated["selected_hook"],
                    "body": updated["body"],
                },
                "draft",
            )
        except Exception:  # noqa: BLE001 - 初评失败不应把已写入的初稿判为失败
            LOGGER.warning("豆包初稿四维初评失败（job %s）", job_id, exc_info=True)
        _update(
            job_id,
            status="completed",
            progress=100,
            message="豆包初稿已完成，正文和排版已更新",
        )
        task_runs.finish(
            f"draft-{job_id}",
            status="completed",
            message="豆包初稿已完成，正文和排版已更新",
        )
    except Exception as exc:  # noqa: BLE001 - 后台失败不能影响已经建好的任务
        LOGGER.warning("豆包初稿后台生成失败（job %s）：%s", job_id, exc)
        _update(
            job_id,
            status="failed",
            progress=100,
            message=f"豆包初稿失败：{exc}；模板初稿仍可编辑",
        )
        task_runs.finish(
            f"draft-{job_id}",
            status="failed",
            error=str(exc),
            message=f"豆包初稿失败：{exc}；模板初稿仍可编辑",
        )


def get_job_draft_status(job_id: int) -> dict[str, Any]:
    with _LOCK:
        task = _TASKS.get(job_id)
        if task is not None:
            return _public(task)
    stored = task_runs.get(f"draft-{job_id}")
    if stored is None:
        return {
            "job_id": job_id,
            "status": "idle",
            "progress": 0,
            "message": "",
            "elapsed_seconds": 0,
        }
    return {
        "job_id": job_id,
        "status": stored.get("status") or "failed",
        "progress": stored.get("progress") or 0,
        "message": stored.get("message") or "服务重启中断，可重试",
        "error": stored.get("error") or "",
        "elapsed_seconds": 0,
    }
