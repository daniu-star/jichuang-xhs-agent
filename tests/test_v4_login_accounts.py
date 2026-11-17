import pytest

from app.services import integrations, login_accounts, publish_accounts


COOKIES = [
    {"name": "a1", "value": "a1-value", "domain": ".xiaohongshu.com", "path": "/"},
    {"name": "web_session", "value": "session-value", "domain": ".xiaohongshu.com", "path": "/"},
]


def _snapshot(name, account_id, roles):
    return publish_accounts.save_snapshot(
        name, "", [dict(item) for item in COOKIES], account_id=account_id, roles=roles
    )


def test_cookie_string_to_items_keeps_xhs_cookie():
    items = publish_accounts.cookie_string_to_items("a1=one; web_session=two; other=three")
    assert {item["name"] for item in items} == {"a1", "web_session", "other"}
    assert all(item["domain"] == ".xiaohongshu.com" for item in items)


def test_old_snapshot_defaults_to_publish_role():
    meta = _snapshot("旧账号", "legacy-user", ())
    assert meta["roles"] == ["publish"]
    loaded = publish_accounts.load_snapshot(meta["key"])
    assert loaded["roles"] == ["publish"]


def test_set_collection_persists_key_and_cookie(monkeypatch):
    collection = _snapshot("采集号", "collection-user", ("collection",))
    publish = _snapshot("发布号", "publish-user", ("publish",))
    captured = []
    monkeypatch.setattr(
        login_accounts.xhs_cookie,
        "save_cookie",
        lambda value: captured.append(value) or {"saved": True},
    )

    login_accounts.set_default_publish(publish["key"])
    result = login_accounts.set_collection(collection["key"])

    assert result["key"] == collection["key"]
    assert integrations.load_workspace()["collection_account_key"] == collection["key"]
    assert "web_session=session-value" in captured[0]


def test_collection_and_publish_cannot_share_account(monkeypatch):
    shared = _snapshot("同号", "shared-user", ("collection", "publish"))
    monkeypatch.setattr(login_accounts.xhs_cookie, "save_cookie", lambda value: {"saved": True})

    login_accounts.set_default_publish(shared["key"])
    with pytest.raises(ValueError, match="采集与发布不能使用同一账号"):
        login_accounts.set_collection(shared["key"])


def test_import_cookie_snapshot_adds_collection_role():
    meta = login_accounts.import_cookie_snapshot(
        "新采集号", "a1=one; web_session=two"
    )
    assert meta["roles"] == ["collection"]
    assert login_accounts.list_pool()["items"]


def test_finalize_collection_login_reuses_saved_account(monkeypatch):
    collection = _snapshot("已保存采集号", "saved-collection", ("collection",))
    monkeypatch.setattr(
        login_accounts.xhs_cookie,
        "get_login_status",
        lambda: {
            "status": "completed",
            "terminal": True,
            "account_label": "已保存采集号",
            "account_key": collection["key"],
        },
    )
    imported = []
    monkeypatch.setattr(
        login_accounts,
        "import_cookie_snapshot",
        lambda *args, **kwargs: imported.append(args) or {},
    )

    result = login_accounts.finalize_collection_login()

    assert result["activated"] is True
    assert result["account_key"] == collection["key"]
    assert imported == []


def test_login_accounts_api_roundtrip(client, monkeypatch):
    collection = _snapshot("API采集号", "api-collection", ("collection",))
    publish = _snapshot("API发布号", "api-publish", ("publish",))
    monkeypatch.setattr(login_accounts.xhs_cookie, "save_cookie", lambda value: {"saved": True})

    listing = client.get("/api/login-accounts")
    assert listing.status_code == 200
    assert "items" in listing.json()

    response = client.put(
        "/api/login-accounts/collection", json={"key": collection["key"]}
    )
    assert response.status_code == 200
    assert response.json()["key"] == collection["key"]

    response = client.put(
        "/api/login-accounts/publish", json={"key": publish["key"]}
    )
    assert response.status_code == 200
    assert integrations.load_workspace()["default_publish_account_key"] == publish["key"]

    same = client.put(
        "/api/login-accounts/collection", json={"key": publish["key"]}
    )
    assert same.status_code == 400
    assert "采集与发布不能使用同一账号" in same.json()["detail"]
