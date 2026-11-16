"""给生成图片加可核验的 AI 标识：显式角标 + 文件元数据 + sidecar。

显式角标是给人看的；元数据与 sidecar 是给发布包/审计看的。只做一次，
重复调用不会叠出多个角标。
"""
from __future__ import annotations

import json
import logging
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, PngImagePlugin

from app.services.text_overlay import _font
from app.db import utc_now

LOGGER = logging.getLogger(__name__)
LABEL = "AI 生成"
SIDECAR_SUFFIX = ".ai.json"


def _sidecar(path: Path) -> Path:
    return path.with_name(path.name + SIDECAR_SUFFIX)


def _already_labeled(path: Path) -> bool:
    sidecar = _sidecar(path)
    if not sidecar.is_file():
        return False
    try:
        payload = json.loads(sidecar.read_text("utf-8"))
        return bool(payload.get("ai_generated"))
    except Exception:  # noqa: BLE001
        return False


def _draw_visible(image: Image.Image) -> None:
    width, height = image.size
    if width < 240 or height < 240:
        return
    font = _font(max(16, int(width * 0.028)))
    box = font.getbbox(LABEL)
    text_width = max(1, box[2] - box[0])
    text_height = max(1, box[3] - box[1])
    pad_x, pad_y = max(8, width // 80), max(6, height // 120)
    box_w, box_h = text_width + pad_x * 2, text_height + pad_y * 2
    x, y = width - box_w - max(10, width // 60), height - box_h - max(10, height // 60)
    layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    draw.rounded_rectangle((x, y, x + box_w, y + box_h), radius=8, fill=(0, 0, 0, 138))
    draw.text((x + pad_x, y + pad_y - 1), LABEL, font=font, fill=(255, 255, 255, 235))
    image.alpha_composite(layer) if image.mode == "RGBA" else image.paste(
        Image.alpha_composite(image.convert("RGBA"), layer).convert("RGB"), (0, 0)
    )


def apply_visible_and_metadata(image_path: str | Path) -> bool:
    """返回 True 表示已有标识或写入成功；失败只记录日志。"""
    path = Path(image_path)
    if not path.is_file():
        return False
    if _already_labeled(path):
        return True
    try:
        with Image.open(path) as source:
            image = source.convert("RGB")
            source_format = (source.format or path.suffix.lstrip(".")).upper()
            if source_format == "JPG":
                source_format = "JPEG"
        _draw_visible(image)
        sidecar = _sidecar(path)
        sidecar.write_text(
            json.dumps(
                {
                    "ai_generated": True,
                    "label": LABEL,
                    "marked_at": utc_now(),
                    "method": "visible-corner+metadata",
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        temp = path.with_name(path.stem + ".ai-label" + path.suffix)
        if source_format == "PNG":
            info = PngImagePlugin.PngInfo()
            info.add_text("AIGC", "AI-generated")
            info.add_text("Software", "即创 AI")
            image.save(temp, format="PNG", pnginfo=info, optimize=True)
        elif source_format == "JPEG":
            image.save(temp, format="JPEG", quality=95, optimize=True, comment=b"AI-generated")
        elif source_format == "WEBP":
            image.save(temp, format="WEBP", quality=95, method=4)
        else:
            image.save(temp)
        temp.replace(path)
        return True
    except Exception as exc:  # noqa: BLE001 - 标识失败不应让整次发布失败
        LOGGER.warning("写入 AI 标识失败：%s", exc)
        return False
