"""阶段 3 验收测试：目标账号观察、特征总结与选题交接。

对应《新媒体Agent后续推进任务文档.md》3.4。当前没有可用账号，真实采集由
离线 fixture 替代；`collect_due_targets` 的注入式 fetcher 与真实适配器共用同一条路径。
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import accounts, collection


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


def _note(
    content_id: str,
    *,
    title: str = "露营装备清单",
    topic: str = "露营装备",
    content_type: str = "image",
    likes: int = 100,
    saves: int = 20,
    comments: int = 5,
    shares: int = 3,
    published_at: datetime | None = None,
) -> dict:
    return {
        "content_id": content_id,
        "title": title,
        "body": "正文",
        "type": content_type,
        "tag_list": [{"name": topic}],
        "published_at": (published_at or (_now() - timedelta(days=1))).isoformat(),
        "likes": likes,
        "saves": saves,
        "comments": comments,
        "shares": shares,
    }


def _make_account(account_id: str, **overrides) -> dict:
    payload = {
        "account_id": account_id,
        "display_name": f"观察账号 {account_id}",
        "source_url": f"https://www.xiaohongshu.com/user/profile/{account_id}",
        "purpose": "学习选题结构",
        "industry": "户外",
        "refresh_policy": "daily",
        "analysis_allowed": True,
    }
    payload.update(overrides)
    return accounts.create_watch_target(payload)


# --- 3.4.1 新增 / 暂停 / 恢复 / 删除 --------------------------------------


def test_watch_target_crud():
    account_id = "stage3-crud"
    created = _make_account(account_id)
    assert created["status"] == accounts.STATUS_ACTIVE
    assert created["refresh_minutes"] == 1440
    assert created["analysis_allowed"] is True
    assert created["purpose"] == "学习选题结构"

    with pytest.raises(accounts.WatchTargetError):
        _make_account(account_id)

    updated = accounts.update_watch_target(
        account_id, {"refresh_policy": "hourly", "purpose": "改看发布节奏"}
    )
    assert updated["refresh_policy"] == "hourly"
    assert updated["refresh_minutes"] == 60
    assert updated["purpose"] == "改看发布节奏"

    paused = accounts.pause_watch_target(account_id, "人工观察期")
    assert paused["status"] == accounts.STATUS_PAUSED
    assert paused["last_error"] == "人工观察期"

    resumed = accounts.resume_watch_target(account_id)
    assert resumed["status"] == accounts.STATUS_ACTIVE
    assert resumed["last_error"] == ""

    listed = [item["account_id"] for item in accounts.list_watch_targets()]
    assert account_id in listed

    deleted = accounts.delete_watch_target(account_id)
    assert deleted["deleted"] is True
    assert account_id not in [item["account_id"] for item in accounts.list_watch_targets()]
    with pytest.raises(accounts.WatchTargetError):
        accounts.get_watch_target(account_id)


def test_watch_target_rejects_bad_config():
    with pytest.raises(accounts.WatchTargetError):
        accounts.create_watch_target({"account_id": ""})
    with pytest.raises(accounts.WatchTargetError):
        accounts.create_watch_target(
            {"account_id": "stage3-bad", "refresh_policy": "every_minute"}
        )


# --- 3.4.2 相同内容不重复写入 / 3.4.3 三个时间点 / 3.4.4 不覆盖历史 --------


def test_repeated_capture_does_not_duplicate_content():
    account_id = "stage3-dedupe"
    _make_account(account_id)
    note = _note(f"{account_id}-n1", likes=100)
    captured = (_now() - timedelta(days=2)).isoformat()

    first = accounts.capture_account(
        account_id, {"notes": [note], "account": {"name": "账号A"}}, captured_at=captured
    )
    assert first["new_contents"] == 1
    assert first["new_snapshots"] == 1

    again = accounts.capture_account(
        account_id,
        {"notes": [note], "account": {"name": "账号A"}},
        captured_at=captured,  # 同一时间桶
    )
    assert again["new_contents"] == 0
    assert again["new_snapshots"] == 0
    assert again["seen_again"] == 1

    snapshots = collection.list_snapshots(f"{account_id}-n1", limit=10)
    assert len(snapshots) == 1


def test_three_time_points_and_history_is_appended():
    account_id = "stage3-history"
    _make_account(account_id)
    base = _now() - timedelta(days=5)
    counts = []
    for day, likes in enumerate((100, 260, 540)):
        captured = (base + timedelta(days=day)).isoformat()
        accounts.capture_account(
            account_id,
            {
                "notes": [_note(f"{account_id}-n1", likes=likes)],
                "account": {"name": "账号B", "follower_count": 1000 + day * 200},
            },
            captured_at=captured,
        )
        counts.append(likes)

    snapshots = collection.list_snapshots(f"{account_id}-n1", limit=10)
    assert len(snapshots) == 3
    assert sorted(item["likes"] for item in snapshots) == sorted(counts)

    with collection.connect() as conn:
        rows = conn.execute(
            "SELECT follower_count FROM author_snapshots WHERE author_id = ?"
            " ORDER BY bucket_start",
            (account_id,),
        ).fetchall()
    assert [row["follower_count"] for row in rows] == [1000, 1200, 1400]

    increment = collection.content_increment(f"{account_id}-n1", field="likes")
    assert increment["value"] == 280  # 540 - 260，来自相邻快照


# --- 3.4.5 没有曝光分母不命名互动率 --------------------------------------


def test_no_denominator_means_no_interaction_rate():
    account_id = "stage3-rate"
    _make_account(account_id)
    accounts.capture_account(
        account_id,
        {"notes": [_note(f"{account_id}-n1", likes=100, saves=20)], "account": {}},
        captured_at=_now().isoformat(),
    )
    summary = accounts.account_summary(account_id, days=30)
    mix = summary["interaction_mix"]
    assert mix["denominator"] == 100 + 20 + 5 + 3
    assert mix["share_of_interactions"]["likes"] == round(100 / mix["denominator"], 4)
    assert "占比" in mix["note"]
    # 整份总结里不允许出现以 _rate 命名、却没有分母的字段
    flat = str(summary)
    assert "_rate" not in flat
    assert "impressions_or_views" in summary["data_quality"]["missing_fields"]


# --- 3.4.6 总结带统计证据与时间范围 --------------------------------------


def test_summary_shows_evidence_and_window():
    account_id = "stage3-summary"
    _make_account(account_id)
    notes = [
        _note(f"{account_id}-n1", title="3 个露营装备清单", topic="露营装备", likes=200),
        _note(f"{account_id}-n2", title="露营避坑：别买这 5 样", topic="露营避坑", likes=90),
        _note(
            f"{account_id}-n3",
            title="露营桌怎么挑？实测 6 款",
            topic="露营装备",
            content_type="video",
            likes=300,
        ),
        _note(f"{account_id}-n4", title="今天露营记录", topic="露营日常", likes=40),
        _note(f"{account_id}-n5", title="露营穿搭 3 套", topic="露营穿搭", likes=150),
    ]
    accounts.capture_account(
        account_id, {"notes": notes, "account": {"name": "账号C"}},
        captured_at=_now().isoformat(),
    )
    summary = accounts.account_summary(account_id, days=30)
    assert summary["sample_size"] == 5
    assert summary["window"]["days"] == 30
    assert summary["window"]["from"] and summary["window"]["to"]
    assert summary["window"]["basis"]
    assert summary["profile_version"] == accounts.PROFILE_VERSION
    assert summary["topic_distribution"]["sample_size"] == 5
    assert summary["topic_distribution"]["items"][0]["topic"] == "露营装备"
    assert summary["title_profile"]["sample_size"] == 5
    assert summary["content_functions"]["method"]
    assert summary["publish_frequency"]["notes_per_day"] is not None
    assert summary["type_ratio"]["video_share"] == 0.2
    assert summary["top_performers"]["available"] is True
    assert summary["change"]["last_30_days"]["note_count"] == 5
    assert summary["limitations"]
    # 不得写成成功公式
    assert "成功公式" in summary["top_performers"]["note"]


def test_summary_refuses_when_analysis_disabled():
    account_id = "stage3-noanalysis"
    _make_account(account_id, analysis_allowed=False)
    with pytest.raises(accounts.WatchTargetError):
        accounts.account_summary(account_id)


# --- 3.4.7 单个账号异常只暂停自己 ----------------------------------------


def test_one_account_failure_does_not_block_others():
    good_a, bad, good_b = "stage3-good-a", "stage3-bad-login", "stage3-good-b"
    for account_id in (good_a, bad, good_b):
        _make_account(account_id, refresh_policy="hourly")

    def fetcher(account_id: str, limit: int) -> dict:
        if account_id == bad:
            raise RuntimeError("登录状态已失效，请更新 Cookie 后重试")
        if account_id in (good_a, good_b):
            return {
                "notes": [_note(f"{account_id}-n1", likes=50)],
                "account": {"name": account_id, "follower_count": 500},
            }
        return {"notes": [], "account": {}}

    result = accounts.collect_due_targets(fetcher=fetcher)
    by_id = {item["account_id"]: item for item in result["results"]}
    assert by_id[good_a]["ok"] is True
    assert by_id[good_b]["ok"] is True
    assert by_id[bad]["ok"] is False
    assert by_id[bad]["error_type"] == "login_expired"
    assert by_id[bad]["paused"] is True

    assert accounts.get_watch_target(bad)["status"] == accounts.STATUS_PAUSED
    assert accounts.get_watch_target(good_a)["status"] == accounts.STATUS_ACTIVE
    assert accounts.get_watch_target(good_b)["last_success_at"]

    # 失败账号有失败记录，好账号没有
    plan = collection.resume_plan(by_id[bad]["run_id"])
    assert plan["reason"] == "login_expired"
    assert plan["resume_stage"] is None

    # 顽固账号已暂停，下一轮不会再被调度
    assert bad not in [item["account_id"] for item in accounts.due_targets()]


def test_due_targets_skips_manual_accounts():
    manual_id = "stage3-manual"
    _make_account(manual_id, refresh_policy="manual")
    assert manual_id not in [item["account_id"] for item in accounts.due_targets()]


# --- 3.4.8 进入选题必须人工确认 ------------------------------------------


def test_topic_proposal_requires_human_confirmation():
    account_id = "stage3-proposal"
    _make_account(account_id)
    accounts.capture_account(
        account_id,
        {
            "notes": [
                _note(f"{account_id}-n1", topic="露营装备", likes=200),
                _note(f"{account_id}-n2", topic="露营装备", likes=180),
            ],
            "account": {},
        },
        captured_at=_now().isoformat(),
    )
    proposal = accounts.propose_topic(
        account_id,
        {"title": "露营装备怎么选：差异化清单", "angle": "用公司供应链视角重做", "days": 30},
    )
    assert proposal["status"] == "pending_confirmation"
    assert proposal["requires_human_confirmation"] is True
    assert proposal["evidence"]["copied_text"] is False
    assert proposal["score_rule"] == accounts.PROPOSAL_SCORE_RULE

    with collection.connect() as conn:
        before = conn.execute("SELECT COUNT(*) AS n FROM topic_cards").fetchone()["n"]

    with pytest.raises(accounts.WatchTargetError):
        accounts.confirm_topic_proposal(proposal["id"], confirmed_by="  ")

    with collection.connect() as conn:
        unchanged = conn.execute("SELECT COUNT(*) AS n FROM topic_cards").fetchone()["n"]
    assert unchanged == before  # 未确认就不会写入选题库

    confirmed = accounts.confirm_topic_proposal(
        proposal["id"], confirmed_by="运营负责人", note="人工确认可做"
    )
    assert confirmed["status"] == "confirmed"
    assert confirmed["evidence_mode"] == "platform_evidence"
    with collection.connect() as conn:
        after = conn.execute("SELECT COUNT(*) AS n FROM topic_cards").fetchone()["n"]
        card = conn.execute(
            "SELECT * FROM topic_cards WHERE id = ?", (confirmed["topic_card_id"],)
        ).fetchone()
    assert after == before + 1
    assert card["status"] == "candidate"
    assert "差异化清单" in card["title"]

    with pytest.raises(accounts.WatchTargetError):
        accounts.confirm_topic_proposal(proposal["id"], confirmed_by="运营负责人")


def test_topic_proposal_can_be_rejected():
    account_id = "stage3-reject"
    _make_account(account_id)
    accounts.capture_account(
        account_id, {"notes": [_note(f"{account_id}-n1")], "account": {}},
        captured_at=_now().isoformat(),
    )
    proposal = accounts.propose_topic(account_id, {"title": "待否决的选题"})
    rejected = accounts.reject_topic_proposal(
        proposal["id"], rejected_by="运营负责人", note="与定位不符"
    )
    assert rejected["status"] == "rejected"
    assert [item["status"] for item in accounts.list_topic_proposals(account_id)] == [
        "rejected"
    ]


# --- 3.4.9 不自动复制原文 / 图片 / 音乐 ----------------------------------


def test_topic_proposal_blocks_copying_source_material():
    account_id = "stage3-copyguard"
    _make_account(account_id)
    accounts.capture_account(
        account_id,
        {"notes": [_note(f"{account_id}-n1", title="露营装备清单")], "account": {}},
        captured_at=_now().isoformat(),
    )
    with pytest.raises(accounts.WatchTargetError):
        accounts.propose_topic(
            account_id, {"title": "另一个标题", "body": "对方完整原文"}
        )
    with pytest.raises(accounts.WatchTargetError):
        accounts.propose_topic(
            account_id, {"title": "另一个标题", "media_refs": ["https://x/1.jpg"]}
        )
    with pytest.raises(accounts.WatchTargetError):
        accounts.propose_topic(
            account_id, {"title": "另一个标题", "music": {"music_id": "m1"}}
        )
    # 标题与原文完全一致也视为复制
    with pytest.raises(accounts.WatchTargetError):
        accounts.propose_topic(account_id, {"title": "露营装备清单"})
    # 改成自己的写法即可通过
    ok = accounts.propose_topic(account_id, {"title": "露营装备清单（公司改编版）"})
    assert ok["status"] == "pending_confirmation"


# --- 3.4.10 缺失字段与最后成功时间 --------------------------------------


def test_summary_reports_missing_fields_and_last_success():
    account_id = "stage3-missing"
    _make_account(account_id)
    partial = _note(f"{account_id}-n1")
    partial.pop("published_at")
    partial.pop("tag_list")
    accounts.capture_account(
        account_id, {"notes": [partial], "account": {}}, captured_at=_now().isoformat()
    )
    summary = accounts.account_summary(account_id, days=30)
    quality = summary["data_quality"]
    assert quality["last_success_at"]
    assert "published_at" in quality["missing_fields"]
    assert "topics" in quality["missing_fields"]
    assert "impressions_or_views" in quality["missing_fields"]
    assert quality["freshness"]["state"] in accounts.FRESHNESS_LABELS
    assert summary["publish_hours"]["missing_reason"]


def test_freshness_never_claims_realtime_without_data():
    account_id = "stage3-fresh"
    created = _make_account(account_id)
    assert created["freshness"]["state"] == "unavailable"
    assert created["freshness"]["minutes_since_success"] is None

    accounts.capture_account(
        account_id, {"notes": [_note(f"{account_id}-n1")], "account": {}},
        captured_at=_now().isoformat(),
    )
    target = accounts.get_watch_target(account_id)
    assert target["freshness"]["state"] == "realtime"
    assert target["freshness"]["label"] == accounts.FRESHNESS_LABELS["realtime"]

    manual_id = "stage3-fresh-manual"
    _make_account(manual_id, refresh_policy="manual")
    accounts.capture_account(
        manual_id, {"notes": [], "account": {}}, captured_at=_now().isoformat()
    )
    assert accounts.get_watch_target(manual_id)["freshness"]["state"] == "manual_import"


# --- 对比分析 ------------------------------------------------------------


def test_compare_with_company_reports_opportunities():
    account_id = "stage3-compare"
    _make_account(account_id)
    notes = [
        _note(f"{account_id}-n1", title="露营装备清单", topic="露营装备", likes=200),
        _note(f"{account_id}-n2", title="露营穿搭 3 套", topic="露营穿搭", likes=120),
        _note(f"{account_id}-n3", title="露营避坑指南", topic="露营避坑", likes=90),
    ]
    accounts.capture_account(
        account_id, {"notes": notes, "account": {}}, captured_at=_now().isoformat()
    )
    result = accounts.compare_with_company(account_id, days=30)
    assert result["account_id"] == account_id
    for key in (
        "same_points",
        "differences",
        "borrowable",
        "not_transferable",
        "company_capabilities",
        "company_gaps",
        "differentiation_opportunities",
    ):
        assert key in result
    assert result["differentiation_opportunities"]
    assert any("不迁移" in item or "不能复制" in item for item in result["not_transferable"])
    assert "差异化机会" in result["note"]


# --- HTTP 接口 -----------------------------------------------------------


def test_account_http_endpoints():
    account_id = "stage3-http"
    with TestClient(app) as client:
        created = client.post("/api/accounts", json={"account_id": account_id, "refresh_policy": "daily"})
        assert created.status_code == 200, created.text

        duplicate = client.post("/api/accounts", json={"account_id": account_id})
        assert duplicate.status_code == 400

        captured = client.post(
            f"/api/accounts/{account_id}/capture",
            json={
                "notes": [_note(f"{account_id}-n1", likes=100)],
                "account": {"name": "HTTP 账号"},
            },
        )
        assert captured.status_code == 200, captured.text
        assert captured.json()["new_contents"] == 1

        summary = client.get(f"/api/accounts/{account_id}/summary?days=30")
        assert summary.status_code == 200
        assert summary.json()["sample_size"] == 1

        compare = client.get(f"/api/accounts/{account_id}/compare")
        assert compare.status_code == 200

        proposal = client.post(
            f"/api/accounts/{account_id}/topic-proposals",
            json={"title": "HTTP 差异化选题"},
        )
        assert proposal.status_code == 200
        proposal_id = proposal.json()["id"]

        bad_confirm = client.post(
            f"/api/accounts/topic-proposals/{proposal_id}/confirm", json={"confirmed_by": ""}
        )
        assert bad_confirm.status_code == 422

        confirmed = client.post(
            f"/api/accounts/topic-proposals/{proposal_id}/confirm",
            json={"confirmed_by": "运营负责人"},
        )
        assert confirmed.status_code == 200
        assert confirmed.json()["topic_card_id"]

        paused = client.post(f"/api/accounts/{account_id}/pause?reason=测试")
        assert paused.status_code == 200
        assert paused.json()["status"] == "paused"
        resumed = client.post(f"/api/accounts/{account_id}/resume")
        assert resumed.json()["status"] == "active"

        listed = client.get("/api/accounts")
        assert any(item["account_id"] == account_id for item in listed.json())

        removed = client.delete(f"/api/accounts/{account_id}")
        assert removed.status_code == 200
        assert client.get(f"/api/accounts/{account_id}").status_code == 404
