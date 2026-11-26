"""R18：供应商路由测试（合同 §8 的路由矩阵）。

不访问真实公网：用 127.0.0.1 上的 http.server stub，断言收到的
``Authorization`` / ``model`` / 路径，并覆盖 200/401/429/404/超时分类。
"""

from __future__ import annotations

import http.server
import json
import threading
import time
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import access_control, integrations

ALL_ENV_KEYS = (
    "JICHUANG_360_API_KEY",
    "JICHUANG_IMAGE_API_KEY",
    "JICHUANG_360_LLM_API_KEY",
    "JICHUANG_360_VLM_API_KEY",
    "JICHUANG_360_IMAGE_API_KEY",
    "JICHUANG_FORCE_ENV",
)


@pytest.fixture()
def local_client(tmp_path, monkeypatch):
    monkeypatch.setattr(integrations, "WORKSPACE_FILE", tmp_path / "workspace.json")
    monkeypatch.setattr(integrations, "CREATOR_COOKIE_FILE", tmp_path / "creator_cookie.txt")
    for name in ALL_ENV_KEYS:
        monkeypatch.delenv(name, raising=False)
    with TestClient(app, client=("127.0.0.1", 50000)) as client:
        yield client


@pytest.fixture()
def stub_server():
    calls: list[dict] = []
    state = {"status": 200, "delay": 0.0, "model": "stub-model", "content": "pong"}

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):  # noqa: A003 - 静默
            return

        def _record(self):
            length = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(length) if length else b""
            calls.append(
                {
                    "method": self.command,
                    "path": self.path,
                    "authorization": self.headers.get("Authorization", ""),
                    "body": json.loads(body.decode("utf-8")) if body else {},
                }
            )

        def _send(self, code: int, payload: dict):
            raw = json.dumps(payload).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):  # noqa: N802
            self._record()
            if self.path.endswith("/models"):
                self._send(200, {"data": [{"id": state["model"]}]})
            else:
                self._send(404, {"error": "not found"})

        def do_POST(self):  # noqa: N802
            self._record()
            if state["delay"]:
                time.sleep(state["delay"])
            if state["status"] != 200:
                self._send(state["status"], {"error": "stub"})
                return
            self._send(
                200,
                {
                    "model": state["model"],
                    "choices": [{"message": {"content": state["content"]}}],
                },
            )

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{server.server_address[1]}/v1"
    try:
        yield SimpleNamespace(calls=calls, state=state, base_url=base_url)
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def test_get_workspace_exposes_catalog_and_masks_keys(local_client):
    response = local_client.put(
        "/api/workspace",
        json={
            "providers": {
                "llm": {
                    "preset": "deepseek",
                    "model": "deepseek-chat",
                    "api_key": "sk-deepseek-12345678",
                }
            }
        },
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["version"] == 3
    assert set(body["catalog"]) == {"llm", "vlm", "image"}
    provider = body["providers"]["llm"]
    assert provider["preset"] == "deepseek"
    assert provider["protocol"] == "openai-chat"
    assert provider["base_url"] == "https://api.deepseek.com/v1"
    assert provider["model"] == "deepseek-chat"
    assert provider["configured"] is True
    assert provider["api_key_set"] is True
    assert provider["api_key_hint"] == "••••5678"
    assert body["api_key_set"] is False  # 统一 key 未写
    assert "sk-deepseek-12345678" not in json.dumps(body, ensure_ascii=False)


def test_put_provider_persists_v3_with_dpapi(local_client):
    response = local_client.put(
        "/api/workspace",
        json={
            "providers": {
                "image": {
                    "preset": "openai",
                    "model": "gpt-image-2.5",
                    "api_key": "sk-image-12345678",
                }
            }
        },
    )
    assert response.status_code == 200, response.text
    stored = json.loads(integrations.WORKSPACE_FILE.read_text(encoding="utf-8"))
    assert stored["version"] == 3
    provider = stored["providers"]["image"]
    assert provider["preset"] == "openai"
    assert provider["base_url"] == "https://api.openai.com/v1"
    assert provider["model"] == "gpt-image-2.5"
    assert provider["api_key"].startswith("dpapi:")
    assert "sk-image-12345678" not in json.dumps(stored, ensure_ascii=False)


def test_put_unknown_preset_and_model_return_400(local_client):
    unknown = local_client.put(
        "/api/workspace",
        json={"providers": {"llm": {"preset": "nope", "model": "x"}}},
    )
    assert unknown.status_code == 400
    assert "未知的服务商" in unknown.json()["detail"]

    unsupported = local_client.put(
        "/api/workspace",
        json={"providers": {"llm": {"preset": "360", "model": "gpt-5.1"}}},
    )
    assert unsupported.status_code == 400
    assert "该服务商不支持这个模型" in unsupported.json()["detail"]


def test_put_empty_key_keeps_and_clear_key_removes(local_client):
    first = local_client.put(
        "/api/workspace",
        json={
            "providers": {
                "llm": {
                    "preset": "deepseek",
                    "model": "deepseek-chat",
                    "api_key": "sk-deepseek-12345678",
                }
            }
        },
    )
    assert first.status_code == 200
    kept = local_client.put(
        "/api/workspace", json={"providers": {"llm": {"api_key": ""}}}
    )
    assert kept.status_code == 200
    assert kept.json()["providers"]["llm"]["api_key_set"] is True
    cleared = local_client.put(
        "/api/workspace", json={"providers": {"llm": {"clear_key": True}}}
    )
    assert cleared.status_code == 200
    assert cleared.json()["providers"]["llm"]["api_key_set"] is False


def test_provider_test_llm_success_asserts_auth_model_and_path(local_client, stub_server):
    response = local_client.post(
        "/api/workspace/providers/llm/test",
        json={
            "preset": "custom",
            "model": "stub-model",
            "api_key": "sk-test-abcdefgh",
            "base_url": stub_server.base_url,
        },
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["ok"] is True
    assert body["model_echo"] == "stub-model"
    assert body["latency_ms"] >= 0
    assert "sk-test-abcdefgh" not in json.dumps(body)
    call = stub_server.calls[-1]
    assert call["method"] == "POST"
    assert call["path"] == "/v1/chat/completions"
    assert call["authorization"] == "Bearer sk-test-abcdefgh"
    assert call["body"]["model"] == "stub-model"
    assert call["body"]["max_tokens"] == 1


def test_provider_test_vlm_sends_inline_image(local_client, stub_server):
    response = local_client.post(
        "/api/workspace/providers/vlm/test",
        json={
            "preset": "custom",
            "model": "stub-vlm",
            "api_key": "sk-vlm-abcdefgh",
            "base_url": stub_server.base_url,
        },
    )
    assert response.status_code == 200
    assert response.json()["ok"] is True
    body = stub_server.calls[-1]["body"]
    content = body["messages"][0]["content"]
    assert content[0]["type"] == "text"
    assert content[1]["image_url"]["url"].startswith("data:image/png;base64,")


def test_provider_test_image_uses_get_models(local_client, stub_server):
    response = local_client.post(
        "/api/workspace/providers/image/test",
        json={
            "preset": "custom",
            "model": "stub-image",
            "api_key": "sk-img-abcdefgh",
            "base_url": stub_server.base_url,
        },
    )
    assert response.status_code == 200
    assert response.json()["ok"] is True
    call = stub_server.calls[-1]
    assert call["method"] == "GET"
    assert call["path"] == "/v1/models"
    assert call["authorization"] == "Bearer sk-img-abcdefgh"


@pytest.mark.parametrize(("status", "code"), [(401, "auth"), (429, "rate_limit"), (404, "model")])
def test_provider_test_classifies_http_failures(local_client, stub_server, status, code):
    stub_server.state["status"] = status
    response = local_client.post(
        "/api/workspace/providers/llm/test",
        json={
            "preset": "custom",
            "model": "stub-model",
            "api_key": "sk-test-abcdefgh",
            "base_url": stub_server.base_url,
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is False
    assert body["code"] == code
    assert "sk-test-abcdefgh" not in json.dumps(body)
    assert "http://127.0.0.1" not in json.dumps(body)


def test_provider_test_network_failure_is_base_url(local_client):
    import socket

    probe = socket.socket()
    probe.bind(("127.0.0.1", 0))
    closed_port = probe.getsockname()[1]
    probe.close()
    response = local_client.post(
        "/api/workspace/providers/llm/test",
        json={
            "preset": "custom",
            "model": "stub-model",
            "api_key": "sk-test-abcdefgh",
            "base_url": f"http://127.0.0.1:{closed_port}/v1",
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is False
    assert body["code"] == "base_url"


def test_provider_test_timeout_is_classified(local_client, stub_server, monkeypatch):
    monkeypatch.setattr(integrations, "PROVIDER_TEST_TIMEOUT", 1)
    stub_server.state["delay"] = 1.4
    response = local_client.post(
        "/api/workspace/providers/llm/test",
        json={
            "preset": "custom",
            "model": "stub-model",
            "api_key": "sk-test-abcdefgh",
            "base_url": stub_server.base_url,
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is False
    assert body["code"] == "timeout"


def test_provider_test_does_not_write_workspace(local_client, stub_server):
    response = local_client.post(
        "/api/workspace/providers/llm/test",
        json={
            "preset": "custom",
            "model": "stub-model",
            "api_key": "sk-test-abcdefgh",
            "base_url": stub_server.base_url,
        },
    )
    assert response.status_code == 200
    assert not integrations.WORKSPACE_FILE.exists()


def test_provider_test_requires_key(local_client, stub_server):
    response = local_client.post(
        "/api/workspace/providers/llm/test",
        json={
            "preset": "custom",
            "model": "stub-model",
            "base_url": stub_server.base_url,
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is False
    assert body["code"] == "auth"


def test_new_test_route_is_registered_as_sensitive():
    assert access_control.match_sensitive(
        "POST", "/api/workspace/providers/llm/test"
    ) is not None
    assert access_control.match_sensitive("GET", "/api/workspace") is None
