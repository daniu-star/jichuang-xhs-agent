"""子进程治理：worker 环境、退出码、等待退出、shutdown、进程树清理。"""

from __future__ import annotations

from typing import Any
import json
import os
import subprocess
import time

from app.config import settings
from app.db import utc_now
from app.services.publisher_ops.config import _WORKER_ENV_FLAGS, _WORKER_ENV_STRINGS
from app.services.publisher_ops.io import _append_cleanup_log, _session_dir
from app.services.publisher_ops.state import _ACTIVE_WORKERS, _SHUTDOWN_REPORT

def _worker_env() -> dict[str, str]:
    """发布 worker 子进程的环境变量：继承当前环境，并显式对齐父进程 settings。

    worker 是独立进程，会自己读 app.config.settings；测试/运维在当前进程里
    替换 settings（例如 sandbox 的 publish_base_url）时，必须把值显式传给
    子进程，否则父子读到的站点与模式不一致。settings 未变时生成的 env 与
    「纯继承 os.environ」等价；空的 executable 不写键，避免用空串盖掉外部
    注入的浏览器路径。
    """
    env = dict(os.environ)
    for key, attr in _WORKER_ENV_FLAGS.items():
        env[key] = "true" if bool(getattr(settings, attr)) else "false"
    for key, attr in _WORKER_ENV_STRINGS.items():
        env[key] = str(getattr(settings, attr))
    executable = str(settings.playwright_executable or "").strip()
    if executable:
        env["PLAYWRIGHT_CHROMIUM_EXECUTABLE"] = executable
    return env

def active_worker_pids() -> dict[str, int]:
    """仍在运行的工作进程（会话 id → pid）；用于退出前确认没有残留。"""
    return {
        session_id: process.pid
        for session_id, process in _ACTIVE_WORKERS.items()
        if process.poll() is None
    }

def worker_exit_code(session_id: str) -> int | None:
    """已登记工作进程的退出码；仍在运行或未登记时返回 None。

    注意：Windows 上只要父进程还持有 Popen 句柄，进程号在可执行文件退出后
    仍然可以 OpenProcess 成功，因此「进程是否结束」要用 poll() 判断，
    「进程号是否消失」要等 shutdown_workers() 摘掉句柄后再用 proc.alive 判断。
    """
    process = _ACTIVE_WORKERS.get(session_id)
    if process is None:
        return None
    return process.poll()

def wait_workers_exit(timeout: float = 10.0, poll_interval: float = 0.2) -> list[str]:
    """有限等待已登记的工作进程退出，返回超时后仍然存活的会话 id。"""
    deadline = time.time() + max(0.0, timeout)
    while True:
        alive = {
            session_id: process
            for session_id, process in _ACTIVE_WORKERS.items()
            if process.poll() is None
        }
        if not alive:
            return []
        if time.time() >= deadline:
            return sorted(alive)
        time.sleep(poll_interval)

def last_shutdown_report() -> dict[str, Any]:
    """最近一次 shutdown_workers() 的逐步骤结果（JSON 安全副本）。"""
    return json.loads(json.dumps(_SHUTDOWN_REPORT, ensure_ascii=False))

def _last_worker_action(session_id: str) -> dict[str, Any]:
    """读取 worker 最后一条动作（业务流 + 收尾流），用于关闭超时定位错误阶段。

    correlation ID 就是发布会话 id：强制终止时把它和最后动作一起写进
    worker-shutdown.jsonl，能查到 worker 卡在哪个阶段没有关完浏览器。
    业务动作在 actions.jsonl，收尾动作在 cleanup.jsonl，按时间取更晚的一条。
    """
    latest: dict[str, Any] = {}
    for filename in ("actions.jsonl", "cleanup.jsonl"):
        path = _session_dir(session_id) / filename
        if not path.exists():
            continue
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except OSError as exc:
            latest.setdefault("error", f"{type(exc).__name__}: {exc}")
            continue
        for line in reversed(lines):
            try:
                item = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(item, dict):
                continue
            candidate = {
                "stage": item.get("stage", ""),
                "action": item.get("action", ""),
                "at": item.get("at", ""),
                "source": filename,
            }
            if not latest or str(candidate["at"]) >= str(latest.get("at", "")):
                latest = candidate
            break
    return latest

def shutdown_workers(timeout: float = 6.0) -> int:
    """优雅收尾：先下取消指令让 worker 自行关闭浏览器，再强制终止残留。

    步骤固定为「下发取消 → 有限等待自行退出 → 强制终止进程树 → 确认退出」，
    每一步都写入 data/logs/worker-shutdown.jsonl 并保留在 last_shutdown_report()
    里，清理失败不会被静默吞掉。返回被强制终止的进程数（沿用原有语义）。
    重复调用是幂等的：登记表清空后再次调用只会记录一次空收尾。
    """
    started = time.time()
    report: dict[str, Any] = {
        "at": utc_now(),
        "sessions": [],
        "cancel_sent": [],
        "cancel_failed": [],
        "exited_gracefully": [],
        "force_killed": [],
        "kill_failed": [],
        "stopped": 0,
        "elapsed_ms": 0,
    }
    live = {
        session_id: process
        for session_id, process in _ACTIVE_WORKERS.items()
        if process.poll() is None
    }
    for session_id, process in live.items():
        report["sessions"].append({"session_id": session_id, "pid": process.pid})

    # 1. 先下发取消指令：由 worker 自己按 page → context → browser 关闭浏览器
    for session_id in live:
        try:
            command_path = _session_dir(session_id) / "command.json"
            command_path.parent.mkdir(parents=True, exist_ok=True)
            command_path.write_text(
                json.dumps({"action": "cancel", "nonce": "shutdown"}), encoding="utf-8"
            )
            report["cancel_sent"].append(session_id)
        except OSError as exc:
            report["cancel_failed"].append(
                {"session_id": session_id, "error": f"{type(exc).__name__}: {exc}"}
            )

    # 2. 有限等待 worker 自行退出；超时才继续下一步
    deadline = time.time() + max(0.0, timeout)
    while time.time() < deadline and any(
        process.poll() is None for process in live.values()
    ):
        time.sleep(0.2)
    remaining = {
        session_id: process
        for session_id, process in live.items()
        if process.poll() is None
    }
    report["exited_gracefully"] = sorted(set(live) - set(remaining))

    # 3. 仍未退出才强制终止整棵进程树（worker 派生的 Chromium 一并结束）；
    #    这里记录 correlation ID（会话 id）和 worker 最后动作，便于定位关闭超时。
    for session_id, process in remaining.items():
        last_action = _last_worker_action(session_id)
        _kill_process_tree(process.pid)
        try:
            process.wait(timeout=3.0)
            report["force_killed"].append(
                {
                    "session_id": session_id,
                    "pid": process.pid,
                    "exit_code": process.returncode,
                    "last_action": last_action,
                }
            )
        except subprocess.TimeoutExpired:
            report["kill_failed"].append(
                {
                    "session_id": session_id,
                    "pid": process.pid,
                    "error": "强制终止后 3s 仍未退出",
                    "last_action": last_action,
                }
            )

    # 4. 清空登记表：已退出的进程也要把句柄摘掉，保证重复调用幂等
    for session_id in list(_ACTIVE_WORKERS):
        _ACTIVE_WORKERS.pop(session_id, None)
    report["stopped"] = len(remaining)
    report["elapsed_ms"] = int((time.time() - started) * 1000)
    _SHUTDOWN_REPORT.clear()
    _SHUTDOWN_REPORT.update(report)
    _append_cleanup_log("worker-shutdown.jsonl", report)
    return int(report["stopped"])

def _kill_process_tree(pid: int) -> None:
    """终止进程及其子进程（浏览器由 worker 派生，单独杀父进程会留下孤儿）。

    失败不静默：写入 worker-shutdown.jsonl，由 shutdown_workers() 的后续
    wait 结果判定是否真的回收成功。
    """
    if os.name == "nt":
        try:
            result = subprocess.run(
                ["taskkill", "/F", "/T", "/PID", str(pid)],
                capture_output=True,
                check=False,
            )
            if result.returncode != 0:
                # 进程可能刚好在等待期间自行退出，交由调用方 wait 判定最终状态
                _append_cleanup_log(
                    "worker-shutdown.jsonl",
                    {
                        "at": utc_now(),
                        "stage": "taskkill",
                        "pid": pid,
                        "ok": False,
                        "returncode": result.returncode,
                        "detail": result.stderr.decode("utf-8", "replace").strip()[:300],
                    },
                )
            return
        except OSError as exc:
            _append_cleanup_log(
                "worker-shutdown.jsonl",
                {
                    "at": utc_now(),
                    "stage": "taskkill",
                    "pid": pid,
                    "ok": False,
                    "error": f"{type(exc).__name__}: {exc}",
                },
            )
    try:
        os.kill(pid, 9)
    except OSError as exc:
        _append_cleanup_log(
            "worker-shutdown.jsonl",
            {
                "at": utc_now(),
                "stage": "kill",
                "pid": pid,
                "ok": False,
                "error": f"{type(exc).__name__}: {exc}",
            },
        )
