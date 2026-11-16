from pathlib import Path

from PIL import Image

from app.services import text_overlay


def _make_image(path: Path, size=(1024, 1536)) -> None:
    Image.new("RGB", size, (238, 232, 224)).save(path, format="PNG")


def test_overlay_writes_readable_text_and_changes_pixels(tmp_path):
    image = tmp_path / "cover.png"
    _make_image(image)
    before = image.read_bytes()
    assert text_overlay.apply(image, "把脸P成自己喜欢的样子", variant="cover") is True
    after = image.read_bytes()
    assert after != before
    with Image.open(image) as opened:
        assert opened.size == (1024, 1536)


def test_overlay_cta_and_checklist_variants(tmp_path):
    for variant, text in (("cta", "收藏起来，慢慢照着调"), ("checklist", "照着做 3 步")):
        image = tmp_path / f"{variant}.png"
        _make_image(image)
        assert text_overlay.apply(image, text, variant=variant) is True


def test_overlay_missing_or_empty_text_is_safe(tmp_path):
    missing = tmp_path / "missing.png"
    assert text_overlay.apply(missing, "收藏起来") is False
    image = tmp_path / "empty.png"
    _make_image(image)
    assert text_overlay.apply(image, "   ") is False


def test_overlay_wraps_long_cover_title(tmp_path):
    image = tmp_path / "long.png"
    _make_image(image)
    assert text_overlay.apply(image, "把脸P成自己喜欢的样子，真的不用怕太假", variant="cover") is True
    assert text_overlay._wrap("一二三四五六七八九十" * 4, text_overlay._font(48), 300)
