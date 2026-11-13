from __future__ import annotations

from app.services import account_recommend, creator_insights


def _payload(data: dict) -> dict:
    return {"status": 200, "body": {"success": True, "code": 0, "data": data}}


def _capture() -> dict:
    return {
        "final_url": "https://creator.xiaohongshu.com/new/home",
        "page_title": "创作者中心",
        "captured": {
            "user": _payload(
                {
                    "userId": "67bbf179000000000a03ca0f",
                    "userName": "坠云",
                    "redId": "26704219591",
                }
            ),
            "profile": _payload(
                {
                    "name": "坠云",
                    "follow_count": 2,
                    "fans_count": 0,
                    "faved_count": 1,
                    "red_num": "26704219591",
                    "personal_desc": "记录修图",
                }
            ),
            "latest": _payload(
                {
                    "noteInfo": {
                        "id": "6ad171cf000000000a0227e1",
                        "title": "单9硕想去湖南央国企",
                        "coverUrl": "https://example.com/a.jpg",
                        "postTime": 1762400000,
                        "type": "normal",
                    }
                }
            ),
            "account": _payload(
                {
                    "seven": {
                        "impl_count": 13,
                        "view_count": 1,
                        "cover_click_rate": 7.7,
                        "like_count": 0,
                        "comment_count": 0,
                        "collect_count": 0,
                        "share_count": 0,
                        "home_view_count": 1,
                        "rise_fans_count": 0,
                        "publish_note_num": 0,
                        "avg_view_time": 0.7,
                    },
                    "thirty": {
                        "impl_count": 62,
                        "view_count": 2,
                        "cover_click_rate": 3.2,
                        "publish_note_num": 1,
                        "like_count_rate": -100,
                        "view_count_rate": -33,
                    },
                    "analyse_infos": [
                        {
                            "quota": "readFeed",
                            "count": 1,
                            "scale": 0.05125,
                            "summary": "超过5%同类",
                            "special_display": "有待提升",
                            "priority": 1,
                        }
                    ],
                }
            ),
            "notes": [
                {
                    "id": "6ad171cf000000000a0227e1",
                    "display_title": "单9硕想去湖南央国企",
                    "time": "2026-10-16 08:37",
                    "view_count": 1,
                    "likes": 0,
                    "collected_count": 0,
                    "comments_count": 0,
                    "shared_count": 0,
                },
                {
                    "id": "6aa6c2dd000000002502f8c0",
                    "display_title": "双非硕选大厂还是国企",
                    "time": "2026-09-13 23:35",
                    "view_count": 4,
                    "likes": 0,
                    "collected_count": 0,
                    "comments_count": 0,
                    "shared_count": 0,
                },
            ],
            "peers": _payload(
                {
                    "user_list": [
                        {
                            "user_id": "aaaaaaaaaaaaaaaaaaaaaaaa",
                            "nick_name": "同行A",
                            "fans_count": 12000,
                            "post_category_name": "修图",
                            "label_name": "成长榜样",
                            "web_profile_link": "https://example.com/u/a",
                            "notes": [
                                {
                                    "note_id": "note-a",
                                    "title": "对比图",
                                    "like_count": 320,
                                    "rise_fans_count": 20,
                                }
                            ],
                        }
                    ]
                }
            ),
        },
    }


def test_creator_insights_normalise_real_shape():
    result = creator_insights._normalise(
        {"key": "browser-x", "display_name": "坠云"}, _capture()
    )
    assert result["status"] == "ok"
    assert result["account"]["name"] == "坠云"
    assert result["account"]["fans"] == 0
    assert result["account"]["red_id"] == "26704219591"
    assert result["window"]["seven"]["impressions"] == 13
    assert result["window"]["seven"]["cover_click_rate"] == 7.7
    assert result["window"]["thirty"]["published_notes"] == 1
    assert result["comparisons"][0]["summary"] == "超过5%同类"
    assert result["latest_note"]["id"] == "6ad171cf000000000a0227e1"
    assert result["notes_summary"]["count"] == 2
    assert result["notes_summary"]["views"] == 5
    assert result["notes"][0]["title"] == "单9硕想去湖南央国企"
    assert result["notes"][0]["url"].endswith("/6ad171cf000000000a0227e1")
    assert result["peers"][0]["top_note"]["likes"] == 320
    keys = {item["key"] for item in result["insights"]}
    assert {"low_views", "low_click_rate", "no_engagement", "no_publish", "zero_fans"} <= keys
    # 30 日总曝光 62 并不代表近 7 天日均骤降，不能误报。
    assert "traffic_slowdown" not in keys


def test_creator_insights_flags_daily_traffic_slowdown():
    capture = _capture()
    capture["captured"]["account"]["body"]["data"]["thirty"]["impl_count"] = 700
    capture["captured"]["account"]["body"]["data"]["seven"]["impl_count"] = 7
    result = creator_insights._normalise({"key": "x"}, capture)
    keys = {item["key"] for item in result["insights"]}
    assert "traffic_slowdown" in keys


def test_creator_insights_falls_back_to_stale_snapshot(monkeypatch, tmp_path):
    snapshot_path = tmp_path / "creator_insights_snapshot.json"
    monkeypatch.setattr(creator_insights, "_SNAPSHOT_PATH", snapshot_path)
    monkeypatch.setattr(
        creator_insights.publish_accounts,
        "list_accounts",
        lambda: [{"key": "browser-x", "display_name": "坠云"}],
    )
    result = creator_insights._normalise({"key": "browser-x"}, _capture())
    creator_insights._save_snapshot(result)

    def fail(_account):
        raise RuntimeError("页面加载超时")

    monkeypatch.setattr(creator_insights, "_capture", fail)
    creator_insights.clear_cache()
    stale = creator_insights.get_insights("browser-x", refresh=True)
    assert stale["status"] == "stale"
    assert stale["account"]["name"] == "坠云"
    assert stale["window"]["seven"]["impressions"] == 13
    assert "快照" in stale["message"]
    assert any("实时读取未完成" in item for item in stale["limitations"])

    creator_insights.clear_cache()
    cached = creator_insights.cached_insights()
    assert cached is not None
    assert cached["status"] == "stale"
    creator_insights.clear_cache()


def test_recommend_accounts_filters_and_sorts(monkeypatch):
    rows = [
        {
            "user_id": "bad-id",
            "nickname": "无效",
            "fans": "1万",
        },
        {
            "user_id": "bbbbbbbbbbbbbbbbbbbbbbbb",
            "nickname": "修图小号",
            "description": "分享修图",
            "fans": "500",
            "note_count": 1,
            "home_url": "https://example.com/b",
        },
        {
            "user_id": "cccccccccccccccccccccccc",
            "nickname": "拍摄技巧研究所",
            "description": "拍摄技巧与修图AIGC",
            "fans": "14.2万",
            "note_count": 88,
            "home_url": "https://example.com/c",
        },
    ]
    monkeypatch.setattr(
        account_recommend.SpiderXhsAdapter,
        "search_users",
        lambda self, query, limit=15: rows,
    )
    result = account_recommend.recommend_accounts("修图AIGC", limit=5)
    assert result["source"] == "spider_xhs"
    assert [item["nickname"] for item in result["items"]] == [
        "拍摄技巧研究所",
        "修图小号",
    ]
    assert result["items"][0]["fans_value"] == 142000
    assert "命中" in result["items"][0]["match_reason"]
    assert all(len(item["user_id"]) == 24 for item in result["items"])


def test_recommend_accounts_falls_back_to_saved_account(monkeypatch):
    rows = [
        {
            "user_id": "dddddddddddddddddddddddd",
            "nickname": "修图阿May",
            "description": "修图AIGC",
            "fans": "3.2万",
            "note_count": 12,
            "home_url": "https://example.com/d",
        }
    ]

    def fail(self, query, limit=15):
        raise RuntimeError("登录已过期")

    monkeypatch.setattr(account_recommend.SpiderXhsAdapter, "search_users", fail)
    monkeypatch.setattr(
        account_recommend, "_search_with_saved_account", lambda query, limit: rows
    )
    result = account_recommend.recommend_accounts("修图AIGC", limit=5)
    assert result["source"] == "saved_account"
    assert result["items"][0]["nickname"] == "修图阿May"


def test_recommend_accounts_requires_keyword():
    try:
        account_recommend.recommend_accounts("  ")
    except ValueError as exc:
        assert "关键词" in str(exc)
    else:  # pragma: no cover - 明确失败分支
        raise AssertionError("空关键词应报错")
