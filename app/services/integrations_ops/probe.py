"""供应商连接测试：最小请求、GET /models、错误分类与脱敏（不落盘）。"""

from __future__ import annotations

from typing import Any
import json
import time
import urllib.request

from app.services import provider_registry
from app.services.provider_registry import IntegrationError
from app.services.integrations_ops.client import _extract_chat_text, _post_json
from app.services.integrations_ops.config import DEFAULT_TIMEOUT, LOGGER, MAX_RESPONSE_BYTES, invalid_api_key_message, is_valid_api_key
from app.services.integrations_ops.store import load_workspace

PROVIDER_TEST_TIMEOUT = 30

_PROVIDER_TEST_PNG = (
    "data:image/png;base64,"
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJ"
    "AAAADUlEQVR42mP8/x8AAwMCAO+ip1sAAAAASUVORK5CYII="
)

def _get_json(
    url: str,
    api_key: str,
    *,
    timeout: int = DEFAULT_TIMEOUT,
    allow_insecure: bool = False,
) -> dict[str, Any]:
    provider_registry.assert_outbound_url(url, allow_insecure=allow_insecure)
    try:
        request = urllib.request.Request(
            url,
            method="GET",
            headers={
                "Accept": "application/json",
                "Authorization": f"Bearer {api_key}",
            },
        )
    except UnicodeEncodeError as exc:
        raise IntegrationError(invalid_api_key_message()) from exc
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read(MAX_RESPONSE_BYTES)
    except urllib.error.HTTPError as exc:
        error = IntegrationError(f"模型服务返回 HTTP {exc.code}")
        error.status_code = exc.code  # type: ignore[attr-defined]
        raise error from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        LOGGER.warning("模型服务连接失败：%s", type(exc).__name__, exc_info=True)
        raise IntegrationError(f"模型服务连接失败：{type(exc).__name__}") from exc
    try:
        data = json.loads(raw.decode("utf-8"))
    except ValueError as exc:
        raise IntegrationError("模型服务返回的不是 JSON") from exc
    return data if isinstance(data, dict) else {"items": data}

def _test_error_code(exc: BaseException) -> str:
    status = getattr(exc, "status_code", None)
    if status in (401, 403):
        return "auth"
    if status == 404:
        return "model"
    if status == 429:
        return "rate_limit"
    if isinstance(status, int) and 300 <= status < 400:
        return "base_url"
    text = str(exc)
    if "暂未支持" in text:
        return "unsupported_protocol"
    if any(token in text for token in ("接口地址", "内网", "元数据", "解析", "重定向")):
        return "base_url"
    if "TimeoutError" in text or "超时" in text:
        return "timeout"
    if "URLError" in text or "连接失败" in text:
        return "base_url"
    return "http"

def _test_error_message(exc: BaseException) -> str:
    status = getattr(exc, "status_code", None)
    if status in (401, 403):
        return f"API Key 无效或没有权限（HTTP {status}）"
    if status == 404:
        return "模型或接口不存在（HTTP 404），请检查模型与服务商"
    if status == 429:
        return "请求过于频繁或额度已用尽（HTTP 429）"
    if isinstance(status, int) and 300 <= status < 400:
        return "接口地址发生重定向，已拒绝跟随；请直接填写最终地址"
    if status:
        return f"模型服务返回 HTTP {status}"
    code = _test_error_code(exc)
    text = str(exc)
    if code == "unsupported_protocol":
        return text
    if code == "base_url":
        return text if "接口地址" in text else "无法连接服务商接口，请检查接口地址与网络"
    if code == "timeout":
        return "连接超时，请检查网络或接口地址"
    return "模型服务调用失败，请检查服务商配置"

def _safe_model(value: Any) -> str:
    """日志/回显用的模型名：去掉换行与控制字符，截断 80。"""
    clean = "".join(
        " " if ord(ch) < 32 else ch for ch in str(value or "")
    )
    return " ".join(clean.split())[:80]

def _stored_key(kind: str) -> str:
    provider = load_workspace()["providers"][kind]
    return str(provider.get("api_key") or "").strip() or provider_registry.env_key(kind)

def test_provider(
    kind: str,
    preset: str,
    model: str,
    api_key: str = "",
    base_url: str = "",
    allow_insecure: bool = False,
) -> dict[str, Any]:
    """测试连接：不落盘、不记 key/响应体；失败也返回 200 结构。"""
    started = time.perf_counter()

    def failure(code: str, message: str) -> dict[str, Any]:
        return {
            "ok": False,
            "code": code,
            "message": message,
            "latency_ms": int((time.perf_counter() - started) * 1000),
        }

    try:
        selection = provider_registry.validate_selection(
            kind, preset, model, base_url, allow_insecure
        )
    except IntegrationError as exc:
        text = str(exc)
        return failure("base_url" if "接口地址" in text else "model", text)
    key = (api_key or "").strip() or _stored_key(kind)
    if not key:
        return failure("auth", "请先填写该服务商的 API Key")
    if not is_valid_api_key(key):
        return failure("auth", invalid_api_key_message())
    try:
        if kind == "image":
            _get_json(
                provider_registry.models_url(selection["base_url"]),
                key,
                timeout=PROVIDER_TEST_TIMEOUT,
                allow_insecure=allow_insecure,
            )
            return {
                "ok": True,
                "code": "",
                "message": "",
                "latency_ms": int((time.perf_counter() - started) * 1000),
                "model_echo": _safe_model(selection["model"]),
                "sample": "",
            }
        if kind == "vlm":
            messages: list[dict[str, Any]] = [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "ping"},
                        {
                            "type": "image_url",
                            "image_url": {"url": _PROVIDER_TEST_PNG},
                        },
                    ],
                }
            ]
        else:
            messages = [{"role": "user", "content": "ping"}]
        data = _post_json(
            provider_registry.chat_url(selection["base_url"], selection["protocol"]),
            {"model": selection["model"], "messages": messages, "max_tokens": 1},
            key,
            timeout=PROVIDER_TEST_TIMEOUT,
            allow_insecure=allow_insecure,
        )
        try:
            sample = _extract_chat_text(data)
        except IntegrationError:
            sample = ""
        return {
            "ok": True,
            "code": "",
            "message": "",
            "latency_ms": int((time.perf_counter() - started) * 1000),
            "model_echo": _safe_model(str(data.get("model") or selection["model"])),
            "sample": sample[:80],
        }
    except (IntegrationError, TimeoutError, OSError, urllib.error.URLError) as exc:
        LOGGER.info(
            "供应商连接测试失败：kind=%s preset=%s model=%s code=%s",
            kind,
            _safe_model(selection.get("preset")),
            _safe_model(selection.get("model")),
            _test_error_code(exc),
        )
        return failure(_test_error_code(exc), _test_error_message(exc))
