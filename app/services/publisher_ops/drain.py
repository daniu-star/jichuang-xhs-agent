"""Playwright 退出事件循环排空补丁（只安装一次）。"""

from __future__ import annotations

from typing import Any
import asyncio

from app.db import utc_now
from app.services.publisher_ops.io import _append_cleanup_log
from app.services.error_logging import _log_suppressed_error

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
    except ImportError as exc:  # noqa: BLE001 - 没装 Playwright 属于可预期情况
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
                # broad-except: 边界层，Playwright 内部状态，失败不阻断关闭但要留痕
                _log_suppressed_error("排空 Playwright 连接失败", exc)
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
