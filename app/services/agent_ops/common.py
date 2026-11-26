"""app.services.agent_ops.common：agent.py 拆分实现（R14 纯搬移）。"""

from __future__ import annotations

from typing import Any, Callable
import re
import logging

LOGGER = logging.getLogger("app.services.agent")


def _short(text: str, length: int = 34) -> str:
    text = re.sub(r"\s+", " ", text or "").strip(" ，。；：")
    return text[:length] or "你的核心主题"


def _topic_score(index: int, has_evidence: bool, has_profile: bool) -> float:
    base = 78 - index * 3
    return float(min(95, base + (7 if has_evidence else 0) + (5 if has_profile else 0)))


def _current_account_id() -> str:
    from app.services import owner_accounts

    try:
        return owner_accounts.current_account_id()
    except Exception as exc:  # noqa: BLE001 - 账号表未迁移时保持旧行为
        LOGGER.debug("读取当前账号失败，回退 default：%s", type(exc).__name__, exc_info=True)
        return "default"


def _report_progress(
    progress: Callable[[int, str], None] | None, percent: int, message: str
) -> None:
    if progress is None:
        return
    try:
        progress(percent, message)
    except Exception:  # noqa: BLE001 - 进度回调失败不能中断真正生成
        LOGGER.debug("选题进度回调失败", exc_info=True)
