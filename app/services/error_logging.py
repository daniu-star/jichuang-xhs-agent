"""宽泛异常兜底记录（R14 B 维）。

只记录「动作 + 异常类型」，不写异常原文、路径或凭据，避免把 PII / 令牌写进日志。
"""
from __future__ import annotations

import logging

LOGGER = logging.getLogger("app.services.error_logging")


def _log_suppressed_error(action: str, exc: BaseException | None = None) -> None:
    """记录一次被宽泛捕获吞掉、且只影响可选能力的非致命异常。"""
    LOGGER.debug(
        "已忽略非致命异常：%s（%s）",
        action,
        type(exc).__name__ if exc is not None else "Unknown",
    )
