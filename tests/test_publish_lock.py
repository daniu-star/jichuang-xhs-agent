"""R2 P1 回归：发布会话的账号锁在异常路径上必须释放。

对应 R1 报告里由 dev-server 复核的 P1：`publishing.prepare()` 在
`behavior.acquire_task_lock("publish", account_id, session["id"])` 之后还有
写库、绑定 run、写动作流、写账号绑定等动作，旧实现没有 try/finally，任一
异常都会把「账号 + 会话锁」挂到 TTL（30 分钟）上；再叠加发布器的全局单活跃
闸门就升级成全局死锁，运维表现为「发布会话一直报该账号已有任务在运行」。
"""
from __future__ import annotations

import shutil

import pytest

from app.config import settings
from app.db import connect, utc_now
from app.services import agent, behavior, publishing


def _session_ids() -> set[str]:
    with connect() as conn:
        return {str(row[0]) for row in conn.execute("SELECT id FROM publish_sessions")}


@pytest.fixture(autouse=True)
def _purge_sessions_created_by_test():
    """清掉本用例造出来的发布会话。

    `prepare()` 在异常抛出前已经把会话行写库了，而发布器有「全局单活跃会话」
    闸门——残留行会让后续用例一直报「已有发布会话正在运行」。这是被测代码的
    已知残留（R3 修：prepare 失败时把会话置为 failed），测试侧先自行收尾，
    避免污染同一次 pytest 会话里的其它发布用例。
    """
    before = _session_ids()
    yield
    for session_id in _session_ids() - before:
        with connect() as conn:
            conn.execute("DELETE FROM publish_sessions WHERE id = ?", (session_id,))
            conn.execute("DELETE FROM task_locks WHERE task_id = ?", (session_id,))
            conn.execute(
                "DELETE FROM task_locks WHERE task_type = 'publish' AND task_id LIKE 'pending-%'"
            )
        shutil.rmtree(settings.publish_sessions_dir / session_id, ignore_errors=True)


def _make_job(title: str, body: str) -> dict:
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
            "publish_mode": "text_image",
        },
    )


def _lock_row(task_type: str, account_id: str):
    key = behavior.lock_key(task_type, account_id)
    with connect() as conn:
        return conn.execute(
            "SELECT * FROM task_locks WHERE lock_key = ?", (key,)
        ).fetchone()


def test_lock_is_released_when_prepare_fails_after_acquire(monkeypatch):
    """acquire 之后抛异常：锁必须被释放，否则账号锁泄漏 30 分钟。"""
    job = _make_job(
        "锁泄漏回归标题",
        "这是用于验证发布会话异常路径释放账号锁的正文，内容本身没有实际意义。",
    )
    acquired: list[tuple[str, str, str]] = []
    real_acquire = behavior.acquire_task_lock

    def spy(task_type: str, account_id: str, task_id: str, ttl_minutes: int = 30):
        result = real_acquire(task_type, account_id, task_id, ttl_minutes)
        acquired.append((task_type, account_id, task_id))
        return result

    monkeypatch.setattr(behavior, "acquire_task_lock", spy)

    def boom(_session_id: str) -> dict:
        raise RuntimeError("模拟绑定 run 失败")

    monkeypatch.setattr(publishing, "_bind_session_run", boom)

    # allow_unbound=True 走「手机预览确认账号」主链路（本机最常见的发布路径），
    # 该分支不需要预先绑定真实账号，因此能在测试环境里走到加锁之后。
    with pytest.raises(RuntimeError, match="模拟绑定 run 失败"):
        publishing.prepare(job["id"], allow_unbound=True)

    # 至少走到「会话锁」这一步；拿到的是最后一把锁
    assert acquired, "测试没有走到加锁分支，用例前置条件失效"
    task_type, account_id, task_id = acquired[-1]
    assert _lock_row(task_type, account_id) is None, (
        "异常路径没有释放账号锁：task_locks 里仍留着 "
        f"{behavior.lock_key(task_type, account_id)}"
    )
    # 释放干净后可被其它任务重新获取（旧实现这里会抛 TaskBlocked）
    lock = behavior.acquire_task_lock(task_type, account_id, f"retry-{job['id']}")
    assert lock["task_id"] == f"retry-{job['id']}"
    behavior.release_task_lock(task_type, account_id, f"retry-{job['id']}")

    # 会话行必须置终态：否则它会永久占住「全局单活跃会话」闸门，
    # 之后所有发布都以「已有发布会话正在运行」失败，用户只能重启。
    with connect() as conn:
        row = conn.execute(
            "SELECT status, error_stage, failure_code FROM publish_sessions"
            " WHERE content_job_id = ? ORDER BY created_at DESC LIMIT 1",
            (job["id"],),
        ).fetchone()
    assert row is not None, "准备失败前应已写入会话行"
    assert row["status"] == "failed"
    assert row["error_stage"] == "prepare"
    assert row["failure_code"] == "prepare_failed"


def test_gate_failure_leaves_no_lock(monkeypatch):
    """更早的失败路径（闸门之前）本来就不该加锁，回归断言防止以后加错位置。"""
    job = _make_job(
        "闸门失败标题",
        "这是用于验证闸门失败不留锁的正文，内容本身没有实际意义。",
    )
    monkeypatch.setattr(
        publishing,
        "slot_status",
        lambda *a, **k: {"allowed": False, "reason": "测试档位已满"},
    )
    with pytest.raises(publishing.PublishError):
        publishing.prepare(job["id"])
    assert _lock_row("publish", "") is None


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(pytest.main([__file__, "-q"]))