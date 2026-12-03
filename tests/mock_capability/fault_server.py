"""本地故障注入站点：只用于离线验证「看得见 / 停得下」，不连接小红书。

覆盖采集链路的典型异常响应：

- 461 / 471（HTTP 状态）与 300011（HTTP 200 + 业务码）、字符串业务码；
- 验证码/人机验证页；
- 429（带 Retry-After）与 403；
- 302 跳登录页（curl 默认跟随重定向，最终页面文案为「请先登录」）；
- 超时（客户端读超时）；
- 正常 200 与 5xx。

所有响应都是本地生成的合成文本，不含任何真实平台数据。
"""
from __future__ import annotations

import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any


class _Handler(BaseHTTPRequestHandler):
    server_version = "JichuangMockCapability/1.0"

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return  # 静默，避免污染测试输出

    def _send(
        self,
        status: int,
        body: bytes,
        content_type: str = "application/json; charset=utf-8",
        extra_headers: dict[str, str] | None = None,
    ) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for key, value in (extra_headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802 - BaseHTTPRequestHandler 约定
        path = self.path.split("?")[0]
        if path == "/risk461":
            self._send(461, b'{"code":461,"msg":"risk control"}')
            return
        if path == "/risk471":
            self._send(471, b'{"code":471,"msg":"risk control"}')
            return
        if path == "/json471":
            self._send(200, b'{"code":"471","msg":"risk control"}')
            return
        if path == "/json300011":
            self._send(200, b'{"code":300011,"msg":"risk control"}')
            return
        if path == "/captcha":
            self._send(
                200,
                "请完成验证：拖动滑块完成安全验证后继续".encode("utf-8"),
                "text/html; charset=utf-8",
            )
            return
        if path == "/rate429":
            self._send(
                429,
                b'{"code":429,"msg":"too many requests"}',
                extra_headers={"Retry-After": "15"},
            )
            return
        if path == "/forbidden":
            self._send(403, b'{"msg":"forbidden"}')
            return
        if path == "/servererror":
            self._send(500, b"internal error", "text/plain; charset=utf-8")
            return
        if path == "/login":
            self._send(
                302,
                b"",
                "text/html; charset=utf-8",
                extra_headers={"Location": "/login-page"},
            )
            return
        if path == "/login-page":
            self._send(
                200,
                "请先登录后继续".encode("utf-8"),
                "text/html; charset=utf-8",
            )
            return
        if path == "/timeout":
            time.sleep(1.0)
            self._send(200, b'{"ok":true}')
            return
        if path == "/ok":
            self._send(200, b'{"success":true,"code":0}')
            return
        self._send(404, b"not found", "text/plain; charset=utf-8")


class FaultServer:
    """故障注入站点的上下文管理器。"""

    def __init__(self) -> None:
        self._httpd: ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None

    def __enter__(self) -> "FaultServer":
        self._httpd = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        self._thread = threading.Thread(target=self._httpd.serve_forever, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, *exc: object) -> None:
        if self._httpd is not None:
            self._httpd.shutdown()
            self._httpd.server_close()
        if self._thread is not None:
            self._thread.join(timeout=5)

    @property
    def base_url(self) -> str:
        assert self._httpd is not None
        host, port = self._httpd.server_address[:2]
        return f"http://{host}:{port}"
