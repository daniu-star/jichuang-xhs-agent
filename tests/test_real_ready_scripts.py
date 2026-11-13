"""验证新增长期脚本：就绪自查与留证工具（纯函数 + 最小 SQLite 夹具）。

覆盖：
- Cookie 字段解析/缺失判断（不依赖真实凭证）；
- 依赖探测与解释器报告；
- 本地自然日 → UTC 区间换算（Asia/Shanghai 无 tzdata 时的固定偏移兜底）；
- 真实库事实查询（collect/recovery）能正确读列、不被吞异常；
- 证据行渲染与表头初始化。
"""
from __future__ import annotations

import importlib.util
import sqlite3
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
VERIFY = ROOT / "scripts" / "verify_real_ready.py"
PERIOD = ROOT / "scripts" / "period_evidence.py"


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def verify_ready():
    return _load(VERIFY, "verify_real_ready_under_test")


@pytest.fixture(scope="module")
def period_evidence():
    return _load(PERIOD, "period_evidence_under_test")


# --- verify_real_ready ------------------------------------------------------


def test_parse_cookie_fields_returns_names_only(verify_ready):
    names = verify_ready.parse_cookie_fields("a1=v1; web_session=v2; a1=v3; broken; =v4")
    assert names == ["a1", "web_session"]


def test_missing_fields_is_case_insensitive(verify_ready):
    assert verify_ready.missing_fields(["A1", "WEB_SESSION"], ["a1", "web_session"]) == []
    assert verify_ready.missing_fields(["a1"], ["a1", "access-token-creator.xiaohongshu.com"]) == [
        "access-token-creator.xiaohongshu.com"
    ]


def test_cookie_report_separates_collect_and_publish(verify_ready):
    web_only = verify_ready.cookie_report(
        "a1=1; web_session=2", "/tmp/cookie.md", exists=True, mtime="2026-11-05 09:00:00"
    )
    assert web_only["collect_ready"] is True
    assert web_only["publish_fields_ready"] is False
    assert web_only["missing_publish"] == ["access-token-creator.xiaohongshu.com"]

    full = verify_ready.cookie_report(
        "a1=1; web_session=2; access-token-creator.xiaohongshu.com=3",
        "/tmp/cookie.md",
        exists=True,
    )
    assert full["publish_fields_ready"] is True
    assert "1" not in full["fields"]  # 只暴露字段名


def test_dependency_report_reports_missing(verify_ready):
    def fake_find(name):
        return None if name in {"execjs", "retry"} else object()

    report = verify_ready.dependency_report(fake_find, ("curl_cffi", "execjs", "retry"))
    assert report["ok"] is False
    assert report["missing"] == ["execjs", "retry"]


def test_interpreter_report_flags_venv(verify_ready, tmp_path):
    fake = verify_ready.interpreter_report(
        str(tmp_path / ".venv-win" / "Scripts" / "python.exe"),
        (3, 12, 10),
        deps={"ok": True, "missing": []},
        venv_win=tmp_path / ".venv-win" / "Scripts" / "python.exe",
    )
    assert fake["is_venv_win"] is True
    assert fake["version"] == "3.12.10"
    assert fake["ok"] is True


def test_build_report_offline_without_network(verify_ready):
    report = verify_ready.build_report(
        online=False,
        executable="C:/Python/python.exe",
        version=(3, 12, 10),
        cookie_text="a1=1; web_session=2",
        cookie_file="C:/tmp/cookie.md",
        find_spec=lambda name: object(),
        health={
            "playwright_installed": True,
            "publish_enabled": False,
            "creator_cookie_ready": False,
            "sandbox": False,
            "base_url": "https://www.xiaohongshu.com",
        },
        now=lambda: datetime(2026, 11, 5, 9, 0, 0),
    )
    assert report["collection_preconditions_ready"] is True
    assert report["collection_ready"] is False  # 离线不算“已验证”
    assert report["publish_ready"] is False
    assert any("登录态是否有效" in item for item in report["unverified"])


def test_render_text_never_contains_cookie_value(verify_ready):
    secret = "SUPER_SECRET_COOKIE_VALUE_123"
    report = verify_ready.build_report(
        online=False,
        executable="C:/Python/python.exe",
        version=(3, 12, 10),
        cookie_text=f"a1={secret}; web_session={secret}",
        cookie_file="C:/tmp/cookie.md",
        find_spec=lambda name: object(),
        health={"playwright_installed": True, "publish_enabled": False,
                "creator_cookie_ready": False, "sandbox": False, "base_url": "x"},
        now=lambda: datetime(2026, 11, 5, 9, 0, 0),
    )
    text = verify_ready.render_text(report)
    assert secret not in text
    assert "a1" in text


# --- period_evidence --------------------------------------------------------


def test_day_bounds_utc_uses_local_day(period_evidence):
    start, end = period_evidence.day_bounds_utc("2026-11-04", "Asia/Shanghai")
    assert start == "2026-11-03 16:00:00"
    assert end == "2026-11-04 16:00:00"


def test_resolve_tz_falls_back_to_fixed_offset(period_evidence):
    zone = period_evidence.resolve_tz("asia/shanghai")
    assert zone.utcoffset(datetime(2026, 11, 5, 12, 0)) == timedelta(hours=8)
    assert period_evidence.resolve_tz("utc").utcoffset(datetime(2026, 11, 5)) == timedelta(0)
    with pytest.raises(ValueError):
        period_evidence.resolve_tz("mars/olympus")


def _make_conn(tmp_path: Path) -> sqlite3.Connection:
    db = tmp_path / "jichuang.db"
    conn = sqlite3.connect(db)
    conn.executescript(
        """
        CREATE TABLE collection_runs (
            id TEXT PRIMARY KEY, idempotency_key TEXT, task_type TEXT, status TEXT,
            collected_count INTEGER DEFAULT 0, new_count INTEGER DEFAULT 0,
            current_stage TEXT DEFAULT '', started_at TEXT, correlation_id TEXT DEFAULT ''
        );
        CREATE TABLE collection_failures (
            id INTEGER PRIMARY KEY, run_id TEXT, stage TEXT, error_type TEXT,
            occurred_at TEXT, message TEXT
        );
        CREATE TABLE note_snapshots (content_id TEXT, captured_at TEXT);
        CREATE TABLE publish_outcomes (
            publish_session_id TEXT, window_hours INTEGER, collected_at TEXT
        );
        CREATE TABLE publish_recovery_tasks (
            session_id TEXT, window_hours INTEGER, status TEXT, due_at TEXT
        );
        """
    )
    return conn


def test_collect_facts_reads_real_columns(period_evidence, tmp_path):
    conn = _make_conn(tmp_path)
    conn.execute(
        "INSERT INTO collection_runs (id, status, collected_count, new_count, current_stage,"
        " started_at, correlation_id) VALUES (?,?,?,?,?,?,?)",
        ("run-1", "done", 10, 4, "finish", "2026-11-04T05:00:00+00:00", "corr-1"),
    )
    conn.execute(
        "INSERT INTO collection_failures (run_id, stage, error_type, occurred_at)"
        " VALUES (?,?,?,?)",
        ("run-2", "authenticate", "login_required", "2026-11-04T05:00:00+00:00"),
    )
    conn.execute("INSERT INTO note_snapshots VALUES ('note-1', '2026-11-04T05:01:00+00:00')")
    conn.commit()

    facts = period_evidence.collect_facts(conn, "2026-11-03 16:00:00", "2026-11-04 16:00:00")
    assert facts["runs"] == 1
    assert facts["status"] == {"done": 1}
    assert facts["collected"] == 10
    assert facts["new"] == 4
    assert facts["failures"] == {"login_required": 1}
    assert facts["latest_run_id"] == "run-1"
    assert facts["latest_correlation_id"] == "corr-1"
    conn.close()


def test_collect_facts_raises_on_schema_drift(period_evidence, tmp_path):
    conn = _make_conn(tmp_path)
    conn.execute("ALTER TABLE collection_runs RENAME TO collection_runs_old")
    with pytest.raises(sqlite3.Error):
        period_evidence.collect_facts(conn, "2026-11-03 16:00:00", "2026-11-04 16:00:00")
    conn.close()


def test_recovery_facts_counts_windows(period_evidence, tmp_path):
    conn = _make_conn(tmp_path)
    conn.execute("INSERT INTO publish_outcomes VALUES ('s1', 24, '2026-11-04T05:00:00+00:00')")
    conn.execute("INSERT INTO publish_outcomes VALUES ('s1', 72, '2026-11-04T05:00:00+00:00')")
    # 当日到期的一条 + 历史逾期的一条：前者进当日统计，两者都算逾期未回收
    conn.execute(
        "INSERT INTO publish_recovery_tasks VALUES"
        " ('s1', 168, 'pending', '2026-11-04T05:00:00+00:00')"
    )
    conn.execute(
        "INSERT INTO publish_recovery_tasks VALUES"
        " ('s2', 168, 'pending', '2020-01-01T00:00:00+00:00')"
    )
    conn.commit()

    facts = period_evidence.recovery_facts(
        conn, "2026-11-03 16:00:00", "2026-11-04 16:00:00"
    )
    assert facts["windows"] == {24: 1, 72: 1}
    assert facts["recovery_tasks"] == {"pending": 1}
    assert facts["overdue_pending"] == 2
    conn.close()


def test_record_and_row_are_stable(period_evidence):
    record = period_evidence.build_record(
        "collect",
        facts={
            "runs": 1,
            "status": {"done": 1},
            "collected": 10,
            "new": 3,
            "failures": {},
            "snapshots": 2,
            "latest_run_id": "r1",
            "latest_correlation_id": "c1",
            "latest_stage": "finish",
        },
        day="2026-11-04",
        tz="Asia/Shanghai",
        note="第 1 次",
        keyword="通勤穿搭",
        now=datetime(2026, 11, 4, 14, 0, 0, tzinfo=timezone(timedelta(hours=8))),
    )
    row = period_evidence.render_row(record)
    assert row.startswith("| 2026-11-04 14:00:00 | 真实只读采集 | 通勤穿搭 |")
    assert "运行 1 次" in row
    assert "C（本机数据库事实" in row


def test_append_evidence_creates_header_once(period_evidence, tmp_path):
    path = tmp_path / "evidence.md"
    record = period_evidence.build_record(
        "ops",
        facts={"scheduled_jobs": 0, "job_status": {}, "failed_jobs": [],
               "actions": 1, "audit_rows": 0},
        day="2026-11-04",
        tz="Asia/Shanghai",
        now=datetime(2026, 11, 4, 23, 0, 0, tzinfo=timezone(timedelta(hours=8))),
    )
    period_evidence.append_evidence(path, record)
    period_evidence.append_evidence(path, record)
    text = path.read_text(encoding="utf-8")
    assert text.count("# V2 连续运行证据") == 1
    assert text.count("| 2026-11-04 23:00:00 |") == 2
