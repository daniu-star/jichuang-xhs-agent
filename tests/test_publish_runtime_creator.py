"""`app/publish_runtime/creator.py` 离线契约测试。

只覆盖不依赖真实浏览器的纯函数与「伪 CDP/伪 page」边界：
- 发布接口响应解析（成功/拒绝/非法 JSON 的状态机）
- CDP DOM 树遍历与属性解析
- 发布按钮状态机（found/disabled/loading/坐标）与点击行为
- 发布请求监听（只收 POST note 接口）与结果兜底判定

不启动 Chromium，全部可在 `pytest -n 4` 下离线跑。
"""
from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from app.publish_runtime import creator as creator_mod


# --------------------------------------------------------------------------- #
# 伪 CDP / 伪 page
# --------------------------------------------------------------------------- #
class _FakeCDP:
    def __init__(self, tree=None, box=None, error: BaseException | None = None) -> None:
        self.tree = tree if tree is not None else {"root": {}}
        self.box = box
        self.error = error
        self.calls: list[tuple[str, dict | None]] = []

    def send(self, method: str, params: dict | None = None):
        self.calls.append((method, params))
        if self.error is not None:
            raise self.error
        if method == "DOM.getDocument":
            return self.tree
        if method == "DOM.scrollIntoViewIfNeeded":
            return {}
        if method == "DOM.getBoxModel":
            return {"model": {"content": self.box}}
        if method == "Input.dispatchMouseEvent":
            return {}
        raise AssertionError(f"unexpected CDP call: {method}")


class _FakeContext:
    def __init__(self, cdp: _FakeCDP) -> None:
        self.cdp = cdp

    def new_cdp_session(self, page):
        return self.cdp


def _page(cdp: _FakeCDP):
    return SimpleNamespace(
        context=_FakeContext(cdp),
        url="https://creator.xiaohongshu.com/publish/publish?source=official",
    )


def _publish_button_tree(*, disabled: str = "false", loading: str = "false", with_button: bool = True):
    button = {
        "nodeName": "BUTTON",
        "nodeId": 7,
        "attributes": ["class", "submit bg-red"],
        "children": [],
    }
    shadow = {"nodeName": "#shadow-root", "nodeId": 4, "children": [button] if with_button else []}
    host = {
        "nodeName": "XHS-PUBLISH-BTN",
        "nodeId": 3,
        "attributes": ["submit-disabled", disabled, "submit-loading", loading],
        "shadowRoots": [shadow],
    }
    return {"root": {"nodeName": "HTML", "nodeId": 1, "children": [host]}}


class _Clock:
    """可推进的假时钟：避免 creator.py 里 15s/25s 的轮询把单测拖慢。"""

    def __init__(self, step: float = 1.0) -> None:
        self.t = 1000.0
        self.step = step

    def time(self) -> float:
        value = self.t
        self.t += self.step
        return value

    def sleep(self, _seconds: float) -> None:
        self.t += self.step


# --------------------------------------------------------------------------- #
# _parse_publish_response：发布接口响应状态机
# --------------------------------------------------------------------------- #
def test_parse_publish_response_success_with_note_id() -> None:
    body = json.dumps({"code": 0, "success": True, "data": {"note_id": "64f0abc"}})
    assert creator_mod._parse_publish_response(body) == (True, "64f0abc", "")


def test_parse_publish_response_rejected_keeps_platform_message() -> None:
    body = json.dumps({"code": -1, "success": False, "msg": "笔记内容违反社区规范"})
    ok, note_id, message = creator_mod._parse_publish_response(body)
    assert ok is False
    assert note_id == ""
    assert message == "笔记内容违反社区规范"


@pytest.mark.parametrize("body", ["", "not-json", "[]", "null", "123"])
def test_parse_publish_response_invalid_payload_is_not_success(body: str) -> None:
    assert creator_mod._parse_publish_response(body) == (False, "", "")


def test_parse_publish_response_reads_top_level_note_id_and_error_field() -> None:
    body = json.dumps({"success": True, "noteId": "top-level-id", "error": "partial-warning"})
    assert creator_mod._parse_publish_response(body) == (True, "top-level-id", "partial-warning")


def test_parse_publish_response_success_code_without_note_id_is_not_confirmed() -> None:
    """平台成功但不回 note_id：不能判“已发布”，只能进结果待核对。"""
    ok, note_id, message = creator_mod._parse_publish_response(json.dumps({"code": 0}))
    assert ok is False
    assert note_id == ""
    assert message == ""


# --------------------------------------------------------------------------- #
# CDP 工具：DOM 树遍历 / 属性解析
# --------------------------------------------------------------------------- #
def test_cdp_find_node_walks_children_and_shadow_roots() -> None:
    tree = {
        "nodeName": "HTML",
        "children": [
            {"nodeName": "DIV", "children": [{"nodeName": "SPAN", "nodeId": 2}]},
            {"nodeName": "#host", "shadowRoots": [{"nodeName": "BUTTON", "nodeId": 9}]},
        ],
    }
    found = creator_mod._cdp_find_node(tree, lambda node: node.get("nodeId") == 9)
    assert found is not None and found["nodeName"] == "BUTTON"
    assert creator_mod._cdp_find_node(tree, lambda node: node.get("nodeName") == "NOPE") is None


def test_cdp_attrs_pairs_and_ignores_dangling_value() -> None:
    node = {"attributes": ["class", "bg-red", "submit-disabled", "true", "broken"]}
    assert creator_mod._cdp_attrs(node) == {"class": "bg-red", "submit-disabled": "true"}
    assert creator_mod._cdp_attrs({}) == {}


# --------------------------------------------------------------------------- #
# creator_publish_state：发布按钮状态机
# --------------------------------------------------------------------------- #
def test_creator_publish_state_reads_shadow_button_center() -> None:
    cdp = _FakeCDP(tree=_publish_button_tree(), box=[10, 20, 110, 20, 110, 60, 10, 60])
    state = creator_mod.creator_publish_state(_page(cdp))
    assert state["found"] is True
    assert state["disabled"] is False
    assert state["loading"] is False
    assert (state["x"], state["y"]) == (60.0, 40.0)
    methods = [call[0] for call in cdp.calls]
    assert methods.count("DOM.scrollIntoViewIfNeeded") == 1
    assert methods.count("DOM.getBoxModel") == 1


def test_creator_publish_state_flags_disabled_and_loading() -> None:
    cdp = _FakeCDP(tree=_publish_button_tree(disabled="true", loading="true"), box=[0, 0, 0, 0, 0, 0, 0, 0])
    state = creator_mod.creator_publish_state(_page(cdp))
    assert (state["found"], state["disabled"], state["loading"]) == (True, True, True)


def test_creator_publish_state_without_host_is_not_found() -> None:
    cdp = _FakeCDP(tree={"root": {"nodeName": "HTML", "children": []}})
    state = creator_mod.creator_publish_state(_page(cdp))
    assert (state["found"], state["disabled"], state["loading"]) == (False, True, True)
    assert state["x"] == 0.0 and state["y"] == 0.0


def test_creator_publish_state_records_cdp_error_without_raising() -> None:
    cdp = _FakeCDP(error=RuntimeError("CDP disconnected"))
    state = creator_mod.creator_publish_state(_page(cdp))
    assert state["found"] is False
    assert "CDP disconnected" in state["error"]


# --------------------------------------------------------------------------- #
# creator_click_publish：点击状态机
# --------------------------------------------------------------------------- #
def test_creator_click_publish_dispatches_real_mouse_events(monkeypatch) -> None:
    monkeypatch.setattr(
        creator_mod, "creator_publish_state", lambda page: {"found": True, "disabled": False, "loading": False, "x": 12.0, "y": 34.0}
    )
    monkeypatch.setattr(creator_mod, "_pause", lambda *a, **k: None)
    cdp = _FakeCDP()
    page = _page(cdp)
    assert creator_mod.creator_click_publish(page) is True
    events = [params for method, params in cdp.calls if method == "Input.dispatchMouseEvent"]
    assert [item["type"] for item in events] == ["mousePressed", "mouseReleased"]
    assert all((item["x"], item["y"]) == (12.0, 34.0) for item in events)


def test_creator_click_publish_returns_false_when_button_never_ready(monkeypatch) -> None:
    monkeypatch.setattr(
        creator_mod, "creator_publish_state", lambda page: {"found": True, "disabled": True, "loading": True, "x": 0.0, "y": 0.0}
    )
    monkeypatch.setattr(creator_mod, "time", _Clock(step=2.0))
    cdp = _FakeCDP()
    assert creator_mod.creator_click_publish(_page(cdp)) is False
    assert [method for method, _ in cdp.calls] == []


# --------------------------------------------------------------------------- #
# _watch_publish_api：只监听真正的发布请求
# --------------------------------------------------------------------------- #
class _RecordingPage:
    def __init__(self) -> None:
        self.handlers: dict[str, object] = {}
        self.evaluated: list[str] = []

    def on(self, event: str, handler) -> None:
        self.handlers[event] = handler

    def evaluate(self, script: str):
        self.evaluated.append(script)
        return True


def test_watch_publish_api_records_only_post_note_requests() -> None:
    page = _RecordingPage()
    monitor = creator_mod._watch_publish_api(page)
    request_handler = page.handlers["request"]
    response_handler = page.handlers["response"]

    note_url = "https://creator.xiaohongshu.com/web_api/sns/v2/note/publish"
    request_handler(SimpleNamespace(url=note_url, method="POST"))
    request_handler(SimpleNamespace(url=note_url, method="GET"))
    request_handler(SimpleNamespace(url="https://creator.xiaohongshu.com/web_api/sns/v1/other", method="POST"))
    response_handler(SimpleNamespace(url=note_url, status=200, text=lambda: "x" * 5000))
    response_handler(SimpleNamespace(url="https://example.com/else", status=200, text=lambda: "ignored"))

    assert [item["url"] for item in monitor["requests"]] == [note_url]
    assert len(monitor["responses"]) == 1
    assert monitor["responses"][0]["status"] == 200
    # 事件回调不再读 body（同步 Playwright 里读 fetch 响应体会阻塞派发），
    # 正文由页面内捕获器提供，因此这里是空串。
    assert monitor["responses"][0]["body"] == ""
    assert page.evaluated, "未安装页面内发布响应捕获器"


def test_publish_capture_entries_reads_page_state_and_survives_closed_page() -> None:
    class _CapturePage:
        def __init__(self, entries, error: Exception | None = None) -> None:
            self.entries = entries
            self.error = error

        def evaluate(self, script: str):
            if self.error:
                raise self.error
            return self.entries

    entries = creator_mod.publish_capture_entries(_CapturePage([{"url": "u", "status": 200, "body": "b"}]))
    assert entries == [{"url": "u", "status": 200, "body": "b"}]
    assert creator_mod.publish_capture_entries(_CapturePage(None, RuntimeError("closed"))) == []
    assert creator_mod.publish_capture_entries(_CapturePage("not-a-list")) == []


# --------------------------------------------------------------------------- #
# creator_result：无接口响应时的兜底判定
# --------------------------------------------------------------------------- #
class _ResultPage:
    def __init__(self, url: str, text: str = "") -> None:
        self.url = url
        self._text = text

    def evaluate(self, _script: str) -> str:
        return self._text[:4000]


def test_creator_result_reads_note_id_from_url(monkeypatch) -> None:
    monkeypatch.setattr(creator_mod, "time", _Clock())
    page = _ResultPage("https://www.xiaohongshu.com/explore/64f0abc123def4567890ab12")
    truth = creator_mod.creator_result(page, "https://creator.xiaohongshu.com/publish/publish")
    assert truth.state == "confirmed"
    assert truth.source == "note_id_url"
    assert truth.platform_url.endswith("/explore/64f0abc123def4567890ab12")


def test_creator_result_treats_success_text_as_unknown(monkeypatch) -> None:
    """成功文案只能说明“可能成功”；没有 note_id 前不能记 confirmed（T1.2）。"""
    monkeypatch.setattr(creator_mod, "time", _Clock())
    page = _ResultPage("https://creator.xiaohongshu.com/publish/publish?x=1", text="笔记发布成功")
    truth = creator_mod.creator_result(page, "https://creator.xiaohongshu.com/publish/publish")
    assert truth.state == "unknown_publish_state"
    assert truth.source == "success_text"
    assert truth.platform_url == "https://creator.xiaohongshu.com/publish/publish?x=1"


def test_creator_result_does_not_treat_leaving_publish_page_as_success(monkeypatch) -> None:
    """登录/风控页也会离开 /publish/publish；不能再据此判“已发布”。"""
    monkeypatch.setattr(creator_mod, "time", _Clock(step=5.0))
    original = "https://creator.xiaohongshu.com/publish/publish"
    page = _ResultPage(
        "https://creator.xiaohongshu.com/login?redirect=/publish/publish",
        text="请扫码登录",
    )
    truth = creator_mod.creator_result(page, original)
    assert truth.state == "unknown_publish_state"
    assert truth.source == "no_confirmation"
    assert truth.platform_url == original


def test_creator_result_timeout_returns_unknown(monkeypatch) -> None:
    monkeypatch.setattr(creator_mod, "time", _Clock(step=5.0))
    original = "https://creator.xiaohongshu.com/publish/publish"
    page = _ResultPage(original, text="请稍候")
    truth = creator_mod.creator_result(page, original)
    assert truth.state == "unknown_publish_state"
    assert truth.source == "no_confirmation"


def test_is_publish_api_only_accepts_post_note_like_endpoints() -> None:
    base = "https://edith.xiaohongshu.com"
    assert creator_mod._is_publish_api(base + "/web_api/sns/v2/note", "POST")
    assert creator_mod._is_publish_api(base + "/web_api/sns/v2/note/publish", "post")
    assert not creator_mod._is_publish_api(base + "/web_api/sns/v2/note", "GET")
    assert not creator_mod._is_publish_api(base + "/web_api/sns/v2/feed", "POST")
    assert not creator_mod._is_publish_api(base + "/api/other", "POST")


def test_response_outcome_reads_nested_note_id() -> None:
    note_id = "0123456789abcdef01234567"
    body = json.dumps({"success": True, "data": {"note": {"note_id": note_id}}})
    state, parsed, _ = creator_mod._response_outcome(body)
    assert state == creator_mod.RESULT_CONFIRMED
    assert parsed == note_id


def test_response_outcome_success_without_note_id_is_unknown() -> None:
    state, parsed, _ = creator_mod._response_outcome('{"success":true,"data":{}}')
    assert state == creator_mod.RESULT_UNKNOWN
    assert parsed == ""
