"""R12-3：``app/publish_runtime/common.py`` 与 ``dom.py`` 的直接测试。

全部使用伪对象，不启动浏览器、不联网：

* common：状态/心跳原子写、Cookie 解析、节流暂停、熔断信号识别、被抑制异常限流、
  动作日志脱敏截断；
* dom：多定位器选择、有界等待（不死等）、结果核对预算、父进程存活判定。
"""
from __future__ import annotations

import json
import logging
from datetime import datetime
from pathlib import Path

import pytest

from app.publish_runtime import common as common_mod
from app.publish_runtime import dom as dom_mod
from app.publish_runtime.common import (
    ANOMALY_TEXTS,
    SUPPRESSED_ERROR_LOG_LIMIT,
    WORKER_VERSION,
    _log_suppressed_error,
    _redact_detail,
    cookie_items,
    detect_anomaly,
    log_action,
    log_cleanup_action,
    now,
    page_text,
    write_status,
)


class _FakeLocator:
    """可编排的定位器替身：count 固定、first 是否可见由 visible 控制。"""

    def __init__(self, *, count: int = 1, visible: bool = True, raises: bool = False):
        self._count = count
        self._visible = visible
        self._raises = raises
        self.first = self

    def count(self) -> int:
        if self._raises:
            raise RuntimeError("locator detached")
        return self._count

    def is_visible(self) -> bool:
        if self._raises:
            raise RuntimeError("locator detached")
        return self._visible


def _visible_locator() -> _FakeLocator:
    return _FakeLocator(count=1, visible=True)


def _hidden_locator() -> _FakeLocator:
    return _FakeLocator(count=1, visible=False)


def _detached_locator() -> _FakeLocator:
    return _FakeLocator(raises=True)


def _read_status(session_dir: Path) -> dict:
    return json.loads((session_dir / "status.json").read_text(encoding="utf-8"))


def _read_jsonl(session_dir: Path, name: str) -> list[dict]:
    path = session_dir / name
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


# ---------------------------------------------------------------- common


def test_redact_detail_redacts_strings_and_keeps_other_types() -> None:
    detail = _redact_detail(
        {
            "cookie": "sessionid=abcdef123456",
            "count": 3,
            "ok": True,
            "missing": None,
            "items": [1, 2],
        }
    )

    assert "abcdef123456" not in detail["cookie"]
    assert "***" in detail["cookie"]
    assert detail["count"] == 3
    assert detail["ok"] is True
    assert detail["missing"] is None
    assert detail["items"] == [1, 2]


def test_now_is_timezone_aware_isoformat() -> None:
    value = now()
    parsed = datetime.fromisoformat(value)

    assert parsed.tzinfo is not None
    assert parsed.utcoffset() is not None


def test_write_status_and_heartbeat(tmp_path: Path) -> None:
    write_status(
        tmp_path,
        "publishing",
        "正在填写标题",
        screenshot_path="/tmp/shot.png",
        failure_code="",
        extra={"progress": 40, "skipped": None},
    )

    status = _read_status(tmp_path)
    assert status["status"] == "publishing"
    assert status["message"] == "正在填写标题"
    assert status["worker_version"] == WORKER_VERSION
    assert status["screenshot_path"] == "/tmp/shot.png"
    assert "failure_code" not in status
    assert status["progress"] == 40
    assert "skipped" not in status
    assert "updated_at" in status

    heartbeat = json.loads((tmp_path / "heartbeat.json").read_text(encoding="utf-8"))
    assert heartbeat["stage"] == ""
    assert heartbeat["worker_version"] == WORKER_VERSION
    assert "pid" in heartbeat and "at" in heartbeat and "token" in heartbeat


def test_cookie_items_parses_and_skips_broken_parts() -> None:
    items = cookie_items("a=1; broken; =2; b=3=x")

    assert [item["name"] for item in items] == ["a", "b"]
    assert items[0]["value"] == "1"
    assert items[1]["value"] == "3=x"
    assert all(item["domain"] == ".xiaohongshu.com" for item in items)
    assert all(item["secure"] is True for item in items)
    assert all(item["sameSite"] == "Lax" for item in items)


class _PausePage:
    def __init__(self) -> None:
        self.waits: list[int] = []

    def wait_for_timeout(self, ms: int) -> None:
        self.waits.append(ms)


class _StubSettings:
    """settings 是 frozen dataclass，直接 setattr 会抛 FrozenInstanceError；
    这里替换模块级引用，模拟「沙盒/真实站点」两种运行环境。"""

    def __init__(self, *, sandbox: bool) -> None:
        self.sandbox_publish = sandbox


def test_pause_is_clamped_in_sandbox(monkeypatch) -> None:
    monkeypatch.setattr(common_mod, "settings", _StubSettings(sandbox=True))
    page = _PausePage()

    common_mod._pause(page, 3000)

    assert page.waits == [250]


def test_pause_has_minimum_of_one_ms(monkeypatch) -> None:
    monkeypatch.setattr(common_mod, "settings", _StubSettings(sandbox=True))
    page = _PausePage()

    common_mod._pause(page, 0)

    assert page.waits == [1]


def test_pause_adds_jitter_in_real_mode(monkeypatch) -> None:
    monkeypatch.setattr(common_mod, "settings", _StubSettings(sandbox=False))
    monkeypatch.setattr(common_mod.random, "randint", lambda low, high: 350)
    page = _PausePage()

    common_mod._pause(page, 3000)

    assert page.waits == [3350]


class _TextPage:
    def __init__(self, text: str = "", *, raises: bool = False) -> None:
        self._text = text
        self._raises = raises

    def evaluate(self, script: str) -> str:
        if self._raises:
            raise RuntimeError("page crashed")
        return self._text


def test_page_text_returns_body_text() -> None:
    assert page_text(_TextPage("标题\n正文")) == "标题\n正文"


def test_page_text_swallows_errors() -> None:
    assert page_text(_TextPage(raises=True)) == ""


class _AnomalyPage:
    def __init__(self, *, closed: bool = False, url: str = "", text: str = "", raises: bool = False):
        self._closed = closed
        self.url = url
        self._text = text
        self._raises = raises

    def is_closed(self) -> bool:
        if self._raises:
            raise RuntimeError("driver gone")
        return self._closed

    def evaluate(self, script: str) -> str:
        return self._text


@pytest.mark.parametrize(
    ("page", "expected"),
    [
        (_AnomalyPage(closed=True), "browser_crashed"),
        (_AnomalyPage(raises=True), "browser_crashed"),
        (_AnomalyPage(url="https://creator.xiaohongshu.com/login"), "login_expired"),
        (_AnomalyPage(text="请完成验证后继续"), "captcha"),
        (_AnomalyPage(text="账号异常，操作过于频繁"), "account_abnormal"),
        (_AnomalyPage(text="扫码登录"), "login_expired"),
        (_AnomalyPage(text="一切正常"), ""),
    ],
)
def test_detect_anomaly_signals(page, expected: str) -> None:
    assert detect_anomaly(page) == expected


def test_anomaly_texts_cover_three_signals() -> None:
    assert set(ANOMALY_TEXTS) == {"captcha", "account_abnormal", "login_expired"}


def test_log_suppressed_error_limits_to_three(tmp_path: Path, caplog) -> None:
    common_mod._suppressed_error_counts.clear()
    caplog.set_level(logging.ERROR, logger="app.publish_worker")

    for index in range(SUPPRESSED_ERROR_LOG_LIMIT + 2):
        _log_suppressed_error("first_visible", RuntimeError(f"e{index}"), session_dir=tmp_path)

    records = [record for record in caplog.records if "已忽略异常" in record.getMessage()]
    assert len(records) == SUPPRESSED_ERROR_LOG_LIMIT
    assert "count=1" in records[0].getMessage()
    assert "count=3" in records[-1].getMessage()


def test_log_action_redacts_and_truncates(tmp_path: Path) -> None:
    log_action(
        tmp_path,
        "task-1",
        "publish",
        "click_publish",
        target="步骤" * 200,
        elapsed_ms=12,
        detail={"cookie": "sessionid=abcdef123456", "step": 3},
    )

    entries = _read_jsonl(tmp_path, "actions.jsonl")
    assert len(entries) == 1
    entry = entries[0]
    assert entry["task_id"] == "task-1"
    assert entry["stage"] == "publish"
    assert entry["action"] == "click_publish"
    assert entry["ok"] is True
    assert entry["elapsed_ms"] == 12
    assert len(entry["target"]) == 300
    assert "abcdef123456" not in json.dumps(entry, ensure_ascii=False)
    assert entry["detail"]["step"] == 3


def test_log_cleanup_action_writes_separate_file(tmp_path: Path) -> None:
    log_cleanup_action(tmp_path, "task-1", "close_page", target="page", ok=False)

    assert _read_jsonl(tmp_path, "actions.jsonl") == []
    entries = _read_jsonl(tmp_path, "cleanup.jsonl")
    assert entries[0]["action"] == "close_page"
    assert entries[0]["ok"] is False
    assert entries[0]["stage"] == "cleanup"


# ---------------------------------------------------------------- dom


def test_first_visible_picks_first_visible_candidate() -> None:
    hidden = _hidden_locator()
    visible = _visible_locator()

    assert dom_mod.first_visible([hidden, visible]) is visible


def test_first_visible_skips_detached_locator(caplog) -> None:
    common_mod._suppressed_error_counts.clear()
    caplog.set_level(logging.ERROR, logger="app.publish_worker")
    visible = _visible_locator()

    assert dom_mod.first_visible([_detached_locator(), visible]) is visible
    assert any("first_visible" in record.getMessage() for record in caplog.records)


def test_first_visible_returns_none_when_nothing_visible() -> None:
    assert dom_mod.first_visible([_hidden_locator(), _hidden_locator()]) is None
    assert dom_mod.first_visible([]) is None


def test_wait_visible_returns_none_after_bounded_wait() -> None:
    started = __import__("time").time()
    assert dom_mod.wait_visible([_hidden_locator()], timeout_ms=120) is None
    assert __import__("time").time() - started < 1.0


def test_wait_visible_returns_when_element_appears() -> None:
    class _Appearing:
        def __init__(self) -> None:
            self.calls = 0
            self.first = self

        def count(self) -> int:
            self.calls += 1
            return 1 if self.calls >= 3 else 0

        def is_visible(self) -> bool:
            return True

    locator = _Appearing()

    assert dom_mod.wait_visible([locator], timeout_ms=1000) is locator
    assert locator.calls >= 2


def test_parent_alive_treats_unknown_pid_as_alive(monkeypatch) -> None:
    assert dom_mod._parent_alive(0) is True
    assert dom_mod._parent_alive(-1) is True

    monkeypatch.setattr(dom_mod.proc, "alive", lambda pid, token: pid == 42)
    assert dom_mod._parent_alive(42) is True
    assert dom_mod._parent_alive(43) is False


class _ResultPage:
    def __init__(self, texts: list[str]) -> None:
        self._texts = texts
        self.queried: list[str] = []

    def get_by_text(self, text: str, exact: bool = True):
        self.queried.append(text)
        return _visible_locator() if text in self._texts else _hidden_locator()


def test_wait_publish_result_queries_success_texts() -> None:
    page = _ResultPage(["发布成功"])

    found = dom_mod.wait_publish_result(page, timeout_ms=200)

    assert found is not None
    assert page.queried == ["发布成功", "发布完成"]


def test_wait_publish_result_returns_none_when_absent() -> None:
    page = _ResultPage([])

    assert dom_mod.wait_publish_result(page, timeout_ms=120) is None
    assert page.queried == ["发布成功", "发布完成"]
