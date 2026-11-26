"""图片链路：images/generations、降级链、下载/落盘、VLM data URL 与 analyze_image。"""

from __future__ import annotations

from pathlib import Path
from typing import Any
import base64
import io
import mimetypes
import re
import time
import urllib.request

from app.config import settings
from app.services import provider_registry
from app.services.error_logging import _log_suppressed_error
from app.services.provider_registry import IntegrationError
from app.services.integrations_ops.client import _post_json, _record_usage, chat_json, provider_config
from app.services.integrations_ops.config import DEFAULT_TIMEOUT, IMAGE_FALLBACKS, LOGGER, MAX_IMAGE_BYTES

def _safe_model(value: Any) -> str:
    """日志里使用的模型名：去掉换行/控制字符并截断 80。"""
    clean = "".join(" " if ord(ch) < 32 else ch for ch in str(value or ""))
    return " ".join(clean.split())[:80]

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
    runtime = provider_registry.resolve("image", config=provider)
    count = max(1, min(int(count), 9))
    models = _image_model_chain(str(runtime.get("model") or ""))
    last_error: IntegrationError | None = None
    data: dict[str, Any] | None = None
    used_model = ""
    started = time.perf_counter()
    attempts = 0
    for model in models:
        attempts += 1
        try:
            data = _post_json(
                provider_registry.images_url(
                    str(runtime.get("base_url") or ""),
                    str(runtime.get("protocol") or ""),
                ),
                {
                    "model": model,
                    "prompt": prompt,
                    "n": count,
                    "size": size or provider.get("size") or "1024x1536",
                    # 360 网关对 gpt-image-2.5-flare 要求显式 quality；缺省会被
                    # 上游判定为 invalid field: quality（HTTP 400 / 11137）。
                    "quality": quality or "high",
                },
                str(runtime.get("api_key") or ""),
                timeout=DEFAULT_TIMEOUT,
                allow_insecure=bool(provider.get("allow_insecure")),
            )
            used_model = model
            break
        except IntegrationError as exc:
            last_error = exc
            LOGGER.warning("图片模型 %s 不可用，尝试下一个：%s", _safe_model(model), exc)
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
            raw = _download(
                str(item["url"]),
                allow_insecure=bool(provider.get("allow_insecure")),
            )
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

def _download(url: str, *, allow_insecure: bool = False) -> bytes:
    if not re.match(r"^https?://", url):
        raise IntegrationError("图片地址不是 http(s)")
    provider_registry.assert_outbound_url(url, allow_insecure=allow_insecure)
    try:
        with urllib.request.urlopen(url, timeout=DEFAULT_TIMEOUT) as response:
            raw = response.read(MAX_IMAGE_BYTES + 1)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        # R14：同上，URL/本机路径不外发。
        LOGGER.warning("下载生成图片失败：%s", type(exc).__name__, exc_info=True)
        raise IntegrationError("下载生成图片失败，请检查图片地址或网络") from exc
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
    # 远程图片只允许公网/本机可达地址；链路本地与云 metadata 永久拒绝。
    provider_registry.assert_outbound_url(url, allow_insecure=True)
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
        except IntegrationError:
            # 不安全地址（metadata/链路本地）直接拒绝，绝不把原始 URL 交给上游。
            raise
        except Exception as exc:  # noqa: BLE001 - 下载失败时仍允许 VLM 直接读取 URL
            LOGGER.warning("VLM 图片预处理失败，回退原始 URL：%s", type(exc).__name__)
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
