"""本地模拟发布站点：只用于沙盒演练与离线验收。

- `GET /` 返回 `creator.html`（模拟发布页 DOM 契约）；
- `POST /mock/publish` 把每次"点击发布"记入 JSONL，供重复发布检测；
- 不连接小红书，也不接收任何真实 Cookie。
"""
from __future__ import annotations

import glob
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

MOCK_DIR = Path(__file__).resolve().parent
PUBLISH_LOG = MOCK_DIR / "publish-log.jsonl"


def find_chromium() -> str:
    """找到可用的 Chromium 可执行文件。

    本地 playwright 版本要求的构建号可能与本机已下载的不一致，
    此时显式指定可执行文件仍然可用。找不到时返回空字符串。
    """
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            path = p.chromium.executable_path
        if path and Path(path).exists():
            return path
    except Exception:  # noqa: BLE001 - 探测失败就继续走兜底
        pass
    patterns = [
        os.path.join(
            os.environ.get("LOCALAPPDATA", ""), "ms-playwright", "chromium-*", "chrome-win*", "chrome.exe"
        ),
        os.path.expanduser("~/.cache/ms-playwright/chromium-*/chrome-linux/chrome"),
        os.path.expanduser("~/Library/Caches/ms-playwright/chromium-*/chrome-mac/Chromium.app/Contents/MacOS/Chromium"),
    ]
    for pattern in patterns:
        matches = sorted(glob.glob(pattern), reverse=True)
        if matches:
            return matches[0]
    return ""


class _Handler(BaseHTTPRequestHandler):
    server_version = "JichuangMockPublish/1.0"

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return  # 静默，避免污染测试输出

    def _send(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        if self.path.split("?")[0] in ("/", "/index.html", "/creator.html"):
            body = (MOCK_DIR / "creator.html").read_bytes()
            self._send(200, body, "text/html; charset=utf-8")
            return
        if self.path.split("?")[0] == "/mock/broken":
            # 模拟页面失效：不返回任何响应内容，浏览器侧无法继续操作
            self.close_connection = True
            return
        self._send(404, b"not found", "text/plain; charset=utf-8")

    def do_POST(self) -> None:  # noqa: N802
        if self.path.split("?")[0] != "/mock/publish":
            self._send(404, b"not found", "text/plain; charset=utf-8")
            return
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            payload = {"raw": raw.decode("utf-8", "replace")}
        record = {
            "text": payload.get("text", ""),
            "at": payload.get("at", ""),
            "scenario": payload.get("scenario", "normal"),
        }
        log_path = getattr(self.server, "log_path", PUBLISH_LOG)
        with log_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
        self._send(200, b'{"ok":true}', "application/json; charset=utf-8")


class MockPublishServer:
    """上下文管理器：启动/关闭本地模拟站点。"""

    def __init__(self, log_path: Path | None = None) -> None:
        self.log_path = log_path or PUBLISH_LOG
        self._httpd: ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None

    def __enter__(self) -> "MockPublishServer":
        if self.log_path.exists():
            self.log_path.unlink()
        self._httpd = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        self._httpd.log_path = self.log_path
        self._thread = threading.Thread(target=self._httpd.serve_forever, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, *exc: object) -> None:
        if self._httpd:
            self._httpd.shutdown()
            self._httpd.server_close()
        if self._thread:
            self._thread.join(timeout=5)

    @property
    def base_url(self) -> str:
        assert self._httpd is not None
        host, port = self._httpd.server_address[:2]
        return f"http://{host}:{port}/"

    def publishes(self) -> list[dict[str, Any]]:
        if not self.log_path.exists():
            return []
        items = []
        for line in self.log_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            items.append(json.loads(line))
        return items
