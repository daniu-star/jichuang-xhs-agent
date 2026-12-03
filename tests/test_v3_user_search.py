from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app
from app.services import integrations

import pytest


@pytest.fixture(autouse=True)
def _collection_identity(monkeypatch):
    """用户搜索走采集闸门；这里只验证“身份就绪”后的行为，不需要真 Cookie。"""
    monkeypatch.setenv("XHS_COOKIES", "a1=test-device; web_session=test-session")


def _user(name: str, red_id: str, uid: str, fans: int = 100) -> dict:
    return {
        "user_id": uid,
        "red_id": red_id,
        "nickname": name,
        "fans": fans,
        "description": "通勤穿搭博主",
    }


def test_user_search_exact_first_and_honest_note(monkeypatch, tmp_path):
    monkeypatch.setattr(integrations, "WORKSPACE_FILE", tmp_path / "workspace.json")
    monkeypatch.setattr(integrations, "CREATOR_COOKIE_FILE", tmp_path / "creator.txt")

    def fake_search(query: str, limit: int):
        return [
            _user("通勤穿搭研究所", "abc123", "u1"),
            _user("小个子通勤", "xyz789", "u2"),
        ]

    monkeypatch.setattr("app.main.spider_xhs.search_users", fake_search)
    with TestClient(app, client=("127.0.0.1", 50000)) as client:
        response = client.post(
            "/api/xhs/users/search",
            json={"query": "小个子通勤", "mode": "exact", "limit": 10},
        )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["items"][0]["nickname"] == "小个子通勤"
    assert body["items"][0]["match"] == "exact"
    assert body["items"][1]["match"] == "related"
    assert body["exact_count"] == 1
    assert "不保证一定存在完全匹配" in body["note"]


def test_user_search_fuzzy_does_not_fake_exact(monkeypatch, tmp_path):
    monkeypatch.setattr(integrations, "WORKSPACE_FILE", tmp_path / "workspace.json")
    monkeypatch.setattr(integrations, "CREATOR_COOKIE_FILE", tmp_path / "creator.txt")
    monkeypatch.setattr(
        "app.main.spider_xhs.search_users",
        lambda query, limit: [_user("通勤穿搭研究所", "abc123", "u1")],
    )
    with TestClient(app, client=("127.0.0.1", 50000)) as client:
        response = client.post(
            "/api/xhs/users/search",
            json={"query": "通勤穿搭", "mode": "fuzzy", "limit": 5},
        )
    assert response.status_code == 200
    body = response.json()
    assert body["exact_count"] == 0
    assert body["items"][0]["match"] == "related"
