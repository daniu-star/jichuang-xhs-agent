from __future__ import annotations

import io
import json
import uuid
import zipfile
from pathlib import Path

from PIL import Image

from app.config import settings
from app.db import connect
from app.services import agent, asset_sets, ai_label
from app.db import utc_now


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
            (f"素材清单测试-{tag}", utc_now()),
        )
        topic_id = cursor.lastrowid
    job = agent.create_job(topic_id)
    return agent.update_job(
        job["id"],
        {
            "selected_title": f"素材清单标题{tag}",
            "body": f"这是一段用于素材清单测试的正文（{tag}）。",
            "tags": ["修图"],
            "status": "approved",
        },
    )


def _add_files(job_id: int, names: list[str]) -> None:
    directory = settings.assets_dir / str(job_id)
    directory.mkdir(parents=True, exist_ok=True)
    for index, name in enumerate(names):
        image = Image.new("RGB", (320, 400), (90 + index * 10, 120, 150))
        image.save(directory / name)


def _by_name(items: list[dict]) -> dict[str, dict]:
    return {item["name"]: item for item in items}


def test_legacy_backfill_uses_natural_order_and_selects_all(client):
    job = _make_job()
    _add_files(job["id"], ["gen-01-10.png", "gen-01-2.png", "gen-01-1.png"])

    response = client.get(f"/api/jobs/{job['id']}/asset-summary")

    assert response.status_code == 200, response.text
    body = response.json()
    names = [item["name"] for item in body["items"]]
    assert names == ["gen-01-1.png", "gen-01-2.png", "gen-01-10.png"]
    assert body["summary"]["selected_count"] == 3
    assert body["summary"]["cover_asset_id"] == body["items"][0]["id"]
    assert body["summary"]["has_unlabeled"] is True


def test_selection_cover_and_package_only_include_selected(client):
    job = _make_job()
    _add_files(job["id"], ["a.png", "b.png", "c.png"])
    items = _by_name(asset_sets.list_assets(job["id"]))
    ids = [items[name]["id"] for name in ("a.png", "c.png")]

    response = client.patch(
        f"/api/jobs/{job['id']}/assets/selection",
        json={"asset_ids": ids, "cover_asset_id": ids[1]},
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["summary"]["selected_count"] == 2
    assert body["summary"]["cover_asset_id"] == ids[1]
    assert _by_name(body["items"])["b.png"]["selected"] is False

    package = client.get(f"/api/jobs/{job['id']}/publish-package")
    assert package.status_code == 200, package.text
    with zipfile.ZipFile(io.BytesIO(package.content)) as archive:
        names = archive.namelist()
        assert "01_封面.png" in names
        assert "02_图片.png" in names
        assert not any("b.png" in name for name in names)
        manifest = json.loads(archive.read("manifest.json").decode("utf-8"))
        assert [item["is_cover"] for item in manifest["assets"]] == [True, False]
        assert "AI" in manifest["ai_disclosure"]
        assert "AI" in archive.read("发布文案.txt").decode("utf-8")
        assert "AI 标识" in archive.read("发布说明.txt").decode("utf-8")


def test_reorder_puts_cover_first_then_requested_order(client):
    job = _make_job()
    _add_files(job["id"], ["1.png", "2.png", "3.png"])
    items = _by_name(asset_sets.list_assets(job["id"]))
    ids = [items[name]["id"] for name in ("1.png", "2.png", "3.png")]

    asset_sets.update_selection(job["id"], ids, cover_asset_id=ids[0])
    asset_sets.reorder(job["id"], [ids[2], ids[0], ids[1]])

    ordered = [item["name"] for item in asset_sets.list_assets(job["id"])]
    assert ordered == ["3.png", "1.png", "2.png"]
    packaged = asset_sets.package_assets(job["id"])
    assert packaged[0]["id"] == ids[0]
    assert [item["id"] for item in packaged] == [ids[0], ids[2], ids[1]]


def test_delete_cover_falls_back_and_cleanup_removes_unselected(client):
    job = _make_job()
    _add_files(job["id"], ["1.png", "2.png", "3.png"])
    items = _by_name(asset_sets.list_assets(job["id"]))
    asset_sets.update_selection(job["id"], [items["1.png"]["id"], items["2.png"]["id"]], cover_asset_id=items["1.png"]["id"])

    deleted = client.delete(f"/api/jobs/{job['id']}/assets/{items['1.png']['id']}")
    assert deleted.status_code == 200, deleted.text
    summary = deleted.json()["summary"]
    assert summary["cover_asset_id"] == items["2.png"]["id"]
    assert summary["selected_count"] == 1

    cleaned = client.post(f"/api/jobs/{job['id']}/assets/cleanup")
    assert cleaned.status_code == 200, cleaned.text
    assert cleaned.json()["count"] == 1
    assert not (settings.assets_dir / str(job["id"]) / "3.png").exists()


def test_generated_set_replaces_selection_and_ai_label_is_idempotent(client):
    job = _make_job()
    _add_files(job["id"], ["old.png", "gen-new-1.png", "gen-new-2.png"])
    assets = _by_name(asset_sets.list_assets(job["id"]))
    new_items = [assets["gen-new-1.png"], assets["gen-new-2.png"]]

    asset_sets.register_generated(job["id"], new_items, label="AI 分镜 2 张", prompt_hash="abc")
    current = asset_sets.list_assets(job["id"])
    assert [item["name"] for item in current if item["selected"]] == ["gen-new-1.png", "gen-new-2.png"]
    assert asset_sets.summary(job["id"])["selected_count"] == 2
    assert asset_sets.summary(job["id"])["cover_url"].endswith("gen-new-1.png")

    labelled = client.post(f"/api/jobs/{job['id']}/assets/apply-ai-labels")
    assert labelled.status_code == 200, labelled.text
    assert labelled.json()["count"] == 3
    assert all(item["has_ai_label"] for item in labelled.json()["items"])

    again = client.post(f"/api/jobs/{job['id']}/assets/apply-ai-labels")
    assert again.status_code == 200
    assert again.json()["count"] == 0


def test_ai_label_writes_visible_metadata_and_sidecar(tmp_path):
    target = tmp_path / "sample.png"
    Image.new("RGB", (320, 400), (120, 100, 90)).save(target)

    assert ai_label.apply_visible_and_metadata(target) is True
    with Image.open(target) as image:
        assert image.info.get("AIGC") == "AI-generated"
        assert image.info.get("Software") == "即创 AI"
    assert (tmp_path / "sample.png.ai.json").exists()
    assert ai_label.apply_visible_and_metadata(target) is True
