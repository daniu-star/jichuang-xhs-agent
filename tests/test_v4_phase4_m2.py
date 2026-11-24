from __future__ import annotations

from datetime import datetime, timedelta, timezone

from app.db import connect, utc_now
from app.services import owner_accounts


def _make_job(*, account_id: str = "default", title: str = "M2 测试内容") -> int:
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
            VALUES (?, 'approved', ?, '', '', '{}', '{}', ?, ?, ?)
            """,
            (topic_id, title, now, now, account_id),
        ).lastrowid
    return int(job_id)


def test_calendar_api_create_list_status_and_reminder(client):
    job_id = _make_job()
    planned = (datetime.now().astimezone() + timedelta(hours=2)).replace(microsecond=0).isoformat()

    created = client.post("/api/calendar", json={"job_id": job_id, "planned_at": planned, "note": "M2"})
    assert created.status_code == 200, created.text
    item = created.json()
    assert item["status"] == "idea"
    assert item["note"] == "M2"

    week = client.get("/api/calendar/week", params={"anchor": planned})
    assert week.status_code == 200
    assert any(row["id"] == item["id"] for row in week.json())

    duplicate = client.post("/api/calendar", json={"job_id": job_id, "planned_at": planned})
    assert duplicate.status_code == 400
    assert "一个计划位" in duplicate.json()["detail"]

    updated = client.patch(f"/api/calendar/{item['id']}", json={"status": "draft"})
    assert updated.status_code == 200
    assert updated.json()["status"] == "draft"

    illegal = client.patch(f"/api/calendar/{item['id']}", json={"status": "ready"})
    assert illegal.status_code == 404
    assert "不允许" in illegal.json()["detail"]

    assert client.post(f"/api/calendar/{item['id']}/remind").status_code == 200
    assert client.get("/api/calendar/due").json() == []
    assert client.delete(f"/api/calendar/{item['id']}").status_code == 200


def test_metrics_preflight_and_usage_api_follow_current_account(client):
    job_id = _make_job()
    response = client.post(
        "/api/jobs/{}/metrics/manual".format(job_id),
        json={"window_hours": 24, "values": {"views": 120, "likes": 9, "collects": 4}},
    )
    assert response.status_code == 200, response.text
    metric = response.json()
    assert metric["views"] == 120
    assert metric["collects"] == 4

    rows = client.get(f"/api/jobs/{job_id}/metrics")
    assert rows.status_code == 200
    assert len(rows.json()) == 1
    assert rows.json()[0]["id"] == metric["id"]

    preflight = client.get(f"/api/jobs/{job_id}/preflight")
    assert preflight.status_code == 200
    data = preflight.json()
    assert "checks" in data
    assert "selected_count" in data
    assert "ready" in data

    usage = client.get("/api/usage/summary?days=30")
    assert usage.status_code == 200
    assert "totals" in usage.json()
    review = client.get("/api/review?window_hours=168")
    assert review.status_code == 200
    assert "samples" in review.json()

    other = owner_accounts.create_account("M2 隔离账号", {})
    assert client.post(f"/api/owner-accounts/{other['id']}/activate").status_code == 200
    try:
        assert client.get("/api/calendar/week").json() == []
        assert client.get(f"/api/jobs/{job_id}/metrics").status_code == 404
        assert client.get(f"/api/jobs/{job_id}/preflight").status_code == 404
    finally:
        client.post("/api/owner-accounts/default/activate")


def test_calendar_page_contract():
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    html = (root / "app/static/index.html").read_text(encoding="utf-8")
    app_js = (root / "app/static/app.js").read_text(encoding="utf-8")
    calendar_js = (root / "app/static/app-calendar.js").read_text(encoding="utf-8")
    css = (root / "app/static/styles-v2.css").read_text(encoding="utf-8")

    assert 'data-view="calendar"' in html
    assert 'id="view-calendar"' in html
    assert 'id="calendar-list"' in html
    assert 'id="metrics-list"' in html
    assert 'id="metrics-window"' in html
    assert 'id="preflight-list"' in html
    assert 'id="review-list"' in html
    assert 'id="usage-summary"' in html
    assert "/static/app-calendar.js" in html
    assert 'name==="calendar"' in app_js
    assert "loadCalendarView" in app_js
    assert "/api/calendar/week" in calendar_js
    assert "/api/jobs/${jobId}/metrics" in calendar_js
    assert "/api/review?window_hours=" in calendar_js
    assert "review-block" in calendar_js
    assert ".calendar-grid" in css
    assert ".calendar-item" in css
