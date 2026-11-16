from __future__ import annotations

import base64
import dataclasses
import io

from PIL import Image

from app.services import integrations


def _decode(data_url: str) -> bytes:
    header, payload = data_url.split(",", 1)
    assert header.startswith("data:image/")
    return base64.b64decode(payload)


def _png(width: int = 2000, height: int = 3000) -> bytes:
    image = Image.new("RGB", (width, height), (220, 180, 160))
    buffer = io.BytesIO()
    image.save(buffer, "PNG")
    return buffer.getvalue()


def test_vlm_image_data_url_downscales_large_image():
    url = integrations._vlm_image_data_url(_png(), "image/png")
    assert url.startswith("data:image/jpeg;base64,")
    with Image.open(io.BytesIO(_decode(url))) as image:
        assert image.format == "JPEG"
        assert max(image.size) <= 1024
        assert image.size[0] < 2000 and image.size[1] < 3000


def test_vlm_image_data_url_keeps_original_bytes_when_not_an_image():
    raw = b"not really an image"
    url = integrations._vlm_image_data_url(raw, "image/png")
    assert url == f"data:image/png;base64,{base64.b64encode(raw).decode('ascii')}"


def test_analyze_image_falls_back_to_remote_url_when_download_fails(monkeypatch):
    captured = {}

    def fail_download(url: str) -> str:
        raise RuntimeError("cdn blocked")

    def fake_chat_json(provider: str, messages, **kwargs):
        captured["provider"] = provider
        captured["url"] = messages[1]["content"][1]["image_url"]["url"]
        return {"text": "画面是实拍人像"}

    monkeypatch.setattr(integrations, "_remote_image_data_url", fail_download)
    monkeypatch.setattr(integrations, "chat_json", fake_chat_json)
    result = integrations.analyze_image("https://example.com/cover.jpg", "描述画面")
    assert captured["provider"] == "vlm"
    assert captured["url"] == "https://example.com/cover.jpg"
    assert result["analysis"] == "画面是实拍人像"


def test_analyze_image_downscales_local_asset(tmp_path, monkeypatch):
    assets = tmp_path / "assets"
    assets.mkdir()
    (assets / "cover.png").write_bytes(_png())
    captured = {}

    def fake_chat_json(provider: str, messages, **kwargs):
        captured["url"] = messages[1]["content"][1]["image_url"]["url"]
        return {"text": "ok"}

    monkeypatch.setattr(
        integrations, "settings", dataclasses.replace(integrations.settings, data_dir=tmp_path)
    )
    monkeypatch.setattr(integrations, "chat_json", fake_chat_json)
    integrations.analyze_image("cover.png", "描述画面")
    assert captured["url"].startswith("data:image/jpeg;base64,")
    with Image.open(io.BytesIO(_decode(captured["url"]))) as image:
        assert max(image.size) <= 1024
