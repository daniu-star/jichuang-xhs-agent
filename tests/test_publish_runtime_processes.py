"""R12-3：``app/publish_runtime/processes.py`` 的直接测试（不起真浏览器、不杀进程）。

重点覆盖关闭链路的可测分支：

* ``_dedupe_failures``：同一 pid 只保留第一条失败原因；
* ``_close_one``：成功 / 普通失败 / 看门狗强制回收（ok=True + detail.forced）；
* ``close_browser_resources``：严格 page → context → browser 顺序、未创建对象也记账；
* ``_CloseWatchdog``：正常 stop 不触发兜底；超时后写 cleanup_stall_start/reap 且
  在 abort 之前 stop 能安全退出（**绝不触发 os._exit**，所有进程操作都被 monkeypatch）。

进程树操作（``_descendant_processes``/``_reap_processes``/``_terminate_process_tree``）
全部用 monkeypatch 替身，测试不会碰真实进程。
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from app.publish_runtime import processes as proc_mod
from app.publish_runtime.processes import (
    _CloseWatchdog,
    _close_one,
    _dedupe_failures,
    close_browser_resources,
)


def _cleanup_entries(session_dir: Path) -> list[dict]:
    path = session_dir / "cleanup.jsonl"
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def test_dedupe_failures_keeps_first_per_pid() -> None:
    failures = [
        {"pid": 100, "error": "taskkill 失败"},
        {"pid": 100, "error": "仍在运行"},
        {"pid": 200, "error": "仍在运行"},
    ]

    deduped = _dedupe_failures(failures)

    assert deduped == [
        {"pid": 100, "error": "taskkill 失败"},
        {"pid": 200, "error": "仍在运行"},
    ]


def test_dedupe_failures_preserves_order() -> None:
    deduped = _dedupe_failures(
        [{"pid": 3, "error": "a"}, {"pid": 1, "error": "b"}, {"pid": 3, "error": "c"}]
    )
    assert [item["pid"] for item in deduped] == [3, 1]


def test_close_one_success_returns_none(tmp_path: Path) -> None:
    called: list[str] = []

    failure = _close_one(
        "page",
        lambda: called.append("closed"),
        session_dir=tmp_path,
        task_id="t1",
        stage="cleanup",
    )

    assert failure is None
    assert called == ["closed"]
    entries = _cleanup_entries(tmp_path)
    assert len(entries) == 1
    assert entries[0]["action"] == "close_page"
    assert entries[0]["ok"] is True
    assert entries[0]["elapsed_ms"] is not None


def test_close_one_failure_is_returned_and_logged(tmp_path: Path) -> None:
    def _boom():
        raise RuntimeError("driver gone")

    failure = _close_one(
        "context", _boom, session_dir=tmp_path, task_id="t1", stage="cleanup"
    )

    assert failure is not None
    assert failure["resource"] == "context"
    assert failure["stage"] == "cleanup"
    assert "driver gone" in failure["error"]
    entries = _cleanup_entries(tmp_path)
    assert entries[0]["action"] == "close_context"
    assert entries[0]["ok"] is False
    assert entries[0]["detail"]["forced"] is False


def test_close_one_forced_by_watchdog_counts_as_recovered(tmp_path: Path) -> None:
    """看门狗已强杀驱动时，close 抛错属于预期，记为强制回收而不是失败。"""

    def _boom():
        raise RuntimeError("Connection closed while reading from the driver")

    watchdog = SimpleNamespace(
        forced=True,
        forced_reason="stall_timeout",
        forced_at="2026-11-24T08:00:00+00:00",
    )

    failure = _close_one(
        "browser",
        _boom,
        session_dir=tmp_path,
        task_id="t1",
        stage="publish",
        watchdog=watchdog,
    )

    assert failure is None
    entries = _cleanup_entries(tmp_path)
    assert entries[0]["ok"] is True
    assert entries[0]["detail"]["forced"] is True
    assert entries[0]["detail"]["forced_reason"] == "stall_timeout"


def test_close_one_not_forced_still_reports_failure(tmp_path: Path) -> None:
    watchdog = SimpleNamespace(forced=False, forced_reason="", forced_at="")

    def _boom():
        raise RuntimeError("boom")

    failure = _close_one(
        "browser",
        _boom,
        session_dir=tmp_path,
        task_id="t1",
        stage="publish",
        watchdog=watchdog,
    )

    assert failure is not None
    assert _cleanup_entries(tmp_path)[0]["ok"] is False


def test_close_browser_resources_order_and_success(tmp_path: Path) -> None:
    order: list[str] = []

    page = SimpleNamespace(close=lambda: order.append("page"))
    context = SimpleNamespace(close=lambda: order.append("context"))
    browser = SimpleNamespace(close=lambda: order.append("browser"))

    failures = close_browser_resources(
        page, context, browser, session_dir=tmp_path, task_id="t1", stage="cleanup"
    )

    assert failures == []
    assert order == ["page", "context", "browser"]
    assert [entry["action"] for entry in _cleanup_entries(tmp_path)] == [
        "close_page",
        "close_context",
        "close_browser",
    ]


def test_close_browser_resources_skips_uncreated_and_continues(tmp_path: Path) -> None:
    order: list[str] = []

    context = SimpleNamespace(close=lambda: order.append("context"))

    def _browser_boom():
        order.append("browser")
        raise RuntimeError("driver exited")

    browser = SimpleNamespace(close=_browser_boom)

    failures = close_browser_resources(
        None, context, browser, session_dir=tmp_path, task_id="t1", stage="cleanup"
    )

    assert order == ["context", "browser"]
    assert [item["resource"] for item in failures] == ["browser"]
    actions = [entry["action"] for entry in _cleanup_entries(tmp_path)]
    assert actions == ["close_page", "close_context", "close_browser"]
    page_entry = _cleanup_entries(tmp_path)[0]
    assert page_entry["detail"] == {"created": False}


def test_close_browser_resources_all_none(tmp_path: Path) -> None:
    failures = close_browser_resources(
        None, None, None, session_dir=tmp_path, task_id="t1", stage="cleanup"
    )
    assert failures == []
    assert all(entry["detail"] == {"created": False} for entry in _cleanup_entries(tmp_path))


def test_watchdog_normal_stop_does_not_stall(tmp_path: Path) -> None:
    watchdog = _CloseWatchdog(session_dir=tmp_path, task_id="t1", stage="cleanup")
    watchdog.stop()

    assert watchdog.stalled is False
    assert watchdog.forced is False
    assert watchdog.forced_reason == ""
    assert not watchdog._thread.is_alive()
    assert _cleanup_entries(tmp_path) == []


def test_watchdog_stall_records_audit_chain(tmp_path: Path, monkeypatch) -> None:
    """关闭卡住时：先记 cleanup_stall_start，再记 repo 结果；abort 前 stop 必须安全返回。"""
    monkeypatch.setattr(proc_mod, "CLOSE_STALL_SECONDS", 0.1)
    monkeypatch.setattr(proc_mod, "CLOSE_ABORT_SECONDS", 5.0)
    monkeypatch.setattr(proc_mod, "_descendant_processes", lambda root_pid: [])
    monkeypatch.setattr(proc_mod, "_reap_processes", lambda pids: ([], []))

    watchdog = _CloseWatchdog(session_dir=tmp_path, task_id="t1", stage="publish")
    deadline = time.time() + 5.0
    while not watchdog.stalled and time.time() < deadline:
        time.sleep(0.01)

    assert watchdog.stalled is True
    assert watchdog.forced is True
    assert watchdog.forced_reason == "stall_timeout"

    watchdog.stop()  # 阻塞在 _stop.wait(CLOSE_ABORT_SECONDS) 的线程应立即返回

    assert not watchdog._thread.is_alive()
    actions = [entry["action"] for entry in _cleanup_entries(tmp_path)]
    assert "cleanup_stall_start" in actions
    assert "cleanup_stall_reap" in actions
    assert "cleanup_stall_abort" not in actions
    start = next(e for e in _cleanup_entries(tmp_path) if e["action"] == "cleanup_stall_start")
    assert start["ok"] is True
    assert start["detail"]["timeout_s"] == 0.1
    assert start["detail"]["forced_reason"] == "stall_timeout"
    assert start["elapsed_ms"] >= 0


@pytest.mark.parametrize("stage", ["publish", "cleanup", ""])
def test_watchdog_stop_is_idempotent(tmp_path: Path, stage: str) -> None:
    watchdog = _CloseWatchdog(session_dir=tmp_path, task_id="t1", stage=stage)
    watchdog.stop()
    watchdog.stop()  # 重复 stop 不应抛错，也不应等待太久
    assert not watchdog._thread.is_alive()
