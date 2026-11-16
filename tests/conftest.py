"""测试数据隔离与资源收尾。

必须在任何 app.* 导入之前设置 JICHUANG_DATA_DIR，因为 app.config 在导入时
就把 settings 固化成了不可变对象；等测试开始后再改环境变量不会生效。
"""
from __future__ import annotations

import gc
import os
import shutil
import sys
import tempfile
import time

import pytest

_TEST_DATA_DIR = tempfile.mkdtemp(prefix="jichuang-test-data-")
os.environ["JICHUANG_DATA_DIR"] = _TEST_DATA_DIR
# 定时任务会在服务启动时拉起后台线程；测试里由专门用例显式驱动，避免真实时钟触发采集
os.environ["ENABLE_SCHEDULER"] = "false"
# 回归测试不访问真实小红书详情接口；需要验证补全链路的用例显式 monkeypatch。
os.environ["JICHUANG_ENRICH_SIGNAL_DETAILS"] = "0"
os.environ["JICHUANG_AUTO_VISUAL_ANALYSIS"] = "0"
# 建任务默认调用豆包生成文案；测试不联网，统一走确定性模板，避免慢与偶发失败。
os.environ["JICHUANG_AUTO_COPY_LLM"] = "0"
# 用户 .env 里的发布开关与灰度模式是「本机运行策略」，不应该决定测试结果：
# 这里固定成发布可用、非灰度（灰度相关行为由对应用例显式改 settings 验证）。
# load_dotenv 不覆盖已存在的环境变量，所以这里的值优先于 .env。
os.environ.setdefault("ENABLE_XHS_PUBLISH", "true")
os.environ["XHS_GRAY_MODE"] = ""
# 安全模式默认关闭自动发布；既有发布回归用例验证的是「显式允许发布」之后的行为。
os.environ.setdefault("JICHUANG_ALLOW_AUTO_PUBLISH", "true")


def pytest_configure(config: pytest.Config) -> None:
    # Playwright 1.62 的 sync 连接如果「建立后还没发生任何 sync 调用就关闭」，
    # Connection.run 里的 init 任务仍是 pending，事件循环关闭后 asyncio 会打印
    # "Task was destroyed but it is pending!" 与未取的 TargetClosedError。
    # tests/mock_publish/server.find_chromium() 正是这种只读属性的探针，所以这里
    # 给连接退出补上排空步骤，保证 pytest 输出里没有异步清理警告。
    from app.services.publisher import install_playwright_exit_drain

    install_playwright_exit_drain()


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    """测试结束前收敛所有发布工作进程（含其 Chromium），并显式报告失败。

    发布会话会派生独立的工作进程（并各自拉起 Chromium）。测试结束前必须回收，
    否则孤儿进程会长期占用浏览器与账号 Profile，并把后续回归测试拖慢。
    收尾失败不允许被 try/except pass 掩盖：打印到 stderr，并让 pytest 以非零
    状态退出，避免"清理失败但看起来全绿"。
    """
    problems: list[str] = []
    exited: dict[str, int] = {}
    try:
        from app import proc
        from app.services.publisher import (
            active_worker_pids,
            last_shutdown_report,
            shutdown_workers,
        )

        # shutdown_workers 内部已按「取消 → 有限等待 → 强制终止」执行，并摘掉
        # Popen 句柄。Windows 上句柄未释放前 PID 仍可被 OpenProcess 打开，
        # 所以先 gc 回收句柄，再用 proc.alive 校验进程号是否真的消失。
        exited = active_worker_pids()
        shutdown_workers()
        gc.collect()
        report = last_shutdown_report()
        if report.get("cancel_failed"):
            problems.append(f"取消指令写入失败：{report['cancel_failed']}")
        if report.get("kill_failed"):
            problems.append(f"强制终止失败：{report['kill_failed']}")
        # 进程退出是异步的：taskkill 返回后进程对象可能还要几十毫秒才消失，
        # 单次 OpenProcess 检查会造成假失败。这里给一个有界宽限（最多 10s），
        # 超过宽限仍存活才算真的未退出，不掩盖任何真实残留。
        def _wait_gone(pids: list[int], timeout: float = 10.0) -> list[int]:
            deadline = time.time() + max(0.0, timeout)
            while True:
                remaining = [pid for pid in pids if proc.alive(pid)]
                if not remaining or time.time() >= deadline:
                    return remaining
                time.sleep(0.2)

        registry_left = _wait_gone(list(active_worker_pids().values()))
        if registry_left:
            problems.append(f"登记表仍有存活工作进程：{registry_left}")
        # 用进程创建时间校验进程号是否真的消失，排除 PID 被复用的情况
        lingering = [
            {"session_id": session_id, "pid": pid}
            for session_id, pid in exited.items()
            if pid in _wait_gone([pid])
        ]
        if lingering:
            problems.append(f"工作进程未退出：{lingering}")
    except Exception as exc:  # noqa: BLE001 - 清理异常必须上报，不能吞掉
        problems.append(f"工作进程收尾异常：{type(exc).__name__}: {exc}")
    finally:
        shutil.rmtree(_TEST_DATA_DIR, ignore_errors=True)
    if problems:
        message = "发布会话资源清理失败：" + "；".join(problems)
        print(message, file=sys.stderr)
        if session.exitstatus == 0:
            session.exitstatus = int(pytest.ExitCode.TESTS_FAILED)


@pytest.fixture(scope="session", autouse=True)
def _initialise_database(test_data_dir) -> None:
    """在临时目录里建库，保证任何测试模块都有一致的表结构。"""
    from app.db import init_db

    init_db()


@pytest.fixture(scope="session")
def test_data_dir() -> str:
    return _TEST_DATA_DIR


@pytest.fixture
def client():
    """按需启动应用上下文；调度线程已在环境变量里关闭，不会因真实时钟触发任务。"""
    from fastapi.testclient import TestClient

    from app.main import app

    with TestClient(app) as instance:
        yield instance
