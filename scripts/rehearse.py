"""沙盒发布演练：本地模拟页面 + 真实 Playwright，重复 N 次并检测重复发布。

用法：
    python scripts/rehearse.py --times 10
    python scripts/rehearse.py --times 10 --evidence 验收记录/阶段4_发布演练.json

演练全程不访问小红书：`XHS_PUBLISH_BASE_URL` 指向本机模拟站点，
`settings.sandbox_publish` 为真时也不会注入任何真实 Cookie。
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))


def _prepare_env(base_url: str, data_dir: Path) -> str:
    from mock_publish.server import find_chromium

    executable = find_chromium()
    os.environ["JICHUANG_DATA_DIR"] = str(data_dir)
    os.environ["XHS_PUBLISH_BASE_URL"] = base_url
    os.environ["PLAYWRIGHT_HEADLESS"] = "true"
    # 与 tests/conftest.py 同口径：仓库 .env 里的 ENABLE_XHS_PUBLISH=false 与
    # XHS_GRAY_MODE=readonly 是「本机运行策略」，不是演练环境该有的状态。
    # 不在这里显式覆盖，文档里的 `python scripts/rehearse.py --times 10` 会在
    # 闸门处全部被拦（发布通道被关闭）或直接抛「只读灰度期间只能演练」。
    # load_dotenv 不覆盖已存在的环境变量，所以这三行必须在导入 app.config 之前生效。
    os.environ.setdefault("ENABLE_XHS_PUBLISH", "true")
    os.environ.setdefault("JICHUANG_ALLOW_AUTO_PUBLISH", "true")
    os.environ["XHS_GRAY_MODE"] = ""
    if executable:
        os.environ["PLAYWRIGHT_CHROMIUM_EXECUTABLE"] = executable
    return executable


def _wait_session(get_session, session_id: str, targets: set[str], timeout: float) -> dict:
    deadline = time.time() + timeout
    last = None
    while time.time() < deadline:
        last = get_session(session_id)
        if last["status"] in targets:
            return last
        time.sleep(0.3)
    raise TimeoutError(
        f"会话 {session_id} 在 {timeout}s 内未到达 {targets}，最后状态："
        f"{(last or {}).get('status')} {(last or {}).get('message')}"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="沙盒发布演练")
    parser.add_argument("--times", type=int, default=10, help="演练次数")
    parser.add_argument("--evidence", type=str, default="", help="证据 JSON 输出路径")
    parser.add_argument("--keep-data", action="store_true", help="保留演练数据目录")
    parser.add_argument("--timeout", type=float, default=90.0, help="单次会话超时秒数")
    args = parser.parse_args()

    sys.path.insert(0, str(ROOT / "tests"))
    from mock_publish.server import MockPublishServer
    data_dir = Path(tempfile.mkdtemp(prefix="jichuang-rehearsal-"))
    results: list[dict] = []
    duplicate_blocks: list[dict] = []

    with MockPublishServer(data_dir / "mock-publish-log.jsonl") as server:
        executable = _prepare_env(server.base_url, data_dir)
        print(f"[env] base_url={server.base_url}")
        print(f"[env] data_dir={data_dir}")
        print(f"[env] chromium={executable or '(playwright 默认)'}")

        from app.config import settings
        from app.db import connect, init_db, utc_now
        from app.services import agent, content_gate, publishing
        from app.services.publisher import get_publish_session

        init_db()
        print(f"[env] sandbox_publish={settings.sandbox_publish} headless={settings.playwright_headless}")

        with connect() as conn:
            now = utc_now()
            cursor = conn.execute(
                """
                INSERT INTO topic_cards
                (title, audience, user_problem, angle, content_function, score,
                 evidence_ids, evidence_mode, knowledge_refs, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, '[]', 'self_experience_required', '[]',
                        'candidate', ?)
                """,
                (
                    "沙盒演练选题",
                    "内部演练",
                    "验证发布闭环可停止、可追溯",
                    "只验证流程，不产生真实发布",
                    "教程",
                    80.0,
                    now,
                ),
            )
            topic_id = cursor.lastrowid

        for index in range(1, args.times + 1):
            job = agent.create_job(topic_id)
            job_id = job["id"]
            title = f"沙盒演练第{index}次"
            body = (
                f"这是第{index}次沙盒演练的正文，每次内容都不相同，因此内容哈希也不同。"
                "本段文字用于验证自动填写、人工确认与结果识别，不涉及任何对外发布。"
            )
            agent.update_job(
                job_id,
                {"selected_title": title, "body": body, "status": "approved"},
            )
            gate = content_gate.evaluate(job_id)
            if not gate["can_publish"]:
                print(f"[{index}] 闸门拦截：{[b['detail'] for b in gate['blocking']]}")
                results.append(
                    {"index": index, "job_id": job_id, "status": "gate_blocked",
                     "blocking": gate["blocking"]}
                )
                continue

            session = publishing.prepare(job_id)
            session_id = session["id"]
            ready = _wait_session(
                get_publish_session, session_id, {"ready_for_confirmation"}, args.timeout
            )
            command = {
                "action": "publish",
                "issued_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "nonce": f"rehearsal-{index}",
            }
            (settings.publish_sessions_dir / session_id / "command.json").write_text(
                json.dumps(command, ensure_ascii=False), encoding="utf-8"
            )
            final = _wait_session(
                get_publish_session,
                session_id,
                {"published", "failed", "result_unknown", "cancelled", "needs_login"},
                args.timeout,
            )
            if final["status"] == "published":
                publishing.create_recovery_tasks(session_id)
            results.append(
                {
                    "index": index,
                    "job_id": job_id,
                    "session_id": session_id,
                    "content_hash": gate["content_hash"],
                    "ready_status": ready["status"],
                    "final_status": final["status"],
                    "message": final["message"],
                    "error_stage": final.get("error_stage", ""),
                }
            )
            print(
                f"[{index}] ready={ready['status']} final={final['status']}"
                f" hash={gate['content_hash'][:10]}… {final['message']}"
            )

        # 重复发布闸门：同一内容再次准备必须被拦截
        printed = server.publishes()
        if results:
            first_job = results[0]["job_id"]
            recheck = content_gate.evaluate(first_job)
            duplicate_check = next(
                (
                    item
                    for item in recheck["checks"]
                    if item["code"] == "duplicate"
                ),
                None,
            )
            blocked = bool(duplicate_check and duplicate_check["status"] == "block")
            duplicate_blocks.append(
                {
                    "job_id": first_job,
                    "blocked": blocked,
                    "reason": (duplicate_check or {}).get("detail", "未执行重复检查"),
                    "can_publish": recheck["can_publish"],
                }
            )
            print(f"[dup] 重复发布闸门拦截={blocked}：{(duplicate_check or {}).get('detail', '')[:120]}")

        summary = publishing.experiment_report(days=1)
        texts = [item["text"] for item in printed]
        unique_texts = set(texts)
        evidence = {
            "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "sandbox_base_url": server.base_url,
            "sandbox_mode": settings.sandbox_publish,
            "rehearsal_times": args.times,
            "results": results,
            "mock_publish_events": len(printed),
            "mock_unique_payloads": len(unique_texts),
            "duplicate_publish_events": len(texts) - len(unique_texts),
            "duplicate_gate": duplicate_blocks,
            "experiment_report": summary,
            "pass_criteria": {
                "all_sessions_stopped_at_confirmation": all(
                    item.get("ready_status") == "ready_for_confirmation" for item in results
                ),
                "all_sessions_published": all(
                    item.get("final_status") == "published" for item in results
                ),
                "zero_duplicate_publish": len(texts) == len(unique_texts),
                "duplicate_gate_effective": all(
                    item["blocked"] for item in duplicate_blocks
                )
                if duplicate_blocks
                else False,
            },
        }
        print("\n=== 演练汇总 ===")
        print(json.dumps(evidence["pass_criteria"], ensure_ascii=False, indent=2))
        print(f"模拟站点收到的发布事件：{len(printed)}，去重后 {len(unique_texts)}")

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
    if not args.keep_data and data_dir.exists():
        shutil.rmtree(data_dir, ignore_errors=True)
    ok = all(evidence["pass_criteria"].values())
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
