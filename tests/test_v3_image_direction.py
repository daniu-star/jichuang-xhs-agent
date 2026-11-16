from __future__ import annotations

import json
import uuid

from app import main as main_module
from app.db import connect, utc_now
from app.services import agent, image_direction, integrations, visual_summary


def _make_job(title: str, body: str, tags: list[str] | None = None) -> dict:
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
            (f"选题-配图方向-{tag}", utc_now()),
        )
        topic_id = cursor.lastrowid
    job = agent.create_job(topic_id)
    return agent.update_job(
        job["id"],
        {
            "selected_title": title,
            "body": body,
            "tags": tags or [],
            "status": "approved",
        },
    )


def _summary_shape() -> dict:
    return {
        "run_id": "run-cover-test",
        "status": "completed",
        "analysis_mode": "vlm",
        "summary": {
            "common_patterns": ["人物居中、红底、浅粉旗袍与深色西装"],
            "recommended_directions": ["用红底和浅粉做冷暖撞色"],
            "copy_notes": ["面向备婚人群"],
            "items": [
                {
                    "title": "结婚登记照怎么拍才不翻车",
                    "subject": "一对并肩而立的年轻新人，女士浅粉旗袍，男士深色西装",
                    "scene": "纯红背景的室内摄影棚",
                    "composition": "正面对称半身，人物居中",
                    "colors": "红底、浅粉、深色西装",
                    "borrowable": "用红底和浅粉撞色",
                    "avoid": "磨皮过度",
                }
            ],
        },
    }


def test_rules_brief_anchors_copy_to_batch_visuals(monkeypatch):
    monkeypatch.setattr(visual_summary, "prompt_context", lambda: "共性：人物居中、红底")
    summary = _summary_shape()["summary"]
    job = {
        "id": 1,
        "selected_title": "备婚姐妹快存！拍毁的结婚登记照居然能修成女神款",
        "body": "登记照拍毁了别急，先用这3步把神态和光线救回来。",
        "tags": ["备婚", "登记照"],
    }
    brief = image_direction.rules_brief(job, summary)
    assert "新人" in brief["subject"]
    assert "红色" in brief["scene"] or "红背景" in brief["scene"]
    assert "备婚姐妹" in brief["image_prompt"]
    assert "画面主体" in brief["image_prompt"]
    assert "人物正脸特写" not in brief["avoid"]


def test_rules_brief_does_not_copy_unrelated_batch_subject(monkeypatch):
    monkeypatch.setattr(visual_summary, "prompt_context", lambda: "共性：人物居中、红底")
    summary = _summary_shape()["summary"]
    job = {
        "id": 2,
        "selected_title": "通勤穿搭别只会黑白灰，这三个配色更显精神",
        "body": "用一件低饱和衬衫把通勤装穿出层次，不挑身材。",
        "tags": ["通勤", "穿搭"],
    }
    brief = image_direction.rules_brief(job, summary)
    assert "新人" not in brief["subject"]
    assert "通勤穿搭" in brief["subject"]
    assert "与「通勤穿搭" in brief["avoid"][0] or "与“通勤穿搭" in brief["avoid"][0]
    assert "通勤穿搭" in brief["image_prompt"]


def test_normalise_brief_rejects_unrelated_llm_subject():
    fallback = {
        "read": "本批封面偏登记照",
        "angle": "先讲通勤穿搭的配色",
        "subject": "一件低饱和衬衫搭配高腰裤的通勤造型",
        "scene": "明亮办公室窗边",
        "composition": "半身正面，人物居中",
        "colors": "米白、雾蓝、炭灰",
        "must_include": ["通勤穿搭", "低饱和配色"],
        "avoid": ["婚礼场景", "文字水印"],
        "image_prompt": "文案标题：通勤穿搭别只会黑白灰。一件低饱和衬衫搭配高腰裤，站在明亮办公室窗边，半身正面构图。",
    }
    unrelated = {
        "read": "红底结婚登记照",
        "angle": "用修前修后对比",
        "subject": "一对穿旗袍和西装的新人在红底前拍结婚登记照",
        "scene": "纯红色影棚",
        "composition": "上下双拼对比",
        "colors": "正红、浅粉、黑色",
        "must_include": ["新人", "红底"],
        "avoid": ["过度磨皮"],
        "image_prompt": "一对新人在红底前拍结婚登记照，上下双拼对比。",
    }
    title = "通勤穿搭别只会黑白灰，这三个配色更显精神"
    brief = image_direction._normalise_brief(unrelated, fallback, title)
    assert brief["subject"] == fallback["subject"]
    assert "新人" not in brief["image_prompt"]
    assert brief["image_prompt"].startswith(f"文案标题：{title}。")


def test_direction_caches_by_copy_and_summary(monkeypatch):
    job = _make_job("结婚登记照怎么修才自然", "先看神态和光线，再决定修哪里。", ["登记照"])
    calls = {"count": 0}

    def fake_chat_json(*args, **kwargs):
        calls["count"] += 1
        return {
            "text": json.dumps(
                {
                    "read": "本批封面用红底和浅粉建立仪式感",
                    "angle": "先让画面出现登记照主体",
                    "subject": "一对新人在红底前拍登记照",
                    "scene": "红色影棚背景",
                    "composition": "正面对称半身",
                    "colors": "红底、浅粉、深色西装",
                    "must_include": ["新人", "红底", "登记照构图"],
                    "avoid": ["无关装饰", "文字水印"],
                    "image_prompt": "一对新人在红底前拍登记照，正面对称半身，柔和影棚光。",
                },
                ensure_ascii=False,
            ),
            "raw_usage": {},
        }

    monkeypatch.setattr(integrations, "chat_json", fake_chat_json)
    monkeypatch.setattr(visual_summary, "latest_summary", lambda: _summary_shape())
    first = image_direction.get_direction(job["id"], allow_llm=True)
    second = image_direction.get_direction(job["id"], allow_llm=True)
    assert first["mode"] == "llm"
    assert second["cached"] is True
    assert calls["count"] == 1
    assert "新人" in first["brief"]["image_prompt"]


def test_visual_direction_route_returns_brief(client, monkeypatch):
    job = _make_job("拍毁的登记照怎么救", "先修神态和光线。", ["登记照"])

    monkeypatch.setattr(integrations, "chat_json", lambda *a, **k: {
        "text": json.dumps(
            {
                "read": "红底封面",
                "angle": "用登记照主体承接标题",
                "subject": "一张被拍毁的登记照与修复后的对照",
                "scene": "红底影棚",
                "composition": "双图对比",
                "colors": "红底、浅粉",
                "must_include": ["登记照", "修复前后"],
                "avoid": ["无关装饰"],
                "image_prompt": "一张登记照修复前后的双图对比，红底，柔和影棚光。",
            },
            ensure_ascii=False,
        ),
        "raw_usage": {},
    })
    monkeypatch.setattr(visual_summary, "latest_summary", lambda: _summary_shape())
    response = client.post(f"/api/jobs/{job['id']}/visual-direction", json={"refresh": True})
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["mode"] == "llm"
    assert "登记照" in body["brief"]["image_prompt"]


def test_generate_route_uses_cached_image_direction(client, monkeypatch):
    job = _make_job("拍毁的登记照怎么救", "先修神态和光线。", ["登记照"])
    brief = {
        "read": "红底封面",
        "subject": "一张被拍毁的登记照",
        "scene": "红底影棚",
        "composition": "双图对比",
        "colors": "红底、浅粉",
        "must_include": ["登记照"],
        "avoid": ["无关装饰"],
        "image_prompt": "一张登记照修复前后的双图对比，红底，柔和影棚光。",
    }
    captured = {}

    monkeypatch.setattr(main_module, "get_job", lambda job_id, *args, **kwargs: {
        "id": job_id,
        "selected_title": job["selected_title"],
        "body": job["body"],
        "tags": job["tags"],
    })
    monkeypatch.setattr(image_direction, "cached_direction", lambda *args, **kwargs: brief)
    monkeypatch.setattr(
        main_module.integrations,
        "generate_images",
        lambda prompt, **kwargs: captured.update(prompt=prompt) or [
            {"name": "cover.png", "url": "/assets/1/cover.png"}
        ],
    )
    response = client.post(
        f"/api/jobs/{job['id']}/images/generate",
        json={"count": 1, "style": "follow_batch"},
    )
    assert response.status_code == 200, response.text
    assert "本批采集封面的视觉学习总结" in captured["prompt"]
    assert "一张被拍毁的登记照" in captured["prompt"]
    assert "画面必须直接对应文案" in captured["prompt"]
    assert "对比必须严格对应文案描述" in captured["prompt"]
    assert "不要伪造截图、销量、疗效或前后对比" not in captured["prompt"]
    assert "。。" not in captured["prompt"]
