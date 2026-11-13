from __future__ import annotations

import pytest

from app.connectors import xhs_creator


def test_creator_note_normalisation_and_aggregate():
    notes = [
        xhs_creator._normalise_note(
            {
                "note_id": "n1",
                "note_card": {
                    "title": "通勤穿搭",
                    "read_count": "1,000",
                    "interact_info": {
                        "liked_count": "100",
                        "collected_count": "50",
                        "comment_count": "10",
                        "share_count": "5",
                    },
                },
            }
        ),
        xhs_creator._normalise_note(
            {
                "note_id": "n2",
                "title": "第二篇",
                "views": 500,
                "likes": 50,
                "collects": 25,
                "comments": 5,
                "shares": 5,
            }
        ),
    ]
    assert notes[0]["views"] == 1000
    assert notes[0]["likes"] == 100
    metrics = xhs_creator._aggregate(notes)
    assert metrics["notes_count"] == 2
    assert metrics["total_views"] == 1500
    assert metrics["total_likes"] == 150
    assert metrics["engagement_rate"] == pytest.approx(250 / 1500)


def test_creator_overview_without_cookie_is_empty(monkeypatch):
    monkeypatch.setattr(xhs_creator.integrations, "creator_cookie", lambda: "")
    with pytest.raises(xhs_creator.CreatorConnectorError, match="Cookie"):
        xhs_creator.fetch_overview()
