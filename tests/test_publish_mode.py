"""发布形态验收：文字配图（默认）与自有图片素材上传。

任务书 4.3 要求检查图片数量/格式/体积、4.6.2 要求保存图片素材、
4.6.3 要求拦截「无素材」。这里把「没有图片」从含糊的 warn 改成按形态判定，
并在本地模拟站点上验证图片确实被提交给了页面。
"""
from __future__ import annotations

import json
import uuid
from pathlib import Path

import pytest

from app.config import settings
from app.db import connect, utc_now
from app.services import agent, content_gate, publishing
from sandbox import sandbox_publish, wait_status

TERMINAL = set(content_gate.FINISHED_SESSION_STATUSES)


def _png_bytes(side: int = 96) -> bytes:
    """造一张真实尺寸的 PNG（96×96，更接近真实素材，也便于按像素做内容校验）。"""
    from io import BytesIO

    from PIL import Image

    buffer = BytesIO()
    Image.new("RGB", (side, side), (238, 238, 238)).save(buffer, format="PNG")
    return buffer.getvalue()


PNG = _png_bytes()


def _make_job(title: str, body: str, *, mode: str = "text_image") -> dict:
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
        job["id"],
        {
            "selected_title": title,
            "body": body,
            "status": "approved",
            "publish_mode": mode,
        },
    )


def _add_asset(job_id: int, name: str = "cover.png", payload: bytes = PNG) -> Path:
    directory = settings.assets_dir / str(job_id)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / name
    path.write_bytes(payload)
    return path


def _check(gate: dict, code: str) -> dict:
    return next(item for item in gate["checks"] if item["code"] == code)


# --- 闸门：按发布形态判定 ---------------------------------------------------


def test_default_mode_is_text_image():
    job = _make_job("默认形态标题", "这是默认发布形态的正文，用于确认默认走文字配图。")
    assert job["publish_mode"] == "text_image"
    gate = content_gate.evaluate(job["id"])
    assert gate["publish_mode"] == "text_image"
    assert _check(gate, "image_assets")["status"] == "pass"
    assert "文字配图" in _check(gate, "image_assets")["detail"]


def test_image_mode_blocks_without_assets():
    job = _make_job(
        "缺图标题", "这是缺少图片素材的正文，用来确认上传形态会被闸门拦下。", mode="image_text"
    )
    gate = content_gate.evaluate(job["id"])
    image_check = _check(gate, "image_assets")
    assert image_check["status"] == "block"
    assert "没有可用图片素材" in image_check["detail"]
    assert gate["can_publish"] is False


def test_image_mode_passes_with_assets():
    job = _make_job(
        "有图标题", "这是带图片素材的正文，用来确认上传形态可以发布。", mode="image_text"
    )
    _add_asset(job["id"])
    gate = content_gate.evaluate(job["id"])
    image_check = _check(gate, "image_assets")
    assert image_check["status"] == "pass"
    assert "1 张" in image_check["detail"]


def test_video_assets_are_blocked_explicitly():
    job = _make_job("视频标题", "这是带视频素材的正文，用来确认视频发布会被明确拒绝。")
    _add_asset(job["id"], name="clip.mp4", payload=b"\x00" * 64)
    gate = content_gate.evaluate(job["id"])
    video_check = _check(gate, "video_assets")
    assert video_check["status"] == "block"
    assert "不支持视频发布" in video_check["detail"]
    assert gate["can_publish"] is False


def test_invalid_mode_is_rejected():
    job = _make_job("非法形态标题", "这是用于验证非法发布形态被拒绝的正文内容。")
    with pytest.raises(ValueError, match="发布形态"):
        agent.update_job(job["id"], {"publish_mode": "video_only"})


def test_gate_version_records_mode_support():
    assert content_gate.GATE_VERSION == "publish-gate-v1.1"


# --- 沙盒：图片确实被上传 ---------------------------------------------------


@pytest.fixture(scope="module")
def sandbox():
    with sandbox_publish("publish_mode_mock_log.jsonl") as server:
        yield server


def test_image_mode_uploads_assets_and_publishes(sandbox):
    tag = uuid.uuid4().hex[:8]
    job = _make_job(
        f"图片素材发布{tag}",
        f"这是图片素材发布的正文（{tag}），用于确认上传链路把图片交给了页面。",
        mode="image_text",
    )
    asset = _add_asset(job["id"], name=f"cover-{tag}.png")

    session = publishing.prepare(job["id"])
    session_id = session["id"]
    state = wait_status(session_id, TERMINAL | {"ready_for_confirmation"})
    if state["status"] == "ready_for_confirmation":
        (settings.publish_sessions_dir / session_id / "command.json").write_text(
            json.dumps({"action": "publish", "nonce": tag}), encoding="utf-8"
        )
        state = wait_status(session_id, TERMINAL)

    detail = publishing.session_detail(session_id)
    actions = detail["actions"]
    upload = [item for item in actions if item["action"] == "upload_images"]
    assert upload, f"没有上传动作：{[item['action'] for item in actions]}"
    assert upload[0]["ok"] is True

    assert state["status"] == "published", state["message"]
    payload = json.loads(
        (settings.publish_sessions_dir / session_id / "payload.json").read_text(encoding="utf-8")
    )
    assert payload["publish_mode"] == "image_text"
    # list_assets 可能返回 8.3 短路径，按文件名比较更稳妥
    assert [Path(item).name for item in payload["images"]] == [asset.name]
    # 图片素材路径不应再点击「文字配图」或「生成图片」
    stages = {item["stage"] for item in actions}
    assert "click_text_with_image" not in stages
    assert "click_generate_image" not in stages


def test_text_mode_still_uses_generated_images(sandbox):
    tag = uuid.uuid4().hex[:8]
    job = _make_job(
        f"文字配图发布{tag}",
        f"这是文字配图的正文（{tag}），用于确认默认形态没有回归。",
    )
    session = publishing.prepare(job["id"])
    session_id = session["id"]
    state = wait_status(session_id, TERMINAL | {"ready_for_confirmation"})
    if state["status"] == "ready_for_confirmation":
        (settings.publish_sessions_dir / session_id / "command.json").write_text(
            json.dumps({"action": "publish", "nonce": tag}), encoding="utf-8"
        )
        state = wait_status(session_id, TERMINAL)

    detail = publishing.session_detail(session_id)
    stages = {item["stage"] for item in detail["actions"]}
    assert "click_text_with_image" in stages
    assert state["status"] == "published", state["message"]
