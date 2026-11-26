"""会话目录与 JSON 读写：_session_dir/_atomic_json/_read_json_file/_append_cleanup_log。"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import json
import sys
import time

from app.config import settings

# --- Playwright 连接与工作进程的所有权（V2-0-05） -------------------------
# 谁创建谁关闭，跨进程不共享所有权：
#   1. sync_playwright() 连接（含驱动子进程）：只归创建它的进程所有。
#      - 服务/测试/冒烟脚本进程：连接由各自的 with 或 start-stop 关闭；
#        本模块的 install_playwright_exit_drain() 只补「退出前先排空协议任务」，
#        防止 Playwright 在连接上还没有一次 sync 调用就关闭时留下 pending 任务。
#      - 发布工作进程：app.publish_worker.main() 创建，由该进程的 finally 关闭，
#        顺序固定 page → context → browser → playwright。
#   2. browser / context / page：只在发布工作进程或 ui_smoke 进程内创建，
#      由创建方按上面的顺序关闭，不跨进程传递。
#   3. 工作进程 subprocess：prepare_publish() 创建并登记到 _ACTIVE_WORKERS，
#      shutdown_workers() 统一回收（先取消 → 有限等待 → 才强制终止进程树）。
# 关闭失败一律落盘可查询：会话内 cleanup.jsonl 与 status.json 的 cleanup 字段，
# 以及 data/logs/ 下的 playwright-cleanup.jsonl 与 worker-shutdown.jsonl。
# 收尾动作不进 actions.jsonl：那份文件是业务动作流（final_stage 口径见 behavior），
# 清理混进去会把 summary.final_stage 变成 cleanup，破坏既有契约。


def _session_dir(session_id: str) -> Path:
    return settings.publish_sessions_dir / session_id

def _append_cleanup_log(filename: str, payload: dict[str, Any]) -> None:
    """清理过程逐条落盘；写不进去必须可见（stderr），不允许静默丢弃。"""
    path = settings.data_dir / "logs" / filename
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(payload, ensure_ascii=False) + "\n")
    except OSError as exc:
        print(f"[cleanup] 写入 {path} 失败：{exc}", file=sys.stderr)

def _atomic_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(path)

def _read_json_file(path: Path) -> dict[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return payload if isinstance(payload, dict) else {}

def _seconds_since(value: Any) -> float | None:
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return max(0.0, (datetime.now(timezone.utc) - parsed).total_seconds())

def _session_idle_seconds(session_dir: Path) -> float:
    latest = 0.0
    try:
        for path in session_dir.iterdir():
            if path.is_file():
                latest = max(latest, path.stat().st_mtime)
    except OSError:
        return 0.0
    return max(0.0, time.time() - latest) if latest else 0.0
