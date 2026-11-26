"""测试数据隔离与资源收尾。

必须在任何 app.* 导入之前设置 JICHUANG_DATA_DIR，因为 app.config 在导入时
就把 settings 固化成了不可变对象；等测试开始后再改环境变量不会生效。
"""
from __future__ import annotations

import gc
import os
import shutil
import sqlite3
import sys
import tempfile
import time

import pytest

# 并行跑（pytest-xdist）时每个 worker 必须有自己的数据目录：
# 「当前运营者账号」是数据目录里 workspace.json 的全局状态（owner_accounts.
# current_account_id），发布/复盘等表也有窗口内全局聚合断言；多个 worker 共享
# 同一个目录时，一个用例切换账号的瞬间会让另一个 worker 的 POST /api/jobs
# 以「该选题不属于当前运营者账号」404（R10 并行全量 2 红即此因）。
# xdist 在 worker 进程启动时即注入 PYTEST_XDIST_WORKER，早于 conftest 导入，
# 所以这里可以据此分目录；串行跑该变量为空，行为与之前完全一致。
_XDIST_WORKER = os.environ.get("PYTEST_XDIST_WORKER", "")
_TEST_DATA_DIR = tempfile.mkdtemp(
    prefix=f"jichuang-test-data-{_XDIST_WORKER}-" if _XDIST_WORKER else "jichuang-test-data-"
)
os.environ["JICHUANG_DATA_DIR"] = _TEST_DATA_DIR
# 凭证文件同样必须隔离：.env 里的 XHS_COOKIE_FILE 指向用户真实小红书 Cookie 文件，
# 只隔离 JICHUANG_DATA_DIR 不够——读取会读到真实凭证，save_cookie() 还会改写它。
# 这里把文件路径指到临时目录，并摘掉优先级更高的直连 Cookie 环境变量。
_TEST_COOKIE_FILE = os.path.join(_TEST_DATA_DIR, "xhs_cookies.txt")
os.environ["XHS_COOKIE_FILE"] = _TEST_COOKIE_FILE
os.environ["WEB_MODEL_COOKIE_FILE"] = os.path.join(
    _TEST_DATA_DIR, "web_model_cookies.txt"
)
os.environ.pop("XHS_COOKIES", None)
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


# 只清「聚合断言会读到」的叶子表；content_jobs 被 asset_sets/content_assets/content_versions/
# note_metrics/usage_events/web_model_runs 等 8 张表外键引用，删它会留下孤儿行，
# 反而让 tests/test_stage1.py::test_integrity_check_returns_ok 的 foreign_key_check 变红。
_PUBLISH_STATE_TABLES = (
    "publish_recovery_tasks",
    "publish_outcomes",
    "stability_snapshots",
    "behavior_budgets",
    "action_logs",
    "task_locks",
    "collection_failures",
    "publish_sessions",
)


@pytest.fixture(scope="module")
def clean_publish_state():
    """模块开始时清空一次「发布/行为」相关表，供依赖全库聚合断言的模块启用。

    发布复盘（`publishing.experiment_report`）、行为稳定性（`behavior.frequency_expansion_allowed`）
    与恢复任务扫描（`publishing.scan_due_recovery` / `recovery_list` 的 summary）都是**全库聚合**：
    正向顺序时前一个用例留下的行恰好被更早的断言"顺便"消耗掉，反向顺序就会累积成
    `assert 8 == 3`。与 `_isolate_content_calendar` 同源（共享临时库 + 全局断言），但**粒度取模块**：
    模块内部有用例依赖前一个用例留下的状态（退避计时、执行器 done 迁移），逐用例清空会打断它们，
    所以只在模块开始时清一次——刚好覆盖"跨模块反向污染"这一真实成因。
    """
    from app.db import connect

    def _clear() -> None:
        for attempt in range(3):
            try:
                with connect() as conn:
                    # 这些表之间有多条外键（session → outcome/recovery/asset…），
                    # 清库时按依赖序删不可靠，干脆在本连接内临时关闭外键检查：
                    # 只在测试临时库、只在清理阶段生效，连接关闭即恢复默认。
                    conn.execute("PRAGMA foreign_keys = OFF")
                    for table in _PUBLISH_STATE_TABLES:
                        conn.execute(f"DELETE FROM {table}")
                return
            except sqlite3.OperationalError as exc:  # 同 _isolate_content_calendar 的瞬时策略
                message = str(exc).lower()
                if attempt == 2 or not any(
                    token in message for token in ("readonly", "locked", "busy")
                ):
                    raise
                time.sleep(0.2 * (attempt + 1))

    _clear()
    yield
    _clear()


@pytest.fixture(autouse=True)
def _isolate_content_calendar():
    """每个用例前后清空日历表。

    日历用例会写死历史时间点（如 ``2026-11-19T16:30Z``），残留行一旦早于当前时间
    就会被 ``/api/calendar/due`` 判为逾期，污染后续用例的全局空断言。所有条目共享
    同一个临时库，单表 DELETE 的成本可以忽略。
    """
    from app.config import settings
    from app.db import connect

    def _clear() -> None:
        # Windows 上杀毒/索引服务偶尔会在建 WAL 的瞬间持有文件句柄，SQLite 报
        # "attempt to write a readonly database" 或 "database is locked"。这是
        # 瞬时状态（同一库后续写入正常），重试即可；与应用层
        # ``app.db.init_db`` 的 _TRANSIENT_DB_ERRORS 策略保持一致，重试仍失败则原样抛出。
        for attempt in range(3):
            try:
                with connect() as conn:
                    conn.execute("DELETE FROM content_calendar")
                return
            except sqlite3.OperationalError as exc:
                message = str(exc).lower()
                transient = any(
                    token in message for token in ("readonly", "locked", "busy")
                )
                if attempt == 2 or not transient:
                    raise
                print(
                    f"[conftest] 日历清理瞬时失败（第 {attempt + 1} 次）：{exc}；"
                    f"db={settings.app_db}；重试中",
                    file=sys.stderr,
                )
                time.sleep(0.2 * (attempt + 1))

    _clear()
    try:
        yield
    finally:
        _clear()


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
