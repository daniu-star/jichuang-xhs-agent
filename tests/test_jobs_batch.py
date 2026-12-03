"""批量建草稿接口：逐条成功/跳过，不整体失败。"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.db import connect
from app.main import app


@pytest.fixture()
def client() -> TestClient:
    return TestClient(app, client=("127.0.0.1", 50000))


def _seed_topic(title: str) -> int:
    from app.services import owner_accounts

    account = owner_accounts.current_account_id()
    now = "2026-12-01T00:00:00+00:00"
    with connect() as conn:
        cursor = conn.execute(
            "INSERT INTO topic_cards"
            " (title, audience, user_problem, angle, content_function, score,"
            "  created_at, account_id, source)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'test')",
            (title, "测试人群", "测试问题", "测试角度", "测试功能", 0.8, now, account),
        )
        return int(cursor.lastrowid)


def test_batch_creates_then_skips_duplicates(client: TestClient, monkeypatch) -> None:
    monkeypatch.setenv("JICHUANG_AUTO_COPY_LLM", "0")
    first = _seed_topic("批量选题A")
    second = _seed_topic("批量选题B")

    response = client.post(
        "/api/jobs/batch",
        json={"topic_card_ids": [first, second, 999999], "background": False},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["created_count"] == 2
    assert body["skipped_count"] == 1
    reasons = {item["topic_card_id"]: item["reason"] for item in body["skipped"]}
    assert "不存在" in reasons[999999]

    repeat = client.post(
        "/api/jobs/batch", json={"topic_card_ids": [first], "background": False}
    ).json()
    assert repeat["created_count"] == 0
    assert repeat["skipped_count"] == 1
    assert "已有内容草稿" in repeat["skipped"][0]["reason"]


def test_batch_rejects_empty_and_oversize(client: TestClient) -> None:
    assert (
        client.post(
            "/api/jobs/batch", json={"topic_card_ids": [], "background": False}
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/jobs/batch",
            json={"topic_card_ids": list(range(1, 22)), "background": False},
        ).status_code
        == 422
    )
