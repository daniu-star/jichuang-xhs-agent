"""V2-5-03：可恢复任务执行器（claim/lease + 历史表）验收。

覆盖：并发抢占、租约续期与过期接管、旧 claim 不能覆盖新结果、失败落库且不中断
其它任务、跳过原因、重启不重复执行、总览可查、旧 JSON 一次性导入且不再写回。

所有用例使用固定的历史日期（2020 年），并通过 `now` 注入时钟，
避免与真实时钟、`tests/test_scheduler.py` 的用例互相污染。
"""
from __future__ import annotations

import json
import threading
from datetime import datetime, timedelta
from typing import Any

import pytest

from app.db import connect, json_load, row_dict
from app.services import scheduler


@pytest.fixture(autouse=True)
def _clean_scheduled_jobs():
    """调度历史表是会话级共享的，用例前后都清理，避免跨文件互相污染。"""
    with connect() as conn:
        conn.execute("DELETE FROM scheduled_jobs")
    yield
    with connect() as conn:
        conn.execute("DELETE FROM scheduled_jobs")


def _row(job_key: str, scheduled_for: str) -> dict[str, Any] | None:
    """读取指定任务某天的数据库记录（测试直接查库核对落库结果）。"""
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM scheduled_jobs WHERE job_key = ? AND scheduled_for = ?",
            (job_key, scheduled_for),
        ).fetchone()
        return row_dict(row) if row else None


def _stub_runners(
    monkeypatch: pytest.MonkeyPatch,
    overrides: dict[str, Any] | None = None,
) -> list[str]:
    """替换全部运行器，记录调用顺序；overrides 可注入抛错/跳过行为。"""
    calls: list[str] = []

    def make(name: str):
        def runner() -> dict[str, Any]:
            calls.append(name)
            return {"ok": name}

        return runner

    mapping = {job.key: make(job.key) for job in scheduler.JOBS}
    if overrides:
        mapping.update(overrides)
    monkeypatch.setattr(scheduler, "RUNNERS", mapping)
    return calls


# --- claim / lease ----------------------------------------------------------


def test_concurrent_claim_only_one_worker_wins():
    """多个 worker 并发抢同一任务：只有一个 rowcount==1，其余拿 None。"""
    job_key, day = "race_job", "2020-02-03"
    moment = datetime(2020, 2, 3, 9, 0)
    worker_count = 5
    barrier = threading.Barrier(worker_count)
    results: list[dict[str, Any] | None] = []
    lock = threading.Lock()

    def worker(name: str) -> None:
        barrier.wait()
        claimed = scheduler.claim(job_key, day, name, lease_seconds=60, now=moment)
        with lock:
            results.append(claimed)

    threads = [
        threading.Thread(target=worker, args=(f"worker-{index}",))
        for index in range(worker_count)
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=15)

    assert all(not thread.is_alive() for thread in threads)
    winners = [item for item in results if item is not None]
    assert len(winners) == 1
    row = _row(job_key, day)
    assert row is not None
    assert row["status"] == scheduler.STATUS_CLAIMED
    assert row["attempt"] == 1
    assert row["claimed_by"] == winners[0]["claimed_by"]
    # 串行再抢一次也必须是 None：有效租约期内不允许第二个 claim
    assert scheduler.claim(job_key, day, "late-worker", 60, now=moment) is None


def test_expired_lease_allows_takeover_and_old_claim_cannot_finish():
    """租约过期后可被接管，attempt 递增；旧 run_id 不能覆盖新结果。"""
    job_key, day = "lease_job", "2020-02-10"
    t0 = datetime(2020, 2, 10, 9, 0)
    first = scheduler.claim(job_key, day, "worker-a", lease_seconds=60, now=t0)
    assert first is not None and first["attempt"] == 1
    # 租约未过期时第二个 worker 抢不到
    assert scheduler.claim(job_key, day, "worker-b", 60, now=t0 + timedelta(seconds=30)) is None
    # 过期后接管
    later = t0 + timedelta(seconds=61)
    second = scheduler.claim(job_key, day, "worker-b", 60, now=later)
    assert second is not None
    assert second["attempt"] == 2
    assert second["run_id"] != first["run_id"]
    assert second["claimed_by"] == "worker-b"
    # 旧 claim 续租、落结果都失败
    assert scheduler.heartbeat(first["run_id"], 60, now=later) is False
    assert scheduler.finish(first["run_id"], "done", {"detail": {"stale": True}}, now=later) is None
    finished = scheduler.finish(
        second["run_id"], "done", {"detail": {"worker": "b"}}, now=later
    )
    assert finished is not None and finished["status"] == scheduler.STATUS_DONE
    row = _row(job_key, day)
    assert row is not None
    assert row["status"] == scheduler.STATUS_DONE
    assert row["attempt"] == 2
    assert row["claimed_by"] == "worker-b"
    assert json_load(row["result_json"], {})["detail"] == {"worker": "b"}


def test_heartbeat_extends_lease_and_fails_after_takeover():
    job_key, day = "heartbeat_job", "2020-02-17"
    t0 = datetime(2020, 2, 17, 9, 0)
    first = scheduler.claim(job_key, day, "worker-a", 60, now=t0)
    assert first is not None
    # 50 秒后续租到 t0+110
    assert scheduler.heartbeat(first["run_id"], 60, now=t0 + timedelta(seconds=50)) is True
    assert scheduler.claim(job_key, day, "worker-b", 60, now=t0 + timedelta(seconds=100)) is None
    # 到期后被接管，旧心跳返回 False
    second = scheduler.claim(job_key, day, "worker-b", 60, now=t0 + timedelta(seconds=111))
    assert second is not None and second["attempt"] == 2
    assert scheduler.heartbeat(first["run_id"], 60, now=t0 + timedelta(seconds=112)) is False
    assert scheduler.finish(second["run_id"], "done", {"detail": {}}, now=t0 + timedelta(seconds=112))


def test_recover_expired_marks_only_expired_leases():
    job_key, day = "recover_job", "2020-02-24"
    t0 = datetime(2020, 2, 24, 9, 0)
    first = scheduler.claim(job_key, day, "worker-a", lease_seconds=60, now=t0)
    assert first is not None

    not_yet = [
        item for item in scheduler.recover_expired(t0 + timedelta(seconds=30))
        if item["job_key"] == job_key
    ]
    assert not_yet == []
    assert _row(job_key, day)["status"] == scheduler.STATUS_CLAIMED

    recovered = [
        item for item in scheduler.recover_expired(t0 + timedelta(seconds=61))
        if item["job_key"] == job_key
    ]
    assert len(recovered) == 1
    assert recovered[0]["run_id"] == first["run_id"]
    assert "租约" in recovered[0]["error"]
    row = _row(job_key, day)
    assert row is not None
    assert row["status"] == scheduler.STATUS_EXPIRED
    assert row["finished_at"] is not None

    # expired 可以被下一次 claim 接管，attempt 递增
    second = scheduler.claim(job_key, day, "worker-b", 60, now=t0 + timedelta(seconds=61))
    assert second is not None and second["attempt"] == 2
    assert scheduler.finish(second["run_id"], "done", {"detail": {}}, now=t0) is not None


def test_finish_validates_status_and_ownership():
    job_key, day = "terminal_job", "2020-02-27"
    t0 = datetime(2020, 2, 27, 9, 0)
    claimed = scheduler.claim(job_key, day, "worker-a", 60, now=t0)
    assert claimed is not None
    with pytest.raises(ValueError):
        scheduler.finish(claimed["run_id"], "pending", now=t0)
    done = scheduler.finish(claimed["run_id"], "done", {"detail": {"ok": True}}, now=t0)
    assert done is not None and done["status"] == scheduler.STATUS_DONE
    # 已结束的任务不能重复 finish，也不能被再次 claim
    assert scheduler.finish(claimed["run_id"], "done", now=t0) is None
    assert scheduler.heartbeat(claimed["run_id"], 60, now=t0) is False
    assert scheduler.claim(job_key, day, "worker-b", 60, now=t0) is None


def test_run_job_returns_busy_when_lease_is_held():
    job = scheduler.JOBS[0]
    day = "2020-02-05"
    t0 = datetime(2020, 2, 5, 9, 0)
    claimed = scheduler.claim(job.key, day, "worker-a", 60, now=t0)
    assert claimed is not None
    record = scheduler.run_job(job, t0, worker_id="worker-b")
    assert record["status"] == "busy"
    assert record["state"] == "leased"
    assert "租约" in record["detail"]["reason"]


# --- run_due：失败隔离、跳过、重启幂等 --------------------------------------


def test_runner_error_is_persisted_and_other_jobs_continue(monkeypatch):
    """单个任务抛异常 -> 落 failed + error + 分类/next_action，其它任务照常执行。"""

    def boom() -> dict[str, Any]:
        raise RuntimeError("采集通道不可用")

    _stub_runners(
        monkeypatch,
        {
            "trend_collect": boom,
        },
    )
    moment = datetime(2020, 3, 2, 23, 45)
    executed = scheduler.run_due(moment, worker_id="worker-err")
    statuses = {item["key"]: item["status"] for item in executed}
    # 期望从 scheduler.JOBS 派生：新增定时任务时不需要再改这张表
    expected = {job.key: "ok" for job in scheduler.JOBS}
    expected["trend_collect"] = "error"
    assert statuses == expected
    trend_item = next(item for item in executed if item["key"] == "trend_collect")
    assert "采集通道不可用" in trend_item["detail"]["error"]

    row = _row("trend_collect", "2020-03-02")
    assert row is not None
    assert row["status"] == scheduler.STATUS_FAILED
    assert "采集通道不可用" in row["error"]
    result = json_load(row["result_json"], {})
    assert result["error_type"] in scheduler.ERROR_POLICY
    assert result["next_action"]
    assert isinstance(result["retryable"], bool)
    assert result["attempt"] == 1

    # 失败任务当天可重试：同一时刻再跑一轮，只重跑失败任务且 attempt 递增
    retried = scheduler.run_due(moment, worker_id="worker-err")
    assert [item["key"] for item in retried] == ["trend_collect"]
    assert retried[0]["attempt"] == 2
    assert _row("trend_collect", "2020-03-02")["attempt"] == 2


def test_list_runs_exposes_failure_history(monkeypatch):
    """失败历史可查：status/error/attempt/run_id + 错误分类与 next_action。"""

    def boom() -> dict[str, Any]:
        raise RuntimeError("采集通道不可用")

    _stub_runners(monkeypatch, {"trend_collect": boom})
    scheduler.run_due(datetime(2020, 3, 5, 23, 45), worker_id="worker-history")

    history = scheduler.list_runs("trend_collect", limit=5)
    assert history
    latest = history[0]
    assert latest["job_key"] == "trend_collect"
    assert latest["scheduled_for"] == "2020-03-05"
    assert latest["status"] == scheduler.STATUS_FAILED
    assert latest["status_label"] == "error"
    assert latest["attempt"] == 1
    assert latest["run_id"] == latest["result"]["run_id"]
    assert "采集通道不可用" in latest["error"]
    assert latest["result"]["next_action"]
    assert latest["result"]["error_type"] in scheduler.ERROR_POLICY

    all_history = scheduler.list_runs(limit=50)
    assert {"trend_collect", "account_refresh"} <= {
        item["job_key"] for item in all_history
    }
    days = [item["scheduled_for"] for item in all_history]
    assert days == sorted(days, reverse=True)


def test_skipped_runner_is_persisted_with_reason(monkeypatch):
    _stub_runners(
        monkeypatch,
        {job.key: (lambda: {"skipped": "未配置关键词"}) for job in scheduler.JOBS},
    )
    executed = scheduler.run_due(datetime(2020, 3, 3, 23, 45), worker_id="worker-skip")
    assert {item["status"] for item in executed} == {"skipped"}
    assert {item["state"] for item in executed} == {scheduler.STATUS_SKIPPED}
    row = _row("trend_collect", "2020-03-03")
    assert row is not None
    assert row["status"] == scheduler.STATUS_SKIPPED
    assert row["error"] == ""
    result = json_load(row["result_json"], {})
    assert result["skipped_reason"] == "未配置关键词"
    assert result["detail"]["skipped"] == "未配置关键词"


def test_restart_does_not_rerun_done_jobs(monkeypatch):
    calls = _stub_runners(monkeypatch)
    day = datetime(2020, 3, 4, 9, 30)
    first = scheduler.run_due(day, worker_id="worker-a")
    assert [item["key"] for item in first] == ["trend_collect", "account_refresh"]
    assert calls == ["trend_collect", "account_refresh"]
    assert _row("trend_collect", "2020-03-04")["status"] == scheduler.STATUS_DONE

    # 模拟服务重启：全新的 Scheduler 实例（新 worker_id）不会重复执行
    restarted = scheduler.Scheduler(interval=5, worker_id="worker-b")
    assert restarted.tick(day + timedelta(minutes=1)) == []
    assert calls == ["trend_collect", "account_refresh"]
    # 直接 claim 同一天同样拿不到租约
    assert scheduler.claim("trend_collect", "2020-03-04", "worker-b", 60, now=day) is None


# --- 总览 -------------------------------------------------------------------


def test_schedule_overview_reports_last_run_and_next_run(monkeypatch):
    _stub_runners(monkeypatch)
    scheduler.run_due(datetime(2020, 4, 1, 9, 30), worker_id="worker-overview")
    overview = scheduler.schedule_overview(datetime(2020, 4, 1, 9, 40))
    assert overview["enabled"] is False  # conftest 在测试环境关闭调度线程
    assert overview["storage"] == "sqlite:scheduled_jobs"
    assert [job["key"] for job in overview["jobs"]] == [
        job.key for job in scheduler.JOBS
    ]
    trend = overview["jobs"][0]
    assert trend["last"]["status"] == "ok"
    assert trend["last"]["state"] == scheduler.STATUS_DONE
    assert trend["last"]["attempt"] == 1
    assert trend["last"]["run_id"]
    assert trend["due_now"] is False
    assert trend["next_run_at"].startswith("2020-04-02T08:30")
    # 23:30 的日报当天还没到点，下一次执行时间是当天
    daily = next(job for job in overview["jobs"] if job["key"] == "daily_report")
    assert daily["due_now"] is False
    assert daily["next_run_at"].startswith("2020-04-01T23:30")
    assert overview["recoverable"]["pending"] == 0


def test_schedule_overview_reports_failure_and_next_action(monkeypatch):
    def boom() -> dict[str, Any]:
        raise TimeoutError("采集接口超时")

    _stub_runners(
        monkeypatch,
        {
            "trend_collect": boom,
            "account_refresh": lambda: {"ok": True},
            "daily_report": lambda: {"ok": True},
        },
    )
    scheduler.run_due(datetime(2020, 4, 2, 23, 45), worker_id="worker-fail")
    overview = scheduler.schedule_overview(datetime(2020, 4, 2, 23, 50))
    trend = overview["jobs"][0]
    assert trend["due_now"] is True  # failed 允许当天重试
    assert trend["last"]["status"] == "error"
    assert trend["last"]["state"] == scheduler.STATUS_FAILED
    assert "采集接口超时" in trend["last"]["error"]
    assert trend["last"]["next_action"]
    assert trend["last"]["retryable"] is True
    # 已到期（failed 可重试）的任务下一轮 tick 就会执行，next_run_at 即当前时刻
    assert trend["next_run_at"].startswith("2020-04-02T23:50")


def test_schedule_overview_shows_expired_lease():
    job_key, day = "daily_report", "2020-05-01"
    t0 = datetime(2020, 5, 1, 10, 0)
    # 先清理其它用例可能遗留的过期租约，保证 pending 计数只反映本用例
    scheduler.recover_expired(t0)
    claimed = scheduler.claim(job_key, day, "worker-crashed", lease_seconds=30, now=t0)
    assert claimed is not None
    overview = scheduler.schedule_overview(t0 + timedelta(seconds=61))
    assert overview["recoverable"]["pending"] == 1
    assert overview["recoverable"]["items"][0]["run_id"] == claimed["run_id"]
    daily = next(job for job in overview["jobs"] if job["key"] == job_key)
    assert daily["lease_expired"] is True
    assert daily["running"] is False
    assert daily["last"]["state"] == scheduler.STATUS_CLAIMED
    # 收尾：把过期租约标记掉，避免影响后面的用例
    assert scheduler.recover_expired(t0 + timedelta(seconds=61))


def test_schedule_overview_marks_running_job_as_not_due():
    job_key, day = "daily_report", "2020-05-02"
    t0 = datetime(2020, 5, 2, 23, 45)
    scheduler.recover_expired(t0)
    claimed = scheduler.claim(job_key, day, "worker-live", lease_seconds=600, now=t0)
    assert claimed is not None
    overview = scheduler.schedule_overview(t0 + timedelta(seconds=60))
    daily = next(job for job in overview["jobs"] if job["key"] == job_key)
    assert daily["running"] is True
    assert daily["due_now"] is False
    assert daily["lease_expired"] is False
    assert overview["recoverable"]["pending"] == 0
    # 收尾：释放租约
    assert scheduler.finish(
        claimed["run_id"], "done", {"detail": {}}, now=t0 + timedelta(seconds=61)
    )


# --- 旧 JSON：一次性导入、不再写回 ------------------------------------------


def test_legacy_json_is_imported_once_and_not_written_back(
    monkeypatch: pytest.MonkeyPatch, tmp_path
):
    path = tmp_path / "scheduler_state.json"
    path.write_text(
        json.dumps(
            {
                "jobs": {
                    "trend_collect": {
                        "date": "2020-06-01",
                        "at": "08:30:05",
                        "status": "ok",
                        "detail": {"run_id": "legacy-run"},
                    }
                }
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(scheduler, "_state_path", lambda: path)
    monkeypatch.setattr(scheduler, "_legacy_imported", False)

    assert scheduler._import_legacy_state() == 1
    row = _row("trend_collect", "2020-06-01")
    assert row is not None
    assert row["status"] == scheduler.STATUS_DONE
    assert row["run_id"] == "legacy-import"
    assert row["attempt"] == 1
    assert json_load(row["result_json"], {})["imported_from"] == "scheduler_state.json"
    # 幂等：第二次不再导入
    assert scheduler._import_legacy_state() == 0

    # 导入的 done 记录会阻止当天重复执行，且不会把新状态写回 JSON
    _stub_runners(monkeypatch)
    executed = scheduler.run_due(datetime(2020, 6, 1, 9, 30), worker_id="worker-legacy")
    assert [item["key"] for item in executed] == ["account_refresh"]
    saved = json.loads(path.read_text(encoding="utf-8"))
    assert saved["jobs"]["trend_collect"]["status"] == "ok"
    assert "updated_at" not in saved


def test_run_due_does_not_write_legacy_json(monkeypatch, tmp_path):
    path = tmp_path / "scheduler_state.json"
    monkeypatch.setattr(scheduler, "_state_path", lambda: path)
    _stub_runners(monkeypatch)
    scheduler.run_due(datetime(2020, 6, 2, 9, 30), worker_id="worker-json")
    assert not path.exists()
