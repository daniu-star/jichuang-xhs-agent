"""发布Worker：使用小红书"文字配图"功能自动生成图片并发布笔记。

流程：登录小红书 → 点击"发布" → 点击"上传图文" → 点击"文字配图" →
     输入文字 → 点击"生成图片" → (超出则"再写一张") → 点击"发布笔记"

资源所有权（V2-0-05）：本模块运行在 `python -m app.publish_worker <session_id>`
子进程里，浏览器资源只在进程内创建，也必须在进程内确定性关闭：
- sync_playwright() 连接（含其驱动子进程）：main() 创建，finally 最后关闭；
- browser（launch_persistent_context 背后的浏览器）：context.browser 取得，
  由 close_browser_resources() 在 context 之后关闭；
- context（持久化上下文，独占账号 Profile 目录）：launch_persistent_context()
  创建，由 close_browser_resources() 关闭；
- page：context.pages[0] 或 context.new_page() 创建，先于 context 关闭；
- 子进程本身：由 app.services.publisher.prepare_publish() 创建，worker 不回收
  自己；父进程消失时通过 ParentGone 自行收尾，服务侧由
  publisher.shutdown_workers() 先取消再强制终止。
关闭顺序固定 page → context → browser → playwright；成功、失败、取消、
ParentGone、异常、超时六种退出路径都走同一个 finally，每个资源的关闭结果都写入
cleanup.jsonl（收尾动作流，不污染业务动作流），失败还会写进 status.json 的
cleanup 字段，不允许静默吞异常。浏览器关闭超时由 _CloseWatchdog 逐级兜底回收。
"""
from __future__ import annotations

import json
import locale
import os
import random
import re
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app import proc
from app.config import settings
from app.services.behavior import (
    BehaviorProfile,
    behavior_profile,
    circuit_decision,
    redact,
)

_PROFILE: BehaviorProfile | None = None

# 版本号随发布流程重大变更递增，便于排查旧会话与 selector 漂移
WORKER_VERSION = "publish-worker-v3"


def _redact_detail(detail: dict[str, Any]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in detail.items():
        result[str(key)] = redact(value) if isinstance(value, str) else value
    return result


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _write_status_payload(session_dir: Path, payload: dict[str, Any]) -> None:
    """原子写 status.json；Windows 上目标文件被占用时短暂退避重试。"""
    temp = session_dir / "status.tmp"
    target = session_dir / "status.json"
    temp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    # Windows 上目标文件正被服务进程或前端读取时 os.replace 会抛 WinError 5；
    # 短暂退避重试即可，连续失败则退化为直接写入（读取方容忍解析失败并会重试）。
    for attempt in range(6):
        try:
            temp.replace(target)
            return
        except PermissionError:
            time.sleep(0.05 * (attempt + 1))
    target.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")


def write_status(
    session_dir: Path,
    status: str,
    message: str,
    platform_url: str = "",
    error_stage: str = "",
    *,
    screenshot_path: str = "",
    failure_code: str = "",
    extra: dict[str, Any] | None = None,
) -> None:
    payload = {
        "status": status,
        "message": message,
        "platform_url": platform_url,
        "error_stage": error_stage,
        "updated_at": now(),
        "worker_version": WORKER_VERSION,
    }
    if screenshot_path:
        payload["screenshot_path"] = screenshot_path
    if failure_code:
        payload["failure_code"] = failure_code
    if extra:
        payload.update({key: value for key, value in extra.items() if value is not None})
    _write_status_payload(session_dir, payload)


def cookie_items(raw: str) -> list[dict[str, Any]]:
    result = []
    for part in raw.split(";"):
        if "=" not in part:
            continue
        name, value = part.strip().split("=", 1)
        if not name:
            continue
        result.append(
            {
                "name": name,
                "value": value,
                "domain": ".xiaohongshu.com",
                "path": "/",
                "secure": True,
                "sameSite": "Lax",
            }
        )
    return result


def _pause(page, ms: int) -> None:
    """按行为策略缩放等待；沙盒演练压缩上限，正式站点保持原节奏。"""
    profile = _PROFILE or BehaviorProfile()
    wait = int(ms * profile.scale)
    if settings.sandbox_publish:
        wait = min(wait, 250)
    else:
        # 真实模式加入非负抖动，避免每次等待完全一致
        wait += random.randint(0, 350)
    page.wait_for_timeout(max(1, wait))


# 5.2.D：页面出现这些文字时立即停止，不再执行后续动作
ANOMALY_TEXTS: dict[str, tuple[str, ...]] = {
    "captcha": ("请完成验证", "安全验证", "验证码", "拖动滑块", "人机验证", "完成验证后继续"),
    "account_abnormal": ("账号异常", "操作过于频繁", "访问频繁", "当前环境异常", "请求异常"),
    "login_expired": ("扫码登录", "手机号登录", "登录后查看"),
}


def page_text(page) -> str:
    try:
        return page.evaluate("() => (document.body && document.body.innerText || '').slice(0, 4000)")
    except Exception:
        return ""


def detect_anomaly(page) -> str:
    """返回熔断信号名；空字符串表示页面正常。"""
    try:
        if page.is_closed():
            return "browser_crashed"
        url = (page.url or "").lower()
    except Exception:
        return "browser_crashed"
    if "login" in url:
        return "login_expired"
    text = page_text(page)
    for signal in ("captcha", "account_abnormal", "login_expired"):
        if any(token in text for token in ANOMALY_TEXTS[signal]):
            return signal
    return ""


def log_action(
    session_dir: Path,
    task_id: str,
    stage: str,
    action: str,
    *,
    target: str = "",
    ok: bool = True,
    elapsed_ms: int | None = None,
    detail: dict[str, Any] | None = None,
) -> None:
    """动作日志落盘；写入前统一脱敏，Cookie 与令牌不会进入日志。"""
    entry = {
        "task_id": task_id,
        "stage": stage,
        "action": action,
        "target": redact(target)[:300],
        "ok": bool(ok),
        "elapsed_ms": elapsed_ms,
        "detail": _redact_detail(detail or {}),
        "at": now(),
    }
    try:
        with (session_dir / "actions.jsonl").open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception:
        pass


def log_cleanup_action(
    session_dir: Path,
    task_id: str,
    action: str,
    *,
    stage: str = "cleanup",
    target: str = "",
    ok: bool = True,
    elapsed_ms: int | None = None,
    detail: dict[str, Any] | None = None,
) -> None:
    """关闭动作写 cleanup.jsonl，与业务动作流 actions.jsonl 分开。

    actions.jsonl 会由 behavior.import_action_file() 增量导入数据库，并用最后
    一条的 stage 作为任务 summary.final_stage（既有口径是「业务最后阶段」）。
    清理属于收尾动作，混进去会把 final_stage 变成 cleanup、破坏既有契约，所以
    单独落盘；记录仍带 task_id/stage/ok，可审计、可 grep。写盘失败打到 stderr，
    不静默吞掉（清理日志本身就是失败排查入口）。
    """
    entry = {
        "task_id": task_id,
        "stage": stage,
        "action": action,
        "target": redact(target)[:300],
        "ok": bool(ok),
        "elapsed_ms": elapsed_ms,
        "detail": _redact_detail(detail or {}),
        "at": now(),
    }
    try:
        with (session_dir / "cleanup.jsonl").open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception as exc:
        print(f"[cleanup] 写入 cleanup.jsonl 失败：{type(exc).__name__}: {exc}", file=sys.stderr)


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
        # 先落盘「已判定超时」，再去找进程：即使后面强杀/写盘出问题，审计链也不缺这一段
        self._record(
            "cleanup_stall_start",
            ok=True,
            elapsed_ms=int((time.time() - started) * 1000),
            detail={"timeout_s": CLOSE_STALL_SECONDS},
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
    except Exception as exc:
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
            detail={"stage": stage, "error": error, "forced": forced},
        )
        if forced:
            return None
        return {"resource": name, "stage": stage, "error": error}
    log_cleanup_action(
        session_dir,
        task_id,
        f"close_{name}",
        target=name,
        elapsed_ms=int((time.time() - started) * 1000),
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
) -> None:
    """把资源关闭结果写入 status.json 的 cleanup 字段并补一条汇总动作。

    只追加字段、不覆盖业务状态：会话可能已经 published/failed/cancelled，
    清理失败（cleanup_error）不得把成功的发布会话改成失败，但必须可查询
    （status.cleanup + cleanup.jsonl + worker stderr）。stalled 表示关闭卡住后
    由看门狗强制回收过，供审计区分「干净关闭」与「超时兜底」。
    """
    status_path = session_dir / "status.json"
    payload: dict[str, Any] = {
        "ok": not failures,
        "failures": failures,
        "stalled": bool(stalled),
        "at": now(),
    }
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
        detail={"failures": failures, "stalled": bool(stalled)},
    )
    if failures:
        # 关闭失败同时写进 worker 的 stderr 日志，文件写入失败时也能查到
        print(f"[cleanup] 资源关闭失败：{failures}", file=sys.stderr)


def first_visible(locators):
    """从多个定位器中找到第一个可见的元素"""
    for locator in locators:
        try:
            if locator.count() and locator.first.is_visible():
                return locator.first
        except Exception:
            continue
    return None


def _parent_alive(pid: int, token: str = "") -> bool:
    """服务进程是否还活着（同时校验进程创建时间，避免 PID 复用误判）。"""
    if pid <= 0:
        return True
    return proc.alive(pid, token)


class ParentGone(RuntimeError):
    """服务进程已退出：worker 必须立刻收尾，不能继续占用浏览器与账号 Profile。"""


def wait_visible(locators, timeout_ms: int | None = None):
    """5.2.B：先等目标区域出现再动作，避免未加载就连续点击。

    超时上限固定，不会无限等待。
    """
    limit = timeout_ms if timeout_ms is not None else (
        # 沙盒跑在本机模拟页面，机器繁忙时渲染会变慢；给足预算但仍然有限
        6000 if settings.sandbox_publish else 10000
    )
    deadline = time.time() + limit / 1000
    while True:
        found = first_visible(locators)
        if found is not None:
            return found
        if time.time() >= deadline:
            return None
        time.sleep(0.1)


def click_publish_button(page) -> bool:
    """步骤1：点击首页上的"发布"按钮"""
    candidates = [
        # 导航栏中的发布按钮
        page.locator('a:has-text("发布")'),
        page.get_by_text("发布", exact=True),
        page.locator('[class*="publish"]'),
        page.locator('[class*="create"]'),
        # 浮动发布按钮
        page.locator('.publish-btn'),
        page.locator('.create-btn'),
    ]
    btn = wait_visible(candidates)
    if btn:
        btn.click()
        _pause(page, 1500)
        return True
    return False


def click_upload_image_text(page) -> bool:
    """步骤2：点击顶部工具栏的"上传图文"选项卡"""
    candidates = [
        page.get_by_text("上传图文", exact=True),
        page.locator('text="上传图文"'),
        page.locator('[class*="upload"] >> text="图文"'),
        # tab形式的上传图文
        page.get_by_role("tab", name="上传图文"),
        page.get_by_role("tab", name="发布图文"),
        page.locator('[class*="tab"] >> text="图文"'),
    ]
    tab = wait_visible(candidates)
    if tab:
        tab.click()
        _pause(page, 1200)
        return True
    return False


def upload_images(page, images: list[str]) -> tuple[bool, int]:
    """上传自有图片素材（image_text 发布形态）。

    返回 (是否成功, 实际提交数量)。找不到文件选择框时返回失败，由调用方转人工，
    不会退化成「静默只发文字」——那会与人工确认的内容不一致。
    """
    files = [path for path in images if path and Path(path).exists()]
    if not files:
        return False, 0
    candidates = [
        page.locator('input[type="file"][accept*="image"]'),
        page.locator('input[type="file"]'),
    ]
    target = None
    for candidate in candidates:
        try:
            if candidate.count() > 0:
                target = candidate.first
                break
        except Exception:
            continue
    if target is None:
        return False, 0
    try:
        target.set_input_files(files)
    except Exception:
        return False, 0
    # 等待缩略图或数量提示出现，最多 10 秒；超时不视为成功
    deadline = time.time() + (4 if settings.sandbox_publish else 10)
    while time.time() < deadline:
        try:
            previews = page.locator('img[src^="blob:"], [class*="preview"] img, [class*="upload"] img')
            if previews.count() >= min(len(files), 3):
                return True, len(files)
        except Exception:
            pass
        time.sleep(0.2)
    return False, len(files)


def click_text_with_image(page) -> bool:
    """步骤3：点击页面中心的"文字配图"选项"""
    candidates = [
        page.get_by_text("文字配图", exact=True),
        page.locator('text="文字配图"'),
        page.locator('[class*="text-image"]'),
        page.locator('[class*="textImage"]'),
        # 可能是卡片形式
        page.locator('.creator-card >> text="文字配图"'),
        # 可能是选项卡
        page.get_by_role("tab", name="文字配图"),
        page.locator('[class*="tab"] >> text="文字配图"'),
    ]
    btn = wait_visible(candidates)
    if btn:
        btn.click()
        _pause(page, 1500)
        return True
    return False


def type_text_content(page, text: str) -> bool:
    """步骤4：在中间位置输入文字内容"""
    candidates = [
        # contenteditable div（最常见）
        page.locator('[contenteditable="true"]').first,
        page.locator('.ql-editor[contenteditable="true"]').first,
        # textarea
        page.locator('textarea[placeholder*="正文"]'),
        page.locator('textarea[placeholder*="内容"]'),
        page.locator('textarea[placeholder*="文字"]'),
        page.locator('textarea[placeholder*="输入"]'),
        # 通用textarea
        page.locator('textarea').first,
    ]
    editor = wait_visible(candidates)
    if not editor:
        # 尝试点击中间区域后输入
        viewport = page.viewport_size
        if viewport:
            page.click(f"x={viewport['width'] // 2}, y={viewport['height'] // 2}")
            _pause(page, 500)
        editor = first_visible(candidates)

    if not editor:
        return False

    editor.click()
    _pause(page, 300)
    # 清空已有内容：Windows/Linux 用 Control，macOS 用 Meta
    page.keyboard.press("Control+A" if sys.platform != "darwin" else "Meta+A")
    page.keyboard.press("Backspace")
    _pause(page, 200)
    # 逐段输入文字
    page.keyboard.type(text, delay=30)
    _pause(page, 800)
    return True


def click_generate_image(page) -> bool:
    """步骤5：点击页面下端的"生成图片"按钮"""
    candidates = [
        page.get_by_text("生成图片", exact=True),
        page.locator('text="生成图片"'),
        page.locator('button:has-text("生成图片")'),
        page.locator('[class*="generate"] >> text="图片"'),
        page.locator('[class*="create-image"]'),
    ]
    btn = wait_visible(candidates)
    if btn:
        btn.click()
        _pause(page, 3000)  # 等待图片生成
        return True
    return False


def click_write_another(page) -> bool:
    """步骤6：如果文字超出，点击"再写一张"继续"""
    candidates = [
        page.get_by_text("再写一张", exact=True),
        page.locator('text="再写一张"'),
        page.locator('button:has-text("再写一张")'),
        page.locator('[class*="more"] >> text="再写"'),
    ]
    btn = first_visible(candidates)
    if btn:
        btn.click()
        _pause(page, 1500)
        return True
    return False


def click_publish_note(page) -> bool:
    """步骤7：点击"发布笔记"按钮"""
    candidates = [
        page.get_by_text("发布笔记", exact=True),
        page.locator('text="发布笔记"'),
        page.locator('button:has-text("发布笔记")'),
        page.locator('button:has-text("发布")').filter(
            has_text="发布笔记"
        ),
        # 也可以是简单的"发布"按钮
        page.get_by_role("button", name="发布笔记"),
    ]
    btn = wait_visible(candidates)
    if btn:
        btn.click()
        _pause(page, 3000)
        return True
    return False


def fill_title(page, title: str) -> bool:
    """填写标题（如果存在标题输入框）"""
    candidates = [
        page.get_by_placeholder("填写标题会有更多赞哦"),
        page.locator('input[placeholder*="标题"]'),
        page.locator('textarea[placeholder*="标题"]'),
        page.locator('[contenteditable="true"][class*="title"]').first,
    ]
    title_input = wait_visible(candidates)
    if title_input:
        title_input.click()
        title_input.fill(title[:20])
        return True
    return False


def save_debug_snapshot(page, session_dir: Path) -> None:
    """保存调试快照"""
    try:
        page.screenshot(path=str(session_dir / "debug-page.png"), full_page=True)
        debug = {
            "url": page.url,
            "title": page.title(),
            "all_visible_text": page.evaluate(
                "() => document.body.innerText.slice(0, 2000)"
            ),
            "buttons": page.evaluate(
                """() => [...document.querySelectorAll('button, [role="button"], a')].slice(0,50).map(x => ({
                    tag: x.tagName,
                    text: (x.innerText || '').trim().slice(0,60),
                    href: x.href || '',
                    className: String(x.className || '').slice(0,80),
                    visible: x.offsetParent !== null,
                }))"""
            ),
        }
        (session_dir / "debug-page.json").write_text(
            json.dumps(debug, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    except Exception:
        pass


CREATOR_PUBLISH_URL = "https://creator.xiaohongshu.com/publish/publish?source=official"


def creator_identity(page) -> tuple[str, str]:
    """读取创作者页当前登录账号，用于让用户确认“是不是这个账号”。"""
    target = wait_visible(
        [
            page.locator(".user-info"),
            page.locator("[class*='user-info']"),
        ],
        timeout_ms=8000,
    )
    if target is None:
        return "", ""
    try:
        name = target.inner_text().strip().splitlines()[0].strip()
    except Exception:
        name = ""
    avatar = ""
    for selector in (".user_avatar", ".user-info img", "img[class*='avatar']"):
        try:
            image = page.locator(selector).first
            if image.count() and image.is_visible():
                avatar = image.get_attribute("src") or ""
                if avatar:
                    break
        except Exception:
            continue
    return name, avatar


def creator_choose_image_tab(page) -> bool:
    """创作者页默认停在视频上传；只点真实可见的 tab，避开离屏模板节点。"""
    target = wait_visible(
        [
            page.locator('.creator-tab[data-hp-bound="1"]', has_text="上传图文"),
            page.locator('[role="tab"][data-hp-bound="1"]', has_text="上传图文"),
            page.locator('.creator-tab', has_text="上传图文"),
            page.locator('[role="tab"]', has_text="上传图文"),
        ],
        timeout_ms=6000,
    )
    if target is None:
        return False
    try:
        target.click()
        _pause(page, 800)
        return True
    except Exception:
        return False


def creator_upload_images(page, images: list[str]) -> tuple[bool, int]:
    """创作者页的 file input 是隐藏的，set_input_files 可直接上传，不能等可见。"""
    files = [path for path in images if path and Path(path).exists()]
    if not files:
        return False, 0
    target = None
    try:
        inputs = page.locator('input[type="file"]')
        for index in range(inputs.count()):
            candidate = inputs.nth(index)
            accept = (candidate.get_attribute("accept") or "").lower()
            if "image" in accept or any(ext in accept for ext in (".jpg", ".jpeg", ".png", ".webp")):
                target = candidate
                break
    except Exception:
        target = None
    if target is None:
        return False, 0
    try:
        target.set_input_files(files)
    except Exception:
        return False, 0
    # 必须等到所有图片都进入预览队列；只看到 1 张就返回会让发布按钮在
    # 其它图片仍上传/压缩时被点击，平台会静默丢弃这次提交。
    wanted = min(len(files), 18)
    deadline = time.time() + 90
    while time.time() < deadline:
        try:
            previews = page.locator(".img.preview")
            count = previews.count()
            text = page.locator("body").inner_text()
            match = re.search(r"(\d+)\s*/\s*18", text)
            if match:
                count = max(count, int(match.group(1)))
            if count >= wanted:
                _pause(page, 800)
                return True, len(files)
        except Exception:
            pass
        time.sleep(0.4)
    return False, len(files)


def creator_fill_title(page, title: str) -> bool:
    target = wait_visible(
        [
            page.locator('input.d-text[placeholder*="填写标题"]'),
            page.locator('input[placeholder*="标题"]'),
        ],
        timeout_ms=15000,
    )
    if target is None:
        return False
    try:
        target.fill(title[:20])
        return True
    except Exception:
        return False


def creator_fill_body(page, body: str) -> bool:
    target = wait_visible(
        [
            page.locator("div.tiptap.ProseMirror[contenteditable='true']"),
            page.locator("div.ProseMirror[contenteditable='true']"),
            page.locator("div.ql-editor[contenteditable='true']"),
            page.locator("div[role='textbox'][contenteditable='true']"),
        ],
        timeout_ms=15000,
    )
    if target is None:
        return False
    try:
        target.click()
        target.fill(body)
        return True
    except Exception:
        return False


def _cdp_find_node(node: dict[str, Any], predicate) -> dict[str, Any] | None:
    if predicate(node):
        return node
    for child in node.get("children") or []:
        found = _cdp_find_node(child, predicate)
        if found is not None:
            return found
    for shadow in node.get("shadowRoots") or []:
        found = _cdp_find_node(shadow, predicate)
        if found is not None:
            return found
    return None


def _cdp_attrs(node: dict[str, Any]) -> dict[str, str]:
    raw = node.get("attributes") or []
    return {str(raw[i]): str(raw[i + 1]) for i in range(0, len(raw) - 1, 2)}


def creator_publish_state(page) -> dict[str, Any]:
    """读取发布按钮的可点击状态；找不到/禁用/加载中都返回明确字段。"""
    state: dict[str, Any] = {"found": False, "disabled": True, "loading": True, "x": 0.0, "y": 0.0}
    try:
        cdp = page.context.new_cdp_session(page)
        document = cdp.send("DOM.getDocument", {"depth": -1, "pierce": True})
        host = _cdp_find_node(
            document["root"], lambda node: node.get("nodeName") == "XHS-PUBLISH-BTN"
        )
        if host is None:
            return state
        attrs = _cdp_attrs(host)
        state["found"] = True
        state["disabled"] = str(attrs.get("submit-disabled", "false")).lower() == "true"
        state["loading"] = str(attrs.get("submit-loading", "false")).lower() == "true"
        shadow_roots = host.get("shadowRoots") or []
        if not shadow_roots:
            return state
        button = _cdp_find_node(
            shadow_roots[0],
            lambda node: node.get("nodeName") == "BUTTON"
            and "bg-red" in _cdp_attrs(node).get("class", ""),
        )
        if button is None:
            return state
        cdp.send("DOM.scrollIntoViewIfNeeded", {"nodeId": button["nodeId"]})
        box = cdp.send("DOM.getBoxModel", {"nodeId": button["nodeId"]})["model"]
        quad = box.get("content") or box.get("border")
        if quad:
            state["x"] = (quad[0] + quad[2] + quad[4] + quad[6]) / 4
            state["y"] = (quad[1] + quad[3] + quad[5] + quad[7]) / 4
    except Exception as exc:
        state["error"] = str(exc)[:200]
    return state


def creator_click_publish(page) -> bool:
    """xhs-publish-btn 的 shadow root 是 closed，普通 locator 穿透不了。

    点击前等待按钮从 loading/disabled 稳定到可点击；用 CDP box model 发带
    buttons 位的真实鼠标事件，避免框架把点击当成不完整事件。
    """
    try:
        state = creator_publish_state(page)
        deadline = time.time() + 15
        while time.time() < deadline:
            if state.get("found") and not state.get("disabled") and not state.get("loading") and state.get("x"):
                break
            time.sleep(0.4)
            state = creator_publish_state(page)
        if (
            not state.get("found")
            or state.get("disabled")
            or state.get("loading")
            or not state.get("x")
        ):
            return False
        x = float(state["x"])
        y = float(state["y"])
        cdp = page.context.new_cdp_session(page)
        cdp.send(
            "Input.dispatchMouseEvent",
            {
                "type": "mousePressed",
                "x": x,
                "y": y,
                "button": "left",
                "buttons": 1,
                "clickCount": 1,
            },
        )
        cdp.send(
            "Input.dispatchMouseEvent",
            {
                "type": "mouseReleased",
                "x": x,
                "y": y,
                "button": "left",
                "buttons": 0,
                "clickCount": 1,
            },
        )
        _pause(page, 600)
        return True
    except Exception:
        return False


def _watch_publish_api(page) -> dict[str, Any]:
    """监听真正的发布请求/响应；只记录路径、状态和脱敏后的响应正文。"""
    monitor: dict[str, Any] = {"requests": [], "responses": []}

    def is_note_api(url: str, method: str = "") -> bool:
        return "/web_api/sns/v2/note" in url and (not method or method.upper() == "POST")

    def on_request(request) -> None:
        try:
            if is_note_api(request.url, request.method):
                monitor["requests"].append({"url": request.url, "at": time.time()})
        except Exception:
            pass

    def on_response(response) -> None:
        try:
            if not is_note_api(response.url):
                return
            body = ""
            try:
                body = response.text()[:4000]
            except Exception:
                pass
            monitor["responses"].append(
                {
                    "url": response.url,
                    "status": response.status,
                    "body": body,
                    "at": time.time(),
                }
            )
        except Exception:
            pass

    page.on("request", on_request)
    page.on("response", on_response)
    return monitor


def _parse_publish_response(body: str) -> tuple[bool, str, str]:
    """解析小红书发布接口响应；返回 (是否成功, note_id, 平台消息)。"""
    try:
        payload = json.loads(body)
    except (TypeError, ValueError):
        return False, "", ""
    if not isinstance(payload, dict):
        return False, "", ""
    code = payload.get("code")
    message = str(payload.get("msg") or payload.get("message") or payload.get("error") or "")
    success = payload.get("success") is True or str(code) == "0"
    data = payload.get("data")
    note_id = ""
    if isinstance(data, dict):
        for key in ("note_id", "noteId", "id"):
            value = data.get(key)
            if value:
                note_id = str(value)
                break
    if not note_id:
        for key in ("note_id", "noteId"):
            if payload.get(key):
                note_id = str(payload[key])
                break
    if success and note_id:
        return True, note_id, message
    return success, note_id, message


def creator_result(page, original_url: str) -> tuple[bool, str]:
    """无发布接口响应时的兜底校验：URL 离开发布页或出现明确成功文案。"""
    deadline = time.time() + 25
    while time.time() < deadline:
        try:
            url = page.url or ""
            text = page_text(page)
            note_id = ""
            match = re.search(r"(?:noteId=|/explore/)([0-9a-f]{24})", url)
            if match:
                note_id = match.group(1)
            if note_id:
                return True, f"https://www.xiaohongshu.com/explore/{note_id}"
            if "发布成功" in text or "发布完成" in text:
                return True, url
            if "/publish/publish" not in url and "creator.xiaohongshu.com" in url:
                return True, url
        except Exception:
            pass
        time.sleep(0.5)
    return False, original_url


def _creator_preview(page, session_dir: Path, filename: str = "creator-preview.png") -> str:
    path = session_dir / filename
    try:
        page.screenshot(path=str(path), full_page=True)
        return str(path)
    except Exception:
        return ""


def _save_account_cookies(page, session_dir: Path, creator_name: str, creator_avatar: str) -> None:
    """把当前浏览器登录态写到会话目录；Cookie 值不进入日志与状态文件。"""
    try:
        cookies = page.context.cookies()
    except Exception:
        return
    payload = {
        "creator_name": creator_name,
        "creator_avatar": creator_avatar,
        "cookies": cookies,
        "captured_at": now(),
    }
    path = session_dir / "account_cookies.json"
    temp = session_dir / "account_cookies.tmp"
    temp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    try:
        os.chmod(temp, 0o600)
    except OSError:
        pass
    temp.replace(path)
    # 每次登录都落一份账号级快照，切换账号时才能复用；失败不影响本次填表。
    try:
        from app.services import publish_accounts

        publish_accounts.save_snapshot(creator_name, creator_avatar, cookies)
    except (OSError, ValueError):
        pass


def _wait_creator_identity(page, previous: str = "", timeout: float = 300.0) -> tuple[str, str]:
    deadline = time.time() + max(1.0, timeout)
    while time.time() < deadline:
        name, avatar = creator_identity(page)
        if name and name != previous:
            return name, avatar
        time.sleep(2)
    return "", ""


def _run_creator_flow(
    page,
    session_dir: Path,
    *,
    title: str,
    body: str,
    images: list[str],
    tags: list[str],
    mode: str,
    publish_form: str,
    allow_unbound: bool = False,
    depth: int = 0,
    act,
    stop_for,
) -> None:
    """真实创作者中心页：上传自有图 → 填标题/正文/标签 → 演练截图或等待人工确认。"""
    stage = "creator_open"
    started = time.time()
    if "creator.xiaohongshu.com/publish/publish" not in (page.url or ""):
        page.goto(CREATOR_PUBLISH_URL, wait_until="domcontentloaded", timeout=60000)
    act(stage, "creator_goto", target="creator.xiaohongshu.com", elapsed_ms=int((time.time() - started) * 1000))
    _pause(page, 2500)
    signal = detect_anomaly(page)
    if signal:
        stop_for(signal, page, stage)
        return

    creator_name, creator_avatar = creator_identity(page)
    if not creator_name and allow_unbound:
        # 本机没有登录态时，给用户时间在已经拉起的浏览器里完成登录。
        act("creator_identity", "waiting_login", target=page.url)
        write_status(
            session_dir,
            "waiting_login",
            "请在已打开的浏览器里登录小红书，登录完成后会自动继续",
            page.url,
        )
        creator_name, creator_avatar = _wait_creator_identity(page)
    if not creator_name:
        save_debug_snapshot(page, session_dir)
        write_status(
            session_dir,
            "failed",
            "没有读取到当前登录账号，无法确认发布到哪个账号；请在浏览器里重新登录后重试",
            page.url,
            error_stage="creator_identity",
            failure_code="account_unreadable",
        )
        return
    _save_account_cookies(page, session_dir, creator_name, creator_avatar)
    account_extra = {
        "creator_name": creator_name,
        "creator_avatar": creator_avatar,
        "publish_form": publish_form,
    }
    write_status(
        session_dir,
        "filling",
        f"已读取账号「{creator_name}」，正在切换上传图文并上传图片",
        page.url,
        extra=account_extra,
    )
    stage = "creator_choose_tab"
    switched = creator_choose_image_tab(page)
    act(stage, "creator_choose_image_tab", target="上传图文", ok=switched)
    stage = "creator_upload_images"
    uploaded, count = creator_upload_images(page, images)
    act(stage, "creator_upload_images", target=f"{count} 张", ok=uploaded)
    if not uploaded:
        save_debug_snapshot(page, session_dir)
        stop_for("structure_changed", page, stage)
        return

    if publish_form == "image_only":
        # 纯图笔记不要求标题/正文；只保留图片，避免把空字段写进编辑器。
        act("creator_fill_title", "skip_image_only")
        act("creator_fill_body", "skip_image_only")
        body_with_tags = ""
    else:
        stage = "creator_fill_title"
        if not creator_fill_title(page, title):
            save_debug_snapshot(page, session_dir)
            act(stage, "creator_fill_title", ok=False)
            stop_for("structure_changed", page, stage)
            return
        act(stage, "creator_fill_title", detail={"chars": len(title)})

        body_with_tags = body
        if tags:
            body_with_tags = f"{body}\n\n" + " ".join(f"#{tag}" for tag in tags[:10])
        stage = "creator_fill_body"
        if not creator_fill_body(page, body_with_tags):
            save_debug_snapshot(page, session_dir)
            act(stage, "creator_fill_body", ok=False)
            stop_for("structure_changed", page, stage)
            return
        act(stage, "creator_fill_body", detail={"chars": len(body_with_tags)})

    signal = detect_anomaly(page)
    if signal:
        stop_for(signal, page, stage)
        return

    screenshot = _creator_preview(page, session_dir)
    if mode == "dry_run":
        write_status(
            session_dir,
            "ready_for_confirmation",
            f"演练完成：当前账号「{creator_name}」，已按正式页面填表并截图，未提交发布。",
            page.url,
            screenshot_path=screenshot,
            extra=account_extra,
        )
        act("creator_ready", "dry_run_ready", detail={"screenshot": bool(screenshot)})
        return

    write_status(
        session_dir,
        "ready_for_confirmation",
        f"当前账号「{creator_name}」，已上传 {count} 张图片并填写标题与正文，请核对后确认发布",
        page.url,
        screenshot_path=screenshot,
        extra=account_extra,
    )
    act("creator_ready", "live_ready", detail={"screenshot": bool(screenshot)})

    # 等待即创确认；1800 秒与旧流程保持一致
    deadline = time.time() + 1800
    while time.time() < deadline:
        try:
            closed = page.is_closed()
        except Exception:
            closed = True
        if closed:
            stop_for("browser_crashed", page, "creator_wait_confirm")
            return
        command_path = session_dir / "command.json"
        if command_path.exists():
            command = json.loads(command_path.read_text(encoding="utf-8"))
            if command.get("action") == "cancel":
                write_status(session_dir, "cancelled", "发布会话已取消", page.url)
                return
            if command.get("action") == "switch_account":
                if depth >= 5:
                    write_status(
                        session_dir,
                        "failed",
                        "账号切换次数过多，请关闭会话后重新发起",
                        page.url,
                        error_stage="switch_account",
                        failure_code="too_many_account_switches",
                    )
                    return
                _save_account_cookies(page, session_dir, creator_name, creator_avatar)
                act(
                    "creator_wait_confirm",
                    "switch_account",
                    target=creator_name,
                )
                try:
                    page.context.clear_cookies()
                except Exception:
                    pass
                try:
                    command_path.unlink(missing_ok=True)
                except OSError:
                    pass
                page.goto(
                    "https://creator.xiaohongshu.com/login",
                    wait_until="domcontentloaded",
                    timeout=60000,
                )
                write_status(
                    session_dir,
                    "waiting_login",
                    f"已保存「{creator_name}」的登录状态，请在浏览器登录新的小红书账号",
                    page.url,
                    extra={"creator_name": creator_name, "publish_form": publish_form},
                )
                new_name, new_avatar = _wait_creator_identity(page, previous=creator_name)
                if not new_name:
                    save_debug_snapshot(page, session_dir)
                    write_status(
                        session_dir,
                        "failed",
                        "等待登录新账号超时，请关闭会话后重新发起",
                        page.url,
                        error_stage="switch_account",
                        failure_code="login_timeout",
                    )
                    return
                write_status(
                    session_dir,
                    "filling",
                    f"已切换到账号「{new_name}」，正在重新填表",
                    page.url,
                    extra={"creator_name": new_name, "creator_avatar": new_avatar},
                )
                _run_creator_flow(
                    page,
                    session_dir,
                    title=title,
                    body=body,
                    images=images,
                    tags=tags,
                    mode=mode,
                    publish_form=publish_form,
                    allow_unbound=True,
                    depth=depth + 1,
                    act=act,
                    stop_for=stop_for,
                )
                return
            if command.get("action") == "publish":
                stage = "creator_publish_confirm"
                signal = detect_anomaly(page)
                if signal:
                    stop_for(signal, page, stage)
                    return
                original_url = page.url
                monitor = _watch_publish_api(page)
                clicked = False
                for attempt in range(2):
                    state = creator_publish_state(page)
                    act(
                        stage,
                        "creator_publish_state",
                        target=f"attempt={attempt + 1}",
                        ok=bool(state.get("found") and not state.get("disabled")),
                        detail=state,
                    )
                    if not creator_click_publish(page):
                        save_debug_snapshot(page, session_dir)
                        write_status(
                            session_dir,
                            "failed",
                            "没有找到可点击的发布按钮，或按钮仍处于禁用/加载状态；请检查页面后重试",
                            page.url,
                            error_stage=stage,
                            failure_code="submit_unavailable",
                            screenshot_path=_creator_preview(page, session_dir),
                            extra=account_extra,
                        )
                        return
                    act(stage, "creator_click_publish", target=f"attempt={attempt + 1}")
                    # 点击后最多等 6 秒确认平台真的收到请求；没有请求再补点一次。
                    request_deadline = time.time() + 6
                    while time.time() < request_deadline and not monitor["requests"]:
                        time.sleep(0.2)
                    if monitor["requests"]:
                        clicked = True
                        break
                    act(stage, "creator_click_no_request", target=f"attempt={attempt + 1}", ok=False)
                clicked_shot = _creator_preview(page, session_dir, "creator-publish-clicked.png")
                if not clicked:
                    save_debug_snapshot(page, session_dir)
                    write_status(
                        session_dir,
                        "failed",
                        "点击了发布按钮，但平台没有收到发布请求；已保留浏览器截图，请检查页面后重试",
                        page.url,
                        error_stage=stage,
                        screenshot_path=clicked_shot,
                        failure_code="publish_request_missing",
                        extra=account_extra,
                    )
                    return
                act(
                    stage,
                    "creator_publish_request",
                    target=monitor["requests"][0].get("url", ""),
                    detail={"attempts": 2 if len(monitor["requests"]) > 1 else 1},
                )
                write_status(
                    session_dir,
                    "publishing",
                    f"正在提交到账号「{creator_name}」",
                    page.url,
                    screenshot_path=clicked_shot,
                    extra=account_extra,
                )
                response = None
                response_deadline = time.time() + 30
                while time.time() < response_deadline:
                    if monitor["responses"]:
                        response = monitor["responses"][-1]
                        break
                    if page.is_closed():
                        break
                    time.sleep(0.3)
                if response:
                    body = str(response.get("body") or "")
                    ok, note_id, platform_message = _parse_publish_response(body)
                    act(
                        stage,
                        "creator_publish_response",
                        target=str(response.get("status", "")),
                        ok=ok,
                        detail={"message": platform_message[:300], "note_id": note_id},
                    )
                    if ok:
                        platform_url = (
                            f"https://www.xiaohongshu.com/explore/{note_id}"
                            if note_id
                            else (page.url or "")
                        )
                        write_status(
                            session_dir,
                            "published",
                            "小红书笔记发布成功",
                            platform_url,
                            screenshot_path=_creator_preview(page, session_dir, "creator-published.png"),
                            extra=account_extra,
                        )
                        return
                    save_debug_snapshot(page, session_dir)
                    write_status(
                        session_dir,
                        "failed",
                        f"平台拒绝了发布：{platform_message or '未返回原因'}",
                        page.url,
                        error_stage="publish_response",
                        failure_code="publish_rejected",
                        screenshot_path=_creator_preview(page, session_dir, "creator-rejected.png"),
                        extra=account_extra,
                    )
                    return
                # 请求已发出但没有可读响应：保留兜底校验，但明确区分 result_unknown。
                ok, platform_url = creator_result(page, original_url)
                final_shot = _creator_preview(page, session_dir, "creator-result.png")
                if ok:
                    write_status(
                        session_dir,
                        "published",
                        "小红书笔记发布成功",
                        platform_url,
                        screenshot_path=final_shot,
                        extra=account_extra,
                    )
                else:
                    write_status(
                        session_dir,
                        "result_unknown",
                        "发布请求已发出，但30秒内没有收到平台响应，也未识别到成功页面；系统不会自动重试",
                        page.url,
                        error_stage="result_check",
                        screenshot_path=final_shot,
                        failure_code="publish_result_unknown",
                        extra=account_extra,
                    )
                return
        time.sleep(1)
    write_status(session_dir, "cancelled", "等待确认超时，发布会话已关闭", page.url)


def main(session_id: str) -> None:
    from playwright.sync_api import sync_playwright

    global _PROFILE
    _PROFILE = behavior_profile()

    session_dir = settings.publish_sessions_dir / session_id
    payload = json.loads((session_dir / "payload.json").read_text(encoding="utf-8"))
    # 5.5.8：按账号隔离 Profile，禁止与其他账号共享持久化目录
    profile_dir = Path(payload.get("profile_dir") or settings.browser_profile_dir)
    profile_dir.mkdir(parents=True, exist_ok=True)
    task_id = str(payload.get("task_id") or session_id)
    account_id = str(payload.get("account_id") or "")

    title = payload.get("title", "")
    body = payload.get("body", "")
    publish_mode = str(payload.get("publish_mode") or "text_image")
    images = [str(item) for item in (payload.get("images") or [])]
    tags = [str(item) for item in (payload.get("tags") or []) if str(item).strip()]
    mode = str(payload.get("mode") or "live")
    publish_form = str(payload.get("publish_form") or "image_text")
    allow_unbound = bool(payload.get("allow_unbound"))
    account_key = str(payload.get("account_key") or "")
    # 服务进程退出后 worker 必须自行收尾，否则 Chromium 与账号 Profile 会一直被占用
    parent_pid = int(payload.get("parent_pid") or 0)
    parent_token = str(payload.get("parent_token") or "")
    # 将标题和正文合并为一段完整文字用于"文字配图"
    full_text = f"{title}\n\n{body}" if title else body

    def act(stage: str, action: str, **kwargs: Any) -> None:
        # 每个动作前检查服务进程：进程消失就立即终止，避免孤儿浏览器长期占用 Profile
        if parent_pid and not _parent_alive(parent_pid, parent_token):
            write_status(
                session_dir,
                "cancelled",
                "服务进程已退出，任务已终止",
                kwargs.get("target", ""),
            )
            raise ParentGone("服务进程已退出")
        log_action(session_dir, task_id, stage, action, **kwargs)

    def stop_for(signal: str, page, stage: str) -> dict[str, Any]:
        """熔断：只写状态并转人工，绝不继续执行后续动作。"""
        decision = circuit_decision([signal])
        try:
            url = page.url if page is not None else ""
        except Exception:
            url = ""
        act(
            stage,
            "abort_on_anomaly",
            target=signal,
            ok=False,
            detail={"decision": decision, "url": url},
        )
        write_status(
            session_dir,
            decision["status"],
            "；".join(decision["labels"]) + "，已停止后续动作并转人工核对",
            url,
            error_stage=stage,
        )
        return decision

    # 资源所有权见文件头注释：全部在本函数内创建，也由本函数的 finally 关闭
    playwright = None
    context = None
    browser = None
    page = None
    stage = "open"
    cleanup_failures: list[dict[str, Any]] = []
    try:
        write_status(session_dir, "opening_creator", "正在打开发布站点")
        act(
            "open",
            "start",
            target=account_id or "default",
            detail={"profile": profile_dir.name},
        )
        playwright = sync_playwright().start()

        launch_args: dict[str, Any] = {
            "user_data_dir": str(profile_dir),
            "headless": settings.playwright_headless,
            "viewport": {"width": 1440, "height": 960},
            "slow_mo": 80,
        }
        if settings.playwright_channel and settings.playwright_channel != "chromium":
            launch_args["channel"] = settings.playwright_channel
        if settings.playwright_executable:
            launch_args["executable_path"] = settings.playwright_executable

        try:
            context = playwright.chromium.launch_persistent_context(**launch_args)
        except Exception as exc:
            act(stage, "launch_browser", ok=False, detail={"error": redact(str(exc))})
            write_status(
                session_dir,
                "failed",
                f"浏览器启动失败：{redact(str(exc))}",
                error_stage="launch_browser",
            )
            return
        # 持久化上下文背后的浏览器对象归本进程所有，关闭顺序排在 context 之后
        browser = context.browser
        act("open", "launch_browser", target=profile_dir.name)
        try:
            # 添加Cookie（沙盒演练时不注入真实 Cookie）。
            # 有账号级快照时优先用它，避免切换账号后仍复用全局旧登录态。
            if not settings.sandbox_publish:
                saved_cookies: list[dict[str, Any]] = []
                saved_key = account_key or account_id
                if saved_key:
                    try:
                        from app.services import publish_accounts

                        saved_cookies = publish_accounts.load_cookie_items(saved_key)
                    except Exception:
                        saved_cookies = []
                if saved_cookies:
                    # 已保存账号可能和当前 Profile 里的账号不同，必须先清再注入。
                    context.clear_cookies()
                    context.add_cookies(saved_cookies)
                    act(
                        "open",
                        "inject_account_cookies",
                        target=saved_key,
                        detail={"count": len(saved_cookies)},
                    )
                elif account_key:
                    # 用户明确选择了已保存账号，不能静默回退到当前浏览器/全局 Cookie。
                    write_status(
                        session_dir,
                        "failed",
                        "已保存账号的登录状态不存在或为空，请重新选择账号",
                        error_stage="inject_account_cookies",
                    )
                    context.close()
                    return
                else:
                    global_cookies = cookie_items(settings.xhs_cookies)
                    context.add_cookies(global_cookies)
                    act(
                        "open",
                        "inject_cookies",
                        detail={"count": len(global_cookies)},
                    )
            page = context.pages[0] if context.pages else context.new_page()

            # 步骤0：打开入口；真实模式直达创作者发布页，沙盒使用本地模拟站点
            started = time.time()
            entry_url = settings.publish_base_url if settings.sandbox_publish else CREATOR_PUBLISH_URL
            page.goto(
                entry_url,
                wait_until="domcontentloaded",
                timeout=60000,
            )
            act("open", "goto", target=entry_url, elapsed_ms=int((time.time() - started) * 1000))
            _pause(page, 2500)

            # 关键步骤：登录检查（不可随机跳过）
            stage = "check_login"
            signal = detect_anomaly(page)
            if signal:
                stop_for(signal, page, stage)
                time.sleep(0.2 if settings.sandbox_publish else 120)
                return
            act(stage, "check_login", target=page.url, detail={"ok": True})

            # 真实创作者中心与沙盒模拟页的结构完全不同：
            # 沙盒继续走旧流程（测试依赖动作序列），真实站点走新版发布页。
            if not settings.sandbox_publish:
                _run_creator_flow(
                    page,
                    session_dir,
                    title=title,
                    body=body,
                    images=images,
                    tags=tags,
                    mode=mode,
                    publish_form=publish_form,
                    allow_unbound=allow_unbound,
                    act=act,
                    stop_for=stop_for,
                )
                return

            write_status(session_dir, "filling", "正在进入发布流程", page.url)

            # 步骤1：点击"发布"按钮
            stage = "click_publish"
            if not click_publish_button(page):
                save_debug_snapshot(page, session_dir)
                act(stage, "click_publish", ok=False)
                stop_for("structure_changed", page, stage)
                return
            act(stage, "click_publish", target="发布")

            write_status(session_dir, "filling", "已点击\"发布\"，正在选择图文类型", page.url)

            # 步骤2：点击"上传图文"
            stage = "click_upload_image_text"
            if not click_upload_image_text(page):
                save_debug_snapshot(page, session_dir)
                act(stage, "click_upload_image_text", ok=False)
                stop_for("structure_changed", page, stage)
                return
            act(stage, "click_upload_image_text", target="上传图文")

            write_status(session_dir, "filling", "已选择\"上传图文\"，正在点击\"文字配图\"", page.url)

            retry_count = 0
            if publish_mode == "image_text":
                # 上传自有图片素材：找不到上传入口或上传失败就转人工，绝不静默降级成纯文字
                write_status(session_dir, "filling", "已选择\"上传图文\"，正在上传自有图片", page.url)
                stage = "upload_images"
                uploaded, count = upload_images(page, images)
                act(stage, "upload_images", target=f"{count} 张", ok=uploaded)
                if not uploaded:
                    save_debug_snapshot(page, session_dir)
                    stop_for("structure_changed", page, stage)
                    return
                signal = detect_anomaly(page)
                if signal:
                    stop_for(signal, page, stage)
                    return

                if title:
                    stage = "fill_title"
                    if not fill_title(page, title):
                        save_debug_snapshot(page, session_dir)
                        act(stage, "fill_title", ok=False)
                        stop_for("structure_changed", page, stage)
                        return
                    act(stage, "fill_title", detail={"chars": len(title)})

                stage = "type_text_content"
                if not type_text_content(page, body):
                    save_debug_snapshot(page, session_dir)
                    act(stage, "type_text_content", ok=False)
                    stop_for("structure_changed", page, stage)
                    return
                act(stage, "type_text_content", detail={"chars": len(body)})
                ready_message = f"已上传 {count} 张图片并填写文案，请在即创中核对并确认发布"
            else:
                write_status(session_dir, "filling", "已选择\"上传图文\"，正在点击\"文字配图\"", page.url)

                # 步骤3：点击"文字配图"
                stage = "click_text_with_image"
                if not click_text_with_image(page):
                    save_debug_snapshot(page, session_dir)
                    act(stage, "click_text_with_image", ok=False)
                    stop_for("structure_changed", page, stage)
                    return
                act(stage, "click_text_with_image", target="文字配图")
                signal = detect_anomaly(page)
                if signal:
                    stop_for(signal, page, stage)
                    return

                write_status(session_dir, "filling", "已选择\"文字配图\"，正在输入文字内容", page.url)

                # 步骤4：输入文字内容
                stage = "type_text_content"
                if not type_text_content(page, full_text):
                    save_debug_snapshot(page, session_dir)
                    act(stage, "type_text_content", ok=False)
                    stop_for("structure_changed", page, stage)
                    return
                act(stage, "type_text_content", detail={"chars": len(full_text)})

                write_status(session_dir, "filling", "文字已输入，正在点击\"生成图片\"", page.url)

                # 步骤5：点击"生成图片"
                stage = "click_generate_image"
                if not click_generate_image(page):
                    save_debug_snapshot(page, session_dir)
                    act(stage, "click_generate_image", ok=False)
                    stop_for("structure_changed", page, stage)
                    return
                act(stage, "click_generate_image", target="生成图片")

                # 等待图片生成完成
                _pause(page, 5000)

                # 步骤6：如果文字超出，点击"再写一张"继续
                max_retries = 5  # 最多5次"再写一张"
                while retry_count < max_retries:
                    if click_write_another(page):
                        retry_count += 1
                        act(stage, "click_write_another", target=f"第{retry_count}次")
                        write_status(
                            session_dir,
                            "filling",
                            f"文字超出，已点击\"再写一张\"（第{retry_count}次）",
                            page.url,
                        )
                        _pause(page, 3000)
                    else:
                        break
                ready_message = "内容已自动填写并生成图片，请在即创中核对并确认发布"

            signal = detect_anomaly(page)
            if signal:
                stop_for(signal, page, stage)
                return

            write_status(session_dir, "ready_for_confirmation", ready_message, page.url)
            stage = "ready_for_confirmation"
            act(
                stage,
                "ready_for_confirmation",
                detail={"write_another_times": retry_count, "publish_mode": publish_mode},
            )

            # 等待用户确认发布
            deadline = time.time() + 1800
            while time.time() < deadline:
                # 5.2.D：页面存活巡检，崩溃时立即停止而不是空转等待
                try:
                    closed = page.is_closed()
                except Exception:
                    closed = True
                if closed:
                    stop_for("browser_crashed", page, stage)
                    return
                if parent_pid and not _parent_alive(parent_pid, parent_token):
                    act(stage, "cancel", target="服务进程已退出")
                    write_status(
                        session_dir,
                        "cancelled",
                        "服务进程已退出，等待确认的会话自动取消",
                        page.url,
                    )
                    return
                command_path = session_dir / "command.json"
                if command_path.exists():
                    command = json.loads(command_path.read_text(encoding="utf-8"))
                    if command.get("action") == "cancel":
                        act(stage, "cancel", target="人工取消")
                        write_status(
                            session_dir, "cancelled", "发布会话已取消", page.url
                        )
                        return
                    if command.get("action") == "publish":
                        # 关键步骤：发布前再次确认页面状态与登录态
                        stage = "publish_confirm"
                        signal = detect_anomaly(page)
                        if signal:
                            stop_for(signal, page, stage)
                            return
                        act(stage, "publish_confirm", target="人工确认口令")
                        write_status(
                            session_dir, "publishing", "正在点击\"发布笔记\"", page.url
                        )
                        # 步骤7：点击"发布笔记"
                        stage = "click_publish_note"
                        clicked_at = time.time()
                        if click_publish_note(page):
                            act(
                                stage,
                                "click_publish_note",
                                target="发布笔记",
                                elapsed_ms=int((time.time() - clicked_at) * 1000),
                            )
                            _pause(page, 3000)
                            # 关键步骤：结果核对（不可随机跳过）
                            stage = "result_check"
                            success = first_visible(
                                [
                                    page.get_by_text("发布成功", exact=False),
                                    page.get_by_text("发布完成", exact=False),
                                ]
                            )
                            if success:
                                act(stage, "result_check", target="发布成功")
                                write_status(
                                    session_dir,
                                    "published",
                                    "沙盒模拟站点发布成功（未连接小红书）"
                                    if settings.sandbox_publish
                                    else "小红书笔记发布成功",
                                    page.url,
                                )
                            else:
                                signal = detect_anomaly(page)
                                if signal:
                                    stop_for(signal, page, stage)
                                    return
                                act(
                                    stage,
                                    "result_check",
                                    target="结果不明确",
                                    ok=False,
                                    detail={"handled": "转人工核对"},
                                )
                                write_status(
                                    session_dir,
                                    "result_unknown",
                                    "已提交发布，但未识别到明确结果；系统不会自动重试",
                                    page.url,
                                    error_stage=stage,
                                )
                        else:
                            save_debug_snapshot(page, session_dir)
                            act(stage, "click_publish_note", ok=False)
                            stop_for("publish_state_unknown", page, stage)
                        time.sleep(0.3 if settings.sandbox_publish else 8)
                        return
                time.sleep(1)

            act(stage, "wait_timeout", target="等待确认超时")
            write_status(
                session_dir,
                "cancelled",
                "等待确认超时，发布会话已关闭",
                page.url,
            )

        except ParentGone:
            # 状态已由 act() 写成 cancelled，这里只负责关闭资源，不再覆盖结果
            pass
        except Exception as exc:
            message = redact(str(exc))
            if page is not None:
                save_debug_snapshot(page, session_dir)
            try:
                act(stage, "exception", ok=False, detail={"error": message})
            except ParentGone:
                pass
            else:
                write_status(session_dir, "failed", message, error_stage=stage)
    except ParentGone:
        # 启动 Playwright 或浏览器期间服务进程已退出：状态由 act() 写成 cancelled
        pass
    except Exception as exc:
        message = redact(str(exc))
        if page is not None:
            save_debug_snapshot(page, session_dir)
        try:
            act(stage, "exception", ok=False, detail={"error": message})
        except ParentGone:
            pass
        else:
            write_status(session_dir, "failed", message, error_stage=stage)
    finally:
        # 成功/失败/取消/ParentGone/异常/超时六种路径统一从这里收尾：
        # 关闭顺序固定 page → context → browser → playwright，失败写 status/cleanup 日志。
        # 看门狗负责「关闭卡死」兜底：到点逐级强杀残留 Chromium/驱动，保证不会无限期挂住。
        watchdog = _CloseWatchdog(session_dir=session_dir, task_id=task_id, stage=stage)
        log_cleanup_action(
            session_dir,
            task_id,
            "cleanup_start",
            target=stage,
            detail={"timeout_risk": "关闭超时可用会话 id 在 worker-shutdown.jsonl 中定位"},
        )
        cleanup_failures: list[dict[str, Any]] = []
        try:
            cleanup_failures = close_browser_resources(
                page,
                context,
                browser,
                session_dir=session_dir,
                task_id=task_id,
                stage=stage,
                watchdog=watchdog,
            )
            cleanup_failures.extend(
                close_playwright_connection(
                    playwright,
                    session_dir=session_dir,
                    task_id=task_id,
                    stage=stage,
                    watchdog=watchdog,
                )
            )
        finally:
            watchdog.stop()
        record_cleanup(
            session_dir, task_id, cleanup_failures, stalled=watchdog.stalled
        )


if __name__ == "__main__":
    main(sys.argv[1])
