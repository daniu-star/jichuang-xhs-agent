"""运营界面关键链路浏览器回归（对应任务 V2-3-03 / 审计 P1-11）。

一条链路一条用例，可单独运行：

    python -m pytest tests/ui/test_ops_paths.py -q
    python -m pytest tests/ui/test_ops_paths.py::test_a_trend_filter_detail_confirm -q

用例按 `paths.KEY_PATHS` 的顺序执行：
- `h` 空数据态必须最先跑，因为它要求数据目录里还没有任何真实样本
  （每次 pytest 会话由 `tests/conftest.py` 创建新的临时数据目录，单独运行同样成立）；
- 其余用例自己准备数据，互不依赖。
"""
from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from . import harness, paths


@pytest.fixture(scope="module")
def fresh_database():
    """把会话库挪开、重建空库，结束后还原；理由见模块顶部说明。"""
    from app.config import settings
    from app.db import init_db

    db_path = Path(settings.app_db)
    backup_path = db_path.with_name(db_path.name + ".ui-paths-backup")
    moved: list[tuple[Path, Path]] = []
    for suffix in ("", "-wal", "-shm"):
        source = Path(str(db_path) + suffix)
        if source.exists():
            target = Path(str(backup_path) + suffix)
            if target.exists():
                target.unlink()
            shutil.move(str(source), str(target))
            moved.append((source, target))
    init_db()
    try:
        yield
    finally:
        for source, target in moved:
            if source.exists():
                source.unlink()
            shutil.move(str(target), str(source))


@pytest.fixture(scope="module")
def server(fresh_database):
    """整份用例共用一个独立端口的服务，避免反复启动 uvicorn。"""
    with harness.running_server() as handle:
        yield handle


@pytest.fixture(scope="module")
def browser():
    """整份用例共用一个 Chromium 进程：启动成本约 10s，9 条用例各起一次就浪费两分钟。"""
    with harness.running_browser() as shared_browser:
        yield shared_browser


@pytest.fixture()
def page(browser):
    """每例一个全新 context + page，隔离边界不因为复用进程而放宽。"""
    with harness.browser_page(browser) as browser_page:
        yield browser_page


@pytest.fixture()
def trace(page):
    recorder = harness.ApiTrace()
    recorder.attach(page)
    return recorder


def _run(page, trace, server, key: str, case) -> None:
    problems = list(case(page, trace, server.base_url))
    if trace.errors:
        problems.append("页面出现未捕获异常：" + "；".join(trace.errors))
    screenshot = paths.save_screenshot(page, f"path-{key}")
    assert problems == [], (
        f"关键链路 {key} 失败（{len(problems)} 个问题）：\n- "
        + "\n- ".join(problems)
        + f"\n截图：{screenshot}"
    )


def test_h_empty_states(page, trace, server):
    """h) 无数据时显示「暂无真实样本」，不出现 0 或「已完成」，未就绪能力如实呈现。"""
    _run(page, trace, server, "h", paths.path_h_empty_states)


def test_e_ops_daily_weekly_gate(page, trace, server):
    """e) 运营日报 / 周报 / 门禁：断言真实接口响应与页面渲染。"""
    _run(page, trace, server, "e", paths.path_e_ops_daily_weekly_gate)


def test_f_risk_events_actions(page, trace, server):
    """f) 风险事件与动作日志：写入真实动作日志后能在页面读到。"""
    _run(page, trace, server, "f", paths.path_f_risk_events_actions)


def test_d_publish_gate(page, trace, server):
    """d) 发布 11 项闸门逐项查看，覆盖 warn / insufficient / block 三态。"""
    _run(page, trace, server, "d", paths.path_d_publish_gate)


def test_i_publish_steps(page, trace, server):
    """i) 发布中心三步式与手机预览，不启动真实发布会话。"""
    _run(page, trace, server, "i", paths.path_i_publish_steps)


def test_a_trend_filter_detail_confirm(page, trace, server):
    """a) 趋势：筛选 → 详情 → 人工确认，断言请求体、响应与列表状态变化。"""
    _run(page, trace, server, "a", paths.path_a_trend_filter_detail_confirm)


def test_b_template_confirm_reject(page, trace, server):
    """b) 模板候选：确认与退回，断言服务端状态持久化。"""
    _run(page, trace, server, "b", paths.path_b_template_confirm_reject)


def test_c_account_lifecycle(page, trace, server):
    """c) 目标账号：新增 → 暂停 → 恢复 → 查看特征 → 删除。"""
    _run(page, trace, server, "c", paths.path_c_account_lifecycle)


def test_g_error_retry(page, trace, server):
    """g) 失败态：mock 500/400，断言错误详情 + 重试按钮，重试后恢复。"""
    _run(page, trace, server, "g", paths.path_g_error_retry)
