from __future__ import annotations

import json

import pytest

from app.services import accounts, agent, collection, integrations, owner_accounts


@pytest.fixture()
def styled_workspace(tmp_path, monkeypatch):
    path = tmp_path / "workspace.json"
    monkeypatch.setattr(integrations, "WORKSPACE_FILE", path)
    path.write_text(
        json.dumps(
            {
                "api_key": "sk-360-valid-12345678",
                "account_style": {
                    "industry": "好物推荐",
                    "domain": "修图P图",
                    "tone": "朋友式分享",
                    "visual_style": "实拍质感",
                    "audience": "不会修图的小个子女生",
                },
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    return path


def test_account_context_prefers_workspace_style(styled_workspace):
    context = agent.account_context(
        {
            "long_term_theme": "AI Agent 产品与个人效率",
            "audience": "想落地 AI Agent 的产品和运营从业者",
            "brand_voice": "专业克制",
            "ninety_day_goal": "建立稳定栏目",
            "content_boundaries": "不编造",
        }
    )
    assert context["theme"] == "修图P图 · 好物推荐"
    assert context["audience"] == "不会修图的小个子女生"
    assert context["tone"] == "朋友式分享"
    assert context["visual_style"] == "实拍质感"


def test_empty_account_style_does_not_inherit_old_profile_theme(
    tmp_path, monkeypatch
):
    path = tmp_path / "workspace.json"
    monkeypatch.setattr(integrations, "WORKSPACE_FILE", path)
    path.write_text(
        json.dumps({"api_key": "sk-360-valid-12345678", "account_style": {}}),
        encoding="utf-8",
    )
    account = owner_accounts.create_account("空风格账号", {})
    context = agent.account_context(
        {
            "long_term_theme": "AI Agent 产品与个人效率",
            "audience": "想落地 AI Agent 的产品和运营从业者",
            "brand_voice": "专业克制",
            "ninety_day_goal": "建立稳定栏目",
            "content_boundaries": "不编造",
        },
        account["id"],
    )
    assert context["theme"] == "你的核心主题"
    assert context["audience"] == "正在解决具体问题的人"
    assert context["tone"] == "朋友式分享"
    assert context["goal"] == "建立稳定栏目"


def test_generate_topics_uses_account_context(styled_workspace, monkeypatch):
    agent.save_signals(
        [
            {
                "source": "spider_xhs",
                "source_id": "style-seed-1",
                "title": "小个子修图别只拉长腿，先把比例修对",
                "content": "三个步骤，手机就能做",
                "author": "修图博主",
                "metrics": {"liked": "1200", "collected": "320"},
            }
        ]
    )

    def fake_llm(context, signals, focus, limit, account_id):
        assert context["audience"] == "不会修图的小个子女生"
        assert any("小个子" in (item.get("title") or "") for item in signals)
        return [
            {
                "title": "小个子修图别只拉长腿：先把这3个比例修对",
                "user_problem": "一拉长腿就变形，不知道怎么修得自然",
                "angle": "用原图比例拆解三个显高细节，不靠夸张拉伸",
                "content_function": "收藏",
                "evidence_indexes": [0],
            }
        ], ""

    monkeypatch.setattr(agent, "_generate_topics_with_llm", fake_llm)
    topics = agent.generate_topics(focus="", limit=1)
    assert topics[0]["title"] == "小个子修图别只拉长腿：先把这3个比例修对"
    assert topics[0]["audience"] == "不会修图的小个子女生"
    assert "AI Agent" not in topics[0]["title"]


def test_generate_topics_falls_back_without_llm(styled_workspace, monkeypatch):
    agent.save_signals(
        [
            {
                "source": "spider_xhs",
                "source_id": "style-seed-2",
                "title": "小个子拍照显高的构图细节",
                "content": "站姿、机位、留白",
                "author": "修图博主",
            }
        ]
    )
    monkeypatch.setattr(
        agent, "_generate_topics_with_llm", lambda *args, **kwargs: (None, "no llm")
    )
    topics = agent.generate_topics(focus="", limit=2)
    assert len(topics) == 2
    assert all(item["audience"] == "不会修图的小个子女生" for item in topics)
    assert any("修图" in item["title"] for item in topics)
    assert all("常见做法与更优做法" not in item["title"] for item in topics)


def test_generate_topics_uses_latest_collection_batch(
    styled_workspace, monkeypatch
):
    def run(tag: str) -> str:
        created = collection.create_run(
            task_type="signal_collect",
            target_kind="keyword",
            target_value=tag,
            config={},
            requested_limit=10,
        )
        return created["run"]["id"]

    old_run, new_run = run("old"), run("new")
    agent.save_signals(
        [
            {
                "source": "spider_xhs",
                "source_id": "batch-old",
                "title": "旧批次：黑白灰穿搭",
                "author": "旧作者",
            }
        ],
        run_id=old_run,
    )
    agent.save_signals(
        [
            {
                "source": "spider_xhs",
                "source_id": "batch-new",
                "title": "新批次：通勤修图对比",
                "author": "新作者",
            }
        ],
        run_id=new_run,
    )
    captured = {}

    def fake_llm(context, signals, focus, limit, account_id):
        captured["titles"] = [item.get("title") for item in signals]
        return [
            {
                "title": "新批次通勤修图对比",
                "user_problem": "不知道怎么对比",
                "angle": "用新批次素材拆解",
                "content_function": "收藏",
                "evidence_indexes": [0],
            }
        ], ""

    monkeypatch.setattr(agent, "_generate_topics_with_llm", fake_llm)
    agent.generate_topics(focus="", limit=1)
    assert captured["titles"] == ["新批次：通勤修图对比"]


def test_account_context_includes_target_accounts(styled_workspace, monkeypatch):
    monkeypatch.setattr(
        accounts,
        "list_watch_targets",
        lambda status=None: [
            {
                "display_name": "修图阿May",
                "platform_user_id": "dddddddddddddddddddddddd",
                "industry": "修图AIGC",
                "purpose": "同赛道爆款结构",
            }
        ],
    )
    context = agent.account_context(None)
    assert context["target_accounts"] == [
        {
            "name": "修图阿May",
            "platform_user_id": "dddddddddddddddddddddddd",
            "industry": "修图AIGC",
            "purpose": "同赛道爆款结构",
        }
    ]
