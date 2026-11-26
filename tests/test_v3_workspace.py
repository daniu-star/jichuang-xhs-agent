from __future__ import annotations

import base64
import json
import os

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import integrations


@pytest.fixture()
def local_client(tmp_path, monkeypatch):
    monkeypatch.setattr(integrations, "WORKSPACE_FILE", tmp_path / "workspace.json")
    monkeypatch.setattr(integrations, "CREATOR_COOKIE_FILE", tmp_path / "creator_cookie.txt")
    with TestClient(app, client=("127.0.0.1", 50000)) as client:
        yield client


def test_non_ascii_api_key_is_rejected_before_saving(local_client):
    response = local_client.put(
        "/api/workspace",
        json={
            "api_key": "这是一段中文说明，不是 API Key，请补下。",
            "account_style": {"domain": "修图P图"},
        },
    )
    assert response.status_code == 400
    assert "英文、数字和符号" in response.json()["detail"]
    assert not integrations.WORKSPACE_FILE.exists()


def test_stored_invalid_key_is_not_reported_as_configured(tmp_path, monkeypatch):
    monkeypatch.setattr(integrations, "WORKSPACE_FILE", tmp_path / "workspace.json")
    integrations.WORKSPACE_FILE.write_text(
        json.dumps({"api_key": "这是一段中文说明，不是 API Key"}, ensure_ascii=False),
        encoding="utf-8",
    )
    public = integrations.public_workspace()
    assert public["api_key_set"] is True
    assert public["api_key_valid"] is False
    assert public["configured"] is False
    assert public["needs_key_fix"] is True
    assert public["providers"]["image"]["configured"] is False
    with pytest.raises(integrations.IntegrationError, match="英文、数字和符号"):
        integrations.provider_config("image")


def test_workspace_masks_api_key_and_persists_style(local_client):
    response = local_client.put(
        "/api/workspace",
        json={
            "account_style": {
                "industry": "职场博主",
                "domain": "通勤穿搭",
                "tone": "朋友式分享",
                "visual_style": "实拍质感",
            },
            "providers": {
                "image": {
                    "base_url": "https://api.example.com/v1",
                    "model": "image-model",
                    "api_key": "sk-secret-12345678",
                    "enabled": True,
                }
            },
        },
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["account_style"]["domain"] == "通勤穿搭"
    assert body["providers"]["image"]["configured"] is True
    assert body["providers"]["image"]["api_key_hint"].endswith("5678")
    assert "sk-secret-12345678" not in json.dumps(body, ensure_ascii=False)
    stored = json.loads(integrations.WORKSPACE_FILE.read_text(encoding="utf-8"))
    if os.name == "nt":
        assert stored["providers"]["image"]["api_key"].startswith("dpapi:")
        assert "sk-secret-12345678" not in stored["providers"]["image"]["api_key"]
    assert integrations.load_workspace()["providers"]["image"]["api_key"] == "sk-secret-12345678"


def test_single_360_key_configures_all_three_models(local_client):
    response = local_client.put(
        "/api/workspace", json={"api_key": "sk-360-test-12345678"}
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["api_key_set"] is True
    assert body["onboarding_required"] is False
    assert body["providers"]["vlm"]["model"] == "google/gemini-3.8-flash"
    assert body["providers"]["llm"]["model"] == "bytedance/doubao-seed-2-1-pro"
    assert body["providers"]["image"]["model"] == "openai/gpt-image-2.5-sunburst"
    for kind in ("image", "vlm", "llm"):
        provider = body["providers"][kind]
        assert provider["base_url"] == "https://api.360.cn/v1"
        assert provider["configured"] is True
        assert provider["api_key_hint"].endswith("5678")


def test_image_generation_requires_provider(local_client):
    response = local_client.post(
        "/api/jobs/999/images/generate", json={"count": 3, "style": "干净白底"}
    )
    assert response.status_code == 404


def test_legacy_three_keys_are_migrated_to_one(local_client):
    legacy = {
        "version": 1,
        "account_style": {},
        "providers": {
            "image": {"api_key": "sk-image-1111", "base_url": "https://old.example/v1"},
            "vlm": {"api_key": "sk-vlm-2222", "base_url": "https://old.example/v1"},
            "llm": {"api_key": "sk-llm-3333", "base_url": "https://old.example/v1"},
        },
    }
    integrations.WORKSPACE_FILE.write_text(
        json.dumps(legacy, ensure_ascii=False), encoding="utf-8"
    )
    data = integrations.load_workspace()
    keys = {data["providers"][kind]["api_key"] for kind in ("image", "vlm", "llm")}
    assert keys == {"sk-image-1111"}
    public = integrations.public_workspace()
    assert public["api_key_set"] is True
    assert all(public["providers"][kind]["configured"] for kind in ("image", "vlm", "llm"))


def test_single_key_is_used_for_vlm_and_llm(local_client, monkeypatch):
    captured = []

    def fake_post(url, payload, api_key, **kwargs):
        captured.append((url, payload, api_key))
        return {"choices": [{"message": {"content": "{}"}}]}

    monkeypatch.setattr(integrations, "_post_json", fake_post)
    local_client.put("/api/workspace", json={"api_key": "sk-360-shared-9999"})
    integrations.chat_json("vlm", [{"role": "user", "content": "test"}])
    integrations.chat_json("llm", [{"role": "user", "content": "test"}])
    assert [item[2] for item in captured] == ["sk-360-shared-9999", "sk-360-shared-9999"]
    assert captured[0][0] == "https://api.360.cn/v1/chat/completions"
    assert captured[0][1]["model"] == "google/gemini-3.8-flash"
    assert captured[1][1]["model"] == "bytedance/doubao-seed-2-1-pro"


def test_image_generation_uses_360_workshop_gateway(local_client, monkeypatch, tmp_path):
    png = base64.b64encode(b"\x89PNG\r\n\x1a\n" + b"\x00" * 32).decode("ascii")
    captured = {}

    def fake_post(url, payload, api_key, **kwargs):
        captured.update(url=url, payload=payload, api_key=api_key)
        return {"data": [{"b64_json": png}]}

    monkeypatch.setattr(integrations, "_post_json", fake_post)
    monkeypatch.setattr(
        integrations,
        "settings",
        type("Settings", (), {"assets_dir": tmp_path / "assets", "data_dir": tmp_path})(),
    )
    local_client.put("/api/workspace", json={"api_key": "sk-360-image-8888"})
    integrations.generate_images("test", count=1, job_id=8)
    assert captured["url"] == "https://api.360.cn/v1/images/generations"
    assert captured["payload"]["model"] == "openai/gpt-image-2.5-sunburst"
    assert captured["payload"]["quality"] == "high"
    assert captured["api_key"] == "sk-360-image-8888"


def test_creator_cookie_status_and_save(local_client, monkeypatch):
    status = local_client.get("/api/creator/status")
    assert status.status_code == 200
    assert status.json()["configured"] is False

    saved = local_client.put(
        "/api/creator/cookie", json={"cookie": "web_session=test; access-token-creator=x"}
    )
    assert saved.status_code == 200
    assert saved.json()["configured"] is True
    assert "web_session" not in json.dumps(saved.json(), ensure_ascii=False)

    monkeypatch.setattr(
        "app.connectors.xhs_creator.fetch_overview",
        lambda force=False: {
            "configured": True,
            "user": {"nickname": "测试账号"},
            "metrics": {"notes_count": 0, "note": "mock"},
            "notes": [],
            "message": "mock",
        },
    )
    overview = local_client.get("/api/creator/overview")
    assert overview.status_code == 200
    assert overview.json()["metrics"]["notes_count"] == 0
    assert overview.json()["items"] == []


def test_image_generation_writes_asset(local_client, monkeypatch, tmp_path):
    png = base64.b64encode(
        b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
    ).decode("ascii")
    monkeypatch.setattr(
        integrations,
        "_post_json",
        lambda *args, **kwargs: {"data": [{"b64_json": png}]},
    )
    monkeypatch.setattr(
        integrations,
        "settings",
        type("Settings", (), {"assets_dir": tmp_path / "assets", "data_dir": tmp_path})(),
    )
    local_client.put(
        "/api/workspace",
        json={
            "providers": {
                "image": {
                    "base_url": "https://api.example.com/v1",
                    "model": "image-model",
                    "api_key": "sk-test",
                    "enabled": True,
                }
            }
        },
    )
    items = integrations.generate_images("test", count=1, job_id=7)
    assert len(items) == 1
    assert items[0]["name"].startswith("gen-")
    assert (tmp_path / "assets" / "7" / items[0]["name"]).is_file()


def test_vision_requires_provider(local_client):
    response = local_client.post(
        "/api/vision/analyze", json={"image_url": "https://example.com/a.png"}
    )
    assert response.status_code == 400
    assert "尚未启用" in response.json()["detail"]
