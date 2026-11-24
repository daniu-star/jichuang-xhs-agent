from __future__ import annotations

import json

from fastapi.testclient import TestClient

from app.db import init_db
from app.main import app
from app.services import agent, collection, integrations
from app.services import visual_summary


def _run(tag: str) -> str:
    created = collection.create_run(
        task_type="signal_collect",
        target_kind="keyword",
        target_value=f"visual-{tag}",
        config={"fixture": tag},
        requested_limit=10,
    )
    return created["run"]["id"]


def _save(run_id: str, media: bool = True) -> None:
    agent.save_signals(
        [
            {
                "source": "manual",
                "source_id": f"{run_id}-a",
                "title": "小个子修图别只拉长腿",
                "content": "三个比例细节，手机就能做",
                "author": "修图博主",
                "url": "https://example.com/a",
                "metrics": {"liked": "1200", "collected": "320"},
                "media_refs": ["https://example.com/cover-a.jpg"] if media else [],
                "matched_by": ["keyword"],
            },
            {
                "source": "manual",
                "source_id": f"{run_id}-b",
                "title": "白底图也能拍出杂志感",
                "content": "先定一个主色，再留一块呼吸位",
                "author": "修图博主",
                "url": "https://example.com/b",
                "metrics": {"liked": "800", "collected": "190"},
                "media_refs": ["https://example.com/cover-b.jpg"] if media else [],
                "matched_by": ["user"],
            },
        ],
        run_id=run_id,
    )


def _workspace(configured: bool = True) -> dict:
    return {
        "configured": configured,
        "api_key_valid": configured,
        "needs_key_fix": not configured,
        "providers": {
            "vlm": {"model": "gemini-test", "configured": configured},
            "llm": {"model": "text-test", "configured": configured},
        },
    }


def _analysis_text(title: str) -> str:
    return json.dumps(
        {
            "subject": "小个子女生全身实拍",
            "scene": "室内自然光卧室",
            "composition": "人物居中，脚部留白",
            "lighting": "侧窗柔光",
            "colors": "米白 + 浅蓝",
            "text_overlay": "标题位于上方两行",
            "why_it_works": f"用真实比例讲清{title}",
            "borrowable": "保持同机位，先拍全身再裁比例",
            "avoid": "不要用夸张拉长滤镜",
        },
        ensure_ascii=False,
    )


def test_visual_analysis_uses_covers_and_builds_factory_summary(monkeypatch):
    init_db()
    run_id = _run("vlm")
    _save(run_id)
    monkeypatch.setattr(integrations, "public_workspace", lambda: _workspace(True))
    calls = []

    def fake_analyze(url, prompt, job_id=None):
        calls.append(url)
        return {"analysis": _analysis_text("小个子修图"), "source": url}

    monkeypatch.setattr(integrations, "analyze_image", fake_analyze)
    result = visual_summary.run_analysis(run_id)
    assert result["status"] == "completed"
    assert result["analysis_mode"] == "vlm"
    assert result["analyzed_count"] == 2
    assert len(calls) == 2
    summary = result["summary"]
    assert summary["cover_count"] == 2
    assert {item["source"] for item in summary["items"]} == {
        "https://example.com/cover-a.jpg",
        "https://example.com/cover-b.jpg",
    }
    assert summary["common_patterns"]
    assert summary["recommended_directions"]
    stored = visual_summary.get_summary(run_id)
    assert stored["status"] == "completed"
    assert stored["summary"]["mode"] == "vlm"


def test_visual_analysis_blocks_on_invalid_key(monkeypatch):
    init_db()
    run_id = _run("blocked")
    _save(run_id)
    monkeypatch.setattr(integrations, "public_workspace", lambda: _workspace(False))
    result = visual_summary.run_analysis(run_id)
    assert result["status"] == "blocked"
    assert "API Key" in result["error"]
    assert result["summary"]["cover_count"] == 2


def test_visual_analysis_falls_back_when_no_cover(monkeypatch):
    init_db()
    run_id = _run("no-cover")
    _save(run_id, media=False)
    monkeypatch.setattr(integrations, "public_workspace", lambda: _workspace(True))
    result = visual_summary.run_analysis(run_id)
    assert result["status"] == "completed"
    assert result["analysis_mode"] == "rules"
    assert result["analyzed_count"] == 0
    assert "封面" in " ".join(result["summary"]["warnings"])


def test_visual_summary_api_and_latest(monkeypatch):
    init_db()
    run_id = _run("api")
    _save(run_id)
    monkeypatch.setattr(integrations, "public_workspace", lambda: _workspace(True))
    monkeypatch.setattr(
        integrations,
        "analyze_image",
        lambda url, prompt, job_id=None: {"analysis": _analysis_text("封面"), "source": url},
    )
    visual_summary.run_analysis(run_id)
    with TestClient(app, client=("127.0.0.1", 50000)) as client:
        response = client.get(f"/api/collection/runs/{run_id}/visual-summary")
        assert response.status_code == 200, response.text
        assert response.json()["summary"]["mode"] == "vlm"
        latest = client.get("/api/visual-summary/latest")
        assert latest.status_code == 200
        assert latest.json()["run_id"] == run_id

def test_latest_summary_surfaces_current_running_batch():
    init_db()
    run_id = _run("running")
    visual_summary._ensure_row(run_id)
    visual_summary._update(run_id, status="running")
    latest = visual_summary.latest_summary()
    assert latest["run_id"] == run_id
    assert latest["status"] == "running"


def test_image_prompt_includes_visual_learning(monkeypatch):
    from app import main as main_module

    monkeypatch.setattr(
        visual_summary,
        "prompt_context",
        lambda: "共性：人物居中、侧窗柔光；可借鉴：先拍全身再裁比例",
    )
    prompt = main_module._image_prompt(
        {"selected_title": "小个子修图", "body": "三个比例细节"},
        "实拍质感",
        "",
    )
    assert "视觉学习总结" in prompt
    assert "人物居中" in prompt
    assert "不复制具体画面" in prompt

def test_cover_selection_keeps_more_than_ten_items():
    signals = [
        {
            "id": index,
            "media_refs": [f"https://example.com/cover-{index}.jpg"],
        }
        for index in range(10)
    ]

    covers = visual_summary._covers(signals)

    assert len(covers) == 10
    assert covers[-1]["url"] == "https://example.com/cover-9.jpg"


def test_image_generation_route_uses_visual_learning(monkeypatch):
    from app import main as main_module
    from app.routes import common as routes_common

    captured = {}

    # main.py 已把路由拆到 app/routes/*，路由用的是 app.routes.common 命名空间里的
    # get_job（`_owned_job` 直接引用它），因此必须打在 common 上；打 main_module 不再生效，
    # 会退化成"依赖前一个用例留下 job 1"的隐式顺序依赖（并行/乱序时 404）。
    monkeypatch.setattr(
        routes_common,
        "get_job",
        lambda job_id, *args, **kwargs: {
            "id": job_id,
            "selected_title": "小个子修图",
            "body": "三个比例细节",
        },
    )
    monkeypatch.setattr(
        visual_summary,
        "prompt_context",
        lambda: "共性：人物居中、侧窗柔光",
    )

    def fake_generate(prompt, *, count=3, size="", job_id=None):
        captured["prompt"] = prompt
        return [{"name": "cover.png", "url": "/assets/1/cover.png"}]

    monkeypatch.setattr(main_module.integrations, "generate_images", fake_generate)
    with TestClient(app, client=("127.0.0.1", 50000)) as client:
        response = client.post(
            "/api/jobs/1/images/generate",
            json={"count": 1, "style": "实拍质感"},
        )
    assert response.status_code == 200, response.text
    assert "本批采集封面的视觉学习总结" in captured["prompt"]
    assert "人物居中" in captured["prompt"]
    assert response.json()["count"] == 1


def test_gallery_covers_reads_multiple_images_per_note():
    signals = [
        {
            "media_refs": [f"https://example.com/note-1-{i}.jpg" for i in range(1, 8)],
        },
        {
            "media_refs": ["https://example.com/note-2-single.jpg"],
        },
        {
            "media_refs": [f"https://example.com/note-3-{i}.jpg" for i in range(1, 4)],
        },
    ]

    covers = visual_summary._gallery_covers(signals)

    assert len(covers) == 6 + 3
    assert covers[0]["image_index"] == 1
    assert covers[5]["image_index"] == 6
    assert covers[5]["image_total"] == 7
    assert covers[6]["image_total"] == 3
    assert all("note-2-single" not in item["url"] for item in covers)


def test_style_mismatch_filters_anime_for_real_photo_account():
    assert visual_summary._style_mismatch(
        {"medium": "动漫插画", "realism_score": "90"},
        {"visual_style": "实拍质感"},
    )
    assert visual_summary._style_mismatch(
        {"medium": "实拍照片", "realism_score": "30"},
        {"visual_style": "实拍质感"},
    )
    assert not visual_summary._style_mismatch(
        {"medium": "实拍照片", "realism_score": "88"},
        {"visual_style": "实拍质感"},
    )
    assert not visual_summary._style_mismatch(
        {"medium": "动漫插画", "realism_score": "20"},
        {"visual_style": "二次元"},
    )


def test_parse_visual_json_keeps_realism_score_for_style_filter():
    parsed = visual_summary._parse_visual_json(
        '{"subject": "人像", "medium": "实拍", "realism_score": 60}'
    )
    assert parsed["realism_score"] == "60"
    assert visual_summary._style_mismatch(parsed, {"visual_style": "实拍质感"}) is False
    parsed["realism_score"] = "42"
    assert visual_summary._style_mismatch(parsed, {"visual_style": "实拍质感"}) is True


def test_visual_analysis_retries_empty_response(monkeypatch):
    init_db()
    run_id = _run("vlm-retry")
    _save(run_id)
    monkeypatch.setattr(integrations, "public_workspace", lambda: _workspace(True))
    seen: dict[str, int] = {}

    def fake_analyze(url, prompt, job_id=None):
        seen[url] = seen.get(url, 0) + 1
        if url.endswith("cover-a.jpg") and seen[url] == 1:
            raise integrations.IntegrationError("模型返回了空内容")
        return {"analysis": _analysis_text("小个子修图"), "source": url}

    monkeypatch.setattr(integrations, "analyze_image", fake_analyze)
    result = visual_summary.run_analysis(run_id)
    assert result["status"] == "completed"
    assert result["analyzed_count"] == 2
    assert seen["https://example.com/cover-a.jpg"] == 2


def test_common_patterns_ignores_video_call_ui_noise():
    items = [
        {"text_overlay": "系统提示文字“正在呼叫黄……”", "medium": "实拍", "realism_score": "80"},
        {"text_overlay": "无", "medium": "实拍", "realism_score": "80"},
    ]
    patterns = visual_summary._common_patterns(items)
    assert "正在呼叫" not in " ".join(patterns)


def test_prompt_neutralises_sensitive_audience():
    prompt = visual_summary._prompt(
        {"title": "原图直出也能看", "content": ""},
        {"audience": "不会修图的年轻女生", "tone": "朋友式分享", "visual_style": "手账拼贴"},
    )
    assert "年轻女生" not in prompt
    assert "目标用户" in prompt

    normal = visual_summary._prompt(
        {"title": "原图直出也能看", "content": ""},
        {"audience": "想学修图的上班族", "tone": "朋友式分享", "visual_style": "手账拼贴"},
    )
    assert "想学修图的上班族" in normal
