"""阶段 2 验收测试：热点趋势、分层、解释与素材闸门。

对应《新媒体Agent后续推进任务文档.md》2.4。当前没有可用账号，真实采集由
离线 fixture 替代；`run_task` 的注入式 fetcher 与真实适配器共用同一条代码路径。
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import collection, normalize, trends


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


def _note(
    content_id: str,
    *,
    author_id: str,
    topic: str,
    likes: int,
    saves: int = 0,
    comments: int = 0,
    shares: int = 0,
    content_type: str = "image",
    published_at: datetime | None = None,
    music: bool = False,
    title: str | None = None,
) -> dict:
    payload = {
        "content_id": content_id,
        "title": title or f"{topic} 的实操清单",
        "body": "正文内容",
        "author": {"id": author_id, "name": f"作者{author_id}"},
        "type": content_type,
        "tag_list": [{"name": topic}],
        "published_at": (published_at or (_now() - timedelta(hours=12))).isoformat(),
        "likes": likes,
        "saves": saves,
        "comments": comments,
        "shares": shares,
    }
    if music:
        payload["music"] = {"id": "m-1", "name": "背景音乐 A"}
    return payload


def _new_run(tag: str) -> str:
    created = collection.create_run(
        task_type="trend_discovery",
        target_kind="keyword",
        target_value=tag,
        config={"keywords": [tag], "fixture": True},
    )
    return created["run"]["id"]


# --- 2.4.1 完整任务 + 状态/配置快照/采集时间/失败记录 -----------------------


def test_run_task_saves_status_config_and_cycle_records():
    tag = "fixture-task-1"
    created = trends.create_task(
        {"keywords": [tag], "content_types": ["image", "video"], "limit": 5}
    )
    run_id = created["run"]["id"]
    assert created["run"]["config"]["config_version"] == trends.CONFIG_VERSION
    assert created["run"]["requested_limit"] == 5

    notes = [
        _note(f"{tag}-n1", author_id="a1", topic="露营装备", likes=100),
        _note(f"{tag}-n2", author_id="a2", topic="露营装备", likes=80),
    ]
    result = trends.run_task(run_id, fetcher=lambda keywords, limit: notes)
    assert result["status"] == collection.RUN_COMPLETED
    assert result["collected"] == 2

    run = collection.get_run(run_id)
    assert run["status"] == collection.RUN_COMPLETED
    assert run["finished_at"]
    assert run["config"]["keywords"] == [tag]
    assert run["collected_count"] == 2

    # 本轮任务没有失败记录（按 run_id 判断，不受其他用例影响）
    assert collection.resume_plan(run_id)["reason"] == "没有未解决的失败记录"


def test_run_task_stops_on_fetch_failure_without_fake_data():
    tag = "fixture-task-fail"
    run_id = trends.create_task({"keywords": [tag]})["run"]["id"]
    snapshots_before = collection.count_rows("note_snapshots")

    def boom(keywords, limit):
        raise RuntimeError("小红书登录状态已失效，请更新 Cookie 后重试")

    with pytest.raises(RuntimeError):
        trends.run_task(run_id, fetcher=boom)

    plan = collection.resume_plan(run_id)
    assert plan["status"] == collection.RUN_PAUSED_LOGIN
    assert plan["resume_stage"] is None  # 登录失效不自动重试
    # 采集失败后没有写入任何快照，绝不用手工数据伪装真实采集
    assert collection.count_rows("note_snapshots") == snapshots_before
    assert collection.get_run(run_id)["collected_count"] == 0
    failures = collection.resume_plan(run_id)
    assert failures["reason"] == "login_expired"


# --- 2.4.2 图文 / 视频 / 标签 / 音乐线索可区分 ------------------------------


def test_content_types_and_music_are_distinguishable():
    tag = "fixture-types"
    run_id = _new_run(tag)
    notes = [
        _note(f"{tag}-img", author_id="a1", topic="早秋穿搭", likes=10, content_type="image"),
        _note(
            f"{tag}-vid",
            author_id="a2",
            topic="早秋穿搭",
            likes=20,
            content_type="video",
            music=True,
        ),
    ]
    result = trends.ingest_notes(
        run_id,
        notes,
        source="manual",
        content_types=["video"],
    )
    assert result["raw_saved"] == 1
    assert result["content_ids"] == [f"{tag}-vid"]
    assert any("content_type_filtered" in item["reason"] for item in result["rejected"])

    video = collection.list_snapshots(f"{tag}-vid")[0]
    assert video["content_type"] == "video"
    assert video["topics"] == ["早秋穿搭"]
    assert video["music"]["music_name"] == "背景音乐 A"

    # 未提供音乐时必须是 None，不允许用标题猜测
    image_note = _note(f"{tag}-img2", author_id="a3", topic="早秋穿搭", likes=5)
    standard = normalize.standardize_note(image_note, source="manual")
    assert standard["music"] is None


def test_count_text_parsing_rules():
    assert normalize.parse_count_text("1.2万") == 12000
    assert normalize.parse_count_text("3.4亿") == 340000000
    assert normalize.parse_count_text("1,234") == 1234
    assert normalize.parse_count_text("5k") == 5000
    assert normalize.parse_count_text("10w+") == 100000
    assert normalize.parse_count_text("很多") is None
    assert normalize.parse_count_text(None) is None


# --- 2.4.3 / 2.4.4 四项分数齐全且解释可见 --------------------------------


def test_every_candidate_has_scores_and_explanation():
    tag = "fixture-scores"
    run_id = _new_run(tag)
    now = _now()
    notes = [_note(f"{tag}-n1", author_id="a1", topic="露营装备", likes=100)]
    trends.ingest_notes(run_id, notes, source="manual", captured_at=now.isoformat())
    trends.compute_trend_scores(
        window_minutes=trends.SNAPSHOT_BUCKET_MINUTES,
        keywords=[tag],
        content_ids=[f"{tag}-n1"],
    )
    detail = trends.get_candidate_detail(f"{tag}-n1")
    score = detail["score"]
    for field in ("heat_score", "value_score", "confidence_factor", "final_priority"):
        assert score[field] is not None, field
    explanation = score["explanation"]
    assert explanation["algorithm_version"] == trends.ALGORITHM_VERSION
    assert explanation["weights"]["heat"] == trends.HEAT_WEIGHTS
    assert explanation["thresholds"] == trends.TIER_THRESHOLDS
    components = explanation["components"]
    assert set(components) == {
        "time_momentum",
        "new_interaction",
        "topic_diffusion",
        "account_relevance",
        "interaction_depth",
        "content_gap",
    }
    # 单次快照必须留下缺失原因
    assert components["new_interaction"]["value"] is None
    assert components["new_interaction"]["missing_reason"]
    assert explanation["tier_reasons"]
    # 派生特征落库且带版本
    assert any(
        item["feature_version"] == trends.ALGORITHM_VERSION for item in detail["features"]
    )


# --- 2.4.5 单篇高点赞 + 缺第二次快照 ≠ 真热点候选 --------------------------


def test_single_high_like_note_is_not_hot_candidate():
    tag = "fixture-single"
    run_id = _new_run(tag)
    note = _note(
        f"{tag}-viral",
        author_id="a9",
        topic="爆款话题",
        likes=98000,
        saves=30000,
        comments=8000,
        shares=5000,
    )
    trends.ingest_notes(run_id, [note], source="manual")
    trends.compute_trend_scores(
        window_minutes=trends.SNAPSHOT_BUCKET_MINUTES,
        keywords=[tag],
        content_ids=[f"{tag}-viral"],
    )
    item = trends.list_candidates(window_minutes=trends.SNAPSHOT_BUCKET_MINUTES, limit=200)
    row = next(r for r in item if r["content_id"] == f"{tag}-viral")
    assert row["tier"] != trends.TIER_HOT_CANDIDATE
    assert "只有一次快照" in " ".join(row["explanation"]["tier_reasons"])


# --- 2.4.6 有扩散主题才可能进入真热点候选 ---------------------------------


def test_hot_candidate_requires_diffusion_and_second_snapshot():
    tag = "fixture-hot"
    run_id = _new_run(tag)
    now = _now()
    previous = now - timedelta(days=1)
    topic = "冬季羽绒服"
    authors = ["a1", "a2", "a3", "a4"]
    notes_prev = [
        _note(f"{tag}-{idx}", author_id=author, topic=topic, likes=1000)
        for idx, author in enumerate(authors)
    ]
    trends.ingest_notes(run_id, notes_prev, source="manual", captured_at=previous.isoformat())
    notes_now = [
        _note(f"{tag}-{idx}", author_id=author, topic=topic, likes=2500)
        for idx, author in enumerate(authors)
    ]
    trends.ingest_notes(run_id, notes_now, source="manual", captured_at=now.isoformat())
    trends.compute_trend_scores(
        window_minutes=trends.SNAPSHOT_BUCKET_MINUTES,
        keywords=[tag],
        content_ids=[f"{tag}-0"],
    )
    item = trends.list_candidates(window_minutes=trends.SNAPSHOT_BUCKET_MINUTES, limit=200)
    row = next(r for r in item if r["content_id"] == f"{tag}-0")
    assert row["explanation"]["components"]["topic_diffusion"]["evidence"][
        "distinct_authors"
    ] == 4
    assert row["tier"] == trends.TIER_HOT_CANDIDATE, row["explanation"]["tier_reasons"]
    assert row["final_priority"] > 0
    # 单作者场景不允许进入真热点候选
    single_tag = "fixture-hot-solo"
    run2 = _new_run(single_tag)
    trends.ingest_notes(
        run2,
        [_note(f"{single_tag}-0", author_id="solo", topic="冷门话题", likes=1000)],
        source="manual",
        captured_at=previous.isoformat(),
    )
    trends.ingest_notes(
        run2,
        [_note(f"{single_tag}-0", author_id="solo", topic="冷门话题", likes=2500)],
        source="manual",
        captured_at=now.isoformat(),
    )
    trends.compute_trend_scores(
        window_minutes=trends.SNAPSHOT_BUCKET_MINUTES,
        keywords=[single_tag],
        content_ids=[f"{single_tag}-0"],
    )
    rows = trends.list_candidates(window_minutes=trends.SNAPSHOT_BUCKET_MINUTES, limit=200)
    solo = next(r for r in rows if r["content_id"] == f"{single_tag}-0")
    assert solo["tier"] != trends.TIER_HOT_CANDIDATE


# --- 2.4.7 没有曝光分母不输出互动率 --------------------------------------


def test_no_impression_denominator_means_no_rate():
    tag = "fixture-rate"
    run_id = _new_run(tag)
    trends.ingest_notes(
        run_id,
        [_note(f"{tag}-n1", author_id="a1", topic="露营装备", likes=100, saves=20)],
        source="manual",
    )
    trends.compute_trend_scores(
        window_minutes=trends.SNAPSHOT_BUCKET_MINUTES,
        keywords=[tag],
        content_ids=[f"{tag}-n1"],
    )
    detail = trends.get_candidate_detail(f"{tag}-n1")
    assert detail["rates"]["like_rate"]["value"] is None
    assert detail["rates"]["like_rate"]["reason"] == "missing_denominator"
    assert detail["score"]["explanation"]["rate_policy"]


# --- 2.4.8 版权状态不明不进模板库 ----------------------------------------


def test_rights_gate_blocks_template_library():
    tag = "fixture-rights"
    run_id = _new_run(tag)
    note = _note(f"{tag}-n1", author_id="a1", topic="露营装备", likes=100)
    trends.ingest_notes(run_id, [note], source="manual")
    snapshot = collection.list_snapshots(f"{tag}-n1")[0]
    rights = snapshot["rights"]
    assert rights["trend_reference_only"] is True
    assert rights["download_allowed"] is False
    assert rights["requires_recreation"] is True
    assert rights["commercial_use_confirmed"] is False
    assert "商用授权未确认" in rights["risk_flags"]
    assert normalize.can_enter_template_library(rights) is False

    confirmed = normalize.build_rights_record(
        source="manual",
        source_url="",
        collected_at=snapshot["captured_at"],
        content_type="image",
        is_original_material=True,
        commercial_use_confirmed=True,
    )
    assert normalize.can_enter_template_library(confirmed) is True


# --- 2.4.9 人工决策四种动作 ----------------------------------------------


def test_human_can_mark_four_decisions():
    tag = "fixture-decide"
    run_id = _new_run(tag)
    trends.ingest_notes(
        run_id,
        [_note(f"{tag}-n1", author_id="a1", topic="露营装备", likes=100)],
        source="manual",
    )
    for decision in ("observe_only", "to_topic", "to_template_research", "ignore"):
        result = trends.record_decision(f"{tag}-n1", decision, note="人工确认")
        assert result["decision"] == decision
        detail = trends.get_candidate_detail(f"{tag}-n1")
        assert detail["decision"]["decision"] == decision
        assert detail["decision"]["label"] == trends.DECISION_LABELS[decision]

    with pytest.raises(ValueError):
        trends.record_decision(f"{tag}-n1", "auto_publish")


def test_decision_requires_existing_snapshot():
    with pytest.raises(ValueError):
        trends.record_decision("does-not-exist", "observe_only")


# --- 2.4.10 连续 7 个任务周期 --------------------------------------------


def test_seven_offline_task_cycles_are_traceable():
    tag = "fixture-7cycles"
    topic = "通勤穿搭"
    authors = ["a1", "b2", "c3", "d4"]
    now = _now()
    for cycle in range(7):
        captured = (now - timedelta(days=6 - cycle)).isoformat()
        run_id = _new_run(f"{tag}-{cycle}")
        notes = [
            _note(
                f"{tag}-{idx}",
                author_id=author,
                topic=topic,
                likes=500 + cycle * 300,
                published_at=now - timedelta(days=8),
            )
            for idx, author in enumerate(authors)
        ]
        result = trends.ingest_notes(
            run_id, notes, source="manual", captured_at=captured
        )
        assert result["raw_saved"] == 4
        run = collection.get_run(run_id)
        assert run["status"] == collection.RUN_COMPLETED
        assert run["config"]["fixture"] is True

    snapshots = collection.list_snapshots(
        f"{tag}-0", window_minutes=trends.SNAPSHOT_BUCKET_MINUTES, limit=50
    )
    assert len(snapshots) == 7
    buckets = [item["bucket_start"] for item in snapshots]
    assert len(set(buckets)) == 7

    scored = trends.compute_trend_scores(
        window_minutes=trends.SNAPSHOT_BUCKET_MINUTES,
        keywords=[tag],
        content_ids=[f"{tag}-0"],
    )
    assert scored["scored"] == 1
    detail = trends.get_candidate_detail(f"{tag}-0")
    assert len(detail["snapshots"]) == 7
    # 7 个周期后确实能算出增量，且来自相邻快照
    assert detail["increments"]["likes"]["value"] is not None


# --- 2.4.11 每轮任务都有配置快照与运行记录 -------------------------------


def test_each_run_keeps_config_snapshot():
    tag = "fixture-config"
    first = trends.create_task({"keywords": [tag], "time_window": "72h", "limit": 7})
    run = first["run"]
    assert run["config"]["time_window"] == "72h"
    assert run["config"]["time_window_minutes"] == 4320
    assert run["config"]["limit"] == 7
    assert run["config"]["manual_review_required"] is True
    assert run["config"]["snapshot_bucket_minutes"] == 1440
    assert run["started_at"]
    assert run["idempotency_key"]

    again = trends.create_task({"keywords": [tag], "time_window": "72h", "limit": 7})
    assert again["created"] is False
    assert again["run"]["id"] == run["id"]


# --- 配置校验 ------------------------------------------------------------


def test_task_config_rejects_unsafe_values():
    with pytest.raises(trends.TrendConfigError):
        trends.build_task_config({"keywords": []})
    with pytest.raises(trends.TrendConfigError):
        trends.build_task_config({"keywords": [f"kw{idx}" for idx in range(11)]})
    with pytest.raises(trends.TrendConfigError):
        trends.build_task_config({"keywords": ["a"], "limit": 21})
    with pytest.raises(trends.TrendConfigError):
        trends.build_task_config({"keywords": ["a"], "limit": 0})
    with pytest.raises(trends.TrendConfigError):
        trends.build_task_config({"keywords": ["a"], "time_window": "30d"})
    with pytest.raises(trends.TrendConfigError):
        trends.build_task_config({"keywords": ["a"], "content_types": ["audio"]})
    assert trends.build_task_config({"keywords": ["a"]})["limit"] == 20


# --- HTTP 接口 -----------------------------------------------------------


def test_trend_http_endpoints():
    tag = "fixture-http"
    with TestClient(app) as client:
        created = client.post(
            "/api/trends/tasks", json={"keywords": [tag], "limit": 3}
        )
        assert created.status_code == 200, created.text
        run_id = created.json()["run"]["id"]

        ingested = client.post(
            f"/api/trends/tasks/{run_id}/ingest",
            json={
                "notes": [
                    _note(f"{tag}-n1", author_id="a1", topic="露营装备", likes=120),
                ]
            },
        )
        assert ingested.status_code == 200, ingested.text
        assert ingested.json()["raw_saved"] == 1

        scored = client.post("/api/trends/score", json={"keywords": [tag]})
        assert scored.status_code == 200
        assert scored.json()["scored"] >= 1

        listed = client.get("/api/trends?limit=200")
        assert listed.status_code == 200
        assert any(item["content_id"] == f"{tag}-n1" for item in listed.json())

        detail = client.get(f"/api/trends/{tag}-n1")
        assert detail.status_code == 200
        assert detail.json()["score"]["tier"]

        decision = client.post(
            f"/api/trends/{tag}-n1/decision", json={"decision": "to_topic"}
        )
        assert decision.status_code == 200
        assert decision.json()["decision"] == "to_topic"

        summary = client.get("/api/trends/summary")
        assert summary.status_code == 200
        assert summary.json()["total_candidates"] >= 1
        assert summary.json()["limitations"]

        bad = client.post("/api/trends/tasks", json={"keywords": [], "limit": 3})
        assert bad.status_code == 422
        missing = client.get("/api/trends/no-such-content")
        assert missing.status_code == 404
