from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from app.db import SCHEMA_VERSION, connect, schema_version, utc_now
from app.services import asset_sets, content_calendar, note_metrics, note_review, owner_accounts, preflight, usage_events


def _make_job(*, account_id: str = "default", title: str = "测试标题", hook: str = "测试钩子") -> int:
    now = utc_now()
    with connect() as conn:
        topic_id = conn.execute(
            """
            INSERT INTO topic_cards
                (title, audience, user_problem, angle, content_function, score,
                 evidence_ids, evidence_mode, knowledge_refs, status, created_at,
                 source, source_ref, created_by, account_id)
            VALUES (?, '', '', '', 'test', 0, '[]', 'platform_evidence', '[]',
                    'candidate', ?, 'knowledge', 'test', '', ?)
            """,
            (title, now, account_id),
        ).lastrowid
        job_id = conn.execute(
            """
            INSERT INTO content_jobs
                (topic_card_id, status, selected_title, selected_hook, body,
                 generation_packet, review, created_at, updated_at, account_id)
            VALUES (?, 'approved', ?, ?, '', '{}', '{}', ?, ?, ?)
            """,
            (topic_id, title, hook, now, now, account_id),
        ).lastrowid
    return int(job_id)


def _add_asset(job_id: int, *, cover: bool = True) -> int:
    now = utc_now()
    set_id = f"set-test-{job_id}"
    with connect() as conn:
        conn.execute(
            """
            INSERT OR IGNORE INTO asset_sets (id, job_id, label, source, created_at, updated_at)
            VALUES (?, ?, '测试素材', 'test', ?, ?)
            """,
            (set_id, job_id, now, now),
        )
        return int(
            conn.execute(
                """
                INSERT INTO content_assets
                    (job_id, set_id, filename, position, role, is_cover, selected,
                     size, width, height, model, prompt_hash,
                     created_at, updated_at)
                VALUES (?, ?, ?, 0, 'cover', ?, 1, 10, 1024, 1536,
                        'openai/gpt-image-2.5-sunburst', 'hash', ?, ?)
                """,
                (job_id, set_id, f"test-{job_id}.png", 1 if cover else 0, now, now),
            ).lastrowid
        )


def _add_session(job_id: int, *, session_id: str = "sess-m1", account_id: str = "default") -> str:
    now = utc_now()
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO publish_sessions
                (id, content_job_id, status, image_paths, message, platform_url,
                 created_at, updated_at, content_hash, account_id, mode)
            VALUES (?, ?, 'published', '[]', '', 'https://www.xiaohongshu.com/explore/x',
                    ?, ?, 'hash', ?, 'live')
            """,
            (session_id, job_id, now, now, account_id),
        )
    return session_id


def test_schema_27_migrates_calendar_metrics_and_usage():
    version = schema_version()
    # 契约随版本扩展：断言当前库等于代码目标版本，而不是把某个历史版本号写死。
    assert version["current"] == SCHEMA_VERSION
    with connect() as conn:
        tables = {
            row["name"]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
        assert {"content_calendar", "note_metrics", "usage_events"} <= tables
        metric_columns = {
            row["name"] for row in conn.execute("PRAGMA table_info(note_metrics)")
        }
        assert {"views", "likes", "collects", "comments", "shares", "window_hours"} <= metric_columns


def test_calendar_lifecycle_and_account_isolation():
    job_id = _make_job()
    planned = "2026-11-20T10:00:00+08:00"
    item = content_calendar.create(job_id, planned_at=planned, note="先做封面")
    other = None
    other_item = None
    try:
        assert item["status"] == "idea"
        assert item["job_id"] == job_id
        with pytest.raises(ValueError, match="一条内容只安排一个计划位"):
            content_calendar.create(job_id, planned_at=planned)

        with pytest.raises(ValueError, match="不允许"):
            content_calendar.update(item["id"], status="published")
        item = content_calendar.update(item["id"], status="draft")
        assert item["status"] == "draft"
        with pytest.raises(ValueError, match="不允许"):
            content_calendar.update(item["id"], status="ready")
        item = content_calendar.update(item["id"], planned_at="2026-11-21T10:00:00+08:00")
        assert item["planned_at"].startswith("2026-11-21")
        week = content_calendar.list_week("2026-11-18T00:00:00+08:00")
        assert [row["id"] for row in week] == [item["id"]]
        assert content_calendar.due_reminders(now="2026-11-21T09:00:00+08:00") == []
        assert [row["id"] for row in content_calendar.due_reminders(now="2026-11-21T11:00:00+08:00")] == [item["id"]]
        content_calendar.mark_reminded(item["id"])
        assert content_calendar.due_reminders(now="2026-11-21T11:00:00+08:00") == []

        other = owner_accounts.create_account("M1 隔离账号", {})
        other_job = _make_job(account_id=other["id"], title="另一个账号的内容")
        other_item = content_calendar.create(
            other_job, account_id=other["id"], planned_at=planned
        )
        assert [row["id"] for row in content_calendar.list_range("2026-11-01", "2026-12-01")] == [item["id"]]
        with pytest.raises(ValueError, match="日历计划不存在"):
            content_calendar.get(other_item["id"], account_id="default")
    finally:
        # 计划位写的是固定历史时间点，残留行会变成 /api/calendar/due 的逾期污染。
        if other_item is not None:
            content_calendar.delete(other_item["id"], account_id=other["id"])
        content_calendar.delete(item["id"])


def test_calendar_normalizes_timezone_offsets():
    job_id = _make_job()
    item = content_calendar.create(
        job_id, planned_at="2026-11-20T00:30:00+08:00"
    )
    try:
        assert item["planned_at"].startswith("2026-11-19T16:30")

        # +08:00 的 00:30 属于 UTC 前一天，不能落进 20 日 UTC 的区间。
        assert content_calendar.list_range(
            "2026-11-20T00:00:00Z", "2026-11-21T00:00:00Z"
        ) == []
        assert [row["id"] for row in content_calendar.list_range(
            "2026-11-19T00:00:00Z", "2026-11-20T00:00:00Z"
        )] == [item["id"]]
    finally:
        content_calendar.delete(item["id"])


def test_note_metrics_capture_from_outcome_and_manual_upsert():
    job_id = _make_job()
    cover_id = _add_asset(job_id)
    session_id = _add_session(job_id)
    now = utc_now()
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO publish_outcomes
                (publish_session_id, window_hours, account_id, content_job_id,
                 likes, saves, comments, shares, impressions, views,
                 metrics_source, source_tier, field_status_json, collected_at)
            VALUES (?, 24, 'default', ?, 11, 5, 3, 2, 100, 80, 'creator', 'A', '{}', ?)
            """,
            (session_id, job_id, now),
        )

    item = note_metrics.capture(job_id, session_id=session_id, window_hours=24)
    assert item["views"] == 80
    assert item["likes"] == 11
    assert item["collects"] == 5
    assert item["cover_asset_id"] == cover_id
    assert item["source"] == "creator"

    again = note_metrics.manual(
        job_id, window_hours=24, values={"views": 90, "likes": 12, "collects": 6}
    )
    assert again["id"] == item["id"]
    assert again["views"] == 90
    assert len(note_metrics.list_for_job(job_id)) == 1

    note_metrics.manual(
        job_id, window_hours=72, values={"views": 200, "likes": 20, "collects": 10}
    )
    assert len(note_metrics.list_for_job(job_id)) == 2
    with pytest.raises(ValueError, match="24 / 72 / 168"):
        note_metrics.capture(job_id, window_hours=48, values={"views": 1})


def test_usage_events_summary_handles_unpriced_cost():
    account = owner_accounts.create_account("M1 用量隔离账号", {})
    other = owner_accounts.create_account("M1 用量其他账号", {})
    usage_events.record(
        "360", "openai/gpt-image-2.5-sunburst", "image",
        job_id=1, account_id=account["id"], images=2, latency_ms=1000, cost_micros=2500,
    )
    usage_events.record(
        "360", "bytedance/doubao-seed-2-0-pro", "llm",
        job_id=1, account_id=account["id"], tokens_in=100, tokens_out=50, latency_ms=500,
    )
    usage_events.record(
        "360", "openai/gpt-image-2.5-sunburst", "image",
        job_id=1, account_id=other["id"], images=9, latency_ms=9000,
    )
    data = usage_events.summary(account_id=account["id"], days=30)
    totals = data["totals"]
    assert totals["events"] == 2
    assert totals["images"] == 2
    assert totals["tokens_in"] == 100
    assert totals["tokens_out"] == 50
    assert totals["cost_micros"] == 2500
    assert totals["unpriced_events"] == 1
    assert len(data["by_provider"]) == 2


def test_note_review_uses_small_sample_language():
    account = owner_accounts.create_account("复盘隔离账号", {})
    account_id = account["id"]
    first = _make_job(account_id=account_id, title="同一标题", hook="同一钩子")
    second = _make_job(account_id=account_id, title="同一标题", hook="同一钩子")
    _add_asset(first)
    _add_asset(second, cover=False)
    note_metrics.manual(
        first, account_id=account_id, window_hours=24,
        values={"views": 100, "likes": 5, "collects": 2},
    )
    note_metrics.manual(
        second, account_id=account_id, window_hours=24,
        values={"views": 200, "likes": 10, "collects": 4},
    )
    data = note_review.review(account_id=account_id, window_hours=24)
    assert data["samples"] == 2
    assert data["groups"]["title"][0]["samples"] == 2
    assert data["groups"]["title"][0]["status"] == "观察中"
    assert "少于 10 篇" in " ".join(data["observations"])
    assert "因果" in data["disclaimer"]


def test_preflight_reuses_gate_without_creating_session(monkeypatch):
    job_id = _make_job()
    _add_asset(job_id)
    before = 0
    with connect() as conn:
        before = conn.execute("SELECT COUNT(*) AS n FROM publish_sessions").fetchone()["n"]

    monkeypatch.setattr(
        preflight.content_gate,
        "evaluate",
        lambda *args, **kwargs: {
            "gate_version": "test",
            "content_hash": "hash",
            "checks": [{"id": "copy", "label": "复制检查", "status": "pass", "detail": "ok"}],
            "can_publish": True,
            "blocking": [],
            "warnings": [],
            "copy_guard": {},
            "daily_usage": {},
        },
    )
    result = preflight.check_job(job_id)
    assert result["ready"] is True
    assert result["selected_count"] == 1
    assert result["cover_count"] == 1
    with connect() as conn:
        after = conn.execute("SELECT COUNT(*) AS n FROM publish_sessions").fetchone()["n"]
    assert after == before

    monkeypatch.setattr(
        preflight.asset_sets,
        "selected_assets",
        lambda job: [{"id": 99, "is_cover": 0}],
    )
    blocked = preflight.check_job(job_id)
    assert blocked["ready"] is False
    assert {item["id"] for item in blocked["blocking"]} >= {"cover_asset"}
