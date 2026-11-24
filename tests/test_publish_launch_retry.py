"""R5-N8 回归：浏览器启动失败可恢复化（重试 + 可诊断 + 错误码分离）。

背景（Lead 已取证，不重复验证）：接近全量串行上下文下，Chromium 已打印
`<launched> pid=...`，但在 Playwright 通过 `--remote-debugging-pipe` 连上之前
退出，浏览器日志只有安全软件 hook 的 `ANOMALY: meaningless REX prefix used`，
没有 profile 占用类报错。旧实现一次 launch 失败就把整单置 failed 且不可恢复。

本文件覆盖：
- `launch_with_retry`：一次失败后恢复、连续失败原样抛原始异常、`attempts=1`、
  `on_attempt` 调用顺序、backoff 参数、单次错误截断 400 字；
- `_cleanup_stale_browser`：重试前只记录可疑残留，不删除用户数据；
- `_mark_launch_failed`：`launch_error.txt` 完整/脱敏/截断 8000 字 + 可行动
  failed 状态（不得写成 result_unknown）。
真实浏览器 launch 分支本身不在单测里运行（需要 Playwright 驱动与真浏览器），
由 loop/scripts 的手工复现覆盖——这是本测试文件已知的覆盖边界。
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from app import publish_worker


def _session_dir(tmp_path: Path) -> Path:
    path = tmp_path / "session-r5n8"
    path.mkdir()
    return path


def test_launch_retry_recovers_after_first_failure(monkeypatch):
    sleeps: list[float] = []
    monkeypatch.setattr(publish_worker.time, "sleep", sleeps.append)
    calls: list[int] = []

    def launch():
        calls.append(len(calls) + 1)
        if len(calls) == 1:
            raise RuntimeError("Target page, context or browser has been closed")
        return object()

    context, records = publish_worker.launch_with_retry(launch)

    assert context is not None
    assert calls == [1, 2]
    assert [record["attempt"] for record in records] == [1, 2]
    assert records[0]["ok"] is False
    assert "Target page, context or browser has been closed" in records[0]["error"]
    assert records[1]["ok"] is True
    assert records[1]["error"] == ""
    assert sleeps == [publish_worker.LAUNCH_BACKOFF_SECONDS]


def test_launch_retry_raises_original_exception_after_two_failures(monkeypatch):
    sleeps: list[float] = []
    monkeypatch.setattr(publish_worker.time, "sleep", sleeps.append)
    seen: list[dict] = []
    calls = 0
    message = "Target page, context or browser has been closed"

    def launch():
        nonlocal calls
        calls += 1
        raise ValueError(message) from None

    with pytest.raises(ValueError) as excinfo:
        publish_worker.launch_with_retry(launch, on_attempt=seen.append)

    # 原始异常类型与文本必须原样保留（不许包装成新异常类型）
    assert type(excinfo.value) is ValueError
    assert str(excinfo.value) == message
    assert calls == 2
    assert len(seen) == 2
    assert sleeps == [publish_worker.LAUNCH_BACKOFF_SECONDS]


def test_launch_retry_attempts_one_calls_once(monkeypatch):
    monkeypatch.setattr(publish_worker.time, "sleep", lambda _seconds: None)
    calls = 0

    def launch():
        nonlocal calls
        calls += 1
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError):
        publish_worker.launch_with_retry(launch, attempts=1)

    assert calls == 1


def test_launch_retry_on_attempt_records_in_order(monkeypatch):
    monkeypatch.setattr(publish_worker.time, "sleep", lambda _seconds: None)
    seen: list[tuple[int, bool]] = []
    calls = 0

    def launch():
        nonlocal calls
        calls += 1
        if calls == 1:
            raise RuntimeError("first failure")
        return "context"

    def on_attempt(record: dict) -> None:
        seen.append((record["attempt"], record["ok"]))

    publish_worker.launch_with_retry(launch, on_attempt=on_attempt)

    assert seen == [(1, False), (2, True)]


def test_launch_retry_backoff_uses_expected_seconds(monkeypatch):
    sleeps: list[float] = []
    monkeypatch.setattr(publish_worker.time, "sleep", sleeps.append)
    calls = 0

    def launch():
        nonlocal calls
        calls += 1
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError):
        publish_worker.launch_with_retry(launch, attempts=3)

    # 三次尝试只等待两次，参数是声明的 backoff（秒）
    assert sleeps == [publish_worker.LAUNCH_BACKOFF_SECONDS] * 2


def test_launch_retry_truncates_error_to_400_chars(monkeypatch):
    monkeypatch.setattr(publish_worker.time, "sleep", lambda _seconds: None)
    long_message = "测" * 2000  # 2000 字符，不含可被 redact 命中的 ASCII 令牌
    assert len(long_message) == 2000
    seen: list[dict] = []

    def launch():
        raise UserWarning(long_message)

    with pytest.raises(UserWarning):
        publish_worker.launch_with_retry(launch, attempts=1, on_attempt=seen.append)

    assert len(seen) == 1
    assert seen[0]["ok"] is False
    # 记录里截断到 400 字；原始异常本身不被截断
    assert len(seen[0]["error"]) == publish_worker.LAUNCH_ATTEMPT_ERROR_CHARS == 400


def test_cleanup_stale_browser_only_records(tmp_path):
    profile_dir = tmp_path / "browser-profile"
    profile_dir.mkdir()
    debug_log = profile_dir / "chrome_debug.log"
    debug_log.write_text("debug", encoding="utf-8")
    singleton = profile_dir / "SingletonLock"
    singleton.write_text("", encoding="utf-8")

    info = publish_worker._cleanup_stale_browser(profile_dir)

    assert info["profile"] == "browser-profile"
    assert info["chrome_debug_log"] is True
    assert "SingletonLock" in info["singleton_files"]
    # 只记录不删除：用户数据必须保留
    assert debug_log.exists()
    assert singleton.exists()
    assert info["removed"] == []


def test_launch_failure_writes_diagnostics_and_actionable_status(tmp_path):
    session_dir = _session_dir(tmp_path)
    exc = RuntimeError(
        "BrowserType.launch_persistent_context: Target page, context or browser "
        "has been closed\nBrowser logs:\n<launched> pid=73976\n"
        "[pid=73976][out] ANOMALY: meaningless REX prefix used\n"
        "Authorization: Bearer abcdefghijklmnopqrstuvwxyz"
    )
    attempts = [
        {"attempt": 1, "ok": False, "error": "Target page...", "seconds": 0.8},
        {"attempt": 2, "ok": False, "error": "Target page...", "seconds": 0.9},
    ]

    publish_worker._mark_launch_failed(session_dir, exc, attempts)

    log_path = session_dir / publish_worker.LAUNCH_ERROR_FILENAME
    assert log_path.exists()
    text = log_path.read_text(encoding="utf-8")
    # 完整原始异常（含 Browser logs 与 ANOMALY）必须落盘
    assert "Browser logs" in text
    assert "ANOMALY: meaningless REX prefix used" in text
    assert "attempts: 2" in text
    assert "attempt 1" in text and "attempt 2" in text
    # 落盘前过 redact：Bearer 令牌被替换
    assert "abcdefghijklmnopqrstuvwxyz" not in text
    assert "***" in text

    payload = json.loads((session_dir / "status.json").read_text(encoding="utf-8"))
    assert payload["status"] == "failed"  # 不是 result_unknown
    assert payload["error_stage"] == "launch_browser"
    assert payload["failure_code"] == "browser_launch_failed"
    assert payload["message"] == publish_worker.LAUNCH_FAILED_MESSAGE
    assert "本次未发布任何内容" in payload["message"]
    assert "可直接重试" in payload["message"]
    assert "安全软件" in payload["message"]


def test_launch_error_log_truncated_to_8000(tmp_path):
    session_dir = _session_dir(tmp_path)
    exc = RuntimeError("错误信息" * 5000)  # 20000 字符

    publish_worker._mark_launch_failed(session_dir, exc, [])

    text = (session_dir / publish_worker.LAUNCH_ERROR_FILENAME).read_text(encoding="utf-8")
    assert len(text) <= publish_worker.LAUNCH_ERROR_MAX_CHARS == 8000
    assert "attempts: 0" in text


def test_launch_failure_archives_diagnostics_outside_session_dir(tmp_path):
    """会话目录属于临时产物会被清理；失败证据必须另存一份供用户报障。"""
    session_dir = _session_dir(tmp_path)
    exc = RuntimeError("Target page, context or browser has been closed")

    publish_worker._mark_launch_failed(session_dir, exc, [])

    archive = (
        publish_worker.settings.data_dir
        / "logs"
        / "launch_errors"
        / f"{session_dir.name}-{publish_worker.LAUNCH_ERROR_FILENAME}"
    )
    assert archive.exists()
    # 归档内容与会话内文件一致（同脱敏、同截断口径）
    assert archive.read_text(encoding="utf-8") == (
        session_dir / publish_worker.LAUNCH_ERROR_FILENAME
    ).read_text(encoding="utf-8")


def test_worker_env_propagates_parent_settings(monkeypatch):
    """worker 子进程必须读到父进程当前 settings（sandbox 测试靠它注入假站点）。"""
    from dataclasses import replace

    from app.services import publisher

    fake = replace(
        publisher.settings,
        publish_base_url="http://127.0.0.1:8899",
        playwright_headless=True,
        playwright_executable="",
        enable_xhs_publish=True,
        allow_auto_publish=False,
        gray_mode="publish",
    )
    monkeypatch.setattr(publisher, "settings", fake)
    # 继承的环境里不能预先有 executable，否则无法断言「空值不写键」
    monkeypatch.delenv("PLAYWRIGHT_CHROMIUM_EXECUTABLE", raising=False)
    monkeypatch.setenv("JICHUANG_TEST_INHERITED", "keep-me")

    env = publisher._worker_env()

    assert env["XHS_PUBLISH_BASE_URL"] == "http://127.0.0.1:8899"
    assert env["PLAYWRIGHT_HEADLESS"] == "true"
    assert env["JICHUANG_DATA_DIR"] == str(fake.data_dir)
    assert env["ENABLE_XHS_PUBLISH"] == "true"
    assert env["JICHUANG_ALLOW_AUTO_PUBLISH"] == "false"
    assert env["XHS_GRAY_MODE"] == "publish"
    assert "PLAYWRIGHT_CHROMIUM_EXECUTABLE" not in env
    # settings 未覆盖的键继续从当前环境继承（不引入行为漂移）
    assert env["JICHUANG_TEST_INHERITED"] == "keep-me"

    with_executable = replace(fake, playwright_executable="C:/chrome/chrome.exe")
    monkeypatch.setattr(publisher, "settings", with_executable)
    assert (
        publisher._worker_env()["PLAYWRIGHT_CHROMIUM_EXECUTABLE"]
        == "C:/chrome/chrome.exe"
    )


def test_classify_launch_error_recognizes_profile_in_use():
    from app.publish_runtime import launch as launch_runtime

    exit_21 = RuntimeError(
        "BrowserType.launch_persistent_context: Target page, context or browser "
        "has been closed\n<process did exit: exitCode=21, signal=null>"
    )
    marker = RuntimeError("CHROME_RESULT_CODE_PROFILE_IN_USE")
    wording = RuntimeError("The user data directory is already in use")
    other = RuntimeError("Target page, context or browser has been closed")

    assert launch_runtime.classify_launch_error(exit_21) == "profile_in_use"
    assert launch_runtime.classify_launch_error(marker) == "profile_in_use"
    assert launch_runtime.classify_launch_error(wording) == "profile_in_use"
    assert launch_runtime.classify_launch_error(other) == "other"


def test_launch_retry_profile_in_use_waits_within_bound_then_recovers(monkeypatch):
    from app.publish_runtime import launch as launch_runtime

    sleeps: list[float] = []
    real_sleep = launch_runtime.time.sleep

    def _record_sleep(seconds: float) -> None:
        sleeps.append(seconds)
        real_sleep(seconds)

    monkeypatch.setattr(launch_runtime.time, "sleep", _record_sleep)
    error = (
        "BrowserType.launch_persistent_context: Target page, context or browser "
        "has been closed\n<process did exit: exitCode=21, signal=null>"
    )
    calls = 0

    def launch():
        nonlocal calls
        calls += 1
        if calls < 3:
            raise RuntimeError(error)
        return "context"

    context, records = launch_runtime.launch_with_retry(
        launch, profile_wait=0.3, profile_poll=0.05
    )

    assert context == "context"
    assert calls == 3
    assert records[0]["classification"] == "profile_in_use"
    assert records[1]["classification"] == "profile_in_use"
    assert records[2]["ok"] is True
    # 走的是 profile 锁轮询（poll 粒度），不是普通 1.5s backoff
    assert sleeps
    assert max(sleeps) <= 0.05
    # 第一次等待窗口有硬上限：不超过传入的 profile_wait
    assert sum(sleeps) <= 0.35


def test_mark_launch_failed_profile_in_use_message(tmp_path):
    from app.publish_runtime import launch as launch_runtime

    session_dir = _session_dir(tmp_path)
    exc = RuntimeError(
        "BrowserType.launch_persistent_context: Target page, context or browser "
        "has been closed\n<process did exit: exitCode=21, signal=null>"
    )

    launch_runtime._mark_launch_failed(
        session_dir,
        exc,
        [{"attempt": 1, "ok": False, "error": "exitCode=21", "seconds": 1.0}],
    )

    text = (session_dir / launch_runtime.LAUNCH_ERROR_FILENAME).read_text(
        encoding="utf-8"
    )
    assert "classification: profile_in_use" in text

    payload = json.loads((session_dir / "status.json").read_text(encoding="utf-8"))
    assert payload["status"] == "failed"
    assert payload["failure_code"] == "browser_launch_failed"
    assert payload["message"] == launch_runtime.PROFILE_IN_USE_MESSAGE
    assert "占用浏览器配置" in payload["message"]
    # 不能把 profile 占用误诊成安全软件拦截
    assert "安全软件" not in payload["message"]