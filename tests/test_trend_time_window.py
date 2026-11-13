"""V2-1-05 热点窗口契约验收：业务窗口（24h/72h/7d）与快照分桶粒度分离。

对应《优化任务V2.0.md》4.2 P1-05、5.2「时间窗口约束」与阶段 1 任务 V2-1-05。

覆盖：
- 三个业务窗口的边界样本（窗口内 / 窗口外各一条）；
- 改变 snapshot_bucket_minutes 不改变业务窗口的筛选结果；
- 超窗旧数据即使已有历史 trend_scores 也不出现在最近热点候选；
- 候选详情包含全部时间字段；
- 无样本时返回空列表 + reason，不返回假分数、不补 0；
- 同一输入两次评分结果一致；
- 只传 window_minutes 的旧调用照旧工作。
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from app.db import connect
from app.services import collection, trends


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


def _cid(tag: str) -> str:
    """按用例标签生成唯一 content_id，避免与其它测试模块的数据串扰。"""
    return f"win-{tag}-{_now().strftime('%H%M%S%f')}"


def _run(content_id: str, bucket_minutes: int) -> str:
    created = collection.create_run(
        task_type="trend_discovery",
        target_kind="keyword",
        target_value=content_id,
        config={"fixture": True},
        window_minutes=bucket_minutes,
    )
    return created["run"]["id"]


def _save_snapshot(
    content_id: str,
    *,
    bucket_minutes: int,
    captured_at: datetime,
    published_at: datetime | None,
    likes: int = 120,
    topic: str = "窗口验收话题",
    author_id: str = "win-author",
) -> None:
    """直接写标准层快照：window_minutes 此处只表示分桶粒度。"""
    collection.save_note_snapshot(
        content_id=content_id,
        source="manual",
        run_id=_run(content_id, bucket_minutes),
        window_minutes=bucket_minutes,
        captured_at=captured_at.isoformat(),
        published_at=published_at.isoformat() if published_at else None,
        content_type="image",
        author_id=author_id,
        title=f"{topic} 的实操清单",
        topics=[topic],
        counts={"likes": likes, "saves": 20, "comments": 5, "shares": 2},
    )


def _score_row_count(content_id: str, window_minutes: int, label: str) -> int:
    with connect() as conn:
        row = conn.execute(
            """
            SELECT COUNT(*) AS total FROM trend_scores
            WHERE content_id = ? AND window_minutes = ? AND observation_window = ?
            """,
            (content_id, window_minutes, label),
        ).fetchone()
    return int(row["total"])


def _candidate_ids(report: dict) -> set[str]:
    return {item["content_id"] for item in report["items"]}


# --- 常量与换算 ------------------------------------------------------------


def test_observation_window_constants_and_label_conversion():
    assert trends.OBSERVATION_WINDOWS == {"24h": 1440, "72h": 4320, "7d": 10080}
    assert trends.window_minutes_to_label(1440) == "24h"
    assert trends.window_minutes_to_label(4320) == "72h"
    assert trends.window_minutes_to_label(10080) == "7d"
    # 未知分桶粒度显式标注，不猜测业务窗口
    assert trends.window_minutes_to_label(90) == "90min"
    assert trends.window_label_to_minutes("24h") == 1440
    assert trends.window_label_to_minutes("72h") == 4320
    assert trends.window_label_to_minutes("7d") == 10080
    with pytest.raises(ValueError):
        trends.window_label_to_minutes("30d")


# --- 三个业务窗口的边界样本 ------------------------------------------------


@pytest.mark.parametrize(
    ("label", "minutes"),
    [("24h", 1440), ("72h", 4320), ("7d", 10080)],
)
def test_business_window_boundaries(label: str, minutes: int):
    now = _now()
    inside_id = _cid(f"in-{label}")
    outside_id = _cid(f"out-{label}")
    # 窗口内只留 5 分钟余量，窗口外只超 5 分钟：测试真正的边界附近样本。
    _save_snapshot(
        inside_id,
        bucket_minutes=minutes,
        captured_at=now,
        published_at=now - timedelta(minutes=minutes - 5),
        likes=300,
    )
    _save_snapshot(
        outside_id,
        bucket_minutes=minutes,
        captured_at=now,
        published_at=now - timedelta(minutes=minutes + 5),
        likes=300,
    )
    # 旧调用：window_minutes 同时作为分桶粒度，两条历史行都应落库。
    scored = trends.compute_trend_scores(
        window_minutes=minutes, content_ids=[inside_id, outside_id]
    )
    assert scored["scored"] == 2
    assert scored["observation_window"] == label
    assert scored["snapshot_bucket_minutes"] == minutes
    # 窗口外的确有历史 trend_scores，保证下面不是「因为没有评分才不出现」。
    assert _score_row_count(outside_id, minutes, label) == 1

    report = trends.list_candidates(observation_window=label, limit=200)
    assert report["observation_window"] == label
    assert report["business_window_filtered"] is True
    assert report["window_start"] and report["window_end"]
    assert report["reason"] is None  # 有样本时不返回原因
    ids = _candidate_ids(report)
    assert inside_id in ids
    assert outside_id not in ids

    # 旧端点（只传 window_minutes）同样按业务窗口过滤，超窗历史行不再出现。
    legacy_items = trends.list_candidates(window_minutes=minutes, limit=200)
    assert isinstance(legacy_items, list)
    legacy_ids = {item["content_id"] for item in legacy_items}
    assert inside_id in legacy_ids
    assert outside_id not in legacy_ids

    item = next(row for row in report["items"] if row["content_id"] == inside_id)
    for field in (
        "published_at",
        "latest_snapshot_at",
        "computed_at",
        "observation_window",
        "snapshot_bucket_minutes",
    ):
        assert item[field] is not None, field
    assert item["observation_window"] == label
    assert item["snapshot_bucket_minutes"] == minutes


# --- 分桶粒度不改变业务窗口筛选结果 ----------------------------------------


def test_bucket_minutes_does_not_change_business_window_membership():
    now = _now()
    bucket_60_id = _cid("bucket-60")
    bucket_1440_id = _cid("bucket-1440")
    old_id = _cid("bucket-old")
    _save_snapshot(
        bucket_60_id,
        bucket_minutes=60,
        captured_at=now,
        published_at=now - timedelta(hours=1),
        likes=500,
    )
    _save_snapshot(
        bucket_1440_id,
        bucket_minutes=1440,
        captured_at=now,
        published_at=now - timedelta(hours=1),
        likes=500,
    )
    # 窗口外的历史行用旧调用写入：它有评分，但业务时间在 24h 之外。
    _save_snapshot(
        old_id,
        bucket_minutes=1440,
        captured_at=now,
        published_at=now - timedelta(days=30),
        likes=500,
    )
    computed_60 = trends.compute_trend_scores(
        observation_window="24h",
        snapshot_bucket_minutes=60,
        content_ids=[bucket_60_id],
    )
    computed_1440 = trends.compute_trend_scores(
        observation_window="24h",
        snapshot_bucket_minutes=1440,
        content_ids=[bucket_1440_id],
    )
    assert computed_60["snapshot_bucket_minutes"] == 60
    assert computed_1440["snapshot_bucket_minutes"] == 1440
    assert computed_60["observation_window"] == computed_1440["observation_window"] == "24h"
    trends.compute_trend_scores(window_minutes=1440, content_ids=[old_id])

    # 一次查询同时覆盖两种分桶：业务窗口筛选结果与分桶无关。
    report = trends.list_candidates(observation_window="24h", limit=200)
    by_id = {item["content_id"]: item for item in report["items"]}
    assert bucket_60_id in by_id
    assert bucket_1440_id in by_id
    assert by_id[bucket_60_id]["snapshot_bucket_minutes"] == 60
    assert by_id[bucket_1440_id]["snapshot_bucket_minutes"] == 1440
    assert old_id not in by_id


# --- 超窗历史数据不得进入最近热点 ------------------------------------------


def test_out_of_window_history_never_appears_as_recent_hotspot():
    now = _now()
    old_id = _cid("history-30d")
    _save_snapshot(
        old_id,
        bucket_minutes=4320,
        captured_at=now - timedelta(days=30),
        published_at=now - timedelta(days=30),
        likes=900,
    )
    # 30 天前的内容确实有历史评分（旧语义允许写入）。
    scored = trends.compute_trend_scores(window_minutes=4320, content_ids=[old_id])
    assert scored["scored"] == 1

    report = trends.list_candidates(observation_window="72h", limit=200)
    assert old_id not in _candidate_ids(report)

    # 旧端点默认路径（GET /api/trends 走 window_minutes）同样不得带出旧数据。
    legacy_items = trends.list_candidates(window_minutes=4320, limit=200)
    assert old_id not in {item["content_id"] for item in legacy_items}

    detail = trends.get_candidate_detail(
        old_id, observation_window="72h", snapshot_bucket_minutes=4320
    )
    assert detail["in_observation_window"] is False
    assert detail["score"] is None  # 不作为当前候选分数
    assert detail["latest_score"] is not None  # 历史评分仍可追溯
    assert detail["window_reason"]


def test_missing_published_at_falls_back_to_latest_snapshot_time():
    now = _now()
    fresh_id = _cid("nopub-fresh")
    stale_id = _cid("nopub-stale")
    _save_snapshot(
        fresh_id,
        bucket_minutes=1440,
        captured_at=now - timedelta(hours=2),
        published_at=None,
    )
    _save_snapshot(
        stale_id,
        bucket_minutes=1440,
        captured_at=now - timedelta(hours=30),
        published_at=None,
    )
    trends.compute_trend_scores(
        window_minutes=1440, content_ids=[fresh_id, stale_id]
    )
    report = trends.list_candidates(observation_window="24h", limit=200)
    ids = _candidate_ids(report)
    assert fresh_id in ids
    assert stale_id not in ids


# --- 候选详情的时间字段 ----------------------------------------------------


def test_candidate_detail_exposes_all_time_fields():
    now = _now()
    content_id = _cid("detail")
    _save_snapshot(
        content_id,
        bucket_minutes=1440,
        captured_at=now,
        published_at=now - timedelta(hours=2),
        likes=320,
    )
    trends.compute_trend_scores(window_minutes=1440, content_ids=[content_id])

    detail = trends.get_candidate_detail(
        content_id, observation_window="24h", snapshot_bucket_minutes=1440
    )
    assert detail["observation_window"] == "24h"
    assert detail["snapshot_bucket_minutes"] == 1440
    assert detail["in_observation_window"] is True
    for field in ("published_at", "latest_snapshot_at", "computed_at"):
        assert detail[field] is not None, field
    assert detail["score"] is not None
    for field in (
        "published_at",
        "latest_snapshot_at",
        "computed_at",
        "observation_window",
        "snapshot_bucket_minutes",
    ):
        assert detail["score"][field] is not None, field
    assert detail["snapshots"][0]["captured_at"]
    assert detail["snapshots"][0]["published_at"]

    # 旧调用只给 window_minutes 时也照旧可用（该内容在 24h 内，分数可见）。
    legacy = trends.get_candidate_detail(content_id)
    assert legacy["window_minutes"] == 1440
    assert legacy["score"] is not None


# --- 无样本：空结果 + 原因，不返回假分数 -----------------------------------


def test_no_sample_returns_empty_with_reason():
    now = _now()
    future_start = now + timedelta(days=1)
    future_end = now + timedelta(days=2)

    report = trends.list_candidates(
        observation_window="24h",
        from_ts=future_start.isoformat(),
        to_ts=future_end.isoformat(),
        limit=200,
    )
    assert report["items"] == []
    assert report["observation_window"] == "24h"
    assert isinstance(report["reason"], str) and "没有可用快照" in report["reason"]
    assert report["denominator_note"]

    summary = trends.daily_summary(
        observation_window="24h",
        from_ts=future_start.isoformat(),
        to_ts=future_end.isoformat(),
    )
    assert summary["total_candidates"] == 0
    assert summary["tier_counts"] == {}
    assert summary["sample_status"] == "no_samples"
    assert isinstance(summary["reason"], str) and "没有可用快照" in summary["reason"]
    assert summary["denominator_note"]
    # 没有样本时不得补出 0 分候选或假的人工待确认项
    assert summary["waiting_for_second_snapshot"] == 0
    assert summary["missing_music_field"] == 0
    assert summary["needs_human_review"] == 0

    computed = trends.compute_trend_scores(
        observation_window="24h", content_ids=["win-does-not-exist"]
    )
    assert computed["scored"] == 0
    assert computed["items"] == []
    assert isinstance(computed["reason"], str) and computed["reason"]


# --- 显式业务窗口时窗口外内容不参与评分 ------------------------------------


def test_compute_with_explicit_window_skips_out_of_window_contents():
    now = _now()
    fresh_id = _cid("compute-fresh")
    stale_id = _cid("compute-stale")
    _save_snapshot(
        fresh_id,
        bucket_minutes=1440,
        captured_at=now,
        published_at=now - timedelta(hours=3),
    )
    _save_snapshot(
        stale_id,
        bucket_minutes=1440,
        captured_at=now,
        published_at=now - timedelta(days=10),
    )
    result = trends.compute_trend_scores(
        observation_window="24h",
        snapshot_bucket_minutes=1440,
        content_ids=[fresh_id, stale_id],
    )
    assert result["scored"] == 1
    assert [item["content_id"] for item in result["items"]] == [fresh_id]
    skipped_ids = {item["content_id"] for item in result["skipped"]}
    assert stale_id in skipped_ids
    assert result["business_window_filtered"] is True


# --- 可复现：同一输入两次评分结果一致 --------------------------------------


def test_scoring_is_reproducible_for_same_input(monkeypatch: pytest.MonkeyPatch):
    now = _now()
    content_id = _cid("repro")
    _save_snapshot(
        content_id,
        bucket_minutes=1440,
        captured_at=now - timedelta(days=1),
        published_at=now - timedelta(hours=6),
        likes=200,
    )
    _save_snapshot(
        content_id,
        bucket_minutes=1440,
        captured_at=now,
        published_at=now - timedelta(hours=6),
        likes=900,
    )
    # 固定时钟，排除「两次运行相隔几毫秒」带来的时间动量漂移。
    fixed_now = now
    monkeypatch.setattr(trends, "_now", lambda: fixed_now)

    first = trends.compute_trend_scores(
        observation_window="24h",
        snapshot_bucket_minutes=1440,
        keywords=["窗口验收"],
        content_ids=[content_id],
    )
    second = trends.compute_trend_scores(
        observation_window="24h",
        snapshot_bucket_minutes=1440,
        keywords=["窗口验收"],
        content_ids=[content_id],
    )
    assert first["scored"] == second["scored"] == 1
    left = first["items"][0]
    right = second["items"][0]
    # 分数与分层完全一致
    for field in (
        "final_priority",
        "heat_score",
        "value_score",
        "confidence_factor",
        "tier",
    ):
        assert left[field] == right[field], field
    # 解释中的稳定部分完全一致
    for key in (
        "algorithm_version",
        "weights",
        "thresholds",
        "components",
        "confidence",
        "tier_reasons",
        "rate_policy",
    ):
        assert left["explanation"][key] == right["explanation"][key], key


# --- 旧调用兼容 ------------------------------------------------------------


def test_legacy_window_minutes_path_still_works():
    now = _now()
    content_id = _cid("legacy-60")
    _save_snapshot(
        content_id,
        bucket_minutes=60,
        captured_at=now,
        published_at=now - timedelta(minutes=10),
        likes=150,
        topic="旧调用话题",
    )
    computed = trends.compute_trend_scores(window_minutes=60, content_ids=[content_id])
    assert computed["scored"] == 1
    assert computed["window_minutes"] == 60
    assert computed["observation_window"] == "60min"
    assert computed["business_window_filtered"] is False

    items = trends.list_candidates(window_minutes=60, limit=200)
    assert isinstance(items, list)  # 旧契约：返回值仍是列表
    assert content_id in {item["content_id"] for item in items}

    detail = trends.get_candidate_detail(content_id, window_minutes=60)
    assert detail["window_minutes"] == 60
    assert detail["score"] is not None

    summary = trends.daily_summary(window_minutes=60)
    assert summary["window_minutes"] == 60
    assert summary["total_candidates"] >= 1


# --- 采集入口：正文指纹落库（配合 V2-1-04 复制检测）-------------------------


def _raw_note(
    content_id: str,
    *,
    body: str | None = "正文内容",
    published_at: datetime | None = None,
) -> dict:
    payload: dict = {
        "content_id": content_id,
        "title": "窗口验收正文",
        "author": {"id": "win-body-author", "name": "作者"},
        "type": "image",
        "tag_list": [{"name": "窗口验收话题"}],
        "published_at": (published_at or (_now() - timedelta(hours=1))).isoformat(),
        "likes": 30,
        "saves": 5,
        "comments": 1,
        "shares": 0,
    }
    if body is not None:
        payload["body"] = body
    return payload


def test_ingest_notes_persists_body_fingerprint_for_copy_guard():
    """ingest_notes 必须把正文交给快照层；缺失时落 NULL 而不是空串。"""
    with_body_id = _cid("body-present")
    without_body_id = _cid("body-missing")
    run_id = _run(with_body_id, 1440)
    result = trends.ingest_notes(
        run_id,
        [
            _raw_note(with_body_id, body="这是正文内容，用于复制检测指纹。"),
            _raw_note(without_body_id, body=None),
        ],
        source="manual",
    )
    assert result["raw_saved"] == 2

    present = collection.list_snapshots(with_body_id)[0]
    assert present["body_sha256"]  # 正文指纹非空，复制检测可真实读取正文
    assert present["body_excerpt"]
    assert present["title_sha256"]
    assert present["field_status"]["body"] == "present"

    missing = collection.list_snapshots(without_body_id)[0]
    assert missing["body_sha256"] is None  # 缺失时是 NULL，不是空串
    assert missing["body_excerpt"] is None
    assert missing["field_status"]["body"] == "missing"
