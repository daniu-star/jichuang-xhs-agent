from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(autouse=True)
def _collection_identity(monkeypatch):
    """采集闸门要求 a1 + web_session；测试只需要“身份就绪”，不需要真 Cookie。"""
    monkeypatch.setenv("XHS_COOKIES", "a1=test-device; web_session=test-session")


@pytest.fixture()
def local_client():
    with TestClient(app, client=("127.0.0.1", 50000)) as client:
        yield client


def _note(source_id: str, title: str, author: str = "作者") -> dict:
    return {
        "source": "spider_xhs",
        "source_id": source_id,
        "title": title,
        "content": f"{title} 正文",
        "author": author,
        "url": f"https://example.com/{source_id}",
        "metrics": {"liked": "10"},
        "raw": {"id": source_id},
    }


def test_collection_enriches_counts_for_unique_result(local_client, monkeypatch):
    from app.connectors.spider_xhs import spider_xhs
    from app.services import signal_collection

    monkeypatch.setattr(signal_collection, "ENRICH_DETAILS", True)

    monkeypatch.setattr(
        spider_xhs,
        "search",
        lambda keyword, limit=10, sort=0: [
            _note("enrich-a", "小个子修图别只拉长腿", author="同一个人"),
            _note("enrich-b", "小个子修图别只拉长腿", author="同一个人"),
        ],
    )
    monkeypatch.setattr(
        spider_xhs,
        "status",
        lambda: {"ready": True},
    )
    calls = []

    def fake_detail(url):
        calls.append(url)
        return {
            "title": "小个子修图别只拉长腿",
            "content": "三个比例细节，手机就能做",
            "metrics": {
                "liked": "1200",
                "collected": "320",
                "comments": "45",
                "shares": "18",
            },
            "media_refs": [{"url": "https://example.com/cover.jpg"}],
            "raw": {"note_id": "enrich-a"},
        }

    monkeypatch.setattr(spider_xhs, "fetch_note_detail", fake_detail)
    response = local_client.post(
        "/api/xhs/collect", json={"keyword": "小个子修图", "limit": 10}
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert len(body["items"]) == 1
    assert body["items"][0]["metrics"]["collected"] == "320"
    assert body["items"][0]["metrics"]["comments"] == "45"
    assert body["items"][0]["metrics"]["shares"] == "18"
    assert body["items"][0]["content"].startswith("三个比例")
    assert len(calls) == 1
    assert body["details_enriched"] == 1


def test_collection_collapses_same_author_similar_posts(local_client, monkeypatch):
    from app.connectors.spider_xhs import spider_xhs

    monkeypatch.setattr(
        spider_xhs,
        "search",
        lambda keyword, limit=10, sort=0: [
            _note("dup-a", "10月，小个子直接加到88斤", author="同一个人"),
            _note("dup-b", "10月，小个子直接加到80斤", author="同一个人"),
            _note("dup-c", "10月，小个子直接加到88斤", author="同一个人"),
        ],
    )
    response = local_client.post(
        "/api/xhs/collect", json={"keyword": "小个子修图", "limit": 10}
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert len(body["items"]) == 1
    assert body["items"][0]["duplicate_count"] == 3
    assert body["saved"] == 1


def test_combined_collection_merges_user_keyword_domain(local_client, monkeypatch):
    from app.connectors.spider_xhs import spider_xhs

    def fake_search(keyword, limit=10, sort=0):
        if keyword == "AI写作":
            return [_note("k1", "关键词命中"), _note("shared", "关键词与领域都命中")]
        return [_note("shared", "关键词与领域都命中"), _note("d1", "领域命中")]

    def fake_users(query, limit=15):
        return [
            {
                "source": "spider_xhs",
                "user_id": "u1",
                "red_id": "red1",
                "nickname": "张三",
                "match": "exact",
            }
        ]

    monkeypatch.setattr(spider_xhs, "search", fake_search)
    monkeypatch.setattr(spider_xhs, "search_users", fake_users)
    monkeypatch.setattr(
        spider_xhs, "fetch_user_notes", lambda user_id, limit=30, **kw: [_note("u-note", "用户笔记")]
    )

    response = local_client.post(
        "/api/xhs/collect",
        json={
            "user": "张三",
            "user_mode": "exact",
            "keyword": "AI写作",
            "domain": "职场",
            "limit": 10,
            "sort": 0,
        },
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["run"]["conditions"] == {
        "user": "张三",
        "user_mode": "exact",
        "keyword": "AI写作",
        "domain": "职场",
    }
    by_id = {item["source_id"]: item for item in body["items"]}
    assert set(by_id) == {"k1", "shared", "d1", "u-note"}
    assert by_id["k1"]["matched_by"] == ["keyword"]
    assert by_id["d1"]["matched_by"] == ["domain"]
    assert by_id["shared"]["matched_by"] == ["keyword", "domain"]
    assert by_id["u-note"]["matched_by"] == ["user"]
    assert body["saved"] == 4

    feed = local_client.get(f"/api/signals?run_id={body['run']['id']}&limit=20")
    assert feed.status_code == 200
    assert {item["source_id"] for item in feed.json()} == {"k1", "shared", "d1", "u-note"}

    runs = local_client.get("/api/collection/runs").json()
    assert runs["items"][0]["id"] == body["run"]["id"]
    assert runs["items"][0]["collected_count"] == 4


def test_collection_requires_at_least_one_condition(local_client):
    response = local_client.post("/api/xhs/collect", json={"limit": 10})
    assert response.status_code == 400
    assert "至少" in response.json()["detail"]


def test_user_only_collection_fetches_that_users_notes(local_client, monkeypatch):
    from app.connectors.spider_xhs import spider_xhs

    monkeypatch.setattr(
        spider_xhs,
        "search_users",
        lambda query, limit=15: [
            {"user_id": "u-only", "nickname": "只填用户", "red_id": "r-only"}
        ],
    )
    monkeypatch.setattr(
        spider_xhs,
        "fetch_user_notes",
        lambda user_id, limit=30, **kw: [_note("u-only-note", "用户笔记")],
    )
    response = local_client.post(
        "/api/xhs/collect", json={"user": "只填用户", "user_mode": "exact"}
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert [item["source_id"] for item in body["items"]] == ["u-only-note"]
    assert body["items"][0]["matched_by"] == ["user"]


def test_deleting_collection_run_hides_it_from_feed(local_client, monkeypatch):
    from app.connectors.spider_xhs import spider_xhs

    monkeypatch.setattr(
        spider_xhs, "search", lambda keyword, limit=10, sort=0: [_note("delete-me", "待删")]
    )
    created = local_client.post(
        "/api/xhs/collect", json={"keyword": "测试", "limit": 5}
    ).json()
    run_id = created["run"]["id"]
    assert local_client.get(f"/api/signals?run_id={run_id}").json()

    deleted = local_client.delete(f"/api/collection/runs/{run_id}")
    assert deleted.status_code == 200
    assert deleted.json()["deleted"] is True
    runs = local_client.get("/api/collection/runs").json()
    assert all(item["id"] != run_id for item in runs["items"])
    assert local_client.get(f"/api/signals?run_id={run_id}").json() == []


def test_manual_evidence_creates_its_own_record(local_client):
    saved = local_client.post(
        "/api/signals/import",
        json={"title": "手动证据", "content": "用户原话", "url": ""},
    )
    assert saved.status_code == 200
    run_id = saved.json()["run"]["id"]
    runs = local_client.get("/api/collection/runs").json()["items"]
    assert runs[0]["id"] == run_id
    assert runs[0]["is_manual"] is True
    feed = local_client.get(f"/api/signals?run_id={run_id}").json()
    assert [item["title"] for item in feed] == ["手动证据"]


def test_empty_result_is_not_completed(local_client, monkeypatch):
    """0 条结果不能算「采集完成」：状态必须是 empty，并给出可执行原因。"""
    from app.connectors.spider_xhs import spider_xhs

    monkeypatch.setattr(spider_xhs, "search", lambda keyword, limit=10, sort=0: [])
    response = local_client.post(
        "/api/xhs/collect", json={"keyword": "空结果口径", "limit": 5}
    )
    assert response.status_code == 200, response.text
    body = response.json()
    run = body["run"]
    assert run["status"] == "empty"
    assert run["collected_count"] == 0
    assert run["new_count"] == 0
    assert body["items"] == []
    # 原因要能直接指导用户下一步，而不是空字符串或「成功」。
    assert "没有取回任何内容" in run["error"]
    assert body["status"] == "empty"
    assert body["reason"] == run["error"]

    # 记录列表里透出的也是 empty（UI/轮询依赖同一口径）。
    runs = local_client.get("/api/collection/runs").json()["items"]
    stored = {item["id"]: item for item in runs}[run["id"]]
    assert stored["status"] == "empty"
    assert stored["error"] == run["error"]

    # 有结果时仍然是 completed，empty 逻辑不能误伤正常采集。
    monkeypatch.setattr(
        spider_xhs,
        "search",
        lambda keyword, limit=10, sort=0: [_note("empty-contract-1", "有结果")],
    )
    response = local_client.post(
        "/api/xhs/collect", json={"keyword": "有结果口径", "limit": 5}
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["run"]["status"] == "completed"
    assert body["run"]["collected_count"] == 1
    assert body["run"]["error"] == ""
    assert body["status"] == "completed"
    assert body["reason"] == ""
    assert [item["source_id"] for item in body["items"]] == ["empty-contract-1"]
