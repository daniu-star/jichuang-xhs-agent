"""模型供应商注册表：预设、协议、解析优先级、URL 组装与错误脱敏。

设计合同见 ``docs/供应商配置设计.md``（v3）。本模块只做纯计算，不读写
``workspace.json``、不触碰网络；所有落盘与调用由 ``app.services.integrations``
负责，这样单元测试可以完全不碰真实数据目录。

关键约束：
- 预设表里的 ``base_url`` 与模型清单是合同的一部分，改这里要同步文档与前端；
- ``resolve()`` 的优先级是 请求 override > 用户配置 > 环境变量 > 内置默认；
- 历史上 ``http://api.360.cn/v1`` 是硬编码常量。R18 安全修复后旧路径默认也走
  https；只有 ``JICHUANG_ALLOW_INSECURE_LEGACY_HTTP=1``（内网代理/离线环境临时
  开关）才退回 http。新配置一律走预设（https）。
- 错误一律给「固定中文 + 错误码」，不回显上游响应体、URL 或密钥。
- 出站目标策略（P1-1）：本机 loopback 默认允许（Ollama / LM Studio）；RFC1918、
  CGNAT、ULA、0.0.0.0 需显式 ``allow_insecure``（界面文案「允许访问内网/本机网
  关」）；链路本地与云 metadata 永久拒绝。发请求前还要解析域名复核 IP（防 DNS
  rebinding），并禁用重定向（避免把 Authorization 带到上游指定的下一跳）。
"""

from __future__ import annotations

import ipaddress
import os
import re
import socket
import urllib.request
from typing import Any
from urllib.parse import urlsplit

KINDS: tuple[str, ...] = ("llm", "vlm", "image")
KIND_LABELS = {
    "llm": "文案 LLM",
    "vlm": "图片理解 VLM",
    "image": "配图生成",
}

PROTOCOLS: tuple[str, ...] = (
    "openai-chat",
    "openai-images",
    "anthropic-messages",
    "gemini-generate",
)
SUPPORTED_PROTOCOLS = frozenset({"openai-chat", "openai-images"})
IMAGE_PROTOCOL = "openai-images"

DEFAULT_PRESET = "360"
# P1-2：旧版单 Key 与 v2→v3 迁移也必须落 https；http 只在逃生口下保留。
LEGACY_BASE_URL = "https://api.360.cn/v1"
LEGACY_HTTP_BASE_URL = "http://api.360.cn/v1"
INSECURE_LEGACY_HTTP_ENV = "JICHUANG_ALLOW_INSECURE_LEGACY_HTTP"
DEFAULT_TIMEOUT_S = 120
MIN_TIMEOUT_S = 5
MAX_TIMEOUT_S = 300

DEFAULT_MODELS = {
    "llm": "bytedance/doubao-seed-2-1-pro",
    "vlm": "google/gemini-3.8-flash",
    "image": "openai/gpt-image-2.5-sunburst",
}

# 合同 §4：base_url 与模型清单逐字照抄。``custom`` 由用户填 base_url/model。
PRESETS: dict[str, dict[str, Any]] = {
    "360": {
        "id": "360",
        "label": "360 智脑",
        "base_url": "https://api.360.cn/v1",
        "protocol": "openai-chat",
        "kinds": {
            "llm": ["bytedance/doubao-seed-2-1-pro"],
            "vlm": ["google/gemini-3.8-flash"],
            "image": [
                "openai/gpt-image-2.5-sunburst",
                "openai/gpt-image-2.5-flare",
            ],
        },
    },
    "deepseek": {
        "id": "deepseek",
        "label": "DeepSeek",
        "base_url": "https://api.deepseek.com/v1",
        "protocol": "openai-chat",
        "kinds": {
            "llm": ["deepseek-chat", "deepseek-reasoner"],
        },
    },
    "openai": {
        "id": "openai",
        "label": "OpenAI",
        "base_url": "https://api.openai.com/v1",
        "protocol": "openai-chat",
        "kinds": {
            "llm": ["gpt-5.1", "gpt-5.1-mini", "gpt-4.1"],
            "vlm": ["gpt-5.1", "gpt-4.1-mini"],
            "image": ["gpt-image-2.5"],
        },
    },
    "qwen": {
        "id": "qwen",
        "label": "通义千问",
        "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "protocol": "openai-chat",
        "kinds": {
            "llm": ["qwen-max", "qwen-plus"],
            "vlm": ["qwen-vl-max"],
            "image": ["wanx2.1-t2i-turbo"],
        },
    },
    "custom": {
        "id": "custom",
        "label": "自定义",
        "base_url": "",
        "protocol": "openai-chat",
        "kinds": {},
    },
}


# 异常类型放在独立稳定模块：本模块会被测试 reload（逃生口用例），
# 若类定义在这里，每次 reload 都会换一个类对象，调用方的 except 会失效。
# 这里只做 re-export，保持 `provider_registry.IntegrationError` 这个名字可用。
from app.services.integration_errors import IntegrationError  # noqa: E402


def _ensure_kind(kind: str) -> str:
    clean = (kind or "").strip()
    if clean not in KINDS:
        raise IntegrationError("未知的模型类型")
    return clean


def preset_entries() -> list[dict[str, Any]]:
    return list(PRESETS.values())


def get_preset(preset_id: str) -> dict[str, Any]:
    return PRESETS.get((preset_id or "").strip(), {})


def preset_models(preset_id: str, kind: str) -> list[str]:
    preset = get_preset(preset_id)
    models = (preset.get("kinds") or {}).get(kind) or []
    return [str(item) for item in models]


def protocol_for(preset_id: str, kind: str) -> str:
    """配图固定走 openai-images，其余走预设协议（自定义同）。"""
    if kind == "image":
        return IMAGE_PROTOCOL
    preset = get_preset(preset_id)
    return str(preset.get("protocol") or "openai-chat")


def supports(kind: str, preset_id: str) -> bool:
    """该预设是否支持该类模型；``custom`` 永远支持（由用户填）。"""
    clean = (preset_id or "").strip()
    if clean == "custom":
        return True
    preset = PRESETS.get(clean)
    if not preset:
        return False
    return bool((preset.get("kinds") or {}).get(kind))


def catalog() -> dict[str, dict[str, Any]]:
    """GET /api/workspace 的 catalog：按 kind 列出支持的预设与模型。"""
    result: dict[str, dict[str, Any]] = {}
    for kind in KINDS:
        entries: list[dict[str, Any]] = []
        for preset in PRESETS.values():
            models = preset_models(preset["id"], kind)
            if preset["id"] != "custom" and not models:
                continue
            entries.append(
                {
                    "id": preset["id"],
                    "label": preset["label"],
                    "base_url": preset["base_url"],
                    "protocol": protocol_for(preset["id"], kind),
                    "models": models if preset["id"] != "custom" else [],
                }
            )
        result[kind] = {"label": KIND_LABELS[kind], "presets": entries}
    return result


_LOOPBACK_HOSTS = frozenset({"localhost", "127.0.0.1", "::1", "::ffff:127.0.0.1"})

# 永久拒绝（任何开关都不放行）：链路本地 + 云 metadata。
_DENY_IP_NETWORKS = (
    ipaddress.ip_network("169.254.0.0/16"),
    ipaddress.ip_network("fd00:ec2::254/128"),
    ipaddress.ip_network("100.100.100.200/32"),
)

# 内网：默认拒绝，勾选「允许访问内网/本机网关」（allow_insecure）后放行。
_PRIVATE_IP_NETWORKS = (
    ipaddress.ip_network("10.0.0.0/8"),
    ipaddress.ip_network("172.16.0.0/12"),
    ipaddress.ip_network("192.168.0.0/16"),
    ipaddress.ip_network("100.64.0.0/10"),  # CGNAT，ipaddress.is_private 为 False
    ipaddress.ip_network("fc00::/7"),  # ULA
    ipaddress.ip_network("0.0.0.0/32"),
)


def allow_insecure_legacy_http() -> bool:
    """逃生口：只有显式 ``JICHUANG_ALLOW_INSECURE_LEGACY_HTTP=1`` 才允许旧 http。"""
    return os.getenv(INSECURE_LEGACY_HTTP_ENV, "").strip() == "1"


def legacy_base_url() -> str:
    """旧版 360 网关地址：默认 https；仅逃生口开启时退回 http（内网代理/离线）。"""
    return LEGACY_HTTP_BASE_URL if allow_insecure_legacy_http() else LEGACY_BASE_URL


def _literal_ip(host: str) -> ipaddress._BaseAddress | None:  # noqa: SLF001 - 标准库类型
    try:
        return ipaddress.ip_address((host or "").strip())
    except ValueError:
        return None


def _ip_class(address: ipaddress._BaseAddress) -> str:
    for network in _DENY_IP_NETWORKS:
        if address in network:
            return "deny"
    if address.is_loopback:
        return "loopback"
    for network in _PRIVATE_IP_NETWORKS:
        if address in network:
            return "private"
    return "public"


def _host_class(host: str) -> str:
    """按主机名/字面 IP 做第一层分类：deny / loopback / private / public。"""
    clean = (host or "").strip().lower()
    if not clean:
        return "deny"
    if "metadata" in clean:
        return "deny"
    if clean in _LOOPBACK_HOSTS or clean.startswith("127."):
        return "loopback"
    address = _literal_ip(clean)
    if address is not None:
        return _ip_class(address)
    return "public"


def is_local_or_private(host: str) -> bool:
    """本机或内网地址？用于界面提示与历史调用（分类细节见 ``_host_class``）。"""
    return _host_class(host) in {"loopback", "private"}


def _resolve_host_ips(host: str, port: int) -> list[str]:
    """解析主机名；失败返回空列表（请求阶段再按 base_url 错误分类）。"""
    try:
        infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except (OSError, ValueError):
        return []
    addresses: list[str] = []
    for info in infos:
        address = info[4][0]
        if isinstance(address, str) and address not in addresses:
            addresses.append(address)
    return addresses


def _check_resolved_ips(
    addresses: list[str], *, host_class: str, allow_insecure: bool
) -> None:
    """解析后复核：防 DNS rebinding（公网域名解析到本机/内网/元数据）。"""
    for raw in addresses:
        address = _literal_ip(raw)
        if address is None:
            continue
        category = _ip_class(address)
        if category == "deny":
            raise IntegrationError(
                "接口地址解析到链路本地或云元数据地址，不允许访问；"
                "请检查域名解析是否被改写"
            )
        if category == "loopback" and host_class != "loopback":
            raise IntegrationError(
                "接口地址解析到本机地址，已拒绝（防止 DNS 重绑定）；"
                "本机服务请直接填写 127.0.0.1 / localhost"
            )
        if category == "private" and not allow_insecure:
            raise IntegrationError(
                "接口地址解析到内网地址；确需访问内网/本机网关时请勾选"
                "「允许访问内网/本机网关」"
            )


def validate_selection(
    kind: str,
    preset: str,
    model: str,
    base_url: str = "",
    allow_insecure: bool = False,
    *,
    resolve_host: bool = True,
) -> dict[str, Any]:
    """校验「服务商 + 模型 + 接口地址」；失败抛 IntegrationError（路由转 400）。

    ``custom`` 的 base_url 必填；其它预设允许覆盖 base_url（例如走内网代理），
    但同样要过安全默认（https / 本机内网 http / 显式放行）。
    """
    clean_kind = _ensure_kind(kind)
    preset_id = str(preset or "").strip()
    if not preset_id:
        raise IntegrationError("请先选择服务商")
    if preset_id not in PRESETS:
        raise IntegrationError("未知的服务商")
    chosen_model = str(model or "").strip()
    if preset_id != "custom":
        models = preset_models(preset_id, clean_kind)
        if not models:
            raise IntegrationError("该服务商不支持这个模型")
        if not chosen_model:
            raise IntegrationError("请先选择模型")
        if chosen_model not in models:
            raise IntegrationError("该服务商不支持这个模型")
    elif not chosen_model:
        raise IntegrationError("请填写模型名称")
    candidate_url = str(base_url or "").strip() or PRESETS[preset_id]["base_url"]
    if not candidate_url:
        raise IntegrationError("自定义服务商必须填写接口地址")
    _validate_base_url(
        candidate_url, allow_insecure=allow_insecure, resolve_host=resolve_host
    )
    return {
        "preset": preset_id,
        "protocol": protocol_for(preset_id, clean_kind),
        "base_url": candidate_url,
        "model": chosen_model,
        "allow_insecure": bool(allow_insecure),
    }


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """拒绝跟随 3xx：避免 Authorization 被重定向带到其它主机（SSRF/凭据泄露）。"""

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: ANN001
        return None


_NO_REDIRECT_OPENER = urllib.request.build_opener(_NoRedirectHandler)
# 全局安装：真实请求不再跟随重定向；测试对 urllib.request.urlopen 的 monkeypatch 仍然生效。
urllib.request.install_opener(_NO_REDIRECT_OPENER)


def _validate_base_url(
    base_url: str,
    *,
    allow_insecure: bool,
    resolve_host: bool = True,
) -> None:
    """校验接口地址：https 默认；loopback 可用；内网需显式开关；元数据永久拒。"""
    clean = str(base_url or "").strip()
    if not clean or any(ch.isspace() for ch in clean):
        raise IntegrationError("接口地址格式不正确")
    try:
        parts = urlsplit(clean)
    except ValueError as exc:
        raise IntegrationError("接口地址格式不正确") from exc
    if parts.scheme not in {"http", "https"} or not parts.netloc:
        raise IntegrationError("接口地址必须以 http(s):// 开头")
    if parts.username or parts.password:
        raise IntegrationError("接口地址不能包含账号密码")
    host = (parts.hostname or "").strip().lower()
    if not host:
        raise IntegrationError("接口地址缺少主机名")
    host_class = _host_class(host)
    if host_class == "deny":
        raise IntegrationError("接口地址指向链路本地或云元数据地址，不允许访问")
    if host_class == "private" and not allow_insecure:
        raise IntegrationError(
            "接口地址指向内网主机；确需访问内网/本机网关时请勾选"
            "「允许访问内网/本机网关」"
        )
    if parts.scheme == "http" and host_class != "loopback" and not allow_insecure:
        raise IntegrationError(
            "接口地址必须使用 https；http 只允许本机地址。"
            "确需使用非本机 http 时请勾选「允许访问内网/本机网关」"
        )
    try:
        port = parts.port
    except ValueError as exc:
        raise IntegrationError("接口地址端口格式不正确") from exc
    if resolve_host:
        default_port = 443 if parts.scheme == "https" else 80
        addresses = _resolve_host_ips(host, port or default_port)
        _check_resolved_ips(
            addresses, host_class=host_class, allow_insecure=allow_insecure
        )


def assert_outbound_url(url: str, *, allow_insecure: bool = False) -> None:
    """真正发请求前的复核（含 DNS 解析）：解析失败留给请求层按 base_url 报错。"""
    clean = str(url or "").strip()
    try:
        parts = urlsplit(clean)
    except ValueError as exc:
        raise IntegrationError("接口地址格式不正确") from exc
    if parts.scheme not in {"http", "https"} or not parts.netloc:
        raise IntegrationError("接口地址必须以 http(s):// 开头")
    if parts.username or parts.password:
        raise IntegrationError("接口地址不能包含账号密码")
    host = (parts.hostname or "").strip().lower()
    host_class = _host_class(host)
    if host_class == "deny":
        raise IntegrationError("接口地址指向链路本地或云元数据地址，不允许访问")
    if host_class == "private" and not allow_insecure:
        raise IntegrationError("接口地址指向内网主机，未允许访问")
    if parts.scheme == "http" and host_class != "loopback" and not allow_insecure:
        raise IntegrationError("接口地址必须使用 https")
    try:
        port = parts.port
    except ValueError as exc:
        raise IntegrationError("接口地址格式不正确") from exc
    default_port = 443 if parts.scheme == "https" else 80
    addresses = _resolve_host_ips(host, port or default_port)
    _check_resolved_ips(addresses, host_class=host_class, allow_insecure=allow_insecure)


def _env_key(kind: str, kind_label: str = "") -> str:
    names = {
        "llm": ("JICHUANG_360_LLM_API_KEY", "JICHUANG_360_API_KEY", "JICHUANG_IMAGE_API_KEY"),
        "vlm": ("JICHUANG_360_VLM_API_KEY", "JICHUANG_360_API_KEY", "JICHUANG_IMAGE_API_KEY"),
        "image": ("JICHUANG_360_IMAGE_API_KEY", "JICHUANG_360_API_KEY", "JICHUANG_IMAGE_API_KEY"),
    }.get(kind, ("JICHUANG_360_API_KEY", "JICHUANG_IMAGE_API_KEY"))
    for name in names:
        value = os.getenv(name, "").strip()
        if value:
            return value
    return ""


def env_model(kind: str) -> str:
    return os.getenv(f"JICHUANG_360_{kind.upper()}_MODEL", "").strip()


def force_env_enabled() -> bool:
    return os.getenv("JICHUANG_FORCE_ENV", "").strip() == "1"


def _clamp_timeout(value: Any) -> int:
    try:
        number = int(value)
    except (TypeError, ValueError):
        return DEFAULT_TIMEOUT_S
    return max(MIN_TIMEOUT_S, min(number, MAX_TIMEOUT_S))


def resolve(
    kind: str,
    *,
    config: dict[str, Any] | None = None,
    override: dict[str, Any] | None = None,
    force_env: bool | None = None,
) -> dict[str, Any]:
    """解析某类模型最终生效的配置。

    优先级：``override``（请求级测试） > ``config``（workspace.json 用户配置）
    > 环境变量 > 内置默认。``force_env=True`` 时环境变量回到旧的「强制覆盖」
    语义（仅 360 + base_url/model 用 env），可用 ``JICHUANG_FORCE_ENV=1`` 复现。

    返回值供 ``integrations`` 内部使用，包含 ``api_key`` 明文——调用方负责
    不外发；``key_source`` 只用于界面提示（user/managed/none）。
    """
    clean_kind = _ensure_kind(kind)
    cfg = dict(config or {})
    ov = dict(override or {})
    force = force_env_enabled() if force_env is None else bool(force_env)

    preset_id = str(ov.get("preset") or cfg.get("preset") or DEFAULT_PRESET).strip()
    if preset_id not in PRESETS:
        preset_id = DEFAULT_PRESET
    protocol = str(
        ov.get("protocol")
        or cfg.get("protocol")
        or protocol_for(preset_id, clean_kind)
    ).strip()

    configured_key = str(ov.get("api_key") or cfg.get("api_key") or "").strip()
    managed_key = _env_key(clean_kind)
    if configured_key:
        api_key, key_source = configured_key, "user"
    elif managed_key:
        api_key, key_source = managed_key, "managed"
    else:
        api_key, key_source = "", "none"

    model = str(ov.get("model") or cfg.get("model") or "").strip()
    if force or not model:
        model = env_model(clean_kind) or model
    if not model:
        model = DEFAULT_MODELS.get(clean_kind, "")

    base_url = str(
        ov.get("base_url")
        or (LEGACY_BASE_URL if force else "")
        or cfg.get("base_url")
        or PRESETS[preset_id]["base_url"]
        or ""
    ).strip()
    return {
        "kind": clean_kind,
        "preset": preset_id,
        "protocol": protocol,
        "base_url": base_url,
        "model": model,
        "api_key": api_key,
        "key_source": key_source,
        "timeout_s": _clamp_timeout(ov.get("timeout_s") or cfg.get("timeout_s")),
        "force_env": force,
    }


def env_key(kind: str) -> str:
    return _env_key(kind)


def clamp_timeout(value: Any) -> int:
    return _clamp_timeout(value)


def _unsupported(protocol: str) -> None:
    if protocol not in SUPPORTED_PROTOCOLS:
        raise IntegrationError("该协议暂未支持")


def chat_url(base_url: str, protocol: str = "openai-chat") -> str:
    _unsupported(protocol)
    base = (base_url or "").strip().rstrip("/")
    if base.endswith("/chat/completions"):
        return base
    return base + "/chat/completions"


def images_url(base_url: str, protocol: str = IMAGE_PROTOCOL) -> str:
    _unsupported(protocol)
    base = (base_url or "").strip().rstrip("/")
    if base.endswith("/images/generations"):
        return base
    return base + "/images/generations"


def models_url(base_url: str) -> str:
    base = (base_url or "").strip().rstrip("/")
    if base.endswith("/models"):
        return base
    return base + "/models"


def mask_key(value: str) -> str:
    clean = (value or "").strip()
    if not clean:
        return ""
    if len(clean) <= 8:
        return "••••"
    return f"••••{clean[-4:]}"


def redact_error(exc: BaseException) -> dict[str, str]:
    """把外部调用异常收敛成 ``{code, message}``（不复述上游响应体）。"""
    import urllib.error

    if isinstance(exc, urllib.error.HTTPError):
        status = int(getattr(exc, "code", 0) or 0)
        if status in (401, 403):
            return {
                "code": "auth",
                "message": f"API Key 无效或没有权限（HTTP {status}）",
            }
        if status == 404:
            return {
                "code": "model",
                "message": "模型或接口不存在（HTTP 404），请检查模型与服务商",
            }
        if status == 429:
            return {
                "code": "rate_limit",
                "message": "请求过于频繁或额度已用尽（HTTP 429）",
            }
        return {"code": "http", "message": f"模型服务返回 HTTP {status}"}
    if isinstance(exc, (TimeoutError,)):
        return {"code": "timeout", "message": "连接超时，请检查网络或接口地址"}
    if isinstance(exc, urllib.error.URLError):
        reason = getattr(exc, "reason", exc)
        if isinstance(reason, TimeoutError):
            return {"code": "timeout", "message": "连接超时，请检查网络或接口地址"}
        return {
            "code": "base_url",
            "message": "无法连接服务商接口，请检查接口地址与网络",
        }
    if isinstance(exc, IntegrationError):
        text = str(exc)
        if "暂未支持" in text:
            return {"code": "unsupported_protocol", "message": text}
        return {"code": "http", "message": text}
    text = str(exc)
    if "timed out" in text.lower() or "超时" in text:
        return {"code": "timeout", "message": "连接超时，请检查网络或接口地址"}
    if "model not found" in text.lower() or "model_not_found" in text.lower():
        return {"code": "model", "message": "该服务商不支持这个模型或模型不存在"}
    return {
        "code": "base_url",
        "message": "无法连接服务商接口，请检查接口地址与网络",
    }
