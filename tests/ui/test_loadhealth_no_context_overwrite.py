"""R10-8 回归：健康检查不得把用户正在编辑的任务换成别的任务。

``loadHealth`` 在启动、确认登录态、更新 Cookie 后都会被调用。修复前它无条件执行
``currentJob = jobs[0]``，而 ``#save-job`` PATCH 的是 ``currentJob.id`` —— 用户在编辑
任务 A 时点一下"检查登录状态"，再点保存，A 的标题/正文会被写进任务 B（静默写错记录）。

本用例断言：

1. ``loadHealth()`` 之后 ``currentJob.id`` 仍是用户正在编辑的 A；
2. 保存后服务端 A 的正文是用户输入；
3. 服务端 B 的正文一个字都没变。

修复前第 1 条就会失败（``currentJob`` 被换成 jobs[0]），修复后通过。
"""
from __future__ import annotations

from typing import Any

import pytest

from . import harness, paths

EDITED_BODY = "R10-8 用户正在编辑的正文：保存必须写到这一篇任务，不能写到别的任务。"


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


def _open_job(page: Any, job_id: Any) -> None:
    """把页面切到内容工厂并显式打开指定任务（等价于用户从选题卡进来）。"""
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


def _server_job(base_url: str, job_id: Any) -> dict[str, Any]:
    status, payload = paths.http_json(base_url, f"/api/jobs/{job_id}")
    assert status == 200, f"读取任务 {job_id} 失败：HTTP {status} {payload}"
    return payload


def test_loadhealth_keeps_users_current_job(page, server):
    console: list[str] = []
    page.on("console", lambda message: console.append(message.text))

    job_a = paths.seed_content_job(server.base_url)
    job_b = paths.seed_content_job(server.base_url)
    # 任务列表按 id 倒序，jobs[0] 是最新创建的一篇 —— 正是修复前会顶替用户上下文的那篇。
    assert int(job_b["id"]) > int(job_a["id"])

    paths.goto_app(page, server.base_url)
    _open_job(page, job_a["id"])

    page.fill("#job-body", EDITED_BODY)
    page.wait_for_function("() => document.querySelector('#job-editor').dataset.dirty === 'true'", timeout=5000)

    before = page.evaluate("() => Number(currentJob && currentJob.id)")
    assert before == int(job_a["id"]), f"打开任务 A 后 currentJob 应是 A：{before}"

    # 触发真实 loadHealth（用户在工厂里点「检查登录状态」/Cookie 刷新后会走这里）
    page.evaluate("() => window.loadHealth()")
    page.wait_for_function(
        "() => { const el = document.querySelector('#top-status'); return el && el.textContent.length > 0; }",
        timeout=20000,
    )

    after = page.evaluate("() => Number(currentJob && currentJob.id)")
    editor_title = page.evaluate("() => document.querySelector('#job-id').textContent")
    problems: list[str] = []

    if after != int(job_a["id"]):
        problems.append(
            f"loadHealth 之后 currentJob 被换成了任务 {after}（用户正在编辑的是 {job_a['id']}），"
            "下一步点保存就会把 A 的内容写进这一篇"
        )
    if f"#{job_a['id']}" not in editor_title:
        problems.append(f"编辑器头部显示的已不是任务 A：{editor_title!r}")

    # 用户点保存：必须写到 A，B 保持原样
    page.click("#save-job")
    page.wait_for_function("() => document.querySelector('#job-editor').dataset.dirty !== 'true'", timeout=15000)

    saved_a = _server_job(server.base_url, job_a["id"])
    saved_b = _server_job(server.base_url, job_b["id"])
    if str(saved_a.get("body") or "") != EDITED_BODY:
        problems.append(f"保存没有写进任务 A：服务端 A 的正文是 {saved_a.get('body')!r}")
    if str(saved_b.get("body") or "") == EDITED_BODY:
        problems.append("任务 B 的正文被写成了用户的编辑内容（静默写错记录）")

    errors = [message for message in console if "Uncaught" in message]
    if errors:
        problems.append("控制台出现未捕获错误：" + "；".join(errors))

    screenshot = paths.save_screenshot(page, "loadhealth-no-overwrite")
    assert problems == [], "R10-8 未修复：\n- " + "\n- ".join(problems) + f"\n截图：{screenshot}"
