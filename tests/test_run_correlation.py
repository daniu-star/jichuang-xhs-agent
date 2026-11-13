"""V2-5-02 验收测试：统一 correlation ID / run ID 与运行历史。

覆盖任务书 7.V2-5-02 的验收项：
- HTTP 入口接收、生成、拒绝非法 ``X-Correlation-ID`` 并回写响应头；
- 同一请求内 ``run_context.current()`` 可见该链路 ID，请求结束即重置；
- 业务动作日志落库带 ``run_id`` + ``correlation_id``（走真实 HTTP 调用路径）；
- 调度任务失败同时能在 ``scheduled_jobs``、``/api/ops/schedule/history`` 与日志里查到；
- 日报失败项能反查到 collection run / publish session / 调度行；
- 日志文件脱敏 Cookie/令牌，并按大小轮转、保留上限。

所有用例使用 conftest 提供的临时 ``JICHUANG_DATA_DIR``，不会写入真实 ``data/jichuang.db``。
"""
from __future__ import annotations

import asyncio
import contextvars
import logging
import uuid
from datetime import datetime, timezone

import pytest

from app import logging_setup
from app.db import connect, json_dump, utc_now
from app.services import behavior, ops, run_context, scheduler

# --- 记录构造工具 -------------------------------------------------------


def _content_job() -> int:
    """建一个最小可用的内容任务，供发布会话外键使用。"""
    stamp = utc_now()
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO topic_cards
            (title, audience, user_problem, angle, content_function, score, created_at)
            VALUES ('链路测试选题', '测试人群', '测试问题', '测试角度', '教程', 80.0, ?)
            """,
            (stamp,),
        )
        topic_id = int(cursor.lastrowid)
        cursor = conn.execute(
            """
            INSERT INTO content_jobs (topic_card_id, status, created_at, updated_at)
            VALUES (?, 'approved', ?, ?)
            """,
            (topic_id, stamp, stamp),
        )
        return int(cursor.lastrowid)


def _unknown_publish_session() -> str:
    """插入一个 result_unknown 会话，供真实 HTTP 人工核对路径使用。"""
    job_id = _content_job()
    session_id = uuid.uuid4().hex
    stamp = utc_now()
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO publish_sessions
            (id, content_job_id, status, image_paths, message, platform_url,
             created_at, updated_at)
            VALUES (?, ?, 'result_unknown', '[]', '', '', ?, ?)
            """,
            (session_id, job_id, stamp, stamp),
        )
    return session_id


def _failed_collection_run(correlation_id: str) -> str:
    run_id = uuid.uuid4().hex
    stamp = utc_now()
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO collection_runs
            (id, idempotency_key, task_type, target_kind, target_value, status,
             config_json, requested_limit, collected_count, new_count,
             updated_count, current_stage, started_at, updated_at, correlation_id)
            VALUES (?, ?, 'trend', 'keyword', '链路测试', 'failed_retryable',
                    '{}', 10, 0, 0, 0, 'fetch_list', ?, ?, ?)
            """,
            (
                run_id,
                f"link-test-{run_id}",
                stamp,
                stamp,
                correlation_id,
            ),
        )
        conn.execute(
            """
            INSERT INTO collection_failures
            (run_id, stage, error_type, retryable, next_action, message, occurred_at)
            VALUES (?, 'fetch_list', 'network_transient', 1, '有限重试', '采集接口超时', ?)
            """,
            (run_id, stamp),
        )
    return run_id


def _failed_scheduled_row() -> str:
    run_id = uuid.uuid4().hex
    stamp = utc_now()
    day = stamp[:10]
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO scheduled_jobs
            (job_key, scheduled_for, status, claimed_by, attempt, run_id,
             started_at, finished_at, error, result_json, created_at, updated_at)
            VALUES ('daily_report', ?, 'failed', 'pytest-worker', 1, ?,
                    ?, ?, 'RuntimeError: 模拟调度失败', ?, ?, ?)
            """,
            (
                day,
                run_id,
                stamp,
                stamp,
                json_dump(
                    {
                        "error_type": "unknown",
                        "next_action": "停止自动重试并人工排查",
                    }
                ),
                stamp,
                stamp,
            ),
        )
    return run_id


def _read_log_text(path) -> str:
    """读取当前日志与所有备份，避免轮转把断言用的内容挪进 .1。"""
    parts = []
    for item in sorted(path.parent.glob(path.name + "*")):
        parts.append(item.read_text(encoding="utf-8"))
    return "\n".join(parts)


def _log_in_context(correlation_id: str, run_id: str, *messages: str) -> None:
    """在独立上下文副本里绑定链路 ID 后写日志，不污染测试线程自己的上下文。"""

    def _emit() -> None:
        run_context.bind(correlation_id=correlation_id, run_id=run_id)
        for message in messages:
            logging.getLogger("app.test.redaction").warning(message)

    contextvars.copy_context().run(_emit)


# --- HTTP 入口：接收 / 生成 / 拒绝非法 ID --------------------------------


def test_http_echoes_valid_correlation_id_in_response_header(client):
    correlation_id = uuid.uuid4().hex
    response = client.get("/api/health", headers={"X-Correlation-ID": correlation_id})
    assert response.status_code == 200
    assert response.headers["X-Correlation-ID"] == correlation_id


def test_http_generates_correlation_id_when_header_missing(client):
    first = client.get("/api/health")
    second = client.get("/api/health")
    first_id = first.headers["X-Correlation-ID"]
    second_id = second.headers["X-Correlation-ID"]
    assert run_context.is_valid_id(first_id)
    assert len(first_id) == 32
    assert first_id != second_id, "每个请求必须是独立链路，不能复用上一个请求的 ID"


@pytest.mark.parametrize(
    "invalid",
    [
        "abc",  # 太短
        "x" * 80,  # 超过 64 位上限
        "../../etc/passwd",  # 含路径/非十六进制字符
        "zzzzzzzz",  # 长度够但不是十六进制
    ],
)
def test_http_replaces_invalid_correlation_id(client, invalid):
    response = client.get("/api/health", headers={"X-Correlation-ID": invalid})
    served = response.headers["X-Correlation-ID"]
    assert served != invalid
    assert run_context.is_valid_id(served)
    assert len(served) == 32


def test_request_context_visible_inside_request_and_reset_afterwards(client):
    correlation_id = uuid.uuid4().hex
    first = client.get("/api/ops/daily", headers={"X-Correlation-ID": correlation_id})
    assert first.status_code == 200
    body = first.json()
    # 日报摘要里的链路 ID 来自请求上下文（同一请求内 current() 可读）
    assert body["correlation_id"] == correlation_id
    assert first.headers["X-Correlation-ID"] == correlation_id

    second = client.get("/api/ops/daily")
    assert second.json()["correlation_id"] != correlation_id
    # 请求结束后 contextvar 已重置，不会把上一请求的链路带到下一个请求
    assert run_context.current().correlation_id == ""
    assert run_context.current().run_id == ""


def test_middleware_binds_context_only_for_request_lifetime():
    """直接驱动 ASGI 中间件：请求内可见、请求后重置、响应头回写。"""
    correlation_id = uuid.uuid4().hex
    seen: dict[str, str] = {}
    sent: list[dict] = []

    async def inner_app(scope, receive, send):  # noqa: ANN001 - ASGI 协议签名
        seen["context"] = run_context.current().correlation_id
        seen["scope_state"] = str((scope.get("state") or {}).get("correlation_id") or "")
        await send({"type": "http.response.start", "status": 200, "headers": []})
        await send({"type": "http.response.body", "body": b"ok"})

    async def send(message):  # noqa: ANN001 - ASGI 协议签名
        sent.append(message)

    scope = {
        "type": "http",
        "headers": [(b"x-correlation-id", correlation_id.encode("latin-1"))],
    }
    asyncio.run(run_context.CorrelationMiddleware(inner_app)(scope, None, send))

    assert seen["context"] == correlation_id
    assert seen["scope_state"] == correlation_id
    assert run_context.current().correlation_id == ""
    header_pairs = dict(sent[0]["headers"])
    assert header_pairs[b"x-correlation-id"].decode("latin-1") == correlation_id


# --- 业务动作日志：run_id + correlation_id ------------------------------


def test_http_action_log_writes_run_id_and_correlation_id(client):
    session_id = _unknown_publish_session()
    correlation_id = uuid.uuid4().hex
    response = client.post(
        f"/api/publish/sessions/{session_id}/resolve",
        json={"resolution": "not_published", "resolved_by": "pytest", "note": "链路测试"},
        headers={"X-Correlation-ID": correlation_id},
    )
    assert response.status_code == 200, response.text
    assert response.headers["X-Correlation-ID"] == correlation_id

    with connect() as conn:
        actions = conn.execute(
            "SELECT task_id, run_id, correlation_id, action FROM action_logs"
            " WHERE task_id = ? ORDER BY id",
            (session_id,),
        ).fetchall()
        session = conn.execute(
            "SELECT status, run_id FROM publish_sessions WHERE id = ?", (session_id,)
        ).fetchone()
    assert actions, "人工核对必须写动作日志，不能只更新状态"
    assert all(row["run_id"] == session_id for row in actions)
    assert all(row["correlation_id"] == correlation_id for row in actions)
    assert [row["action"] for row in actions] == ["resolve_unknown"]
    assert session["run_id"] == session_id
    assert session["status"] == "failed"

    # 也能按 run_id 反查（发布会话 = 一次发布 run）
    listed = behavior.list_actions(run_id=session_id)
    assert [item["correlation_id"] for item in listed] == [correlation_id]


def test_action_log_defaults_run_id_to_task_id_without_context():
    task_id = f"default-run-{uuid.uuid4().hex[:8]}"
    record = behavior.log_action(task_id, "collect", "fetch_list", "fetch", ok=False)
    assert record["run_id"] == task_id
    assert record["correlation_id"] == ""
    stored = behavior.list_actions(task_id=task_id)[-1]
    assert stored["run_id"] == task_id


# --- 调度失败：数据库 + 接口 + 日志 -------------------------------------


def test_scheduled_job_failure_is_recorded_in_db_history_and_log(
    client, tmp_path, monkeypatch
):
    moment = datetime(2031, 5, 1, 10, 0, tzinfo=timezone.utc)

    def boom() -> dict:
        raise RuntimeError("模拟调度任务失败")

    monkeypatch.setitem(scheduler.RUNNERS, "daily_report", boom)
    log_path = logging_setup.install_file_logging(
        tmp_path, filename="schedule.log", max_bytes=1024 * 1024, backup_count=2
    )
    try:
        record = ops.run_scheduled_job(
            "daily_report", worker_id="pytest-worker", now=moment
        )
        logging_setup.current_handler().flush()
        log_text = _read_log_text(log_path)
    finally:
        logging_setup.reset_file_logging()

    run_id = record["run_id"]
    correlation_id = record["correlation_id"]
    assert record["status"] == "error"
    assert run_id and run_context.is_valid_id(correlation_id)

    with connect() as conn:
        row = conn.execute(
            "SELECT status, run_id, error FROM scheduled_jobs WHERE run_id = ?",
            (run_id,),
        ).fetchone()
    assert row is not None
    assert row["status"] == scheduler.STATUS_FAILED
    assert "模拟调度任务失败" in row["error"]

    history = client.get(
        "/api/ops/schedule/history",
        params={"job_key": "daily_report", "limit": 50},
    ).json()["items"]
    matched = [item for item in history if item["run_id"] == run_id]
    assert matched, "调度失败必须能从 /api/ops/schedule/history 查到"
    assert matched[0]["status"] == scheduler.STATUS_FAILED
    assert matched[0]["error"]

    assert "调度任务失败" in log_text, "调度失败必须写日志，不能只落库"
    assert f"run_id={run_id}" in log_text
    assert f"correlation_id={correlation_id}" in log_text


def test_daily_report_failure_items_point_back_to_run(client):
    correlation_id = uuid.uuid4().hex
    run_id = _failed_collection_run(correlation_id)
    schedule_run_id = _failed_scheduled_row()
    report = ops.daily_report()

    collection_items = [
        item for item in report["failures"] if item["kind"] == "collection_run"
    ]
    matched = [item for item in collection_items if item["run_id"] == run_id]
    assert matched, "日报必须列出失败的采集任务，并带 run_id"
    assert matched[0]["correlation_id"] == correlation_id
    assert matched[0]["status"] == "failed_retryable"
    assert matched[0]["error_type"] == "network_transient"

    schedule_items = [
        item for item in report["failures"] if item["kind"] == "scheduled_job"
    ]
    assert any(item["run_id"] == schedule_run_id for item in schedule_items)
    assert report["status"] != "ok"


# --- 日志脱敏 -----------------------------------------------------------


def test_log_file_redacts_cookie_and_token_values(tmp_path):
    log_path = logging_setup.install_file_logging(
        tmp_path, filename="redact.log", max_bytes=1024 * 1024, backup_count=2
    )
    correlation_id = uuid.uuid4().hex
    run_id = uuid.uuid4().hex
    try:
        _log_in_context(
            correlation_id,
            run_id,
            "cookie: web_session=abc123; a1=xyz",
            "Authorization: Bearer SECRET_TOKEN_123456789",
        )
        logging_setup.current_handler().flush()
        text = log_path.read_text(encoding="utf-8")
    finally:
        logging_setup.reset_file_logging()

    assert "abc123" not in text, "Cookie 值不得落盘"
    assert "xyz" not in text, "a1 会话值不得落盘"
    assert "SECRET_TOKEN_123456789" not in text, "Bearer 令牌不得落盘"
    # 链路字段必须保留，脱敏不能把排查线索一起打掉
    assert f"correlation_id={correlation_id}" in text
    assert f"run_id={run_id}" in text
    # 日志上下文不能泄漏到调用方线程
    assert run_context.current().correlation_id == ""


# --- 日志轮转与保留上限 -------------------------------------------------


def test_log_rotation_produces_backup_and_keeps_bounded_files(tmp_path):
    log_path = logging_setup.install_file_logging(
        tmp_path,
        filename="rotate.log",
        max_bytes=512,
        backup_count=2,
        force=True,
    )
    try:
        handler = logging_setup.current_handler()
        assert handler is not None
        assert handler.maxBytes == 512
        assert handler.backupCount == 2
        logger = logging.getLogger("app.test.rotation")
        for index in range(40):
            logger.warning("rotation-%03d %s", index, "x" * 80)
        handler.flush()
        files = sorted(item.name for item in tmp_path.glob("rotate.log*"))
    finally:
        logging_setup.reset_file_logging()

    assert "rotate.log.1" in files, "超过 maxBytes 必须产生 .1 备份"
    assert len(files) <= 3, f"当前文件 + 2 个备份是上限，实际：{files}"
    assert "rotate.log.3" not in files
    assert log_path.exists()
