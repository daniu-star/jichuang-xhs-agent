from __future__ import annotations

import json

from app import publish_worker


def test_parse_publish_response_success_with_note_id():
    body = json.dumps({"success": True, "code": 0, "data": {"note_id": "66abc"}})
    assert publish_worker._parse_publish_response(body) == (True, "66abc", "")


def test_parse_publish_response_platform_rejection():
    body = json.dumps({"success": False, "code": 1001, "msg": "图片仍在处理中"})
    ok, note_id, message = publish_worker._parse_publish_response(body)
    assert ok is False
    assert note_id == ""
    assert message == "图片仍在处理中"


def test_parse_publish_response_invalid_body():
    assert publish_worker._parse_publish_response("not-json") == (False, "", "")


def test_watch_publish_api_captures_only_note_post():
    class FakePage:
        def __init__(self):
            self.handlers = {}

        def on(self, event, handler):
            self.handlers[event] = handler

    class FakeRequest:
        def __init__(self, url, method="POST"):
            self.url = url
            self.method = method

    class FakeResponse:
        def __init__(self, url, status=200, body=""):
            self.url = url
            self.status = status
            self._body = body

        def text(self):
            return self._body

    page = FakePage()
    monitor = publish_worker._watch_publish_api(page)
    page.handlers["request"](FakeRequest("https://edith.xiaohongshu.com/web_api/sns/v2/note"))
    page.handlers["request"](FakeRequest("https://edith.xiaohongshu.com/web_api/sns/v2/note", "GET"))
    page.handlers["response"](FakeResponse("https://edith.xiaohongshu.com/web_api/sns/v2/note"))
    page.handlers["response"](FakeResponse("https://example.com/other"))

    assert len(monitor["requests"]) == 1
    assert len(monitor["responses"]) == 1
    assert monitor["responses"][0]["status"] == 200
