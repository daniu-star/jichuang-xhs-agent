"""连接器错误类型。"""

from __future__ import annotations

from typing import Any

from app.services.collection import FAILURE_CLASSES, FATAL_FAILURE_CLASSES

class ConnectorError(RuntimeError):
    """只读连接器失败。

    `category` 与 `app.services.collection.FAILURE_CLASSES` 的六类对齐；
    登录失效、验证码、结构变化会带 `stopped_reason`，调用方必须立即停止，
    不允许对同一账号继续发起请求。
    """

    def __init__(
        self,
        message: str,
        *,
        category: str = "unknown",
        stage: str = "",
        stopped_reason: str = "",
        detail: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.category = category if category in FAILURE_CLASSES else "unknown"
        self.stage = stage
        self.detail = dict(detail or {})
        self.retryable = self.category == "network"
        self.stopped_reason = stopped_reason or (
            f"{self.category}: {message}"
            if self.category in FATAL_FAILURE_CLASSES
            else ""
        )
