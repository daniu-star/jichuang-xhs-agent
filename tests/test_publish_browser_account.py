"""V3.8：真实发布的浏览器账号确认、Cookie 快照与账号切换。

这些用例不启动浏览器：worker 抓到的 Cookie 由测试直接写进会话目录，
验证服务端的确认/切换契约，避免真实账号参与自动化测试。
"""
from __future__ import annotations

import json
from typing import Any

import pytest

from app.config import settings
from app.db import connect, utc_now
from app.services import publishing, publish_accounts

from test_publish_binding import (  # noqa: F401 - 复用发布测试的隔离夹具
    _clean_publish_state,
    _make_job,
    real_settings,
)

CREATOR = "若均"
SESSION_ID = "sess-browser-account"
COOKIES = [
    {
        "name": "web_session",
        "value": "test-session-value",
        "domain": ".xiaohongshu.com",
        "path": "/",
        "expires": 4_102_444_800,
        "httpOnly": True,
        "secure": True,
        "sameSite": "Lax",
    },
    {
        "name": "a1",
        "value": "test-a1-value",
        "domain": ".xiaohongshu.com",
        "path": "/",
        "expires": 4_102_444_800,
        "httpOnly": False,
        "secure": True,
        "sameSite": "Lax",
    },
    {
        "name": "not-xhs",
        "value": "should-be-filtered",
        "domain": ".example.com",
        "path": "/",
    },
]


# 发布会话是共享资源，复用发布测试的隔离夹具，避免“已有进行中会话”互相阻塞。
pytestmark = pytest.mark.usefixtures("_clean_publish_state")


def _make_live_session(*, status: str = "ready_for_confirmation") -> dict[str, Any]:
    job = _make_job("浏览器账号确认", "正文内容" * 40)
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO publish_sessions
            (id, content_job_id, status, content_hash, mode, creator_name,
             creator_avatar, account_profile, created_at, updated_at)
            VALUES (?, ?, ?, 'hash', 'live', ?, ?, '{}', ?, ?)
            """,
            (
                SESSION_ID,
                job["id"],
                status,
                CREATOR,
                "https://example.com/avatar.jpg",
                utc_now(),
                utc_now(),
            ),
        )
    return publishing.get_publish_session(SESSION_ID)


def _write_account_snapshot() -> None:
    session_dir = settings.publish_sessions_dir / SESSION_ID
    session_dir.mkdir(parents=True, exist_ok=True)
    (session_dir / "account_cookies.json").write_text(
        json.dumps(
            {
                "creator_name": CREATOR,
                "creator_avatar": "https://example.com/avatar.jpg",
                "captured_at": "2026-11-11T10:00:00+00:00",
                "cookies": COOKIES,
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


def test_account_key_stays_stable_when_session_cookie_rotates() -> None:
    """a1 是长期账号标识；web_session 轮换不应把同一个账号拆成多条记录。"""
    base = {"domain": ".xiaohongshu.com", "path": "/"}
    first = publish_accounts.key_for(
        CREATOR,
        [
            {**base, "name": "web_session", "value": "session-old"},
            {**base, "name": "a1", "value": "account-stable"},
        ],
    )
    second = publish_accounts.key_for(
        CREATOR,
        [
            {**base, "name": "web_session", "value": "session-new"},
            {**base, "name": "a1", "value": "account-stable"},
        ],
    )

    assert first == second
    assert first.startswith("browser-")


def test_confirm_browser_account_saves_filtered_cookie_snapshot(
    real_settings: None,
) -> None:
    _make_live_session()
    _write_account_snapshot()

    result = publishing.confirm_browser_account(SESSION_ID, CREATOR)

    assert result["account_profile"]
    profile = json.loads(result["account_profile"])
    assert profile["browser_confirmed"] is True
    assert profile["display_name"] == CREATOR
    assert profile["identity_source"] == "creator_browser"
    snapshot = publish_accounts.load_snapshot(profile["cookie_key"])
    assert snapshot is not None
    assert [item["name"] for item in snapshot["cookies"]] == ["web_session", "a1"]


def test_confirmed_browser_account_allows_confirm_without_watch_target(
    real_settings: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    _make_live_session()
    _write_account_snapshot()
    publishing.confirm_browser_account(SESSION_ID, CREATOR)
    started: list[str] = []
    monkeypatch.setattr(
        publishing, "confirm_publish", lambda session_id: started.append(session_id)
    )

    publishing.confirm(
        SESSION_ID, creator_confirmed=True, creator_name=CREATOR
    )

    assert started == [SESSION_ID]


def test_confirm_browser_account_rejects_name_mismatch(real_settings: None) -> None:
    _make_live_session()
    _write_account_snapshot()

    with pytest.raises(publishing.PublishError) as excinfo:
        publishing.confirm_browser_account(SESSION_ID, "另一个人")

    assert "不一致" in str(excinfo.value)


def test_switch_browser_account_clears_previous_confirmation(
    real_settings: None,
) -> None:
    _make_live_session()
    _write_account_snapshot()
    publishing.confirm_browser_account(SESSION_ID, CREATOR)

    switched = publishing.switch_browser_account(SESSION_ID)

    assert switched["status"] == "waiting_login"
    assert switched["account_profile"] == "{}"
    command = json.loads(
        (settings.publish_sessions_dir / SESSION_ID / "command.json").read_text(
            encoding="utf-8"
        )
    )
    assert command["action"] == "switch_account"


def test_workbench_exposes_saved_accounts_without_cookie_values(
    real_settings: None,
) -> None:
    _make_live_session()
    _write_account_snapshot()
    publishing.confirm_browser_account(SESSION_ID, CREATOR)

    from app.services import publish_center

    workbench = publish_center.workbench()

    assert workbench["saved_accounts"]
    account = next(
        item for item in workbench["saved_accounts"] if item["display_name"] == CREATOR
    )
    assert "cookies" not in account
    assert "cookies" not in account


def test_prepare_rejects_unknown_saved_account(real_settings: None) -> None:
    with pytest.raises(publishing.PublishError) as excinfo:
        publishing.prepare(
            1,
            mode="live",
            allow_unbound=True,
            account_key="browser-missing-account",
        )

    assert "不存在" in str(excinfo.value)


def test_prepare_rejects_saved_account_without_cookies(
    real_settings: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """已保存账号不能静默回退到当前浏览器账号。"""
    monkeypatch.setattr(
        publishing.publish_accounts,
        "load_snapshot",
        lambda key: {"key": key, "display_name": CREATOR, "cookies": []},
    )

    with pytest.raises(publishing.PublishError) as excinfo:
        publishing.prepare(
            1,
            mode="live",
            allow_unbound=True,
            account_key="browser-empty-account",
        )

    assert "不完整" in str(excinfo.value)
