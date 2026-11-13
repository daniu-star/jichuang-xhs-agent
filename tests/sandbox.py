"""本地模拟发布站点的测试脚手架。

真实 Playwright 驱动 + `tests/mock_publish` 静态站点，不连接小红书。
阶段 4/5 的发布相关用例共用这一份实现，避免每个测试文件各写一套。
"""
from __future__ import annotations

import os
import sys
import time
from contextlib import contextmanager
from pathlib import Path

from app.config import settings
from app.services.publisher import get_publish_session

_THIS_DIR = Path(__file__).resolve().parent


@contextmanager
def sandbox_publish(log_name: str = "mock_publish_log.jsonl"):
    """把发布环境切到本地模拟站点，退出时完整还原。"""
    if str(_THIS_DIR) not in sys.path:
        sys.path.insert(0, str(_THIS_DIR))
    from mock_publish.server import MockPublishServer, find_chromium

    server = MockPublishServer(Path(settings.data_dir) / log_name)
    server.__enter__()
    executable = find_chromium()
    saved = (
        settings.publish_base_url,
        settings.playwright_headless,
        settings.playwright_executable,
        settings.gray_mode,
    )
    os.environ["XHS_PUBLISH_BASE_URL"] = server.base_url
    os.environ["PLAYWRIGHT_HEADLESS"] = "true"
    if executable:
        os.environ["PLAYWRIGHT_CHROMIUM_EXECUTABLE"] = executable
    object.__setattr__(settings, "publish_base_url", server.base_url)
    object.__setattr__(settings, "playwright_headless", True)
    if executable:
        object.__setattr__(settings, "playwright_executable", executable)
    try:
        yield server
    finally:
        object.__setattr__(settings, "publish_base_url", saved[0])
        object.__setattr__(settings, "playwright_headless", saved[1])
        object.__setattr__(settings, "playwright_executable", saved[2])
        object.__setattr__(settings, "gray_mode", saved[3])
        os.environ["XHS_PUBLISH_BASE_URL"] = saved[0]
        server.__exit__(None, None, None)


def wait_status(session_id: str, targets: set[str], timeout: float = 90.0) -> dict:
    """轮询发布会话，直到状态命中 targets；超时抛出带最后状态的断言错误。"""
    deadline = time.time() + timeout
    last = None
    while time.time() < deadline:
        last = get_publish_session(session_id)
        if last["status"] in targets:
            return last
        time.sleep(0.25)
    raise AssertionError(
        f"会话 {session_id} 未在 {timeout}s 内到达 {targets}，"
        f"最后状态 {(last or {}).get('status')}: {(last or {}).get('message')}"
    )
