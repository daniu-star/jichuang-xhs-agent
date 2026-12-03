"""发布准备：校验 → 建会话 → 起 worker。"""

from __future__ import annotations

from typing import Any
import os
import shutil
import subprocess
import sys
import uuid

from app import proc
from app.config import settings
from app.db import json_dump
from app.services.agent import get_job
from app.services.publisher_ops.io import _atomic_json, _session_dir
from app.services.publisher_ops.recovery import fail_session, recover_stale_sessions
from app.services.publisher_ops.state import _ACTIVE_WORKERS
from app.services.publisher_ops.store import _insert_active_session, get_publish_session, list_assets, publisher_health
from app.services.publisher_ops.workers import _worker_env

def prepare_publish(
    content_job_id: int,
    *,
    account_id: str = "",
    mode: str = "live",
    publish_form: str = "image_text",
    allow_unbound: bool = False,
    account_key: str = "",
) -> dict[str, Any]:
    from app.services.content_gate import evaluate, record_gate_result

    # R3：服务崩溃/重启或上次 prepare 失败会留下 ACTIVE 行；先自愈再查闸门，
    # 否则本次发布会一直 409，而用户不一定愿意重启服务。
    recover_stale_sessions(reason="prepare")

    health = publisher_health()
    if not health["playwright_installed"]:
        raise RuntimeError("Playwright 尚未安装")
    if mode == "live" and not health["publish_enabled"]:
        raise RuntimeError("发布功能尚未在本机配置中启用")
    if (
        not health["sandbox"]
        and not health["creator_cookie_ready"]
        and not allow_unbound
    ):
        raise RuntimeError("小红书 Creator Cookie 不完整或已失效")

    gate = evaluate(
        content_job_id,
        account_id=account_id,
        preview=(mode == "dry_run" or (mode == "live" and allow_unbound)),
        publish_form=publish_form,
        allow_unbound=allow_unbound,
    )
    record_gate_result(gate)
    if not gate["can_publish"]:
        reasons = "；".join(item["detail"] for item in gate["blocking"])
        raise ValueError(f"发布前检查未通过：{reasons}")

    job = get_job(content_job_id)
    assets = list_assets(content_job_id)
    session_id = uuid.uuid4().hex
    session_dir = _session_dir(session_id)
    session_dir.mkdir(parents=True, exist_ok=False)
    payload = {
        "session_id": session_id,
        "task_id": session_id,
        "content_job_id": content_job_id,
        "account_id": account_id,
        # 5.5.8：按账号隔离浏览器 Profile
        "profile_dir": str(settings.account_browser_profile(account_id)),
        "title": job["selected_title"].strip(),
        "body": job["body"].strip(),
        # 上传给平台的只放图片素材：视频发布当前未实现，闸门会直接拦下
        "images": [
            item["path"]
            for item in assets
            if str(item["path"]).lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
        ],
        # text_image=平台文字配图（默认）；image_text=上传上表的 images 自有素材
        "publish_mode": gate.get("publish_mode") or "text_image",
        # image_text=图片+标题正文；image_only=纯图，worker 跳过标题正文
        "publish_form": publish_form,
        "tags": list(job.get("tags") or []),
        # dry_run 只填表截图；live 才等待人工确认后提交，必须提前交给 worker
        "mode": mode,
        "allow_unbound": bool(allow_unbound),
        "account_key": str(account_key or ""),
        "content_hash": gate["content_hash"],
        "sandbox": health["sandbox"],
        # 服务进程退出后 worker 自行取消，避免 Chromium 与 Profile 被长期占用。
        # token 用于区分 PID 复用后的无关进程，不能只比较 PID。
        "parent_pid": os.getpid(),
        "parent_token": proc.start_token(os.getpid()),
    }
    _atomic_json(session_dir / "payload.json", payload)
    experiment = gate.get("experiment") or {}
    inserted = _insert_active_session(
        session_id=session_id,
        content_job_id=content_job_id,
        image_paths=json_dump([item["path"] for item in assets]),
        message="正在启动专用发布浏览器",
        content_hash=gate["content_hash"],
        version_id=gate.get("version_id"),
        experiment_id=experiment.get("id"),
        asset_manifest_json=json_dump(gate["assets"]["manifest"]),
        publish_form=publish_form,
        is_sandbox=bool(health["sandbox"]),
    )
    if not inserted:
        # 并发下另一个 prepare 抢先拿到闸门：清掉本次会话目录，避免遗留空目录。
        shutil.rmtree(session_dir, ignore_errors=True)
        raise RuntimeError("已有发布会话正在运行")

    log_dir = settings.data_dir / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    stdout = (log_dir / f"publish-{session_id}.out.log").open("a", encoding="utf-8")
    stderr = (log_dir / f"publish-{session_id}.err.log").open("a", encoding="utf-8")
    creation_flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    try:
        process = subprocess.Popen(
            [sys.executable, "-m", "app.publish_worker", session_id],
            cwd=settings.root,
            env=_worker_env(),
            stdout=stdout,
            stderr=stderr,
            creationflags=creation_flags,
            close_fds=True,
        )
    except BaseException:
        # 进程根本没起来：会话行已 INSERT 为 ACTIVE，必须立刻释放闸门，
        # 否则之后每次发布都会 409。收尾自身失败不能掩盖原始异常。
        try:
            fail_session(
                session_id,
                "专用发布浏览器启动失败，未提交发布，可重试",
                stage="startup",
                failure_code="worker_spawn_failed",
            )
        except Exception:  # noqa: BLE001 - 收尾失败只记录，原始异常优先
            print(
                f"[publish] 启动失败后置失败态失败：{session_id}",
                file=sys.stderr,
            )
        finally:
            stdout.close()
            stderr.close()
        shutil.rmtree(session_dir, ignore_errors=True)
        raise
    _ACTIVE_WORKERS[session_id] = process
    return get_publish_session(session_id)
