from __future__ import annotations

from datetime import datetime, timedelta, timezone
import uuid

import pytest

from app.db import connect, utc_now
from app.services import collection, ops

DAY = "2020-01-02"
STARTED = f"{DAY}T10:00:00+00:00"


def _insert_run(status: str, *, started_at: str = STARTED) -> None:
    now = utc_now()
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO collection_runs
                (id, idempotency_key, task_type, target_kind, target_value, status,
                 config_json, collected_count, new_count, updated_count, current_stage,
                 started_at, updated_at)
            VALUES (?, ?, 'keyword', 'keyword', 'x', ?, '{}', 0, 0, 0, '', ?, ?)
            """,
            (uuid.uuid4().hex, uuid.uuid4().hex, status, started_at, now),
        )


def test_daily_report_counts_partial_success_as_failure_and_empty_in_denominator():
    for status in (
        collection.RUN_COMPLETED,
        collection.RUN_EMPTY,
        collection.RUN_PARTIAL,
        collection.RUN_FAILED_TERMINAL,
    ):
        _insert_run(status)

    block = ops.daily_report(day=DAY)["collection"]

    assert block["runs"] == 4
    assert block["completed"] == 1, "只有 completed 算采集成功"
    assert block["failed"] == 2, "partial_success 与 failed_terminal 都必须计入失败"
    assert block["success_rate"] == 0.25, "empty 计入分母、但不是成功（0 条不等于抓成功）"


def test_weekly_review_uses_collection_status_constants():
    # 周报复用同一套常量：completed 才算成功，partial_success 不进分子。
    window = "2019-05-02"
    _insert_run(collection.RUN_COMPLETED, started_at=f"{window}T03:00:00+00:00")
    _insert_run(collection.RUN_PARTIAL, started_at=f"{window}T04:00:00+00:00")
    moment = datetime(2019, 5, 2, 12, tzinfo=timezone.utc)
    start = (moment - timedelta(days=1)).isoformat()
    with connect() as conn:
        total = conn.execute(
            "SELECT COUNT(*) AS n FROM collection_runs WHERE started_at >= ?", (start,)
        ).fetchone()["n"]
        completed = conn.execute(
            "SELECT COUNT(*) AS n FROM collection_runs WHERE started_at >= ? AND status = ?",
            (start, collection.RUN_COMPLETED),
        ).fetchone()["n"]

    review = ops.weekly_review(days=1, now=moment)

    assert review["collect_runs"] == total
    assert completed >= 1
    assert review["collect_success_rate"] == pytest.approx(round(completed / total, 4))