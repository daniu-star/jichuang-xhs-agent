"""每日定时任务验收（任务书 6.2 / Sprint 3「配置每日趋势任务」）。

不依赖真实时钟：所有判定都通过注入 now 完成；运行器用假函数替换。
"""
from __future__ import annotations

from datetime import datetime

import pytest

from app.db import connect
from app.services import scheduler


@pytest.fixture(autouse=True)
def _reset_state(monkeypatch, tmp_path):
    """每个用例使用独立的调度历史（SQLite 表 + 不存在的旧 JSON 路径）。"""
    monkeypatch.setattr(scheduler, "_state_path", lambda: tmp_path / "scheduler_state.json")
    with connect() as conn:
        conn.execute("DELETE FROM scheduled_jobs")
    yield
    # 收尾清理：避免 2026 年的历史行污染后续测试文件（如 test_scheduler_claim 的固定日期断言）。
    with connect() as conn:
        conn.execute("DELETE FROM scheduled_jobs")


@pytest.fixture
def stub_runners(monkeypatch):
    calls: list[str] = []

    def make(name):
        def runner():
            calls.append(name)
            return {"ok": name}

        return runner

    monkeypatch.setattr(
        scheduler,
        "RUNNERS",
        {job.key: make(job.key) for job in scheduler.JOBS},
    )
    return calls


def test_jobs_cover_the_three_daily_actions():
    assert [job.key for job in scheduler.JOBS] == [
        "trend_collect",
        "account_refresh",
        "daily_report",
    ]
    assert [job.at for job in scheduler.JOBS] == ["08:30", "09:00", "23:30"]


def test_nothing_is_due_before_the_scheduled_time():
    state = {"jobs": {}}
    assert scheduler.due_jobs(datetime(2026, 11, 3, 8, 29), state) == []


def test_collect_is_due_at_its_time():
    due = scheduler.due_jobs(datetime(2026, 11, 3, 8, 30), {"jobs": {}})
    assert [job.key for job in due] == ["trend_collect"]


def test_all_jobs_due_late_in_the_day():
    due = scheduler.due_jobs(datetime(2026, 11, 3, 23, 45), {"jobs": {}})
    assert [job.key for job in due] == ["trend_collect", "account_refresh", "daily_report"]


def test_finished_job_is_not_repeated_same_day():
    state = {"jobs": {"trend_collect": {"date": "2026-11-03", "status": "ok"}}}
    due = scheduler.due_jobs(datetime(2026, 11, 3, 9, 0), state)
    assert [job.key for job in due] == ["account_refresh"]


def test_failed_job_is_retried_same_day():
    state = {"jobs": {"trend_collect": {"date": "2026-11-03", "status": "error"}}}
    due = scheduler.due_jobs(datetime(2026, 11, 3, 10, 0), state)
    assert "trend_collect" in [job.key for job in due]


def test_next_day_runs_again():
    state = {
        "jobs": {
            "trend_collect": {"date": "2026-11-02", "status": "ok"},
            "account_refresh": {"date": "2026-11-02", "status": "ok"},
        }
    }
    due = scheduler.due_jobs(datetime(2026, 11, 3, 9, 0), state)
    assert [job.key for job in due] == ["trend_collect", "account_refresh"]


def test_run_due_executes_once_and_persists_state(stub_runners):
    executed = scheduler.run_due(datetime(2026, 11, 3, 9, 30))
    assert stub_runners == ["trend_collect", "account_refresh"]
    assert [item["status"] for item in executed] == ["ok", "ok"]
    with connect() as conn:
        rows = {
            row["job_key"]: row
            for row in conn.execute(
                "SELECT * FROM scheduled_jobs WHERE scheduled_for = ?",
                ("2026-11-03",),
            ).fetchall()
        }
    assert set(rows) == {"trend_collect", "account_refresh"}
    trend_row = rows["trend_collect"]
    assert trend_row["status"] == "done"
    assert trend_row["attempt"] == 1
    assert trend_row["updated_at"].startswith("2026-11-03T09:30")

    # 同一时刻再跑一次不应重复执行
    assert scheduler.run_due(datetime(2026, 11, 3, 9, 31)) == []
    assert stub_runners == ["trend_collect", "account_refresh"]


def test_runner_error_does_not_block_other_jobs(monkeypatch, tmp_path):
    def boom():
        raise RuntimeError("采集通道不可用")

    monkeypatch.setattr(
        scheduler,
        "RUNNERS",
        {
            "trend_collect": boom,
            "account_refresh": lambda: {"ok": True},
            "daily_report": lambda: {"ok": True},
        },
    )
    executed = scheduler.run_due(datetime(2026, 11, 3, 23, 45))
    statuses = {item["key"]: item["status"] for item in executed}
    assert statuses == {
        "trend_collect": "error",
        "account_refresh": "ok",
        "daily_report": "ok",
    }
    assert "采集通道不可用" in executed[0]["detail"]["error"]


def test_skipped_runner_is_recorded_as_skipped(monkeypatch):
    monkeypatch.setattr(
        scheduler,
        "RUNNERS",
        {job.key: (lambda: {"skipped": "未配置关键词"}) for job in scheduler.JOBS},
    )
    executed = scheduler.run_due(datetime(2026, 11, 3, 23, 45))
    assert {item["status"] for item in executed} == {"skipped"}


def test_trend_collect_skips_without_keywords(monkeypatch):
    class FakeSettings:
        trend_keywords = ""

    monkeypatch.setattr(scheduler, "settings", FakeSettings())
    assert scheduler._run_trend_collect() == {"skipped": "未配置 TREND_KEYWORDS，热点任务不执行"}


def test_trend_collect_is_idempotent_within_the_day(monkeypatch):
    class FakeSettings:
        trend_keywords = "通勤穿搭"

    monkeypatch.setattr(scheduler, "settings", FakeSettings())
    imports: list[str] = []

    import app.services.collection as collection
    import app.services.trends as trends

    monkeypatch.setattr(
        trends,
        "create_task",
        lambda payload: {"created": False, "run": {"id": "run-1"}},
    )
    monkeypatch.setattr(trends, "run_task", lambda run_id: imports.append(run_id) or {})
    monkeypatch.setattr(collection, "get_run", lambda run_id: {"status": "completed"})
    result = scheduler._run_trend_collect()
    assert result["skipped"].startswith("当日任务已存在")
    assert imports == []


def test_schedule_overview_reports_due_and_last_run(stub_runners):
    scheduler.run_due(datetime(2026, 11, 3, 9, 30))
    overview = scheduler.schedule_overview(datetime(2026, 11, 3, 9, 40))
    assert overview["enabled"] is False  # conftest 在测试环境关闭调度线程
    assert [job["key"] for job in overview["jobs"]] == [
        "trend_collect",
        "account_refresh",
        "daily_report",
    ]
    trend = next(job for job in overview["jobs"] if job["key"] == "trend_collect")
    assert trend["last"]["status"] == "ok"
    assert trend["due_now"] is False
    assert overview["jobs"][2]["due_now"] is False


def test_state_file_survives_corruption():
    scheduler._state_path().parent.mkdir(parents=True, exist_ok=True)
    scheduler._state_path().write_text("{not json", encoding="utf-8")
    assert scheduler.load_state() == {"jobs": {}}


def test_scheduler_thread_starts_and_stops():
    instance = scheduler.Scheduler(interval=5)
    instance.start()
    assert instance._thread is not None and instance._thread.is_alive()
    # 停止要等在跑的 tick 收尾；全量测试时数据库/文件系统较忙，2s 默认值可能不够。
    instance.stop(timeout=15)
    assert instance._thread.is_alive() is False


def test_schedule_api_exposes_jobs(client):
    body = client.get("/api/ops/schedule").json()
    assert [job["key"] for job in body["jobs"]] == ["trend_collect", "account_refresh", "daily_report"]
    assert body["tick_seconds"] >= 5


def test_schedule_run_api_triggers_due_jobs(monkeypatch, client):
    """接口手动补跑：只验证路由与返回结构，幂等性由单元用例覆盖。"""

    class FakeSettings:
        trend_keywords = ""

    monkeypatch.setattr(scheduler, "settings", FakeSettings())
    response = client.post("/api/ops/schedule/run")
    assert response.status_code == 200
    assert isinstance(response.json()["executed"], list)
