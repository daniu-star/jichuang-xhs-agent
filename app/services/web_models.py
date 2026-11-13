from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import uuid
from pathlib import Path
from typing import Any

from app.config import settings
from app.db import connect, json_dump, row_dict, utc_now
from app.services.agent import get_job


PROVIDERS = {
    "gemini": {"label": "Gemini 网页版", "url": "https://gemini.google.com/app"},
    "chatgpt": {"label": "ChatGPT 网页版", "url": "https://chatgpt.com/"},
}
ACTIVE_STATUSES = {
    "starting",
    "opening",
    "needs_login",
    "submitting",
    "waiting_response",
}


def _run_dir(run_id: str) -> Path:
    return settings.web_model_runs_dir / run_id


def _atomic_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(path)


def web_model_health() -> dict[str, Any]:
    installed = importlib.util.find_spec("playwright") is not None
    providers = {}
    for key, meta in PROVIDERS.items():
        profile = settings.web_model_profiles_dir / key
        providers[key] = {
            **meta,
            "profile_created": profile.exists(),
            "cookie_configured": bool(settings.web_model_cookies(key)),
            "login_state": "需运行后检测",
        }
    return {
        "enabled": settings.enable_web_models,
        "playwright_installed": installed,
        "headless": settings.web_model_headless,
        "providers": providers,
        "privacy": "不读取网页 Cookie；登录状态仅保存在对应的本机浏览器目录",
    }


def _build_prompt(job: dict[str, Any]) -> str:
    packet = job["generation_packet"]
    return (
        "你是我的个人小红书内容编辑。请严格根据下面的任务包优化内容，"
        "不得编造经历、案例、数据或平台规则。\n\n"
        f"任务包：\n{json.dumps(packet, ensure_ascii=False, indent=2)}\n\n"
        "请只返回一个可解析的 JSON 对象，不要使用 Markdown 代码块，也不要添加解释。"
        '格式必须为：{"titles":["标题1","标题2","标题3"],'
        '"hooks":["钩子1","钩子2","钩子3"],"body":"正文"}。'
        "每个标题不超过20个汉字，正文适合小红书图文发布。"
    )


def create_web_model_run(content_job_id: int, provider: str) -> dict[str, Any]:
    if provider not in PROVIDERS:
        raise ValueError("仅支持 Gemini 或 ChatGPT 网页版")
    health = web_model_health()
    if not health["enabled"]:
        raise RuntimeError("网页模型功能尚未启用")
    if not health["playwright_installed"]:
        raise RuntimeError("Playwright 尚未安装")
    job = get_job(content_job_id)
    with connect() as conn:
        active = conn.execute(
            """
            SELECT id FROM web_model_runs
            WHERE provider = ? AND status IN
            ('starting','opening','needs_login','submitting','waiting_response')
            ORDER BY created_at DESC LIMIT 1
            """,
            (provider,),
        ).fetchone()
        if active:
            raise RuntimeError(f"{PROVIDERS[provider]['label']}已有任务正在运行")

    run_id = uuid.uuid4().hex
    run_dir = _run_dir(run_id)
    run_dir.mkdir(parents=True, exist_ok=False)
    _atomic_json(
        run_dir / "payload.json",
        {
            "run_id": run_id,
            "content_job_id": content_job_id,
            "provider": provider,
            "prompt": _build_prompt(job),
        },
    )
    now = utc_now()
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO web_model_runs
            (id, content_job_id, provider, status, message, created_at, updated_at)
            VALUES (?, ?, ?, 'starting', '正在启动网页模型浏览器', ?, ?)
            """,
            (run_id, content_job_id, provider, now, now),
        )

    log_dir = settings.data_dir / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    stdout = (log_dir / f"web-model-{run_id}.out.log").open("a", encoding="utf-8")
    stderr = (log_dir / f"web-model-{run_id}.err.log").open("a", encoding="utf-8")
    creation_flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    subprocess.Popen(
        [sys.executable, "-m", "app.web_model_worker", run_id],
        cwd=settings.root,
        stdout=stdout,
        stderr=stderr,
        creationflags=creation_flags,
        close_fds=True,
    )
    return get_web_model_run(run_id)


def _extract_json(raw: str) -> dict[str, Any]:
    clean = raw.strip()
    if clean.startswith("```"):
        clean = clean.split("\n", 1)[-1]
        clean = clean.rsplit("```", 1)[0].strip()
    start, end = clean.find("{"), clean.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("模型回答中没有可解析的 JSON")
    value = json.loads(clean[start : end + 1])
    if not isinstance(value, dict) or not isinstance(value.get("body"), str):
        raise ValueError("模型回答缺少正文")
    titles = value.get("titles") or []
    hooks = value.get("hooks") or []
    if not isinstance(titles, list) or not isinstance(hooks, list):
        raise ValueError("模型回答的标题或钩子格式不正确")
    return {
        "titles": [str(item).strip()[:20] for item in titles if str(item).strip()][:3],
        "hooks": [str(item).strip() for item in hooks if str(item).strip()][:3],
        "body": value["body"].strip(),
    }


def _apply_result(run_id: str, content_job_id: int, raw: str) -> str:
    parsed = _extract_json(raw)
    if not parsed["titles"] or not parsed["hooks"] or not parsed["body"]:
        raise ValueError("模型回答不完整，需要至少一个标题、一个钩子和正文")
    now = utc_now()
    with connect() as conn:
        conn.execute(
            """
            UPDATE content_jobs SET selected_title = ?, selected_hook = ?,
            body = ?, status = 'drafting', updated_at = ? WHERE id = ?
            """,
            (
                parsed["titles"][0],
                parsed["hooks"][0],
                parsed["body"],
                now,
                content_job_id,
            ),
        )
        conn.execute(
            """
            INSERT INTO content_versions (content_job_id, step, payload, created_at)
            VALUES (?, 'web_model_generation', ?, ?)
            """,
            (content_job_id, json_dump(parsed), now),
        )
        conn.execute(
            "UPDATE web_model_runs SET applied = 1 WHERE id = ?", (run_id,)
        )
    return f"回答已回填内容任务；生成 {len(parsed['titles'])} 个标题"


def _sync_worker_status(run_id: str) -> None:
    status_path = _run_dir(run_id) / "status.json"
    if not status_path.exists():
        return
    try:
        state = json.loads(status_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return
    with connect() as conn:
        current = conn.execute(
            "SELECT * FROM web_model_runs WHERE id = ?", (run_id,)
        ).fetchone()
        if not current:
            return
        conn.execute(
            """
            UPDATE web_model_runs SET status = ?, message = ?, result = ?,
            platform_url = ?, updated_at = ? WHERE id = ?
            """,
            (
                state.get("status", "failed"),
                state.get("message", ""),
                state.get("result", ""),
                state.get("platform_url", ""),
                state.get("updated_at", utc_now()),
                run_id,
            ),
        )
    if state.get("status") == "completed" and not current["applied"]:
        try:
            message = _apply_result(run_id, current["content_job_id"], state.get("result", ""))
            with connect() as conn:
                conn.execute(
                    "UPDATE web_model_runs SET message = ?, updated_at = ? WHERE id = ?",
                    (message, utc_now(), run_id),
                )
        except (ValueError, json.JSONDecodeError) as exc:
            with connect() as conn:
                conn.execute(
                    """
                    UPDATE web_model_runs SET status = 'parse_failed', message = ?,
                    updated_at = ? WHERE id = ?
                    """,
                    (f"已取得回答，但自动解析失败：{exc}", utc_now(), run_id),
                )


def get_web_model_run(run_id: str) -> dict[str, Any]:
    _sync_worker_status(run_id)
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM web_model_runs WHERE id = ?", (run_id,)
        ).fetchone()
    if not row:
        raise ValueError("网页模型任务不存在")
    item = row_dict(row)
    item["applied"] = bool(item["applied"])
    item["terminal"] = item["status"] in {
        "completed",
        "parse_failed",
        "failed",
        "timeout",
    }
    item["result_preview"] = item.pop("result", "")[:500]
    return item


def list_web_model_runs(limit: int = 20) -> list[dict[str, Any]]:
    with connect() as conn:
        ids = [
            row["id"]
            for row in conn.execute(
                "SELECT id FROM web_model_runs ORDER BY created_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
        ]
    return [get_web_model_run(run_id) for run_id in ids]
