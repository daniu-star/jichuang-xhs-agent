"""会话查询与人工动作：health/list/get/confirm/cancel + worker 状态同步 + 素材清单。"""

from __future__ import annotations

from pathlib import Path
from typing import Any
import importlib.util
import json
import uuid

from app.config import settings
from app.db import connect, json_load, row_dict, utc_now
from app.services import content_gate
from app.services.content_gate import ACTIVE_SESSION_STATUSES
from app.services.publisher_ops.config import LOGGER
from app.services.publisher_ops.io import _atomic_json, _session_dir
from app.services.publisher_ops.state import _ACTIVE_WORKERS

def _insert_active_session(
    *,
    session_id: str,
    content_job_id: int,
    image_paths: str,
    message: str,
    content_hash: str,
    version_id: str | None,
    experiment_id: str | None,
    asset_manifest_json: str,
    publish_form: str,
    is_sandbox: bool = False,
) -> bool:
    """原子插入进行中会话：BEGIN IMMEDIATE 先拿写锁，再执行 NOT EXISTS。

    不用「先 SELECT 查闸门、再 INSERT」两段式：两个并发 prepare 都能看到
    「没有活跃会话」，然后各自插入。WAL 模式下即使 INSERT...SELECT 自带读，
    也必须在 BEGIN IMMEDIATE 事务里做——另一个连接在旧快照上升级写锁会得到
    SQLITE_BUSY_SNAPSHOT，而不是普通锁等待。返回 False 表示已有活跃会话，
    未插入任何行。
    """
    now = utc_now()
    placeholders = ",".join("?" for _ in ACTIVE_SESSION_STATUSES)
    with connect() as conn:
        conn.execute("BEGIN IMMEDIATE")
        cursor = conn.execute(
            f"""
            INSERT INTO publish_sessions
            (id, content_job_id, status, image_paths, message, created_at, updated_at,
             content_hash, version_id, experiment_id, asset_manifest_json, publish_form,
             is_sandbox)
            SELECT ?, ?, 'starting', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
            WHERE NOT EXISTS (
                SELECT 1 FROM publish_sessions WHERE status IN ({placeholders})
            )
            """,
            (
                session_id,
                content_job_id,
                image_paths,
                message,
                now,
                now,
                content_hash,
                version_id,
                experiment_id,
                asset_manifest_json,
                publish_form,
                1 if is_sandbox else 0,
                *ACTIVE_SESSION_STATUSES,
            ),
        )
        inserted = cursor.rowcount == 1
        conn.commit()
    return inserted

def publisher_health() -> dict[str, Any]:
    cookie = settings.xhs_cookies
    cookie_names = {
        part.split("=", 1)[0].strip()
        for part in cookie.split(";")
        if "=" in part
    }
    return {
        "playwright_installed": importlib.util.find_spec("playwright") is not None,
        "cookie_configured": bool(cookie),
        "creator_cookie_ready": {
            "web_session",
            "access-token-creator.xiaohongshu.com",
        }.issubset(cookie_names),
        "publish_enabled": settings.enable_xhs_publish,
        "headless": settings.playwright_headless,
        "channel": settings.playwright_channel,
        "executable_override": bool(settings.playwright_executable),
        "sandbox": settings.sandbox_publish,
        "base_url": settings.publish_base_url,
        "safety": "自动填充后停在最终确认；发布指令一次性消费；结果未知时不重试",
    }

def list_assets(content_job_id: int) -> list[dict[str, Any]]:
    """发布使用的图片清单：只取用户选中的素材，并按封面/顺序返回。"""
    from app.services.asset_sets import package_assets

    try:
        return package_assets(content_job_id)
    except Exception:  # noqa: BLE001 - 旧数据库尚未迁移时回退文件目录
        LOGGER.exception(
            "发布素材清单读取失败，回退目录扫描 content_job_id=%s", content_job_id
        )
        asset_dir = settings.assets_dir / str(content_job_id)
        if not asset_dir.exists():
            return []
        return [
            {
                "name": path.name,
                "path": str(path.resolve()),
                "size": path.stat().st_size,
                "url": f"/api/jobs/{content_job_id}/assets/{path.name}",
            }
            for path in sorted(asset_dir.iterdir())
            if path.is_file()
        ]

def _worker_regresses_finished(worker_status: str, row_status: str) -> bool:
    """worker 的非终态状态不得把 DB 已终态会话拉回（时间戳异常时的兜底守卫）。"""
    if row_status not in content_gate.FINISHED_SESSION_STATUSES:
        return False
    return str(worker_status or "") not in content_gate.FINISHED_SESSION_STATUSES


def _worker_status_is_stale(worker_updated: str, row_updated: str) -> bool:
    """worker status.json 比 DB 行旧时视为过期，禁止读取路径回退人工终态。"""
    from datetime import datetime

    try:
        worker_dt = datetime.fromisoformat(str(worker_updated))
        row_dt = datetime.fromisoformat(str(row_updated))
    except (TypeError, ValueError):
        return False
    if (worker_dt.tzinfo is None) != (row_dt.tzinfo is None):
        return False
    return worker_dt <= row_dt

def _sync_worker_status(session_id: str) -> None:
    session_dir = _session_dir(session_id)
    status_path = session_dir / "status.json"
    # 5.5.1：工作进程写的动作日志增量入账（内部已脱敏）
    try:
        from app.services.behavior import import_action_file

        import_action_file(session_id, "publish", session_dir / "actions.jsonl")
    except Exception:  # noqa: BLE001 - 动作日志缺失不阻断状态同步
        LOGGER.exception("发布动作日志入账失败 session_id=%s", session_id)
    if not status_path.exists():
        return
    try:
        status = json.loads(status_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return
    with connect() as conn:
        current = conn.execute(
            "SELECT status, updated_at FROM publish_sessions WHERE id = ?", (session_id,)
        ).fetchone()
        if current and _worker_regresses_finished(
            status.get("status", ""), current["status"]
        ):
            return
        if current and _worker_status_is_stale(status.get("updated_at", ""), current["updated_at"]):
            # 人工 resolve 之后的 DB 行比 worker 的旧 status.json 新：读取路径不得回退
            # result_state/resolution_source（否则 GET 会话会把 confirmed 改回 unresolved）。
            return
        if current and current["status"] in content_gate.FINISHED_SESSION_STATUSES:
            # 工作进程可能比 DB 晚一步写结果四态：终态会话也要补账，但不改既有状态。
            conn.execute(
                """
                UPDATE publish_sessions
                   SET result_state = COALESCE(NULLIF(?, ''), result_state),
                       resolution_source = COALESCE(NULLIF(?, ''), resolution_source),
                       updated_at = ?
                 WHERE id = ?
                """,
                (
                    status.get("result_state", ""),
                    status.get("resolution_source", ""),
                    status.get("updated_at", utc_now()),
                    session_id,
                ),
            )
            return
        conn.execute(
            """
            UPDATE publish_sessions
            SET status = ?, message = ?, platform_url = ?, error_stage = ?,
                updated_at = ?,
                screenshot_path = COALESCE(NULLIF(?, ''), screenshot_path),
                failure_code = COALESCE(NULLIF(?, ''), failure_code),
                worker_version = COALESCE(NULLIF(?, ''), worker_version),
                creator_name = COALESCE(NULLIF(?, ''), creator_name),
                creator_avatar = COALESCE(NULLIF(?, ''), creator_avatar),
                publish_form = COALESCE(NULLIF(?, ''), publish_form),
                result_state = COALESCE(NULLIF(?, ''), result_state),
                resolution_source = COALESCE(NULLIF(?, ''), resolution_source)
            WHERE id = ?
            """,
            (
                status.get("status", "unknown"),
                status.get("message", ""),
                status.get("platform_url", ""),
                status.get("error_stage", ""),
                status.get("updated_at", utc_now()),
                status.get("screenshot_path", ""),
                status.get("failure_code", ""),
                status.get("worker_version", ""),
                status.get("creator_name", ""),
                status.get("creator_avatar", ""),
                status.get("publish_form", ""),
                status.get("result_state", ""),
                status.get("resolution_source", ""),
                session_id,
            ),
        )

def get_publish_session(session_id: str) -> dict[str, Any]:
    _sync_worker_status(session_id)
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM publish_sessions WHERE id = ?", (session_id,)
        ).fetchone()
    if not row:
        raise ValueError("发布会话不存在")
    item = row_dict(row)
    item["image_paths"] = [
        Path(path).name for path in json_load(item["image_paths"], [])
    ]
    item["can_confirm"] = item["status"] == "ready_for_confirmation"
    item["needs_review"] = item["status"] in {
        "result_unknown",
        *content_gate.PAUSED_SESSION_STATUSES,
    }
    item["terminal"] = item["status"] in content_gate.FINISHED_SESSION_STATUSES
    item["asset_manifest"] = json_load(item.get("asset_manifest_json"), [])
    return item

def list_publish_sessions(limit: int = 20, status: str = "") -> list[dict[str, Any]]:
    sql = "SELECT id FROM publish_sessions"
    params: list[Any] = []
    if status:
        sql += " WHERE status = ?"
        params.append(status)
    sql += " ORDER BY created_at DESC LIMIT ?"
    params.append(max(1, limit))
    with connect() as conn:
        ids = [row["id"] for row in conn.execute(sql, tuple(params)).fetchall()]
    return [get_publish_session(session_id) for session_id in ids]

def confirm_publish(session_id: str) -> dict[str, Any]:
    session = get_publish_session(session_id)
    if session["status"] != "ready_for_confirmation":
        raise ValueError("当前会话尚未到达可确认发布状态")
    command_path = _session_dir(session_id) / "command.json"
    if command_path.exists():
        raise ValueError("发布指令已经提交，不能重复确认")
    _atomic_json(
        command_path,
        {"action": "publish", "issued_at": utc_now(), "nonce": uuid.uuid4().hex},
    )
    with connect() as conn:
        conn.execute(
            """
            UPDATE publish_sessions SET status = 'publishing',
            message = '已确认，正在提交发布', updated_at = ? WHERE id = ?
            """,
            (utc_now(), session_id),
        )
    return get_publish_session(session_id)

def cancel_publish(session_id: str) -> dict[str, Any]:
    session = get_publish_session(session_id)
    if session["terminal"]:
        return session
    command_path = _session_dir(session_id) / "command.json"
    if not command_path.exists():
        process = _ACTIVE_WORKERS.get(session_id)
        worker_alive = process is not None and process.poll() is None
        # 演练会话填完表就退出 worker，没有进程消费 command.json；直接落库取消
        if session.get("mode") == "dry_run" and not worker_alive:
            with connect() as conn:
                conn.execute(
                    """
                    UPDATE publish_sessions SET status = 'cancelled',
                    message = '演练已结束', updated_at = ? WHERE id = ?
                    """,
                    (utc_now(), session_id),
                )
            return get_publish_session(session_id)
        _atomic_json(
            command_path,
            {"action": "cancel", "issued_at": utc_now(), "nonce": uuid.uuid4().hex},
        )
    return get_publish_session(session_id)
