from __future__ import annotations

import dataclasses
import io
import json
import uuid
import zipfile

import pytest

from app.config import settings
from app.db import connect, utc_now
from app.services import accounts, agent, content_gate, integrations, publish_center, publisher, publishing

PNG = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06"
    b"\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00"
    b"\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
)


def _make_job() -> dict:
    tag = uuid.uuid4().hex[:8]
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO topic_cards
            (title, audience, user_problem, angle, content_function, score,
             evidence_ids, evidence_mode, knowledge_refs, status, created_at)
            VALUES (?, '测试人群', '测试问题', '测试角度', '教程', 80.0, '[]',
                    'self_experience_required', '[]', 'candidate', ?)
            """,
            (f"选题-发布工作台-{tag}", utc_now()),
        )
        topic_id = cursor.lastrowid
    job = agent.create_job(topic_id)
    return agent.update_job(
        job["id"],
        {
            "selected_title": f"发布工作台测试标题{tag}",
            "body": f"这是一段用于发布工作台测试的正文，包含足够长度与真实语义（{tag}）。",
            "tags": ["修图", "职场"],
            "status": "approved",
        },
    )


def _add_asset(job_id: int) -> None:
    directory = settings.assets_dir / str(job_id)
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "cover.png").write_bytes(PNG)


def test_publish_workbench_exposes_channel_and_jobs(client):
    job = _make_job()
    _add_asset(job["id"])

    response = client.get("/api/publish/workbench")

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["defaults"]["mode"] == "dry_run"
    assert "channel" in body and "blockers" in body["channel"]
    assert body["copy"]["model"] == "bytedance/doubao-seed-2-0-pro"
    matched = [item for item in body["jobs"] if item["id"] == job["id"]]
    assert matched, "工作台没有返回测试任务"
    item = matched[0]
    assert item["title"] == job["selected_title"]
    assert item["tags"] == ["修图", "职场"]
    assert item["image_count"] == 1
    assert item["selectable"] is True


def test_target_reference_only_uses_active_accounts(monkeypatch):
    monkeypatch.setattr(
        accounts,
        "list_watch_targets",
        lambda status=None: [
            {"display_name": "修图阿May", "industry": "修图AIGC", "purpose": "对标结构"},
            {"display_name": "", "industry": "忽略空名", "purpose": ""},
        ],
    )
    assert publish_center._target_reference() == [
        {"name": "修图阿May", "industry": "修图AIGC", "purpose": "对标结构"}
    ]


def test_polish_copy_references_target_accounts(client, monkeypatch):
    job = _make_job()
    seen = {}

    def fake_chat_json(kind, messages, **kwargs):
        seen["prompt"] = messages[-1]["content"]
        return {
            "text": json.dumps(
                {
                    "title": "先看这一步，再决定怎么修",
                    "body": "同一张照片的两版处理放在一起，差别其实在第一步，不用急着套滤镜。",
                    "tags": ["修图", "对比"],
                    "issues": [],
                    "reason": "开头更具体",
                },
                ensure_ascii=False,
            ),
            "raw_usage": {},
        }

    monkeypatch.setattr(integrations, "chat_json", fake_chat_json)
    monkeypatch.setattr(
        accounts,
        "list_watch_targets",
        lambda status=None: [
            {"display_name": "修图阿May", "industry": "修图AIGC", "purpose": "对标结构"}
        ],
    )
    response = client.post(
        f"/api/jobs/{job['id']}/copy/polish",
        json={"goal": "更像朋友分享", "preserve_facts": True},
    )
    assert response.status_code == 200, response.text
    assert "目标参考账号" in seen["prompt"]
    assert "修图阿May" in seen["prompt"]


def test_polish_copy_returns_suggestion_without_overwriting(client, monkeypatch):
    job = _make_job()

    def fake_chat_json(kind, messages, **kwargs):
        assert kind == "llm"
        return {
            "text": json.dumps(
                {
                    "title": "先别急着套滤镜，这一步更影响成片",
                    "body": "我把同一张照片的两版处理放在一起对比，差别其实在第一步。",
                    "tags": ["修图", "对比"],
                    "issues": ["原文略平"],
                    "reason": "换一个更像朋友分享的开头",
                },
                ensure_ascii=False,
            ),
            "raw_usage": {},
        }

    monkeypatch.setattr(integrations, "chat_json", fake_chat_json)
    monkeypatch.setattr(
        integrations,
        "provider_config",
        lambda kind: {"model": "bytedance/doubao-seed-2-1-pro", "configured": True},
    )
    response = client.post(
        f"/api/jobs/{job['id']}/copy/polish",
        json={"goal": "更像朋友分享", "preserve_facts": True},
    )

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["job_id"] == job["id"]
    assert body["model"] == "bytedance/doubao-seed-2-0-pro"
    assert body["suggestion"]["title"] == "先别急着套滤镜，这一步更影响成片"
    assert body["original"]["title"] == job["selected_title"]
    with connect() as conn:
        stored = conn.execute(
            "SELECT selected_title, tags_json FROM content_jobs WHERE id = ?",
            (job["id"],),
        ).fetchone()
    assert stored["selected_title"] == job["selected_title"]
    assert json.loads(stored["tags_json"]) == ["修图", "职场"]


def test_polish_copy_rejects_missing_job(client):
    response = client.post("/api/jobs/999999/copy/polish", json={})
    assert response.status_code in (400, 404)


def test_preview_gate_allows_dry_run_while_publish_disabled(client, monkeypatch):
    job = _make_job()
    _add_asset(job["id"])
    monkeypatch.setattr(
        content_gate,
        "settings",
        dataclasses.replace(content_gate.settings, enable_xhs_publish=False),
    )
    monkeypatch.setattr(
        publisher,
        "publisher_health",
        lambda: {
            "playwright_installed": True,
            "cookie_configured": True,
            "creator_cookie_ready": True,
            "publish_enabled": False,
            "headless": False,
            "channel": "",
            "executable_override": "",
            "sandbox": False,
            "base_url": settings.publish_base_url,
            "safety": {},
        },
    )

    preview = content_gate.evaluate(job["id"], preview=True)
    live = content_gate.evaluate(job["id"], preview=False)

    assert preview["can_publish"] is True
    account_check = [item for item in preview["checks"] if item["code"] == "account_ready"][0]
    assert account_check["status"] == content_gate.PASS
    daily_check = [item for item in preview["checks"] if item["code"] == "daily_limit"][0]
    assert daily_check["status"] == content_gate.PASS
    assert live["can_publish"] is False
    live_account = [item for item in live["checks"] if item["code"] == "account_ready"][0]
    assert live_account["status"] == content_gate.BLOCK


def test_readonly_gray_mode_allows_dry_run_but_rejects_live(monkeypatch):
    monkeypatch.setattr(
        publishing,
        "settings",
        dataclasses.replace(
            publishing.settings, gray_mode="readonly", allow_auto_publish=True
        ),
    )
    with pytest.raises(publishing.PublishError, match="只能演练"):
        publishing.prepare(1, mode="live")


def test_publish_screenshot_only_serves_session_files(client, monkeypatch):
    session_dir = settings.publish_sessions_dir / "shot-test"
    session_dir.mkdir(parents=True, exist_ok=True)
    shot = session_dir / "preview.png"
    shot.write_bytes(PNG)

    monkeypatch.setattr(
        publisher,
        "get_publish_session",
        lambda session_id: {"screenshot_path": str(shot)},
    )
    response = client.get("/api/publish/sessions/shot-test/screenshot")
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"

    outside = settings.data_dir / "outside-shot.png"
    outside.write_bytes(PNG)
    monkeypatch.setattr(
        publisher,
        "get_publish_session",
        lambda session_id: {"screenshot_path": str(outside)},
    )
    response = client.get("/api/publish/sessions/shot-test/screenshot")
    assert response.status_code == 404


def test_screenshot_sync_does_not_downgrade_cancelled_session():
    job = _make_job()
    session_id = f"terminal-sync-{uuid.uuid4().hex[:8]}"
    session_dir = settings.publish_sessions_dir / session_id
    session_dir.mkdir(parents=True, exist_ok=True)
    (session_dir / "status.json").write_text(
        json.dumps(
            {
                "status": "ready_for_confirmation",
                "message": "演练完成",
                "creator_name": "若均",
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    with connect() as conn:
        conn.execute(
            "INSERT INTO publish_sessions"
            " (id, content_job_id, status, created_at, updated_at, mode,"
            "  publish_form, creator_name)"
            " VALUES (?, ?, 'cancelled', ?, ?, 'dry_run', 'image_text', '若均')",
            (session_id, job["id"], utc_now(), utc_now()),
        )
    publisher._sync_worker_status(session_id)
    with connect() as conn:
        row = conn.execute(
            "SELECT status FROM publish_sessions WHERE id = ?", (session_id,)
        ).fetchone()
    assert row["status"] == "cancelled"


def test_image_only_allows_empty_copy_but_requires_image():
    job = _make_job()
    agent.update_job(job["id"], {"selected_title": "", "body": ""})
    gate = content_gate.evaluate(job["id"], publish_form="image_only")
    checks = {item["code"]: item for item in gate["checks"]}
    assert checks["title_length"]["status"] == content_gate.PASS
    assert checks["body_present"]["status"] == content_gate.PASS
    assert checks["image_assets"]["status"] == content_gate.BLOCK

    _add_asset(job["id"])
    gate = content_gate.evaluate(job["id"], publish_form="image_only")
    checks = {item["code"]: item for item in gate["checks"]}
    assert checks["image_assets"]["status"] == content_gate.PASS


def test_video_publish_form_is_rejected(monkeypatch):
    monkeypatch.setattr(
        publishing,
        "settings",
        dataclasses.replace(publishing.settings, allow_auto_publish=True),
    )
    with pytest.raises(publishing.PublishError, match="视频发布尚未支持"):
        publishing.prepare(1, publish_form="video")


def test_confirm_requires_creator_confirmation(monkeypatch):
    monkeypatch.setattr(
        publishing,
        "settings",
        dataclasses.replace(
            publishing.settings,
            publish_base_url="https://www.xiaohongshu.com",
            allow_auto_publish=True,
        ),
    )
    session = {
        "id": "creator-confirm-test",
        "mode": "live",
        "status": "ready_for_confirmation",
        "creator_name": "若均",
        "account_id": "acc-1",
        "can_confirm": True,
    }
    monkeypatch.setattr(publishing, "get_publish_session", lambda _sid: session)
    monkeypatch.setattr(publishing, "account_identity_blockers", lambda _aid: [])
    monkeypatch.setattr(
        publisher,
        "confirm_publish",
        lambda *_args, **_kwargs: pytest.fail("未确认账号时不应提交发布"),
    )

    with pytest.raises(publishing.PublishError, match="确认当前登录账号"):
        publishing.confirm(session["id"], creator_confirmed=False, creator_name="")
    with pytest.raises(publishing.PublishError, match="确认当前登录账号"):
        publishing.confirm(session["id"], creator_confirmed=True, creator_name="别的账号")


def test_auto_publish_defaults_to_safety_mode(client, monkeypatch):
    monkeypatch.setattr(
        publishing,
        "settings",
        dataclasses.replace(publishing.settings, allow_auto_publish=False),
    )
    from app.services import publish_center

    monkeypatch.setattr(
        publish_center,
        "settings",
        dataclasses.replace(publish_center.settings, allow_auto_publish=False),
    )
    body = client.get("/api/publish/workbench").json()
    assert body["safety"]["auto_publish"] is False
    assert body["safety"]["manual_package"] is True
    assert body["defaults"]["mode"] == "dry_run"


def test_live_publish_is_blocked_by_default(monkeypatch):
    job = _make_job()
    monkeypatch.setattr(
        publishing,
        "settings",
        dataclasses.replace(publishing.settings, allow_auto_publish=False),
    )
    with pytest.raises(publishing.PublishError, match="安全模式已关闭自动发布"):
        publishing.prepare(job["id"], mode="live")

    monkeypatch.setattr(
        publishing,
        "get_publish_session",
        lambda _sid: {
            "id": "safety-confirm-test",
            "mode": "live",
            "status": "ready_for_confirmation",
        },
    )
    with pytest.raises(publishing.PublishError, match="安全模式已关闭自动发布"):
        publishing.confirm(
            "safety-confirm-test", creator_confirmed=True, creator_name="若均"
        )


def test_publish_package_contains_images_and_copy(client):
    job = _make_job()
    _add_asset(job["id"])

    response = client.get(f"/api/jobs/{job['id']}/publish-package")

    assert response.status_code == 200, response.text
    assert "attachment" in response.headers.get("content-disposition", "")
    with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
        names = archive.namelist()
        assert any(name.endswith(".png") for name in names)
        copy_text = archive.read("发布文案.txt").decode("utf-8")
        assert job["selected_title"] in copy_text
        note = archive.read("发布说明.txt").decode("utf-8")
        assert "安全模式" in note
