"""workspace 持久化与对外视图：读（含内存迁移）/写（DPAPI+0600）/public/update/reset。"""

from __future__ import annotations

from typing import Any
import json
import os
import tempfile
import threading
import time

from app.services import provider_registry, secret_store
from app.services.provider_registry import IntegrationError
from app.services.integrations_ops.config import API_BASE_URL, CREATOR_COOKIE_FILE, MODEL_DEFAULTS, PROVIDER_KINDS, PROVIDER_LABELS, WORKSPACE_FILE, _coerce_provider, _default_workspace, _merge, _workspace_key, invalid_api_key_message, is_valid_api_key

_WRITE_LOCK = threading.Lock()

CORRUPT_SUFFIX = ".corrupt-"

def _legacy_base_url_for(kind: str) -> str:
    """v1/v2 与统一 Key 分支：经 validate_selection 生成旧网关地址（默认 https）。

    旧版 http 地址只在逃生口 ``JICHUANG_ALLOW_INSECURE_LEGACY_HTTP=1`` 下启用；
    这里用预设里第一个模型做种子，只取回校验后的 base_url，避免换 env 模型导致误判。
    """
    preset = provider_registry.DEFAULT_PRESET
    models = provider_registry.preset_models(preset, kind)
    seed_model = models[0] if models else MODEL_DEFAULTS.get(kind, "")
    selection = provider_registry.validate_selection(
        kind,
        preset,
        seed_model,
        provider_registry.legacy_base_url(),
        allow_insecure=provider_registry.allow_insecure_legacy_http(),
        resolve_host=False,
    )
    return selection["base_url"]


def _quarantine_corrupt(workspace_file) -> None:
    """损坏的 workspace 先改名备份再重建，避免用户配置被静默覆盖。"""
    timestamp = time.strftime("%Y%m%d-%H%M%S")
    backup = workspace_file.with_name(
        workspace_file.name + CORRUPT_SUFFIX + timestamp
    )
    try:
        workspace_file.replace(backup)
    except OSError:
        return
    from app.services.integrations_ops.config import LOGGER

    LOGGER.warning("工作区配置损坏，已备份到 %s 并重建默认配置", backup.name)

def load_workspace() -> dict[str, Any]:
    """读取工作区配置；v1/v2 只在内存升级为 v3，不写盘（别人可能在运行）。"""
    from app.services.integrations_ops.config import LOGGER

    data = _default_workspace()
    stored_version = 0
    stored: dict[str, Any] = {}
    raw_providers: dict[str, Any] = {}
    if WORKSPACE_FILE.exists():
        try:
            loaded = json.loads(WORKSPACE_FILE.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            LOGGER.warning(
                "工作区配置读取失败（%s），保持默认值", type(exc).__name__
            )
            loaded = None
        if isinstance(loaded, dict):
            stored = loaded
            try:
                stored_version = int(loaded.get("version") or 0)
            except (TypeError, ValueError):
                stored_version = 0
            data = _merge(data, loaded)
            if not isinstance(data.get("providers"), dict):
                # 畸形文件（providers 不是对象）不能污染内存结构，按默认重建。
                data["providers"] = _default_workspace()["providers"]
            if isinstance(loaded.get("providers"), dict):
                raw_providers = loaded["providers"]
        elif loaded is not None:
            LOGGER.warning("工作区配置结构异常（%s），已隔离", type(loaded).__name__)
            _quarantine_corrupt(WORKSPACE_FILE)
        elif WORKSPACE_FILE.exists():
            _quarantine_corrupt(WORKSPACE_FILE)
    data["api_key"] = secret_store.unprotect(str(data.get("api_key") or ""))
    stored_unified = str(data.get("api_key") or "").strip()
    for kind in PROVIDER_KINDS:
        raw = raw_providers.get(kind)
        provider = _coerce_provider(kind, raw)
        provider["api_key"] = secret_store.unprotect(str(provider.get("api_key") or ""))
        provider["key_source"] = "user" if provider["api_key"] else "none"
        data["providers"][kind] = provider
    if stored_version and stored_version < 3:
        # v1/v2 内存升级：统一 key + 旧网关（默认 https，逃生口见 _legacy_base_url_for）。
        unified_key = _workspace_key(data)
        managed = bool(unified_key) and not (
            stored_unified
            or any(str(data["providers"][k].get("api_key") or "").strip() for k in PROVIDER_KINDS)
        )
        for kind in PROVIDER_KINDS:
            provider = data["providers"][kind]
            provider["preset"] = provider_registry.DEFAULT_PRESET
            provider["protocol"] = provider_registry.protocol_for(
                provider_registry.DEFAULT_PRESET, kind
            )
            provider["api_key"] = unified_key
            provider["key_source"] = "managed" if managed else ("user" if unified_key else "none")
            provider["base_url"] = _legacy_base_url_for(kind)
            provider["model"] = os.getenv(
                f"JICHUANG_360_{kind.upper()}_MODEL", MODEL_DEFAULTS[kind]
            ).strip()
            provider["enabled"] = bool(unified_key)
            provider["last_test"] = None
        data["api_key"] = unified_key
        return data
    # v3（或还没有配置文件）：保留每个 kind 自己的 base_url/model/preset；
    # 顶层 api_key 只作统一兜底（不再是「任意 kind 的 key 都算统一」）。
    for kind in PROVIDER_KINDS:
        provider = data["providers"][kind]
        if not provider.get("api_key") and stored_unified:
            provider["api_key"] = stored_unified
            provider["enabled"] = True
        elif not provider.get("api_key"):
            env_key = provider_registry.env_key(kind)
            if env_key:
                provider["api_key"] = env_key
                provider["key_source"] = "managed"
                provider["enabled"] = True
        if stored_version == 0:
            provider["enabled"] = bool(provider.get("api_key"))
    data["api_key"] = stored_unified
    return data

def _write_workspace(data: dict[str, Any]) -> None:
    stored = json.loads(json.dumps(data, ensure_ascii=False))
    stored["version"] = 3
    if stored.get("api_key"):
        stored["api_key"] = secret_store.protect(str(stored["api_key"]))
    for kind in PROVIDER_KINDS:
        provider = _coerce_provider(kind, (stored.get("providers") or {}).get(kind))
        if provider.get("api_key"):
            provider["api_key"] = secret_store.protect(str(provider["api_key"]))
        provider["last_test"] = (
            provider.get("last_test")
            if isinstance(provider.get("last_test"), dict)
            else None
        )
        stored.setdefault("providers", {})[kind] = provider
    payload = json.dumps(stored, ensure_ascii=False, indent=2)
    with _WRITE_LOCK:
        WORKSPACE_FILE.parent.mkdir(parents=True, exist_ok=True)
        for attempt in range(3):
            temp_name = ""
            handle, temp_name = tempfile.mkstemp(
                prefix="workspace.",
                suffix=".tmp",
                dir=str(WORKSPACE_FILE.parent),
            )
            try:
                os.close(handle)
                with open(temp_name, "w", encoding="utf-8") as stream:
                    stream.write(payload)
                try:
                    os.chmod(temp_name, 0o600)
                except OSError:
                    pass
                os.replace(temp_name, WORKSPACE_FILE)
                return
            except OSError as exc:
                try:
                    os.unlink(temp_name)
                except OSError:
                    pass
                if attempt == 2:
                    raise
                time.sleep(0.05 * (attempt + 1))
                if exc.errno is None:
                    raise

def mask_key(value: str) -> str:
    return provider_registry.mask_key(value)

def _key_source(provider: dict[str, Any]) -> str:
    marker = str(provider.get("key_source") or "").strip()
    if marker:
        return marker
    if str(provider.get("api_key") or "").strip():
        return "user"
    if os.getenv("JICHUANG_360_API_KEY", "").strip() or os.getenv(
        "JICHUANG_IMAGE_API_KEY", ""
    ).strip():
        return "managed"
    return "none"

def public_workspace() -> dict[str, Any]:
    data = load_workspace()
    stored_unified = str(data.get("api_key") or "").strip()
    unified_key = stored_unified or os.getenv("JICHUANG_360_API_KEY", "").strip() or os.getenv(
        "JICHUANG_IMAGE_API_KEY", ""
    ).strip()
    key_valid = is_valid_api_key(unified_key)
    providers: dict[str, Any] = {}
    any_configured = False
    for kind in PROVIDER_KINDS:
        provider = data["providers"][kind]
        provider_key = str(provider.get("api_key") or "").strip()
        provider_valid = is_valid_api_key(provider_key)
        source = _key_source(provider)
        managed = source == "managed"
        configured = bool(provider.get("enabled")) and provider_valid
        any_configured = any_configured or configured
        providers[kind] = {
            "label": PROVIDER_LABELS[kind],
            "preset": provider.get("preset") or provider_registry.DEFAULT_PRESET,
            "protocol": provider.get("protocol")
            or provider_registry.protocol_for(
                str(provider.get("preset") or provider_registry.DEFAULT_PRESET), kind
            ),
            "base_url": provider["base_url"],
            "model": provider["model"],
            "size": provider["size"],
            "timeout_s": provider["timeout_s"],
            "enabled": bool(provider["enabled"]),
            "allow_insecure": bool(provider.get("allow_insecure")),
            "configured": configured,
            "api_key_set": bool(provider_key),
            "api_key_valid": None if managed else provider_valid,
            "api_key_hint": "（由平台提供）" if managed else mask_key(provider_key),
            "key_set": bool(provider_key),
            "key_valid": None if managed else provider_valid,
            "key_hint": "（由平台提供）" if managed else mask_key(provider_key),
            "key_source": source,
            "last_test": provider.get("last_test"),
        }
    managed_unified = bool(unified_key) and not stored_unified
    return {
        "version": 3,
        "account_style": data["account_style"],
        "current_account_id": str(data.get("current_account_id") or "default"),
        "collection_account_key": str(data.get("collection_account_key") or ""),
        "default_publish_account_key": str(
            data.get("default_publish_account_key") or ""
        ),
        "providers": providers,
        "catalog": provider_registry.catalog(),
        "api_key_set": bool(unified_key),
        "api_key_valid": None if managed_unified else key_valid,
        "needs_key_fix": (not managed_unified) and bool(unified_key) and not key_valid,
        "api_key_hint": "（由平台提供）" if managed_unified else mask_key(unified_key),
        "key_source": "user" if stored_unified else (
            "managed" if unified_key else "none"
        ),
        "configured": any_configured,
        "onboarding_required": not any_configured,
        "base_url": provider_registry.legacy_base_url(),
        "models": dict(MODEL_DEFAULTS),
    }

def update_workspace(payload: dict[str, Any]) -> dict[str, Any]:
    data = load_workspace()
    incoming_keys: list[str] = []
    raw_key = str(payload.get("api_key") or "").strip()
    if raw_key and not raw_key.startswith("••••"):
        incoming_keys.append(raw_key)
    providers = payload.get("providers")
    if isinstance(providers, dict):
        for kind, incoming in providers.items():
            if kind not in PROVIDER_KINDS or not isinstance(incoming, dict):
                continue
            provider_key = str(incoming.get("api_key") or "").strip()
            if provider_key and not provider_key.startswith("••••"):
                incoming_keys.append(provider_key)
    for candidate in incoming_keys:
        if not is_valid_api_key(candidate):
            raise IntegrationError(invalid_api_key_message())

    current_account_id = payload.get("current_account_id")
    if isinstance(current_account_id, str) and current_account_id.strip():
        data["current_account_id"] = current_account_id.strip()[:48]

    for key in ("collection_account_key", "default_publish_account_key"):
        value = payload.get(key)
        if isinstance(value, str):
            data[key] = value.strip()[:80]

    style = payload.get("account_style")
    if isinstance(style, dict):
        for key in ("industry", "domain", "tone", "visual_style", "audience"):
            if key in style:
                data["account_style"][key] = str(style[key]).strip()[:200]

    explicit_legacy_key = bool(raw_key and not raw_key.startswith("••••"))
    if explicit_legacy_key:
        data["api_key"] = raw_key[:800]

    explicit_preset = False
    if isinstance(providers, dict):
        for kind, incoming in providers.items():
            if kind not in PROVIDER_KINDS or not isinstance(incoming, dict):
                continue
            provider = data["providers"][kind]
            preset_in = str(incoming.get("preset") or "").strip()[:40]
            new_key = str(incoming.get("api_key") or "").strip()
            if new_key.startswith("••••"):
                new_key = ""
            clear_key = bool(incoming.get("clear_key") or incoming.get("clear_api_key"))
            allow_insecure = bool(incoming.get("allow_insecure"))
            if preset_in:
                explicit_preset = True
                model = str(
                    incoming.get("model") or provider.get("model") or ""
                ).strip()[:200]
                selection = provider_registry.validate_selection(
                    kind,
                    preset_in,
                    model,
                    str(incoming.get("base_url") or "").strip()[:400],
                    allow_insecure,
                )
                provider.update(selection)
            else:
                base = str(
                    incoming.get("base_url") or provider.get("base_url") or ""
                ).strip()[:400]
                model = str(
                    incoming.get("model") or provider.get("model") or ""
                ).strip()[:200]
                provider["allow_insecure"] = allow_insecure
                if base:
                    provider_registry.validate_selection(
                        kind, "custom", model, base, allow_insecure
                    )
                    provider.update(
                        {
                            "preset": "custom",
                            "protocol": provider_registry.protocol_for("custom", kind),
                            "base_url": base,
                            "model": model,
                        }
                    )
            if "enabled" in incoming:
                provider["enabled"] = bool(incoming.get("enabled"))
            elif not provider.get("enabled"):
                provider["enabled"] = True
            if "size" in incoming:
                provider["size"] = str(incoming["size"]).strip()[:40]
            if "timeout_s" in incoming:
                provider["timeout_s"] = provider_registry.clamp_timeout(
                    incoming["timeout_s"]
                )
            if clear_key:
                provider["api_key"] = ""
            elif new_key:
                provider["api_key"] = new_key[:800]
            provider["last_test"] = None

    if explicit_legacy_key and not explicit_preset:
        # 旧「一个 360 Key 用到底」语义：三类统一；旧网关地址由 registry 生成。
        unified = str(data.get("api_key") or "").strip()
        valid = is_valid_api_key(unified)
        for kind in PROVIDER_KINDS:
            provider = data["providers"][kind]
            provider["preset"] = provider_registry.DEFAULT_PRESET
            provider["protocol"] = provider_registry.protocol_for(
                provider_registry.DEFAULT_PRESET, kind
            )
            provider["api_key"] = unified
            provider["base_url"] = _legacy_base_url_for(kind)
            provider["model"] = os.getenv(
                f"JICHUANG_360_{kind.upper()}_MODEL", MODEL_DEFAULTS[kind]
            ).strip()
            provider["enabled"] = valid
            provider["last_test"] = None
    _write_workspace(data)
    return public_workspace()

def reset_workspace_for_tests() -> None:
    """测试专用：清空配置；不触碰真实用户数据目录之外的文件。"""
    for path in (WORKSPACE_FILE, CREATOR_COOKIE_FILE):
        try:
            path.unlink()
        except FileNotFoundError:
            pass
