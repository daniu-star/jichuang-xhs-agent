"""浏览器回归测试脚手架：独立端口启动服务、启动本地 Chromium、记录真实 API 请求。

设计要点：
- 数据目录由 `tests/conftest.py` 统一指向临时目录（`JICHUANG_DATA_DIR`），
  不读写真实用户数据；端口从 8124 起探测空闲端口，避开 `scripts/ui_smoke.py` 的 8123；
- 服务用 uvicorn 线程启动，关闭顺序与 `scripts/ui_smoke.py` 一致（先服务后进程）；
- 浏览器用 `tests.mock_publish.server.find_chromium()` 定位本机 Chromium，
  找不到时退回 Playwright 默认安装；
- `ApiTrace` 记录页面发出的每一个 `/api/` 请求与服务端响应，测试据此断言
  「真的发了这条请求、服务端真的这样回复」，而不是只断言 DOM 存在。
"""
from __future__ import annotations

import contextlib
import socket
import sys
import threading
import time
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterator

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    # pytest 可能只把 tests/ 目录放进 sys.path，这里显式保证项目根可导入 app.* / tests.*
    sys.path.insert(0, str(ROOT))

SCREENSHOT_ROOT = ROOT / "验收记录" / "ui-paths"
START_PORT = 8124
PORT_TRIES = 60


def _reserve_port() -> tuple[socket.socket, int]:
    """从 8124 起绑定并**保留**一个监听 socket，随服务一起关闭。

    不能先探测端口、关掉 socket 再交给 uvicorn 绑定：那是 TOCTOU。R12 实测
    `pytest tests/ui -n 4 --dist loadscope` 下两个 worker 同时选中 8124，后到的
    uvicorn 线程抛 `OSError 10048`；更糟的是先到者的服务仍在该端口应答，
    后到者的 `wait_ready()` 因此「成功」，用例实际打到了**另一个 worker 的
    数据库**（跨 worker 污染、偶发断言失败）。这里把绑定提前到分配时刻，
    端口从被选中到服务退出始终由本 worker独占，并发时只会顺延到下一个端口。

    不使用 SO_REUSEADDR：Windows 下它允许两个 socket 绑定同一地址，会把
    「端口被占」变成更隐蔽的双监听。
    """
    for port in range(START_PORT, START_PORT + PORT_TRIES):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            sock.bind(("127.0.0.1", port))
        except OSError:
            sock.close()
            continue
        return sock, port
    raise RuntimeError(f"{START_PORT}—{START_PORT + PORT_TRIES - 1} 端口都被占用，无法启动测试服务")


def wait_ready(base_url: str, timeout: float = 45.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(f"{base_url}/api/health", timeout=2) as response:
                if response.status == 200:
                    return
        except Exception:  # noqa: BLE001 - 服务还没起来就继续等
            time.sleep(0.2)
    raise RuntimeError(f"测试服务未能在 {timeout}s 内启动：{base_url}")


@dataclass
class ServerHandle:
    base_url: str
    port: int
    server: Any
    thread: threading.Thread
    listener: socket.socket

    def stop(self) -> list[str]:
        problems: list[str] = []
        self.server.should_exit = True
        self.thread.join(timeout=20)
        if self.thread.is_alive():
            # 共享机器上 uvicorn 的优雅退出会被在途连接拖住（R3 基线里出现过
            # 15s 没退完、把 teardown 变成负载相关假失败）。用例断言此时早已跑完，
            # 强制退出是安全的；真卡死仍会走下面的 40s 兜底报错。
            self.server.force_exit = True
            self.thread.join(timeout=20)
        if self.thread.is_alive():
            problems.append("uvicorn 服务线程未能在 40s 内退出")
        # 直到线程退出后再关监听 socket：提前关闭会让端口在服务还没停稳时
        # 就变成可复用，等于把刚修好的窗口又打开一次。
        try:
            self.listener.close()
        except OSError as exc:  # noqa: BLE001 - 关闭失败只影响端口释放时机
            problems.append(f"关闭监听 socket 失败：{exc}")
        return problems


@contextlib.contextmanager
def running_server() -> Iterator[ServerHandle]:
    """在临时数据目录上启动一份独立 FastAPI 服务。"""
    import uvicorn

    from app.config import settings
    from app.db import init_db
    from app.main import app

    # UI 路径断言的是「能力未就绪时界面如实写未就绪」。这个前提不能取决于
    # 操作者本机是否填了真实 Cookie：否则用户一填好 Cookie，preflight 变绿，
    # 这些断言反而失败。测试内固定为「无 Cookie + 发布关闭」的可复现状态。
    #
    # settings 是进程级冻结对象，这里的改动必须在退出时还原：xdist 的 loadscope
    # 会把 tests/ui 与其它模块分到同一个 worker，若把 xhs_cookie_file 永久改成 ""，
    # 同 worker 后续的隔离守卫/凭证卫生用例会读到空路径而失败（R12 并行 flake 即此因）。
    saved_settings = (settings.xhs_cookie_file, settings.enable_xhs_publish)
    object.__setattr__(settings, "xhs_cookie_file", "")
    object.__setattr__(settings, "enable_xhs_publish", False)

    def _restore_settings() -> None:
        object.__setattr__(settings, "xhs_cookie_file", saved_settings[0])
        object.__setattr__(settings, "enable_xhs_publish", saved_settings[1])

    init_db()
    listener, port = _reserve_port()
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
    thread = threading.Thread(
        target=server.run,
        kwargs={"sockets": [listener]},
        daemon=True,
        name="ui-paths-uvicorn",
    )
    thread.start()
    base_url = f"http://127.0.0.1:{port}"
    try:
        wait_ready(base_url)
    except BaseException:
        # 服务没起来就别把 socket 晾在绑着状态：本 worker 的端口必须连带释放，
        # 否则同一会话里后续模块会误以为端口被别的进程占用。
        server.should_exit = True
        thread.join(timeout=10)
        listener.close()
        _restore_settings()
        raise
    handle = ServerHandle(base_url=base_url, port=port, server=server, thread=thread, listener=listener)
    try:
        yield handle
    finally:
        problems = handle.stop()
        _restore_settings()
        if problems:
            raise RuntimeError("；".join(problems))


def find_browser_executable() -> str:
    from tests.mock_publish.server import find_chromium

    return find_chromium()


@contextlib.contextmanager
def open_page(headless: bool = True) -> Iterator[Any]:
    """启动 Chromium 并返回 page；关闭顺序：context → browser → playwright。"""
    from playwright.sync_api import sync_playwright

    # find_chromium 内部会短暂启动一次 Playwright，必须在正式启动之前调用。
    executable = find_browser_executable()
    with sync_playwright() as playwright:
        launch: dict[str, Any] = {"headless": headless}
        if executable:
            launch["executable_path"] = executable
        browser = playwright.chromium.launch(**launch)
        context = browser.new_context(viewport={"width": 1440, "height": 1200})
        page = context.new_page()
        try:
            yield page
        finally:
            context.close()
            browser.close()


@contextlib.contextmanager
def running_browser(headless: bool = True) -> Iterator[Any]:
    """整份 UI 用例共用一个 Playwright + Chromium 进程。

    每次启动 Chromium 在本机要 10s 上下（R3 基线的 setup 每例 12.35—15.14s），
    9 条用例等于两分钟纯启动开销。Chromium 进程本身不带用例状态，隔离边界在
    `browser.new_context()`（cookie/localStorage 都按 context 隔离），所以这里
    只复用进程，仍然一杯用例一个全新 context + page。
    """
    from playwright.sync_api import sync_playwright

    # find_chromium 内部会短暂启动一次 Playwright，必须在正式启动之前调用。
    executable = find_browser_executable()
    with sync_playwright() as playwright:
        launch: dict[str, Any] = {"headless": headless}
        if executable:
            launch["executable_path"] = executable
        browser = playwright.chromium.launch(**launch)
        try:
            yield browser
        finally:
            browser.close()


@contextlib.contextmanager
def browser_page(browser: Any) -> Iterator[Any]:
    """在共用浏览器上开一个全新 context + page，用例之间互不影响。"""
    context = browser.new_context(viewport={"width": 1440, "height": 1200})
    page = context.new_page()
    try:
        yield page
    finally:
        context.close()


@dataclass
class ApiCall:
    method: str
    url: str
    post_data: str | None = None
    response: Any = None

    @property
    def path(self) -> str:
        path = self.url.split("://", 1)[-1]
        return "/" + path.split("/", 1)[1] if "/" in path else path

    def status(self) -> int | None:
        return self.response.status if self.response is not None else None

    def json(self) -> Any:
        """读取响应体；服务端返回非 JSON 时返回 None，测试自己决定如何断言。"""
        if self.response is None:
            return None
        try:
            return self.response.json()
        except Exception:  # noqa: BLE001 - 非 JSON 响应按无 body 处理
            return None


@dataclass
class ApiTrace:
    """页面真实 API 调用记录与未捕获异常。"""

    calls: list[ApiCall] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    def attach(self, page: Any) -> None:
        page.on("request", self._on_request)
        page.on("response", self._on_response)
        page.on("pageerror", self._on_page_error)

    def _on_page_error(self, error: Any) -> None:
        # 未捕获异常必须暴露出来，不能被「DOM 看起来正常」掩盖
        self.errors.append(f"未捕获异常：{error}")

    def _on_request(self, request: Any) -> None:
        if "/api/" in request.url:
            self.calls.append(ApiCall(method=request.method, url=request.url, post_data=request.post_data))

    def _on_response(self, response: Any) -> None:
        if "/api/" not in response.url:
            return
        # 按请求顺序（FIFO）关联响应，避免同一接口连续调用时对错号
        for call in self.calls:
            if call.url == response.url and call.response is None:
                call.response = response
                return

    def find(self, path_fragment: str, method: str | None = None) -> list[ApiCall]:
        return [
            call
            for call in self.calls
            if path_fragment in call.url and (method is None or call.method == method)
        ]

    def reset(self) -> None:
        """开始一条新链路前清空记录：脚本模式会复用同一个页面，避免匹配到上一条链路的请求。"""
        self.calls.clear()
        self.errors.clear()

    def wait_for(
        self,
        page: Any,
        path_fragment: str,
        method: str | None = None,
        timeout: float = 15.0,
        index: int = 0,
        wait_response: bool = True,
    ) -> ApiCall | None:
        """等待第 index 条匹配的请求出现，并（默认）等它的响应到达。

        浏览器事件是异步的：`page.click()` 返回时请求可能刚发出、响应还没到。
        如果只等请求就断言状态，会把「还没到」误判成失败，所以这里默认连响应一起等。
        """
        deadline = time.time() + timeout
        call: ApiCall | None = None
        while time.time() < deadline:
            matches = self.find(path_fragment, method)
            if len(matches) > index:
                call = matches[index]
                if not wait_response or call.response is not None:
                    return call
            page.wait_for_timeout(50)
        return call
