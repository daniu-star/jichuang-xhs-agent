"""运营界面关键链路（a—h）的真实浏览器实现。

每条路径函数接收 `(page, trace, base_url)`，返回问题列表；空列表表示通过。
`scripts/ui_paths.py` 与 `tests/ui/test_ops_paths.py` 共用这里同一份实现，
保证「人工验收脚本」与「CI 用例」覆盖的是同一条链路。

断言原则：
- 不只看 DOM 是否存在，必须同时校验页面确实发出了对应 API 请求、服务端返回了什么；
- 失败信息带上步骤名与接口路径，便于定位是哪一个接口、哪一步出的问题；
- 数据用真实接口写入/读取（临时数据目录），不 mock 业务数据，只 mock 故障响应。
"""
from __future__ import annotations

import base64
import json
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from typing import Any, Callable

from . import harness

NO_SAMPLE = "暂无真实样本"


class Problems(list):
    """问题收集器：条件不成立时记录「步骤 + 原因」，最后统一交给测试断言。"""

    def check(self, condition: Any, message: str) -> bool:
        if not condition:
            self.append(message)
        return bool(condition)


# --- 基础工具 -------------------------------------------------------------


def http_json(
    base_url: str,
    path: str,
    method: str = "GET",
    payload: dict[str, Any] | None = None,
    timeout: float = 20.0,
) -> tuple[int, Any]:
    """直接调用测试服务的真实 HTTP 接口（用于准备数据与核对服务端状态）。"""
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = urllib.request.Request(
        base_url + path,
        data=data,
        method=method,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = response.read().decode("utf-8")
            return response.status, (json.loads(body) if body else None)
    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8", "replace")
        try:
            parsed = json.loads(body)
        except json.JSONDecodeError:
            parsed = {"detail": body}
        return error.code, parsed


def require_ok(status: int, body: Any, step: str, path: str) -> Any:
    """准备数据的接口必须成功，失败信息直接指出接口与后端 detail。"""
    if status != 200:
        detail = body.get("detail") if isinstance(body, dict) else body
        raise AssertionError(f"{step}准备数据失败：{path} 返回 {status}，detail={detail!r}")
    return body


def goto_app(page: Any, base_url: str) -> None:
    page.goto(f"{base_url.rstrip('/')}/?skip_onboarding=1", wait_until="domcontentloaded")
    page.wait_for_selector("#view-signals", state="visible", timeout=20000)
    # 等能力状态请求完成，避免后续断言读到「正在读取」
    page.wait_for_function(
        "() => { const el = document.querySelector('#capability-status-text');"
        " return el && !el.textContent.includes('正在读取'); }",
        timeout=20000,
    )


def click_view(page: Any, name: str) -> None:
    page.click(f'.nav-item[data-view="{name}"]')
    page.wait_for_timeout(250)


def open_publish_advanced(page: Any) -> None:
    """发布中心主路径精简后，检查/回收/日历收进 details；验收时展开再断言。"""
    page.evaluate(
        "() => document.querySelectorAll('details.publish-advanced').forEach((node) => { node.open = true; })"
    )
    page.wait_for_timeout(150)


def wait_state(page: Any, selector: str, states: str | tuple[str, ...], timeout: int = 15000) -> bool:
    wanted = [states] if isinstance(states, str) else list(states)
    try:
        page.wait_for_function(
            "([sel, states]) => { const el = document.querySelector(sel);"
            " return !!el && states.includes(el.dataset.state || ''); }",
            arg=[selector, wanted],
            timeout=timeout,
        )
        return True
    except Exception:  # noqa: BLE001 - 超时由调用方统一记录问题
        return False


def wait_text(page: Any, selector: str, text: str, timeout: int = 15000) -> bool:
    try:
        page.wait_for_function(
            "([sel, txt]) => (document.querySelector(sel)?.innerText || '').includes(txt)",
            arg=[selector, text],
            timeout=timeout,
        )
        return True
    except Exception:  # noqa: BLE001 - 超时由调用方统一记录问题
        return False


def wait_snapshot(page: Any, selector: str, text: str, timeout: int = 15000) -> str:
    """等到面板出现 ``text`` 时，返回**同一次** DOM 采样拿到的 ``innerText``。

    「先 wait_for_function 再 inner_text」是两次独立采样：面板在两次之间被
    ``loadSection`` 的 loading 占位短暂覆盖（``app-ops.js`` 的 renderState）
    时，断言会读到占位文本而误报。这里用一次 evaluate 同时完成等待与取值，
    消除该竞态；判定强度不变（仍然要求面板出现 ``text``）。
    超时仍抛 Playwright TimeoutError，与旧的 wait_for_function 语义一致。
    """
    handle = page.wait_for_function(
        "([sel, txt]) => { const el = document.querySelector(sel);"
        " if (!el) return null; const inner = el.innerText || '';"
        " return inner.includes(txt) ? inner : null; }",
        arg=[selector, text],
        timeout=timeout,
    )
    return handle.json_value()


def state_of(page: Any, selector: str) -> str:
    try:
        return page.eval_on_selector(selector, "el => el.dataset.state || ''")
    except Exception:  # noqa: BLE001 - 元素不存在时返回空状态
        return "<缺失>"


def require_call(
    problems: Problems,
    trace: harness.ApiTrace,
    page: Any,
    fragment: str,
    *,
    method: str | None = None,
    step: str = "",
    expect_status: int = 200,
) -> harness.ApiCall | None:
    call = trace.wait_for(page, fragment, method=method)
    if call is None:
        problems.append(f"{step}：页面没有发出 {method or 'GET'} {fragment} 请求")
        return None
    if call.status() != expect_status:
        problems.append(
            f"{step}：{method or 'GET'} {fragment} 返回 {call.status()}，期望 {expect_status}"
        )
    return call


def save_screenshot(page: Any, key: str) -> str:
    harness.SCREENSHOT_ROOT.mkdir(parents=True, exist_ok=True)
    path = harness.SCREENSHOT_ROOT / f"{key}.png"
    try:
        page.screenshot(path=str(path), full_page=False)
    except Exception as error:  # noqa: BLE001 - 截图失败不影响断言
        return f"截图失败：{type(error).__name__}: {error}"
    return str(path)


# --- 真实数据准备 ---------------------------------------------------------


def seed_trend_candidate(
    base_url: str,
    content_id: str,
    title: str,
    *,
    commercial: bool = False,
    author: str = "ui-paths-author",
) -> str:
    """通过真实接口创建热点任务 → 导入笔记 → 评分，返回该候选的分层。"""
    keyword = f"ui-paths-{content_id}"
    status, task = http_json(
        base_url, "/api/trends/tasks", "POST", {"keywords": [keyword], "time_window": "24h", "limit": 20}
    )
    task = require_ok(status, task, "创建热点任务", "/api/trends/tasks")
    run_id = task["run"]["id"]
    note = {
        "note_id": content_id,
        "title": title,
        "desc": f"{title}：用于浏览器回归的真实结构正文，验证评分、详情与人工确认链路。",
        "user": {"id": author, "name": author},
        "liked_count": "1200",
        "collected_count": "300",
        "comment_count": "80",
        "share_count": "40",
        "time": datetime.now(timezone.utc).isoformat(),
        "content_type": "image",
        "tag_list": [{"name": "通勤穿搭"}, {"name": "职场"}],
        "is_original_material": commercial,
        "commercial_use_confirmed": commercial,
        "source_url": f"https://www.xiaohongshu.com/explore/{content_id}",
    }
    status, ingest = http_json(
        base_url, f"/api/trends/tasks/{run_id}/ingest", "POST", {"notes": [note]}
    )
    require_ok(status, ingest, "导入热点笔记", f"/api/trends/tasks/{run_id}/ingest")
    status, scored = http_json(
        base_url, "/api/trends/score", "POST", {"window_minutes": 1440, "keywords": [keyword]}
    )
    require_ok(status, scored, "热点评分", "/api/trends/score")
    status, candidates = http_json(base_url, "/api/trends?limit=100&window_minutes=1440")
    require_ok(status, candidates, "查询热点候选", "/api/trends")
    matched = [item for item in candidates if item["content_id"] == content_id]
    if not matched:
        raise AssertionError(f"评分后候选列表里没有 {content_id}，实际 {[item['content_id'] for item in candidates]}")
    return matched[0]["tier"]


def seed_content_job(base_url: str) -> dict[str, Any]:
    """插入选题卡后走真实的创建任务接口，产出可检查的内容任务。"""
    from app.db import connect, utc_now

    now = utc_now()
    with connect() as conn:
        cursor = conn.execute(
            "INSERT INTO topic_cards"
            " (title, audience, user_problem, angle, content_function, score,"
            "  evidence_ids, evidence_mode, knowledge_refs, status, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                "浏览器回归选题：通勤穿搭的三步筛选法",
                "通勤上班族",
                "不知道怎么挑",
                "从证据出发",
                "干货",
                0.5,
                "[]",
                "platform",
                "[]",
                "candidate",
                now,
            ),
        )
        topic_id = cursor.lastrowid
    status, job = http_json(base_url, "/api/jobs", "POST", {"topic_card_id": topic_id})
    job = require_ok(status, job, "创建内容任务", "/api/jobs")
    return job


def seed_job_image(job_id: int) -> None:
    """发布工作台第一步只展示有配图的任务，闸门链路需要一张真实图片占位。"""
    from app.config import settings

    directory = settings.assets_dir / str(job_id)
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "ui-path.png").write_bytes(
        base64.b64decode(
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk"
            "+A8AAQUBAScY42YAAAAASUVORK5CYII="
        )
    )


def seed_action_log() -> str:
    """写入一条真实动作日志（与发布链路共用同一张表），用于验证日志渲染。"""
    from app.services.behavior import log_action

    action = "ui_paths_probe_action"
    log_action("ui-paths-risk-task", "publish", "gate", action, target="ui-paths", ok=True)
    return action


# --- a—h 关键路径 ---------------------------------------------------------


def path_h_empty_states(page: Any, trace: harness.ApiTrace, base_url: str) -> list[str]:
    trace.reset()
    """h) 空数据态：显示「暂无真实样本」，不出现 0 或「已完成」的误导性结论。"""
    problems = Problems()
    goto_app(page, base_url)

    pill_state = state_of(page, "#capability-pill")
    pill_text = page.inner_text("#capability-status-text")
    problems.check(pill_state != "ready", f"真实采集/发布未就绪，页头能力状态却显示已就绪：{pill_text!r}")
    problems.check("未就绪" in pill_text, f"页头能力状态没有写「未就绪」：{pill_text!r}")
    agent_text = page.inner_text("#agent-health-text")
    problems.check("未就绪" in agent_text, f"侧栏能力状态没有写「未就绪」：{agent_text!r}")

    click_view(page, "trends")
    for selector in ("#trend-summary", "#trend-list", "#template-list"):
        problems.check(wait_state(page, selector, "empty"), f"{selector} 未进入空态，data-state={state_of(page, selector)}")
        text = page.inner_text(selector)
        problems.check(NO_SAMPLE in text, f"{selector} 空态没有显示「{NO_SAMPLE}」：{text[:120]!r}")

    click_view(page, "accounts")
    for selector in ("#account-list", "#proposal-list"):
        problems.check(wait_state(page, selector, "empty"), f"{selector} 未进入空态，data-state={state_of(page, selector)}")
        problems.check(NO_SAMPLE in page.inner_text(selector), f"{selector} 空态没有显示「{NO_SAMPLE}」")

    click_view(page, "ops")
    problems.check(wait_state(page, "#weekly-metrics", "empty"), "周复盘无数据时未进入空态")
    problems.check(NO_SAMPLE in page.inner_text("#weekly-metrics"), "周复盘空态没有显示「暂无真实样本」")
    problems.check(wait_state(page, "#daily-metrics", ("ok", "empty")), "今日数据没有完成加载")
    daily_text = page.inner_text("#daily-metrics")
    problems.check(NO_SAMPLE in daily_text, "今日数据无样本时没有显示「暂无真实样本」")
    for token in ("0.0%", "0%"):
        problems.check(token not in daily_text, f"今日数据无样本时出现误导性的 {token}：{daily_text[:160]!r}")
    problems.check(wait_state(page, "#capability-health", "ok"), "能力与就绪面板没有完成加载")
    health_text = page.inner_text("#capability-health")
    problems.check("未就绪" in health_text, f"能力与就绪面板没有写「未就绪」：{health_text[:120]!r}")
    problems.check("模式" in health_text, "能力与就绪面板缺少模式字段")

    click_view(page, "risk")
    problems.check(wait_state(page, "#risk-actions", "empty"), "动作日志为空时未进入空态")
    problems.check(NO_SAMPLE in page.inner_text("#risk-actions"), "动作日志空态没有显示「暂无真实样本」")
    problems.check(wait_state(page, "#risk-stability", "ok"), "稳定性快照区没有完成加载")
    problems.check(NO_SAMPLE in page.inner_text("#risk-stability"), "稳定性快照为空时没有显示「暂无真实样本」")
    risk_text = page.inner_text("#risk-metrics")
    problems.check("0.0%" not in risk_text, f"无任务时风险指标出现 0.0%：{risk_text[:160]!r}")

    click_view(page, "publish")
    open_publish_advanced(page)
    for selector in ("#publish-calendar", "#unknown-list", "#recovery-list"):
        problems.check(wait_state(page, selector, "empty"), f"{selector} 无数据时未进入空态，data-state={state_of(page, selector)}")
        problems.check(NO_SAMPLE in page.inner_text(selector), f"{selector} 空态没有显示「{NO_SAMPLE}」")
    problems.check(NO_SAMPLE in page.inner_text("#gate-checks"), "无内容任务时闸门区没有显示「暂无真实样本」")
    problems.check(wait_state(page, "#preflight-checks", "ok"), "preflight 面板没有完成加载")
    problems.check("未就绪" in page.inner_text("#preflight-checks"), "preflight 未就绪时没有明确写出来")

    for view in ("#view-trends", "#view-accounts", "#view-ops", "#view-risk", "#view-publish"):
        text = page.inner_text(view)
        problems.check("已完成" not in text, f"{view} 出现「已完成」的误导性结论")
    return problems


def path_e_ops_daily_weekly_gate(page: Any, trace: harness.ApiTrace, base_url: str) -> list[str]:
    trace.reset()
    """e) 运营日报 / 周报 / 门禁查看：断言真实接口与渲染内容。"""
    problems = Problems()
    goto_app(page, base_url)
    click_view(page, "ops")

    calls = {}
    for fragment in (
        "/api/health",
        "/api/ops/checkpoints",
        "/api/ops/daily",
        "/api/ops/weekly",
        "/api/ops/gate",
        "/api/ops/schedule",
        "/api/ops/capabilities",
    ):
        call = require_call(problems, trace, page, fragment, step="运营日报")
        if call is not None:
            calls[fragment] = call

    daily_call = calls.get("/api/ops/daily")
    if daily_call is not None:
        daily = daily_call.json() or {}
        problems.check("report_date" in daily, "今日数据响应缺少 report_date")
        problems.check("denominator_note" in daily, "今日数据响应缺少口径说明 denominator_note")
        problems.check("publish" in daily and "collection" in daily, "今日数据响应缺少 publish/collection 分组")
    weekly_call = calls.get("/api/ops/weekly")
    if weekly_call is not None:
        weekly = weekly_call.json() or {}
        problems.check(weekly.get("window_days") == 7, f"周复盘窗口应为 7 天，实际 {weekly.get('window_days')!r}")
        problems.check("denominator_note" in weekly, "周复盘响应缺少口径说明")
    gate_call = calls.get("/api/ops/gate")
    if gate_call is not None:
        gate = gate_call.json() or {}
        conditions = gate.get("conditions") or []
        problems.check(len(conditions) >= 6, f"准入判定条件只有 {len(conditions)} 条")
        problems.check(
            any(item.get("state") == "insufficient" for item in conditions),
            "准入判定没有把「样本不足」作为独立状态返回",
        )

    problems.check(page.inner_text("#checkpoint-list").strip() != "", "今日检查点没有渲染内容")
    verdict = page.inner_text("#gate-verdict")
    problems.check(verdict in {"可扩频", "样本不足", "暂不扩频"}, f"门禁结论异常：{verdict!r}")
    problems.check("样本不足" in page.inner_text("#gate-list"), "门禁列表没有展示「样本不足」条件")
    problems.check("7 天" in page.inner_text("#weekly-range"), "周复盘范围没有显示 7 天")
    problems.check("调度开关" in page.inner_text("#schedule-list"), "定时任务区没有渲染调度开关")
    problems.check("进入正式版本" in page.inner_text("#capability-list"), "能力取舍区没有渲染内容")
    return problems


def path_f_risk_events_actions(page: Any, trace: harness.ApiTrace, base_url: str) -> list[str]:
    trace.reset()
    """f) 风险事件与动作日志查看：真实动作日志必须能被读到并渲染。"""
    problems = Problems()
    action = seed_action_log()
    status, recorded = http_json(base_url, "/api/behavior/stability", "POST")
    require_ok(status, recorded, "记录稳定性快照", "/api/behavior/stability")

    goto_app(page, base_url)
    click_view(page, "risk")
    overview = require_call(problems, trace, page, "/api/behavior/overview", step="风险与异常")
    stability = require_call(problems, trace, page, "/api/behavior/stability", step="风险与异常")
    actions = require_call(problems, trace, page, "/api/behavior/actions", step="风险与异常")

    if overview is not None:
        data = overview.json() or {}
        problems.check("stability" in data and "frequency_expansion" in data, "行为总览响应缺少 stability/frequency_expansion")
    if stability is not None:
        data = stability.json() or {}
        problems.check(bool((data.get("report") or {}).get("checks")), "稳定性响应缺少检查项")
    if actions is not None:
        rows = actions.json() or []
        problems.check(
            any(item.get("action") == action for item in rows),
            f"动作日志接口没有返回刚写入的 {action}",
        )
    problems.check(action in page.inner_text("#risk-actions"), "动作日志渲染里没有刚写入的动作")
    problems.check("稳定性判定" in page.inner_text("#risk-stability"), "稳定性区域没有判定卡片")
    problems.check("扩频资格" in page.inner_text("#risk-metrics"), "风险指标缺少扩频资格")
    problems.check("版权风险事件" in page.inner_text("#risk-rights"), "版权风险事件区没有渲染")
    return problems


def path_i_publish_steps(page: Any, trace: harness.ApiTrace, base_url: str) -> list[str]:
    trace.reset()
    """i) 发布中心三步式：选内容 → 确认形态 → 手机预览，不启动真实发布会话。"""
    problems = Problems()
    job = seed_content_job(base_url)
    seed_job_image(job["id"])

    goto_app(page, base_url)
    click_view(page, "publish")
    page.wait_for_selector("[data-publish-job]", timeout=15000)
    problems.check(
        page.locator("#publish-step-nav [data-publish-step]").count() == 3,
        "发布中心不是三步式导航",
    )
    page.click('#publish-step-nav [data-publish-step="1"]')
    page.wait_for_selector('[data-publish-panel="1"]:not([hidden])', timeout=10000)
    page.locator("[data-publish-job]").first.click()
    page.wait_for_selector('[data-publish-panel="2"]:not([hidden])', timeout=10000)
    problems.check(
        page.locator('input[name="publish-form"]').count() == 3,
        "发布形态不是图文/纯图/视频三个选项",
    )
    problems.check(
        page.locator('input[name="publish-form"][value="video"]').is_disabled(),
        "视频发布形态没有被禁用",
    )
    page.click("#publish-next-to-final")
    page.wait_for_selector('[data-publish-panel="3"]:not([hidden])', timeout=15000)
    problems.check(page.locator(".phone-frame").is_visible(), "第三步没有手机预览框")
    box = page.locator(".phone-frame").bounding_box()
    problems.check(bool(box and box["height"] > box["width"]), "手机预览不是竖向比例")
    problems.check(
        page.locator("#publish-preview-title").count() == 1,
        "手机预览缺少标题区",
    )
    return problems


def path_d_publish_gate(page: Any, trace: harness.ApiTrace, base_url: str) -> list[str]:
    trace.reset()
    """d) 发布 11 项闸门逐项查看，覆盖 warn / insufficient / block 三态。"""
    problems = Problems()
    job = seed_content_job(base_url)
    seed_job_image(job["id"])
    # 清空标题与正文，制造可复现的 block（标题/正文）与 insufficient（复制检测无对照）状态
    status, updated = http_json(
        base_url,
        f"/api/jobs/{job['id']}",
        "PATCH",
        {"selected_title": "", "body": "", "selected_hook": ""},
    )
    require_ok(status, updated, "清空内容用于闸门检查", f"/api/jobs/{job['id']}")

    goto_app(page, base_url)
    click_view(page, "publish")
    open_publish_advanced(page)
    gate_call = require_call(problems, trace, page, f"/api/publish/gate/{job['id']}", step="发布闸门")
    checks: list[dict[str, Any]] = []
    if gate_call is not None:
        gate = gate_call.json() or {}
        checks = gate.get("checks") or []
        problems.check(len(checks) >= 11, f"闸门检查项只有 {len(checks)} 项，少于 11 项")
        states = {item.get("status") for item in checks}
        problems.check("warn" in states, f"闸门没有出现 warn 状态（实际 {sorted(states)}）")
        problems.check("insufficient" in states, f"闸门没有出现 insufficient 状态（实际 {sorted(states)}）")
        problems.check("block" in states, f"闸门没有出现 block 状态（实际 {sorted(states)}）")
        problems.check(gate.get("can_publish") is False, "存在阻断项时闸门却给出可发布")

    gate_text = wait_snapshot(page, "#gate-checks", "项检查", timeout=15000)
    for token in ("提醒", "拦截", "样本不足"):
        problems.check(token in gate_text, f"闸门区没有展示「{token}」状态")
    problems.check("项检查" in gate_text, "闸门区缺少检查项汇总")
    problems.check("暂不可发布" in gate_text, "存在阻断项时没有显示「暂不可发布」")
    for check in checks:
        problems.check(check["label"] in gate_text, f"闸门项「{check['label']}」没有逐项展示")

    page.click("#refresh-gate")
    refreshed = trace.wait_for(page, f"/api/publish/gate/{job['id']}", timeout=15000, index=1)
    problems.check(refreshed is not None, "点击刷新后没有再次请求发布闸门接口")

    preflight = require_call(problems, trace, page, "/api/publish/preflight", step="发布能力自检")
    if preflight is not None:
        data = preflight.json() or {}
        problems.check(data.get("can_publish_for_real") is False, "真实发布未就绪，preflight 却返回可真实发布")
        problems.check(bool(data.get("blocking_reasons")), "preflight 未就绪却没有返回阻断原因")
    preflight_text = wait_snapshot(page, "#preflight-checks", "未就绪", timeout=30000)
    problems.check("未就绪" in preflight_text, "preflight 面板没有明确显示未就绪")
    return problems


def path_a_trend_filter_detail_confirm(page: Any, trace: harness.ApiTrace, base_url: str) -> list[str]:
    trace.reset()
    """a) 趋势：筛选 → 详情 → 人工确认（观察请求/响应与列表状态变化）。"""
    problems = Problems()
    content_id = f"ui-paths-a-{int(time.time() * 1000)}"
    tier = seed_trend_candidate(base_url, content_id, "UI 路径：通勤穿搭候选")

    goto_app(page, base_url)
    click_view(page, "trends")
    listing = require_call(problems, trace, page, "/api/trends?limit=30", step="热点候选")
    if listing is not None:
        items = listing.json() or []
        problems.check(
            any(item.get("content_id") == content_id for item in items),
            f"候选列表响应里没有 {content_id}",
        )
    if not problems and not page.wait_for_selector(f'[data-content-id="{content_id}"]', timeout=15000):
        problems.append("候选卡片没有渲染出来")
        return problems
    page.wait_for_selector(f'[data-content-id="{content_id}"]', timeout=15000)

    # 筛选：按该候选的真实分层过滤，断言请求带上 tier 参数且响应仍包含该候选
    page.select_option("#trend-tier-filter", tier)
    filtered = require_call(problems, trace, page, f"tier={tier}", step="候选筛选")
    if filtered is not None:
        filtered_items = filtered.json() or []
        problems.check(
            any(item.get("content_id") == content_id for item in filtered_items),
            f"按分层 {tier} 筛选后响应里没有 {content_id}",
        )
    problems.check(
        wait_text(page, f'[data-content-id="{content_id}"]', "查看详情"),
        "筛选后候选卡片没有显示「查看详情」",
    )

    # 详情：断言详情接口请求与响应字段
    page.click(f'[data-content-id="{content_id}"] [data-action="trend-detail"]')
    detail_call = require_call(problems, trace, page, f"/api/trends/{content_id}?", step="候选详情")
    if detail_call is not None:
        detail = detail_call.json() or {}
        problems.check(detail.get("content_id") == content_id, "详情响应 content_id 不匹配")
        problems.check("snapshots" in detail and "rates" in detail, "详情响应缺少 snapshots/rates")
        problems.check(detail.get("decision") is None, "新候选不应已有历史判定")
    problems.check(wait_text(page, "#trend-detail", content_id, timeout=15000), "详情面板没有渲染内容")

    # 人工确认：从详情面板操作，断言 POST body 与服务端状态
    page.fill("#trend-operator", "浏览器路径测试")
    before_text = page.inner_text(f'[data-content-id="{content_id}"]')
    page.click('#trend-detail [data-action="trend-decision"][data-decision="to_topic"]')
    decision_call = require_call(
        problems,
        trace,
        page,
        f"/api/trends/{content_id}/decision",
        method="POST",
        step="人工确认",
    )
    if decision_call is not None:
        post = json.loads(decision_call.post_data or "{}")
        problems.check(post.get("decision") == "to_topic", f"人工确认请求体 decision 不对：{post}")
        problems.check(post.get("decided_by") == "浏览器路径测试", f"人工确认请求体缺少确认人：{post}")
        response = decision_call.json() or {}
        problems.check(response.get("decision") == "to_topic", "人工确认响应没有返回 to_topic")

    problems.check(
        wait_text(page, f'[data-content-id="{content_id}"]', "进入选题", timeout=15000),
        f"确认后列表状态没有变化（确认前：{before_text[:120]!r}）",
    )
    problems.check("未判定" not in page.inner_text(f'[data-content-id="{content_id}"]'), "确认后列表仍显示未判定")

    status, items = http_json(base_url, "/api/trends?limit=100&window_minutes=1440")
    require_ok(status, items, "人工确认后核对候选", "/api/trends")
    matched = [item for item in items if item["content_id"] == content_id]
    problems.check(
        bool(matched) and (matched[0].get("decision") or {}).get("decision") == "to_topic",
        "服务端没有持久化人工确认结果",
    )
    return problems


def path_b_template_confirm_reject(page: Any, trace: harness.ApiTrace, base_url: str) -> list[str]:
    trace.reset()
    """b) 模板候选：确认与退回（版权明确可商用的候选才能确认）。"""
    problems = Problems()
    content_id = f"ui-paths-template-{int(time.time() * 1000)}"
    seed_trend_candidate(base_url, content_id, "UI 路径：可商用模板候选", commercial=True)

    goto_app(page, base_url)
    click_view(page, "trends")
    page.fill("#trend-operator", "浏览器路径测试")
    if not wait_text(page, "#trend-list", content_id, timeout=20000):
        problems.append(f"候选列表没有渲染 {content_id}")
        return problems

    page.click(f'[data-content-id="{content_id}"] [data-action="trend-template"]')
    confirm_call = require_call(
        problems, trace, page, f"/api/trends/{content_id}/template", method="POST", step="模板确认"
    )
    if confirm_call is not None:
        confirmed = confirm_call.json() or {}
        problems.check(confirmed.get("status") == "confirmed", "模板确认响应状态不是 confirmed")
        problems.check(confirmed.get("confirmed_by") == "浏览器路径测试", "模板确认响应缺少确认人")

    problems.check(
        wait_text(page, "#template-list", content_id, timeout=15000),
        "确认后模板候选列表没有出现该内容",
    )
    problems.check("已确认" in page.inner_text("#template-list"), "模板候选列表没有显示「已确认」")

    page.click("#template-list [data-action='template-reject']")
    reject_call = require_call(
        problems, trace, page, "/api/trends/templates/", method="POST", step="模板退回"
    )
    if reject_call is not None:
        rejected = reject_call.json() or {}
        problems.check(rejected.get("status") == "rejected", "模板退回响应状态不是 rejected")

    problems.check(
        wait_text(page, "#template-list", "已拒绝", timeout=15000),
        "退回后模板候选列表没有显示「已拒绝」",
    )
    status, items = http_json(base_url, "/api/trends/templates?limit=50")
    require_ok(status, items, "退回后核对模板", "/api/trends/templates")
    matched = [item for item in items.get("items", []) if item["content_id"] == content_id]
    problems.check(
        bool(matched) and matched[0]["status"] == "rejected",
        "服务端没有把模板候选标记为 rejected",
    )
    return problems


def path_c_account_lifecycle(page: Any, trace: harness.ApiTrace, base_url: str) -> list[str]:
    trace.reset()
    """c) 目标账号：新增 → 暂停 → 恢复 → 查看特征 → 删除。"""
    problems = Problems()
    account_id = f"ui-paths-account-{int(time.time() * 1000)}"
    goto_app(page, base_url)
    click_view(page, "accounts")

    page.fill("#account-id", account_id)
    page.fill("#account-name", "浏览器路径观察号")
    page.fill("#account-purpose", "验证观察链路")
    page.click("#account-create")
    created = require_call(problems, trace, page, "/api/accounts", method="POST", step="新增账号")
    if created is not None:
        post = json.loads(created.post_data or "{}")
        problems.check(post.get("account_id") == account_id, f"新增账号请求体不对：{post}")
        problems.check((created.json() or {}).get("account_id") == account_id, "新增账号响应 account_id 不匹配")
    problems.check(wait_text(page, "#account-list", account_id, timeout=15000), "新增后观察列表没有出现该账号")
    problems.check("观察中" in page.inner_text("#account-list"), "新增账号没有显示观察中状态")

    page.click(f'[data-account-id="{account_id}"] [data-action="account-toggle"]')
    paused = require_call(problems, trace, page, f"/api/accounts/{account_id}/pause", method="POST", step="暂停账号")
    if paused is not None:
        problems.check((paused.json() or {}).get("status") == "paused", "暂停接口没有返回 paused")
    problems.check(wait_text(page, f'[data-account-id="{account_id}"]', "已暂停", timeout=15000), "暂停后列表没有显示已暂停")

    page.click(f'[data-account-id="{account_id}"] [data-action="account-toggle"]')
    resumed = require_call(problems, trace, page, f"/api/accounts/{account_id}/resume", method="POST", step="恢复账号")
    if resumed is not None:
        problems.check((resumed.json() or {}).get("status") == "active", "恢复接口没有返回 active")
    problems.check(wait_text(page, f'[data-account-id="{account_id}"]', "观察中", timeout=15000), "恢复后列表没有显示观察中")

    page.click(f'[data-account-id="{account_id}"] [data-action="account-detail"]')
    summary_call = require_call(
        problems, trace, page, f"/api/accounts/{account_id}/summary", step="账号特征"
    )
    compare_call = require_call(
        problems, trace, page, f"/api/accounts/{account_id}/compare", step="账号对比"
    )
    if summary_call is not None:
        summary = summary_call.json() or {}
        problems.check(summary.get("sample_size") == 0, "新账号不应已有快照样本")
    if compare_call is not None:
        compare = compare_call.json() or {}
        problems.check("differentiation_opportunities" in compare, "对比响应缺少差异化机会字段")
    detail_text = page.inner_text("#account-detail")
    problems.check(NO_SAMPLE in detail_text, "没有真实快照时账号特征没有显示「暂无真实样本」")
    problems.check("样本不足" in detail_text, "没有真实快照时账号特征没有显示样本不足")

    page.click(f'[data-account-id="{account_id}"] [data-action="account-delete"]')
    deleted = require_call(problems, trace, page, f"/api/accounts/{account_id}", method="DELETE", step="删除账号")
    if deleted is not None:
        problems.check(deleted.status() == 200, "删除账号没有返回 200")
    page.wait_for_timeout(500)
    problems.check(account_id not in page.inner_text("#account-list"), "删除后观察列表仍显示该账号")
    status, targets = http_json(base_url, "/api/accounts")
    require_ok(status, targets, "删除后核对账号", "/api/accounts")
    problems.check(
        all(item["account_id"] != account_id for item in targets),
        "服务端仍能查到已删除账号",
    )
    return problems


def path_g_error_retry(page: Any, trace: harness.ApiTrace, base_url: str) -> list[str]:
    trace.reset()
    """g) 失败态：mock 500/400，断言错误详情 + 重试按钮，且重试后恢复。"""
    problems = Problems()
    goto_app(page, base_url)

    # 500：今日数据接口
    def fail_500(route: Any) -> None:
        route.fulfill(
            status=500,
            content_type="application/json",
            body=json.dumps({"detail": "模拟后端故障：日报服务暂时不可用"}, ensure_ascii=False),
        )

    page.route("**/api/ops/daily*", fail_500)
    click_view(page, "ops")
    problems.check(wait_state(page, "#daily-metrics", "error", timeout=15000), "500 时今日数据没有进入错误态")
    error_text = page.inner_text("#daily-metrics")
    problems.check("加载失败" in error_text, f"错误态没有显示加载失败：{error_text[:160]!r}")
    problems.check("模拟后端故障" in error_text, "错误态没有展示后端 detail")
    problems.check("HTTP 500" in error_text, "错误态没有标明 HTTP 状态码")
    problems.check("重试" in error_text, "错误态没有重试按钮")
    problems.check(
        page.locator('#daily-metrics [data-action="ops-retry"]').count() == 1,
        "错误态缺少可点击的重试按钮",
    )
    failed_call = trace.wait_for(page, "/api/ops/daily", timeout=10000)
    problems.check(failed_call is not None and failed_call.status() == 500, "页面没有记录到 500 的日报请求")

    page.unroute("**/api/ops/daily*")
    first_count = len(trace.find("/api/ops/daily"))
    page.click('#daily-metrics [data-action="ops-retry"]')
    problems.check(wait_state(page, "#daily-metrics", "ok", timeout=15000), "重试后今日数据没有恢复为 ok 状态")
    problems.check(
        len(trace.find("/api/ops/daily")) > first_count,
        "点击重试后没有重新请求今日数据接口",
    )
    recovered = trace.wait_for(page, "/api/ops/daily", timeout=10000, index=first_count)
    problems.check(recovered is not None and recovered.status() == 200, "重试请求没有返回 200")

    # 400：热点趋势摘要接口
    def fail_400(route: Any) -> None:
        route.fulfill(
            status=400,
            content_type="application/json",
            body=json.dumps({"detail": "非法窗口参数：window_minutes 超出范围"}, ensure_ascii=False),
        )

    page.route("**/api/trends/summary*", fail_400)
    click_view(page, "trends")
    problems.check(wait_state(page, "#trend-summary", "error", timeout=15000), "400 时趋势摘要没有进入错误态")
    summary_text = page.inner_text("#trend-summary")
    problems.check("HTTP 400" in summary_text, "400 错误态没有标明 HTTP 状态码")
    problems.check("非法窗口参数" in summary_text, "400 错误态没有展示后端 detail")
    page.unroute("**/api/trends/summary*")
    page.click('#trend-summary [data-action="ops-retry"]')
    problems.check(
        wait_state(page, "#trend-summary", ("ok", "empty"), timeout=15000),
        "重试后趋势摘要没有恢复",
    )

    # 页面内请求日志应能定位失败接口
    requests_log = page.evaluate("() => (window.opsUiState && window.opsUiState.requests) || []")
    problems.check(
        any(row.get("path", "").startswith("/api/ops/daily") and row.get("status") == 500 for row in requests_log),
        f"页面请求日志没有记录失败的日报接口：{requests_log[-3:]}",
    )
    return problems


KEY_PATHS: list[tuple[str, str, Callable[[Any, harness.ApiTrace, str], list[str]]]] = [
    ("h", "空数据态与未就绪能力", path_h_empty_states),
    ("e", "运营日报/周报/门禁查看", path_e_ops_daily_weekly_gate),
    ("f", "风险事件与动作日志查看", path_f_risk_events_actions),
    ("d", "发布闸门逐项查看（warn/insufficient/block）", path_d_publish_gate),
    ("a", "趋势筛选 → 详情 → 人工确认", path_a_trend_filter_detail_confirm),
    ("b", "模板候选确认与退回", path_b_template_confirm_reject),
    ("c", "目标账号新增/暂停/恢复/特征/删除", path_c_account_lifecycle),
    ("g", "失败态错误详情与重试恢复", path_g_error_retry),
]
