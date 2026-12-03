"""本地模拟发布站点：只用于沙盒演练与离线验收。

- `GET /` 返回 `creator.html`（模拟发布页 DOM 契约）；
- `GET /creator` 返回 `creator_fixture.html`（模拟创作者中心 creator 流程契约：
  账号信息、上传图文 tab、隐藏 file input、标题/富文本、closed shadow 发布按钮）；
- `POST /mock/publish` 把每次"点击发布"记入 JSONL，供重复发布检测；
- `POST /web_api/sns/v2/note` 模拟发布接口响应（ok / unknown / fail / slow），
  用于离线验证 `_response_outcome` 与账本，不连接小红书。
"""
from __future__ import annotations

import base64
import glob
import json
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

MOCK_DIR = Path(__file__).resolve().parent
PUBLISH_LOG = MOCK_DIR / "publish-log.jsonl"

# 1x1 透明 PNG，仅用于头像/上传占位，不含任何真实图片。
_AVATAR_PNG_B64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
)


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
        if self.path.split("?")[0] in ("/creator", "/creator_fixture.html"):
            body = (MOCK_DIR / "creator_fixture.html").read_bytes()
            self._send(200, body, "text/html; charset=utf-8")
            return
        if self.path.split("?")[0] == "/avatar.png":
            self._send(200, base64.b64decode(_AVATAR_PNG_B64), "image/png")
            return
        if self.path.split("?")[0] == "/mock/broken":
            # 模拟页面失效：不返回任何响应内容，浏览器侧无法继续操作
            self.close_connection = True
            return
        self._send(404, b"not found", "text/plain; charset=utf-8")

    def do_POST(self) -> None:  # noqa: N802
        if self.path.split("?")[0] == "/web_api/sns/v2/note":
            length = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(length) if length else b"{}"
            try:
                payload = json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                payload = {}
            scenario = str(payload.get("scenario") or "ok")
            posts = getattr(self.server, "publish_posts", None)
            if posts is not None:
                posts.append({"scenario": scenario, "title": payload.get("title"), "text": payload.get("text")})
            if scenario == "slow":
                time.sleep(2.0)
            if scenario == "unknown":
                body = {"success": True, "code": 0, "data": {}, "msg": "成功"}
            elif scenario == "fail":
                body = {"success": False, "code": -1, "msg": "发布失败"}
            else:
                body = {"success": True, "code": 0, "data": {"note_id": "0123456789abcdef01234567"}}
            self._send(200, json.dumps(body, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")
            return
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
        self._httpd.publish_posts = []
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

    @property
    def creator_url(self) -> str:
        assert self._httpd is not None
        host, port = self._httpd.server_address[:2]
        return f"http://{host}:{port}/creator"

    def creator_posts(self) -> list[dict[str, Any]]:
        assert self._httpd is not None
        return list(getattr(self._httpd, "publish_posts", []) or [])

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
