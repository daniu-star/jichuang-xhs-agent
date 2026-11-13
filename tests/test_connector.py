"""Spider_XHS 窄适配层验收。

任务书 §9.1 第三层要求覆盖「Spider_XHS 连接器成功和失败」。
这里用假客户端注入，不依赖 curl_cffi / execjs 等上游依赖，也不需要真实账号。
"""
from __future__ import annotations

import pytest

from app.connectors.spider_xhs import SpiderXhsAdapter, spider_xhs

NOTE_CARD = {
    "id": "note-1",
    "xsec_token": "abc123",
    "display_title": "三条通勤穿搭",
    "desc": "正文内容",
    "user": {"nickname": "小A", "user_id": "u-1"},
    "time": 1710000000000,
    "tag_list": [{"name": "穿搭"}, "通勤"],
    "image_list": [{"url_default": "https://img/1.jpg"}],
    "interact_info": {
        "liked_count": "1200",
        "collected_count": "300",
        "comment_count": "45",
        "share_count": "12",
    },
    "type": "normal",
}


class FakeClient:
    """按调用序号返回预设结果，模拟上游 XHS_Apis 的返回形状。"""

    def __init__(self, search_results=None, note_pages=None, profile=None):
        self.search_results = list(search_results or [])
        self.note_pages = list(note_pages or [])
        self.profile = profile if profile is not None else (True, "", {})
        self.search_calls = 0
        self.cursor_calls: list[str] = []

    def search_some_note(self, keyword, limit, sort_type_choice=0, proxies=None):
        self.search_calls += 1
        result = self.search_results[min(self.search_calls - 1, len(self.search_results) - 1)]
        if isinstance(result, Exception):
            raise result
        return result

    def get_user_note_info(self, user_id, cursor, xsec_token, xsec_source, proxies=None):
        self.cursor_calls.append(cursor)
        index = min(len(self.cursor_calls) - 1, len(self.note_pages) - 1)
        return self.note_pages[index]

    def get_user_info(self, user_id, proxies=None):
        return self.profile


@pytest.fixture
def adapter(monkeypatch):
    instance = SpiderXhsAdapter()
    monkeypatch.setattr("app.connectors.spider_xhs.time.sleep", lambda *_: None)
    return instance


def _use(adapter, client):
    monkeypatch_target = lambda: client  # noqa: E731 - 注入假客户端，绕过真实登录与依赖
    adapter._get_client = monkeypatch_target
    return client


# --- 状态与前置条件 ---------------------------------------------------------


def test_fetch_note_detail_returns_full_counts_and_body(adapter):
    class DetailClient:
        def get_note_info(self, url, proxies=None):
            return True, "", {
                "data": {
                    "items": [
                        {
                            "note_card": {
                                "note_id": "detail-1",
                                "display_title": "小个子修图别只拉长腿",
                                "desc": "三个比例细节，手机就能做",
                                "type": "normal",
                                "user": {"nickname": "修图博主", "user_id": "u-1"},
                                "interact_info": {
                                    "liked_count": "1200",
                                    "collected_count": "320",
                                    "comment_count": "45",
                                    "share_count": "18",
                                },
                            }
                        }
                    ]
                }
            }

    _use(adapter, DetailClient())
    detail = adapter.fetch_note_detail(
        "https://www.xiaohongshu.com/explore/detail-1?xsec_token=test"
    )
    assert detail["title"] == "小个子修图别只拉长腿"
    assert "三个比例" in detail["content"]
    assert detail["metrics"] == {
        "liked": "1200",
        "collected": "320",
        "comments": "45",
        "shares": "18",
    }
    assert detail["source_id"] == "detail-1"


def test_status_lists_missing_upstream_dependencies(monkeypatch):
    monkeypatch.setattr("app.connectors.spider_xhs.importlib.util.find_spec", lambda name: None)
    status = spider_xhs.status()
    assert status["missing_dependencies"] == ["curl_cffi", "execjs", "loguru"]
    assert status["ready"] is False
    assert "不绕过验证码" in status["safety"]


def test_get_client_reports_missing_cookie(adapter, monkeypatch):
    monkeypatch.setattr(
        SpiderXhsAdapter,
        "status",
        lambda self: {
            "installed": True,
            "configured": False,
            "missing_dependencies": [],
        },
    )
    with pytest.raises(RuntimeError, match="XHS_COOKIES"):
        adapter._get_client()


def test_get_client_reports_missing_dependencies(adapter, monkeypatch):
    monkeypatch.setattr(
        SpiderXhsAdapter,
        "status",
        lambda self: {
            "installed": True,
            "configured": True,
            "missing_dependencies": ["curl_cffi"],
        },
    )
    with pytest.raises(RuntimeError, match="依赖未安装") as error:
        adapter._get_client()
    assert "start.bat" in str(error.value)


# --- 标准化 -----------------------------------------------------------------


def test_normalise_note_keeps_unavailable_music_as_null():
    note = {"note_card": dict(NOTE_CARD)}
    result = SpiderXhsAdapter._normalise_note(note, keyword="通勤穿搭")
    assert result["content_id"] == "note-1"
    assert result["title"] == "三条通勤穿搭"
    assert result["author_id"] == "u-1"
    assert result["music"] is None
    assert result["content_type"] == "image"
    assert result["metrics"]["liked"] == "1200"
    assert result["url"] == "https://www.xiaohongshu.com/explore/note-1?xsec_token=abc123"
    assert result["topics"] == [{"name": "穿搭"}, {"name": "通勤"}]


def test_normalise_note_reads_video_and_music_clues():
    card = dict(NOTE_CARD)
    card["type"] = "video"
    card["video"] = {
        "consumer": {"origin_video_key": "https://video/1.mp4"},
        "capa": {"name": "夏日循环", "id": "m-9"},
    }
    result = SpiderXhsAdapter._normalise_note({"note_card": card}, keyword="")
    assert result["content_type"] == "video"
    assert result["content_format"] == "video"
    assert result["music"] == {"music_id": "m-9", "music_name": "夏日循环", "source": "platform"}
    assert "https://video/1.mp4" in result["media_refs"]


def test_normalise_note_does_not_invent_missing_metrics():
    card = {"id": "note-2", "display_title": "无互动字段"}
    result = SpiderXhsAdapter._normalise_note({"note_card": card}, keyword="")
    assert result["metrics"] == {
        "liked": None,
        "collected": None,
        "comments": None,
        "shares": None,
    }
    assert result["likes"] is None


# --- 搜索成功 / 失败 --------------------------------------------------------


def test_search_returns_normalised_notes(adapter):
    client = _use(adapter, FakeClient(search_results=[(True, "", [{"note_card": NOTE_CARD}])]))
    notes = adapter.search("通勤", limit=5)
    assert client.search_calls == 1
    assert notes[0]["source"] == "spider_xhs"
    assert notes[0]["keyword"] == "通勤"


def test_search_stops_on_login_failure_without_retry(adapter):
    client = _use(
        adapter,
        FakeClient(search_results=[(False, "300012 登录已过期", None)]),
    )
    with pytest.raises(RuntimeError, match="登录状态已失效"):
        adapter.search("通勤")
    assert client.search_calls == 1


def test_search_retries_once_on_transient_error(adapter):
    client = _use(
        adapter,
        FakeClient(
            search_results=[
                RuntimeError("Failed to perform, connection timeout"),
                (True, "", [{"note_card": NOTE_CARD}]),
            ]
        ),
    )
    notes = adapter.search("通勤")
    assert client.search_calls == 2
    assert len(notes) == 1


def test_search_caps_limit_at_one_hundred(adapter):
    captured: dict[str, int] = {}

    class _Client(FakeClient):
        def search_some_note(self, keyword, limit, sort_type_choice=0, proxies=None):
            captured["limit"] = limit
            return (True, "", [])

    _use(adapter, _Client())
    adapter.search("通勤", limit=500)
    assert captured["limit"] == 100


# --- 错误话术 ---------------------------------------------------------------


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("captcha required", "要求完成验证"),
        ("connection timed out", "连接小红书超时"),
        ("could not resolve host", "解析"),
        ("unknown boom", "unknown boom"),
    ],
)
def test_friendly_error_is_explicit(raw, expected, monkeypatch):
    monkeypatch.setattr(SpiderXhsAdapter, "_effective_proxy", classmethod(lambda cls: ("", "direct")))
    assert expected in SpiderXhsAdapter._friendly_error(RuntimeError(raw))


def test_friendly_error_mentions_manual_proxy(monkeypatch):
    monkeypatch.setattr(
        SpiderXhsAdapter,
        "_effective_proxy",
        classmethod(lambda cls: ("http://127.0.0.1:7890", "manual")),
    )
    message = SpiderXhsAdapter._friendly_error(RuntimeError("resolving timed out"))
    assert "手动代理" in message


def test_proxies_returns_none_when_direct(monkeypatch):
    monkeypatch.setattr(SpiderXhsAdapter, "_effective_proxy", classmethod(lambda cls: ("", "direct")))
    assert SpiderXhsAdapter._proxies() is None


def test_proxies_returns_pair_for_configured_proxy(monkeypatch):
    monkeypatch.setattr(
        SpiderXhsAdapter,
        "_effective_proxy",
        classmethod(lambda cls: ("http://127.0.0.1:7890", "manual")),
    )
    assert SpiderXhsAdapter._proxies() == {
        "http": "http://127.0.0.1:7890",
        "https": "http://127.0.0.1:7890",
    }


# --- 目标账号 ---------------------------------------------------------------


def test_fetch_user_notes_follows_cursor_and_respects_cap(adapter):
    pages = [
        (True, "", {"data": {"notes": [dict(NOTE_CARD, id=f"n{i}") for i in range(2)],
                             "has_more": True, "cursor": "c1"}}),
        (True, "", {"data": {"notes": [dict(NOTE_CARD, id=f"m{i}") for i in range(2)],
                             "has_more": True, "cursor": "c2"}}),
    ]
    client = _use(adapter, FakeClient(note_pages=pages))
    notes = adapter.fetch_user_notes(
        "https://www.xiaohongshu.com/user/profile/u-1?xsec_token=xyz", limit=3
    )
    assert client.cursor_calls == ["", "c1"]
    assert len(notes) == 3


def test_fetch_user_notes_stops_when_has_more_is_false(adapter):
    pages = [(True, "", {"data": {"notes": [dict(NOTE_CARD, id="n1")], "has_more": False}})]
    client = _use(adapter, FakeClient(note_pages=pages))
    notes = adapter.fetch_user_notes("https://www.xiaohongshu.com/user/profile/u-1", limit=30)
    assert len(notes) == 1
    assert client.cursor_calls == [""]


def test_fetch_user_notes_failure_is_reported(adapter):
    _use(adapter, FakeClient(note_pages=[(False, "登录状态失效", None)]))
    with pytest.raises(RuntimeError, match="登录状态已失效"):
        adapter.fetch_user_notes("https://www.xiaohongshu.com/user/profile/u-1")


def test_fetch_user_profile_maps_basic_info(adapter):
    profile = (
        True,
        "",
        {
            "data": {
                "basic_info": {
                    "nickname": "小A",
                    "desc": "做通勤穿搭",
                    "fans": 12000,
                    "follows": 30,
                    "note_num": 210,
                    "liked": 99000,
                }
            }
        },
    )
    _use(adapter, FakeClient(profile=profile))
    result = adapter.fetch_user_profile("u-1")
    assert result == {
        "author_id": "u-1",
        "name": "小A",
        "description": "做通勤穿搭",
        "follower_count": 12000,
        "following_count": 30,
        "note_count": 210,
        "likes_total": 99000,
    }


def test_fetch_user_profile_keeps_missing_fields_null(adapter):
    _use(adapter, FakeClient(profile=(True, "", {"data": {"basic_info": {"nickname": "小A"}}})))
    result = adapter.fetch_user_profile("u-1")
    assert result["follower_count"] is None
    assert result["note_count"] is None
