"""阶段 5 验收测试：反检测与人类模拟化行动稳定性治理。

对应《新媒体Agent后续推进任务文档.md》5.4 / 5.5。全部异常场景跑在本地模拟页面
（`tests/mock_publish`）上：真实 Playwright 驱动，但不连接小红书。
"""
from __future__ import annotations

import json
import time
import uuid
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.db import connect, utc_now
from app.main import app
from app.services import agent, behavior, content_gate, publishing
from app.services.publisher import get_publish_session
from sandbox import wait_status

pytestmark = pytest.mark.usefixtures("clean_publish_state")

TERMINAL = set(content_gate.FINISHED_SESSION_STATUSES)


def _make_job(title: str, body: str, *, status: str = "approved") -> dict:
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO topic_cards
            (title, audience, user_problem, angle, content_function, score,
             evidence_ids, evidence_mode, knowledge_refs, status, created_at)
            VALUES (?, '测试人群', '测试问题', '测试角度', '教程', 80.0, '[]',
                    'self_experience_required', '[]', 'candidate', ?)
            """,
            (f"选题-{title}", utc_now()),
        )
        topic_id = cursor.lastrowid
    job = agent.create_job(topic_id)
    return agent.update_job(
        job["id"], {"selected_title": title, "body": body, "status": status}
    )


@pytest.fixture(scope="module", autouse=True)
def sandbox_env():
    """整个模块在沙盒模式运行：本地模拟页面 + 真实 Playwright。"""
    from sandbox import sandbox_publish

    with sandbox_publish("stage5_mock_log.jsonl") as server:
        yield server


_wait_status = wait_status


def _browser_launch_failed(result: dict) -> bool:
    """是否为“浏览器进程没起来”这类基础设施失败。

    只认 `launch_browser` 动作失败这一种信号：4 个 xdist worker 并发拉起 Chromium
    时，机器资源竞争会让 launch 偶发失败（captured log 里是
    `action=launch_browser ok=False`），这与被测的发布逻辑无关。业务失败（页面结构
    变化、验证码、登录失效）不会被这里吞掉，仍然照原样返回给断言。
    """
    if result.get("status") != "failed":
        return False
    return any(
        str(action.get("action", "")) == "launch_browser" and not action.get("ok")
        for action in result.get("actions", [])
    )


def _run_scenario(server, scenario: str, *, confirm: bool = True) -> dict:
    """跑一次完整发布场景；仅“浏览器启动失败”时按退避重试一次。

    这是基础设施重试，不是断言放宽：重试只针对 launch_browser 失败，
    产品的异常处理、状态机、去重与结果识别仍然必须一次跑对；若两次都因
    浏览器起不来而失败，第二次的结果会原样返回，断言照常报红。
    """
    attempts = 2
    last: dict = {}
    for attempt in range(1, attempts + 1):
        last = _run_scenario_once(server, scenario, confirm=confirm)
        if not _browser_launch_failed(last) or attempt == attempts:
            return last
        time.sleep(3.0 * attempt)
    return last


def _run_scenario_once(server, scenario: str, *, confirm: bool = True) -> dict:
    """在指定场景下跑一次完整发布会话，返回最终状态与动作日志。"""
    import os

    base = server.base_url
    url = f"{base}?scenario={scenario}"
    saved_env = os.environ.get("XHS_PUBLISH_BASE_URL", "")
    # 工作进程是独立进程，必须同时改环境变量，否则只会跑到 normal 场景
    os.environ["XHS_PUBLISH_BASE_URL"] = url
    object.__setattr__(settings, "publish_base_url", url)
    try:
        tag = uuid.uuid4().hex[:8]
        job = _make_job(
            f"场景{scenario}验证{tag}",
            f"这是场景 {scenario} 的正文（{tag}），用于验证异常页面的停止与转人工行为。",
        )
        session = publishing.prepare(job["id"])
        session_id = session["id"]
        state = _wait_status(session_id, TERMINAL | {"ready_for_confirmation"})
        if state["status"] == "ready_for_confirmation" and confirm:
            (settings.publish_sessions_dir / session_id / "command.json").write_text(
                json.dumps({"action": "publish", "nonce": scenario}), encoding="utf-8"
            )
            state = _wait_status(session_id, TERMINAL)
        detail = publishing.session_detail(session_id)
        return {
            "tag": tag,
            "session_id": session_id,
            "status": state["status"],
            "message": state["message"],
            "error_stage": detail["session"].get("error_stage", ""),
            "actions": detail["actions"],
            "summary": detail["action_summary"],
            "anomaly": detail["anomaly"],
        }
    finally:
        object.__setattr__(settings, "publish_base_url", base)
        os.environ["XHS_PUBLISH_BASE_URL"] = saved_env


# --- 5.2.D 服务进程退出后 worker 自行收尾 --------------------------------


def test_worker_exits_when_service_process_is_gone(sandbox_env):
    """父进程消失时 worker 必须自行取消会话，不能继续独占浏览器与 Profile。"""
    import uuid as _uuid

    tag = _uuid.uuid4().hex[:8]
    job = _make_job(
        f"孤儿会话验证{tag}",
        f"这是孤儿会话验证的正文（{tag}），用于验证服务进程退出后的自动收尾。",
    )
    session = publishing.prepare(job["id"])
    session_id = session["id"]
    payload_path = settings.publish_sessions_dir / session_id / "payload.json"
    payload = json.loads(payload_path.read_text(encoding="utf-8"))
    assert payload["parent_pid"] > 0, "payload 必须携带服务进程 PID"
    # 换成一个几乎不可能存在的 PID，模拟服务进程已退出
    payload["parent_pid"] = 999999
    payload_path.write_text(json.dumps(payload), encoding="utf-8")
    state = _wait_status(session_id, TERMINAL | {"ready_for_confirmation"})
    assert state["status"] == "cancelled"
    assert "服务进程已退出" in state["message"]


# --- 5.5.1 任务 ID / 动作阶段 / 最终状态 ---------------------------------


def test_every_task_has_id_stage_and_final_status(sandbox_env):
    result = _run_scenario(sandbox_env, "normal")
    assert result["status"] == "published"
    actions = result["actions"]
    assert actions, "动作日志不能为空"
    assert all(item["task_id"] == result["session_id"] for item in actions)
    stages = [item["stage"] for item in actions]
    for expected in (
        "open",
        "check_login",
        "click_publish",
        "click_upload_image_text",
        "click_text_with_image",
        "type_text_content",
        "click_generate_image",
        "ready_for_confirmation",
        "publish_confirm",
        "click_publish_note",
        "result_check",
    ):
        assert expected in stages, f"缺少动作阶段 {expected}：{stages}"
    assert result["summary"]["final_stage"] == "result_check"
    assert result["summary"]["action_count"] == len(actions)
    assert result["summary"]["failed_actions"] == 0


# --- 5.2.D / 5.5.2 异常页面不继续执行后续动作 ---------------------------


def test_captcha_page_stops_before_any_click(sandbox_env):
    result = _run_scenario(sandbox_env, "captcha")
    assert result["status"] == "paused_verification"
    assert result["error_stage"] == "check_login"
    stages = [item["stage"] for item in result["actions"]]
    assert "abort_on_anomaly" in [item["action"] for item in result["actions"]]
    for forbidden in ("click_publish", "type_text_content", "click_publish_note"):
        assert forbidden not in stages, f"出现验证码后仍执行了 {forbidden}"
    assert result["anomaly"]["tripped"] is True
    assert result["anomaly"]["allow_auto_retry"] is False


def test_login_expired_page_stops_and_requests_human(sandbox_env):
    result = _run_scenario(sandbox_env, "login")
    assert result["status"] == "paused_login"
    assert result["error_stage"] == "check_login"
    stages = [item["stage"] for item in result["actions"]]
    assert "click_publish" not in stages
    assert result["anomaly"]["status"] == "paused_login"


def test_missing_element_stops_with_structure_stage(sandbox_env):
    result = _run_scenario(sandbox_env, "missing")
    assert result["status"] == "paused_structure"
    assert result["error_stage"] == "click_upload_image_text"
    stages = [item["stage"] for item in result["actions"]]
    assert "click_upload_image_text" in stages
    assert "type_text_content" not in stages
    assert result["anomaly"]["status"] == "paused_structure"


def test_delayed_page_still_reaches_ready(sandbox_env):
    """延迟加载页面：先等目标区域出现，不会因为未加载就直接失败。"""
    result = _run_scenario(sandbox_env, "slow")
    assert result["status"] == "published", result["message"]


def test_unknown_and_broken_page_hand_over_to_human(sandbox_env):
    unknown = _run_scenario(sandbox_env, "unknown")
    assert unknown["status"] == "result_unknown"
    assert unknown["error_stage"] == "result_check"
    broken = _run_scenario(sandbox_env, "crash")
    assert broken["status"] in {"result_unknown", "failed"}
    assert broken["error_stage"] in {"result_check", "click_publish_note"}
    # 两种情况都不能自动重试
    for item in (unknown, broken):
        assert item["summary"]["failed_actions"] >= 1 or item["status"] == "result_unknown"


def test_closed_page_maps_to_browser_crashed():
    """真实 Playwright 页面被关闭后必须判定为浏览器崩溃。"""
    from mock_publish.server import find_chromium
    from playwright.sync_api import sync_playwright

    from app.publish_worker import detect_anomaly

    executable = find_chromium()
    with sync_playwright() as playwright:
        args = {"headless": True}
        if executable:
            args["executable_path"] = executable
        browser = playwright.chromium.launch(**args)
        page = browser.new_page()
        page.set_content("<p>ok</p>")
        assert detect_anomaly(page) == ""
        page.close()
        assert detect_anomaly(page) == "browser_crashed"
        browser.close()


# --- 5.5.3 失败任务不会无限重试 -----------------------------------------


def test_failures_back_off_and_stop_at_max_attempts():
    task_id = "backoff-demo-task"
    for _ in range(2):
        behavior.log_action(
            task_id, "collect", "fetch_list", "fetch", ok=False, detail={"error": "timeout"}
        )
    status = behavior.backoff_status("collect", task_id)
    assert status["attempts"] == 2
    assert status["max_attempts"] == behavior.DEFAULT_BUDGETS["collect"]["max_attempts"]
    assert status["exhausted"] is True
    assert status["retry_after_minutes"] > 0
    assert "转人工" in status["reason"]


def test_failed_scenario_creates_single_session(sandbox_env):
    """异常场景只产生一个会话，不会因为失败被重复拉起。"""
    result = _run_scenario(sandbox_env, "missing")
    with connect() as conn:
        count = conn.execute(
            "SELECT COUNT(*) AS n FROM publish_sessions WHERE id = ?",
            (result["session_id"],),
        ).fetchone()["n"]
    assert count == 1
    # 动作日志里只有一次失败收敛，没有重复的整链重试
    stages = [item["stage"] for item in result["actions"]]
    assert stages.count("check_login") == 1
    assert stages.count("click_publish") == 1


# --- 5.5.4 同一任务不会并发运行两次 -------------------------------------


def test_task_lock_prevents_concurrent_run():
    behavior.acquire_task_lock("collect", "acct-lock", "task-a", ttl_minutes=5)
    try:
        with pytest.raises(behavior.TaskBlocked):
            behavior.acquire_task_lock("collect", "acct-lock", "task-b", ttl_minutes=5)
        # 同一任务重复获取是幂等的
        again = behavior.acquire_task_lock("collect", "acct-lock", "task-a", ttl_minutes=5)
        assert again["task_id"] == "task-a"
        # 不同账号互不影响
        other = behavior.acquire_task_lock("collect", "acct-other", "task-c", ttl_minutes=5)
        assert other["lock_key"] != again["lock_key"]
    finally:
        assert behavior.release_task_lock("collect", "acct-lock", "task-a") is True
    assert behavior.daily_budget_status("collect", "acct-lock")["allowed"] is True


# --- 5.5.5 同一发布会话不会重复点击发布 ---------------------------------


def test_publish_clicked_only_once(sandbox_env):
    result = _run_scenario(sandbox_env, "normal")
    assert result["status"] == "published"
    clicks = [
        item
        for item in result["actions"]
        if item["action"] == "click_publish_note"
    ]
    assert len(clicks) == 1
    with pytest.raises(Exception):
        publishing.confirm(result["session_id"])
    events = [
        item
        for item in sandbox_env.publishes()
        if result["tag"] in item["text"]
    ]
    assert len(events) == 1


# --- 5.5.6 手动暂停 / 取消 / 恢复 ---------------------------------------


def test_manual_pause_cancel_and_resume():
    from app.services import accounts

    created = accounts.create_watch_target(
        {"account_id": "pause-resume-demo", "display_name": "暂停恢复演示"}
    )
    account_id = created["account_id"]
    paused = accounts.pause_watch_target(account_id, "人工暂停")
    assert paused["status"] == "paused"
    assert paused["last_error"] == "人工暂停"
    resumed = accounts.resume_watch_target(account_id)
    assert resumed["status"] == "active"


def test_publish_session_can_be_cancelled():
    job = _make_job("取消会话演示", "用于验证取消动作的正文内容。")
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO publish_sessions
            (id, content_job_id, status, image_paths, message, created_at, updated_at)
            VALUES ('cancel-demo-1', ?, 'ready_for_confirmation', '[]', '等待人工确认',
                    ?, ?)
            """,
            (job["id"], utc_now(), utc_now()),
        )
    session_dir = settings.publish_sessions_dir / "cancel-demo-1"
    session_dir.mkdir(parents=True, exist_ok=True)
    cancelled = publishing.cancel("cancel-demo-1")
    # 取消是一次性指令，状态由工作进程收敛；此处校验指令只下发一次
    assert cancelled["status"] == "ready_for_confirmation"
    command = json.loads((session_dir / "command.json").read_text(encoding="utf-8"))
    assert command["action"] == "cancel"
    first_nonce = command["nonce"]
    publishing.cancel("cancel-demo-1")
    again = json.loads((session_dir / "command.json").read_text(encoding="utf-8"))
    assert again["nonce"] == first_nonce
    # 清理演练占位行，避免影响后续会话的「已有会话在运行」判定
    with connect() as conn:
        conn.execute("DELETE FROM publish_sessions WHERE id = 'cancel-demo-1'")


# --- 5.5.7 Cookie 与令牌不进动作日志 -----------------------------------


def test_sensitive_values_never_reach_action_log():
    secret_cookie = "web_session=040069b1c2d3e4f5a6b7c8d9e0f1a2b3c4d5e6f"
    secret_token = "xsectoken=ABCDEF1234567890abcdef1234567890"
    behavior.log_action(
        "redact-demo-task",
        "publish",
        "open",
        "inject_cookies",
        target=f"cookie: {secret_cookie}; {secret_token}",
        detail={"raw": f"a1=deadbeef00112233aabb; {secret_cookie}"},
    )
    stored = behavior.list_actions(task_id="redact-demo-task")[-1]
    assert "040069b1c2d3e4f5" not in json.dumps(stored, ensure_ascii=False)
    assert "ABCDEF1234567890" not in json.dumps(stored, ensure_ascii=False)
    assert "deadbeef00112233aabb" not in json.dumps(stored, ensure_ascii=False)
    assert "***" in json.dumps(stored, ensure_ascii=False)
    # 数据库里也不能出现明文
    with connect() as conn:
        rows = conn.execute(
            "SELECT target, detail_json FROM action_logs WHERE task_id = ?",
            ("redact-demo-task",),
        ).fetchall()
    blob = " ".join(f"{row['target']} {row['detail_json']}" for row in rows)
    for secret in ("040069b1c2d3e4f5", "ABCDEF1234567890", "deadbeef00112233aabb"):
        assert secret not in blob


def test_redact_keeps_normal_text_and_urls():
    assert behavior.redact("发布笔记") == "发布笔记"
    assert (
        behavior.redact("https://www.xiaohongshu.com/explore")
        == "https://www.xiaohongshu.com/explore"
    )
    assert behavior.redact("sandbox_publish=True") == "sandbox_publish=True"
    assert "***" in behavior.redact("web_session=abcdef0123456789abcdef")


# --- 5.5.8 账号之间 Profile / Cookie / 状态隔离 -------------------------


def test_account_profile_isolation():
    first = settings.account_browser_profile("account_a")
    second = settings.account_browser_profile("account_b")
    assert first != second
    assert first.parent == second.parent
    assert settings.account_browser_profile("") == settings.browser_profile_dir
    # 非法字符被清理，避免路径穿越
    assert ".." not in str(settings.account_browser_profile("..\\..\\evil"))
    assert "/" not in settings.account_browser_profile("a/b").name

    payload_task = "isolation-profile-demo"
    behavior.log_action(payload_task, "publish", "open", "start", account_id="account_a")
    behavior.log_action(payload_task, "publish", "open", "start", account_id="account_b")
    rows = behavior.list_actions(task_id=payload_task)
    assert {row["account_id"] for row in rows} == {"account_a", "account_b"}


# --- 5.5.9 有限可配置的等待与滚动策略 -----------------------------------


def test_behavior_profile_is_bounded_and_configurable():
    profile = behavior.BehaviorProfile(
        min_wait_ms=10,
        max_wait_ms=999_999,
        min_dwell_ms=1,
        max_dwell_ms=2,
        min_interval_ms=900,
        max_interval_ms=100,
        max_scroll_rounds=99,
        scroll_step_px=1,
        scale=5.0,
    ).clamp()
    assert 50 <= profile.min_wait_ms <= 10_000
    assert profile.max_wait_ms <= 20_000
    assert profile.min_wait_ms <= profile.max_wait_ms
    assert profile.min_dwell_ms <= profile.max_dwell_ms
    assert profile.min_interval_ms <= profile.max_interval_ms
    assert 1 <= profile.max_scroll_rounds <= 20
    assert 100 <= profile.scroll_step_px <= 3000
    assert 0 < profile.scale <= 1.0

    waits = [profile.wait_ms() for _ in range(30)]
    assert all(profile.min_wait_ms <= value <= profile.max_wait_ms for value in waits)
    assert len(set(waits)) > 1  # 不是固定值
    assert 1 <= profile.scroll_rounds() <= profile.max_scroll_rounds
    assert profile.scroll_px() >= 100


def test_critical_steps_are_never_random():
    payload = behavior.behavior_profile().as_dict()
    for step in ("check_login", "content_review", "publish_confirm", "result_check", "abort_on_anomaly"):
        assert step in payload["critical_steps"]
    assert "check_login" not in payload["randomizable"]
    assert set(payload["randomizable"]).issubset(set(behavior.RANDOMIZABLE))


# --- 5.4 第一步：沙盒灰度与只读灰度 -------------------------------------


def test_readonly_gray_mode_blocks_all_publish():
    saved = settings.gray_mode
    object.__setattr__(settings, "gray_mode", "readonly")
    try:
        job = _make_job("只读灰度演示", "只读灰度期间不允许任何发布动作的正文内容。")
        with pytest.raises(publishing.PublishError) as excinfo:
            publishing.prepare(job["id"])
        assert "只读灰度" in str(excinfo.value)
    finally:
        object.__setattr__(settings, "gray_mode", saved)


def test_gray_mode_unknown_value_rejected():
    saved = settings.gray_mode
    object.__setattr__(settings, "gray_mode", "turbo")
    try:
        job = _make_job("非法灰度模式", "用于验证灰度模式取值的正文内容。")
        with pytest.raises(publishing.PublishError):
            publishing.prepare(job["id"])
    finally:
        object.__setattr__(settings, "gray_mode", saved)


# --- 5.5.10 灰度阶段没有重复发布 ---------------------------------------


def test_no_duplicate_publish_in_gray_stage(sandbox_env):
    first = _run_scenario(sandbox_env, "normal")
    assert first["status"] == "published"
    job_id = first["session_id"]
    detail = publishing.session_detail(job_id)
    content_hash = detail["session"]["content_hash"]
    with connect() as conn:
        rows = conn.execute(
            "SELECT COUNT(*) AS n FROM publish_sessions WHERE content_hash = ?"
            " AND status IN ('published','result_unknown')",
            (content_hash,),
        ).fetchone()["n"]
    assert rows == 1
    report = publishing.experiment_report(days=1)
    assert report["duplicate_publish_count"] == 0


def test_ten_run_rehearsal_evidence_still_valid():
    evidence_path = (
        Path(__file__).resolve().parents[1] / "验收记录" / "阶段4_发布演练.json"
    )
    if not evidence_path.exists():
        pytest.skip("尚未运行 scripts/rehearse.py --times 10")
    evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
    assert evidence["duplicate_publish_events"] == 0
    assert evidence["pass_criteria"]["all_sessions_published"] is True


# --- 5.5.11 稳定性指标与扩频判定 ---------------------------------------


def test_stability_report_has_all_observation_metrics():
    report = behavior.stability_report(days=1)
    metrics = report["metrics"]
    for key in (
        "actions_per_task",
        "avg_action_interval_ms",
        "failed_action_rate",
        "failure_stages",
        "login_failure_rate",
        "anomaly_page_rate",
        "interrupt_rate",
        "recovery_rate",
        "human_takeover_rate",
        "duplicate_publish_count",
        "unknown_result_rate",
    ):
        assert key in metrics, f"缺少观测指标 {key}"
    assert report["status"] in {"stable", "degraded", "insufficient", "no_data"}
    assert "分母" in metrics["denominator_note"]


def test_frequency_expansion_requires_clean_observation_window():
    # 同一模块内前面的用例会留下发布会话/动作日志；这里要验证的是“干净的
    # 观察窗口”，先显式清空，否则测到的是别的用例的残留。
    with connect() as conn:
        for table in ("publish_sessions", "action_logs", "stability_snapshots"):
            conn.execute(f"DELETE FROM {table}")
    current = behavior.frequency_expansion_allowed()
    if not current["allowed"]:
        assert current["status"] in {"insufficient", "degraded"}
    # 两次干净快照后允许扩频
    behavior.record_stability_snapshot(days=1)
    behavior.record_stability_snapshot(days=1)
    decision = behavior.frequency_expansion_allowed()
    assert decision["snapshots"] >= 2
    if decision["allowed"]:
        assert decision["status"] == "stable"
    else:
        # 样本不足只是「没有结论」，不能被报成「恶化」
        assert decision["status"] == "insufficient"
        assert "样本不足" in decision["reason"] or "周期" in decision["reason"]


def test_expansion_blocked_when_duplicate_publish_recorded():
    """出现重复发布时不允许扩频。"""
    saved_url = settings.publish_base_url
    job = _make_job("稳定性恶化演示", "用于验证稳定性恶化时不允许扩频的正文内容。")
    # 先把档位落回 1 次/日，保证「扩频」判定确实发生
    publishing.set_experiment(1, reason="验收前置：回到 1 次/日")
    with connect() as conn:
        conn.execute("DELETE FROM stability_snapshots")
        for index in range(2):
            conn.execute(
                """
                INSERT INTO publish_sessions
                (id, content_job_id, status, image_paths, message, created_at,
                 updated_at, content_hash)
                VALUES (?, ?, 'published', '[]', '重复演示', ?, ?, 'hash-dup-demo')
                """,
                (f"dup-gray-{index}", job["id"], utc_now(), utc_now()),
            )
    report = behavior.record_stability_snapshot(days=1)
    assert report["status"] == "degraded"
    assert report["metrics"]["duplicate_publish_count"] >= 1
    behavior.record_stability_snapshot(days=1)
    decision = behavior.frequency_expansion_allowed()
    assert decision["allowed"] is False
    assert decision["status"] == "degraded"

    # 非沙盒环境下扩频必须被稳定性判定拦下
    object.__setattr__(settings, "publish_base_url", "https://www.xiaohongshu.com")
    try:
        assert settings.sandbox_publish is False
        with pytest.raises(publishing.PublishError) as excinfo:
            publishing.set_experiment(
                2, reason="验收：稳定性不足时扩频", min_interval_minutes=240
            )
        assert "稳定性" in str(excinfo.value)
    finally:
        object.__setattr__(settings, "publish_base_url", saved_url)
    assert settings.sandbox_publish is True


# --- HTTP 接口 ---------------------------------------------------------


def test_behavior_http_endpoints():
    with TestClient(app) as client:
        overview = client.get("/api/behavior/overview")
        assert overview.status_code == 200
        body = overview.json()
        assert body["behavior_version"] == behavior.BEHAVIOR_VERSION
        assert "profile" in body and "critical_steps" in body["profile"]
        assert set(body["budgets"]) == set(behavior.TASK_TYPES)

        actions = client.get("/api/behavior/actions", params={"task_id": "redact-demo-task"})
        assert actions.status_code == 200
        assert isinstance(actions.json(), list)

        budgets = client.get("/api/behavior/budgets")
        assert budgets.status_code == 200

        bad = client.post(
            "/api/behavior/budgets",
            json={"task_type": "unknown", "daily_limit": 1, "cooldown_minutes": 1},
        )
        assert bad.status_code == 422

        updated = client.post(
            "/api/behavior/budgets",
            json={
                "task_type": "collect",
                "daily_limit": 20,
                "cooldown_minutes": 30,
                "max_attempts": 2,
                "backoff_minutes": 45,
            },
        )
        assert updated.status_code == 200
        assert updated.json()["daily_limit"] == 20

        stability = client.get("/api/behavior/stability")
        assert stability.status_code == 200
        assert "expansion" in stability.json()
