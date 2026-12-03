"""`app/publish_runtime/flow.py` 离线契约测试。

`_run_creator_flow` 是真实创作者页的主状态机：账号识别 → 上传 → 填表 →
等待人工确认 → 发布结果。这里用伪 page + monkeypatch 替身化浏览器边界，
断言的是「状态、failure_code、动作序列」，不启动 Chromium。

全部用例可在 `pytest -n 4` 下离线跑。
"""
from __future__ import annotations

import json
from types import SimpleNamespace
from pathlib import Path

import pytest

from app.publish_runtime import flow as flow_mod
from app.services.xhs_capability.contracts import RESULT_UNKNOWN, ResultTruth

CREATOR_URL = "https://creator.xiaohongshu.com/publish/publish?source=official"


# --------------------------------------------------------------------------- #
# 伪 page / 假时钟 / 记录器
# --------------------------------------------------------------------------- #
class _Page:
    def __init__(self, url: str = CREATOR_URL) -> None:
        self.url = url
        self.closed = False
        self.handlers: dict[str, object] = {}
        self.goto_calls: list[str] = []
        self.cleared = False
        self.context = SimpleNamespace(clear_cookies=self._clear_cookies)

    def _clear_cookies(self) -> None:
        self.cleared = True

    def goto(self, url: str, **_kwargs) -> None:
        self.goto_calls.append(url)
        self.url = url

    def on(self, event: str, handler) -> None:
        self.handlers[event] = handler

    def is_closed(self) -> bool:
        return self.closed


class _Clock:
    def __init__(self, step: float = 1.0) -> None:
        self.t = 1000.0
        self.step = step

    def time(self) -> float:
        value = self.t
        self.t += self.step
        return value

    def sleep(self, _seconds: float) -> None:
        self.t += self.step


def _recorders():
    actions: list[tuple[str, str, dict]] = []
    stops: list[tuple[str, str]] = []

    def act(stage: str, action: str, **kwargs) -> None:
        actions.append((stage, action, kwargs))

    def stop_for(signal: str, page, stage: str) -> dict:
        stops.append((signal, stage))
        return {"status": "paused_manual", "labels": [signal]}

    return actions, stops


def _session(tmp_path: Path) -> Path:
    session_dir = tmp_path / "session"
    session_dir.mkdir(parents=True, exist_ok=True)
    return session_dir


def _status(session_dir: Path) -> dict:
    return json.loads((session_dir / "status.json").read_text(encoding="utf-8"))


def _write_command(session_dir: Path, action: str) -> None:
    (session_dir / "command.json").write_text(json.dumps({"action": action}), encoding="utf-8")


def _patch_ok(monkeypatch, *, identity=("alice", "https://img/avatar.png"), upload=(True, 2)):
    """把浏览器边界全部替换为成功替身；未显式覆盖的行为默认成功。"""
    monkeypatch.setattr(flow_mod, "creator_identity", lambda page: identity)
    monkeypatch.setattr(flow_mod, "_save_account_cookies", lambda *a, **k: None)
    monkeypatch.setattr(flow_mod, "_wait_creator_identity", lambda page, previous="", timeout=300.0: ("bob", "https://img/bob.png"))
    monkeypatch.setattr(flow_mod, "creator_choose_image_tab", lambda page: True)
    monkeypatch.setattr(flow_mod, "creator_upload_images", lambda page, images: upload)
    monkeypatch.setattr(flow_mod, "creator_fill_title", lambda page, title: True)
    monkeypatch.setattr(flow_mod, "creator_fill_body", lambda page, body: True)
    monkeypatch.setattr(flow_mod, "_creator_preview", lambda *a, **k: "preview.png")
    monkeypatch.setattr(flow_mod, "save_debug_snapshot", lambda *a, **k: None)
    monkeypatch.setattr(flow_mod, "_pause", lambda *a, **k: None)
    monkeypatch.setattr(flow_mod, "_refresh_heartbeat", lambda *a, **k: None)
    monkeypatch.setattr(flow_mod, "detect_anomaly", lambda page: "")


def _run(monkeypatch, session_dir: Path, page: _Page, *, mode="dry_run", publish_form="image_text", allow_unbound=False, depth=0, actions=None, stops=None, **overrides):
    if actions is None:
        actions, stops = _recorders()

    def act(stage: str, action: str, **kwargs) -> None:
        actions.append((stage, action, kwargs))

    def stop_for(signal: str, page, stage: str):
        stops.append((signal, stage))
        return {"status": "paused_manual", "labels": [signal]}

    kwargs = dict(
        title="标题",
        body="正文",
        images=["a.png"],
        tags=["tag1"],
        mode=mode,
        publish_form=publish_form,
        allow_unbound=allow_unbound,
        depth=depth,
        act=act,
        stop_for=stop_for,
    )
    kwargs.update(overrides)
    flow_mod._run_creator_flow(page, session_dir, **kwargs)
    return actions, stops


# --------------------------------------------------------------------------- #
# 1. 开场熔断：检测到异常立即停，不做账号识别
# --------------------------------------------------------------------------- #
def test_flow_stops_on_anomaly_before_identity(monkeypatch, tmp_path) -> None:
    _patch_ok(monkeypatch)
    monkeypatch.setattr(flow_mod, "detect_anomaly", lambda page: "login_expired")

    def _boom(page):
        raise AssertionError("异常时不应继续读取账号")

    monkeypatch.setattr(flow_mod, "creator_identity", _boom)
    actions, stops = _run(monkeypatch, _session(tmp_path), _Page())
    assert stops == [("login_expired", "creator_open")]
    assert [action for _stage, action, _kw in actions] == ["creator_goto"]


# --------------------------------------------------------------------------- #
# 2. 账号识别不到：默认失败态 + failure_code=account_unreadable
# --------------------------------------------------------------------------- #
def test_flow_fails_when_creator_identity_missing(monkeypatch, tmp_path) -> None:
    _patch_ok(monkeypatch, identity=("", ""))
    session_dir = _session(tmp_path)
    _run(monkeypatch, session_dir, _Page(), allow_unbound=False)
    status = _status(session_dir)
    assert status["status"] == "failed"
    assert status["failure_code"] == "account_unreadable"
    assert status["error_stage"] == "creator_identity"


# --------------------------------------------------------------------------- #
# 3. allow_unbound：先写 waiting_login，等到登录后再继续
# --------------------------------------------------------------------------- #
def test_flow_waits_for_login_when_unbound_allowed(monkeypatch, tmp_path) -> None:
    _patch_ok(monkeypatch, identity=("", ""))
    session_dir = _session(tmp_path)
    seen: list[str] = []
    real_write = flow_mod.write_status

    def _tracking_write(*args, **kwargs):
        seen.append(args[1])
        return real_write(*args, **kwargs)

    monkeypatch.setattr(flow_mod, "write_status", _tracking_write)
    _run(monkeypatch, session_dir, _Page(), allow_unbound=True)
    assert "waiting_login" in seen
    status = _status(session_dir)
    assert status["status"] == "ready_for_confirmation"
    assert "演练完成" in status["message"]


# --------------------------------------------------------------------------- #
# 4. image_only：跳过标题/正文填写
# --------------------------------------------------------------------------- #
def test_flow_image_only_skips_title_and_body(monkeypatch, tmp_path) -> None:
    _patch_ok(monkeypatch)

    def _unexpected(*_a, **_k):
        raise AssertionError("image_only 不应填写标题/正文")

    monkeypatch.setattr(flow_mod, "creator_fill_title", _unexpected)
    monkeypatch.setattr(flow_mod, "creator_fill_body", _unexpected)
    actions, _stops = _run(monkeypatch, _session(tmp_path), _Page(), publish_form="image_only")
    names = [action for _stage, action, _kw in actions]
    assert names.count("skip_image_only") == 2
    assert "creator_fill_title" not in names
    assert "creator_fill_body" not in names


# --------------------------------------------------------------------------- #
# 5. 上传失败 → structure_changed 熔断
# --------------------------------------------------------------------------- #
def test_flow_stops_when_upload_fails(monkeypatch, tmp_path) -> None:
    _patch_ok(monkeypatch, upload=(False, 0))
    _actions, stops = _run(monkeypatch, _session(tmp_path), _Page())
    assert stops == [("structure_changed", "creator_upload_images")]


# --------------------------------------------------------------------------- #
# 6. 填标题失败 → structure_changed 熔断
# --------------------------------------------------------------------------- #
def test_flow_stops_when_fill_title_fails(monkeypatch, tmp_path) -> None:
    _patch_ok(monkeypatch)
    monkeypatch.setattr(flow_mod, "creator_fill_title", lambda page, title: False)
    _actions, stops = _run(monkeypatch, _session(tmp_path), _Page())
    assert stops == [("structure_changed", "creator_fill_title")]


# --------------------------------------------------------------------------- #
# 7/8/9/10. live 模式发布分支：成功 / 平台拒绝 / 无请求 / 无响应
# --------------------------------------------------------------------------- #
def _patch_publish(
    monkeypatch, *, state=None, click=True, monitor=None, result=None
):
    truth = (
        result
        if isinstance(result, ResultTruth)
        else ResultTruth(RESULT_UNKNOWN, source="no_confirmation")
    )
    monkeypatch.setattr(
        flow_mod, "creator_publish_state", lambda page: state or {"found": True, "disabled": False, "loading": False, "x": 1.0, "y": 2.0}
    )
    monkeypatch.setattr(flow_mod, "creator_click_publish", lambda page: click)
    monkeypatch.setattr(flow_mod, "_watch_publish_api", lambda page: monitor or {"requests": [], "responses": []})
    monkeypatch.setattr(flow_mod, "creator_result", lambda page, original_url: truth)


def _live_page(session_dir: Path, command="publish") -> _Page:
    _write_command(session_dir, command)
    return _Page()


def test_flow_publishes_when_platform_returns_note_id(monkeypatch, tmp_path) -> None:
    _patch_ok(monkeypatch)
    session_dir = _session(tmp_path)
    note_id = "64f0abc123def4567890ab12"
    _patch_publish(
        monkeypatch,
        monitor={"requests": [{"url": "https://creator.xiaohongshu.com/web_api/sns/v2/note", "at": 1.0}],
                 "responses": [{"status": 200, "body": json.dumps({"code": 0, "data": {"note_id": note_id}})}]},
    )
    monkeypatch.setattr(flow_mod, "time", _Clock(step=0.5))
    _run(monkeypatch, session_dir, _live_page(session_dir), mode="live")
    status = _status(session_dir)
    assert status["status"] == "published"
    assert status["platform_url"].endswith(note_id)


def test_flow_marks_rejected_when_platform_rejects(monkeypatch, tmp_path) -> None:
    _patch_ok(monkeypatch)
    session_dir = _session(tmp_path)
    _patch_publish(
        monkeypatch,
        monitor={"requests": [{"url": "note", "at": 1.0}],
                 "responses": [{"status": 200, "body": json.dumps({"code": -1, "msg": "内容违规"})}]},
    )
    monkeypatch.setattr(flow_mod, "time", _Clock(step=0.5))
    _run(monkeypatch, session_dir, _live_page(session_dir), mode="live")
    status = _status(session_dir)
    assert status["status"] == "failed"
    assert status["failure_code"] == "publish_rejected"
    assert "内容违规" in status["message"]


def test_flow_fails_when_click_produces_no_request(monkeypatch, tmp_path) -> None:
    _patch_ok(monkeypatch)
    session_dir = _session(tmp_path)
    _patch_publish(monkeypatch, monitor={"requests": [], "responses": []})
    monkeypatch.setattr(flow_mod, "time", _Clock(step=10.0))
    _run(monkeypatch, session_dir, _live_page(session_dir), mode="live")
    status = _status(session_dir)
    assert status["status"] == "failed"
    assert status["failure_code"] == "publish_request_missing"


def test_flow_marks_result_unknown_without_response(monkeypatch, tmp_path) -> None:
    _patch_ok(monkeypatch)
    session_dir = _session(tmp_path)
    _patch_publish(
        monkeypatch,
        monitor={"requests": [{"url": "note", "at": 1.0}], "responses": []},
    )
    monkeypatch.setattr(flow_mod, "time", _Clock(step=10.0))
    _run(monkeypatch, session_dir, _live_page(session_dir), mode="live")
    status = _status(session_dir)
    assert status["status"] == "result_unknown"
    assert status["failure_code"] == "publish_result_unknown"
    assert "不会自动重试" in status["message"]


def test_flow_uses_page_capture_body_when_monitor_has_no_response(monkeypatch, tmp_path) -> None:
    """同步 Playwright 的 response 事件不保证带正文；页面内捕获器优先。"""
    _patch_ok(monkeypatch)
    session_dir = _session(tmp_path)
    note_id = "0123456789abcdef01234567"
    _patch_publish(
        monkeypatch,
        monitor={"requests": [{"url": "note", "at": 1.0}], "responses": []},
    )
    monkeypatch.setattr(
        flow_mod,
        "publish_capture_entries",
        lambda page: [
            {
                "url": "https://edith.xiaohongshu.com/web_api/sns/v2/note",
                "status": 200,
                "body": json.dumps({"code": 0, "data": {"note_id": note_id}}),
            }
        ],
    )
    monkeypatch.setattr(flow_mod, "time", _Clock(step=0.5))
    _run(monkeypatch, session_dir, _live_page(session_dir), mode="live")
    status = _status(session_dir)
    assert status["status"] == "published"
    assert status["platform_url"].endswith(note_id)


def test_flow_marks_unknown_when_response_body_unreadable(monkeypatch, tmp_path) -> None:
    _patch_ok(monkeypatch)
    session_dir = _session(tmp_path)
    _patch_publish(
        monkeypatch,
        monitor={"requests": [{"url": "note", "at": 1.0}], "responses": [{"status": 200, "body": ""}]},
    )
    monkeypatch.setattr(flow_mod, "publish_capture_entries", lambda page: [])
    monkeypatch.setattr(flow_mod, "time", _Clock(step=0.5))
    _run(monkeypatch, session_dir, _live_page(session_dir), mode="live")
    status = _status(session_dir)
    assert status["status"] == "result_unknown"
    assert status["failure_code"] == "publish_response_unreadable"


# --------------------------------------------------------------------------- #
# 11/12. 取消与账号切换上限
# --------------------------------------------------------------------------- #
def test_flow_cancels_on_command(monkeypatch, tmp_path) -> None:
    _patch_ok(monkeypatch)
    session_dir = _session(tmp_path)
    monkeypatch.setattr(flow_mod, "time", _Clock(step=0.5))
    _run(monkeypatch, session_dir, _live_page(session_dir, command="cancel"), mode="live")
    status = _status(session_dir)
    assert status["status"] == "cancelled"
    assert "已取消" in status["message"]


def test_flow_rejects_too_many_account_switches(monkeypatch, tmp_path) -> None:
    _patch_ok(monkeypatch)
    session_dir = _session(tmp_path)
    monkeypatch.setattr(flow_mod, "time", _Clock(step=0.5))
    _run(monkeypatch, session_dir, _live_page(session_dir, command="switch_account"), mode="live", depth=5)
    status = _status(session_dir)
    assert status["status"] == "failed"
    assert status["failure_code"] == "too_many_account_switches"
