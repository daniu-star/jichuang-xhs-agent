"""发布 worker 子进程 env 契约：父子配置必须同源。

R11 根因：``publishing.prepare`` 起 worker 时未显式传 ``env``，子进程只继承
OS 环境变量；测试里 monkeypatch 的 ``settings``（sandbox 的 publish_base_url 等）
传不下去 → 子进程按真实小红书跑 → paused_login 持 browser-profile 睡 120s →
后续发布用例撞 Chromium ``exitCode=21``（PROFILE_IN_USE）。

本文件用「patch ``subprocess.Popen`` 捕获 ``kwargs["env"]``、不真起 worker」的
方式锁死契约：``settings`` 里与子进程站点/模式/数据目录相关的键，必须显式出现在
子进程 env 中且取值来自当前 ``settings``；空的可执行文件配置不写空串键（避免盖掉
外部注入的浏览器路径）。
"""
from __future__ import annotations

import dataclasses
import shutil
from typing import Any

import pytest

from app.config import settings
from app.db import connect, utc_now
from app.services import publishing

SENTINEL_BASE_URL = "http://127.0.0.1:18999"
SENTINEL_EXECUTABLE = r"C:\qa-sentinel\chrome.exe"

KEY_BASE_URL = "XHS_PUBLISH_BASE_URL"
KEY_DATA_DIR = "JICHUANG_DATA_DIR"
KEY_GRAY_MODE = "XHS_GRAY_MODE"
KEY_HEADLESS = "PLAYWRIGHT_HEADLESS"
KEY_PUBLISH_ENABLED = "ENABLE_XHS_PUBLISH"
KEY_ALLOW_AUTO_PUBLISH = "JICHUANG_ALLOW_AUTO_PUBLISH"
KEY_EXECUTABLE = "PLAYWRIGHT_CHROMIUM_EXECUTABLE"


def _make_job(title: str, body: str) -> dict[str, Any]:
    """建一个能通过闸门的普通内容任务（与 test_publish_binding 同法，不依赖真实账号）。"""
    from app.services import agent

    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO topic_cards
            (title, audience, user_problem, angle, content_function, score,
             evidence_ids, evidence_mode, knowledge_refs, status, created_at)
            VALUES (?, '测试人群', '测试问题', '测试角度', '教程', 80.0, '[]',
                    'self_experience_required', '[]', 'candidate', ?)
            """,
            (f"选题-{title}", utc_now()),
        )
        topic_id = cursor.lastrowid
    job = agent.create_job(topic_id)
    return agent.update_job(
        job["id"], {"selected_title": title, "body": body, "status": "approved"}
    )


@pytest.fixture(autouse=True)
def _clean_publish_state():
    """发布会话、任务锁、worker 登记表都是进程级共享状态，用例前后都清理。"""
    from app.db import connect as _connect
    from app.services import publisher

    def _clear_db() -> None:
        with _connect() as conn:
            conn.execute("PRAGMA foreign_keys = OFF")
            conn.execute("DELETE FROM publish_outcomes")
            conn.execute("DELETE FROM publish_recovery_tasks")
            conn.execute("DELETE FROM publish_sessions")
            conn.execute("DELETE FROM task_locks")
            conn.execute("PRAGMA foreign_keys = ON")

    _clear_db()
    try:
        yield
    finally:
        # 假 Popen 不会退出，登记表必须手动清空，否则收尾逻辑/后续用例会看到孤儿句柄。
        publisher._ACTIVE_WORKERS.clear()
        _clear_db()


class _CapturingPopen:
    """记录 Popen 参数、不真起进程；poll() 返回 None 表示“仍在运行”。"""

    calls: list[dict[str, Any]] = []

    def __init__(self, args, **kwargs):  # noqa: ANN001 - 模拟 Popen 签名
        self.args = list(args)
        self.kwargs = kwargs
        self.pid = 424242
        type(self).calls.append({"args": list(args), "kwargs": kwargs})

    def poll(self) -> int | None:
        return None


def _install_settings(monkeypatch: pytest.MonkeyPatch, **overrides: Any):
    """把同一份假 settings 注入所有持有 settings 引用的模块（与 test_publish_binding 同法）。"""
    from app.services import content_gate, publisher

    fake = dataclasses.replace(settings, **overrides)
    for module in (publishing, content_gate, publisher):
        if hasattr(module, "settings"):
            monkeypatch.setattr(module, "settings", fake)
    return fake


def _prepare_and_capture_env(monkeypatch: pytest.MonkeyPatch, title: str) -> dict[str, str]:
    from app.services import publisher

    monkeypatch.setattr(publishing, "slot_status", lambda: {"allowed": True, "reason": ""})
    _CapturingPopen.calls.clear()
    monkeypatch.setattr(publisher.subprocess, "Popen", _CapturingPopen)

    job = _make_job(title, "正文内容" * 40)
    session = publishing.prepare(job["id"])
    assert session["id"]
    assert len(_CapturingPopen.calls) == 1, "prepare 必须且只能启动一个 worker 进程"

    shutil.rmtree(publisher._session_dir(session["id"]), ignore_errors=True)
    env = _CapturingPopen.calls[0]["kwargs"].get("env")
    assert env is not None, (
        "prepare 必须显式构造子进程 env：只继承 os.environ 会让父进程 monkeypatch 的 "
        "settings（如 sandbox publish_base_url）传不到 worker，进而按真实站点运行"
    )
    assert isinstance(env, dict)
    return env


def test_prepare_passes_current_settings_to_worker(monkeypatch: pytest.MonkeyPatch) -> None:
    """settings 决定子进程站点/模式/数据目录；改了 settings，env 必须跟着变。"""
    fake = _install_settings(
        monkeypatch,
        publish_base_url=SENTINEL_BASE_URL,
        gray_mode="publish",
        playwright_headless=True,
        playwright_executable=SENTINEL_EXECUTABLE,
        enable_xhs_publish=True,
        allow_auto_publish=True,
    )

    env = _prepare_and_capture_env(monkeypatch, "worker-env-contract")

    assert env[KEY_BASE_URL] == SENTINEL_BASE_URL
    assert env[KEY_DATA_DIR] == str(fake.data_dir)
    assert env[KEY_GRAY_MODE] == "publish"
    assert env[KEY_HEADLESS] == "true"
    assert env[KEY_PUBLISH_ENABLED] == "true"
    assert env[KEY_ALLOW_AUTO_PUBLISH] == "true"
    assert env[KEY_EXECUTABLE] == SENTINEL_EXECUTABLE
    # 继承项仍在：是「继承 + 覆盖」，不是用 settings 重建一份残缺环境。
    assert "PATH" in env or "SystemRoot" in env


def test_empty_executable_does_not_write_empty_key(monkeypatch: pytest.MonkeyPatch) -> None:
    """可执行文件配置为空时不写空串键：否则会盖掉外部注入的浏览器路径。"""
    monkeypatch.delenv(KEY_EXECUTABLE, raising=False)
    _install_settings(
        monkeypatch,
        publish_base_url=SENTINEL_BASE_URL,
        gray_mode="",
        playwright_headless=False,
        playwright_executable="",
        enable_xhs_publish=True,
        allow_auto_publish=True,
    )

    env = _prepare_and_capture_env(monkeypatch, "worker-env-empty")

    assert env.get(KEY_EXECUTABLE) is None, "settings.playwright_executable 为空时不应写空串键"
    assert env[KEY_HEADLESS] == "false"
    assert env[KEY_GRAY_MODE] == ""
    assert env[KEY_DATA_DIR] == str(settings.data_dir)
    assert env[KEY_BASE_URL] == SENTINEL_BASE_URL