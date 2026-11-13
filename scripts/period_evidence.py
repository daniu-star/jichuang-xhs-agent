"""连续运行留证：把某天的真实执行事实追加到验收记录（只读数据库，不写业务表）。

用途：V2-2-02（连续 7 个采集周期）、V2-3-01（3 个账号观察）、V2-4-02（10 次发布）、
V2-5-01（24/72/168 回收）、V2-6-01（运营节奏）这些「按天/按次执行」的任务，
每执行一次就跑一条命令留证，避免事后手写无法复核的总结。

用法（项目根目录）：
    scripts\\py.cmd scripts\\period_evidence.py --task collect --keyword 通勤穿搭
    scripts\\py.cmd scripts\\period_evidence.py --task publish --note "第 1 次真实发布"
    scripts\\py.cmd scripts\\period_evidence.py --task recovery
    scripts\\py.cmd scripts\\period_evidence.py --task ops --json

安全边界：只执行 SELECT；不迁移、不写业务表、不访问网络。
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Any, Iterable
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

TASKS = ("collect", "observe", "publish", "recovery", "ops")
DEFAULT_EVIDENCE = ROOT / "验收记录" / "V2_连续运行证据.md"
DEFAULT_JSONL = ROOT / "验收记录" / "evidence" / "period.jsonl"
TASK_LABELS = {
    "collect": "真实只读采集",
    "observe": "账号观察刷新",
    "publish": "真实发布",
    "recovery": "发布回收（24/72/168）",
    "ops": "运营节奏/调度",
}
# Windows 版 Python 往往没有 tzdata，ZoneInfo 会查不到 Asia/Shanghai；
# 中国无夏令时，用固定 +08:00 兜底与真实时区等价，不会产生跨日误差。
_FIXED_OFFSETS = {
    "asia/shanghai": 8,
    "prc": 8,
    "utc+8": 8,
    "asia/chongqing": 8,
    "utc": 0,
    "etc/utc": 0,
}


def resolve_tz(name: str):
    """优先真实时区数据库；缺失时回退固定偏移，并保持同一接口。"""
    try:
        return ZoneInfo(name)
    except (ZoneInfoNotFoundError, ValueError):
        hours = _FIXED_OFFSETS.get(str(name).strip().lower())
        if hours is None:
            raise ValueError(
                f"无法解析时区 {name!r}：本机缺少 tzdata，可用固定时区 utc / asia/shanghai"
            )
        return timezone(timedelta(hours=hours))


HEADER = """# V2 连续运行证据（真实执行记录）

> 本文件由 `scripts/period_evidence.py` 追加写入，每行对应**一次真实执行**。
> 「本机事实」列来自本机数据库的只读查询（C 级证据）；真实平台侧的效果需要同时保留
> 日志/截图/平台页面，见《真实联调操作卡.md》。
> 时间按本地时区（默认 Asia/Shanghai）的自然日统计；数据库内部时间为 UTC。

| 时间 | 任务 | 关键词/账号 | 本机事实 | 备注 | 证据等级 |
| --- | --- | --- | --- | --- | --- |
"""


# --- 数据库只读访问 ---------------------------------------------------------


def _connect(db_path: Path) -> sqlite3.Connection:
    """只读连接：文件不存在时明确报错，绝不创建空库。"""
    if not Path(db_path).is_file():
        raise FileNotFoundError(f"数据库不存在：{db_path}")
    conn = sqlite3.connect(f"file:{Path(db_path).as_posix()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _scalar(conn: sqlite3.Connection, sql: str, params: Iterable[Any] = ()) -> Any:
    row = conn.execute(sql, tuple(params)).fetchone()
    return row[0] if row else None


def _rows(conn: sqlite3.Connection, sql: str, params: Iterable[Any] = ()) -> list[dict[str, Any]]:
    # 不吞异常：列名/表缺失必须暴露出来，否则「今天 0 次执行」与「查询写错」无法区分。
    # 用 description 组装字典，普通 tuple / sqlite3.Row 两种 row_factory 都适用。
    cursor = conn.execute(sql, tuple(params))
    columns = [column[0] for column in (cursor.description or [])]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def day_bounds_utc(day: str, tz: str) -> tuple[str, str]:
    """把本地自然日换算成 UTC 区间字符串，供 `datetime(col)` 过滤。"""
    zone = resolve_tz(tz)
    start_local = datetime.combine(date.fromisoformat(day), time.min, tzinfo=zone)
    end_local = start_local + timedelta(days=1)
    start_utc = start_local.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    end_utc = end_local.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    return start_utc, end_utc


def _in_day(column: str) -> str:
    return f"datetime({column}) >= ? AND datetime({column}) < ?"


# --- 各任务的事实（纯函数，便于测试） --------------------------------------


def collect_facts(conn: sqlite3.Connection, start: str, end: str) -> dict[str, Any]:
    runs = _rows(
        conn,
        f"SELECT id AS run_id, status, collected_count, new_count, correlation_id,"
        f" current_stage FROM collection_runs WHERE {_in_day('started_at')}"
        f" ORDER BY started_at DESC",
        (start, end),
    )
    failures = _rows(
        conn,
        f"SELECT error_type, COUNT(*) AS count FROM collection_failures"
        f" WHERE {_in_day('occurred_at')} GROUP BY error_type ORDER BY count DESC",
        (start, end),
    )
    snapshots = _scalar(
        conn,
        f"SELECT COUNT(*) FROM note_snapshots WHERE {_in_day('captured_at')}",
        (start, end),
    )
    return {
        "runs": len(runs),
        "status": _group(runs, "status"),
        "collected": sum(int(row.get("collected_count") or 0) for row in runs),
        "new": sum(int(row.get("new_count") or 0) for row in runs),
        "failures": {row["error_type"]: row["count"] for row in failures},
        "snapshots": int(snapshots or 0),
        "latest_run_id": runs[0].get("run_id") if runs else "",
        "latest_correlation_id": runs[0].get("correlation_id") if runs else "",
        "latest_stage": runs[0].get("current_stage") if runs else "",
    }


def observe_facts(conn: sqlite3.Connection, start: str, end: str) -> dict[str, Any]:
    targets = _rows(conn, "SELECT status, identity_status FROM watch_targets")
    snapshots = _rows(
        conn,
        f"SELECT author_id, captured_at FROM author_snapshots"
        f" WHERE {_in_day('captured_at')} ORDER BY captured_at DESC",
        (start, end),
    )
    return {
        "targets": len(targets),
        "target_status": _group(targets, "status"),
        "identity_status": _group(targets, "identity_status"),
        "snapshots": len(snapshots),
        "accounts_seen": len({row.get("author_id") for row in snapshots}),
        "latest_snapshot_at": snapshots[0].get("captured_at") if snapshots else "",
    }


def publish_facts(conn: sqlite3.Connection, start: str, end: str) -> dict[str, Any]:
    sessions = _rows(
        conn,
        f"SELECT status, platform_url FROM publish_sessions"
        f" WHERE {_in_day('created_at')} ORDER BY created_at DESC",
        (start, end),
    )
    outcomes = _scalar(
        conn,
        f"SELECT COUNT(*) FROM publish_outcomes WHERE {_in_day('collected_at')}",
        (start, end),
    )
    return {
        "sessions": len(sessions),
        "session_status": _group(sessions, "status"),
        "latest_url": sessions[0].get("platform_url") if sessions else "",
        "outcomes_today": int(outcomes or 0),
    }


def recovery_facts(conn: sqlite3.Connection, start: str, end: str) -> dict[str, Any]:
    windows = _rows(
        conn,
        f"SELECT window_hours, COUNT(*) AS count FROM publish_outcomes"
        f" WHERE {_in_day('collected_at')} GROUP BY window_hours ORDER BY window_hours",
        (start, end),
    )
    tasks = _rows(
        conn,
        f"SELECT status, COUNT(*) AS count FROM publish_recovery_tasks"
        f" WHERE {_in_day('due_at')} GROUP BY status",
        (start, end),
    )
    overdue = _scalar(
        conn,
        "SELECT COUNT(*) FROM publish_recovery_tasks WHERE status = 'pending'"
        " AND datetime(due_at) < datetime('now')",
    )
    return {
        "windows": {row["window_hours"]: row["count"] for row in windows},
        "recovery_tasks": {row["status"]: row["count"] for row in tasks},
        "overdue_pending": int(overdue or 0),
    }


def ops_facts(conn: sqlite3.Connection, start: str, end: str) -> dict[str, Any]:
    jobs = _rows(
        conn,
        f"SELECT job_key, status, run_id, correlation_id, error FROM scheduled_jobs"
        f" WHERE {_in_day('scheduled_for')} OR {_in_day('updated_at')}",
        (start, end),
    )
    actions = _scalar(
        conn,
        f"SELECT COUNT(*) FROM action_logs WHERE {_in_day('created_at')}",
        (start, end),
    )
    audits = _scalar(
        conn,
        f"SELECT COUNT(*) FROM access_audit WHERE {_in_day('at')}",
        (start, end),
    )
    failed = [
        {"job_key": row.get("job_key"), "error": row.get("error"), "correlation_id": row.get("correlation_id")}
        for row in jobs
        if str(row.get("status")) == "failed"
    ]
    return {
        "scheduled_jobs": len(jobs),
        "job_status": _group(jobs, "status"),
        "failed_jobs": failed[:5],
        "actions": int(actions or 0),
        "audit_rows": int(audits or 0),
    }


FACT_BUILDERS = {
    "collect": collect_facts,
    "observe": observe_facts,
    "publish": publish_facts,
    "recovery": recovery_facts,
    "ops": ops_facts,
}


def _group(rows: list[dict[str, Any]], key: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for row in rows:
        name = str(row.get(key) or "")
        counts[name] = counts.get(name, 0) + 1
    return counts


# --- 记录与输出 -------------------------------------------------------------


def summarize(task: str, facts: dict[str, Any]) -> str:
    """把事实压成一句人话，写进表格的「本机事实」列。"""
    if task == "collect":
        status = "、".join(f"{k}={v}" for k, v in facts["status"].items()) or "无记录"
        return (
            f"运行 {facts['runs']} 次（{status}）；采集 {facts['collected']} 条，"
            f"新增 {facts['new']}，快照 {facts['snapshots']}；"
            f"失败 {json.dumps(facts['failures'], ensure_ascii=False)}"
        )
    if task == "observe":
        return (
            f"目标账号 {facts['targets']} 个（{facts['identity_status']}）；"
            f"今日快照 {facts['snapshots']} 条，覆盖 {facts['accounts_seen']} 个账号"
        )
    if task == "publish":
        status = "、".join(f"{k}={v}" for k, v in facts["session_status"].items()) or "无记录"
        return f"发布会话 {facts['sessions']} 个（{status}）；今日回收记录 {facts['outcomes_today']} 条"
    if task == "recovery":
        return (
            f"今日回收窗口 {facts['windows']}；回收任务 {facts['recovery_tasks']}；"
            f"逾期未回收 {facts['overdue_pending']}"
        )
    return (
        f"调度任务 {facts['scheduled_jobs']} 个（{facts['job_status']}）；"
        f"动作日志 {facts['actions']} 条；访问审计 {facts['audit_rows']} 条"
    )


def build_record(
    task: str,
    *,
    facts: dict[str, Any],
    day: str,
    tz: str,
    note: str = "",
    keyword: str = "",
    account: str = "",
    data_dir: str = "",
    now: datetime | None = None,
) -> dict[str, Any]:
    moment = now or datetime.now(resolve_tz(tz))
    return {
        "recorded_at": moment.strftime("%Y-%m-%d %H:%M:%S"),
        "day": day,
        "timezone": tz,
        "task": task,
        "task_label": TASK_LABELS[task],
        "keyword": keyword,
        "account": account,
        "facts": facts,
        "summary": summarize(task, facts),
        "note": note,
        "data_dir": data_dir,
        "evidence_level": "C（本机数据库事实；平台侧行为需另附日志/截图）",
    }


def render_row(record: dict[str, Any]) -> str:
    target = record["keyword"] or record["account"] or "-"
    facts = str(record["summary"]).replace("|", "\\|")
    note = str(record["note"] or "-").replace("|", "\\|")
    return (
        f"| {record['recorded_at']} | {record['task_label']} | {target} | {facts} |"
        f" {note} | {record['evidence_level']} |"
    )


def append_evidence(path: Path, record: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(HEADER, encoding="utf-8")
    with path.open("a", encoding="utf-8") as file:
        file.write(render_row(record) + "\n")


def append_jsonl(path: Path, record: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record, ensure_ascii=False) + "\n")


def collect_record(
    task: str,
    *,
    day: str,
    data_dir: str = "",
    tz: str = "Asia/Shanghai",
    note: str = "",
    keyword: str = "",
    account: str = "",
    now: datetime | None = None,
) -> dict[str, Any]:
    """只读查库并组装记录；数据库缺失或表缺失时抛出带原因的异常。"""
    from app.config import settings

    base = Path(data_dir) if data_dir else Path(settings.data_dir)
    db_path = base / "jichuang.db"
    start, end = day_bounds_utc(day, tz)
    conn = _connect(db_path)
    try:
        facts = FACT_BUILDERS[task](conn, start, end)
    finally:
        conn.close()
    return build_record(
        task,
        facts=facts,
        day=day,
        tz=tz,
        note=note,
        keyword=keyword,
        account=account,
        data_dir=str(base),
        now=now,
    )


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="连续运行留证（只读数据库，不写业务表）")
    parser.add_argument("--task", required=True, choices=TASKS, help="记录哪类任务")
    parser.add_argument("--date", default="", help="本地自然日 YYYY-MM-DD，默认今天")
    parser.add_argument("--timezone", default="Asia/Shanghai", help="本地时区，默认 Asia/Shanghai")
    parser.add_argument("--keyword", default="", help="本次采集关键词（collect 用）")
    parser.add_argument("--account", default="", help="本次观察账号（observe 用）")
    parser.add_argument("--note", default="", help="补充说明（第几次、异常、人工观察）")
    parser.add_argument("--data-dir", default="", help="数据目录，默认 settings.data_dir")
    parser.add_argument("--evidence", default=str(DEFAULT_EVIDENCE), help="Markdown 证据文件")
    parser.add_argument("--jsonl", default=str(DEFAULT_JSONL), help="JSONL 明细文件")
    parser.add_argument("--dry-run", action="store_true", help="只打印记录，不写文件")
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    args = parser.parse_args(argv)

    day = args.date or datetime.now(resolve_tz(args.timezone)).strftime("%Y-%m-%d")
    try:
        record = collect_record(
            args.task,
            day=day,
            data_dir=args.data_dir,
            tz=args.timezone,
            note=args.note,
            keyword=args.keyword,
            account=args.account,
        )
    except FileNotFoundError as exc:
        print(f"[错误] {exc}")
        print("       真实执行请在本机既有数据库上运行；测试/演示可传 --data-dir 指向临时目录。")
        return 2
    except sqlite3.Error as exc:
        print(f"[错误] 查询数据库失败：{type(exc).__name__}: {exc}")
        return 3

    if args.json:
        print(json.dumps(record, ensure_ascii=False, indent=2))
    else:
        print(record["summary"])
        print(f"记录：{render_row(record)}")

    if not args.dry_run:
        append_evidence(Path(args.evidence), record)
        append_jsonl(Path(args.jsonl), record)
        if not args.json:
            print(f"[已追加] {args.evidence}")
            print(f"[已追加] {args.jsonl}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
