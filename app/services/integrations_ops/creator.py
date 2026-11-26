"""创作者 Cookie 的存取与状态。"""

from __future__ import annotations

from typing import Any

from app.services import secret_store
from app.services.provider_registry import IntegrationError
from app.services.integrations_ops.config import CREATOR_COOKIE_FILE, LOGGER

def save_creator_cookie(raw: str) -> dict[str, Any]:
    cookie = (raw or "").strip()
    if not cookie:
        raise IntegrationError("Cookie 不能为空")
    if len(cookie) > 200_000:
        raise IntegrationError("Cookie 过长")
    try:
        # 与发布 Cookie 同一套本机保护：DPAPI 密文落盘，加密失败即中断，
        # 绝不降级写明文。
        secret_store.write_secret_text(CREATOR_COOKIE_FILE, cookie)
    except secret_store.SecretStoreError as exc:
        # R14：DPAPI/路径错误原文不外发，只给类型名。
        LOGGER.warning("创作者 Cookie 加密保存失败：%s", type(exc).__name__, exc_info=True)
        raise IntegrationError(f"创作者 Cookie 加密保存失败：{type(exc).__name__}") from exc
    return creator_status()

def creator_cookie() -> str:
    # 兼容历史明文文件；读到明文时就地加密重写（best-effort，失败不影响读取）。
    return secret_store.read_secret_text(CREATOR_COOKIE_FILE)

def creator_status() -> dict[str, Any]:
    cookie = creator_cookie()
    state = secret_store.secret_text_state(CREATOR_COOKIE_FILE)
    needs_reauth = state == secret_store.STATE_UNDECRYPTABLE
    if needs_reauth:
        message = "登录态需要重新扫码（本机凭证换用户或机器后无法解密）"
    elif cookie:
        message = "创作者 Cookie 已配置"
    else:
        message = "尚未配置创作者平台 Cookie，无法读取创作者数据"
    return {
        "configured": bool(cookie),
        "source": "creator_cookie",
        "cookie_state": state,
        "needs_reauth": needs_reauth,
        "message": message,
    }
