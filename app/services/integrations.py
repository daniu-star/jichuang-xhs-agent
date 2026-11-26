"""本机工作区配置：账号风格、模型 Provider、创作者 Cookie。

原则：
- 只写本机 ``data/`` 目录，绝不返回明文 API Key / Cookie；
- 没有配置时返回明确的 ``configured=false``，不伪造数据；
- 外部调用只允许 http(s)，超时、响应大小和错误信息都做边界处理。
"""

from __future__ import annotations

import base64
import io
import json
import logging
import mimetypes
import os
import re
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Iterable

from app.config import settings
from app.services import secret_store
from app.services.error_logging import _log_suppressed_error

LOGGER = logging.getLogger(__name__)

WORKSPACE_FILE = settings.data_dir / "workspace.json"
CREATOR_COOKIE_FILE = settings.data_dir / "creator_cookie.txt"
PROVIDER_KINDS = ("llm", "vlm", "image")
PROVIDER_LABELS = {
    "llm": "文案 LLM",
    "vlm": "图片理解 VLM",
    "image": "配图生成",
}
API_BASE_URL = "http://api.360.cn/v1"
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


class IntegrationError(RuntimeError):
    """可读的集成错误；前端直接展示 message，不展示堆栈或密钥。"""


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
    return {
        "base_url": API_BASE_URL,
        "api_key": "",
        "model": MODEL_DEFAULTS.get(kind, ""),
        "size": "1024x1536" if kind == "image" else "",
        "enabled": False,
    }


def _default_workspace() -> dict[str, Any]:
    return {
        "version": 2,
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


def load_workspace() -> dict[str, Any]:
    data = _default_workspace()
    if WORKSPACE_FILE.exists():
        try:
            stored = json.loads(WORKSPACE_FILE.read_text(encoding="utf-8"))
            if isinstance(stored, dict):
                data = _merge(data, stored)
        except (OSError, ValueError):
            # 配置损坏时保持默认值；调用方会看到 configured=false，不会猜测密钥。
            pass
    data["api_key"] = secret_store.unprotect(str(data.get("api_key") or ""))
    for kind in PROVIDER_KINDS:
        provider = data.get("providers", {}).get(kind)
        if isinstance(provider, dict):
            provider["api_key"] = secret_store.unprotect(str(provider.get("api_key") or ""))
    unified_key = _workspace_key(data)
    for kind in PROVIDER_KINDS:
        provider = data["providers"][kind]
        provider["api_key"] = unified_key
        provider["base_url"] = API_BASE_URL
        provider["model"] = os.getenv(
            f"JICHUANG_360_{kind.upper()}_MODEL", MODEL_DEFAULTS[kind]
        ).strip()
        provider["enabled"] = bool(unified_key)
    data["api_key"] = unified_key
    return data


def _write_workspace(data: dict[str, Any]) -> None:
    WORKSPACE_FILE.parent.mkdir(parents=True, exist_ok=True)
    stored = json.loads(json.dumps(data, ensure_ascii=False))
    if stored.get("api_key"):
        stored["api_key"] = secret_store.protect(str(stored["api_key"]))
    for kind in PROVIDER_KINDS:
        provider = stored.get("providers", {}).get(kind)
        if isinstance(provider, dict) and provider.get("api_key"):
            provider["api_key"] = secret_store.protect(str(provider["api_key"]))
    temp = WORKSPACE_FILE.with_suffix(".json.tmp")
    temp.write_text(
        json.dumps(stored, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    try:
        os.chmod(temp, 0o600)
    except OSError:
        pass
    temp.replace(WORKSPACE_FILE)


def mask_key(value: str) -> str:
    clean = (value or "").strip()
    if not clean:
        return ""
    if len(clean) <= 8:
        return "••••"
    return f"••••{clean[-4:]}"


def public_workspace() -> dict[str, Any]:
    data = load_workspace()
    unified_key = data["api_key"]
    key_valid = is_valid_api_key(unified_key)
    providers = {}
    for kind in PROVIDER_KINDS:
        provider = data["providers"][kind]
        providers[kind] = {
            "label": PROVIDER_LABELS[kind],
            "base_url": provider["base_url"],
            "model": provider["model"],
            "size": provider["size"],
            "enabled": bool(provider["enabled"]),
            "configured": bool(unified_key) and key_valid,
            "api_key_set": bool(unified_key),
            "api_key_valid": key_valid,
            "api_key_hint": mask_key(unified_key),
        }
    return {
        "account_style": data["account_style"],
        "current_account_id": str(data.get("current_account_id") or "default"),
        "collection_account_key": str(data.get("collection_account_key") or ""),
        "default_publish_account_key": str(data.get("default_publish_account_key") or ""),
        "providers": providers,
        "api_key_set": bool(unified_key),
        "api_key_valid": key_valid,
        "needs_key_fix": bool(unified_key) and not key_valid,
        "api_key_hint": mask_key(unified_key),
        "configured": bool(unified_key) and key_valid,
        "onboarding_required": not (bool(unified_key) and key_valid),
        "base_url": API_BASE_URL,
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

    if raw_key and not raw_key.startswith("••••"):
        data["api_key"] = raw_key[:800]

    if isinstance(providers, dict):
        for kind, incoming in providers.items():
            if kind not in PROVIDER_KINDS or not isinstance(incoming, dict):
                continue
            provider = data["providers"][kind]
            if "size" in incoming:
                provider["size"] = str(incoming["size"]).strip()[:40]
            provider_key = str(incoming.get("api_key") or "").strip()
            if provider_key and not provider_key.startswith("••••"):
                data["api_key"] = provider_key[:800]
            if incoming.get("clear_api_key"):
                data["api_key"] = ""

    unified_key = str(data.get("api_key") or "").strip()
    for kind in PROVIDER_KINDS:
        provider = data["providers"][kind]
        provider["api_key"] = unified_key
        provider["base_url"] = API_BASE_URL
        provider["model"] = MODEL_DEFAULTS[kind]
        provider["enabled"] = bool(unified_key) and is_valid_api_key(unified_key)
    data["api_key"] = unified_key
    _write_workspace(data)
    return public_workspace()


def provider_config(kind: str) -> dict[str, Any]:
    if kind not in PROVIDER_KINDS:
        raise IntegrationError("未知的模型类型")
    provider = load_workspace()["providers"][kind]
    if not provider.get("enabled"):
        raise IntegrationError(f"{PROVIDER_LABELS[kind]} 尚未启用")
    if not provider.get("api_key"):
        raise IntegrationError("请先填写 360 智图 API Key")
    if not is_valid_api_key(str(provider.get("api_key") or "")):
        raise IntegrationError(invalid_api_key_message())
    return provider


def _post_json(
    url: str,
    payload: dict[str, Any],
    api_key: str,
    *,
    timeout: int = DEFAULT_TIMEOUT,
) -> dict[str, Any]:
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
        raise IntegrationError(
            f"模型服务返回 HTTP {exc.code}：{detail or exc.reason}"
        ) from exc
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
    actual_model = (model or "").strip() or provider["model"]
    started = time.perf_counter()
    data = _post_json(
        _chat_url(provider),
        {
            "model": actual_model,
            "messages": messages,
            "temperature": temperature,
        },
        provider["api_key"],
        timeout=timeout,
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


def _image_model_chain(primary: str) -> list[str]:
    chain = [primary] if primary else []
    for model in IMAGE_FALLBACKS:
        if model not in chain:
            chain.append(model)
    return chain


def generate_images(
    prompt: str,
    *,
    count: int = 3,
    size: str = "1024x1536",
    job_id: int | None = None,
    quality: str = "high",
) -> list[dict[str, Any]]:
    """调用 OpenAI 兼容的 images/generations，下载并落到任务 assets 目录。

    用户首选 image 2.6，但 360 网关目前会偶发把该模型转到无权限的 Azure
    上游（HTTP 400 / 11137 / Forbidden）。这里按链降级到 gpt-image-2.5-flare，
    返回项带 ``model`` 字段，前端可以如实显示本次实际使用了哪个模型。
    """
    provider = provider_config("image")
    count = max(1, min(int(count), 9))
    models = _image_model_chain(provider["model"])
    last_error: IntegrationError | None = None
    data: dict[str, Any] | None = None
    used_model = ""
    started = time.perf_counter()
    attempts = 0
    for model in models:
        attempts += 1
        try:
            data = _post_json(
                _images_url(provider),
                {
                    "model": model,
                    "prompt": prompt,
                    "n": count,
                    "size": size or provider.get("size") or "1024x1536",
                    # 360 网关对 gpt-image-2.5-flare 要求显式 quality；缺省会被
                    # 上游判定为 invalid field: quality（HTTP 400 / 11137）。
                    "quality": quality or "high",
                },
                provider["api_key"],
                timeout=DEFAULT_TIMEOUT,
            )
            used_model = model
            break
        except IntegrationError as exc:
            last_error = exc
            LOGGER.warning("图片模型 %s 不可用，尝试下一个：%s", model, exc)
    if data is None:
        raise IntegrationError(
            f"图片模型均不可用（已尝试 {', '.join(models)}）：{last_error}"
        )
    items = data.get("data") or []
    if not isinstance(items, list) or not items:
        raise IntegrationError("图片服务没有返回图片")
    asset_dir = (
        settings.assets_dir / str(job_id) if job_id is not None else settings.data_dir / "generated"
    )
    asset_dir.mkdir(parents=True, exist_ok=True)
    saved: list[dict[str, Any]] = []
    for index, item in enumerate(items, 1):
        raw: bytes | None = None
        if isinstance(item, dict) and item.get("b64_json"):
            try:
                decoded = base64.b64decode(str(item["b64_json"]))
            except ValueError:
                decoded = b""
            # Seedream 把图片元数据（尺寸/格式 JSON）放在 b64_json，
            # 真正图片在 url；只有解码出图片魔数时才当作图片字节。
            if _is_image_bytes(decoded):
                raw = decoded
        if raw is None and isinstance(item, dict) and item.get("url"):
            raw = _download(str(item["url"]))
        if not raw:
            continue
        if len(raw) > MAX_IMAGE_BYTES:
            raise IntegrationError("生成的图片超过 12MB，已拒绝写入")
        suffix = _guess_suffix(raw)
        target = _unique_path(asset_dir, f"gen-{index:02d}{suffix}")
        target.write_bytes(raw)
        saved.append(
            {
                "name": target.name,
                "path": str(target.resolve()),
                "size": target.stat().st_size,
                "model": used_model,
                "url": (
                    f"/api/jobs/{job_id}/assets/{target.name}"
                    if job_id is not None
                    else ""
                ),
            }
        )
    if not saved:
        raise IntegrationError("图片服务返回成功，但没有可保存的图片数据")
    _record_usage(
        "image",
        model=used_model,
        job_id=job_id,
        images=len(saved),
        latency_ms=int((time.perf_counter() - started) * 1000),
        retry=max(0, attempts - 1),
    )
    return saved


def _download(url: str) -> bytes:
    if not re.match(r"^https?://", url):
        raise IntegrationError("图片地址不是 http(s)")
    try:
        with urllib.request.urlopen(url, timeout=DEFAULT_TIMEOUT) as response:
            raw = response.read(MAX_IMAGE_BYTES + 1)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        # R14：同上，URL/本机路径不外发。
        LOGGER.warning("下载生成图片失败：%s", type(exc).__name__, exc_info=True)
        raise IntegrationError(f"下载生成图片失败：{type(exc).__name__}") from exc
    if len(raw) > MAX_IMAGE_BYTES:
        raise IntegrationError("生成的图片超过 12MB，已拒绝写入")
    return raw


def _is_image_bytes(raw: bytes) -> bool:
    return bool(
        raw.startswith(b"\x89PNG\r\n\x1a\n")
        or raw.startswith(b"\xff\xd8\xff")
        or (raw[:4] == b"RIFF" and raw[8:12] == b"WEBP")
        or raw[:6] in (b"GIF87a", b"GIF89a")
    )


def _guess_suffix(raw: bytes) -> str:
    if raw.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"
    if raw.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    if raw[:4] == b"RIFF" and raw[8:12] == b"WEBP":
        return ".webp"
    if raw[:6] in (b"GIF87a", b"GIF89a"):
        return ".gif"
    return ".png"


def _unique_path(directory: Path, name: str) -> Path:
    target = directory / name
    index = 1
    stem, suffix = target.stem, target.suffix
    while target.exists():
        target = directory / f"{stem}-{index}{suffix}"
        index += 1
    return target


def _vlm_image_data_url(raw: bytes, mime: str) -> str:
    """Downscale to a VLM-friendly JPEG; keep original bytes if Pillow is unavailable."""
    try:
        from PIL import Image

        with Image.open(io.BytesIO(raw)) as image:
            if image.mode in {"RGBA", "LA"}:
                background = Image.new("RGB", image.size, "white")
                background.paste(image, mask=image.split()[-1])
                image = background
            else:
                image = image.convert("RGB")
            image.thumbnail((1024, 1024), Image.LANCZOS)
            buffer = io.BytesIO()
            image.save(buffer, "JPEG", quality=85, optimize=True)
        return f"data:image/jpeg;base64,{base64.b64encode(buffer.getvalue()).decode('ascii')}"
    except Exception as exc:  # noqa: BLE001 - 预处理失败时回退原图，不阻断分析
        # broad-except: 边界层，第三方 PIL，失败回退原图
        _log_suppressed_error("图片预处理失败", exc)
        return f"data:{mime};base64,{base64.b64encode(raw).decode('ascii')}"


def _remote_image_data_url(url: str) -> str:
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 Chrome/124 Safari/537.36"
            )
        },
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        raw = response.read(MAX_IMAGE_BYTES + 1)
        mime = response.headers.get_content_type() or "image/jpeg"
    if len(raw) > MAX_IMAGE_BYTES:
        raise IntegrationError("图片超过 12MB，无法发送给 VLM")
    return _vlm_image_data_url(raw, mime)


def image_data_url(path: Path) -> str:
    mime = mimetypes.guess_type(path.name)[0] or "image/png"
    raw = path.read_bytes()
    if len(raw) > MAX_IMAGE_BYTES:
        raise IntegrationError("图片超过 12MB，无法发送给 VLM")
    return _vlm_image_data_url(raw, mime)


def analyze_image(
    image_source: str,
    prompt: str,
    *,
    job_id: int | None = None,
    timeout: int = 180,
) -> dict[str, Any]:
    """VLM 分析：http(s) 先下载并压缩，失败回退 URL；本地文件名按任务 assets 解析。"""
    source = (image_source or "").strip()
    if not source:
        raise IntegrationError("缺少图片地址")
    if re.match(r"^https?://", source):
        try:
            image_url = _remote_image_data_url(source)
        except Exception as exc:  # noqa: BLE001 - 下载失败时仍允许 VLM 直接读取 URL
            LOGGER.warning("VLM 图片预处理失败，回退原始 URL：%s", exc)
            image_url = source
    else:
        name = Path(source).name
        base = settings.assets_dir / str(job_id) if job_id is not None else settings.assets_dir
        path = base / name
        if not path.is_file():
            raise IntegrationError("本地图片不存在")
        image_url = image_data_url(path)
    messages = [
        {
            "role": "system",
            "content": (
                "你是小红书视觉与文案分析助手。只描述图片中可见的内容，"
                "不猜测不可见信息；输出简洁中文要点，最后给 3 条可执行建议。"
            ),
        },
        {
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": image_url}},
            ],
        },
    ]
    result = chat_json("vlm", messages, temperature=0.2, timeout=timeout)
    return {"analysis": result["text"], "source": source}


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


def reset_workspace_for_tests() -> None:
    """测试专用：清空配置；不触碰真实用户数据目录之外的文件。"""
    for path in (WORKSPACE_FILE, CREATOR_COOKIE_FILE):
        try:
            path.unlink()
        except FileNotFoundError:
            pass
