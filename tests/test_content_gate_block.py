"""R12-4：发布闸门 BLOCK 分支的结构化断言（旧套件只断言 400/blocked）。

覆盖 ``app/services/content_gate.py`` 里逐条列出的拦截原因，断言到
``code`` / ``status`` / ``detail`` / ``blocking`` 归属，而不是只看「被拦了」：

- 标题空（纯图免）、正文空（纯图免）
- 素材文件缺失：``MissingAssetFiles`` 异常 + preview 下的 ``asset_files`` BLOCK
- 图片超过上限、超过体积上限
- 未知类型素材 \ 视频（当前版本不支持视频发布）
- 版权：音乐未确认商用授权 \ 仅供趋势参考
- 内容边界命中
- 账号未就绪：Playwright 未安装 \ 发布通道关闭

同时锁住「结构化补救字段」契约：``action``/``allowed_actions`` 目前只允许出现在
``asset_manifest`` 上（素材清单读取失败可重试），其它 BLOCK 项不得偷偷新增未约定字段，
避免前端解析到一半的兜底按钮。
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.config import settings
from app.db import connect, utc_now
from app.services import agent, asset_sets, content_gate, publisher

BODY = "这是一段用于发布闸门分支测试的正文内容，长度足够，不涉及医疗与绝对化表述。"
TITLE = "闸门分支测试"
_STRUCTURED_ACTIONS = {"asset_manifest"}


def _make_job(title: str = TITLE, body: str = BODY) -> dict:
    """创建一个内容任务并写入标题/正文（与 tests/test_gate_asset_manifest.py 同构）。"""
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
    return agent.update_job(job["id"], {"selected_title": title, "body": body})


def _patch_generation_packet(job_id: int, packet: dict) -> None:
    with connect() as conn:
        conn.execute(
            "UPDATE content_jobs SET generation_packet = ? WHERE id = ?",
            (json.dumps(packet, ensure_ascii=False), job_id),
        )


def _assets_dir(job_id: int) -> Path:
    path = settings.assets_dir / str(job_id)
    path.mkdir(parents=True, exist_ok=True)
    return path


def _write_asset(job_id: int, name: str, payload: bytes = b"fake-image-bytes") -> Path:
    path = _assets_dir(job_id) / name
    path.write_bytes(payload)
    return path


def _selected(*paths: Path) -> list[dict]:
    return [{"path": str(path)} for path in paths]


def _blocking(gate: dict, code: str) -> dict:
    items = [item for item in gate["blocking"] if item.get("code") == code]
    assert items, f"未找到 {code} 拦截项，实际 blocking={[item.get('code') for item in gate['blocking']]}"
    return items[0]


def test_empty_title_blocks() -> None:
    job = _make_job(title="")
    gate = content_gate.evaluate(job["id"])

    assert gate["blocked"] is True
    assert gate["can_publish"] is False
    item = _blocking(gate, "title_length")
    assert item["status"] == content_gate.BLOCK
    assert item["detail"] == "标题为空"


def test_empty_title_is_allowed_for_image_only() -> None:
    job = _make_job(title="")
    gate = content_gate.evaluate(job["id"], publish_form="image_only")

    title_item = next(item for item in gate["checks"] if item["code"] == "title_length")
    assert title_item["status"] == content_gate.PASS
    assert "title_length" not in [item["code"] for item in gate["blocking"]]


def test_empty_body_blocks() -> None:
    job = _make_job(body="")
    gate = content_gate.evaluate(job["id"])

    item = _blocking(gate, "body_present")
    assert item["status"] == content_gate.BLOCK
    assert item["detail"] == "正文为空"


def test_empty_body_is_allowed_for_image_only() -> None:
    job = _make_job(body="")
    gate = content_gate.evaluate(job["id"], publish_form="image_only")

    body_item = next(item for item in gate["checks"] if item["code"] == "body_present")
    assert body_item["status"] == content_gate.PASS
    assert "body_present" not in [item["code"] for item in gate["blocking"]]


def test_missing_asset_file_raises_dedicated_exception(monkeypatch) -> None:
    """素材行还在、文件被手工删掉：必须抛 MissingAssetFiles（接口层可回 409/422）。"""
    job = _make_job()
    missing = _assets_dir(job["id"]) / "gone.png"
    monkeypatch.setattr(asset_sets, "package_assets", lambda *a, **k: _selected(missing))

    with pytest.raises(content_gate.MissingAssetFiles) as excinfo:
        content_gate.evaluate(job["id"])
    assert "gone.png" in str(excinfo.value)
    assert "重新生成或替换" in str(excinfo.value)


def test_missing_asset_file_preview_returns_block(monkeypatch) -> None:
    """演练预览不抛异常，但同样返回可审计的 asset_files BLOCK。"""
    job = _make_job()
    missing = _assets_dir(job["id"]) / "gone.png"
    monkeypatch.setattr(asset_sets, "package_assets", lambda *a, **k: _selected(missing))

    gate = content_gate.evaluate(job["id"], preview=True)

    item = _blocking(gate, "asset_files")
    assert item["status"] == content_gate.BLOCK
    assert "gone.png" in item["detail"]
    assert "asset_manifest" not in [entry["code"] for entry in gate["blocking"]]


def test_too_many_images_blocks(monkeypatch) -> None:
    job = _make_job()
    paths = [_write_asset(job["id"], f"pic-{index}.png") for index in range(content_gate.MAX_IMAGES + 1)]
    monkeypatch.setattr(asset_sets, "package_assets", lambda *a, **k: _selected(*paths))

    gate = content_gate.evaluate(job["id"])

    item = _blocking(gate, "image_assets")
    assert item["status"] == content_gate.BLOCK
    assert f"超过上限 {content_gate.MAX_IMAGES}" in item["detail"]


def test_oversized_image_blocks(monkeypatch) -> None:
    job = _make_job()
    picture = _write_asset(job["id"], "huge.png")
    monkeypatch.setattr(asset_sets, "package_assets", lambda *a, **k: _selected(picture))
    monkeypatch.setattr(content_gate, "_safe_size", lambda path: content_gate.IMAGE_MAX_BYTES + 1)

    gate = content_gate.evaluate(job["id"])

    item = _blocking(gate, "image_assets")
    assert item["status"] == content_gate.BLOCK
    assert "超过体积上限" in item["detail"]
    assert "huge.png" in item["detail"]


def test_unknown_asset_type_blocks() -> None:
    """素材目录里的非图片/视频文件必须明确拦截，不能当成没有素材放行。"""
    job = _make_job()
    _write_asset(job["id"], "notes.txt")

    gate = content_gate.evaluate(job["id"], publish_form="text_image")

    item = _blocking(gate, "unknown_assets")
    assert item["status"] == content_gate.BLOCK
    assert "notes.txt" in item["detail"]


def test_video_asset_is_blocked_as_unsupported() -> None:
    job = _make_job()
    _write_asset(job["id"], "clip.mp4")

    gate = content_gate.evaluate(job["id"])

    item = _blocking(gate, "video_assets")
    assert item["status"] == content_gate.BLOCK
    assert "不支持视频发布" in item["detail"]


def test_image_only_without_images_blocks() -> None:
    job = _make_job()
    gate = content_gate.evaluate(job["id"], publish_form="image_only")

    item = _blocking(gate, "image_assets")
    assert "没有可用图片素材" in item["detail"]


def test_copyright_blocks_unconfirmed_music() -> None:
    job = _make_job()
    _patch_generation_packet(job["id"], {"music": "bgm.mp3", "rights": {}})

    gate = content_gate.evaluate(job["id"])

    item = _blocking(gate, "copyright")
    assert item["status"] == content_gate.BLOCK
    assert item["detail"] == "素材含未确认授权的音乐"


def test_copyright_blocks_trend_reference_only_text() -> None:
    job = _make_job()
    _patch_generation_packet(job["id"], {"rights": {"trend_reference_only": True}})

    gate = content_gate.evaluate(job["id"])

    item = _blocking(gate, "copyright")
    assert item["detail"] == "素材版权标记为仅供趋势参考，不可商用"


def test_content_boundary_blocks(monkeypatch) -> None:
    job = _make_job(title="边界词测试", body=f"{BODY}这里包含违禁词。")
    monkeypatch.setattr(
        content_gate,
        "_profile",
        lambda: {"content_boundaries": "禁止：违禁词、不要：绝对化"},
    )

    gate = content_gate.evaluate(job["id"])

    item = _blocking(gate, "content_boundary")
    assert item["status"] == content_gate.BLOCK
    assert "违禁词" in item["detail"]


def test_account_ready_blocks_when_playwright_missing(monkeypatch) -> None:
    job = _make_job()
    monkeypatch.setattr(
        publisher,
        "publisher_health",
        lambda: {
            "playwright_installed": False,
            "sandbox": True,
            "creator_cookie_ready": True,
            "publish_enabled": True,
        },
    )

    gate = content_gate.evaluate(job["id"])

    item = _blocking(gate, "account_ready")
    assert item["detail"] == "Playwright 未安装"


def test_account_ready_blocks_when_publish_disabled(monkeypatch) -> None:
    job = _make_job()
    monkeypatch.setattr(
        publisher,
        "publisher_health",
        lambda: {
            "playwright_installed": True,
            "sandbox": True,
            "creator_cookie_ready": True,
            "publish_enabled": False,
        },
    )

    gate = content_gate.evaluate(job["id"])

    item = _blocking(gate, "account_ready")
    assert item["detail"] == "ENABLE_XHS_PUBLISH=false，发布通道关闭"


def test_preview_skips_publish_disabled_block(monkeypatch) -> None:
    """演练只验证能力，不因为「发布通道关闭」被拦（否则永远演练不了）。"""
    job = _make_job()
    monkeypatch.setattr(
        publisher,
        "publisher_health",
        lambda: {
            "playwright_installed": True,
            "sandbox": True,
            "creator_cookie_ready": True,
            "publish_enabled": False,
        },
    )

    gate = content_gate.evaluate(job["id"], preview=True)

    account_item = next(item for item in gate["checks"] if item["code"] == "account_ready")
    assert account_item["status"] == content_gate.PASS


def test_blocking_item_structure_contract(monkeypatch) -> None:
    """拦截项字段契约：必备四字段，补救动作只允许出现在约定 code 上。"""
    job = _make_job(title="", body="")
    _write_asset(job["id"], "notes.txt")
    monkeypatch.setattr(
        asset_sets,
        "package_assets",
        lambda *a, **k: (_ for _ in ()).throw(PermissionError("permission denied")),
    )

    gate = content_gate.evaluate(job["id"], preview=True)

    codes = {item["code"] for item in gate["blocking"]}
    assert {"title_length", "body_present", "asset_manifest", "unknown_assets"} <= codes
    for item in gate["blocking"]:
        assert {"code", "label", "status", "detail"} <= set(item)
        assert item["status"] == content_gate.BLOCK
        assert isinstance(item["detail"], str) and item["detail"]
        extra = set(item) - {"code", "label", "status", "detail", "action", "allowed_actions"}
        assert not extra, f"{item['code']} 出现未约定的结构化字段：{sorted(extra)}"
        if item["code"] in _STRUCTURED_ACTIONS:
            assert item["action"] == "retry"
            assert item["allowed_actions"] == ["retry"]
        else:
            assert "action" not in item
            assert "allowed_actions" not in item
