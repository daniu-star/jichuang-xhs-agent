from fastapi.testclient import TestClient

from app.main import app
from app.schemas import XhsSearchInput
from app.services.web_models import _extract_json, web_model_health


def test_health_and_profile():
    with TestClient(app) as client:
        health = client.get("/api/health")
        assert health.status_code == 200
        assert health.json()["rag"]["chunks"] == 2175

        response = client.put(
            "/api/profile",
            json={
                "accounts": ["小红书"],
                "long_term_theme": "AI Agent 产品与个人效率",
                "audience": "想落地 AI Agent 的产品和运营从业者",
                "ninety_day_goal": "建立稳定内容栏目",
                "capacity": "每周 3 篇图文",
                "brand_voice": "清晰、克制、有实操细节",
                "content_boundaries": "不编造案例和数据",
            },
        )
        assert response.status_code == 200
        assert response.json()["long_term_theme"].startswith("AI Agent")


def test_rag_topic_and_job_flow():
    with TestClient(app) as client:
        rag = client.post(
            "/api/rag/search",
            json={"query": "小红书账号定位与选题规划", "top_k": 4},
        )
        assert rag.status_code == 200
        assert len(rag.json()["results"]) > 0

        client.post(
            "/api/signals/import",
            json={"title": "用户不知道 Agent 项目如何从零开始", "content": "需要清晰步骤"},
        )
        topics = client.post(
            "/api/topics/generate", json={"focus": "AI Agent 落地", "limit": 5}
        )
        assert topics.status_code == 200
        assert len(topics.json()) == 5
        assert topics.json()[0]["evidence_mode"] in {
            "platform_evidence",
            "self_experience_required",
        }

        job = client.post(
            "/api/jobs", json={"topic_card_id": topics.json()[0]["id"]}
        )
        assert job.status_code == 200
        assert job.json()["generation_packet"]["expected_output"]["titles"] == ["", "", ""]

        job_id = job.json()["id"]
        upload = client.post(
            f"/api/jobs/{job_id}/assets",
            files=[("files", ("cover.png", b"test-image", "image/png"))],
        )
        assert upload.status_code == 200
        assert upload.json()["items"][0]["name"].endswith(".png")


def test_publisher_safety_and_custom_collection_limit():
    with TestClient(app) as client:
        status = client.get("/api/publish/status")
        assert status.status_code == 200
        payload = status.json()
        assert payload["playwright_installed"] is True
        assert payload["safety"].startswith("自动填充后停在最终确认")
        assert "cookie" not in {key.lower() for key in payload if key not in {"cookie_configured", "creator_cookie_ready"}}
        xhs = client.get("/api/xhs/status").json()
        assert xhs["proxy_mode"] in {"system", "manual", "direct"}
        assert isinstance(xhs["proxy_configured"], bool)
    assert XhsSearchInput(keyword="AI", limit=100).limit == 100


def test_web_model_adapter_and_json_parser():
    health = web_model_health()
    assert health["playwright_installed"] is True
    assert set(health["providers"]) == {"gemini", "chatgpt"}
    assert "Cookie" in health["privacy"]
    parsed = _extract_json(
        '```json\n{"titles":["一个足够长的测试标题"],'
        '"hooks":["先看这一点"],"body":"这是一段可用正文。"}\n```'
    )
    assert parsed["titles"][0] == "一个足够长的测试标题"
    assert parsed["body"].startswith("这是")


def test_four_target_feature_prediction_and_signal_sorting():
    with TestClient(app) as client:
        save_title = "AI Agent落地清单：从目标到异常处理的六步模板"
        comment_title = "产品经理转型AI Agent，你会选A还是B？"
        for payload in (
            {
                "source_id": "test-save-potential-v2",
                "title": save_title,
                "content": (
                    "目标：完成一个可运行Agent。需要准备Python和API。"
                    "第一步定义任务，第二步选择工具，第三步执行并记录结果。"
                    "如果接口失败，则检查参数。附检查清单、提示词模板和示例。"
                ),
            },
            {
                "source_id": "test-comment-potential-v2",
                "title": comment_title,
                "content": (
                    "如果你是正在转型的产品经理，你会选A路线还是B路线？"
                    "请结合你的项目阶段说说原因。我会汇总后逐条回复。"
                ),
            },
        ):
            response = client.post("/api/signals/import", json=payload)
            assert response.status_code == 200

        items = client.get(
            "/api/signals?limit=100&sort_by=save_potential"
        ).json()
        by_title = {item["title"]: item for item in items}
        save_prediction = by_title[save_title]["prediction"]
        comment_prediction = by_title[comment_title]["prediction"]
        assert (
            save_prediction["predictions"]["save_rate"]["potential_score"]
            > comment_prediction["predictions"]["save_rate"]["potential_score"]
        )
        assert (
            comment_prediction["predictions"]["valid_comment_rate"][
                "potential_score"
            ]
            > save_prediction["predictions"]["valid_comment_rate"][
                "potential_score"
            ]
        )
        assert save_prediction["estimate_kind"] == "uncalibrated_rules_baseline"
        assert by_title[save_title]["data_quality"]["rate_label_ready"] is False


def test_preview_preserves_missing_multimodal_values():
    with TestClient(app) as client:
        response = client.post(
            "/api/engagement/preview",
            json={
                "title": "给AI产品新手的落地检查清单",
                "hook": "如果你正在做第一个Agent，先检查这三项。",
                "body": "第一步明确目标，第二步准备数据，第三步记录结果。",
                "stage": "draft",
            },
        )
        assert response.status_code == 200
        data = response.json()
        features = {item["feature_name"]: item for item in data["features"]}
        assert len(features) == 81
        assert features["subject_salience"]["value"] is None
        assert features["subject_salience"]["missing_reason"]
        assert set(data["prediction"]["predictions"]) == {
            "save_rate",
            "like_rate",
            "valid_comment_rate",
            "share_rate",
        }
        assert "不构成实际效果承诺" in data["prediction"]["disclaimer"]
