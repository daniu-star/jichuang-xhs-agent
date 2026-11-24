"""统一 correlation ID / run ID 上下文（对应任务书 4.2 P1-08、7.V2-5-02）。

设计目标：让「一次请求/一次任务」在 API、数据库记录、worker 输出、状态文件、
截图目录与日报之间可以用同一个 ID 串起来，同时不引入新的运行时依赖。

约定
----
- ``correlation_id``：一次外部请求的链路 ID，来自请求头 ``X-Correlation-ID``
  （仅接受 8—64 位十六进制或 UUID 形态）或由服务端生成；
- ``run_id``：一次业务任务（采集任务、发布会话、调度任务、常驻后台任务）的稳定 ID，
  由任务的创建方显式绑定；同一 run 下的所有日志、数据库写入、worker 输出都用它；
- 两者都是 ASCII 安全字符，可以直接用于目录名、文件名与日志字段。

实现方式：``contextvars``（线程与协程安全），进程内的后台线程需要自己 ``bind``。
"""
from __future__ import annotations

import contextlib
import contextvars
import logging
import os
import re
import time
import uuid
from dataclasses import dataclass, replace
from typing import Any, Iterator

CORRELATION_HEADER = "X-Correlation-ID"

_ID_PATTERN = re.compile(r"^[0-9a-fA-F-]{8,64}$")

# 慢请求阈值（毫秒）：超过即记一条 warning，带 correlation ID 与耗时。
SLOW_REQUEST_MS = int(os.getenv("JICHUANG_SLOW_REQUEST_MS", "1500"))

_logger = logging.getLogger("app.run_context")


@dataclass(frozen=True)
class RunContext:
    """当前执行上下文：链路 ID + 任务 ID + 操作者。"""

    correlation_id: str = ""
    run_id: str = ""
    task_id: str = ""
    actor: str = ""

    def as_dict(self) -> dict[str, str]:
        return {
            "correlation_id": self.correlation_id,
            "run_id": self.run_id,
            "task_id": self.task_id,
            "actor": self.actor,
        }


_CURRENT: contextvars.ContextVar[RunContext] = contextvars.ContextVar(
    "jichuang_run_context", default=RunContext()
)


def new_id() -> str:
    """生成一个新的链路/任务 ID（32 位十六进制，无连字符）。"""
    return uuid.uuid4().hex


def is_valid_id(value: str) -> bool:
    """只接受 8—64 位十六进制或 UUID 形态，避免把任意用户输入写进日志/路径。"""
    return bool(value) and bool(_ID_PATTERN.match(value))


def current() -> RunContext:
    """读取当前上下文；未绑定时返回空上下文而不是抛错。"""
    return _CURRENT.get()


def _merged(base: RunContext, **kwargs: str) -> RunContext:
    """把非空 kwargs 合并到 base 上；空值表示“保持原值”。

    单独抽出来是为了让 ``scope()`` 只做一次 ``ContextVar.set``：
    若先调用 ``bind()``（内部已 set）再 set token，``reset(token)`` 只会回到
    ``bind()`` 写入的新值，等于上下文泄漏到 with 块之后。
    """
    changes = {
        name: value
        for name, value in kwargs.items()
        if value or not getattr(base, name, "")
    }
    return replace(base, **changes)


def bind(*, correlation_id: str = "", run_id: str = "", task_id: str = "", actor: str = "") -> RunContext:
    """绑定（覆盖）当前上下文，返回新上下文。空值保持原值不变。"""
    updated = _merged(_CURRENT.get(), correlation_id=correlation_id, run_id=run_id,
                      task_id=task_id, actor=actor)
    _CURRENT.set(updated)
    return updated


@contextlib.contextmanager
def scope(**kwargs: str) -> Iterator[RunContext]:
    """在 with 块内临时绑定上下文，退出后**恢复进入前的值**（用于子任务派生）。"""
    token = _CURRENT.set(_merged(_CURRENT.get(), **kwargs))
    try:
        yield _CURRENT.get()
    finally:
        _CURRENT.reset(token)


def ensure(**kwargs: str) -> RunContext:
    """确保指定字段存在：已有则保留，缺失才生成，返回最终上下文。"""
    updated = _merged(_CURRENT.get(), **kwargs)
    _CURRENT.set(updated)
    return updated


def log_extra() -> dict[str, Any]:
    """结构化日志字段：直接 ``logging.getLogger(...).info("...", extra=log_extra())``。"""
    ctx = _CURRENT.get()
    return {
        "correlation_id": ctx.correlation_id,
        "run_id": ctx.run_id,
        "task_id": ctx.task_id,
    }


class CorrelationFilter(logging.Filter):
    """把当前上下文注入日志记录，便于统一格式里直接引用。"""

    def filter(self, record: logging.LogRecord) -> bool:
        ctx = _CURRENT.get()
        record.correlation_id = ctx.correlation_id
        record.run_id = ctx.run_id
        record.task_id = ctx.task_id
        return True


def install_log_filter(logger: logging.Logger | None = None) -> None:
    """给根 logger（或指定 logger）挂上协程上下文字段，重复调用不会重复添加。"""
    target = logger or logging.getLogger()
    if not any(isinstance(item, CorrelationFilter) for item in target.filters):
        target.addFilter(CorrelationFilter())


class CorrelationMiddleware:
    """ASGI 中间件：入口生成/校验 correlation ID，出口回写响应头。

    只做 ID 传递，不做鉴权（鉴权在 app/services/access_control.py）。
    """

    def __init__(self, app: Any) -> None:
        self.app = app

    async def __call__(self, scope: dict, receive: Any, send: Any) -> None:
        if scope.get("type") != "http":
            await self.app(scope, receive, send)
            return
        headers = dict(scope.get("headers") or [])
        raw = headers.get(CORRELATION_HEADER.lower().encode("latin-1"), b"")
        provided = raw.decode("latin-1").strip() if raw else ""
        correlation_id = provided if is_valid_id(provided) else new_id()
        state = dict(scope.get("state") or {})
        previous = dict(state)
        state["correlation_id"] = correlation_id
        scope["state"] = state
        token = _CURRENT.set(
            replace(
                _CURRENT.get(),
                correlation_id=correlation_id,
                actor=str(previous.get("access_actor") or "") or _CURRENT.get().actor,
            )
        )

        async def send_with_header(message: dict) -> None:
            if message.get("type") == "http.response.start":
                status["code"] = int(message.get("status") or 0)
                raw_headers = list(message.get("headers") or [])
                raw_headers.append(
                    (CORRELATION_HEADER.lower().encode("latin-1"), correlation_id.encode("latin-1"))
                )
                message = {**message, "headers": raw_headers}
            await send(message)

        started = time.perf_counter()
        method = str(scope.get("method") or "")
        path = str(scope.get("path") or "")
        status: dict[str, int] = {"code": 0}
        try:
            await self.app(scope, receive, send_with_header)
        finally:
            elapsed_ms = int((time.perf_counter() - started) * 1000)
            code = status["code"]
            # 只记录"值得看"的请求：慢请求与 5xx。全量访问日志交给 uvicorn，
            # 这里补的是 uvicorn 没有的耗时与 correlation ID。
            if elapsed_ms >= SLOW_REQUEST_MS:
                _logger.warning(
                    "慢请求 %s %s %d %dms（阈值 %dms）",
                    method,
                    path,
                    code,
                    elapsed_ms,
                    SLOW_REQUEST_MS,
                )
            elif code >= 500:
                _logger.warning("服务端错误 %s %s %d %dms", method, path, code, elapsed_ms)
            _CURRENT.reset(token)


def install_correlation(app: Any) -> None:
    """安装链路 ID 中间件；越早安装越能覆盖后续中间件与路由。"""
    app.add_middleware(CorrelationMiddleware)
    install_log_filter()


__all__ = [
    "CORRELATION_HEADER",
    "CorrelationFilter",
    "CorrelationMiddleware",
    "RunContext",
    "bind",
    "current",
    "ensure",
    "install_correlation",
    "install_log_filter",
    "is_valid_id",
    "log_extra",
    "new_id",
    "scope",
]
