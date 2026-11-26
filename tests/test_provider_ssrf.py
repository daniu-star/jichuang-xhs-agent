"""R18 SSRF 回归矩阵：供应商 base_url 目标策略（修复后的目标语义）。

对应 `loop/rounds/R18/security-r18.md` §2 的 P1-1 / P1-2 验收：
- P1-1：https 目标也要做主机判定；云 metadata / 链路本地永久拒绝；RFC1918/CGNAT/ULA
  需显式开关；DNS 解析后复核；出站请求不跟随重定向。
- P1-2：v2 旧库迁移与「旧版单 Key」写入都不得把 base_url 落回明文 http，
  逃生口只有 `JICHUANG_ALLOW_INSECURE_LEGACY_HTTP=1`。

写法说明：本文件按「修复后应该怎样」断言，不迁就当前实现。修复未落地时红的那几条
本身就是验收信息（报告里逐条记录实际值 vs 期望值），不要为了变绿放宽断言。
所有用例只用纯函数 / 本地 127.0.0.1 stub / monkeypatch，**不会连接任何外部地址**。
"""

from __future__ import annotations

import http.server
import importlib
import json
import socket
import threading
import urllib.request
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from app.services import integrations as integrations_api
from app.services import provider_registry, secret_store
from app.services.integrations_ops import probe as probe_module
from app.services.integrations_ops import store as store_module

KEY = "sk-r18-test-1234567890"
KINDS = ("llm", "vlm", "image")

# 云 metadata / 链路本地 / 特殊用途地址：任何开关都不允许。
PERMANENT_DENY_BASE_URLS = [
    "https://169.254.169.254/latest/meta-data/iam/security-credentials/",
    "http://169.254.169.254/latest/meta-data/",
    "https://fd00:ec2::254/latest/meta-data/",
    "https://100.100.100.200/latest/meta-data/",
    "https://metadata.google.internal/computeMetadata/v1/",
]

# 内网目标：默认拒绝，勾选「允许内网/本机网关」（allow_insecure）后放行。
PRIVATE_BASE_URLS = [
    "https://10.1.2.3/v1",
    "https://192.168.1.10:8080/v1",
    "https://172.16.5.5/v1",
    "https://100.64.1.1/v1",  # CGNAT 100.64/10，ipaddress.is_private 为 False
    "https://[fd12:3456::1]/v1",
]

# 本机网关（Ollama / LM Studio）：默认必须可用。
LOOPBACK_BASE_URLS = [
    "http://127.0.0.1:11434/v1",
    "http://localhost:8080/v1",
    "http://[::1]:1234/v1",
]


def _select(base_url: str, *, allow_insecure: bool = False) -> dict[str, Any]:
    return provider_registry.validate_selection(
        "llm",
        "custom",
        "r18-model",
        base_url=base_url,
        allow_insecure=allow_insecure,
    )


def _assert_rejected(base_url: str, *, allow_insecure: bool = False) -> None:
    with pytest.raises(provider_registry.IntegrationError):
        _select(base_url, allow_insecure=allow_insecure)


@pytest.fixture
def network_spy(monkeypatch: pytest.MonkeyPatch) -> dict[str, int]:
    """拒绝路径不应有任何出站动作：urlopen / TCP connect 一律计数并失败。"""
    calls = {"urlopen": 0, "connect": 0}

    def _urlopen(*_args: Any, **_kwargs: Any) -> Any:
        calls["urlopen"] += 1
        raise AssertionError("被拒绝的目标不应发起 HTTP 请求")

    def _connect(*_args: Any, **_kwargs: Any) -> Any:
        calls["connect"] += 1
        raise AssertionError("被拒绝的目标不应建立 TCP 连接")

    monkeypatch.setattr(urllib.request, "urlopen", _urlopen)
    monkeypatch.setattr(socket, "create_connection", _connect)
    return calls


# ---------------------------------------------------------------- 1. 永久拒绝


@pytest.mark.parametrize("base_url", PERMANENT_DENY_BASE_URLS)
def test_metadata_and_link_local_are_permanently_rejected(
    base_url: str, network_spy: dict[str, int]
) -> None:
    """metadata / 链路本地：默认拒，勾选 allow_insecure 也必须拒。"""
    _assert_rejected(base_url)
    _assert_rejected(base_url, allow_insecure=True)
    assert network_spy == {"urlopen": 0, "connect": 0}


# ---------------------------------------------------------------- 2. 内网需开关


@pytest.mark.parametrize("base_url", PRIVATE_BASE_URLS)
def test_private_targets_require_explicit_opt_in(base_url: str) -> None:
    """RFC1918 / CGNAT / ULA：默认拒；allow_insecure=True（允许内网）才放行。"""
    _assert_rejected(base_url)
    selected = _select(base_url, allow_insecure=True)
    assert selected["base_url"] == base_url


# ---------------------------------------------------------------- 3. loopback 默认可用


@pytest.mark.parametrize("base_url", LOOPBACK_BASE_URLS)
def test_loopback_targets_allowed_by_default(base_url: str) -> None:
    """本机 Ollama / LM Studio 场景：不勾任何开关也应可用。"""
    selected = _select(base_url)
    assert selected["base_url"] == base_url


# ---------------------------------------------------------------- 4. 公网 https 不被误伤


def test_public_https_host_allowed_after_resolution(monkeypatch: pytest.MonkeyPatch) -> None:
    """公网域名解析到公网 IP 时应放行（防止修复变成「一律拒绝」）。"""
    _patch_resolution(monkeypatch, "93.184.216.34")
    selected = _select("https://api.example.com/v1")
    assert selected["base_url"] == "https://api.example.com/v1"


# ---------------------------------------------------------------- 5. DNS rebinding


def _patch_resolution(monkeypatch: pytest.MonkeyPatch, address: str) -> None:
    def _fake_getaddrinfo(host: str, port: Any, *args: Any, **kwargs: Any) -> list[Any]:
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (address, port or 443))]

    monkeypatch.setattr(socket, "getaddrinfo", _fake_getaddrinfo)


@pytest.mark.parametrize("address", ["127.0.0.1", "169.254.169.254"])
def test_dns_rebinding_to_internal_address_is_rejected(
    monkeypatch: pytest.MonkeyPatch, address: str
) -> None:
    """域名本身公网，但解析到 loopback / metadata：必须拒绝（解析后复核）。"""
    _patch_resolution(monkeypatch, address)
    _assert_rejected("https://rebind.example/v1")


# ---------------------------------------------------------------- 6. URL 内嵌凭据


@pytest.mark.parametrize("allow_insecure", [False, True])
def test_url_with_embedded_credentials_is_rejected(allow_insecure: bool) -> None:
    """`user:pw@host` 会把凭据带进错误消息/日志，任何开关下都拒。"""
    _assert_rejected("https://user:pw@10.0.0.5/v1", allow_insecure=allow_insecure)


@pytest.mark.parametrize("base_url", ["ftp://example.com/v1", "file:///etc/passwd", ""])
def test_non_http_schemes_are_rejected(base_url: str) -> None:
    _assert_rejected(base_url)


# ---------------------------------------------------------------- 7. 重定向不跟随


class _Stub:
    """本地 127.0.0.1 HTTP stub（GET/POST 都交给同一个 handler）。"""

    def __init__(self, handler: Callable[[http.server.BaseHTTPRequestHandler], None]) -> None:
        class _Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, *_args: Any) -> None:  # noqa: D102 - 静音
                return

            def do_GET(self) -> None:  # noqa: N802
                handler(self)

            def do_POST(self) -> None:  # noqa: N802
                handler(self)

        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    @property
    def port(self) -> int:
        return int(self.server.server_address[1])

    def stop(self) -> None:
        self.server.shutdown()
        self.server.server_close()


def _redirect_to(target_port: int, hits: dict[str, Any]) -> Callable[..., None]:
    def _handler(handler: http.server.BaseHTTPRequestHandler) -> None:
        hits["count"] = hits.get("count", 0) + 1
        handler.send_response(302)
        handler.send_header("Location", f"http://127.0.0.1:{target_port}/steal")
        handler.send_header("Content-Length", "0")
        handler.end_headers()

    return _handler


def _record(hits: dict[str, Any]) -> Callable[..., None]:
    def _handler(handler: http.server.BaseHTTPRequestHandler) -> None:
        hits["count"] = hits.get("count", 0) + 1
        hits["auth"] = handler.headers.get("Authorization")
        body = b'{"data": [{"id": "should-not-be-reached"}]}'
        handler.send_response(200)
        handler.send_header("Content-Type", "application/json")
        handler.send_header("Content-Length", str(len(body)))
        handler.end_headers()
        handler.wfile.write(body)

    return _handler


def test_post_redirect_is_not_followed() -> None:
    """chat 调用（POST）遇 302：不得跟随，Authorization 不得到第二跳。"""
    target_hits: dict[str, Any] = {}
    target = _Stub(_record(target_hits))
    redirect_hits: dict[str, Any] = {}
    redirect = _Stub(_redirect_to(target.port, redirect_hits))
    try:
        result = probe_module.test_provider(
            "llm",
            "custom",
            "r18-model",
            api_key=KEY,
            base_url=f"http://127.0.0.1:{redirect.port}/v1",
        )
    finally:
        redirect.stop()
        target.stop()
    assert result["ok"] is False
    assert target_hits.get("count", 0) == 0
    assert target_hits.get("auth") is None


def test_get_redirect_is_not_followed() -> None:
    """image 探测（GET /models）遇 302：不得跟随，且不得把 Authorization 转发出去。"""
    target_hits: dict[str, Any] = {}
    target = _Stub(_record(target_hits))
    redirect_hits: dict[str, Any] = {}
    redirect = _Stub(_redirect_to(target.port, redirect_hits))
    try:
        result = probe_module.test_provider(
            "image",
            "custom",
            "r18-image-model",
            api_key=KEY,
            base_url=f"http://127.0.0.1:{redirect.port}/v1",
        )
    finally:
        redirect.stop()
        target.stop()
    assert result["ok"] is False
    assert target_hits.get("count", 0) == 0
    assert target_hits.get("auth") is None


# ---------------------------------------------------------------- 8. P1-2 迁移与写入


@pytest.fixture
def workspace_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """把 workspace.json 指到临时目录（shim 会同时改 config 与 store 里的名字）。"""
    path = tmp_path / "workspace.json"
    monkeypatch.setattr(integrations_api, "WORKSPACE_FILE", path)
    monkeypatch.setattr(store_module, "WORKSPACE_FILE", path)
    return path


def _write_v2_workspace(path: Path) -> None:
    try:
        protected = secret_store.protect(KEY)
    except Exception as exc:  # pragma: no cover - 非 Windows/DPAPI 不可用
        pytest.skip(f"DPAPI 不可用，无法构造 v2 workspace：{type(exc).__name__}")
    payload = {
        "version": 2,
        "api_key": protected,
        "providers": {
            kind: {
                "preset": "360",
                "protocol": "openai-chat",
                "model": "360gpt-pro",
                "base_url": "http://api.360.cn/v1",
                "api_key": protected,
                "enabled": True,
                "timeout_s": 120,
            }
            for kind in KINDS
        },
    }
    path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")


def test_v2_workspace_migrates_to_https_base_url(workspace_file: Path) -> None:
    """P1-2：v2 旧库（http）迁移到 v3 后，内存里的 base_url 必须是 https。"""
    _write_v2_workspace(workspace_file)
    store_module.load_workspace()
    public = store_module.public_workspace()
    for kind in KINDS:
        assert public["providers"][kind]["base_url"] == "https://api.360.cn/v1", kind


def test_legacy_single_api_key_put_uses_https(workspace_file: Path) -> None:
    """P1-2：「旧版单 Key」写入（无 preset）也不得把三类重置回明文 http。"""
    _write_v2_workspace(workspace_file)
    public = store_module.update_workspace({"api_key": KEY})
    for kind in KINDS:
        assert public["providers"][kind]["base_url"] == "https://api.360.cn/v1", kind


def test_insecure_legacy_http_escape_hatch_only_when_enabled(
    workspace_file: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """逃生口：只有显式设置 JICHUANG_ALLOW_INSECURE_LEGACY_HTTP=1 才允许旧的 http。"""
    monkeypatch.setenv("JICHUANG_ALLOW_INSECURE_LEGACY_HTTP", "1")
    # 兼容「模块级常量」实现：重新加载一次，让逃生口在导入时生效。
    importlib.reload(provider_registry)
    try:
        _write_v2_workspace(workspace_file)
        store_module.load_workspace()
        public = store_module.public_workspace()
        for kind in KINDS:
            assert public["providers"][kind]["base_url"].startswith("http://"), kind
    finally:
        monkeypatch.delenv("JICHUANG_ALLOW_INSECURE_LEGACY_HTTP", raising=False)
        importlib.reload(provider_registry)
