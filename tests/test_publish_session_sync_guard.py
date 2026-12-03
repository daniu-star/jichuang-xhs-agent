"""读取路径时间守卫：worker 旧 status.json 不得回退人工 resolve 终态。"""

from app.services.publisher_ops.store import (
    _worker_regresses_finished,
    _worker_status_is_stale,
)


def test_stale_when_worker_older_than_row() -> None:
    assert _worker_status_is_stale(
        "2026-11-27T06:10:49.893681+00:00", "2026-11-27T07:01:59.648308+00:00"
    )


def test_fresh_when_worker_newer_than_row() -> None:
    assert not _worker_status_is_stale(
        "2026-11-27T07:05:00+00:00", "2026-11-27T07:01:59.648308+00:00"
    )


def test_equal_second_is_stale() -> None:
    assert _worker_status_is_stale(
        "2026-11-27T07:01:59+00:00", "2026-11-27T07:01:59.648308+00:00"
    )


def test_unparsable_timestamps_fail_open() -> None:
    # 无法比较时保持原有同步行为（fail-open），避免 status.json 缺字段时状态卡死。
    assert not _worker_status_is_stale("", "2026-11-27T07:01:59+00:00")
    assert not _worker_status_is_stale("not-a-date", "2026-11-27T07:01:59+00:00")


def test_row_finished_worker_active_is_regression() -> None:
    # 时间戳异常（如旧进程回写）时用状态兜底：终态行不能被非终态 worker 覆盖。
    assert _worker_regresses_finished("publishing", "published")
    assert _worker_regresses_finished("filled", "result_unknown")
    assert _worker_regresses_finished("ready_for_confirmation", "failed")
    assert _worker_regresses_finished("", "published")


def test_no_regression_when_worker_finished_or_row_active() -> None:
    assert not _worker_regresses_finished("published", "published")
    assert not _worker_regresses_finished("publishing", "publishing")
