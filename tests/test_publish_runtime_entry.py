"""entry.main() 离线契约测试：发布 Worker 状态机与失败语义。

设计原则（与 ``tests/test_publish_runtime_flow.py`` 一致）：
- 不启动真实浏览器 / 不连 Playwright 驱动：``sync_playwright``、``launch_with_retry``
  以及全部 DOM 动作都被替身化，浏览器上下文用记录型伪对象；
- 只断言「对外可观察的契约」：``status.json`` 的状态 / message / error_stage /
  failure_code，``actions.jsonl`` 的阶段与动作，以及关闭顺序；
- 用假时钟替换 ``entry.time``，让 1800s 的确认等待可离线、秒级跑完。
"""
from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from app.publish_runtime import entry
from app.publish_runtime import launch as launch_mod
from app.publish_runtime.launch import (
    LAUNCH_ERROR_FILENAME,
    LAUNCH_FAILED_MESSAGE,
    PROFILE_IN_USE_MESSAGE,
)

SESSION_ID = "sess-qa-entry"
TITLE = "标题一行"
BODY = "正文内容"


# --------------------------------------------------------------------------- #
# 伪对象
# --------------------------------------------------------------------------- #
class _FakePage:
    def __init__(self, url: str = "http://127.0.0.1:18999/publish") -> None:
        self.url = url
        self.gotos: list[tuple[str, str | None, int | None]] = []
        self.closed = False

    def goto(self, url: str, wait_until: str | None = None, timeout: int | None = None) -> None:
        self.gotos.append((url, wait_until, timeout))

    def wait_for_timeout(self, ms: int) -> None:
        return None

    def is_closed(self) -> bool:
        if isinstance(self.closed, BaseException):
            raise self.closed
        return bool(self.closed)


class _FakeContext:
    def __init__(self) -> None:
        self.pages: list[_FakePage] = []
        self.browser = object()
        self.cookies: list[dict] = []
        self.cleared = 0
        self.closed = 0

    def new_page(self) -> _FakePage:
        page = _FakePage()
        self.pages.append(page)
        return page

    def add_cookies(self, items: list[dict]) -> None:
        self.cookies.extend(items)

    def clear_cookies(self) -> None:
        self.cleared += 1

    def close(self) -> None:
        self.closed += 1


class _FakeChromium:
    def __init__(self, context: _FakeContext) -> None:
        self.context = context
        self.launch_kwargs: list[dict] = []

    def launch_persistent_context(self, **kwargs):
        self.launch_kwargs.append(kwargs)
        return self.context


class _FakeSync:
    def __init__(self, context: _FakeContext) -> None:
        self.context = context
        self.playwright = SimpleNamespace(chromium=_FakeChromium(context))

    def start(self):
        return self.playwright


class _FakeWatchdog:
    instances: list["_FakeWatchdog"] = []

    def __init__(self, *, session_dir: Path, task_id: str, stage: str) -> None:
        self.session_dir = session_dir
        self.task_id = task_id
        self.stage = stage
        self.stalled = False
        self.forced = False
        self.forced_reason = ""
        self.forced_at = ""
        self.stopped = 0
        _FakeWatchdog.instances.append(self)

    def stop(self) -> None:
        self.stopped += 1


class _FakeTime:
    """每次读 time() 前进 step 秒；sleep 只记录不真睡。"""

    def __init__(self, step: float = 600.0) -> None:
        self.current = 0.0
        self.step = step
        self.sleeps: list[float] = []

    def time(self) -> float:
        self.current += self.step
        return self.current

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)


class _FakeSettings:
    def __init__(self, base: Path, *, sandbox: bool = True) -> None:
        self.publish_sessions_dir = base / "sessions"
        self.browser_profile_dir = base / "browser-profile"
        self.data_dir = base / "data"
        self.playwright_headless = False
        self.playwright_channel = "chromium"
        self.playwright_executable = ""
        self.sandbox_publish = sandbox
        self.publish_base_url = "http://127.0.0.1:18999"
        self.xhs_cookies = ""


class _Recorder:
    def __init__(self, result=None) -> None:
        self.calls: list[tuple[tuple, dict]] = []
        self.result = result

    def __call__(self, *args, **kwargs):
        self.calls.append((args, kwargs))
        return self.result


# --------------------------------------------------------------------------- #
# 夹具
# --------------------------------------------------------------------------- #
def _write_payload(base: Path, **overrides) -> Path:
    session_dir = base / "sessions" / SESSION_ID
    session_dir.mkdir(parents=True)
    payload = {
        "task_id": "task-qa-entry",
        "title": TITLE,
        "body": BODY,
        "publish_mode": "image_text",
        "images": ["a.png", "b.png"],
        "tags": ["标签"],
        "mode": "live",
        "publish_form": "image_text",
        "account_id": "acct-default",
        "account_key": "",
        "parent_pid": 0,
        "parent_token": "",
        "profile_dir": str(base / "browser-profile"),
    }
    payload.update(overrides)
    (session_dir / "payload.json").write_text(
        json.dumps(payload, ensure_ascii=False), encoding="utf-8"
    )
    return session_dir


def _read_status(session_dir: Path) -> dict:
    return json.loads((session_dir / "status.json").read_text(encoding="utf-8"))


def _read_actions(session_dir: Path) -> list[dict]:
    path = session_dir / "actions.jsonl"
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _action_names(session_dir: Path) -> list[str]:
    return [item.get("action", "") for item in _read_actions(session_dir)]


def _write_command(session_dir: Path, action: str) -> None:
    (session_dir / "command.json").write_text(
        json.dumps({"action": action}, ensure_ascii=False), encoding="utf-8"
    )


def _install(
    monkeypatch,
    tmp_path: Path,
    *,
    sandbox: bool = True,
    launch_error: BaseException | None = None,
    anomaly: str = "",
    click_publish: bool = True,
    upload=(True, 2),
    fill_ok: bool = True,
    type_ok: bool = True,
    click_text_with_image: bool = True,
    click_generate: bool = True,
    write_another=(-1,),
    click_publish_note: bool = True,
    publish_result: bool = True,
    parent_alive: bool = True,
    publish_account_cookies: list[dict] | None = None,
    global_cookies: list[dict] | None = None,
):
    """把 main() 的外部边界全部替换为替身，返回记录器字典。"""
    base = tmp_path
    session_dir = _write_payload(base)
    context = _FakeContext()
    settings = _FakeSettings(base, sandbox=sandbox)
    monkeypatch.setattr(entry, "settings", settings)
    monkeypatch.setattr(launch_mod, "settings", SimpleNamespace(data_dir=base / "data"))

    wait_another = iter(write_another)

    def _click_write_another(page):
        value = next(wait_another, False)
        if value == -1:  # 默认：一次都不触发
            return False
        return bool(value)

    rec = {
        "pause": _Recorder(),
        "snapshot": _Recorder(),
        "click_publish": _Recorder(click_publish),
        "click_upload": _Recorder(True),
        "upload_images": _Recorder(upload),
        "fill_title": _Recorder(fill_ok),
        "type_text": _Recorder(type_ok),
        "click_text_with_image": _Recorder(click_text_with_image),
        "click_generate": _Recorder(click_generate),
        "click_write_another": _Recorder(),
        "click_publish_note": _Recorder(click_publish_note),
        "wait_result": _Recorder(publish_result),
        "detect_anomaly": _Recorder(anomaly),
        "parent_alive": _Recorder(parent_alive),
        "cleanup_stale": _Recorder(),
        "close_browser": _Recorder([{"name": "page", "ok": True}]),
        "close_playwright": _Recorder([]),
        "record_cleanup": _Recorder(),
        "log_cleanup": _Recorder(),
        "run_creator_flow": _Recorder(),
        "cookie_items": _Recorder(global_cookies or []),
        "sync_playwright": None,
    }

    def _click_write_another_recorded(page):
        rec["click_write_another"].calls.append(((page,), {}))
        return _click_write_another(page)

    monkeypatch.setattr(entry, "_pause", rec["pause"])
    monkeypatch.setattr(entry, "save_debug_snapshot", rec["snapshot"])
    monkeypatch.setattr(entry, "click_publish_button", rec["click_publish"])
    monkeypatch.setattr(entry, "click_upload_image_text", rec["click_upload"])
    monkeypatch.setattr(entry, "upload_images", rec["upload_images"])
    monkeypatch.setattr(entry, "fill_title", rec["fill_title"])
    monkeypatch.setattr(entry, "type_text_content", rec["type_text"])
    monkeypatch.setattr(entry, "click_text_with_image", rec["click_text_with_image"])
    monkeypatch.setattr(entry, "click_generate_image", rec["click_generate"])
    monkeypatch.setattr(entry, "click_write_another", _click_write_another_recorded)
    monkeypatch.setattr(entry, "click_publish_note", rec["click_publish_note"])
    monkeypatch.setattr(entry, "wait_publish_result", rec["wait_result"])
    monkeypatch.setattr(entry, "detect_anomaly", rec["detect_anomaly"])
    monkeypatch.setattr(entry, "_parent_alive", rec["parent_alive"])
    monkeypatch.setattr(entry, "_cleanup_stale_browser", rec["cleanup_stale"])
    monkeypatch.setattr(entry, "close_browser_resources", rec["close_browser"])
    monkeypatch.setattr(entry, "close_playwright_connection", rec["close_playwright"])
    monkeypatch.setattr(entry, "record_cleanup", rec["record_cleanup"])
    monkeypatch.setattr(entry, "log_cleanup_action", rec["log_cleanup"])
    monkeypatch.setattr(entry, "_run_creator_flow", rec["run_creator_flow"])
    monkeypatch.setattr(entry, "cookie_items", rec["cookie_items"])
    monkeypatch.setattr(entry, "_CloseWatchdog", _FakeWatchdog)
    monkeypatch.setattr(entry, "time", _FakeTime())
    _FakeWatchdog.instances.clear()

    fake_sync = _FakeSync(context)
    rec["sync_playwright"] = fake_sync
    monkeypatch.setattr("playwright.sync_api.sync_playwright", lambda: fake_sync)

    def _fake_launch_with_retry(launch, *, on_attempt, profile_dir):
        if launch_error is not None:
            on_attempt(
                {
                    "attempt": 1,
                    "ok": False,
                    "error": str(launch_error),
                    "seconds": 0.01,
                    "classification": "other",
                }
            )
            raise launch_error
        record = {"attempt": 1, "ok": True, "error": "", "seconds": 0.01}
        on_attempt(record)
        return launch(), [record]

    monkeypatch.setattr(entry, "launch_with_retry", _fake_launch_with_retry)

    if publish_account_cookies is not None:
        import app.services.publish_accounts as publish_accounts

        monkeypatch.setattr(
            publish_accounts,
            "load_cookie_items",
            lambda key: list(publish_account_cookies),
        )

    return session_dir, context, rec


# --------------------------------------------------------------------------- #
# 启动失败 / 资源收尾
# --------------------------------------------------------------------------- #
def test_launch_failure_writes_actionable_failed(monkeypatch, tmp_path: Path) -> None:
    session_dir, _context, rec = _install(
        monkeypatch, tmp_path, launch_error=RuntimeError("boom: no chrome")
    )

    entry.main(SESSION_ID)

    status = _read_status(session_dir)
    assert status["status"] == "failed"
    assert status["failure_code"] == "browser_launch_failed"
    assert status["error_stage"] == "launch_browser"
    assert status["message"] == LAUNCH_FAILED_MESSAGE
    assert (session_dir / LAUNCH_ERROR_FILENAME).exists()
    assert (tmp_path / "data" / "logs" / "launch_errors").is_dir()

    names = _action_names(session_dir)
    assert "launch_browser_attempt" in names
    assert "launch_browser_failed" in names
    # 失败也要走统一收尾，不能把空上下文留在进程里
    assert len(rec["close_browser"].calls) == 1
    assert len(rec["record_cleanup"].calls) == 1
    assert _FakeWatchdog.instances[-1].stopped == 1


def test_profile_in_use_failure_uses_playbook_message(monkeypatch, tmp_path: Path) -> None:
    session_dir, _context, _rec = _install(
        monkeypatch,
        tmp_path,
        launch_error=RuntimeError("Chromium exitCode=21 profile in use"),
    )

    entry.main(SESSION_ID)

    assert _read_status(session_dir)["message"] == PROFILE_IN_USE_MESSAGE


def test_cleanup_runs_on_success_path(monkeypatch, tmp_path: Path) -> None:
    session_dir, _context, rec = _install(monkeypatch, tmp_path)
    _write_command(session_dir, "cancel")

    entry.main(SESSION_ID)

    assert len(rec["close_browser"].calls) == 1
    args = rec["close_browser"].calls[0][0]
    assert len(args) >= 3  # page, context, browser
    kwargs = rec["close_browser"].calls[0][1]
    assert kwargs["session_dir"] == session_dir
    cleanup_kwargs = rec["record_cleanup"].calls[0][1]
    assert cleanup_kwargs["stalled"] is False


# --------------------------------------------------------------------------- #
# sandbox 正常链路：确认 → 发布 / 取消 / 超时
# --------------------------------------------------------------------------- #
def test_sandbox_image_text_publishes_on_confirmation(monkeypatch, tmp_path: Path) -> None:
    session_dir, _context, rec = _install(monkeypatch, tmp_path)
    _write_command(session_dir, "publish")

    entry.main(SESSION_ID)

    status = _read_status(session_dir)
    assert status["status"] == "published"
    assert "沙盒模拟站点发布成功" in status["message"]
    names = _action_names(session_dir)
    assert "ready_for_confirmation" in names
    assert "publish_confirm" in names
    assert "click_publish_note" in names
    assert "result_check" in names
    assert rec["type_text"].calls[0][0][1] == BODY


def test_publish_result_unknown_is_not_retried(monkeypatch, tmp_path: Path) -> None:
    session_dir, _context, _rec = _install(monkeypatch, tmp_path, publish_result=False)
    _write_command(session_dir, "publish")

    entry.main(SESSION_ID)

    status = _read_status(session_dir)
    assert status["status"] == "result_unknown"
    assert status["error_stage"] == "result_check"
    assert "不会自动重试" in status["message"]
    # 未知结果只能人工核对：不允许出现第二次点击发布
    assert _action_names(session_dir).count("click_publish_note") == 1


def test_cancel_command_cancels_without_publishing(monkeypatch, tmp_path: Path) -> None:
    session_dir, _context, _rec = _install(monkeypatch, tmp_path)
    _write_command(session_dir, "cancel")

    entry.main(SESSION_ID)

    status = _read_status(session_dir)
    assert status["status"] == "cancelled"
    assert status["message"] == "发布会话已取消"
    assert "click_publish_note" not in _action_names(session_dir)


def test_wait_timeout_cancels(monkeypatch, tmp_path: Path) -> None:
    session_dir, _context, _rec = _install(monkeypatch, tmp_path)
    monkeypatch.setattr(entry, "time", _FakeTime(step=900.0))

    entry.main(SESSION_ID)

    status = _read_status(session_dir)
    assert status["status"] == "cancelled"
    assert "等待确认超时" in status["message"]
    assert "wait_timeout" in _action_names(session_dir)


def test_parent_exit_cancels_before_touching_browser(monkeypatch, tmp_path: Path) -> None:
    session_dir, _context, rec = _install(monkeypatch, tmp_path, parent_alive=False)
    payload_path = session_dir / "payload.json"
    payload = json.loads(payload_path.read_text(encoding="utf-8"))
    payload["parent_pid"] = 43210
    payload["parent_token"] = "tok"
    payload_path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    entry.main(SESSION_ID)

    assert _read_status(session_dir)["message"] == "服务进程已退出，任务已终止"
    assert rec["sync_playwright"].context.pages == []
    # 没启动浏览器也不允许漏收尾
    assert len(_FakeWatchdog.instances) == 1


# --------------------------------------------------------------------------- #
# 结构漂移 / 页面异常：停止并转人工，不降级、不重试
# --------------------------------------------------------------------------- #
def test_click_publish_failure_stops_structure_changed(monkeypatch, tmp_path: Path) -> None:
    session_dir, _context, rec = _install(monkeypatch, tmp_path, click_publish=False)

    entry.main(SESSION_ID)

    status = _read_status(session_dir)
    assert status["status"] == "paused_structure"
    assert status["error_stage"] == "click_publish"
    assert len(rec["snapshot"].calls) == 1
    actions = _read_actions(session_dir)
    abort = [item for item in actions if item["action"] == "abort_on_anomaly"]
    assert abort and abort[-1]["target"] == "structure_changed"


def test_upload_failure_does_not_fall_back_to_text(monkeypatch, tmp_path: Path) -> None:
    session_dir, _context, rec = _install(monkeypatch, tmp_path, upload=(False, 0))

    entry.main(SESSION_ID)

    assert _read_status(session_dir)["status"] == "paused_structure"
    assert rec["fill_title"].calls == []
    assert rec["type_text"].calls == []
    assert rec["click_publish_note"].calls == []


def test_login_anomaly_stops_before_any_fill(monkeypatch, tmp_path: Path) -> None:
    session_dir, _context, rec = _install(monkeypatch, tmp_path, anomaly="login_expired")

    entry.main(SESSION_ID)

    status = _read_status(session_dir)
    assert status["status"] == "paused_login"
    assert status["error_stage"] == "check_login"
    assert rec["click_publish"].calls == []
    assert rec["type_text"].calls == []


# --------------------------------------------------------------------------- #
# 文字配图分支与 Cookie 注入分支
# --------------------------------------------------------------------------- #
def test_text_image_mode_types_full_text_and_clicks_write_another(
    monkeypatch, tmp_path: Path
) -> None:
    session_dir, _context, rec = _install(monkeypatch, tmp_path, write_another=(True, True, False))
    payload_path = session_dir / "payload.json"
    payload = json.loads(payload_path.read_text(encoding="utf-8"))
    payload["publish_mode"] = "text_image"
    payload_path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    _write_command(session_dir, "cancel")

    entry.main(SESSION_ID)

    typed = rec["type_text"].calls[0][0][1]
    assert typed == f"{TITLE}\n\n{BODY}"
    assert len(rec["click_write_another"].calls) == 3  # 2 次成功 + 1 次失败判定
    names = _action_names(session_dir)
    assert names.count("click_write_another") == 2


def test_saved_account_without_cookies_fails_fast(monkeypatch, tmp_path: Path) -> None:
    session_dir, context, rec = _install(
        monkeypatch,
        tmp_path,
        sandbox=False,
        publish_account_cookies=[],
    )
    payload_path = session_dir / "payload.json"
    payload = json.loads(payload_path.read_text(encoding="utf-8"))
    payload["account_key"] = "saved-account"
    payload_path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    entry.main(SESSION_ID)

    status = _read_status(session_dir)
    assert status["status"] == "failed"
    assert "已保存账号的登录状态不存在或为空" in status["message"]
    assert "goto" not in _action_names(session_dir)
    assert context.closed == 1
    assert rec["run_creator_flow"].calls == []


def test_non_sandbox_delegates_to_creator_flow(monkeypatch, tmp_path: Path) -> None:
    session_dir, _context, rec = _install(
        monkeypatch,
        tmp_path,
        sandbox=False,
        publish_account_cookies=[
            {"name": "web_session", "value": "x", "domain": ".xiaohongshu.com"}
        ],
    )

    entry.main(SESSION_ID)

    assert len(rec["run_creator_flow"].calls) == 1
    kwargs = rec["run_creator_flow"].calls[0][1]
    assert kwargs["title"] == TITLE
    assert kwargs["body"] == BODY
    # 真实站点分支不得再走沙盒点击序列
    names = _action_names(session_dir)
    assert "click_publish" not in names
    assert "type_text_content" not in names


def test_no_account_binding_fails_fast_instead_of_global_cookie(
    monkeypatch, tmp_path: Path
) -> None:
    """没有账号绑定时不再回退全局 Cookie（否则会把 A 的内容发到 B 账号）。"""
    cookies = [{"name": "web_session", "value": "x", "domain": ".xiaohongshu.com"}]
    session_dir, context, _rec = _install(
        monkeypatch,
        tmp_path,
        sandbox=False,
        global_cookies=cookies,
        publish_account_cookies=[],
    )
    payload_path = session_dir / "payload.json"
    payload = json.loads(payload_path.read_text(encoding="utf-8"))
    payload["account_id"] = ""
    payload["account_key"] = ""
    payload_path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    _write_command(session_dir, "cancel")

    entry.main(SESSION_ID)

    status = _read_status(session_dir)
    assert status["status"] == "failed"
    assert "未找到与本次发布绑定的账号登录态" in status["message"]
    assert context.cleared == 0
    assert context.cookies == []
    assert "inject_cookies" not in _action_names(session_dir)
    assert context.closed == 1


def test_unbound_without_snapshot_continues_with_profile(
    monkeypatch, tmp_path: Path
) -> None:
    """首次发布（unbound）没有已保存快照时必须继续，而不是 fail-closed 死锁。

    快照只在发布成功读取身份后才写入；若此处仍然 fail-closed，首次真站发布
    会在启动浏览器之前失败并永远拿不到快照。allow_unbound 下应沿用已登录的
    Profile 继续，且不注入任何 Cookie。
    """
    session_dir, context, rec = _install(
        monkeypatch,
        tmp_path,
        sandbox=False,
        publish_account_cookies=[],
    )
    payload_path = session_dir / "payload.json"
    payload = json.loads(payload_path.read_text(encoding="utf-8"))
    payload["account_id"] = ""
    payload["account_key"] = ""
    payload["allow_unbound"] = True
    payload_path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    entry.main(SESSION_ID)

    # 不写 failed：继续交给真实创作者流程
    assert _read_status(session_dir)["status"] != "failed"
    names = _action_names(session_dir)
    assert "inject_account_cookies_skipped_unbound" in names
    assert "inject_account_cookies_missing" not in names
    # 无快照不得注入账号级或全局 Cookie
    assert "inject_cookies" not in names
    assert context.cookies == []
    assert context.cleared == 0
    assert len(rec["run_creator_flow"].calls) == 1
    assert rec["run_creator_flow"].calls[0][1]["allow_unbound"] is True
