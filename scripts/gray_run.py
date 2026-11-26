"""灰度运行：只读灰度（观察采集）与低频发布灰度的可验证执行。

对应任务书 5.4 第二步与第三步。全程离线：
- 只读灰度使用确定性 fixture 数据，不访问小红书；
- 低频发布灰度跑在本地模拟页面，`sandbox_publish` 必须为真。

用法：
    python scripts/gray_run.py
    python scripts/gray_run.py --evidence 验收记录/阶段5_灰度运行.json
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

GRAY_ACCOUNT = "gray-demo-account"
GRAY_NOTES = [
    {
        "content_id": "gray-note-1",
        "title": "灰度观察样本一：装备清单",
        "body": "离线 fixture 正文一，仅用于验证只读灰度链路。",
        "author_id": GRAY_ACCOUNT,
        "published_at": "2026-10-30T09:00:00+00:00",
        "likes": 120,
        "saves": 30,
        "comments": 8,
        "shares": 4,
        "content_type": "image_text",
    },
    {
        "content_id": "gray-note-2",
        "title": "灰度观察样本二：对比测评",
        "body": "离线 fixture 正文二，仅用于验证只读灰度链路。",
        "author_id": GRAY_ACCOUNT,
        "published_at": "2026-10-31T09:00:00+00:00",
        "likes": 260,
        "saves": 74,
        "comments": 15,
        "shares": 9,
        "content_type": "image_text",
    },
]


def _fixture_fetcher(account_id: str, limit: int) -> dict:
    return {
        "account_id": account_id,
        "source_url": f"https://www.xiaohongshu.com/user/profile/{account_id}",
        "notes": GRAY_NOTES[:limit],
        "captured_at": "2026-11-03T09:00:00+00:00",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="灰度运行（只读 + 低频发布）")
    parser.add_argument("--evidence", type=str, default="")
    args = parser.parse_args()

    from mock_publish.server import MockPublishServer, find_chromium

    data_dir = Path(tempfile.mkdtemp(prefix="jichuang-gray-"))
    evidence: dict = {"generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}

    with MockPublishServer(data_dir / "mock-publish-log.jsonl") as server:
        import os

        executable = find_chromium()
        os.environ["JICHUANG_DATA_DIR"] = str(data_dir)
        os.environ["XHS_PUBLISH_BASE_URL"] = server.base_url
        os.environ["PLAYWRIGHT_HEADLESS"] = "true"
        if executable:
            os.environ["PLAYWRIGHT_CHROMIUM_EXECUTABLE"] = executable

        from app.config import settings
        from app.db import connect, init_db, utc_now
        from app.services import accounts, agent, behavior, content_gate, publishing
        from app.services.publisher import get_publish_session

        init_db()
        evidence["sandbox_publish"] = settings.sandbox_publish
        evidence["behavior_version"] = behavior.BEHAVIOR_VERSION
        evidence["profile"] = behavior.behavior_profile().as_dict()
        evidence["budgets"] = {
            name: behavior.budget_for(name) for name in behavior.TASK_TYPES
        }

        # --- 第二步：只读灰度（观察采集，不发布） ---
        accounts.create_watch_target(
            {
                "account_id": GRAY_ACCOUNT,
                "display_name": "灰度只读演示账号",
                "purpose": "只读灰度验证",
                "refresh_policy": "daily",
            }
        )
        readonly = accounts.collect_due_targets(fetcher=_fixture_fetcher)
        readonly_actions = behavior.list_actions(limit=200)
        publishes_before = len(server.publishes())
        summary = accounts.account_summary(GRAY_ACCOUNT, days=30)
        evidence["readonly_gray"] = {
            "attempted": readonly["attempted"],
            "succeeded": readonly["succeeded"],
            "failed": readonly["failed"],
            "action_count": len(readonly_actions),
            "task_types": sorted({item["task_type"] for item in readonly_actions}),
            "published_during_readonly": len(server.publishes()) - publishes_before,
            "observed_contents": summary.get("sample_size"),
            "data_quality_missing": summary.get("data_quality", {}).get("missing_fields"),
            "freshness": summary.get("data_quality", {}).get("freshness"),
        }

        gray_readonly_mode = settings.gray_mode
        evidence["readonly_gray"]["gray_mode_setting"] = gray_readonly_mode

        # 只读灰度期间必须拒绝发布
        with connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO topic_cards
                (title, audience, user_problem, angle, content_function, score,
                 evidence_ids, evidence_mode, knowledge_refs, status, created_at)
                VALUES ('灰度发布拦截验证', '内部', '验证只读灰度', '只读灰度不发布',
                        '教程', 80.0, '[]', 'self_experience_required', '[]',
                        'candidate', ?)
                """,
                (utc_now(),),
            )
            topic_id = cursor.lastrowid
        job = agent.create_job(topic_id)
        agent.update_job(
            job["id"],
            {
                "selected_title": "灰度只读拦截验证",
                "body": "只读灰度期间不允许发布，用于验证拦截是否生效的正文内容。",
                "status": "approved",
            },
        )
        object.__setattr__(settings, "gray_mode", "readonly")
        try:
            publishing.prepare(job["id"])
            blocked = False
            blocked_reason = ""
        except Exception as exc:  # noqa: BLE001 - 记录拦截原因  # broad-except: 边界层，灰度脚本边界：拦截原因写入 evidence，不伪装成功
            blocked = True
            blocked_reason = str(exc)[:200]
        finally:
            object.__setattr__(settings, "gray_mode", gray_readonly_mode)
        evidence["readonly_gray"]["publish_blocked"] = blocked
        evidence["readonly_gray"]["publish_blocked_reason"] = blocked_reason

        # 第三步是「发布灰度」，必须显式切到 publish：不能继承用户 .env 里的
        # readonly，否则脚本在只读配置下无法验证发布路径，会把正常策略误报成失败。
        saved_gray_mode = settings.gray_mode
        saved_publish_enabled = settings.enable_xhs_publish
        object.__setattr__(settings, "gray_mode", "publish")
        # 沙盒演练需要走真实发布代码路径，本进程内临时开启发布开关；
        # 目标站点是本地模拟页（sandbox_publish 为真），不会对外发布。
        object.__setattr__(settings, "enable_xhs_publish", True)
        try:
            # --- 第三步：低频发布灰度（单账号、1 次/日、人工确认） ---
            publishing.set_experiment(1, reason="灰度阶段固定 1 次/日")
            job = agent.create_job(topic_id)
            agent.update_job(
                job["id"],
                {
                    "selected_title": "低频发布灰度验证",
                    "body": "这是低频发布灰度的正文，只在本地模拟页面演练，不对外发布。",
                    "status": "approved",
                },
            )
            gate = content_gate.evaluate(
                job["id"], account_id=GRAY_ACCOUNT, visibility_account_id=GRAY_ACCOUNT
            )
            session = publishing.prepare(job["id"], account_id=GRAY_ACCOUNT)
            session_id = session["id"]
            deadline = time.time() + 90
            state = {}
            while time.time() < deadline:
                state = get_publish_session(session_id)
                if state["status"] in {"ready_for_confirmation"} | set(
                    content_gate.FINISHED_SESSION_STATUSES
                ):
                    break
                time.sleep(0.3)
            ready = state["status"] == "ready_for_confirmation"
            if ready:
                (settings.publish_sessions_dir / session_id / "command.json").write_text(
                    json.dumps({"action": "publish", "nonce": "gray-run"}), encoding="utf-8"
                )
                deadline = time.time() + 90
                while time.time() < deadline:
                    state = get_publish_session(session_id)
                    if state["status"] in content_gate.FINISHED_SESSION_STATUSES:
                        break
                    time.sleep(0.3)
            detail = publishing.session_detail(session_id)
            events = [item for item in server.publishes() if "低频发布灰度" in item["text"]]
            evidence["publish_gray"] = {
                "account_id": GRAY_ACCOUNT,
                "posts_per_day": publishing.get_active_experiment()["posts_per_day"],
                "min_interval_minutes": publishing.get_active_experiment()["min_interval_minutes"],
                "gate_passed": gate["can_publish"],
                "stopped_for_confirmation": ready,
                "final_status": state["status"],
                "publish_events": len(events),
                "duplicate_publish": len(events) - 1 if events else 0,
                "action_stages": detail["action_summary"]["stages"],
                "actions_with_id": all(
                    item["task_id"] == session_id for item in detail["actions"]
                ),
                "anomaly_tripped": detail["anomaly"]["tripped"],
                "sandbox": detail["sandbox"],
            }
        finally:
            object.__setattr__(settings, "gray_mode", saved_gray_mode)
            object.__setattr__(settings, "enable_xhs_publish", saved_publish_enabled)

        # --- 稳定性观察与扩频判定 ---
        behavior.record_stability_snapshot(days=1)
        behavior.record_stability_snapshot(days=1)
        stability = behavior.stability_report(days=1)
        evidence["stability"] = {
            "status": stability["status"],
            "metrics": stability["metrics"],
            "checks": stability["checks"],
            "expansion": behavior.frequency_expansion_allowed(),
        }
        evidence["pass_criteria"] = {
            "readonly_gray_observed_only": evidence["readonly_gray"][
                "published_during_readonly"
            ]
            == 0,
            "readonly_gray_publish_blocked": evidence["readonly_gray"]["publish_blocked"],
            "publish_gray_single_account": evidence["publish_gray"]["posts_per_day"] == 1,
            "publish_gray_human_confirmation": evidence["publish_gray"][
                "stopped_for_confirmation"
            ],
            "publish_gray_succeeded": evidence["publish_gray"]["final_status"]
            == "published",
            "publish_gray_zero_duplicate": evidence["publish_gray"]["duplicate_publish"]
            <= 0,
            "actions_have_task_id_and_stage": evidence["publish_gray"][
                "actions_with_id"
            ],
            "stability_recorded": bool(evidence["stability"]["metrics"]),
        }

        print("=== 灰度运行结果 ===")
        print(json.dumps(evidence["pass_criteria"], ensure_ascii=False, indent=2))
        print(
            "只读灰度：观察 {observed} 条，发布 {pub} 次；发布灰度：{final}，重复 {dup} 次".format(
                observed=evidence["readonly_gray"]["observed_contents"],
                pub=evidence["readonly_gray"]["published_during_readonly"],
                final=evidence["publish_gray"]["final_status"],
                dup=evidence["publish_gray"]["duplicate_publish"],
            )
        )
        if args.evidence:
            path = Path(args.evidence)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(
                json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            print(f"证据已写入：{path}")

    # 工作进程会各自拉起浏览器；脚本结束前必须回收，否则孤儿进程会占用 Profile
    from app.services.publisher import shutdown_workers

    shutdown_workers()
    shutil.rmtree(data_dir, ignore_errors=True)
    return 0 if all(evidence["pass_criteria"].values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
