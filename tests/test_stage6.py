"""阶段 6 验收测试：灰度运营、反馈闭环与持续优化。

对应《新媒体Agent后续推进任务文档.md》6.1—6.4 与 §十四 最终判断。
当前没有可用账号，所有运营指标都基于本地产出的记录（fixture / 模拟页面），
缺数据时必须返回 null 或「样本不足」，不允许用 0 或「通过」蒙混。
"""
from __future__ import annotations

import uuid

import pytest
from fastapi.testclient import TestClient

from app.db import connect, utc_now
from app.main import app
from app.services import agent, ops, publishing, trends


# --- 记录构造工具 -------------------------------------------------------


def _topic(title: str = "测试选题", *, source: str = "manual") -> int:
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO topic_cards
            (title, audience, user_problem, angle, content_function, score,
             evidence_ids, evidence_mode, knowledge_refs, status, created_at,
             source, source_ref, created_by)
            VALUES (?, '测试人群', '测试问题', '测试角度', '教程', 80.0, '[]',
                    'self_experience_required', '[]', 'candidate', ?, ?, '', 'tester')
            """,
            (f"选题-{title}", utc_now(), source),
        )
        return cursor.lastrowid


def _job(title: str = "测试内容") -> int:
    topic_id = _topic(title)
    job = agent.create_job(topic_id)
    agent.update_job(
        job["id"],
        {
            "selected_title": title,
            "body": "阶段 6 测试正文，用于验证运营指标口径，不涉及任何真实发布。",
            "status": "approved",
        },
    )
    return job["id"]


def _session(
    *,
    status: str = "published",
    content_hash: str = "",
    experiment_id: int | None = None,
    created_at: str | None = None,
    resolved_at: str | None = None,
) -> str:
    session_id = uuid.uuid4().hex
    job_id = _job()
    stamp = created_at or utc_now()
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO publish_sessions
            (id, content_job_id, status, image_paths, message, platform_url,
             created_at, updated_at, content_hash, experiment_id, resolved_at)
            VALUES (?, ?, ?, '[]', '', '', ?, ?, ?, ?, ?)
            """,
            (
                session_id,
                job_id,
                status,
                stamp,
                stamp,
                content_hash or uuid.uuid4().hex,
                experiment_id,
                resolved_at,
            ),
        )
    return session_id


def _run(status: str = "completed", *, started_at: str | None = None) -> int:
    stamp = started_at or utc_now()
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO collection_runs
            (idempotency_key, task_type, target_kind, target_value, status,
             config_json, requested_limit, collected_count, new_count,
             updated_count, current_stage, started_at, updated_at)
            VALUES (?, 'trend', 'keyword', '测试关键词', ?, '{}', 10, 3, 1, 0, '', ?, ?)
            """,
            (uuid.uuid4().hex, status, stamp, stamp),
        )
        return cursor.lastrowid


def _experiment(posts_per_day: int, name: str) -> int:
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO publish_experiments
            (name, posts_per_day, min_interval_minutes, status, reason,
             activated_by, effective_at, created_at)
            VALUES (?, ?, 360, 'active', '阶段 6 测试档位', 'tester', ?, ?)
            """,
            (name, posts_per_day, utc_now(), utc_now()),
        )
        return cursor.lastrowid


# --- 6.2 每日检查点 -----------------------------------------------------


def test_checkpoints_match_task_book_schedule():
    items = ops.checkpoints()
    keys = [item["key"] for item in items]
    assert keys == [
        "service",
        "collect",
        "review_candidates",
        "confirm_topic",
        "pre_publish",
        "post_publish",
        "recover",
        "report",
    ]
    times = [item["time"] for item in items]
    assert times == ["08:00", "08:30", "09:30", "10:00", "发布前", "发布后", "晚间", "次日"]
    assert all(item["owner"] for item in items), "每个检查点必须有负责人"


def test_checkpoint_status_follows_real_state():
    before = {item["key"]: item for item in ops.checkpoints()}
    if before["collect"]["status"] == "pending":
        _run("completed")
        after = {item["key"]: item for item in ops.checkpoints()}
        assert after["collect"]["status"] == "ok"
        assert after["collect"]["runs"] >= 1
    else:
        assert before["collect"]["runs"] >= 1


def test_unknown_publish_result_requires_manual_step():
    _session(status="result_unknown")
    items = {item["key"]: item for item in ops.checkpoints()}
    assert items["post_publish"]["status"] == "attention"
    assert "人工核对" in items["post_publish"]["action"]
    assert items["post_publish"]["unknown"] >= 1


def test_service_checkpoint_never_exposes_credentials():
    item = next(entry for entry in ops.checkpoints() if entry["key"] == "service")
    sanitized = item["sanitized"]
    assert isinstance(sanitized, dict)
    forbidden = {"cookie", "xhs_cookies", "XHS_COOKIES", "web_session", "token"}
    assert not (forbidden & set(sanitized))
    assert "web_session" not in str(sanitized)


# --- 日报 -------------------------------------------------------------


def test_daily_report_separates_counts_from_rates():
    report = ops.daily_report(day="2000-01-01")
    assert report["report_date"] == "2000-01-01"
    assert report["collection"]["runs"] == 0
    assert report["collection"]["success_rate"] is None, "无分母时必须是 null，不能是 0"
    assert report["publish"]["success_rate"] is None
    assert report["publish"]["duplicate_publish_count"] == 0
    assert report["denominator_note"]


def test_daily_report_includes_target_accounts(monkeypatch):
    monkeypatch.setattr(ops.creator_insights, "cached_insights", lambda: None)
    monkeypatch.setattr(
        ops.accounts,
        "list_watch_targets",
        lambda status=None: [
            {
                "display_name": "修图阿May",
                "platform_user_id": "dddddddddddddddddddddddd",
                "industry": "修图AIGC",
                "purpose": "对标结构",
            }
        ],
    )
    report = ops.daily_report(day="2000-01-01")
    assert report["creator"]["target_accounts"] == [
        {
            "name": "修图阿May",
            "platform_user_id": "dddddddddddddddddddddddd",
            "industry": "修图AIGC",
            "purpose": "对标结构",
        }
    ]


def test_daily_report_counts_duplicate_publish():
    shared = uuid.uuid4().hex
    _session(status="published", content_hash=shared)
    _session(status="published", content_hash=shared)
    report = ops.daily_report()
    assert report["publish"]["duplicate_publish_count"] >= 1


def test_daily_report_persist_is_idempotent():
    first = ops.daily_report(day="2001-02-03", persist=True)
    second = ops.daily_report(day="2001-02-03", persist=True)
    assert first["stored"]["id"] == second["stored"]["id"]
    with connect() as conn:
        count = conn.execute(
            "SELECT COUNT(*) AS n FROM ops_reports WHERE report_date = '2001-02-03'"
        ).fetchone()["n"]
    assert count == 1


# --- 6.3 周复盘 --------------------------------------------------------


def test_weekly_review_covers_every_required_metric():
    review = ops.weekly_review(days=7)
    for metric in ops.WEEKLY_METRICS:
        assert metric in review, f"周复盘缺少指标 {metric}"
    assert review["metric_order"] == list(ops.WEEKLY_METRICS)
    assert review["limits"], "复盘必须声明局限"


def test_weekly_review_keeps_missing_denominators_null():
    review = ops.weekly_review(days=1)
    if review["collect_runs"] == 0:
        assert review["collect_success_rate"] is None
    if review["account_snapshots"] == 0:
        assert review["account_snapshot_completeness"] is None


def test_frequency_comparison_reports_denominator_per_tier():
    once = _experiment(1, "阶段6-1次日")
    twice = _experiment(2, "阶段6-2次日")
    _session(experiment_id=once)
    _session(experiment_id=once)
    _session(experiment_id=twice, status="result_unknown")
    comparison = ops.frequency_comparison(days=30)
    tiers = {item["posts_per_day"]: item for item in comparison["tiers"]}
    assert tiers[1]["sessions"] >= 2
    assert tiers[2]["sessions"] >= 1
    assert tiers[2]["unknown_rate"] is not None
    assert comparison["comparable"] is True
    assert comparison["limit"], "档位对比必须声明样本局限"


def test_frequency_comparison_admits_single_tier():
    comparison = ops.frequency_comparison(days=1)
    if len([item for item in comparison["tiers"] if item["sessions"]]) <= 1:
        assert comparison["comparable"] is False
        assert "暂不做档位结论" in comparison["verdict"]


def test_scoring_deviation_requires_minimum_samples():
    report = ops.scoring_deviation(days=30, predictions=[])
    assert report["samples"] == 0
    assert report["rank_correlation"] is None
    assert "样本不足" in report["verdict"]


def test_scoring_deviation_computes_rank_correlation_with_enough_samples():
    predictions = []
    outcomes = []
    for index in range(4):
        entity_id = f"stage6-{uuid.uuid4().hex[:8]}"
        predictions.append(
            {
                "entity_type": "content_job",
                "entity_id": entity_id,
                "quality_score": 60 + index * 10,
                "model_version": "engagement-rules-baseline-v2.0",
                "calibration_status": "uncalibrated_rules_baseline",
            }
        )
        outcomes.append(
            {
                "entity_type": "content_job",
                "entity_id": entity_id,
                "likes": 10 + index * 10,
                "observed_at": utc_now(),
            }
        )
        with connect() as conn:
            conn.execute(
                """
                INSERT INTO content_outcomes
                (entity_type, entity_id, likes, saves, comments, shares,
                 impressions, window_hours, traffic_source, paid, incentivised,
                 observed_at, source)
                VALUES ('content_job', ?, ?, 0, 0, 0, NULL, 24, 'unknown', 0, 0, ?, 'manual')
                """,
                (entity_id, 10 + index * 10, utc_now()),
            )
    report = ops.scoring_deviation(predictions=predictions)
    assert report["samples"] == 4
    assert report["rank_correlation"] is not None
    assert "规则基线" in report["limit"]


def test_rights_risk_events_counts_unknown_licence():
    content_id = f"rights-{uuid.uuid4().hex[:8]}"
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO note_snapshots
            (content_id, window_minutes, bucket_start, source, source_tier, run_id,
             content_type, author_id, published_at, title, likes, saves, comments,
             shares, impressions, views, field_status_json, captured_at, topics_json,
             music_json, media_refs_json, rights_json)
            VALUES (?, 60, ?, 'test', 'A', NULL, 'image_text', 'author-1', ?,
                    '版权口径样本', 10, 1, 1, 1, NULL, NULL, '{}', ?, '[]', NULL,
                    '[]', ?)
            """,
            (
                content_id,
                utc_now(),
                utc_now(),
                utc_now(),
                '{"commercial_use": "unknown"}',
            ),
        )
    events = ops.rights_risk_events(days=30)
    assert events["unknown_license"] >= 1
    assert "趋势参考" in events["note"]


# --- 6.4 准入判定与能力取舍 ---------------------------------------------


def test_gate_refuses_vacuous_pass():
    gate = ops.gate_status()
    states = {item["key"]: item["state"] for item in gate["conditions"]}
    assert set(states) == {item["key"] for item in ops.EXPANSION_CONDITIONS}
    assert all(value in {"pass", "fail", "insufficient"} for value in states.values())
    # 没有样本的项不能算通过，「没有坏消息」不等于「已经证明稳定」
    assert gate["all_passed"] == all(value == "pass" for value in states.values())
    if gate["insufficient"]:
        assert gate["all_passed"] is False
        assert "缺少样本" in gate["decision"] or "未通过" in gate["decision"]


def test_gate_fails_when_duplicate_publish_exists():
    shared = uuid.uuid4().hex
    _session(status="published", content_hash=shared)
    _session(status="published", content_hash=shared)
    gate = ops.gate_status()
    duplicate = next(item for item in gate["conditions"] if item["key"] == "no_duplicate")
    assert duplicate["state"] == "fail"
    assert duplicate["passed"] is False
    assert gate["all_passed"] is False


def test_capability_decisions_are_explicit():
    decisions = ops.capability_decisions()
    production = {item["name"] for item in decisions["production"]}
    deferred = {item["name"] for item in decisions["deferred"]}
    assert "运营日报与周复盘" in production
    assert "多账号并发运营" in deferred
    assert "2 次/日作为长期默认" in deferred
    assert decisions["hard_stop"], "必须明确列出硬性禁止项"
    assert all(item["reason"] for item in decisions["production"] + decisions["deferred"])


# --- 选题来源归因 -------------------------------------------------------


def test_topic_source_attribution_covers_three_paths():
    generated = agent.generate_topics(limit=1)
    if generated:
        with connect() as conn:
            row = conn.execute(
                "SELECT source, created_by FROM topic_cards WHERE id = ?",
                (generated[0]["id"],),
            ).fetchone()
        assert row["source"] == "knowledge"

    topic_id = _topic(source="manual")
    with connect() as conn:
        row = conn.execute(
            "SELECT source FROM topic_cards WHERE id = ?", (topic_id,)
        ).fetchone()
    assert row["source"] == "manual"


def test_trend_candidate_can_become_topic_with_source_ref():
    content_id = f"trend-topic-{uuid.uuid4().hex[:8]}"
    bucket = utc_now()
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO note_snapshots
            (content_id, window_minutes, bucket_start, source, source_tier, run_id,
             content_type, author_id, published_at, title, likes, saves, comments,
             shares, impressions, views, field_status_json, captured_at, topics_json,
             music_json, media_refs_json, rights_json)
            VALUES (?, 60, ?, 'test', 'A', NULL, 'image_text', 'author-x', ?,
                    '春季穿搭技巧', 500, 50, 20, 10, NULL, NULL, '{}', ?, '["春季穿搭"]',
                    NULL, '[]', '{}')
            """,
            (content_id, bucket, utc_now(), utc_now()),
        )
    trends.compute_trend_scores(window_minutes=60, content_ids=[content_id])
    result = trends.create_topic_from_candidate(
        content_id, confirmed_by="运营A", window_minutes=60
    )
    assert result["source"] == "trend"
    with connect() as conn:
        row = conn.execute(
            "SELECT source, source_ref, created_by, title FROM topic_cards WHERE id = ?",
            (result["topic_card_id"],),
        ).fetchone()
    assert row["source"] == "trend"
    assert row["source_ref"].startswith(f"trend:{content_id}:60:")
    assert row["created_by"] == "运营A"
    assert "春季穿搭" in row["title"]
    # 只迁移主题与方法，不搬运原文
    assert "春季穿搭技巧" != row["title"]


def test_trend_topic_requires_human_confirmation():
    content_id = f"trend-topic-{uuid.uuid4().hex[:8]}"
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO note_snapshots
            (content_id, window_minutes, bucket_start, source, source_tier, run_id,
             content_type, author_id, published_at, title, likes, saves, comments,
             shares, impressions, views, field_status_json, captured_at, topics_json,
             music_json, media_refs_json, rights_json)
            VALUES (?, 60, ?, 'test', 'A', NULL, 'image_text', 'author-y', ?,
                    '早餐食谱', 200, 20, 5, 2, NULL, NULL, '{}', ?, '["早餐"]',
                    NULL, '[]', '{}')
            """,
            (content_id, utc_now(), utc_now(), utc_now()),
        )
    trends.compute_trend_scores(window_minutes=60, content_ids=[content_id])
    with pytest.raises(ValueError):
        trends.create_topic_from_candidate(content_id, confirmed_by="  ", window_minutes=60)


def test_trend_topic_performance_requires_outcomes():
    performance = ops.weekly_review(days=30)["trend_topic_performance"]
    assert "samples" in performance
    if performance["with_outcomes"] == 0:
        assert performance["avg_likes"] is None
        assert "样本不足" in performance["note"] or "没有" in performance["note"]


# --- 接口 -------------------------------------------------------------


def test_ops_api_endpoints():
    with TestClient(app) as client:
        overview = client.get("/api/ops/overview")
        assert overview.status_code == 200
        body = overview.json()
        assert body["ops_version"] == ops.OPS_VERSION
        assert "checkpoints" in body and "gate" in body and "capabilities" in body

        daily = client.get("/api/ops/daily")
        assert daily.status_code == 200
        assert daily.json()["denominator_note"]

        checkpoints = client.get("/api/ops/checkpoints")
        assert checkpoints.status_code == 200
        assert len(checkpoints.json()["items"]) == len(ops.CHECKPOINTS)

        weekly = client.get("/api/ops/weekly?days=7")
        assert weekly.status_code == 200
        assert weekly.json()["metric_order"] == list(ops.WEEKLY_METRICS)

        gate = client.get("/api/ops/gate")
        assert gate.status_code == 200
        assert "conditions" in gate.json()

        capabilities = client.get("/api/ops/capabilities")
        assert capabilities.status_code == 200
        assert capabilities.json()["hard_stop"]

        reports = client.get("/api/ops/reports")
        assert reports.status_code == 200
        assert "items" in reports.json()


def test_ops_reports_are_stored_after_persist():
    ops.daily_report(day="2002-03-04", persist=True)
    kinds = {item["kind"] for item in ops.list_reports(limit=50)}
    assert "daily" in kinds
