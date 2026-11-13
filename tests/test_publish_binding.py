"""V2-1-02：发布会话目标账号绑定（真实发布必须有身份就绪的账号）。

对应《优化任务V2.0.md》4.2 P1-02 与 7.阶段1 任务 V2-1-02。

本文件只验证「绑定契约」本身，不启动浏览器：
- 沙盒模式允许不绑定账号（本地演练），但必须如实记录 bound=False；
- 非沙盒模式必须绑定账号且身份就绪（有平台用户 ID + verified/resolved）；
- 会话创建时把账号快照写入 `publish_sessions.account_profile`；
- 确认发布时有会话级兜底，未绑定账号的会话不会被确认、不会启动 worker。
"""
from __future__ import annotations

import dataclasses
import json
from typing import Any, Callable

import pytest

from app.config import settings
from app.db import connect, utc_now
from app.services import publishing
from app.services import accounts

PLATFORM_ID = "5f3a1b2c4d5e6f708192a3b4"


# --- 夹具 -----------------------------------------------------------------


def _make_job(title: str, body: str) -> dict[str, Any]:
    """建一个能通过闸门的普通内容任务（不依赖真实账号）。"""
    from app.services import agent

    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO topic_cards
            (title, audience, user_problem, angle, content_function, score,
             evidence_ids, evidence_mode, knowledge_refs, status, created_at)
            VALUES (?, '测试人群', '测试问题', '测试角度', '教程', 80.0, '[]',
                    'self_experience_required', '[]', 'candidate', ?)
            """,
            (f"选题-{title}", utc_now()),
        )
        topic_id = cursor.lastrowid
    job = agent.create_job(topic_id)
    return agent.update_job(
        job["id"], {"selected_title": title, "body": body, "status": "approved"}
    )


def _create_target(account_id: str, *, platform_user_id: str = "", source_url: str = "") -> dict[str, Any]:
    """建一个目标账号；不传 platform_user_id 时身份一定是未就绪状态。"""
    return accounts.create_watch_target(
        {
            "account_id": account_id,
            "display_name": account_id,
            "platform_user_id": platform_user_id,
            "source_url": source_url,
            "purpose": "对标学习",
            "industry": "美妆",
            "refresh_policy": "manual",
        }
    )


# `sandbox_publish` 是 Settings 的计算属性（看 publish_base_url 是不是小红书域名），
# 因此这里通过 base_url 控制模式，而不是直接改沙盒开关。
SANDBOX_BASE_URL = "http://127.0.0.1:8899"
REAL_BASE_URL = "https://www.xiaohongshu.com"


def _use_settings(monkeypatch: pytest.MonkeyPatch, publish_base_url: str) -> None:
    """把指定 base_url 的设置注入所有持有 settings 引用的模块。

    `content_gate` / `publisher` 在导入时各自绑定了 settings 对象，
    只改 `publishing.settings` 不会改变闸门与发布器的沙盒判定。
    """
    from app.services import content_gate, publisher

    fake = dataclasses.replace(settings, publish_base_url=publish_base_url, gray_mode="publish")
    for module in (publishing, content_gate, publisher):
        if hasattr(module, "settings"):
            monkeypatch.setattr(module, "settings", fake)


@pytest.fixture(autouse=True)
def _clean_publish_state() -> None:
    """发布会话与任务锁是会话级共享的，用例前后都清理，避免“已有进行中会话”互相阻塞。"""
    from app.db import connect as _connect

    def _clear() -> None:
        with _connect() as conn:
            conn.execute("PRAGMA foreign_keys = OFF")
            conn.execute("DELETE FROM publish_outcomes")
            conn.execute("DELETE FROM publish_recovery_tasks")
            conn.execute("DELETE FROM publish_sessions")
            conn.execute("DELETE FROM task_locks")
            conn.execute("PRAGMA foreign_keys = ON")

    _clear()
    yield
    _clear()


@pytest.fixture
def sandbox_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    """沙盒模式：允许不绑定账号，不连接真实站点。"""
    _use_settings(monkeypatch, SANDBOX_BASE_URL)
    assert publishing.settings.sandbox_publish is True


@pytest.fixture
def real_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    """非沙盒模式：必须绑定身份就绪的账号。"""
    _use_settings(monkeypatch, REAL_BASE_URL)
    assert publishing.settings.sandbox_publish is False


# --- 绑定判定单元测试 -----------------------------------------------------


def test_unbound_allowed_in_sandbox_but_recorded_as_unbound(sandbox_settings: None) -> None:
    binding = publishing.resolve_publish_account("")
    assert binding["bound"] is False
    assert binding["account_id"] == ""
    assert binding["sandbox"] is True
    assert "沙盒" in binding["reason"]


def test_unbound_rejected_for_real_publish(real_settings: None) -> None:
    with pytest.raises(publishing.PublishError) as excinfo:
        publishing.resolve_publish_account("")
    assert "必须绑定目标账号" in str(excinfo.value)


def test_real_publish_rejects_account_without_platform_id(real_settings: None) -> None:
    _create_target("acc-no-pid")
    with pytest.raises(publishing.PublishError) as excinfo:
        publishing.resolve_publish_account("acc-no-pid")
    message = str(excinfo.value)
    assert "身份未就绪" in message
    assert "平台用户 ID" in message


def test_real_publish_rejects_unknown_account(real_settings: None) -> None:
    with pytest.raises(publishing.PublishError) as excinfo:
        publishing.resolve_publish_account("acc-not-exist")
    assert "身份未就绪" in str(excinfo.value)


def test_real_publish_rejects_paused_account(real_settings: None) -> None:
    _create_target("acc-paused", platform_user_id="6a4b2c3d4e5f60718293a4b5")
    accounts.pause_watch_target("acc-paused", reason="人工暂停")
    with pytest.raises(publishing.PublishError) as excinfo:
        publishing.resolve_publish_account("acc-paused")
    assert "不能发布" in str(excinfo.value)


def test_identity_blockers_are_reported_for_unverified_account() -> None:
    _create_target("acc-blocker")
    blockers = publishing.account_identity_blockers("acc-blocker")
    assert any("平台用户 ID" in item for item in blockers)
    assert publishing.account_identity_blockers("acc-not-exist")


def test_resolved_account_has_no_blockers() -> None:
    _create_target("acc-ready", source_url=f"https://www.xiaohongshu.com/user/profile/{PLATFORM_ID}")
    assert publishing.account_identity_blockers("acc-ready") == []
    binding = publishing.resolve_publish_account("acc-ready")
    assert binding["bound"] is True
    assert binding["blockers"] == []


# --- 会话级契约 -----------------------------------------------------------


def test_sandbox_prepare_records_binding_and_profile(
    sandbox_settings: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """沙盒 prepare：允许不绑定，但返回结构必须明确写出 bound=False。"""
    job = _make_job("绑定契约沙盒", "正文内容" * 40)
    monkeypatch.setattr(publishing, "slot_status", lambda: {"allowed": True, "reason": ""})
    session = publishing.prepare(job["id"], account_id="")
    assert session["account_binding"]["bound"] is False
    assert session["account_binding"]["account_id"] == ""
    with connect() as conn:
        row = conn.execute(
            "SELECT account_id, account_profile FROM publish_sessions WHERE id = ?",
            (session["id"],),
        ).fetchone()
    assert row["account_id"] == ""
    assert row["account_profile"] in ("", None)


def test_prepare_writes_account_profile_snapshot(
    sandbox_settings: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """绑定账号的会话要留下账号快照，便于事后核对“这条内容当时发给了谁”。"""
    # 同一平台 ID 只能绑一个内部账号，这里用独立的 ID 避免与其它用例冲突。
    _create_target(
        "acc-snap",
        source_url="https://www.xiaohongshu.com/user/profile/7b5c3d4e5f6071829304b5c6",
    )
    job = _make_job("绑定契约快照", "正文内容" * 40)
    monkeypatch.setattr(publishing, "slot_status", lambda: {"allowed": True, "reason": ""})
    session = publishing.prepare(job["id"], account_id="acc-snap")
    binding = session["account_binding"]
    assert binding["bound"] is True
    assert binding["profile"]["platform_user_id"] == "7b5c3d4e5f6071829304b5c6"
    with connect() as conn:
        row = conn.execute(
            "SELECT account_id, account_profile FROM publish_sessions WHERE id = ?",
            (session["id"],),
        ).fetchone()
    assert row["account_id"] == "acc-snap"
    profile = json.loads(row["account_profile"])
    assert profile["platform_user_id"] == "7b5c3d4e5f6071829304b5c6"
    assert profile["identity_status"] == "resolved"
    assert profile["captured_at"]


def test_confirm_refuses_unbound_session_for_real_publish(
    real_settings: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """会话级兜底：未绑定账号的会话不允许被确认发布，且不会启动 worker。"""
    job = _make_job("未绑定会话", "正文内容" * 40)
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO publish_sessions
            (id, content_job_id, status, content_hash, created_at, updated_at)
            VALUES ('sess-unbound', ?, 'ready_for_confirmation', 'hash', ?, ?)
            """,
            (job["id"], utc_now(), utc_now()),
        )
    started: list[str] = []

    def fake_confirm(session_id: str) -> dict[str, Any]:
        started.append(session_id)
        return {"id": session_id}

    monkeypatch.setattr(publishing, "confirm_publish", fake_confirm)
    with pytest.raises(publishing.PublishError) as excinfo:
        publishing.confirm("sess-unbound")
    assert "未绑定目标账号" in str(excinfo.value)
    assert started == []


def test_confirm_refuses_unverified_account_for_real_publish(
    real_settings: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """会话绑定的账号若身份未就绪，确认发布同样被拒绝（不启动 worker）。"""
    _create_target("acc-unverified")
    job = _make_job("未验证账号会话", "正文内容" * 40)
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO publish_sessions
            (id, content_job_id, status, content_hash, account_id, created_at, updated_at)
            VALUES ('sess-unverified', ?, 'ready_for_confirmation', 'hash',
                    'acc-unverified', ?, ?)
            """,
            (job["id"], utc_now(), utc_now()),
        )
    started: list[str] = []
    monkeypatch.setattr(
        publishing, "confirm_publish", lambda session_id: started.append(session_id)
    )
    with pytest.raises(publishing.PublishError) as excinfo:
        publishing.confirm("sess-unverified")
    assert "身份未就绪" in str(excinfo.value)
    assert started == []
