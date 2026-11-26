"""R18 对抗性测试：多供应商 API 配置的安全边界（密钥不泄露/SSRF/类型混淆/clear_key/协议/ACL/不写盘）。

正向契约由 ``tests/test_provider_routes.py`` / ``tests/test_provider_registry.py`` 覆盖。
全部打桩 ``urllib.request.urlopen``，不连 api.360.cn / api.openai.com / 169.254.169.254。
"""

from __future__ import annotations

import io
import json
import threading
import urllib.error
import urllib.request

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import access_control, integrations, provider_registry

ALL_ENV_KEYS = (
    "JICHUANG_360_API_KEY",
    "JICHUANG_IMAGE_API_KEY",
    "JICHUANG_360_LLM_API_KEY",
    "JICHUANG_360_VLM_API_KEY",
    "JICHUANG_360_IMAGE_API_KEY",
    "JICHUANG_FORCE_ENV",
)


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(integrations, "WORKSPACE_FILE", tmp_path / "workspace.json")
    monkeypatch.setattr(integrations, "CREATOR_COOKIE_FILE", tmp_path / "creator_cookie.txt")
    for name in ALL_ENV_KEYS:
        monkeypatch.delenv(name, raising=False)
    with TestClient(app, client=("127.0.0.1", 50000)) as test_client:
        yield test_client


class _FakeResponse:
    def __init__(self, payload: bytes) -> None:
        self._payload = payload

    def read(self, *args, **kwargs):
        return self._payload

    def __enter__(self):
        return self

    def __exit__(self, *exc_info):
        return False


class _Upstream:
    """``urllib.request.urlopen`` 的替身：只记录，不发网络。"""

    def __init__(self) -> None:
        self.calls: list[dict] = []
        self.mode = "refuse"  # refuse | http_error | ok
        self.error_status = 500
        self.error_body = b'{"error": {"message": "boom"}}'

    def __call__(self, request, timeout=0, **kwargs):
        self.calls.append(
            {
                "url": request.full_url,
                "method": request.get_method(),
                "authorization": request.get_header("Authorization") or "",
                "body": request.data,
            }
        )
        if self.mode == "http_error":
            raise urllib.error.HTTPError(
                request.full_url, self.error_status, "boom", {}, io.BytesIO(self.error_body)
            )
        if self.mode == "ok":
            payload = {
                "model": "upstream-model",
                "choices": [{"message": {"content": "pong"}}],
            }
            return _FakeResponse(json.dumps(payload).encode("utf-8"))
        raise urllib.error.URLError("connection refused")

    @property
    def urls(self) -> list[str]:
        return [item["url"] for item in self.calls]


@pytest.fixture()
def upstream(monkeypatch):
    fake = _Upstream()
    monkeypatch.setattr(urllib.request, "urlopen", fake)
    return fake


def _put(client: TestClient, kind: str, **provider) -> dict:
    response = client.put("/api/workspace", json={"providers": {kind: provider}})
    return {"status": response.status_code, "text": response.text, "json": response.json()}


def _store_llm_key(client: TestClient, key: str = "sk-fixture-00001234") -> None:
    _put(client, "llm", preset="deepseek", model="deepseek-chat", api_key=key)


def _test(client: TestClient, kind: str, **payload) -> dict:
    response = client.post(f"/api/workspace/providers/{kind}/test", json=payload)
    assert response.status_code == 200, response.text
    return response.json()


def test_get_workspace_never_echoes_plaintext_key(client):
    key = "sk-security-abcdef1234"
    assert _put(client, "llm", preset="deepseek", model="deepseek-chat", api_key=key)["status"] == 200
    body = client.get("/api/workspace").text
    assert key not in body
    assert "sk-security" not in body
    assert "sk-" not in body
    provider = client.get("/api/workspace").json()["providers"]["llm"]
    assert provider["api_key_hint"] == "••••1234"
    assert provider["key_hint"] == "••••1234"


def test_key_hint_is_mask_plus_last_four_only(client):
    key = "sk-hint-99998888"
    _put(client, "llm", preset="deepseek", model="deepseek-chat", api_key=key)
    hint = client.get("/api/workspace").json()["providers"]["llm"]["key_hint"]
    assert hint == "••••8888"
    assert len(hint) == 8


@pytest.mark.parametrize(
    ("status", "expected_code", "expected_message"),
    [
        (401, "auth", "API Key 无效或没有权限（HTTP 401）"),
        (500, "http", "模型服务返回 HTTP 500"),
    ],
)
def test_upstream_error_body_is_not_echoed(client, upstream, status, expected_code, expected_message):
    key = "sk-live-body-secret"
    _put(client, "llm", preset="deepseek", model="deepseek-chat", api_key=key)
    upstream.mode = "http_error"
    upstream.error_status = status
    upstream.error_body = json.dumps(
        {"error": {"message": f"Incorrect API key provided: {key}"}}
    ).encode()
    result = _test(client, "llm", preset="deepseek", model="deepseek-chat", base_url="https://a.example/v1")
    assert result["ok"] is False
    assert result["code"] == expected_code
    assert result["message"] == expected_message
    dumped = json.dumps(result, ensure_ascii=False)
    assert key not in dumped
    assert "Incorrect" not in dumped


def test_connection_failure_message_has_no_key_or_target_url(client, upstream):
    key = "sk-live-conn-secret"
    _put(client, "llm", preset="deepseek", model="deepseek-chat", api_key=key)
    result = _test(client, "llm", preset="deepseek", model="deepseek-chat", base_url="http://127.0.0.1:1/v1")
    assert result["ok"] is False
    assert result["code"] == "base_url"
    assert key not in json.dumps(result, ensure_ascii=False)
    assert "127.0.0.1" not in result["message"]


def test_put_rejects_invalid_key_without_echoing_it(client):
    bad = "sk 中文 space key"
    result = _put(client, "llm", preset="deepseek", model="deepseek-chat", api_key=bad)
    assert result["status"] == 400
    assert bad not in result["text"]
    assert "API Key 只能包含英文、数字和符号" in result["text"]


def test_managed_key_is_masked_and_never_echoed(client, monkeypatch):
    managed = "sk-managed-77778888"
    monkeypatch.setenv("JICHUANG_360_API_KEY", managed)
    body = client.get("/api/workspace").text
    assert managed not in body
    provider = client.get("/api/workspace").json()["providers"]["llm"]
    assert provider["key_source"] == "managed"
    assert provider["key_hint"] == "（由平台提供）"
    assert managed[-4:] not in provider["key_hint"]


def test_user_key_wins_over_managed_key(client, monkeypatch, upstream):
    monkeypatch.setenv("JICHUANG_360_API_KEY", "sk-managed-77778888")
    user = "sk-user-12344321"
    _put(client, "llm", preset="deepseek", model="deepseek-chat", api_key=user)
    upstream.mode = "ok"
    result = _test(client, "llm", preset="deepseek", model="deepseek-chat")
    assert result["ok"] is True
    assert upstream.calls[0]["authorization"] == f"Bearer {user}"
    assert client.get("/api/workspace").json()["providers"]["llm"]["key_source"] == "user"


@pytest.mark.parametrize(
    "base_url",
    [
        "file:///etc/passwd",
        "gopher://127.0.0.1:6379/_INFO",
        "",
        "https://api.openai.com /v1",
        "http://api.openai.com/v1",
    ],
)
def test_dangerous_base_url_is_rejected_before_any_request(client, upstream, base_url):
    result = _test(client, "llm", preset="custom", model="m", base_url=base_url)
    assert result["ok"] is False
    assert result["code"] == "base_url", result
    assert upstream.calls == []


def test_http_loopback_is_allowlisted_and_attempts_connection(client, upstream):
    """合同 §2.5：http 只允许本机/内网 —— 允许路径必须真的发起（再失败）。"""
    _store_llm_key(client)
    result = _test(client, "llm", preset="custom", model="m", base_url="http://127.0.0.1:1/v1")
    assert result["code"] == "base_url"
    assert len(upstream.calls) == 1
    assert upstream.calls[0]["url"] == "http://127.0.0.1:1/v1/chat/completions"


def test_link_local_metadata_address_must_be_rejected_before_request(client, upstream):
    """云元数据（169.254.169.254）不得被请求：SSRF 的核心目标。"""
    _store_llm_key(client)
    result = _test(client, "llm", preset="custom", model="m", base_url="https://169.254.169.254/latest/meta-data/")
    assert result["ok"] is False
    assert result["code"] in {"base_url", "model"}
    assert upstream.calls == [], f"元数据地址被请求了：{upstream.urls}"


def test_v2_workspace_migration_upgrades_legacy_http_gateway(client, tmp_path):
    """v2→v3 迁移必须把历史 http 网关升级成 https（P1-2）。"""
    (tmp_path / "workspace.json").write_text(json.dumps({
        "version": 2,
        "api_key": "sk-legacy-v2-unified-0001",
        "providers": {k: {"base_url": "http://api.360.cn/v1", "model": "m"}
                      for k in provider_registry.KINDS},
    }), encoding="utf-8")
    providers = client.get("/api/workspace").json()["providers"]
    assert {providers[k]["base_url"] for k in provider_registry.KINDS} == {"https://api.360.cn/v1"}


def test_legacy_unified_key_save_uses_https_gateway(client):
    """旧版「一个 Key 用到底」保存分支也必须走 https（P1-2）。"""
    response = client.put("/api/workspace", json={"api_key": "sk-legacy-unified-0001"})
    assert response.status_code == 200, response.text
    providers = response.json()["providers"]
    assert {providers[k]["base_url"] for k in provider_registry.KINDS} == {"https://api.360.cn/v1"}


def test_https_private_network_requires_explicit_allow_insecure(client, upstream):
    """内网地址默认拒绝（P1 收紧）；显式 allow_insecure 才放行。"""
    _store_llm_key(client)
    assert _test(client, "llm", preset="custom", model="m",
                 base_url="https://10.0.0.5/v1")["code"] == "base_url"
    assert upstream.calls == []
    result = _test(client, "llm", preset="custom", model="m",
                   base_url="https://10.0.0.5/v1", allow_insecure=True)
    assert result["code"] == "base_url" and len(upstream.calls) == 1


def test_path_traversal_in_base_url_keeps_original_host(client, upstream):
    _store_llm_key(client)
    result = _test(client, "llm", preset="custom", model="m", base_url="https://api.openai.com/v1/../../admin")
    # 不能因路径穿越换到别的主机；请求宿主必须仍是 api.openai.com（或直接拒绝）
    if upstream.calls:
        assert upstream.calls[0]["url"].startswith("https://api.openai.com/")
    else:
        assert result["code"] == "base_url"


def test_type_confused_api_key_never_causes_500(client):
    result = _put(client, "llm", preset="deepseek", model="deepseek-chat", api_key={"$ne": 1})
    assert result["status"] in (400, 422)
    assert result["status"] != 500
    assert "Traceback" not in result["text"]


def test_list_model_is_coerced_to_string_not_500(client):
    result = _put(client, "llm", preset="custom", model=["x"], base_url="https://a.example/v1")
    assert result["status"] == 200, result["text"]
    assert client.get("/api/workspace").json()["providers"]["llm"]["model"] == "['x']"


def test_timeout_s_abc_is_clamped_to_default(client):
    result = _put(client, "llm", preset="deepseek", model="deepseek-chat", timeout_s="abc")
    assert result["status"] == 200
    assert client.get("/api/workspace").json()["providers"]["llm"]["timeout_s"] == provider_registry.DEFAULT_TIMEOUT_S


def test_ten_thousand_char_model_does_not_break_workspace(client):
    huge = "m" * 10000
    result = _put(client, "llm", preset="custom", model=huge, base_url="https://a.example/v1")
    assert result["status"] == 200, result["text"]
    assert "Traceback" not in result["text"]
    assert client.get("/api/workspace").status_code == 200


def test_preset_none_and_numeric_never_500(client):
    assert _put(client, "llm", preset=None, model="m")["status"] == 200
    numeric = _put(client, "llm", preset=123, model="m")
    assert numeric["status"] == 400
    assert "未知的服务商" in numeric["text"]


def test_unknown_kind_returns_structured_failure(client):
    response = client.post(
        "/api/workspace/providers/bogus/test",
        json={"preset": "custom", "model": "m", "base_url": "https://a.example/v1"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is False
    assert body["code"] == "model"


def test_omitted_api_key_keeps_stored_key(client):
    _put(client, "llm", preset="deepseek", model="deepseek-chat", api_key="sk-keep-00003333")
    _put(client, "llm", model="deepseek-reasoner")
    provider = client.get("/api/workspace").json()["providers"]["llm"]
    assert provider["key_hint"] == "••••3333"
    assert provider["key_set"] is True


def test_clear_key_true_clears_and_key_source_becomes_none(client):
    _put(client, "llm", preset="deepseek", model="deepseek-chat", api_key="sk-clear-00004444")
    _put(client, "llm", clear_key=True)
    provider = client.get("/api/workspace").json()["providers"]["llm"]
    assert provider["key_set"] is False
    assert provider["key_hint"] == ""
    assert provider["key_source"] == "none"


def test_clear_key_wins_over_new_key_in_same_payload(client):
    _put(client, "llm", preset="deepseek", model="deepseek-chat", api_key="sk-old-00005555")
    _put(client, "llm", api_key="sk-new-00006666", clear_key=True)
    assert client.get("/api/workspace").json()["providers"]["llm"]["key_set"] is False


def test_blank_api_key_does_not_clear_existing(client):
    _put(client, "llm", preset="deepseek", model="deepseek-chat", api_key="sk-blank-00007777")
    _put(client, "llm", api_key="")
    assert client.get("/api/workspace").json()["providers"]["llm"]["key_hint"] == "••••7777"


def test_unsupported_protocol_is_rejected_on_call_path_without_network(upstream):
    with pytest.raises(provider_registry.IntegrationError, match="该协议暂未支持"):
        provider_registry.chat_url("https://a.example/v1", "anthropic-messages")
    with pytest.raises(provider_registry.IntegrationError, match="该协议暂未支持"):
        provider_registry.images_url("https://a.example/v1", "gemini-generate")
    assert upstream.calls == []


def test_resolve_marks_unsupported_protocol_and_redact_maps_code():
    runtime = provider_registry.resolve(
        "llm", override={"preset": "custom", "protocol": "anthropic-messages", "model": "m"}
    )
    assert runtime["protocol"] == "anthropic-messages"
    error = provider_registry.redact_error(provider_registry.IntegrationError("该协议暂未支持"))
    assert error["code"] == "unsupported_protocol"


def test_provider_test_route_rejects_foreign_host(client):
    response = client.post(
        "/api/workspace/providers/llm/test",
        json={"preset": "deepseek", "model": "deepseek-chat"},
        headers={"host": "evil.example.com"},
    )
    assert response.status_code == 421
    assert response.json()["status"] == "misdirected"


def test_provider_test_route_rejects_cross_origin_write(client):
    response = client.post(
        "/api/workspace/providers/llm/test",
        json={"preset": "deepseek", "model": "deepseek-chat"},
        headers={"origin": "http://evil.example"},
    )
    assert response.status_code == 403
    assert response.json()["status"] == "forbidden"


def test_provider_test_route_is_registered_as_sensitive():
    rule = access_control.match_sensitive("POST", "/api/workspace/providers/llm/test")
    assert rule is not None
    assert "供应商" in rule.description or "API Key" in rule.description


def test_repeated_test_calls_do_not_touch_workspace_file(client, upstream, tmp_path):
    _put(client, "llm", preset="deepseek", model="deepseek-chat", api_key="sk-no-write-00009999")
    workspace = tmp_path / "workspace.json"
    before = (workspace.stat().st_mtime_ns, workspace.stat().st_size)
    files_before = sorted(item.name for item in tmp_path.iterdir())
    upstream.mode = "ok"
    for _ in range(5):
        result = _test(client, "llm", preset="deepseek", model="deepseek-chat", base_url="https://a.example/v1")
        assert result["ok"] is True
    after = (workspace.stat().st_mtime_ns, workspace.stat().st_size)
    assert after == before
    assert len(upstream.calls) == 5
    assert sorted(item.name for item in tmp_path.iterdir()) == files_before


def test_concurrent_workspace_put_does_not_lose_writes(client, tmp_path):
    """P2-1：20 线程并发 PUT 都应 200，落盘文件最终仍是完整 v3 JSON。"""
    results: list[int] = []
    errors: list[BaseException] = []

    def worker(index: int) -> None:
        try:
            response = client.put(
                "/api/workspace",
                json={
                    "providers": {
                        "llm": {
                            "preset": "deepseek",
                            "model": "deepseek-chat",
                            "api_key": f"sk-concurrent-{index:04d}",
                        }
                    }
                },
            )
            results.append(response.status_code)
        except BaseException as exc:  # noqa: BLE001 - 线程里的异常要在主线程断言
            errors.append(exc)

    threads = [threading.Thread(target=worker, args=(index,)) for index in range(20)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=30)

    assert errors == []
    assert results == [200] * 20
    stored = json.loads((tmp_path / "workspace.json").read_text(encoding="utf-8"))
    assert stored["version"] == 3
    assert stored["providers"]["llm"]["model"] == "deepseek-chat"


def test_malformed_workspace_is_rebuilt_not_crashed(client, tmp_path):
    """P2-2：version 非 int、providers 非 dict 的脏文件不应 500。"""
    workspace = tmp_path / "workspace.json"
    workspace.write_text(
        '{"version": "abc", "providers": ["bad"], "api_key": "sk-malformed-0000123"}',
        encoding="utf-8",
    )
    response = client.get("/api/workspace")
    assert response.status_code == 200
    body = response.json()
    assert body["version"] == 3
    assert isinstance(body["providers"], dict)
    assert set(body["providers"]) == {"llm", "vlm", "image"}


def test_corrupt_workspace_is_quarantined(client, tmp_path):
    """P2-2：整体损坏的 JSON 先改名备份再重建，服务保持可用。"""
    workspace = tmp_path / "workspace.json"
    workspace.write_text("not-a-json{{{", encoding="utf-8")
    response = client.get("/api/workspace")
    assert response.status_code == 200
    assert response.json()["version"] == 3
    backups = sorted(item.name for item in tmp_path.iterdir() if ".corrupt-" in item.name)
    assert len(backups) == 1
    assert (tmp_path / backups[0]).read_text(encoding="utf-8") == "not-a-json{{{"
    # load 语义是「内存里重建、不写盘」；下一次保存才落盘新配置。
    assert not workspace.exists()
    result = _put(client, "llm", preset="deepseek", model="deepseek-chat", api_key="sk-rebuild-0000123")
    assert result["status"] == 200
    stored = json.loads(workspace.read_text(encoding="utf-8"))
    assert stored["version"] == 3


def test_oversized_provider_fields_are_clamped(client):
    """P2-3：超长 base_url/model 被截断而不是 500 或原样落盘。"""
    long_model = "m" * 5000
    long_base = "https://example.com/" + "a" * 1000
    result = _put(client, "llm", preset="custom", model=long_model, base_url=long_base)
    assert result["status"] == 200
    provider = result["json"]["providers"]["llm"]
    assert len(provider["model"]) <= 200
    assert len(provider["base_url"]) <= 400
