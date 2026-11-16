from __future__ import annotations

import uuid

from app import main as main_module
from app.db import connect, utc_now
from app.services import agent, image_direction, image_set, visual_summary


def _make_job(title: str = "把脸P成自己喜欢的样子，真的不用怕太假") -> dict:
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
            (f"选题-配图组-{tag}", utc_now()),
        )
        topic_id = cursor.lastrowid
    job = agent.create_job(topic_id)
    return agent.update_job(
        job["id"],
        {
            "selected_title": title,
            "body": "先看修前修后的皮肤质感和五官变化，再决定要不要调。重点是自然，不要磨成塑料脸。",
            "tags": ["修图", "登记照"],
            "status": "approved",
        },
    )


def _patch_base(monkeypatch, job: dict) -> None:
    monkeypatch.setattr(image_set, "get_job", lambda _job_id: job)
    monkeypatch.setattr(image_set, "account_context", lambda: {"visual_style": "实拍质感"})
    monkeypatch.setattr(
        image_set.visual_summary,
        "latest_summary",
        lambda: {"run_id": "run-image-set", "summary": {"common_patterns": ["实拍、自然光"]}},
    )
    monkeypatch.setattr(image_set.visual_summary, "prompt_context", lambda: "实拍：自然光；动漫：二次元少女")
    monkeypatch.setattr(image_direction, "cached_direction", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(
        image_direction,
        "rules_brief",
        lambda *_args, **_kwargs: {
            "read": "修前修后对比",
            "angle": "自然变美",
            "subject": "年轻女性在手机屏幕前看修图前后",
            "scene": "明亮的室内化妆台",
            "composition": "半身近景，手机在画面下方",
            "colors": "暖白、浅粉、木色",
            "must_include": ["修前修后对比"],
            "avoid": ["过度磨皮"],
            "image_prompt": "文案标题：把脸P成自己喜欢的样子。画面主体：年轻女性看手机。",
        },
    )


def test_build_set_has_roles_and_unique_prompts(monkeypatch):
    job = _make_job()
    _patch_base(monkeypatch, job)

    result = image_set.build_set(job["id"], 9, refresh=True, style="实拍质感")
    images = result["plan"]["images"]

    assert result["mode"] == "image_set"
    assert len(images) == 9
    assert [item["role"] for item in images] == image_set.ROLE_SEQUENCE[9]
    prompts = [item["prompt"] for item in images]
    assert len(set(prompts)) == 9
    assert all(job["selected_title"] in item["prompt"] for item in images)
    assert all("塑料感" in item["negative"] for item in images)
    assert all("穿帮手指" in item["negative"] for item in images)
    assert all("手指结构自然" in item["prompt"] for item in images)
    assert all("。。" not in item["prompt"] for item in images)
    assert all("；；" not in item["prompt"] for item in images)


def test_build_set_styles_and_filters_anime(monkeypatch):
    job = _make_job("修图前后对比")
    _patch_base(monkeypatch, job)

    result = image_set.build_set(job["id"], 3, refresh=True, style="实拍质感")
    bible = result["plan"]["style_bible"]

    assert bible["visual_style"] == "实拍质感"
    assert "动漫" not in bible["visual_notes"]
    assert "二次元" not in bible["visual_notes"]
    assert "实拍" in bible["visual_notes"]


def test_build_set_cache_hits_after_first_build(monkeypatch):
    job = _make_job("缓存测试标题")
    _patch_base(monkeypatch, job)

    first = image_set.build_set(job["id"], 3, refresh=True)
    second = image_set.build_set(job["id"], 3, refresh=False)

    assert first["cached"] is False
    assert second["cached"] is True
    assert second["plan"] == first["plan"]


def test_build_set_cache_invalidates_when_style_changes(monkeypatch):
    job = _make_job("风格缓存测试")
    _patch_base(monkeypatch, job)

    first = image_set.build_set(job["id"], 3, refresh=True, style="实拍质感")
    second = image_set.build_set(job["id"], 3, refresh=False, style="手账拼贴")

    assert first["cached"] is False
    assert second["cached"] is False
    assert second["plan"]["style_bible"]["visual_style"] == "手账拼贴"


def test_build_set_clamps_count(monkeypatch):
    job = _make_job()
    _patch_base(monkeypatch, job)

    result = image_set.build_set(job["id"], 12, refresh=True)

    assert result["count"] == 9
    assert len(result["plan"]["images"]) == 9


def test_build_set_uses_requested_style_over_account(monkeypatch):
    job = _make_job()
    _patch_base(monkeypatch, job)
    monkeypatch.setattr(image_set, "account_context", lambda: {"visual_style": "手账拼贴"})

    result = image_set.build_set(job["id"], 3, refresh=True, style="实拍质感")

    assert result["plan"]["style_bible"]["visual_style"] == "实拍质感"


def test_build_set_plan_information_is_per_role(monkeypatch):
    job = _make_job()
    _patch_base(monkeypatch, job)

    result = image_set.build_set(job["id"], 5, refresh=True)
    images = result["plan"]["images"]

    assert [item["role"] for item in images] == [
        "cover",
        "result",
        "detail",
        "process",
        "compare",
    ]
    assert images[0]["role_label"] == "封面主视觉"
    assert images[-1]["role_label"] == "前后对比"


def test_generate_route_uses_per_image_prompts(client, monkeypatch):
    job = _make_job()
    _patch_base(monkeypatch, job)
    monkeypatch.setattr(main_module, "get_job", lambda _job_id, *args, **kwargs: job)
    calls = []

    def fake_generate(prompt, **kwargs):
        calls.append((prompt, kwargs))
        return [
            {
                "url": f"/assets/{job['id']}/gen-{len(calls)}.png",
                "name": f"gen-{len(calls)}.png",
                "model": "openai/gpt-image-2.5-sunburst",
            }
        ]

    monkeypatch.setattr(main_module.integrations, "generate_images", fake_generate)

    response = client.post(
        f"/api/jobs/{job['id']}/images/generate",
        json={"count": 3, "mode": "image_set", "style": "实拍质感"},
    )

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["count"] == 3
    assert len(body["plan"]["images"]) == 3
    assert body["errors"] == []
    assert len(calls) == 3
    assert len({prompt for prompt, _ in calls}) == 3
    assert all(call[1]["count"] == 1 for call in calls)
    assert all(call[1]["quality"] == "high" for call in calls)
    assert [item["role"] for item in body["items"]] == [
        item["role"] for item in body["plan"]["images"]
    ]


def test_generate_route_applies_overlay_to_cover(client, monkeypatch, tmp_path):
    from PIL import Image

    job = _make_job()
    _patch_base(monkeypatch, job)
    monkeypatch.setattr(main_module, "get_job", lambda _job_id, *args, **kwargs: job)
    paths: list = []

    def fake_generate(prompt, **kwargs):
        index = len(paths) + 1
        path = tmp_path / f"gen-{index}.png"
        Image.new("RGB", (600, 900), (235, 228, 220)).save(path, format="PNG")
        paths.append(path)
        return [
            {
                "path": str(path),
                "name": path.name,
                "url": f"/assets/{job['id']}/{path.name}",
                "model": "openai/gpt-image-2.5-sunburst",
            }
        ]

    monkeypatch.setattr(main_module.integrations, "generate_images", fake_generate)

    response = client.post(
        f"/api/jobs/{job['id']}/images/generate",
        json={"count": 3, "mode": "image_set", "style": "实拍质感"},
    )

    assert response.status_code == 200, response.text
    items = response.json()["items"]
    cover = next(item for item in items if item["role"] == "cover")
    assert cover["text_overlay"] is True
    assert cover["text"] in job["selected_title"]
    assert all(item["role"] != "cover" or item["size"] > 0 for item in items)
