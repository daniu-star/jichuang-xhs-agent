"""阶段 1 验收测试：快照幂等、增量口径、缺失值、失败恢复与完整性检查。

对应《新媒体Agent后续推进任务文档.md》1.4 验收标准。
"""
from __future__ import annotations

import pytest

from app.db import connect, init_db, integrity_check
from app.services import collection, metrics


def _unique(prefix: str) -> str:
    _unique.counter += 1
    return f"{prefix}-{_unique.counter:04d}"


_unique.counter = 0


# --- 1.4.1 / 1.4.2 快照可多条、且同窗口重复执行不新增 -----------------------


def test_snapshot_is_idempotent_within_same_window():
    content_id = _unique("note")
    first = collection.save_note_snapshot(
        content_id=content_id,
        source="test",
        counts={"likes": 10},
        captured_at="2026-11-03T08:05:00+00:00",
        window_minutes=60,
    )
    second = collection.save_note_snapshot(
        content_id=content_id,
        source="test",
        counts={"likes": 99},
        captured_at="2026-11-03T08:55:00+00:00",
        window_minutes=60,
    )
    assert first["created"] is True
    assert second["created"] is False
    assert first["bucket_start"] == second["bucket_start"]
    assert len(collection.list_snapshots(content_id, window_minutes=60)) == 1
    # 同窗口重复执行不会覆盖首次快照的值
    assert collection.list_snapshots(content_id, window_minutes=60)[0]["likes"] == 10


def test_snapshots_across_windows_are_append_only():
    content_id = _unique("note")
    for hour, likes in ((8, 10), (9, 25), (10, 40)):
        collection.save_note_snapshot(
            content_id=content_id,
            source="test",
            counts={"likes": likes},
            captured_at=f"2026-11-03T{hour:02d}:00:00+00:00",
            window_minutes=60,
        )
    snapshots = collection.list_snapshots(content_id, window_minutes=60)
    assert len(snapshots) == 3
    assert [item["likes"] for item in snapshots] == [40, 25, 10]


# --- 1.4.3 增量只能由相邻快照计算 ------------------------------------------


def test_increment_uses_adjacent_snapshots_only():
    content_id = _unique("note")
    collection.save_note_snapshot(
        content_id=content_id,
        source="test",
        counts={"likes": 10},
        captured_at="2026-11-03T08:00:00+00:00",
        window_minutes=60,
    )
    waiting = collection.content_increment(content_id, field="likes", window_minutes=60)
    assert waiting["status"] == "waiting_for_second_snapshot"
    assert waiting["value"] is None

    collection.save_note_snapshot(
        content_id=content_id,
        source="test",
        counts={"likes": 25},
        captured_at="2026-11-03T09:00:00+00:00",
        window_minutes=60,
    )
    result = collection.content_increment(content_id, field="likes", window_minutes=60)
    assert result["status"] == "ok"
    assert result["value"] == 15
    assert result["from_bucket"] != result["to_bucket"]


def test_counter_regression_is_flagged_not_zeroed():
    content_id = _unique("note")
    for hour, likes in ((8, 10), (9, 25), (10, 20)):
        collection.save_note_snapshot(
            content_id=content_id,
            source="test",
            counts={"likes": likes},
            captured_at=f"2026-11-03T{hour:02d}:00:00+00:00",
            window_minutes=60,
        )
    result = collection.content_increment(content_id, field="likes", window_minutes=60)
    assert result["status"] == "counter_regression"
    assert result["value"] is None
    assert result["raw_delta"] == -5


# --- 1.4.4 缺失不补零 ------------------------------------------------------


def test_missing_and_invalid_counts_stay_null():
    content_id = _unique("note")
    collection.save_note_snapshot(
        content_id=content_id,
        source="test",
        counts={"likes": None, "saves": "1.2万", "comments": 3},
        captured_at="2026-11-03T08:00:00+00:00",
        window_minutes=60,
    )
    snapshot = collection.list_snapshots(content_id, window_minutes=60)[0]
    assert snapshot["likes"] is None
    assert snapshot["saves"] is None
    assert snapshot["comments"] == 3
    assert snapshot["shares"] is None
    assert snapshot["field_status"]["likes"] == metrics.FIELD_MISSING
    assert snapshot["field_status"]["saves"] == metrics.FIELD_INVALID


def test_interaction_rate_requires_denominator():
    assert metrics.interaction_rate(5, None)["value"] is None
    assert metrics.interaction_rate(5, None)["reason"] == "missing_denominator"
    assert metrics.interaction_rate(5, 0)["reason"] == "zero_denominator"
    assert metrics.interaction_rate(None, 100)["reason"] == "missing_numerator"
    ok = metrics.interaction_rate(5, 100)
    assert ok["value"] == 0.05
    assert ok["source_tier"] == "B"


def test_count_normalisation_never_returns_zero_for_unknown():
    assert metrics.count_or_none(None) is None
    assert metrics.count_or_none("") is None
    assert metrics.count_or_none("1,234") == 1234
    assert metrics.count_or_none("1.2万") is None
    assert metrics.count_or_none(-3) is None
    assert metrics.count_or_none(True) is None
    assert metrics.count_or_none(0) == 0


# --- 1.4.6 时间统一带时区 --------------------------------------------------


def test_timestamps_must_be_timezone_aware():
    assert metrics.normalize_timestamp("2026-11-03T08:00:00+00:00").endswith("+00:00")
    assert metrics.normalize_timestamp("2026-11-03T16:00:00+08:00").startswith(
        "2026-11-03T08:00:00"
    )
    with pytest.raises(metrics.MetricError, match="缺少时区信息"):
        metrics.parse_timestamp("2026-11-03T08:00:00")
    with pytest.raises(metrics.MetricError):
        collection.save_note_snapshot(
            content_id=_unique("note"),
            source="test",
            counts={"likes": 1},
            captured_at="2026-11-03T08:00:00",
        )


# --- 1.4.6 失败任务可从失败阶段继续 ---------------------------------------


def test_transient_failure_resumes_from_failed_stage():
    created = collection.create_run(
        task_type="watch_account",
        target_kind="account",
        target_value=_unique("acct"),
    )
    run_id = created["run"]["id"]
    collection.set_stage(run_id, "fetch_list")
    failure = collection.record_failure(
        run_id, stage="fetch_detail", error_type="network_transient", message="连接超时"
    )
    assert failure["retryable"] is True
    plan = collection.resume_plan(run_id)
    assert plan["resume_stage"] == "fetch_detail"
    assert plan["status"] == collection.RUN_FAILED_RETRYABLE


def test_non_retryable_failure_stops_automatic_resume():
    created = collection.create_run(
        task_type="watch_account",
        target_kind="account",
        target_value=_unique("acct"),
    )
    run_id = created["run"]["id"]
    collection.record_failure(run_id, stage="authenticate", error_type="login_expired")
    plan = collection.resume_plan(run_id)
    assert plan["resume_stage"] is None
    assert plan["retryable"] is False
    assert plan["status"] == collection.RUN_PAUSED_LOGIN

    collection.record_failure(run_id, stage="fetch_list", error_type="captcha")
    assert collection.resume_plan(run_id)["status"] == collection.RUN_PAUSED_VERIFICATION

    collection.record_failure(
        run_id, stage="normalize", error_type="structure_changed"
    )
    assert collection.resume_plan(run_id)["status"] == collection.RUN_PAUSED_STRUCTURE


# --- 7.5 幂等 --------------------------------------------------------------


def test_collection_run_creation_is_idempotent():
    target = _unique("keyword")
    first = collection.create_run(
        task_type="trend_discovery", target_kind="keyword", target_value=target
    )
    second = collection.create_run(
        task_type="trend_discovery", target_kind="keyword", target_value=target
    )
    assert first["created"] is True
    assert second["created"] is False
    assert first["run"]["id"] == second["run"]["id"]


def test_raw_notes_are_kept_per_run_without_overwrite():
    created = collection.create_run(
        task_type="trend_discovery",
        target_kind="keyword",
        target_value=_unique("keyword"),
    )
    run_id = created["run"]["id"]
    first = collection.save_raw_note(
        run_id=run_id, source="spider_xhs", source_id="note-1", payload={"a": 1}
    )
    second = collection.save_raw_note(
        run_id=run_id, source="spider_xhs", source_id="note-1", payload={"a": 2}
    )
    assert first["created"] is True
    assert second["created"] is False
    assert first["payload_hash"] == second["payload_hash"]


# --- 1.4.7 完整性检查 ------------------------------------------------------


def test_integrity_check_returns_ok():
    init_db()
    result = integrity_check()
    assert result["status"] == "ok", result
    assert result["missing_tables"] == []
    assert result["foreign_key_violations"] == 0


# --- 1.4.8 历史数据不被迁移脚本删除 ---------------------------------------


def test_historical_rows_survive_migrations():
    init_db()
    with connect() as conn:
        conn.execute(
            """
            INSERT OR IGNORE INTO signals
            (source, source_id, keyword, title, content, author, url, metrics,
             raw, collected_at)
            VALUES ('test', 'stage1-keep', '', '阶段1保留检查', '', '', '', '{}', '{}',
                    '2026-11-03T08:00:00+00:00')
            """
        )
        before = int(conn.execute("SELECT count(*) FROM signals").fetchone()[0])
    init_db()
    with connect() as conn:
        after = int(conn.execute("SELECT count(*) FROM signals").fetchone()[0])
        kept = conn.execute(
            "SELECT count(*) FROM signals WHERE source_id = 'stage1-keep'"
        ).fetchone()[0]
    assert after == before
    assert kept == 1
