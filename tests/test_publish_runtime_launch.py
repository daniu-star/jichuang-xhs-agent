"""R12-3：``app/publish_runtime/launch.py`` 的直接测试（不起真浏览器）。

覆盖 R11 修复的三个关键点，防止再次退化：

1. ``classify_launch_error``：5 个 profile 占用特征 → ``profile_in_use``，其余 → ``other``；
2. ``_profile_locked`` / ``_wait_profile_release``：锁文件判定与**有界**等待（不会无限转）；
3. ``launch_with_retry``：普通失败 2 次 + 退避；profile 占用提升到 3 次尝试；
   末次原样抛出（保留根因，不包装）；``on_attempt`` 每次都有记录。
"""
from __future__ import annotations

import time
from pathlib import Path

import pytest

from app.publish_runtime import launch as launch_mod
from app.publish_runtime.launch import (
    LAUNCH_ATTEMPTS,
    LAUNCH_PROFILE_IN_USE_ATTEMPTS,
    LAUNCH_PROFILE_WAIT_SECONDS,
    classify_launch_error,
    launch_with_retry,
)


@pytest.mark.parametrize(
    "text",
    [
        "BrowserType.launch: Target page, context or browser has been closed (exitCode=21)",
        "Profile in use by another process",
        "profile_in_use",
        "The user data directory is already in use",
        "Failed to create a ProcessSingleton for your profile directory",
    ],
)
def test_classify_launch_error_recognizes_profile_in_use(text: str) -> None:
    assert classify_launch_error(RuntimeError(text)) == "profile_in_use"


def test_classify_launch_error_is_case_insensitive() -> None:
    assert classify_launch_error(RuntimeError("EXITCODE=21 PROFILE_IN_USE")) == "profile_in_use"


def test_classify_launch_error_falls_back_to_other() -> None:
    assert classify_launch_error(RuntimeError("安全软件拦截了 chrome.exe")) == "other"
    assert classify_launch_error(TimeoutError("connect timeout")) == "other"


def test_profile_locked_without_dir_is_treated_as_locked() -> None:
    """无法判断时按「仍占用」处理：宁可多等，不要撞一个正在使用的 Profile。"""
    assert launch_mod._profile_locked(None) is True


def test_profile_locked_detects_lock_files(tmp_path: Path) -> None:
    profile = tmp_path / "browser-profile"
    profile.mkdir()
    assert launch_mod._profile_locked(profile) is False

    for name in ("lockfile", "SingletonLock", "SingletonCookie", "SingletonSocket"):
        lock = profile / name
        lock.write_text("locked", encoding="utf-8")
        assert launch_mod._profile_locked(profile) is True
        lock.unlink()


def test_wait_profile_release_returns_immediately_when_free(tmp_path: Path) -> None:
    elapsed = launch_mod._wait_profile_release(tmp_path, timeout=0.5, poll=0.05)
    assert elapsed < 0.2


def test_wait_profile_release_is_bounded(tmp_path: Path, monkeypatch) -> None:
    """锁一直不释放时，等待必须有硬上限（不能把 worker 挂死）。"""
    monkeypatch.setattr(launch_mod, "_profile_locked", lambda profile_dir: True)

    started = time.time()
    elapsed = launch_mod._wait_profile_release(tmp_path, timeout=0.2, poll=0.05)
    wall = time.time() - started

    assert 0.15 <= elapsed <= 0.35
    assert wall < 1.0
    assert elapsed <= 0.2 + 0.1


def test_wait_profile_release_stops_when_unlocked(tmp_path: Path, monkeypatch) -> None:
    calls = {"count": 0}

    def _locked(profile_dir):
        calls["count"] += 1
        return calls["count"] <= 2

    monkeypatch.setattr(launch_mod, "_profile_locked", _locked)

    elapsed = launch_mod._wait_profile_release(tmp_path, timeout=1.0, poll=0.05)

    assert calls["count"] == 3
    assert elapsed < 0.5


def test_launch_with_retry_succeeds_on_first_attempt() -> None:
    attempts: list[dict] = []
    context = object()

    result, records = launch_with_retry(
        lambda: context,
        attempts=2,
        backoff=0.0,
        on_attempt=attempts.append,
    )

    assert result is context
    assert len(records) == 1
    assert records[0]["ok"] is True
    assert records[0]["error"] == ""
    assert attempts == records


def test_launch_with_retry_retries_generic_failure_then_raises_original() -> None:
    error = RuntimeError("ANOMALY: meaningless REX prefix used")
    calls = {"count": 0}

    def _launch():
        calls["count"] += 1
        raise error

    with pytest.raises(RuntimeError) as excinfo:
        launch_with_retry(_launch, attempts=LAUNCH_ATTEMPTS, backoff=0.0)

    assert excinfo.value is error, "末次失败必须原样抛出，保留根因"
    assert calls["count"] == LAUNCH_ATTEMPTS == 2


def test_launch_with_retry_escalates_profile_in_use_attempts() -> None:
    calls = {"count": 0}
    records: list[dict] = []

    def _launch():
        calls["count"] += 1
        raise RuntimeError("Chromium launch failed (exitCode=21)")

    with pytest.raises(RuntimeError):
        launch_with_retry(
            _launch,
            attempts=LAUNCH_ATTEMPTS,
            backoff=0.0,
            on_attempt=records.append,
            profile_dir=None,
            profile_attempts=LAUNCH_PROFILE_IN_USE_ATTEMPTS,
            profile_wait=0.0,
            profile_poll=0.05,
        )

    assert calls["count"] == LAUNCH_PROFILE_IN_USE_ATTEMPTS == 3
    assert len(records) == 3
    assert all(record["classification"] == "profile_in_use" for record in records)


def test_launch_with_retry_profile_in_use_then_success() -> None:
    calls = {"count": 0}

    def _launch():
        calls["count"] += 1
        if calls["count"] == 1:
            raise RuntimeError("profile in use (exitCode=21)")
        return "context"

    result, records = launch_with_retry(
        _launch,
        attempts=2,
        backoff=0.0,
        profile_dir=None,
        profile_attempts=LAUNCH_PROFILE_IN_USE_ATTEMPTS,
        profile_wait=0.0,
        profile_poll=0.05,
    )

    assert result == "context"
    assert [record["ok"] for record in records] == [False, True]
    assert records[0]["classification"] == "profile_in_use"


def test_launch_with_retry_generic_failure_then_success() -> None:
    calls = {"count": 0}

    def _launch():
        calls["count"] += 1
        if calls["count"] == 1:
            raise TimeoutError("temporarily unavailable")
        return "ok"

    result, records = launch_with_retry(_launch, attempts=2, backoff=0.0)

    assert result == "ok"
    assert len(records) == 2
    assert records[0]["classification"] == "other"


def test_launch_with_retry_truncates_long_error() -> None:
    """record 里的 error 要截断，避免把整段驱动日志塞进 status。"""
    long_message = "boom " + "x" * 2000
    records: list[dict] = []

    def _launch():
        raise RuntimeError(long_message)

    with pytest.raises(RuntimeError):
        launch_with_retry(_launch, attempts=1, backoff=0.0, on_attempt=records.append)

    assert len(records) == 1
    assert len(records[0]["error"]) <= launch_mod.LAUNCH_ATTEMPT_ERROR_CHARS
    assert records[0]["error"].startswith("boom")
