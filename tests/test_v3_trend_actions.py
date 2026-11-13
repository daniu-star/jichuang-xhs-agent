from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from app.db import connect
from app.main import app
from app.services import collection, trends


def _seed_candidate(tag: str, *, title: str = "", topics: list[str] | None = None) -> str:
    now = datetime.now(timezone.utc).replace(microsecond=0)
    content_id = f"action-{tag}-{now.strftime('%H%M%S%f')}"
    run = collection.create_run(
        task_type="trend_discovery",
        target_kind="keyword",
        target_value=tag,
        config={"fixture": True},
        window_minutes=1440,
    )
    collection.save_note_snapshot(
        content_id=content_id,
        source="manual",
        run_id=run["run"]["id"],
        window_minutes=1440,
        captured_at=now.isoformat(),
        published_at=(now - timedelta(hours=1)).isoformat(),
        content_type="image",
        author_id="action-author",
        title=title,
        topics=topics or [],
        counts={"likes": 100, "saves": 20, "comments": 5, "shares": 2},
    )
    trends.compute_trend_scores(observation_window="24h", content_ids=[content_id])
    return content_id


def test_candidate_can_create_real_topic_card():
    content_id = _seed_candidate("topic", title="小个子修图别只拉长腿", topics=["小个子修图"])
    with TestClient(app, client=("127.0.0.1", 50000)) as client:
        response = client.post(
            f"/api/trends/{content_id}/topic",
            json={"confirmed_by": "运营小周", "note": "页面进入选题"},
        )
        assert response.status_code == 200, response.text
        body = response.json()
        assert body["topic_card_id"] > 0
        assert body["source"] == "trend"

        with connect() as conn:
            topic = conn.execute(
                "SELECT title, source, created_by FROM topic_cards WHERE id = ?",
                (body["topic_card_id"],),
            ).fetchone()
        assert topic["source"] == "trend"
        assert topic["created_by"] == "运营小周"
        assert content_id not in topic["title"]
        assert "小个子修图" in topic["title"]


def test_candidate_without_title_uses_topic_not_content_id():
    content_id = _seed_candidate(
        "no-title", title="", topics=["早八通勤穿搭"]
    )
    with TestClient(app, client=("127.0.0.1", 50000)) as client:
        response = client.post(
            f"/api/trends/{content_id}/topic",
            json={"confirmed_by": "运营小周"},
        )
    assert response.status_code == 200, response.text
    assert content_id not in response.json().get("note", "")
    with connect() as conn:
        topic = conn.execute(
            "SELECT title FROM topic_cards WHERE id = ?",
            (response.json()["topic_card_id"],),
        ).fetchone()
    assert content_id not in topic["title"]
    assert "早八通勤穿搭" in topic["title"]
