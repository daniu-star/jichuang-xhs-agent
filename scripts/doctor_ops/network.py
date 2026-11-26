"""scripts.doctor_ops.network：doctor.py 拆分实现（R14 纯搬移）。"""

from __future__ import annotations

from typing import Any
from pathlib import Path
from scripts.doctor_ops.config import (
    HOST_ARG_RE,
    LOOPBACK_HOSTS,
    PORT_ARG_RE,
    START_SCRIPT_CANDIDATES,
)


def _parse_start_bind_sources(root: Path) -> dict[str, dict[str, Any]]:
    """从启动脚本解析 uvicorn 的 --host/--port；解析不到时保持 None。"""
    sources: dict[str, dict[str, Any]] = {}
    for relative in START_SCRIPT_CANDIDATES:
        path = root / relative
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        host_match = HOST_ARG_RE.search(text)
        port_match = PORT_ARG_RE.search(text)
        sources[relative] = {
            "host": host_match.group(1) if host_match else None,
            "port": int(port_match.group(1)) if port_match else None,
        }
    return sources


def _bind_info(root: Path) -> dict[str, Any]:
    """汇总启动脚本的绑定事实；解析不到时 host/port 统一写 unknown。"""
    sources = _parse_start_bind_sources(root)
    primary: tuple[str, dict[str, Any]] | None = None
    for relative in START_SCRIPT_CANDIDATES:
        item = sources.get(relative)
        if item and item.get("host") and item.get("port"):
            primary = (relative, item)
            break

    if primary is None:
        host: str | None = None
        port: int | None = None
        source = "unknown"
    else:
        source, item = primary
        host = str(item["host"])
        port = int(item["port"])

    if host is None:
        mode = "unknown"
    elif host in LOOPBACK_HOSTS or host.startswith("127."):
        mode = "loopback"
    else:
        mode = "non-loopback"
    return {
        "host": host if host is not None else "unknown",
        "port": port if port is not None else "unknown",
        "source": source,
        "mode": mode,
        "sources": sources,
    }


def _classify_bind(
    bind: dict[str, Any],
    *,
    access_mode: str,
    access_token_configured: bool,
    strict: bool,
) -> tuple[str, str]:
    """给绑定事实定级：--strict 下「非本机 + 未启用 token 模式」判为阻断错误。"""
    host = bind.get("host")
    port = bind.get("port")
    token_mode = access_mode == "token"
    if bind.get("mode") == "loopback":
        return "info", f"启动脚本绑定 {host}:{port}（仅本机）；访问模式={access_mode}"
    if bind.get("mode") == "unknown":
        return (
            "warn",
            "未能从启动脚本解析 --host/--port（bind=unknown），请人工确认只监听本机",
        )
    if token_mode:
        if not access_token_configured:
            return (
                "warn",
                f"启动脚本绑定 {host}:{port}（非本机）且 JICHUANG_ACCESS_MODE=token，"
                "但本地令牌为空：敏感操作会失败关闭，请设置 JICHUANG_ACCESS_TOKEN",
            )
        return (
            "warn",
            f"启动脚本绑定 {host}:{port}（非本机）；已启用 token 模式，"
            "请确认反向代理与防火墙边界",
        )
    status = "error" if strict else "warn"
    return status, (
        f"启动脚本绑定 {host}:{port}（非本机）且未启用 token 模式"
        "（JICHUANG_ACCESS_MODE != token）"
    )
