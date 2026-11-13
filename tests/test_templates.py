"""模板候选人工确认验收（任务书 2.3「模板候选人工确认流程」）。

默认版权规则下热点只能作为趋势参考；只有明确可商用且无需重新创作的素材
才允许进入模板候选，且必须留下人工确认人与版权证据。
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from app.services import collection, normalize, trends

WINDOW = 60


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


COMMERCIAL_RIGHTS = {
    "status": "clear",
    "trend_reference_only": False,
    "download_allowed": True,
    "requires_recreation": False,
    "commercial_use_confirmed": True,
    "risk_flags": [],
}


def _snapshot(content_id: str, *, rights: dict | None = None, topic: str = "露营装备") -> dict:
    created = collection.create_run(
        task_type="trend_discovery",
        target_kind="keyword",
        target_value=topic,
        config={"keywords": [topic]},
        window_minutes=WINDOW,
    )
    run_id = created["run"]["id"]
    captured = _now()
    collection.save_note_snapshot(
        content_id=content_id,
        source="spider_xhs",
        run_id=run_id,
        window_minutes=WINDOW,
        captured_at=captured.isoformat(),
        content_type="image",
        author_id="author-1",
        published_at=(captured - timedelta(hours=6)).isoformat(),
        title="露营清单",
        topics=[topic],
        media_refs=["https://img/1.jpg"],
        counts={"likes": 800, "saves": 200, "comments": 40, "shares": 10},
        rights=rights if rights is not None else COMMERCIAL_RIGHTS,
    )
    trends.compute_trend_scores(window_minutes=WINDOW, content_ids=[content_id])
    return collection.list_snapshots(content_id, window_minutes=WINDOW)[0]


def test_default_rights_cannot_enter_template_library():
    """默认规则：商用授权未确认 → 只能作为趋势参考。"""
    content_id = "tpl-default-1"
    default_rights = normalize.build_rights_record(
        source="spider_xhs",
        source_url="https://www.xiaohongshu.com/explore/tpl-default-1",
        collected_at=_now().isoformat(),
        content_type="image",
    )
    _snapshot(content_id, rights=default_rights, topic="默认版权")
    with pytest.raises(ValueError, match="趋势参考"):
        trends.confirm_template_candidate(
            content_id, confirmed_by="运营小王", window_minutes=WINDOW
        )


def test_confirm_requires_operator():
    content_id = "tpl-no-operator"
    _snapshot(content_id)
    with pytest.raises(ValueError, match="人工确认人"):
        trends.confirm_template_candidate(content_id, confirmed_by="  ", window_minutes=WINDOW)


def test_confirm_persists_candidate_with_evidence():
    content_id = "tpl-ok-1"
    _snapshot(content_id, topic="露营装备")
    result = trends.confirm_template_candidate(
        content_id, confirmed_by="运营小王", window_minutes=WINDOW, note="可做模板"
    )
    assert result["status"] == "confirmed"
    assert result["confirmed_by"] == "运营小王"
    assert result["source_url"] == ""
    assert result["media_refs"] == ["https://img/1.jpg"]
    assert result["evidence"]["rights"]["commercial_use_confirmed"] is True
    assert result["evidence"]["algorithm_version"]
    assert "不得直接搬运素材" in result["note_message"]

    rows = trends.list_template_candidates(status="confirmed", limit=10)
    assert [row["content_id"] for row in rows] == [content_id]


def test_confirm_records_to_template_research_decision():
    content_id = "tpl-decision-1"
    _snapshot(content_id, topic="桌面收纳")
    trends.confirm_template_candidate(content_id, confirmed_by="运营小王", window_minutes=WINDOW)
    detail = trends.get_candidate_detail(content_id, window_minutes=WINDOW)
    assert detail["decision"]["decision"] == "to_template_research"
    assert detail["decision"]["decided_by"] == "运营小王"


def test_confirm_is_idempotent():
    content_id = "tpl-repeat-1"
    _snapshot(content_id, topic="户外电源")
    first = trends.confirm_template_candidate(
        content_id, confirmed_by="张三", window_minutes=WINDOW, note="第一版"
    )
    second = trends.confirm_template_candidate(
        content_id, confirmed_by="李四", window_minutes=WINDOW, note="复核"
    )
    assert first["id"] == second["id"]
    assert second["confirmed_by"] == "李四"
    rows = [row for row in trends.list_template_candidates(limit=200) if row["content_id"] == content_id]
    assert len(rows) == 1


def test_reject_marks_candidate_and_keeps_record():
    content_id = "tpl-reject-1"
    _snapshot(content_id, topic="城市漫步")
    created = trends.confirm_template_candidate(
        content_id, confirmed_by="运营小王", window_minutes=WINDOW
    )
    rejected = trends.reject_template_candidate(
        created["id"], rejected_by="内容负责人", note="调性不符"
    )
    assert rejected["status"] == "rejected"
    assert rejected["note"] == "调性不符"
    confirmed_rows = trends.list_template_candidates(status="confirmed", limit=200)
    assert content_id not in [row["content_id"] for row in confirmed_rows]
    rejected_rows = trends.list_template_candidates(status="rejected", limit=200)
    assert rejected_rows[0]["content_id"] == content_id


def test_list_rejects_unknown_status():
    with pytest.raises(ValueError, match="不支持的模板状态"):
        trends.list_template_candidates(status="draft")


def test_template_candidate_without_rights_is_rejected():
    """快照没有版权字段时不允许确认，避免默认放行。"""
    content_id = "tpl-no-rights"
    snapshot = _snapshot(content_id, topic="无版权信息")
    assert snapshot["rights"]  # 快照写入时会补齐默认规则
    created = collection.create_run(
        task_type="trend_discovery",
        target_kind="keyword",
        target_value="裸快照",
        config={"keywords": ["裸快照"]},
        window_minutes=WINDOW,
    )
    bare = "tpl-bare-1"
    collection.save_note_snapshot(
        content_id=bare,
        source="spider_xhs",
        run_id=created["run"]["id"],
        window_minutes=WINDOW,
        counts={"likes": 5},
        rights={},
    )
    with pytest.raises(ValueError):
        trends.confirm_template_candidate(bare, confirmed_by="运营小王", window_minutes=WINDOW)


def test_template_api_endpoints(client):
    content_id = "tpl-api-1"
    _snapshot(content_id, topic="家居改造")

    listed = client.get("/api/trends/templates")
    assert listed.status_code == 200
    assert content_id not in [item["content_id"] for item in listed.json()["items"]]

    confirmed = client.post(
        f"/api/trends/{content_id}/template",
        json={"confirmed_by": "运营小王", "window_minutes": WINDOW, "note": "接口确认"},
    )
    assert confirmed.status_code == 200
    body = confirmed.json()
    assert body["status"] == "confirmed"

    listed = client.get("/api/trends/templates?status=confirmed")
    ids = [item["content_id"] for item in listed.json()["items"]]
    assert content_id in ids
    assert set(ids) <= {item["content_id"] for item in listed.json()["items"]}

    bad = client.post(
        f"/api/trends/{content_id}/template",
        json={"confirmed_by": "", "window_minutes": WINDOW},
    )
    assert bad.status_code == 422

    rejected = client.post(
        f"/api/trends/templates/{body['id']}/reject",
        json={"rejected_by": "内容负责人", "note": "先不做"},
    )
    assert rejected.status_code == 200
    assert rejected.json()["status"] == "rejected"
