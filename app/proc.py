"""进程身份工具：判断「父进程是否还活着」。

Windows 会快速回收 PID，只比较 PID 会把无关的新进程误判成原父进程，
因此这里同时比较进程创建时间（start token）：token 不同即视为已退出。
"""
from __future__ import annotations

import os
import sys


def start_token(pid: int) -> str:
    """返回进程创建时间标识；取不到时返回空串。"""
    if pid <= 0:
        return ""
    if sys.platform == "win32":
        return _windows_start_token(pid)
    try:
        with open(f"/proc/{pid}/stat", "r", encoding="utf-8") as handle:
            fields = handle.read().split()
        # 第 22 个字段是进程启动时间（单位：jiffies），配合 PID 足以区分复用
        return fields[21] if len(fields) > 21 else ""
    except OSError:
        return ""


def _windows_start_token(pid: int) -> str:
    import ctypes
    from ctypes import wintypes

    PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
    kernel32 = ctypes.windll.kernel32
    handle = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
    if not handle:
        return ""
    try:
        created = wintypes.FILETIME()
        exited = wintypes.FILETIME()
        kernel = wintypes.FILETIME()
        user = wintypes.FILETIME()
        ok = kernel32.GetProcessTimes(
            handle,
            ctypes.byref(created),
            ctypes.byref(exited),
            ctypes.byref(kernel),
            ctypes.byref(user),
        )
        if not ok:
            return ""
        return f"{created.dwHighDateTime:08x}{created.dwLowDateTime:08x}"
    finally:
        kernel32.CloseHandle(handle)


def alive(pid: int, token: str = "") -> bool:
    """父进程是否仍然存在；提供了 token 时必须是同一个进程实例。

    读不到创建时间时按「仍然存活」处理：误判父进程已退出会直接中断合法会话，
    代价远高于让 worker 多等一会儿（会话本身有 1800 秒上限）。
    """
    if pid <= 0:
        return False
    if not _process_exists(pid):
        return False
    current = start_token(pid)
    if not current:
        return True
    if token and current != token:
        return False
    return True


def _process_exists(pid: int) -> bool:
    if sys.platform == "win32":
        import ctypes

        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
        if not handle:
            return False
        kernel32.CloseHandle(handle)
        return True
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


def current_identity() -> tuple[int, str]:
    pid = os.getpid()
    return pid, start_token(pid)
