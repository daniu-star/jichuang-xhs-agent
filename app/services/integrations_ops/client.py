"""真实调用面：provider_config 解析、POST JSON、chat/completions 与用量记账。"""

from __future__ import annotations

from typing import Any
import json
import re
import time
import urllib.request

from app.services import provider_registry
from app.services.provider_registry import IntegrationError
from app.services.integrations_ops.config import DEFAULT_TIMEOUT, LOGGER, MAX_RESPONSE_BYTES, PROVIDER_KINDS, PROVIDER_LABELS, invalid_api_key_message, is_valid_api_key
from app.services.integrations_ops.store import load_workspace

def _redact_detail(raw: str, limit: int = 120) -> str:
    """上游错误响应体的日志形态：打码密钥、压平换行、截断（不对外）。"""
    text = " ".join(str(raw or "").replace("\r", " ").replace("\n", " ").split())
    for pattern, replacement in (
        (r"sk-[A-Za-z0-9._-]{6,}", "sk-***"),
        (r"(Bearer\\s+)[A-Za-z0-9._-]{6,}", r"\1***"),
    ):
        text = re.sub(pattern, replacement, text)
    return text[:limit]

def provider_config(kind: str) -> dict[str, Any]:
    """返回某类模型最终生效的配置（已校验可用）。"""
    if kind not in PROVIDER_KINDS:
        raise IntegrationError("未知的模型类型")
    provider = load_workspace()["providers"][kind]
    runtime = provider_registry.resolve(kind, config=provider)
    if not provider.get("enabled") or not runtime.get("api_key"):
        raise IntegrationError(f"{PROVIDER_LABELS[kind]} 尚未启用")
    if not is_valid_api_key(str(runtime.get("api_key") or "")):
        raise IntegrationError(invalid_api_key_message())
    merged = dict(provider)
    merged.update(runtime)
    merged["size"] = provider.get("size") or ""
    merged["enabled"] = True
    return merged

def _post_json(
    url: str,
    payload: dict[str, Any],
    api_key: str,
    *,
    timeout: int = DEFAULT_TIMEOUT,
    allow_insecure: bool = False,
) -> dict[str, Any]:
    provider_registry.assert_outbound_url(url, allow_insecure=allow_insecure)
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    try:
        request = urllib.request.Request(
            url,
            data=body,
            method="POST",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
            },
        )
    except UnicodeEncodeError as exc:
        raise IntegrationError(invalid_api_key_message()) from exc
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read(MAX_RESPONSE_BYTES)
    except urllib.error.HTTPError as exc:
        detail = ""
        try:
            detail = exc.read(600).decode("utf-8", "replace")
        except (OSError, ValueError):  # 响应体不可读时只保留状态码
            pass
        # 上游响应体只在 DEBUG 日志里记录脱敏截断版，不进异常文案/前端。
        if detail:
            LOGGER.debug(
                "上游错误响应（HTTP %s）：%s", exc.code, _redact_detail(detail)
            )
        error = IntegrationError(_http_error_message(exc.code))
        error.status_code = exc.code  # type: ignore[attr-defined]
        raise error from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        # R14：异常原文可能含本机路径/目标 URL/代理配置，对外只给类型名，原文进日志。
        LOGGER.warning("模型服务连接失败：%s", type(exc).__name__, exc_info=True)
        raise IntegrationError(f"模型服务连接失败：{type(exc).__name__}") from exc
    try:
        data = json.loads(raw.decode("utf-8"))
    except ValueError as exc:
        raise IntegrationError("模型服务返回的不是 JSON") from exc
    if not isinstance(data, dict):
        raise IntegrationError("模型服务返回结构异常")
    return data

def _http_error_message(status: int) -> str:
    if isinstance(status, int) and 300 <= status < 400:
        return "接口地址发生重定向，已拒绝跟随；请直接填写最终地址"
    if status == 401 or status == 403:
        return f"模型服务鉴权失败（HTTP {status}）"
    if status == 429:
        return "模型服务限流或额度不足（HTTP 429）"
    return f"模型服务返回 HTTP {status}"

def _chat_url(provider: dict[str, Any]) -> str:
    base = provider["base_url"].rstrip("/")
    if base.endswith("/chat/completions"):
        return base
    return base + "/chat/completions"

def _images_url(provider: dict[str, Any]) -> str:
    base = provider["base_url"].rstrip("/")
    if base.endswith("/images/generations"):
        return base
    return base + "/images/generations"

def _extract_chat_text(data: dict[str, Any]) -> str:
    choices = data.get("choices") or []
    if not choices:
        raise IntegrationError("模型没有返回 choices")
    message = (choices[0] or {}).get("message") or {}
    content = message.get("content")
    if isinstance(content, list):
        return "".join(
            str(part.get("text") or "") for part in content if isinstance(part, dict)
        ).strip()
    return str(content or "").strip()

def _record_usage(
    operation: str,
    *,
    provider: str = "360",
    model: str = "",
    job_id: int | None = None,
    images: int = 0,
    tokens_in: int = 0,
    tokens_out: int = 0,
    latency_ms: int = 0,
    retry: int = 0,
) -> None:
    """把一次外部调用写入用量台账；台账失败不能影响主流程。"""
    try:
        from app.services import usage_events

        usage_events.record(
            provider,
            model,
            operation,
            job_id=job_id,
            images=images,
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            latency_ms=latency_ms,
            retry=retry,
        )
    except Exception:  # pragma: no cover - 台账只做旁路观测
        LOGGER.debug("写入 usage_events 失败", exc_info=True)

def chat_json(
    kind: str,
    messages: list[dict[str, Any]],
    *,
    temperature: float = 0.4,
    timeout: int = DEFAULT_TIMEOUT,
    model: str | None = None,
    job_id: int | None = None,
    operation: str = "",
) -> dict[str, Any]:
    provider = provider_config(kind)
    runtime = provider_registry.resolve(kind, config=provider)
    actual_model = (model or "").strip() or str(runtime.get("model") or "")
    started = time.perf_counter()
    data = _post_json(
        provider_registry.chat_url(
            str(runtime.get("base_url") or ""),
            str(runtime.get("protocol") or ""),
        ),
        {
            "model": actual_model,
            "messages": messages,
            "temperature": temperature,
        },
        str(runtime.get("api_key") or ""),
        timeout=timeout,
        allow_insecure=bool(provider.get("allow_insecure")),
    )
    text = _extract_chat_text(data)
    if not text:
        raise IntegrationError("模型返回了空内容")
    usage = data.get("usage") or {}
    tokens_in = int(usage.get("prompt_tokens") or usage.get("input_tokens") or 0)
    tokens_out = int(usage.get("completion_tokens") or usage.get("output_tokens") or 0)
    _record_usage(
        operation or f"chat:{kind}",
        model=actual_model,
        job_id=job_id,
        tokens_in=tokens_in,
        tokens_out=tokens_out,
        latency_ms=int((time.perf_counter() - started) * 1000),
    )
    return {"text": text, "raw_usage": usage, "model": actual_model}
