"""浏览器资源关闭、进程树回收与 cleanup 记录。"""
from __future__ import annotations

import json
import locale
import os
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any

from app import proc
from app.services.behavior import redact

from .common import _write_status_payload, log_cleanup_action, now

# 关闭超时兜底时间点（秒）：正常关闭 2-6s，超过 CLOSE_STALL_SECONDS 视为卡住并强杀驱动树；
# 再等 CLOSE_ABORT_SECONDS 仍未退出则直接结束工作进程（cleanup 失败已写盘）。
CLOSE_STALL_SECONDS = 15.0
CLOSE_ABORT_SECONDS = 20.0

_TH32CS_SNAPPROCESS = 0x00000002
_MAX_PATH = 260


def _iter_processes() -> list[tuple[int, int, str]]:
    """列举本机进程 (pid, 父 pid, 可执行文件名)；仅 Windows 实现，其它平台返回空表。

    不引入 psutil 依赖：用 Toolhelp32 快照，仅用于关闭超时兜底时找自己的子进程，
    只在 Windows 上调用（本项目发布链路本身就是 Windows）。
    """
    if os.name != "nt":
        return []
    import ctypes
    from ctypes import wintypes

    class PROCESSENTRY32W(ctypes.Structure):
        _fields_ = [
            ("dwSize", wintypes.DWORD),
            ("cntUsage", wintypes.DWORD),
            ("th32ProcessID", wintypes.DWORD),
            ("th32DefaultHeapID", ctypes.POINTER(ctypes.c_ulong)),
            ("th32ModuleID", wintypes.DWORD),
            ("cntThreads", wintypes.DWORD),
            ("th32ParentProcessID", wintypes.DWORD),
            ("pcPriClassBase", ctypes.c_long),
            ("dwFlags", wintypes.DWORD),
            ("szExeFile", wintypes.WCHAR * _MAX_PATH),
        ]

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateToolhelp32Snapshot.argtypes = [wintypes.DWORD, wintypes.DWORD]
    kernel32.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
    kernel32.Process32FirstW.argtypes = [wintypes.HANDLE, ctypes.POINTER(PROCESSENTRY32W)]
    kernel32.Process32FirstW.restype = wintypes.BOOL
    kernel32.Process32NextW.argtypes = [wintypes.HANDLE, ctypes.POINTER(PROCESSENTRY32W)]
    kernel32.Process32NextW.restype = wintypes.BOOL
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL

    snapshot = kernel32.CreateToolhelp32Snapshot(_TH32CS_SNAPPROCESS, 0)
    if snapshot == wintypes.HANDLE(-1).value or not snapshot:
        return []
    rows: list[tuple[int, int, str]] = []
    try:
        entry = PROCESSENTRY32W()
        entry.dwSize = ctypes.sizeof(PROCESSENTRY32W)
        ok = kernel32.Process32FirstW(snapshot, ctypes.byref(entry))
        while ok:
            rows.append((int(entry.th32ProcessID), int(entry.th32ParentProcessID), entry.szExeFile))
            ok = kernel32.Process32NextW(snapshot, ctypes.byref(entry))
    finally:
        kernel32.CloseHandle(snapshot)
    return rows


def _descendant_processes(root_pid: int) -> list[tuple[int, str]]:
    """root_pid 的所有后代进程 (pid, 可执行文件名)，用于只回收自己的浏览器/驱动。"""
    children: dict[int, list[tuple[int, str]]] = {}
    for pid, parent_pid, name in _iter_processes():
        children.setdefault(parent_pid, []).append((pid, name))
    result: list[tuple[int, str]] = []
    queue = list(children.get(root_pid, []))
    seen: set[int] = set()
    while queue:
        pid, name = queue.pop()
        if pid in seen:
            continue
        seen.add(pid)
        result.append((pid, name))
        queue.extend(children.get(pid, []))
    return result


def _terminate_process_tree(pid: int) -> tuple[bool, str]:
    """强制结束单个进程及其子进程（taskkill /T /F）；返回是否成功与输出摘要。"""
    if os.name != "nt":
        return False, "仅 Windows 支持 taskkill 兜底"
    creation_flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    try:
        completed = subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(pid)],
            capture_output=True,
            creationflags=creation_flags,
            timeout=10.0,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return False, f"{type(exc).__name__}: {exc}"
    # taskkill 的中文输出是系统 ANSI 编码，按本地编码解码，避免日志里出现乱码
    raw = (completed.stdout or b"") + (completed.stderr or b"")
    try:
        decoded = raw.decode(locale.getpreferredencoding(False) or "utf-8", "replace")
    except LookupError:
        decoded = raw.decode("utf-8", "replace")
    output = decoded.strip().replace("\r", " ").replace("\n", " ")[:200]
    return completed.returncode == 0, output


def _pid_exited(pid: int, token: str = "") -> bool:
    """进程是否已经退出（可传启动时间 token 排除 PID 被复用）。

    不能用 proc.alive()：Windows 上只要还有人持有进程句柄（例如 Playwright
    内部的 Popen 对象），进程退出后 OpenProcess 依然成功，会误判「还活着」。
    WaitForSingleObject 等的是「进程对象进入已终止状态」，与句柄无关；
    若 PID 已被系统复用给新进程，则用启动时间 token 判定原进程已退出。
    """
    if os.name != "nt":
        return not proc.alive(pid, token)
    import ctypes
    from ctypes import wintypes

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    kernel32.OpenProcess.restype = wintypes.HANDLE
    kernel32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    kernel32.WaitForSingleObject.restype = wintypes.DWORD
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL
    synchronize = 0x00100000
    handle = kernel32.OpenProcess(synchronize, False, pid)
    if not handle:
        return True
    try:
        if kernel32.WaitForSingleObject(handle, 0) == 0:
            return True
    finally:
        kernel32.CloseHandle(handle)
    if token:
        current = proc.start_token(pid)
        if current and current != token:
            return True  # PID 已被复用，原进程已经退出
    return False


def _wait_pids_gone(
    pids: list[int], tokens: dict[int, str], timeout: float = 3.0
) -> list[int]:
    """等待这些进程真正退出，返回超时后仍未退出的 pid 列表。"""
    deadline = time.time() + timeout
    remaining = [pid for pid in pids if not _pid_exited(pid, tokens.get(pid, ""))]
    while remaining and time.time() < deadline:
        time.sleep(0.05)
        remaining = [pid for pid in pids if not _pid_exited(pid, tokens.get(pid, ""))]
    return remaining


def _reap_processes(
    pids: list[int], timeout: float = 3.0
) -> tuple[list[int], list[dict[str, Any]]]:
    """强制结束进程树，并以「最终是否退出」判定结果。

    taskkill 的返回码不可靠：树里某个子进程可能已经自行退出（报「找不到进程」），
    而目标进程其实被杀掉了；任务结束后还可能有一个几毫秒的退出窗口。因此这里
    先尽力杀，再按启动时间 token 确认最终状态，只有确认仍在运行的才算失败。
    """
    tokens = {pid: proc.start_token(pid) for pid in pids}
    pending: list[dict[str, Any]] = []
    for pid in pids:
        ok, output = _terminate_process_tree(pid)
        if not ok and not _pid_exited(pid, tokens.get(pid, "")):
            pending.append({"pid": pid, "error": output or "taskkill 返回非 0"})
    remaining = _wait_pids_gone(pids, tokens, timeout=timeout)
    failed: list[dict[str, Any]] = [
        item for item in pending if item["pid"] in remaining
    ]
    for pid in remaining:
        if not any(item["pid"] == pid for item in failed):
            failed.append({"pid": pid, "error": "taskkill 后仍在运行"})
    failed = _dedupe_failures(failed)
    killed = [pid for pid in pids if pid not in remaining]
    return killed, failed


def _dedupe_failures(failures: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """同一 pid 只保留一条失败原因（taskkill 失败与仍存活可能是同一个进程）。"""
    seen: set[int] = set()
    result: list[dict[str, Any]] = []
    for item in failures:
        pid = item.get("pid")
        if pid in seen:
            continue
        seen.add(pid)
        result.append(item)
    return result


class _CloseWatchdog:
    """关闭超时看门狗：卡住时强制回收 Playwright 驱动进程树，保证 worker 不会无限挂住。

    背景：持久化 context 的关闭在驱动侧等价于关闭整个浏览器；Chromium 根进程
    退出后若仍有子进程占住驱动进程的 CDP/stdio 管道，驱动会一直等 "close" 事件，
    外部表现就是 context.close() 永久阻塞（Playwright 内部 30s 超时也无法解除）。
    这里在 CLOSE_STALL_SECONDS 后直接结束 Playwright 驱动进程树（taskkill /T），
    连接断开后阻塞的关闭调用立即返回；随后 _close_one 把这次关闭记为「强制回收」
    （ok=True + detail.forced），status.cleanup.stalled 标记发生过超时兜底。
    仍未退出则再等 CLOSE_ABORT_SECONDS，写清理失败并直接结束工作进程。

    correlation ID 就是会话 id：cleanup_stall_* 与 cleanup_done 都带 task_id 与
    卡住时的业务阶段，worker-shutdown.jsonl 里强制终止时也会带上最后动作。
    """

    def __init__(self, *, session_dir: Path, task_id: str, stage: str) -> None:
        self._session_dir = session_dir
        self._task_id = task_id
        self._stage = stage
        self._stop = threading.Event()
        self.stalled = False  # 是否触发过关闭超时兜底
        self.forced = False  # 是否已强杀驱动进程树；_close_one 据此判定强制回收
        self.forced_reason = ""  # 强制回收原因（当前只有 stall_timeout）
        self.forced_at = ""  # 判定强制回收的时间点（ISO8601），供审计区分正常收尾
        self._thread = threading.Thread(
            target=self._watch, name="close-watchdog", daemon=True
        )
        self._thread.start()

    def stop(self) -> None:
        """关闭结束时停表。

        正常关闭时线程立刻返回；触发过兜底时多等一会儿，确保强杀结果已经写盘，
        否则 record_cleanup 可能先于 cleanup_stall_* 落盘，审计链会缺一段。
        """
        self._stop.set()
        self._thread.join(timeout=10.0 if self.stalled else 2.0)

    def _record(
        self,
        action: str,
        *,
        ok: bool,
        elapsed_ms: int,
        detail: dict[str, Any],
    ) -> None:
        log_cleanup_action(
            self._session_dir,
            self._task_id,
            action,
            stage=self._stage,
            ok=ok,
            elapsed_ms=elapsed_ms,
            detail={"session_id": self._task_id, "stage": self._stage, **detail},
        )

    def _watch(self) -> None:
        started = time.time()
        if self._stop.wait(CLOSE_STALL_SECONDS):
            return
        self.stalled = True
        self.forced = True
        self.forced_reason = "stall_timeout"
        self.forced_at = now()
        # 先落盘「已判定超时」，再去找进程：即使后面强杀/写盘出问题，审计链也不缺这一段
        self._record(
            "cleanup_stall_start",
            ok=True,
            elapsed_ms=int((time.time() - started) * 1000),
            detail={
                "timeout_s": CLOSE_STALL_SECONDS,
                "forced_reason": self.forced_reason,
                "forced_at": self.forced_at,
            },
        )
        try:
            self._reap_and_maybe_abort(started)
        except Exception as exc:  # noqa: BLE001 - 看门狗异常必须落盘，不允许静默
            error = f"{type(exc).__name__}: {exc}"
            self._record(
                "cleanup_watchdog_error",
                ok=False,
                elapsed_ms=int((time.time() - started) * 1000),
                detail={"error": error},
            )
            print(f"[cleanup] 关闭看门狗异常：{error}", file=sys.stderr)

    def _reap_and_maybe_abort(self, started: float) -> None:
        driver_pids = [
            pid
            for pid, name in _descendant_processes(os.getpid())
            if name.lower() in ("node.exe", "node")
        ]
        killed, failed = _reap_processes(driver_pids)
        self._record(
            "cleanup_stall_reap",
            ok=not failed,
            elapsed_ms=int((time.time() - started) * 1000),
            detail={
                "timeout_s": CLOSE_STALL_SECONDS,
                "targets": driver_pids,
                "killed": killed,
                "failed": failed,
            },
        )
        if self._stop.wait(CLOSE_ABORT_SECONDS):
            return
        self._record(
            "cleanup_stall_abort",
            ok=False,
            elapsed_ms=int((time.time() - started) * 1000),
            detail={
                "timeout_s": CLOSE_STALL_SECONDS + CLOSE_ABORT_SECONDS,
                "error": "浏览器关闭超时，已强制结束工作进程",
            },
        )
        record_cleanup(
            self._session_dir,
            self._task_id,
            [
                {
                    "resource": "worker",
                    "stage": self._stage,
                    "error": "浏览器关闭超时，工作进程已强制退出",
                }
            ],
            stalled=True,
            forced_reason=self.forced_reason,
            forced_at=self.forced_at,
        )
        # 收尾已不可达：直接退出，避免父进程一直等一个卡死的 worker
        os._exit(0)


def _close_one(
    name: str,
    closer,
    *,
    session_dir: Path,
    task_id: str,
    stage: str,
    watchdog: "_CloseWatchdog | None" = None,
) -> dict[str, Any] | None:
    """关闭单个资源并记录结果；真失败返回描述，不抛异常。

    看门狗触发过强制回收（watchdog.forced）时，关闭调用多半会因为驱动连接
    已断开而报错；这种情况资源已被强杀回收，按「强制回收成功」记录（ok=True +
    detail.forced），是否降级由 status.cleanup.stalled 与 cleanup_stall_* 审计，
    只有看门狗没触发时的异常才算真正的关闭失败。
    """
    started = time.time()
    try:
        closer()
    except Exception as exc:  # broad-except: 边界层，关闭子进程属清理边界，异常路径已由 log_cleanup_action 记账
        # 看门狗可能是在 closer() 阻塞期间才触发的，必须在异常发生后再判定
        forced = bool(watchdog is not None and watchdog.forced)
        error = redact(str(exc))[:300]
        log_cleanup_action(
            session_dir,
            task_id,
            f"close_{name}",
            target=name,
            ok=forced,
            elapsed_ms=int((time.time() - started) * 1000),
            detail={
                "stage": stage,
                "error": error,
                "forced": forced,
                "forced_reason": (watchdog.forced_reason or "stall_timeout")
                if forced
                else "",
                "forced_at": (watchdog.forced_at or now()) if forced else "",
            },
        )
        if forced:
            return None
        return {"resource": name, "stage": stage, "error": error}
    forced = bool(watchdog is not None and watchdog.forced)
    log_cleanup_action(
        session_dir,
        task_id,
        f"close_{name}",
        target=name,
        elapsed_ms=int((time.time() - started) * 1000),
        detail=(
            {
                "stage": stage,
                "forced": True,
                "forced_reason": watchdog.forced_reason or "stall_timeout",
                "forced_at": watchdog.forced_at,
            }
            if forced
            else None
        ),
    )
    return None


def close_browser_resources(
    page: Any,
    context: Any,
    browser: Any,
    *,
    session_dir: Path,
    task_id: str,
    stage: str,
    watchdog: "_CloseWatchdog | None" = None,
) -> list[dict[str, Any]]:
    """按 page → context → browser 顺序关闭浏览器侧资源，返回失败清单。

    顺序不能颠倒：context 关闭会带走页面，browser 又由持久化 context 创建，
    必须在 context 之后关闭。只关闭确实创建过的对象；每步都写 cleanup.jsonl，
    失败项由调用方写入 status.json，绝不静默吞掉。
    """
    steps: list[tuple[str, Any]] = [
        ("page", (lambda: page.close()) if page is not None else None),
        ("context", (lambda: context.close()) if context is not None else None),
        ("browser", (lambda: browser.close()) if browser is not None else None),
    ]
    failures: list[dict[str, Any]] = []
    for name, closer in steps:
        if closer is None:
            log_cleanup_action(
                session_dir,
                task_id,
                f"close_{name}",
                target=name,
                detail={"created": False},
            )
            continue
        failure = _close_one(
            name,
            closer,
            session_dir=session_dir,
            task_id=task_id,
            stage=stage,
            watchdog=watchdog,
        )
        if failure is not None:
            failures.append(failure)
    return failures


def close_playwright_connection(
    playwright: Any,
    *,
    session_dir: Path,
    task_id: str,
    stage: str,
    watchdog: "_CloseWatchdog | None" = None,
) -> list[dict[str, Any]]:
    """关闭 sync_playwright() 连接（含其驱动子进程），失败时写动作日志。"""
    if playwright is None:
        log_cleanup_action(
            session_dir,
            task_id,
            "close_playwright",
            target="playwright",
            detail={"created": False},
        )
        return []
    # playwright.stop() 绑定 PlaywrightContextManager.__exit__：关闭传输并释放事件循环
    failure = _close_one(
        "playwright",
        playwright.stop,
        session_dir=session_dir,
        task_id=task_id,
        stage=stage,
        watchdog=watchdog,
    )
    return [failure] if failure is not None else []


def record_cleanup(
    session_dir: Path,
    task_id: str,
    failures: list[dict[str, Any]],
    *,
    stalled: bool = False,
    forced_reason: str = "",
    forced_at: str = "",
) -> None:
    """把资源关闭结果写入 status.json 的 cleanup 字段并补一条汇总动作。

    只追加字段、不覆盖业务状态：会话可能已经 published/failed/cancelled，
    清理失败（cleanup_error）不得把成功的发布会话改成失败，但必须可查询
    （status.cleanup + cleanup.jsonl + worker stderr）。stalled 表示关闭卡住后
    由看门狗强制回收过，供审计区分「干净关闭」与「超时兜底」；强制回收时
    额外写 forced/forced_reason/forced_at，让 UI 与日志能定位是谁在何时强杀的。
    """
    status_path = session_dir / "status.json"
    forced = bool(stalled)
    payload: dict[str, Any] = {
        "ok": not failures,
        "failures": failures,
        "stalled": forced,
        "at": now(),
    }
    if forced:
        payload["forced"] = True
        payload["forced_reason"] = forced_reason or "stall_timeout"
        payload["forced_at"] = forced_at or now()
    current: dict[str, Any] = {}
    try:
        if status_path.exists():
            loaded = json.loads(status_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                current = loaded
    except (OSError, json.JSONDecodeError) as exc:
        print(f"[cleanup] 读取 {status_path} 失败，只写 cleanup 字段：{exc}", file=sys.stderr)
    current["cleanup"] = payload
    try:
        _write_status_payload(session_dir, current)
    except OSError as exc:
        print(f"[cleanup] 写入 {status_path} 失败：{exc}", file=sys.stderr)
    log_cleanup_action(
        session_dir,
        task_id,
        "cleanup_done",
        ok=not failures,
        detail={
            "failures": failures,
            "stalled": forced,
            "forced": forced,
            "forced_reason": payload.get("forced_reason", "") if forced else "",
            "forced_at": payload.get("forced_at", "") if forced else "",
        },
    )
    if failures:
        # 关闭失败同时写进 worker 的 stderr 日志，文件写入失败时也能查到
        print(f"[cleanup] 资源关闭失败：{failures}", file=sys.stderr)
