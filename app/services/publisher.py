from __future__ import annotations

import asyncio
import importlib.util
import json
import os
import subprocess
import sys
import time
import uuid
from pathlib import Path
from typing import Any

from app import proc
from app.config import settings
from app.db import connect, json_dump, json_load, row_dict, utc_now
from app.services.agent import get_job
from app.services import content_gate
from app.services.content_gate import ACTIVE_SESSION_STATUSES

# --- Playwright 连接与工作进程的所有权（V2-0-05） -------------------------
# 谁创建谁关闭，跨进程不共享所有权：
#   1. sync_playwright() 连接（含驱动子进程）：只归创建它的进程所有。
#      - 服务/测试/冒烟脚本进程：连接由各自的 with 或 start-stop 关闭；
#        本模块的 install_playwright_exit_drain() 只补「退出前先排空协议任务」，
#        防止 Playwright 在连接上还没有一次 sync 调用就关闭时留下 pending 任务。
#      - 发布工作进程：app.publish_worker.main() 创建，由该进程的 finally 关闭，
#        顺序固定 page → context → browser → playwright。
#   2. browser / context / page：只在发布工作进程或 ui_smoke 进程内创建，
#      由创建方按上面的顺序关闭，不跨进程传递。
#   3. 工作进程 subprocess：prepare_publish() 创建并登记到 _ACTIVE_WORKERS，
#      shutdown_workers() 统一回收（先取消 → 有限等待 → 才强制终止进程树）。
# 关闭失败一律落盘可查询：会话内 cleanup.jsonl 与 status.json 的 cleanup 字段，
# 以及 data/logs/ 下的 playwright-cleanup.jsonl 与 worker-shutdown.jsonl。
# 收尾动作不进 actions.jsonl：那份文件是业务动作流（final_stage 口径见 behavior），
# 清理混进去会把 summary.final_stage 变成 cleanup，破坏既有契约。


def _session_dir(session_id: str) -> Path:
    return settings.publish_sessions_dir / session_id


def _append_cleanup_log(filename: str, payload: dict[str, Any]) -> None:
    """清理过程逐条落盘；写不进去必须可见（stderr），不允许静默丢弃。"""
    path = settings.data_dir / "logs" / filename
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(payload, ensure_ascii=False) + "\n")
    except OSError as exc:
        print(f"[cleanup] 写入 {path} 失败：{exc}", file=sys.stderr)


_DRAIN_PATCHED = False


def install_playwright_exit_drain() -> bool:
    """给 Playwright sync 连接退出补上「先排空协议任务」一步。

    事实：playwright 1.62 的 PlaywrightContextManager.__exit__ 在
    connection.stop_sync() 之后直接关闭事件循环。若连接建立后还没有发生过
    任何 sync 调用（典型例子：tests/mock_publish/server.find_chromium() 只读
    `p.chromium.executable_path`），Connection.run 创建的 init 任务仍是
    pending，cleanup() 取消它后事件循环立刻关闭，解释器退出时 asyncio 会打印
    `Task was destroyed but it is pending!`，并伴随
    `Future exception was never retrieved: TargetClosedError`。

    这里在真正 stop 之前先做一次空 sync 调用，让协议任务跑完再关闭连接。
    补丁是幂等的；Playwright 不可用或内部结构变化时返回 False 并写清理日志，
    由调用方决定是否继续（不影响主流程）。
    """
    global _DRAIN_PATCHED
    if _DRAIN_PATCHED:
        return True
    try:
        from playwright.sync_api._context_manager import PlaywrightContextManager
    except Exception as exc:  # noqa: BLE001 - 没装 Playwright 属于可预期情况
        _append_cleanup_log(
            "playwright-cleanup.jsonl",
            {"at": utc_now(), "stage": "install", "ok": False, "error": f"{type(exc).__name__}: {exc}"},
        )
        return False

    original_exit = PlaywrightContextManager.__exit__
    if getattr(original_exit, "__jichuang_drain__", False):
        _DRAIN_PATCHED = True
        return True

    def patched_exit(self: Any, *args: Any) -> None:
        playwright = getattr(self, "_playwright", None)
        if playwright is not None and not getattr(self, "_exit_was_called", False):
            try:
                # 空 sync 调用只为了让 Connection 的 init 任务跑完再关连接
                playwright._sync(asyncio.sleep(0))
            except Exception as exc:  # noqa: BLE001 - 排空失败不阻断关闭，但要留痕
                _append_cleanup_log(
                    "playwright-cleanup.jsonl",
                    {
                        "at": utc_now(),
                        "stage": "drain",
                        "ok": False,
                        "error": f"{type(exc).__name__}: {exc}",
                    },
                )
        original_exit(self, *args)

    patched_exit.__jichuang_drain__ = True  # type: ignore[attr-defined]
    PlaywrightContextManager.__exit__ = patched_exit  # type: ignore[method-assign]
    _DRAIN_PATCHED = True
    return True


def _atomic_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(path)


def publisher_health() -> dict[str, Any]:
    cookie = settings.xhs_cookies
    cookie_names = {
        part.split("=", 1)[0].strip()
        for part in cookie.split(";")
        if "=" in part
    }
    return {
        "playwright_installed": importlib.util.find_spec("playwright") is not None,
        "cookie_configured": bool(cookie),
        "creator_cookie_ready": {
            "web_session",
            "access-token-creator.xiaohongshu.com",
        }.issubset(cookie_names),
        "publish_enabled": settings.enable_xhs_publish,
        "headless": settings.playwright_headless,
        "channel": settings.playwright_channel,
        "executable_override": bool(settings.playwright_executable),
        "sandbox": settings.sandbox_publish,
        "base_url": settings.publish_base_url,
        "safety": "自动填充后停在最终确认；发布指令一次性消费；结果未知时不重试",
    }


def list_assets(content_job_id: int) -> list[dict[str, Any]]:
    """发布使用的图片清单：只取用户选中的素材，并按封面/顺序返回。"""
    from app.services.asset_sets import package_assets

    try:
        return package_assets(content_job_id)
    except Exception:  # noqa: BLE001 - 旧数据库尚未迁移时回退文件目录
        asset_dir = settings.assets_dir / str(content_job_id)
        if not asset_dir.exists():
            return []
        return [
            {
                "name": path.name,
                "path": str(path.resolve()),
                "size": path.stat().st_size,
                "url": f"/api/jobs/{content_job_id}/assets/{path.name}",
            }
            for path in sorted(asset_dir.iterdir())
            if path.is_file()
        ]


def prepare_publish(
    content_job_id: int,
    *,
    account_id: str = "",
    mode: str = "live",
    publish_form: str = "image_text",
    allow_unbound: bool = False,
    account_key: str = "",
) -> dict[str, Any]:
    from app.services.content_gate import evaluate, record_gate_result

    health = publisher_health()
    if not health["playwright_installed"]:
        raise RuntimeError("Playwright 尚未安装")
    if mode == "live" and not health["publish_enabled"]:
        raise RuntimeError("发布功能尚未在本机配置中启用")
    if (
        not health["sandbox"]
        and not health["creator_cookie_ready"]
        and not allow_unbound
    ):
        raise RuntimeError("小红书 Creator Cookie 不完整或已失效")

    gate = evaluate(
        content_job_id,
        account_id=account_id,
        preview=(mode == "dry_run" or (mode == "live" and allow_unbound)),
        publish_form=publish_form,
        allow_unbound=allow_unbound,
    )
    record_gate_result(gate)
    if not gate["can_publish"]:
        reasons = "；".join(item["detail"] for item in gate["blocking"])
        raise ValueError(f"发布前检查未通过：{reasons}")

    job = get_job(content_job_id)
    assets = list_assets(content_job_id)
    with connect() as conn:
        placeholders = ",".join("?" for _ in ACTIVE_SESSION_STATUSES)
        active = conn.execute(
            f"""
            SELECT id FROM publish_sessions
            WHERE status IN ({placeholders})
            ORDER BY created_at DESC LIMIT 1
            """,
            ACTIVE_SESSION_STATUSES,
        ).fetchone()
        if active:
            raise RuntimeError(f"已有发布会话正在运行：{active['id']}")
    session_id = uuid.uuid4().hex
    session_dir = _session_dir(session_id)
    session_dir.mkdir(parents=True, exist_ok=False)
    payload = {
        "session_id": session_id,
        "task_id": session_id,
        "content_job_id": content_job_id,
        "account_id": account_id,
        # 5.5.8：按账号隔离浏览器 Profile
        "profile_dir": str(settings.account_browser_profile(account_id)),
        "title": job["selected_title"].strip(),
        "body": job["body"].strip(),
        # 上传给平台的只放图片素材：视频发布当前未实现，闸门会直接拦下
        "images": [
            item["path"]
            for item in assets
            if str(item["path"]).lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
        ],
        # text_image=平台文字配图（默认）；image_text=上传上表的 images 自有素材
        "publish_mode": gate.get("publish_mode") or "text_image",
        # image_text=图片+标题正文；image_only=纯图，worker 跳过标题正文
        "publish_form": publish_form,
        "tags": list(job.get("tags") or []),
        # dry_run 只填表截图；live 才等待人工确认后提交，必须提前交给 worker
        "mode": mode,
        "allow_unbound": bool(allow_unbound),
        "account_key": str(account_key or ""),
        "content_hash": gate["content_hash"],
        "sandbox": health["sandbox"],
        # 服务进程退出后 worker 自行取消，避免 Chromium 与 Profile 被长期占用。
        # token 用于区分 PID 复用后的无关进程，不能只比较 PID。
        "parent_pid": os.getpid(),
        "parent_token": proc.start_token(os.getpid()),
    }
    _atomic_json(session_dir / "payload.json", payload)
    experiment = gate.get("experiment") or {}
    now = utc_now()
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO publish_sessions
            (id, content_job_id, status, image_paths, message, created_at, updated_at,
             content_hash, version_id, experiment_id, asset_manifest_json, publish_form)
            VALUES (?, ?, 'starting', ?, '正在启动专用发布浏览器', ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                session_id,
                content_job_id,
                json_dump([item["path"] for item in assets]),
                now,
                now,
                gate["content_hash"],
                gate.get("version_id"),
                experiment.get("id"),
                json_dump(gate["assets"]["manifest"]),
                publish_form,
            ),
        )
    log_dir = settings.data_dir / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    stdout = (log_dir / f"publish-{session_id}.out.log").open("a", encoding="utf-8")
    stderr = (log_dir / f"publish-{session_id}.err.log").open("a", encoding="utf-8")
    creation_flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    process = subprocess.Popen(
        [sys.executable, "-m", "app.publish_worker", session_id],
        cwd=settings.root,
        stdout=stdout,
        stderr=stderr,
        creationflags=creation_flags,
        close_fds=True,
    )
    _ACTIVE_WORKERS[session_id] = process
    return get_publish_session(session_id)


# 服务进程持有的 worker 句柄：服务退出或测试收尾时用它统一回收，避免孤儿浏览器
_ACTIVE_WORKERS: dict[str, subprocess.Popen] = {}

# 最近一次 shutdown_workers() 的逐步骤结果；服务退出与测试可以用它断言回收是否干净
_SHUTDOWN_REPORT: dict[str, Any] = {}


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


def _sync_worker_status(session_id: str) -> None:
    session_dir = _session_dir(session_id)
    status_path = session_dir / "status.json"
    # 5.5.1：工作进程写的动作日志增量入账（内部已脱敏）
    try:
        from app.services.behavior import import_action_file

        import_action_file(session_id, "publish", session_dir / "actions.jsonl")
    except Exception:
        pass
    if not status_path.exists():
        return
    try:
        status = json.loads(status_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return
    with connect() as conn:
        current = conn.execute(
            "SELECT status FROM publish_sessions WHERE id = ?", (session_id,)
        ).fetchone()
        if current and current["status"] in content_gate.FINISHED_SESSION_STATUSES:
            return
        conn.execute(
            """
            UPDATE publish_sessions
            SET status = ?, message = ?, platform_url = ?, error_stage = ?,
                updated_at = ?,
                screenshot_path = COALESCE(NULLIF(?, ''), screenshot_path),
                failure_code = COALESCE(NULLIF(?, ''), failure_code),
                worker_version = COALESCE(NULLIF(?, ''), worker_version),
                creator_name = COALESCE(NULLIF(?, ''), creator_name),
                creator_avatar = COALESCE(NULLIF(?, ''), creator_avatar),
                publish_form = COALESCE(NULLIF(?, ''), publish_form)
            WHERE id = ?
            """,
            (
                status.get("status", "unknown"),
                status.get("message", ""),
                status.get("platform_url", ""),
                status.get("error_stage", ""),
                status.get("updated_at", utc_now()),
                status.get("screenshot_path", ""),
                status.get("failure_code", ""),
                status.get("worker_version", ""),
                status.get("creator_name", ""),
                status.get("creator_avatar", ""),
                status.get("publish_form", ""),
                session_id,
            ),
        )


def get_publish_session(session_id: str) -> dict[str, Any]:
    _sync_worker_status(session_id)
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM publish_sessions WHERE id = ?", (session_id,)
        ).fetchone()
    if not row:
        raise ValueError("发布会话不存在")
    item = row_dict(row)
    item["image_paths"] = [
        Path(path).name for path in json_load(item["image_paths"], [])
    ]
    item["can_confirm"] = item["status"] == "ready_for_confirmation"
    item["needs_review"] = item["status"] in {
        "result_unknown",
        *content_gate.PAUSED_SESSION_STATUSES,
    }
    item["terminal"] = item["status"] in content_gate.FINISHED_SESSION_STATUSES
    item["asset_manifest"] = json_load(item.get("asset_manifest_json"), [])
    return item


def list_publish_sessions(limit: int = 20, status: str = "") -> list[dict[str, Any]]:
    sql = "SELECT id FROM publish_sessions"
    params: list[Any] = []
    if status:
        sql += " WHERE status = ?"
        params.append(status)
    sql += " ORDER BY created_at DESC LIMIT ?"
    params.append(max(1, limit))
    with connect() as conn:
        ids = [row["id"] for row in conn.execute(sql, tuple(params)).fetchall()]
    return [get_publish_session(session_id) for session_id in ids]


def confirm_publish(session_id: str) -> dict[str, Any]:
    session = get_publish_session(session_id)
    if session["status"] != "ready_for_confirmation":
        raise ValueError("当前会话尚未到达可确认发布状态")
    command_path = _session_dir(session_id) / "command.json"
    if command_path.exists():
        raise ValueError("发布指令已经提交，不能重复确认")
    _atomic_json(
        command_path,
        {"action": "publish", "issued_at": utc_now(), "nonce": uuid.uuid4().hex},
    )
    with connect() as conn:
        conn.execute(
            """
            UPDATE publish_sessions SET status = 'publishing',
            message = '已确认，正在提交发布', updated_at = ? WHERE id = ?
            """,
            (utc_now(), session_id),
        )
    return get_publish_session(session_id)


def cancel_publish(session_id: str) -> dict[str, Any]:
    session = get_publish_session(session_id)
    if session["terminal"]:
        return session
    command_path = _session_dir(session_id) / "command.json"
    if not command_path.exists():
        process = _ACTIVE_WORKERS.get(session_id)
        worker_alive = process is not None and process.poll() is None
        # 演练会话填完表就退出 worker，没有进程消费 command.json；直接落库取消
        if session.get("mode") == "dry_run" and not worker_alive:
            with connect() as conn:
                conn.execute(
                    """
                    UPDATE publish_sessions SET status = 'cancelled',
                    message = '演练已结束', updated_at = ? WHERE id = ?
                    """,
                    (utc_now(), session_id),
                )
            return get_publish_session(session_id)
        _atomic_json(
            command_path,
            {"action": "cancel", "issued_at": utc_now(), "nonce": uuid.uuid4().hex},
        )
    return get_publish_session(session_id)
