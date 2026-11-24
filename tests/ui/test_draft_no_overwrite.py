"""R4-06 回归：豆包初稿完成的后台轮询不得静默覆盖用户正在编辑的内容。

链路：用户在工厂里改正文/标题 → 后台 ``draft-status`` 变成 ``completed`` →
前端重新拉取任务 JSON 并重渲染。期望是「合并」而不是「整体替换」：

* 用户改过的字段保持用户输入；
* 用户没碰过的字段补成服务端的新值；
* toast 必须说清是「保留」还是「替换」，不能只说"替换模板初稿"。

修复前 ``renderJob(currentJob, {force: true})`` 会绕过 ``sameJob && jobDirty`` 的
脏检查，把用户正文整体覆盖 —— 本用例在修复前失败、修复后通过。
"""
from __future__ import annotations

import json
from typing import Any

import pytest

from . import harness, paths

USER_BODY = "用户手写正文：这段是我在等初稿时写的，后台轮询不许覆盖它。"
SERVER_BODY = "豆包补全后的模板初稿正文（服务端版本）。"
SERVER_TITLE = "豆包补全后的标题"


@pytest.fixture(scope="module")
def server():
    with harness.running_server() as handle:
        yield handle


@pytest.fixture(scope="module")
def browser():
    with harness.running_browser() as shared_browser:
        yield shared_browser


@pytest.fixture()
def page(browser):
    with harness.browser_page(browser) as browser_page:
        yield browser_page


def _path_of(url: Any) -> str:
    raw = url if isinstance(url, str) else getattr(url, "path", "")
    return raw.split("?")[0]


def _route_job_json(page: Any, job: dict[str, Any]) -> None:
    """把「初稿完成后重新拉取的那个任务」替换成服务端补全后的版本。"""

    payload = dict(job)
    payload.update({"body": SERVER_BODY, "selected_title": SERVER_TITLE})
    body = json.dumps(payload, ensure_ascii=False)

    def matches(url: Any) -> bool:
        return _path_of(url).endswith(f"/api/jobs/{job['id']}")

    page.route(matches, lambda route: route.fulfill(status=200, content_type="application/json", body=body))


def _route_draft_status(page: Any, job_id: Any) -> None:
    body = json.dumps({"status": "completed", "message": "豆包初稿已完成", "progress": 100}, ensure_ascii=False)

    def matches(url: Any) -> bool:
        return _path_of(url).endswith(f"/api/jobs/{job_id}/draft-status")

    page.route(matches, lambda route: route.fulfill(status=200, content_type="application/json", body=body))


def _open_job(page: Any, job_id: Any) -> None:
    page.evaluate("() => window.showView('factory')")
    page.wait_for_selector("#job-editor", state="visible", timeout=20000)
    page.evaluate(
        """async (id) => {
            const jobs = await api('/api/jobs');
            const job = jobs.find((item) => Number(item.id) === Number(id));
            if (!job) throw new Error('测试任务不存在：' + id);
            currentJob = job;
            renderJob(job, { force: true });
        }""",
        job_id,
    )
    page.wait_for_function("() => document.querySelector('#job-editor').dataset.dirty !== 'true'", timeout=10000)


def test_draft_completion_keeps_user_edits(page, server):
    console: list[str] = []
    page.on("console", lambda message: console.append(message.text))
    job = paths.seed_content_job(server.base_url)
    paths.goto_app(page, server.base_url)
    _open_job(page, job["id"])

    # 用户手写正文（fill 会派发 input 事件，触发 markJobDirty）
    page.fill("#job-body", USER_BODY)
    page.wait_for_function("() => document.querySelector('#job-editor').dataset.dirty === 'true'", timeout=5000)

    _route_draft_status(page, job["id"])
    _route_job_json(page, job)

    # 直接驱动轮询（真实链路由后端任务触发），等待它走完 completed 分支
    page.evaluate("(id) => window.pollJobDraft(id)", job["id"])
    page.wait_for_function(
        "() => { const el = document.querySelector('#toast');"
        " return el && el.textContent.trim().length > 0; }",
        timeout=15000,
    )

    body = page.input_value("#job-body")
    title = page.input_value("#job-title")
    toast_text = page.inner_text("#toast")
    dirty_flag_visible = page.evaluate(
        "() => { const el = document.querySelector('#job-dirty-flag');"
        " return Boolean(el) && !el.classList.contains('hidden'); }"
    )
    save_enabled = page.evaluate("() => !document.querySelector('#save-job').disabled")
    problems: list[str] = []

    if USER_BODY not in body:
        problems.append(f"初稿完成后用户正文被覆盖：{body!r}")
    if title != SERVER_TITLE:
        problems.append(f"用户没改过的标题没有补成服务端新值：{title!r} != {SERVER_TITLE!r}")
    if "保留" not in toast_text and "未覆盖" not in toast_text:
        problems.append(f"toast 没有说清保留还是替换：{toast_text!r}")
    if not dirty_flag_visible:
        problems.append("合并后「未保存」标记消失了，用户以为已经保存")
    if not save_enabled:
        problems.append("合并后「保存新版本」按钮被禁用，用户没法把草稿存下去")
    errors = [message for message in console if "错误" in message and "Uncaught" in message]
    if errors:
        problems.append("控制台出现未捕获错误：" + "；".join(errors))

    screenshot = paths.save_screenshot(page, "draft-no-overwrite")
    assert problems == [], "R4-06 未修复：\n- " + "\n- ".join(problems) + f"\n截图：{screenshot}"
