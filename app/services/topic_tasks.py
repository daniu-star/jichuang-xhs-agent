"""选题生成后台任务。

选题要等豆包 20—40 秒，不能再让保存账号或点击按钮的请求同步阻塞。
这里只维护进程内的任务状态：启动线程跑生成，HTTP 立刻返回 task_id，
前端轮询进度；服务重启后未完成任务会消失，但已入库的选题不受影响。
"""

from __future__ import annotations

import copy
import threading
import time
import uuid
from typing import Any, Callable

_LOCK = threading.Lock()
_TASKS: dict[str, dict[str, Any]] = {}
_MAX_TASKS = 24
_MAX_AGE_SECONDS = 3600


def _now() -> float:
    return time.time()


def _prune_locked() -> None:
    cutoff = _now() - _MAX_AGE_SECONDS
    stale = [
        task_id
        for task_id, task in _TASKS.items()
        if float(task.get("_created_ts") or 0) < cutoff
    ]
    for task_id in stale:
        _TASKS.pop(task_id, None)
    if len(_TASKS) > _MAX_TASKS:
        oldest = sorted(
            _TASKS.items(), key=lambda pair: float(pair[1].get("_created_ts") or 0)
        )
        for task_id, _ in oldest[: len(_TASKS) - _MAX_TASKS]:
            _TASKS.pop(task_id, None)


def _public(task: dict[str, Any]) -> dict[str, Any]:
    result = copy.deepcopy(task)
    result.pop("_created_ts", None)
    result["elapsed_seconds"] = round(_now() - float(task.get("_created_ts") or 0), 1)
    return result


def _update(task_id: str, **changes: Any) -> None:
    with _LOCK:
        task = _TASKS.get(task_id)
        if task is not None:
            task.update(changes)


def start_generation(
    focus: str = "",
    limit: int = 5,
    target_metric: str = "save_rate",
    *,
    created_by: str = "",
) -> dict[str, Any]:
    task_id = uuid.uuid4().hex
    with _LOCK:
        _prune_locked()
        _TASKS[task_id] = {
            "task_id": task_id,
            "status": "queued",
            "progress": 0,
            "message": "已排队，准备读取账号与本批信号",
            "items": [],
            "error": "",
            "_created_ts": _now(),
        }
    thread = threading.Thread(
        target=_run_generation,
        args=(task_id, focus, limit, target_metric, created_by),
        name=f"topic-generation-{task_id[:8]}",
        daemon=True,
    )
    thread.start()
    return get_generation_task(task_id) or {}


def _run_generation(
    task_id: str,
    focus: str,
    limit: int,
    target_metric: str,
    created_by: str,
) -> None:
    from app.services import agent

    _update(task_id, status="running", progress=4, message="读取账号定位与本批采集信号")

    def progress(percent: int, message: str) -> None:
        _update(
            task_id,
            status="running",
            progress=max(0, min(99, int(percent))),
            message=message,
        )

    try:
        items = agent.generate_topics(
            focus, limit, target_metric, created_by=created_by, progress=progress
        )
        _update(
            task_id,
            status="completed",
            progress=100,
            message=f"已生成 {len(items)} 张选题卡并完成四维初评",
            items=items,
        )
    except Exception as exc:  # noqa: BLE001 - 失败原因要原样交给前端
        _update(
            task_id,
            status="failed",
            progress=100,
            message=f"选题生成失败：{exc}",
            error=str(exc),
        )


def get_generation_task(task_id: str) -> dict[str, Any] | None:
    with _LOCK:
        task = _TASKS.get(task_id)
        return _public(task) if task is not None else None
