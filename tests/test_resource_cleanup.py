"""V2-0-05 验收：Playwright 异步资源确定性清理。

覆盖四类路径：
1. 正常发布（ready_for_confirmation → published）；
2. 会话失败（构造上传失败 → paused_structure）；
3. 人工取消（cancel 指令 → cancelled）；
4. 收尾幂等（重复调用 shutdown_workers）。

每个端到端用例都验证：worker 进程号消失、浏览器关闭动作全部成功、status.json
的 cleanup 字段为 ok。另有单元用例验证「关闭失败必须可查询」，以及
find_chromium() 这类只读探针不再留下 pending 的 Playwright 任务。
"""
from __future__ import annotations

import gc
import json
import logging
import sys
import time
import uuid
from pathlib import Path

import pytest

from app import proc, publish_worker
from app.config import settings
from app.db import connect, utc_now
from app.services import agent, content_gate, publishing, publisher
from sandbox import sandbox_publish, wait_status

sys.path.insert(0, str(Path(__file__).resolve().parent))

TERMINAL = set(content_gate.FINISHED_SESSION_STATUSES)


def _png_bytes(side: int = 96) -> bytes:
    """造一张真实尺寸的 PNG（96×96，更接近真实素材，也便于按像素做内容校验）。"""
    from io import BytesIO

    from PIL import Image

    buffer = BytesIO()
    Image.new("RGB", (side, side), (238, 238, 238)).save(buffer, format="PNG")
    return buffer.getvalue()


PNG = _png_bytes()

CLOSE_ACTIONS = {"close_page", "close_context", "close_browser", "close_playwright"}


class _ListHandler(logging.Handler):
    """把 asyncio 的异常处理日志收进列表，用于断言没有 pending task 警告。"""

    def __init__(self) -> None:
        super().__init__()
        self.messages: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.messages.append(record.getMessage())


def _make_job(title: str, body: str, *, mode: str = "text_image") -> dict:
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
        job["id"],
        {
            "selected_title": title,
            "body": body,
            "status": "approved",
            "publish_mode": mode,
        },
    )


def _add_asset(job_id: int, name: str = "cover.png") -> Path:
    directory = settings.assets_dir / str(job_id)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / name
    path.write_bytes(PNG)
    return path


def _read_jsonl(session_id: str, filename: str) -> list[dict]:
    path = settings.publish_sessions_dir / session_id / filename
    if not path.exists():
        return []
    items = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            items.append(json.loads(line))
        except json.JSONDecodeError:
            # 追加写日志在极端并发窗口可能被读到半行；跳过坏行而不是伪造记录。
            continue
    return items


def _actions(session_id: str) -> list[dict]:
    """业务动作流（会被 behavior 导入数据库，final_stage 取它的最后一条）。"""
    return _read_jsonl(session_id, "actions.jsonl")


def _cleanup_actions(session_id: str) -> list[dict]:
    """收尾动作流：单独文件，避免把 summary.final_stage 变成 cleanup。"""
    return _read_jsonl(session_id, "cleanup.jsonl")


def _status(session_id: str) -> dict:
    path = settings.publish_sessions_dir / session_id / "status.json"
    return json.loads(path.read_text(encoding="utf-8"))


def _cleanup_diagnostics(session_id: str) -> str:
    """超时失败时附带的可定位信息：登记表、动作尾巴、status、worker stderr。

    浏览器关闭在慢机器上可能要 30s 以上（Chromium 进程退出慢时由 Playwright
    自己的 30s 超时兜底），所以超时消息必须能区分「还在正常收尾」和「真的卡住」。
    """
    parts = [
        f"active_workers={publisher.active_worker_pids()}",
        f"exit_code={publisher.worker_exit_code(session_id)}",
    ]
    try:
        parts.append("actions=" + json.dumps(_actions(session_id)[-4:], ensure_ascii=False))
    except Exception as exc:  # noqa: BLE001 - 诊断信息缺失不能掩盖原始断言失败
        parts.append(f"actions 读取失败：{type(exc).__name__}: {exc}")
    try:
        parts.append(
            "cleanup=" + json.dumps(_cleanup_actions(session_id)[-8:], ensure_ascii=False)
        )
    except Exception as exc:  # noqa: BLE001
        parts.append(f"cleanup 读取失败：{type(exc).__name__}: {exc}")
    try:
        parts.append("status=" + json.dumps(_status(session_id), ensure_ascii=False))
    except Exception as exc:  # noqa: BLE001
        parts.append(f"status 读取失败：{type(exc).__name__}: {exc}")
    log_path = settings.data_dir / "logs" / f"publish-{session_id}.err.log"
    if log_path.exists():
        text = log_path.read_text(encoding="utf-8", errors="replace")
        parts.append("worker stderr=\n" + text[-3000:])
    return "\n".join(parts)


def _wait_worker_exit(session_id: str, timeout: float = 120.0) -> int:
    """等待 worker 进程结束，返回退出码；超时即失败。

    这台机器上持久化 Profile 的浏览器收尾最慢观测到 30s 以上（Chromium 退出慢时
    由 Playwright 内部 30s 超时强制结束），所以给足预算；真正卡死仍会被超时暴露。
    """
    deadline = time.time() + timeout
    while time.time() < deadline:
        code = publisher.worker_exit_code(session_id)
        if code is not None:
            return code
        time.sleep(0.2)
    raise AssertionError(
        f"worker 会话 {session_id} 在 {timeout}s 内没有退出\n{_cleanup_diagnostics(session_id)}"
    )


def _assert_pid_released(session_id: str, pid: int, token: str) -> None:
    """确认进程号真的消失。

    Windows 上父进程只要还持有 Popen 句柄，可执行文件退出后 PID 仍能被
    OpenProcess 打开；必须先让 shutdown_workers() 摘掉句柄再判断，
    否则会把「已退出但句柄未释放」误判成残留进程。
    """
    publisher.shutdown_workers()
    gc.collect()
    deadline = time.time() + 5.0
    while time.time() < deadline and proc.alive(pid, token):
        gc.collect()
        time.sleep(0.1)
    assert not proc.alive(pid, token), f"worker pid {pid} 仍然存活"


def _assert_clean_close(session_id: str, expected_status: str) -> None:
    """断言一次会话收尾干净：关闭动作齐全且成功，status.cleanup.ok 为真。

    同时守住契约：收尾动作只进 cleanup.jsonl，不能污染 actions.jsonl，
    否则 behavior 的任务 summary.final_stage 会从业务阶段变成 cleanup。
    """
    cleanup_actions = {
        item["action"]: item for item in _cleanup_actions(session_id)
    }
    assert CLOSE_ACTIONS | {"cleanup_start", "cleanup_done"} <= set(cleanup_actions), cleanup_actions
    failed = {name: item for name, item in cleanup_actions.items() if not item["ok"]}
    assert not failed, f"关闭动作失败：{failed}"
    business_stages = {item["stage"] for item in _actions(session_id)}
    assert "cleanup" not in business_stages, f"业务动作流被收尾阶段污染：{business_stages}"
    status = _status(session_id)
    assert status["status"] == expected_status
    cleanup = status["cleanup"]
    assert cleanup["ok"] is True
    assert cleanup["failures"] == []
    if cleanup.get("stalled"):
        # 关闭超时兜底路径：必须留下强杀证据与 forced 标记，否则无法审计
        stall_trail = set(cleanup_actions) & {"cleanup_stall_start", "cleanup_stall_reap"}
        assert stall_trail, f"stalled 但没有任何兜底审计记录：{cleanup_actions}"
        forced = [
            name for name, item in cleanup_actions.items() if item["detail"].get("forced")
        ]
        assert forced, f"stalled 但没有任何 forced 关闭记录：{cleanup_actions}"


@pytest.fixture(scope="module")
def sandbox():
    with sandbox_publish("resource_cleanup_mock_log.jsonl") as server:
        yield server


# --- 正常发布路径 ---------------------------------------------------------


def test_successful_publish_releases_worker_and_browser(sandbox):
    tag = uuid.uuid4().hex[:8]
    job = _make_job(
        f"清理正常路径{tag}",
        f"用于验证发布成功后浏览器与工作进程都被回收的正文（{tag}）。",
    )
    session = publishing.prepare(job["id"])
    session_id = session["id"]
    pid = publisher.active_worker_pids().get(session_id)
    assert pid, "工作进程没有登记到 _ACTIVE_WORKERS"
    token = proc.start_token(pid)
    try:
        state = wait_status(session_id, {"ready_for_confirmation"} | TERMINAL)
        assert state["status"] == "ready_for_confirmation", state["message"]
        (settings.publish_sessions_dir / session_id / "command.json").write_text(
            json.dumps({"action": "publish", "nonce": tag}), encoding="utf-8"
        )
        final = wait_status(session_id, TERMINAL)
        assert final["status"] == "published", final["message"]

        # 浏览器与工作进程在发布后自行退出，进程号必须消失
        assert _wait_worker_exit(session_id) == 0
        _assert_clean_close(session_id, "published")
        _assert_pid_released(session_id, pid, token)
    finally:
        publisher.shutdown_workers()


# --- 失败路径：上传失败后同样关闭浏览器 -----------------------------------


def test_failed_upload_session_releases_worker_and_browser(sandbox, monkeypatch):
    tag = uuid.uuid4().hex[:8]
    job = _make_job(
        f"清理上传失败{tag}",
        f"用于验证上传失败转人工后浏览器仍被回收的正文（{tag}）。",
        mode="image_text",
    )
    _add_asset(job["id"])

    # 闸门用真实素材通过检查，但把交给 worker 的素材路径改成不存在的文件，
    # 稳定复现「上传失败 → paused_structure」，而不是依赖删除文件的竞态。
    original_list_assets = publisher.list_assets

    def _missing_assets(content_job_id: int) -> list[dict]:
        items = original_list_assets(content_job_id)
        assert items, "图片形态需要有真实素材才能通过闸门"
        return [
            {
                **items[0],
                "path": str(Path(items[0]["path"]).parent / "missing-asset.png"),
            }
        ]

    monkeypatch.setattr(publisher, "list_assets", _missing_assets)
    session = publishing.prepare(job["id"])
    session_id = session["id"]
    pid = publisher.active_worker_pids().get(session_id)
    assert pid, "工作进程没有登记到 _ACTIVE_WORKERS"
    token = proc.start_token(pid)
    try:
        final = wait_status(session_id, TERMINAL)
        assert final["status"] == "paused_structure", final["message"]
        upload = [item for item in _actions(session_id) if item["action"] == "upload_images"]
        assert upload and upload[0]["ok"] is False

        assert _wait_worker_exit(session_id) == 0
        _assert_clean_close(session_id, "paused_structure")
        _assert_pid_released(session_id, pid, token)
    finally:
        publisher.shutdown_workers()


# --- 取消路径 -------------------------------------------------------------


def test_cancelled_session_releases_worker_and_browser(sandbox):
    tag = uuid.uuid4().hex[:8]
    job = _make_job(
        f"清理取消路径{tag}",
        f"用于验证人工取消后浏览器与工作进程都被回收的正文（{tag}）。",
    )
    session = publishing.prepare(job["id"])
    session_id = session["id"]
    pid = publisher.active_worker_pids().get(session_id)
    assert pid, "工作进程没有登记到 _ACTIVE_WORKERS"
    token = proc.start_token(pid)
    try:
        state = wait_status(session_id, {"ready_for_confirmation"} | TERMINAL)
        assert state["status"] == "ready_for_confirmation", state["message"]
        publishing.cancel(session_id)
        final = wait_status(session_id, TERMINAL)
        assert final["status"] == "cancelled", final["message"]

        assert _wait_worker_exit(session_id) == 0
        _assert_clean_close(session_id, "cancelled")
        _assert_pid_released(session_id, pid, token)
    finally:
        publisher.shutdown_workers()


# --- 收尾幂等 -------------------------------------------------------------


def test_shutdown_workers_is_idempotent(sandbox):
    publisher.shutdown_workers()
    assert publisher.active_worker_pids() == {}
    again = publisher.shutdown_workers()
    report = publisher.last_shutdown_report()
    assert again == 0
    assert report["stopped"] == 0
    assert report["sessions"] == []
    assert report["cancel_sent"] == []
    assert report["kill_failed"] == []
    assert publisher.active_worker_pids() == {}


# --- 关闭失败必须可查询 ---------------------------------------------------


class _FailingCloser:
    def __init__(self, name: str) -> None:
        self.name = name

    def close(self) -> None:
        raise RuntimeError(f"{self.name} close failed")


class _FailingPlaywright:
    def stop(self) -> None:
        raise RuntimeError("playwright stop failed")


def test_close_failures_are_recorded_in_status_and_actions():
    session_id = f"cleanup-unit-{uuid.uuid4().hex[:8]}"
    session_dir = settings.publish_sessions_dir / session_id
    session_dir.mkdir(parents=True, exist_ok=True)
    (session_dir / "status.json").write_text(
        json.dumps(
            {
                "status": "failed",
                "message": "上传失败",
                "platform_url": "",
                "error_stage": "upload_images",
                "updated_at": utc_now(),
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    failures = publish_worker.close_browser_resources(
        _FailingCloser("page"),
        _FailingCloser("context"),
        _FailingCloser("browser"),
        session_dir=session_dir,
        task_id=session_id,
        stage="upload_images",
    )
    assert [item["resource"] for item in failures] == ["page", "context", "browser"]
    failures.extend(
        publish_worker.close_playwright_connection(
            _FailingPlaywright(),
            session_dir=session_dir,
            task_id=session_id,
            stage="upload_images",
        )
    )
    assert failures[-1]["resource"] == "playwright"

    publish_worker.record_cleanup(session_dir, session_id, failures)

    close_actions = [
        item for item in _cleanup_actions(session_id) if item["action"] in CLOSE_ACTIONS
    ]
    assert {item["action"] for item in close_actions} == CLOSE_ACTIONS
    assert all(item["ok"] is False for item in close_actions)
    assert all(item["detail"].get("error") for item in close_actions)

    status = _status(session_id)
    # 清理失败不能改写业务状态，但必须能在 status.json 里查到
    assert status["status"] == "failed"
    assert status["error_stage"] == "upload_images"
    assert status["cleanup"]["ok"] is False
    assert status["cleanup"]["stalled"] is False
    assert len(status["cleanup"]["failures"]) == 4
    assert _cleanup_actions(session_id)[-1]["action"] == "cleanup_done"
    assert _cleanup_actions(session_id)[-1]["ok"] is False
    # 收尾动作不得进入业务动作流（final_stage 契约）
    assert _actions(session_id) == []


# --- Playwright 探针不再留下 pending 任务 ---------------------------------


def test_playwright_probe_leaves_no_pending_task():
    assert publisher.install_playwright_exit_drain() is True
    handler = _ListHandler()
    logger = logging.getLogger("asyncio")
    logger.addHandler(handler)
    try:
        from mock_publish.server import find_chromium

        find_chromium()  # 只读 executable_path 的探针，历史上会留下 pending init 任务
        gc.collect()
    finally:
        logger.removeHandler(handler)
    noise = [
        message
        for message in handler.messages
        if "Task was destroyed" in message or "TargetClosedError" in message
    ]
    assert noise == [], noise
