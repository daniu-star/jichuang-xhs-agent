"""本机请求边界：Host 与 Origin 校验（R2-1）。

`access_control.py` 的 22 条规则挡的是「谁在调用敏感接口」，但它默认
loopback 模式放行一切本机来源。浏览器里任何一个网页都是「本机来源」：
恶意站点把自己的域名解析到 127.0.0.1:8765（DNS rebinding），页面与目标
端口就构成同源，`is_local_client()` 看到的对端仍是 127.0.0.1，于是 22 条
规则被整体绕过，还能读到全部 GET 响应。

本模块在路由之前补一层与「请求头里的身份」有关的判定：

1. Host 校验（所有方法）：Host 头的主机名必须是 loopback 名字（或
   `JICHUANG_ALLOWED_HOSTS` 显式放行的名字），否则 421 Misdirected Request。
   DNS rebinding 的请求必然带攻击者域名，这一步直接挡住。
2. Origin / Sec-Fetch-Site 校验（仅写方法）：浏览器发出的跨源写请求一定带
   Origin（或 Sec-Fetch-Site: cross-site），非本机 Origin 一律 403；这类
   请求即使绕过 Host 校验也不会被执行。

设计边界（有意为之，写进文档避免误解）：

- **只在 loopback 绑定时生效**。`scope["server"]` 是 ASGI 服务器实际的 bind
  地址；绑定到 0.0.0.0 或网卡地址说明运营者主动把服务暴露到网络，此时
  Host 白名单没有意义（任意域名都在预期内），该场景由 `access_control` 的
  token 模式负责。默认交付是 `--host 127.0.0.1`，所以默认线上即受保护。
- 不猜端口：只校验 Host 的主机名部分。端口错了只会误拒，不会漏放，而
  DNS rebinding 无法伪造出 loopback 主机名。
- 进程内 ASGI 传输（Starlette TestClient）用合成主机名 `testserver`，与
  `access_control._IN_PROCESS_TRANSPORT_HOST` 同一套理由放行，否则 583 条
  既有测试会全部 421。
- 拒绝响应形状与 `access_control` 的 403 对齐，前端提示与 E2E 断言可复用。

安装顺序：`install_local_guard(app)` 必须在 `install_access_control(app)`
**之后**调用。Starlette 的 `add_middleware` 是 `user_middleware.insert(0)`，
后添加的更靠外，所以本中间件会先于访问控制执行（先挡来源，再判权限）。
也因为它在 correlation 中间件外层，这里自己生成 correlation_id 并写回
`X-Correlation-ID` 响应头，拒绝日志与响应仍可对齐。
"""

from __future__ import annotations

import logging
import os
import re
import uuid
from typing import Any

from starlette.datastructures import Headers
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send

from app.services.access_control import is_loopback_host

LOGGER = logging.getLogger(__name__)

# 与 app/services/run_context.py 的 CORRELATION_HEADER 保持一致；此处不 import
# 是为了让本模块可在无 app 依赖的单元测试里独立加载。
CORRELATION_HEADER = "X-Correlation-ID"

WRITE_METHODS = frozenset({"POST", "PUT", "PATCH", "DELETE"})

# 进程内 ASGI 传输（Starlette TestClient）的合成主机名，与本机 127.0.0.1 等价。
_IN_PROCESS_TRANSPORT_HOST = "testclient"
_IN_PROCESS_SERVER_HOST = "testserver"

# 通配绑定：运营者已显式暴露到网络，Host 白名单不再适用（见模块 docstring）。
_WILDCARD_BIND_HOSTS = frozenset({"0.0.0.0", "::", "*"})

CLIENT_HEADER = "x-jichuang-client"
CLIENT_HEADER_VALUE = "desktop"
ENV_ALLOWED_HOSTS = "JICHUANG_ALLOWED_HOSTS"
ENV_REQUIRE_CLIENT_HEADER = "JICHUANG_REQUIRE_CLIENT_HEADER"


def _split_host(value: str) -> tuple[str, str]:
    """把 Host 头拆成 (主机名, 端口)。IPv6 字面量保留方括号。"""
    text = str(value or "").strip()
    if not text:
        return "", ""
    if text.startswith("["):
        end = text.find("]")
        if end < 0:
            return text.lower(), ""
        rest = text[end + 1 :]
        port = rest[1:] if rest.startswith(":") else ""
        return text[: end + 1].lower(), port
    if text.count(":") == 1:
        name, _, port = text.partition(":")
        return name.lower(), port
    return text.lower(), ""


def _bare_host(name: str) -> str:
    """去掉 IPv6 字面量的方括号，便于交给 ipaddress 判定。"""
    text = str(name or "").strip()
    if text.startswith("[") and text.endswith("]"):
        return text[1:-1]
    return text


# 合法主机名：字母数字与连字符组成的标签，点分隔（反代域名、局域网名字都覆盖）。
_HOSTNAME_RE = re.compile(
    r"^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?(\.[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?)*$"
)


def _validated_entry(entry: str) -> tuple[str, str, str]:
    """校验 ``JICHUANG_ALLOWED_HOSTS`` 的单个条目。

    返回 ``(规范化主机名, 驳回原因, 告警)``：合规时原因为空串，告警用于
    「能生效但写法有歧义」的条目（例如带端口）。**不合规的条目一律不进入
    白名单**——白名单只会因为配置错误而变窄，绝不会因为配置错误而放宽。
    """
    text = str(entry or "").strip()
    if not text:
        return "", "", ""
    lower = text.lower()
    if "://" in lower:
        return "", "含协议前缀（这里只写主机名，例如 myhost.local）", ""
    if "*" in lower:
        return "", "含通配符（等于关闭 Host 校验）", ""
    port = ""
    if lower.startswith("["):
        name, port = _split_host(lower)
    elif lower.count(":") == 1:
        name, port = _split_host(lower)
    else:
        name = lower  # 无端口；未加方括号的 IPv6 字面量也走这里
    if not name:
        return "", "无法解析", ""
    bare = _bare_host(name)
    if bare in _WILDCARD_BIND_HOSTS:
        return "", "通配绑定地址（等于关闭 Host 校验）", ""
    port_warning = (
        f"{text!r} 带了端口：Host 校验只看主机名，端口会被忽略" if port else ""
    )
    labels = bare.split(".")
    if len(labels) == 4 and all(label.isdigit() for label in labels):
        if not is_loopback_host(bare):
            return "", "非本机 IP（白名单只接受本机地址或主机名）", ""
        return bare, "", port_warning
    if ":" in bare:  # IPv6 字面量
        if not is_loopback_host(bare):
            return "", "非本机 IPv6 地址（白名单只接受本机地址或主机名）", ""
        return (name if name.startswith("[") else bare), "", port_warning
    if not _HOSTNAME_RE.match(bare):
        return "", "不是合法主机名", ""
    return bare, "", port_warning


def _parse_allowed_entries() -> tuple[list[str], list[tuple[str, str]], list[str]]:
    """解析 ``JICHUANG_ALLOWED_HOSTS``。

    返回 ``(合规主机名, [(原条目, 驳回原因)], [告警])``。
    """
    names: list[str] = []
    problems: list[tuple[str, str]] = []
    warnings: list[str] = []
    for item in os.getenv(ENV_ALLOWED_HOSTS, "").split(","):
        text = str(item or "").strip()
        if not text:
            continue
        name, problem, warning = _validated_entry(text)
        if problem:
            problems.append((text, problem))
            continue
        if warning:
            warnings.append(warning)
        if name and name not in names:
            names.append(name)
    return names, problems, warnings


def _wildcard_names() -> list[str]:
    """``JICHUANG_ALLOWED_HOSTS`` 里的通配项（已忽略项）。

    白名单里出现通配地址等于把 Host 校验关掉，而运营者通常以为是「放行更多
    域名」。这类配置必须显式暴露出来（ERROR 日志 + /api/health 标红），不能
    静默生效。
    """
    _names, problems, _warnings = _parse_allowed_entries()
    return [text for text, problem in problems if "通配" in problem]


def policy_warnings() -> list[str]:
    """策略层的告警（供 doctor / /api/health 展示，不影响每次请求的判定）。"""
    warnings = [
        f"{ENV_ALLOWED_HOSTS} 含通配项 {name!r}，已忽略："
        "Host 白名单不能是通配地址，否则等于关闭本机边界防护"
        for name in _wildcard_names()
    ]
    _names, problems, accepted_warnings = _parse_allowed_entries()
    warnings.extend(
        f"{ENV_ALLOWED_HOSTS} 中的 {text!r} 已忽略：{problem}"
        for text, problem in problems
        if "通配" not in problem
    )
    warnings.extend(accepted_warnings)
    if os.getenv(ENV_REQUIRE_CLIENT_HEADER, "").strip().lower() in ("1", "true", "yes", "on"):
        warnings.append(
            f"{ENV_REQUIRE_CLIENT_HEADER}=1 已开启，浏览器直连会被拒绝（仅桌面客户端可用）"
        )
    return warnings


def disabled_warnings(bind_host: str = "") -> list[str]:
    """防护未强制时的可读说明：为什么没强制、缺什么前提、风险是什么。"""
    target = bind_host or "非 loopback 地址（读不到 bind 信息）"
    return [
        f"本机边界防护未强制：服务绑定在 {target}，Host/Origin 校验整体放行；"
        "同一网络内任何能访问该端口的机器都可直接调用全部接口"
        "（敏感接口仍受访问令牌模式约束）",
        "恢复方式：把监听地址改回 127.0.0.1（scripts/start.ps1 默认如此）；"
        "确需对外暴露时请设置 JICHUANG_ACCESS_MODE=token 与 JICHUANG_ACCESS_TOKEN，"
        "并在网络层另行收敛",
    ]


def allowed_hosts() -> frozenset[str]:
    """允许的 Host 主机名集合：loopback 名字 + 环境变量里合规的显式名字。"""
    names = {"127.0.0.1", "localhost", "::1", "::ffff:127.0.0.1"}
    valid, _problems, _warnings = _parse_allowed_entries()
    names.update(valid)
    return frozenset(names)


def host_is_allowed(value: str, *, allowed: frozenset[str] | None = None) -> bool:
    """Host 头是否指向本机（或显式放行的名字）。"""
    name, _port = _split_host(value)
    if not name:
        return False
    if name in (allowed or allowed_hosts()):
        return True
    # 127.0.0.0/8 等其余 loopback 字面量
    return is_loopback_host(_bare_host(name))


def _server_bind_host(scope: Scope) -> str:
    server = scope.get("server") or ()
    try:
        return str(server[0] or "")
    except (IndexError, TypeError):
        return ""


def _is_network_exposed(scope: Scope) -> bool:
    """服务是否绑定在通配/非 loopback 地址上。

    进程内测试传输（server="testserver"）按本机处理，否则测试会绕过整层校验。
    读不到 bind 地址时按本机处理（fail-closed）：宁可多拦，不可漏放。
    """
    if _is_in_process_transport(scope):
        return False
    host = _server_bind_host(scope)
    if not host:
        return False
    if host in _WILDCARD_BIND_HOSTS:
        return True
    return not is_loopback_host(host)


def _is_in_process_transport(scope: Scope) -> bool:
    """仅当请求来自进程内 ASGI 测试客户端时返回 True。

    两个判据都来自 ASGI 服务器填充的 scope，不受请求头控制：
    `scope["client"]` 是 TCP 对端（TestClient 注入 "testclient"），
    `scope["server"]` 是 bind 地址（TestClient 固定为 "testserver"）。
    真实 uvicorn 从不产生这两个合成值。
    """
    client = scope.get("client") or ()
    try:
        if str(client[0]) == _IN_PROCESS_TRANSPORT_HOST:
            return True
    except (IndexError, TypeError):
        pass
    return _server_bind_host(scope) == _IN_PROCESS_SERVER_HOST


def _origin_allowed(origin: str, *, allowed: frozenset[str] | None = None) -> bool:
    """Origin 是否属于本机页面。`null` 等无法归因的来源一律不放行。"""
    text = str(origin or "").strip()
    if not text or text == "null":
        return False
    scheme, sep, rest = text.partition("://")
    if not sep or scheme.lower() not in ("http", "https"):
        return False
    name, port = _split_host(rest.split("/", 1)[0])
    if not name:
        return False
    if name in (allowed or allowed_hosts()) or is_loopback_host(_bare_host(name)):
        return True
    return False


def _client_host(scope: Scope) -> str:
    client = scope.get("client") or ()
    try:
        return str(client[0])
    except (IndexError, TypeError):
        return ""


def check_host(value: str, scope: Scope) -> tuple[bool, str]:
    """Host 头校验。返回 (是否放行, 拒绝原因)。"""
    name = _split_host(value)[0]
    if not value:
        return False, "请求缺少 Host 头：只接受本机访问"
    if host_is_allowed(value):
        return True, ""
    if name == _IN_PROCESS_SERVER_HOST and _is_in_process_transport(scope):
        return True, ""
    if _is_network_exposed(scope):
        return True, ""
    return False, (
        f"Host 头不指向本机（{name or '空'}）："
        "只接受 127.0.0.1 / localhost / [::1] 访问，"
        f"如需放行其他主机名请设置 {ENV_ALLOWED_HOSTS}"
    )


def check_write_origin(scope: Scope, headers: Headers) -> tuple[bool, str]:
    """写方法的来源校验：Origin 与 Sec-Fetch-Site 都不能指向外部站点。"""
    origin = headers.get("origin", "")
    if origin:
        if not _origin_allowed(origin):
            _name, _port = _split_host(origin.partition("://")[2].split("/", 1)[0])
            return False, (
                f"跨源写请求被拒绝（Origin={_name or '未知'}）："
                "只接受本机页面的写操作"
            )
    else:
        fetch_site = str(headers.get("sec-fetch-site", "")).strip().lower()
        if fetch_site == "cross-site":
            return False, "跨源写请求被拒绝（Sec-Fetch-Site: cross-site）"
    if os.getenv(ENV_REQUIRE_CLIENT_HEADER, "").strip().lower() in ("1", "true", "yes", "on"):
        if headers.get(CLIENT_HEADER, "") != CLIENT_HEADER_VALUE:
            return False, (
                f"缺少 {CLIENT_HEADER}: {CLIENT_HEADER_VALUE} 请求头："
                "已启用客户端标识校验（非浏览器直连）"
            )
    return True, ""


def _deny(scope: Scope, *, status_code: int, status: str, detail: str, rule: str) -> JSONResponse:
    method = str(scope.get("method") or "").upper()
    path = str(scope.get("path") or "")
    correlation_id = uuid.uuid4().hex
    LOGGER.warning(
        "本机请求边界拒绝请求：%s %s status=%s rule=%s client=%s correlation_id=%s",
        method,
        path,
        status_code,
        rule,
        _client_host(scope),
        correlation_id,
    )
    return JSONResponse(
        status_code=status_code,
        content={
            "status": status,
            "detail": detail,
            "access": {
                "allowed": False,
                "mode": "host-guard",
                "sensitive": rule,
                "method": method,
                "path": path,
                "correlation_id": correlation_id,
                "operator": None,
            },
        },
        headers={CORRELATION_HEADER: correlation_id},
    )


# 绑到非 loopback 地址时本层整体放行：只警告一次，避免每个请求刷屏。
_DEGRADED_WARNED = False


def _warn_if_not_enforced(scope: Scope) -> None:
    """首次发现服务对外暴露时打一次 ERROR（health 里同时标红）。"""
    global _DEGRADED_WARNED
    if _DEGRADED_WARNED or not _is_network_exposed(scope):
        return
    _DEGRADED_WARNED = True
    for warning in disabled_warnings(_server_bind_host(scope)):
        LOGGER.error("%s", warning)


class LocalGuardMiddleware:
    """纯 ASGI 中间件：在访问控制之前挡住非本机来源的请求。"""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope.get("type") != "http":
            await self.app(scope, receive, send)
            return
        _warn_if_not_enforced(scope)
        headers = Headers(scope=scope)
        host = headers.get("host", "")
        allowed, reason = check_host(host, scope)
        if not allowed:
            response = _deny(
                scope,
                status_code=421,
                status="misdirected",
                detail=reason,
                rule="Host 头校验",
            )
            await response(scope, receive, send)
            return
        method = str(scope.get("method") or "").upper()
        if method in WRITE_METHODS:
            allowed, reason = check_write_origin(scope, headers)
            if not allowed:
                response = _deny(
                    scope,
                    status_code=403,
                    status="forbidden",
                    detail=reason,
                    rule="写请求来源校验",
                )
                await response(scope, receive, send)
                return
        state = dict(scope.get("state") or {})
        state["host_guard"] = "loopback"
        scope["state"] = state
        await self.app(scope, receive, send)


def install_local_guard(app: Any) -> None:
    """安装本机请求边界中间件；必须在 install_access_control 之后调用。"""
    for warning in policy_warnings():
        LOGGER.error("%s", warning)
    app.add_middleware(LocalGuardMiddleware)


def describe_policy(scope: Scope | None = None) -> dict[str, Any]:
    """给 doctor / ``/api/health`` 用的策略快照（不含任何请求数据）。

    ``enforced=False`` 表示服务被绑到通配/网卡地址，本层整体放行、只剩
    ``access_control`` 的 token 模式在挡——这种情况必须在健康检查里可见，
    否则防护被关掉也没人知道。此时 ``warnings`` **一定**包含可读说明
    （为什么没强制、缺什么前提、风险是什么），运维不需要去翻源码。
    """
    scope = scope or {}
    enforced = not _is_network_exposed(scope)
    bind_host = _server_bind_host(scope)
    warnings = policy_warnings()
    if not enforced:
        warnings = disabled_warnings(bind_host) + warnings
    _names, problems, _accepted_warnings = _parse_allowed_entries()
    return {
        "status": "ok" if enforced and not warnings else "degraded",
        "enforced": enforced,
        "bind_host": bind_host,
        "allowed_hosts": sorted(allowed_hosts()),
        # 配置里被忽略的条目（通配、带端口、非本机 IP…）：机器可读，供运维按项排查。
        "invalid_allowed_hosts": [
            {"entry": text, "reason": problem} for text, problem in problems
        ],
        "write_origin_checked": True,
        "require_client_header": os.getenv(ENV_REQUIRE_CLIENT_HEADER, "").strip().lower()
        in ("1", "true", "yes", "on"),
        "warnings": warnings,
    }