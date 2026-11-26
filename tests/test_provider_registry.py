"""R18：供应商注册表单元测试（合同 §8 矩阵的单元部分）。

只测纯计算：预设完整性、resolve 优先级、env 不覆盖用户配置、FORCE_ENV
恢复旧行为、http 非本机被拒 / allow_insecure 放行、未知 preset/model、
自定义必填 base_url、错误脱敏、v2→v3 内存迁移幂等。
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request

import pytest

from app.services import integrations, provider_registry
from app.services.provider_registry import IntegrationError

ALL_ENV_KEYS = (
    "JICHUANG_360_API_KEY",
    "JICHUANG_IMAGE_API_KEY",
    "JICHUANG_360_LLM_API_KEY",
    "JICHUANG_360_VLM_API_KEY",
    "JICHUANG_360_IMAGE_API_KEY",
    "JICHUANG_360_LLM_MODEL",
    "JICHUANG_360_VLM_MODEL",
    "JICHUANG_360_IMAGE_MODEL",
    "JICHUANG_FORCE_ENV",
)


@pytest.fixture()
def clean_env(monkeypatch):
    for name in ALL_ENV_KEYS:
        monkeypatch.delenv(name, raising=False)


def test_contract_presets_are_complete(clean_env):
    """合同 §4 的 base_url 与模型清单逐字落地。"""
    expected = {
        "360": {
            "base_url": "https://api.360.cn/v1",
            "llm": ["bytedance/doubao-seed-2-1-pro"],
            "vlm": ["google/gemini-3.8-flash"],
            "image": [
                "openai/gpt-image-2.5-sunburst",
                "openai/gpt-image-2.5-flare",
            ],
        },
        "deepseek": {
            "base_url": "https://api.deepseek.com/v1",
            "llm": ["deepseek-chat", "deepseek-reasoner"],
        },
        "openai": {
            "base_url": "https://api.openai.com/v1",
            "llm": ["gpt-5.1", "gpt-5.1-mini", "gpt-4.1"],
            "vlm": ["gpt-5.1", "gpt-4.1-mini"],
            "image": ["gpt-image-2.5"],
        },
        "qwen": {
            "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
            "llm": ["qwen-max", "qwen-plus"],
            "vlm": ["qwen-vl-max"],
            "image": ["wanx2.1-t2i-turbo"],
        },
    }
    for preset_id, spec in expected.items():
        preset = provider_registry.get_preset(preset_id)
        assert preset["base_url"] == spec["base_url"], preset_id
        assert preset["base_url"].startswith("https://")
        for kind in ("llm", "vlm", "image"):
            if kind in spec:
                assert provider_registry.preset_models(preset_id, kind) == spec[kind]
    assert provider_registry.get_preset("custom")["base_url"] == ""


def test_catalog_exposes_presets_without_secrets(clean_env):
    catalog = provider_registry.catalog()
    assert set(catalog) == {"llm", "vlm", "image"}
    text = json.dumps(catalog, ensure_ascii=False)
    assert "api_key" not in text and "sk-" not in text
    for kind, entry in catalog.items():
        assert entry["label"]
        ids = [item["id"] for item in entry["presets"]]
        assert "360" in ids and "custom" in ids
        for item in entry["presets"]:
            assert set(item) == {"id", "label", "base_url", "protocol", "models"}
            assert item["protocol"] in provider_registry.SUPPORTED_PROTOCOLS


def test_resolve_priority_override_config_env_default(clean_env, monkeypatch):
    monkeypatch.setenv("JICHUANG_360_LLM_API_KEY", "sk-env-12345678")
    monkeypatch.setenv("JICHUANG_360_LLM_MODEL", "env-model")
    default = provider_registry.resolve("llm")
    assert default["preset"] == "360"
    assert default["base_url"] == "https://api.360.cn/v1"
    assert default["api_key"] == "sk-env-12345678"
    assert default["key_source"] == "managed"
    assert default["model"] == "env-model"

    config = {
        "preset": "deepseek",
        "base_url": "https://api.deepseek.com/v1",
        "model": "deepseek-chat",
        "api_key": "sk-config-1234",
    }
    from_config = provider_registry.resolve("llm", config=config)
    assert from_config["api_key"] == "sk-config-1234"
    assert from_config["key_source"] == "user"
    assert from_config["model"] == "deepseek-chat"
    assert from_config["base_url"] == "https://api.deepseek.com/v1"

    override = {"api_key": "sk-override-12", "model": "bytedance/doubao-seed-2-1-pro"}
    from_override = provider_registry.resolve("llm", config=config, override=override)
    assert from_override["api_key"] == "sk-override-12"
    assert from_override["model"] == "bytedance/doubao-seed-2-1-pro"


def test_force_env_restores_legacy_override(clean_env, monkeypatch):
    monkeypatch.setenv("JICHUANG_FORCE_ENV", "1")
    monkeypatch.setenv("JICHUANG_360_API_KEY", "sk-managed-12345678")
    config = {
        "preset": "openai",
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-5.1",
        "api_key": "",
    }
    resolved = provider_registry.resolve("llm", config=config)
    assert resolved["force_env"] is True
    # P1-2 行为变更：360 网关默认走 https，http 仅在逃生口开关下允许。
    assert resolved["base_url"] == "https://api.360.cn/v1"
    assert resolved["api_key"] == "sk-managed-12345678"
    assert resolved["key_source"] == "managed"


def test_validate_selection_rejects_unknown_preset_and_model(clean_env):
    with pytest.raises(IntegrationError, match="未知的服务商"):
        provider_registry.validate_selection("llm", "nope", "x", "")
    with pytest.raises(IntegrationError, match="该服务商不支持这个模型"):
        provider_registry.validate_selection("llm", "360", "gpt-5.1", "")
    with pytest.raises(IntegrationError, match="请先选择模型"):
        provider_registry.validate_selection("llm", "360", "", "")
    with pytest.raises(IntegrationError, match="自定义服务商必须填写接口地址"):
        provider_registry.validate_selection("llm", "custom", "x", "")
    # deepseek 只有 llm：拿它配 vlm 必须被拒。
    with pytest.raises(IntegrationError, match="该服务商不支持这个模型"):
        provider_registry.validate_selection("vlm", "deepseek", "deepseek-chat", "")


def test_http_only_allowed_for_local_or_private_unless_forced(clean_env):
    with pytest.raises(IntegrationError, match="必须使用 https"):
        provider_registry.validate_selection(
            "llm", "custom", "m", "http://api.example.com/v1"
        )
    allowed = provider_registry.validate_selection(
        "llm", "custom", "m", "http://api.example.com/v1", allow_insecure=True
    )
    assert allowed["base_url"].startswith("http://")
    local = provider_registry.validate_selection(
        "llm", "custom", "m", "http://127.0.0.1:9000/v1"
    )
    assert local["base_url"].startswith("http://127.0.0.1")


@pytest.mark.parametrize(
    ("host", "expected"),
    [
        ("localhost", True),
        ("127.0.0.1", True),
        ("::1", True),
        ("10.0.0.5", True),
        ("192.168.1.20", True),
        ("172.16.3.4", True),
        ("172.32.3.4", False),
        ("api.360.cn", False),
        ("", False),
    ],
)
def test_is_local_or_private(host, expected):
    assert provider_registry.is_local_or_private(host) is expected


def test_url_assembly_is_idempotent_and_protocol_gated(clean_env):
    assert provider_registry.chat_url("https://a/v1") == "https://a/v1/chat/completions"
    assert (
        provider_registry.chat_url("https://a/v1/chat/completions")
        == "https://a/v1/chat/completions"
    )
    assert provider_registry.images_url("https://a/v1") == "https://a/v1/images/generations"
    assert provider_registry.models_url("https://a/v1") == "https://a/v1/models"
    with pytest.raises(IntegrationError, match="该协议暂未支持"):
        provider_registry.chat_url("https://a/v1", "anthropic-messages")


def test_mask_key_and_redact_error(clean_env):
    assert provider_registry.mask_key("") == ""
    assert provider_registry.mask_key("sk-12345") == "••••"
    assert provider_registry.mask_key("sk-abcdef12345678") == "••••5678"

    auth = urllib.error.HTTPError("https://up", 401, "no", {}, None)
    auth_result = provider_registry.redact_error(auth)
    assert auth_result["code"] == "auth"
    rate = urllib.error.HTTPError("https://up", 429, "no", {}, None)
    rate_result = provider_registry.redact_error(rate)
    assert rate_result["code"] == "rate_limit"
    notfound = urllib.error.HTTPError("https://up", 404, "no", {}, None)
    notfound_result = provider_registry.redact_error(notfound)
    assert notfound_result["code"] == "model"
    url_error = urllib.error.URLError(ConnectionRefusedError("refused"))
    assert provider_registry.redact_error(url_error)["code"] == "base_url"
    timeout = urllib.error.URLError(TimeoutError("timed out"))
    assert provider_registry.redact_error(timeout)["code"] == "timeout"
    unsupported = IntegrationError("该协议暂未支持")
    assert provider_registry.redact_error(unsupported)["code"] == "unsupported_protocol"
    # 任何分类都不能把上游 URL 或响应体带出来。
    for result in (auth_result, rate_result, notfound_result):
        assert "https://up" not in result["message"]
        assert "no" not in result["message"].split("（")[0]


def test_v2_workspace_upgrades_in_memory_and_does_not_write(tmp_path, monkeypatch, clean_env):
    workspace = tmp_path / "workspace.json"
    original = {"version": 2, "api_key": "sk-legacy-12345678"}
    workspace.write_text(json.dumps(original), encoding="utf-8")
    monkeypatch.setattr(integrations, "WORKSPACE_FILE", workspace)

    public = integrations.public_workspace()
    assert public["version"] == 3
    assert public["catalog"]["llm"]["presets"]
    # v2 语义：统一 key 兜到三类 + 历史网关升级为 https
    for kind in ("llm", "vlm", "image"):
        provider = public["providers"][kind]
        assert provider["base_url"] == "https://api.360.cn/v1"
        assert provider["configured"] is True
        assert provider["key_source"] == "user"
        assert "sk-legacy" not in json.dumps(public, ensure_ascii=False)
    assert public["api_key_hint"].endswith("5678")
    # 幂等且 **不写盘**：load 两次文件字节都不变。
    again = integrations.public_workspace()
    assert again["providers"]["llm"]["base_url"] == "https://api.360.cn/v1"
    assert workspace.read_bytes() == json.dumps(original).encode("utf-8")
    assert not (tmp_path / "workspace.json.tmp").exists()


def test_key_source_reports_managed_env(clean_env, monkeypatch, tmp_path):
    monkeypatch.setenv("JICHUANG_360_API_KEY", "sk-managed-12345678")
    monkeypatch.setattr(integrations, "WORKSPACE_FILE", tmp_path / "workspace.json")
    public = integrations.public_workspace()
    assert public["key_source"] == "managed"
    assert public["providers"]["llm"]["key_source"] == "managed"
    assert public["api_key_hint"] == "（由平台提供）"
    assert "5678" not in public["api_key_hint"]
