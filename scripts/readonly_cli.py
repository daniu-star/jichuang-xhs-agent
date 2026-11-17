"""只读 CLI：给外部 Agent/脚本查询选题、任务、日历、指标和成本。

不提供发布、修改、删除或密钥读取；只连本机 SQLite，输出 JSON 或简表。
用法：
  python scripts/readonly_cli.py topics --account default
  python scripts/readonly_cli.py jobs --limit 5 --json
  python scripts/readonly_cli.py calendar --account default
  python scripts/readonly_cli.py metrics --job 16
  python scripts/readonly_cli.py usage --days 30
"""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.db import connect  # noqa: E402


def _rows(sql: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    with connect() as conn:
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute(sql, params).fetchall()]


def topics(account: str, limit: int) -> list[dict[str, Any]]:
    return _rows(
        """
        SELECT id, title, status, score, account_id, created_at
        FROM topic_cards WHERE account_id = ?
        ORDER BY id DESC LIMIT ?
        """,
        (account, limit),
    )


def jobs(account: str, limit: int) -> list[dict[str, Any]]:
    return _rows(
        """
        SELECT id, selected_title, status, account_id, created_at, updated_at
        FROM content_jobs WHERE account_id = ?
        ORDER BY id DESC LIMIT ?
        """,
        (account, limit),
    )


def calendar(account: str) -> list[dict[str, Any]]:
    return _rows(
        """
        SELECT c.id, c.job_id, c.planned_at, c.status, c.channel, c.note,
               c.reminded_at, j.selected_title
        FROM content_calendar c
        LEFT JOIN content_jobs j ON j.id = c.job_id AND j.account_id = c.account_id
        WHERE c.account_id = ? ORDER BY c.planned_at
        """,
        (account,),
    )


def metrics(job_id: int) -> list[dict[str, Any]]:
    return _rows(
        """
        SELECT job_id, window_hours, views, likes, collects, comments, shares,
               title, hook, source, captured_at
        FROM note_metrics WHERE job_id = ? ORDER BY window_hours
        """,
        (job_id,),
    )


def usage(account: str, days: int) -> list[dict[str, Any]]:
    return _rows(
        """
        SELECT provider, model, operation, COUNT(*) AS events,
               COALESCE(SUM(images), 0) AS images,
               COALESCE(SUM(tokens_in), 0) AS tokens_in,
               COALESCE(SUM(tokens_out), 0) AS tokens_out,
               COALESCE(SUM(latency_ms), 0) AS latency_ms,
               SUM(cost_micros) AS cost_micros
        FROM usage_events
        WHERE account_id = ? AND created_at >= datetime('now', ?)
        GROUP BY provider, model, operation ORDER BY events DESC
        """,
        (account, f"-{max(1, int(days))} days"),
    )


def _print_rows(rows: list[dict[str, Any]], json_mode: bool) -> None:
    if json_mode:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return
    if not rows:
        print("（无数据）")
        return
    keys = list(rows[0].keys())
    print("\t".join(keys))
    for row in rows:
        print("\t".join("" if row.get(key) is None else str(row.get(key)) for key in keys))


def main() -> int:
    parser = argparse.ArgumentParser(description="即创只读查询 CLI（不发布、不写库）")
    parser.add_argument("--json", action="store_true", help="JSON 输出")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("topics", help="选题卡")
    p.add_argument("--account", default="default")
    p.add_argument("--limit", type=int, default=20)

    p = sub.add_parser("jobs", help="内容任务")
    p.add_argument("--account", default="default")
    p.add_argument("--limit", type=int, default=20)

    p = sub.add_parser("calendar", help="内容日历")
    p.add_argument("--account", default="default")

    p = sub.add_parser("metrics", help="单篇指标")
    p.add_argument("--job", type=int, required=True)

    p = sub.add_parser("usage", help="成本/用量")
    p.add_argument("--account", default="default")
    p.add_argument("--days", type=int, default=30)

    argv = sys.argv[1:]
    json_mode = "--json" in argv
    if json_mode:
        argv.remove("--json")
    args = parser.parse_args(argv)
    json_mode = json_mode or bool(getattr(args, "json", False))
    if args.command == "topics":
        rows = topics(args.account, max(1, min(args.limit, 200)))
    elif args.command == "jobs":
        rows = jobs(args.account, max(1, min(args.limit, 200)))
    elif args.command == "calendar":
        rows = calendar(args.account)
    elif args.command == "metrics":
        rows = metrics(args.job)
    else:
        rows = usage(args.account, args.days)
    _print_rows(rows, json_mode)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
