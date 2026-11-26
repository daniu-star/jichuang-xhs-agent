"""前端界面冒烟检查：逐个打开工作台页面，抓控制台错误并截图。

用法（在项目根目录）：
    python scripts/ui_smoke.py

为什么需要它：界面不在 pytest 覆盖范围内，而"页面能打开、接口能返回、渲染不报错"
只能靠真实浏览器验证。本脚本用临时数据目录启动一份独立服务，不会污染真实数据。
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import threading
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# 必须在导入 app.* 之前指定数据目录，否则会写到真实数据库
_DATA_DIR = tempfile.mkdtemp(prefix="jichuang-ui-smoke-")
os.environ["JICHUANG_DATA_DIR"] = _DATA_DIR
os.environ["ENABLE_SCHEDULER"] = "false"

VIEWS = [
    ("signals", "信号采集"),
    ("trends", "选题工作台"),
    ("factory", "内容工厂"),
    ("publish", "发布中心"),
    ("ops", "运营日报"),
    ("risk", "风险与异常"),
    ("accounts", "目标账号"),
    ("knowledge", "知识中心"),
    ("profile", "经营简报"),
]

# 每个页面必须有内容的容器
EXPECT = {
    "trends": ["#trend-summary", "#trend-list", "#template-list"],
    "accounts": ["#account-list", "#account-detail", "#proposal-list"],
    "ops": ["#checkpoint-list", "#gate-list", "#daily-metrics", "#schedule-list", "#capability-list"],
    "risk": ["#risk-metrics", "#risk-stability", "#risk-actions", "#risk-rights"],
    "publish": [
        "#gate-checks",
        "#recovery-list",
        "#outcome-session",
        "#publish-mode",
        "#publish-calendar",
        "#unknown-list",
    ],
}


def _interactions(page) -> list[str]:
    """点击真实按钮，验证 data-action 委托与表单提交打通了后端。"""
    problems: list[str] = []
    account_id = f"ui-smoke-{int(time.time())}"

    page.click('.nav-item[data-view="accounts"]')
    page.wait_for_timeout(500)
    page.fill("#account-id", account_id)
    page.fill("#account-name", "冒烟测试账号")
    page.click("#account-create")
    page.wait_for_timeout(1200)
    if account_id not in page.inner_text("#account-list"):
        problems.append("accounts: 加入观察列表后列表没有出现新账号")

    page.click(f'[data-action="account-toggle"][data-id="{account_id}"]')
    page.wait_for_timeout(1200)
    if "已暂停" not in page.inner_text("#account-list") and "paused" not in page.inner_text("#account-list"):
        problems.append("accounts: 暂停按钮没有生效")

    page.click(f'[data-action="account-detail"][data-id="{account_id}"]')
    page.wait_for_timeout(1200)
    if "特征总结" not in page.inner_text("#account-detail") and "样本" not in page.inner_text("#account-detail"):
        problems.append("accounts: 查看特征没有渲染结果")

    page.click(f'[data-action="account-delete"][data-id="{account_id}"]')
    page.wait_for_timeout(1200)
    if account_id in page.inner_text("#account-list"):
        problems.append("accounts: 删除按钮没有生效")

    # 趋势页：没有确认人时必须拦住，而不是静默记录
    page.click('.nav-item[data-view="ops"]')
    page.wait_for_timeout(500)
    page.click("#ops-refresh")
    page.wait_for_timeout(500)
    if not page.inner_text("#schedule-list").strip():
        problems.append("ops: 定时任务区域没有内容")
    return problems


def _wait_ready(url: str, timeout: float = 40.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url + "/api/health", timeout=2) as response:
                if response.status == 200:
                    return
        except Exception:  # noqa: BLE001 - 还没起来就继续等  # broad-except: 边界层，服务就绪轮询边界：未起来时连接异常属预期，继续重试
            time.sleep(0.3)
    raise SystemExit("服务未能在超时内启动")


def main() -> int:
    import uvicorn

    from app.db import init_db
    from app.main import app
    from app.services.publisher import install_playwright_exit_drain

    init_db()
    port = 8123
    server = uvicorn.Server(
        uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
    )
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{port}"
    _wait_ready(base)

    # find_chromium() 只用 p.chromium.executable_path 这类只读属性探测浏览器，
    # Playwright 1.62 会因此留下 pending 的协议任务。先补排空步骤再探测。
    install_playwright_exit_drain()
    from playwright.sync_api import sync_playwright
    from tests.mock_publish.server import find_chromium

    executable = find_chromium()
    out_dir = ROOT / "验收记录" / "ui-smoke"
    out_dir.mkdir(parents=True, exist_ok=True)
    failures: list[str] = []
    cleanup_failures: list[str] = []
    # 资源所有权：本函数创建 playwright → browser → context → page，
    # 也由本函数在 finally 里按 page → context → browser → playwright 关闭。
    playwright = None
    browser = None
    context = None
    page = None
    try:
        playwright = sync_playwright().start()
        launch = {"headless": True}
        if executable:
            launch["executable_path"] = executable
        browser = playwright.chromium.launch(**launch)
        context = browser.new_context(viewport={"width": 1440, "height": 1000})
        page = context.new_page()
        errors: list[str] = []
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.goto(f"{base}/?skip_onboarding=1", wait_until="networkidle")
        page.wait_for_selector("#view-signals", state="visible")

        for name, title in VIEWS:
            errors.clear()
            page.click(f'.nav-item[data-view="{name}"]')
            page.wait_for_timeout(700)
            page_title = page.inner_text("#page-title")
            if title not in page_title:
                failures.append(f"{name}: 标题显示为 {page_title!r}")
            visible = page.eval_on_selector(f"#view-{name}", "el => el.classList.contains('is-active')")
            if not visible:
                failures.append(f"{name}: 视图未激活")
            for selector in EXPECT.get(name, []):
                if page.eval_on_selector_all(selector, "els => els.length") == 0:
                    failures.append(f"{name}: 缺少容器 {selector}")
                elif not page.inner_text(selector).strip():
                    failures.append(f"{name}: 容器 {selector} 没有渲染内容")
            text = page.inner_text(f"#view-{name}")
            if "�" in text:
                failures.append(f"{name}: 出现乱码字符")
            page.screenshot(path=str(out_dir / f"{name}.png"), full_page=False)
            if errors:
                failures.append(f"{name}: 控制台错误 {errors[:3]}")

        failures.extend(_interactions(page))
    except Exception as exc:  # noqa: BLE001 - 冒烟脚本要把异常写进报告，而不是只抛栈  # broad-except: 边界层，UI 巡检边界：单视图断言失败记入 failures 继续
        failures.append(f"浏览器巡检异常：{type(exc).__name__}: {exc}")
    finally:
        # 关闭顺序与 app/publish_worker.py 一致：page → context → browser → playwright；
        # 任一步失败都要出现在报告里，不能静默吞掉。
        for name, closer in (
            ("page", (lambda: page.close()) if page is not None else None),
            ("context", (lambda: context.close()) if context is not None else None),
            ("browser", (lambda: browser.close()) if browser is not None else None),
            ("playwright", (lambda: playwright.stop()) if playwright is not None else None),
        ):
            if closer is None:
                continue
            try:
                closer()
            except Exception as exc:  # noqa: BLE001 - 关闭失败进报告  # broad-except: 边界层，UI 巡检收尾边界：清理失败汇总进 cleanup_failures
                cleanup_failures.append(f"{name} 关闭失败：{type(exc).__name__}: {exc}")
        server.should_exit = True
        thread.join(timeout=10)
        if thread.is_alive():
            cleanup_failures.append("uvicorn server 线程未在 10s 内退出")

    failures.extend(cleanup_failures)
    report = {
        "views": [name for name, _ in VIEWS],
        "failures": failures,
        "cleanup_failures": cleanup_failures,
        "screenshots": str(out_dir),
        "checked_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
