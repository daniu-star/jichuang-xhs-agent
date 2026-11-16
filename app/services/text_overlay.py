"""给分镜图叠加本地排版的短句，避免让图像模型直接生成中文。

图像模型生成中文经常出现乱码或“伪 UI”。这里只负责在成片上叠加一句
短文案和一层渐变压暗，保证封面/清单/收尾图有可读文字，同时不改动
人物和场景本身。
"""
from __future__ import annotations

import logging
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

LOGGER = logging.getLogger(__name__)

TEXT_OVERLAY_ROLES = {"cover", "checklist", "cta"}
FONT_CANDIDATES = (
    Path("C:/Windows/Fonts/msyhbd.ttc"),
    Path("C:/Windows/Fonts/msyh.ttc"),
    Path("C:/Windows/Fonts/simhei.ttf"),
    Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
)


def _font(size: int) -> ImageFont.FreeTypeFont:
    for candidate in FONT_CANDIDATES:
        if not candidate.is_file():
            continue
        try:
            return ImageFont.truetype(str(candidate), size=size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def _wrap(text: str, font: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    """按像素宽度逐字换行；中文没有空格，不能只按词切。"""
    lines: list[str] = []
    current = ""
    for char in text:
        if char == "\n":
            if current:
                lines.append(current)
            current = ""
            continue
        trial = current + char
        if current and font.getlength(trial) > max_width:
            lines.append(current)
            current = char
        else:
            current = trial
    if current:
        lines.append(current)
    return lines[:4]


def _draw_text(draw: ImageDraw.ImageDraw, xy: tuple[int, int], lines: list[str], font: ImageFont.FreeTypeFont, fill=(255, 255, 255, 255)) -> None:
    x, y = xy
    line_height = int(font.size * 1.34)
    for offset, line in enumerate(lines):
        position = (x, y + offset * line_height)
        draw.text((position[0] + 2, position[1] + 2), line, font=font, fill=(0, 0, 0, 120))
        draw.text(position, line, font=font, fill=fill)


def apply(image_path: str | Path, text: str, *, variant: str = "cover") -> bool:
    """在图片上叠加短句；失败只记录日志，不让整组生成失败。"""
    raw = " ".join(str(text or "").split())
    if not raw:
        return False
    path = Path(image_path)
    if not path.is_file():
        return False
    try:
        with Image.open(path) as source:
            image = source.convert("RGB")
            source_format = (source.format or "PNG").upper()
        width, height = image.size
        if width < 320 or height < 320:
            return False
        if variant == "checklist":
            font = _font(max(34, int(width * 0.044)))
            max_width = int(width * 0.82)
            lines = _wrap(raw, font, max_width)
            band_height = 42 + int(font.size * 1.34) * len(lines)
            y = 44
            overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
            layer = Image.new("RGBA", (width, band_height + 48), (0, 0, 0, 0))
            layer_draw = ImageDraw.Draw(layer)
            layer_draw.rounded_rectangle((24, 24, width - 24, band_height + 24), radius=22, fill=(0, 0, 0, 125))
            overlay.alpha_composite(layer, (0, y - 24))
            image = Image.alpha_composite(image.convert("RGBA"), overlay).convert("RGB")
            draw = ImageDraw.Draw(image)
            _draw_text(draw, (52, y + 12), lines, font)
        else:
            font = _font(max(42, int(width * 0.055)))
            max_width = int(width * 0.84)
            lines = _wrap(raw, font, max_width)
            line_height = int(font.size * 1.34)
            block_height = line_height * len(lines)
            margin = max(48, int(width * 0.065))
            safe_bottom = int(height * (0.12 if variant == "cta" else 0.08))
            y = height - block_height - margin - safe_bottom
            overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
            gradient = Image.new("L", (1, height), 0)
            start = max(0, y - 90)
            for row in range(start, height):
                ratio = (row - start) / max(1, height - start)
                gradient.putpixel((0, row), int(150 * min(1.0, ratio * 1.6)))
            gradient = gradient.resize((width, height))
            black = Image.new("RGBA", image.size, (0, 0, 0, 255))
            overlay = Image.composite(black, overlay, gradient)
            image = Image.alpha_composite(image.convert("RGBA"), overlay).convert("RGB")
            draw = ImageDraw.Draw(image)
            x = (width - int(max(font.getlength(line) for line in lines))) // 2 if variant == "cta" else margin
            _draw_text(draw, (max(24, x), y), lines, font)
        if source_format in ("JPEG", "JPG"):
            image.save(path, format="JPEG", quality=95, optimize=True)
        elif source_format == "WEBP":
            image.save(path, format="WEBP", quality=95, method=4)
        else:
            image.save(path, format="PNG", optimize=True)
        return True
    except Exception as exc:  # noqa: BLE001 - 叠字失败不影响主流程
        LOGGER.warning("本地文字叠加失败：%s", exc)
        return False
