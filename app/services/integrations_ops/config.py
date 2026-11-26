"""workspace v3 常量与结构：路径、预设默认值、v1/v2→v3 结构 coerce 与合并。"""

from __future__ import annotations

from typing import Any
import json
import logging
import os
import re

from app.config import settings
from app.services import provider_registry

LOGGER = logging.getLogger("app.services.integrations")

WORKSPACE_FILE = settings.data_dir / "workspace.json"

CREATOR_COOKIE_FILE = settings.data_dir / "creator_cookie.txt"

PROVIDER_KINDS = ("llm", "vlm", "image")

PROVIDER_LABELS = {
    "llm": "文案 LLM",
    "vlm": "图片理解 VLM",
    "image": "配图生成",
}

# 旧版统一网关地址（默认 https）：v1/v2 兼容与「统一 Key」分支使用；
# 仅逃生口 JICHUANG_ALLOW_INSECURE_LEGACY_HTTP=1 时才允许内网 http。
API_BASE_URL = provider_registry.LEGACY_BASE_URL

MODEL_DEFAULTS = {
    # image 2.6 在 360 网关会偶发转到无权限的 Azure 上游（11137/Forbidden），
    # 默认改用实测可用的 sunburst；2.6 只作为最后兜底，并保留真实错误。
    "image": "openai/gpt-image-2.5-sunburst",
    "vlm": "google/gemini-3.8-flash",
    "llm": "bytedance/doubao-seed-2-1-pro",
}

IMAGE_FALLBACKS = (
    "openai/gpt-image-2.5-flare",
    "microsoft/mai-image-2.6",
)

MAX_IMAGE_BYTES = 12 * 1024 * 1024

MAX_RESPONSE_BYTES = 64 * 1024 * 1024

DEFAULT_TIMEOUT = 120

# 集成错误定义在 provider_registry（错误分类与注册表放一起）；这里只 re-export，
# 避免出现两个 IntegrationError 导致调用方 except 失效。

_API_KEY_RE = re.compile(r"^[\x21-\x7e]{4,800}$")

def is_valid_api_key(value: str) -> bool:
    """API Key 必须是可放进 HTTP Header 的可见 ASCII 字符。

    360/OpenAI 兼容网关使用 ``Authorization: Bearer <key>``，中文、空格、
    省略号或掩码都会在构造请求时失败；这里提前给出可操作的错误。
    """
    clean = (value or "").strip()
    return bool(clean and _API_KEY_RE.fullmatch(clean))

def invalid_api_key_message() -> str:
    return "API Key 只能包含英文、数字和符号，不能包含中文、空格或掩码；请重新粘贴 360 控制台生成的 Key"

def _empty_provider(kind: str = "image") -> dict[str, Any]:
    preset = provider_registry.DEFAULT_PRESET
    return {
        "preset": preset,
        "protocol": provider_registry.protocol_for(preset, kind),
        "base_url": provider_registry.PRESETS[preset]["base_url"],
        "api_key": "",
        "model": MODEL_DEFAULTS.get(kind, ""),
        "size": "1024x1536" if kind == "image" else "",
        "timeout_s": DEFAULT_TIMEOUT,
        "enabled": False,
        "allow_insecure": False,
        "last_test": None,
    }

def _default_workspace() -> dict[str, Any]:
    return {
        "version": 3,
        "api_key": "",
        "account_style": {
            "industry": "",
            "domain": "",
            "tone": "",
            "visual_style": "",
            "audience": "",
        },
        "current_account_id": "default",
        "collection_account_key": "",
        "default_publish_account_key": "",
        "providers": {kind: _empty_provider(kind) for kind in PROVIDER_KINDS},
    }

def _coerce_provider(kind: str, raw: dict[str, Any] | None) -> dict[str, Any]:
    """把存储里的 provider 片段收敛成完整结构；只补默认值，不校验预设模型。"""
    provider = _empty_provider(kind)
    if isinstance(raw, dict):
        for key in (
            "preset",
            "protocol",
            "base_url",
            "api_key",
            "model",
            "size",
            "timeout_s",
            "enabled",
            "allow_insecure",
            "last_test",
        ):
            if key in raw:
                provider[key] = raw[key]
    preset = str(provider.get("preset") or "").strip()
    if preset not in provider_registry.PRESETS:
        preset = provider_registry.DEFAULT_PRESET
    provider["preset"] = preset
    provider["protocol"] = str(
        provider.get("protocol") or provider_registry.protocol_for(preset, kind)
    )
    provider["base_url"] = str(
        provider.get("base_url")
        or provider_registry.PRESETS[preset]["base_url"]
        or API_BASE_URL
    )
    provider["model"] = str(provider.get("model") or MODEL_DEFAULTS.get(kind, ""))
    provider["api_key"] = str(provider.get("api_key") or "")
    provider["size"] = str(
        provider.get("size") or ("1024x1536" if kind == "image" else "")
    )
    provider["timeout_s"] = provider_registry._clamp_timeout(provider.get("timeout_s"))
    provider["enabled"] = bool(provider.get("enabled"))
    provider["allow_insecure"] = bool(provider.get("allow_insecure"))
    provider["last_test"] = (
        provider.get("last_test")
        if isinstance(provider.get("last_test"), dict)
        else None
    )
    return provider

def _merge(base: dict[str, Any], incoming: dict[str, Any]) -> dict[str, Any]:
    result = json.loads(json.dumps(base))
    for key, value in (incoming or {}).items():
        if key == "providers" and isinstance(value, dict):
            for kind, provider in value.items():
                if kind in PROVIDER_KINDS and isinstance(provider, dict):
                    result["providers"][kind].update(provider)
        elif key == "account_style" and isinstance(value, dict):
            result["account_style"].update(value)
        elif key == "current_account_id" and isinstance(value, str):
            result["current_account_id"] = value.strip()[:48] or "default"
        elif key in result and not isinstance(value, dict):
            result[key] = value
    return result

def _workspace_key(data: dict[str, Any]) -> str:
    key = str(data.get("api_key") or "").strip()
    if key:
        return key
    for kind in ("image", "vlm", "llm"):
        key = str(data["providers"][kind].get("api_key") or "").strip()
        if key:
            return key
    return (
        os.getenv("JICHUANG_360_API_KEY", "").strip()
        or os.getenv("JICHUANG_IMAGE_API_KEY", "").strip()
    )
