from __future__ import annotations

import json
import uuid

from app.config import settings
from app.db import connect, utc_now
from app.services import agent, asset_sets, image_quality, visual_summary

PNG = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x02\x00\x00\x00\x02\x08\x06"
    b"\x00\x00\x00r\xb6\x0d\x24\x00\x00\x00\x0bIDATx\x9cc\xf8\xff\xff?\x00\x05"
    b"\xfe\x02\xfe\xa7\x35\x81\x84\x00\x00\x00\x00IEND\xaeB`\x82"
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
            (f"阶段三质量测试-{tag}", utc_now()),
        )
        topic_id = cursor.lastrowid
    job = agent.create_job(topic_id)
    return agent.update_job(
        job["id"],
        {
            "selected_title": "修图前后对比，先看皮肤质感",
            "body": "先看修前修后的皮肤质感和五官变化，再决定要不要调。重点是自然。",
            "tags": ["修图"],
            "status": "approved",
        },
    )


def _save_image(job_id: int, name: str = "gen-test.png") -> str:
    directory = settings.assets_dir / str(job_id)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / name
    path.write_bytes(PNG)
    return str(path)


def test_note_summaries_and_style_dna_group_by_signal():
    items = [
        {
            "signal_id": 1,
            "title": "第一篇",
            "image_index": 1,
            "image_total": 2,
            "sequence_role": "封面",
            "subject": "人物在桌前",
            "layout": "居中大字",
            "medium": "实拍",
            "colors": "暖白",
            "borrowable": "标题压在上方",
            "avoid": "不要堆字",
        },
        {
            "signal_id": 1,
            "title": "第一篇",
            "image_index": 2,
            "image_total": 2,
            "sequence_role": "结果",
            "subject": "低头看手机",
            "layout": "左右对比",
            "medium": "实拍",
            "colors": "暖白",
            "borrowable": "结果放第二张",
            "avoid": "不要正面自拍",
        },
        {
            "signal_id": 2,
            "title": "第二篇",
            "image_index": 1,
            "image_total": 1,
            "sequence_role": "封面",
            "subject": "工作台",
            "layout": "无字",
            "medium": "实拍",
            "colors": "木色",
            "borrowable": "留白",
            "avoid": "不要杂乱",
        },
    ]
    covers = [
        {"signal": {"id": 1}, "url": "u1", "image_total": 2},
        {"signal": {"id": 2}, "url": "u2", "image_total": 1},
    ]

    notes = visual_summary._note_summaries(items, covers, {"visual_style": "实拍质感"})
    dna = visual_summary._style_dna(items, {"visual_style": "实拍质感"})

    assert len(notes) == 2
    assert notes[0]["signal_id"] == 1
    assert notes[0]["image_count"] == 2
    assert [row["role"] for row in notes[0]["sequence"]] == ["封面", "结果"]
    assert notes[1]["signal_id"] == 2
    assert dna["visual_style"] == "实拍质感"
    assert dna["sequence_pattern"] == "封面 → 结果"
    assert "实拍" in dna["medium"]


def test_quality_parse_clamps_and_averages():
    quality = image_quality._parse(
        json.dumps(
            {
                "role_fit": 90,
                "realism": 50,
                "text_accuracy": 100,
                "no_repeat_selfie": 80,
                "no_fake_ui": 70,
                "issues": ["皮肤偏塑料"],
                "summary": "结果图但真实感不足",
            }
        )
    )

    assert quality["score"] == 78
    assert quality["issues"] == ["皮肤偏塑料"]
    assert quality["no_fake_ui"] == 70


def test_regenerate_and_quality_routes(client, monkeypatch):
    from app import main as main_module
    from app.services import image_set

    job = _make_job()
    job_id = int(job["id"])
    path = _save_image(job_id)

    def fake_build(job_id: int, count: int, style: str = "", refresh: bool = False):
        return {
            "plan": {
                "count": 3,
                "style_bible": {"visual_style": "实拍质感", "consistency": "同一人物"},
                "images": [
                    {
                        "index": 1,
                        "role": "cover",
                        "role_label": "封面",
                        "subject": "人物在桌前看手机",
                        "text": "先看皮肤质感",
                    }
                ],
            }
        }

    def fake_generate(*args, **kwargs):
        return [
            {
                "path": path,
                "name": "gen-test.png",
                "model": "openai/gpt-image-2.5-sunburst",
                "url": f"/api/jobs/{job_id}/assets/gen-test.png",
            }
        ]

    monkeypatch.setattr(main_module.image_set, "build_set", fake_build)
    monkeypatch.setattr(main_module.integrations, "generate_images", fake_generate)
    monkeypatch.setattr(image_set, "build_set", fake_build)

    response = client.post(
        f"/api/jobs/{job_id}/images/regenerate",
        json={"index": 1, "count": 3, "role": "cover"},
    )
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["asset"]["role"] == "cover"
    assert data["asset"]["selected"] is True
    assert data["asset"]["is_cover"] is True
    assert data["asset"]["generation_ms"] >= 0
    assert data["model"] == "openai/gpt-image-2.5-sunburst"
    asset_id = int(data["asset"]["id"])

    monkeypatch.setattr(
        image_quality.integrations,
        "analyze_image",
        lambda *args, **kwargs: {
            "analysis": json.dumps(
                {
                    "role_fit": 90,
                    "realism": 80,
                    "text_accuracy": 100,
                    "no_repeat_selfie": 90,
                    "no_fake_ui": 100,
                    "issues": [],
                    "summary": "符合封面角色",
                }
            )
        },
    )
    evaluated = client.post(f"/api/jobs/{job_id}/assets/{asset_id}/evaluate")
    assert evaluated.status_code == 200, evaluated.text
    assert evaluated.json()["quality"]["score"] == 92

    manual = client.patch(
        f"/api/jobs/{job_id}/assets/{asset_id}/quality",
        json={"manual_score": 8},
    )
    assert manual.status_code == 200, manual.text
    assert manual.json()["manual_score"] == 8
    assert manual.json()["quality_score"] == 92


def test_schema_has_generation_quality_columns():
    with connect() as conn:
        columns = {
            row["name"]
            for row in conn.execute("PRAGMA table_info(content_assets)").fetchall()
        }
    assert {"generation_ms", "quality_score", "quality_json", "manual_score"} <= columns
