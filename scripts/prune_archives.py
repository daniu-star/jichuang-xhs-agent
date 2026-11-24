"""手工/计划任务入口：清理诊断归档（launch_errors 与 publish-*.out/.err.log）。

默认是 dry-run，只统计不改盘；`--apply` 才真正删除。
会话目录（data/publish_sessions）与数据库不在清理范围内。

用法：
    python scripts/prune_archives.py            # dry-run，看会删多少个
    python scripts/prune_archives.py --apply    # 真正清理
    python scripts/prune_archives.py --apply --max-files 100 --max-age-days 14

退出码：0=正常（含没东西可删），1=清理过程中有文件删除失败。
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.services import archive_retention  # noqa: E402 - 必须先补 sys.path


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="清理 launch_errors 与 publish-*.log 归档")
    parser.add_argument("--apply", action="store_true", help="真正删除（默认 dry-run）")
    parser.add_argument(
        "--max-files",
        type=int,
        default=archive_retention.DEFAULT_MAX_FILES,
        help=f"每个目录保留的文件数上限（默认 {archive_retention.DEFAULT_MAX_FILES}）",
    )
    parser.add_argument(
        "--max-age-days",
        type=int,
        default=archive_retention.DEFAULT_MAX_AGE_DAYS,
        help=f"文件最大保留天数（默认 {archive_retention.DEFAULT_MAX_AGE_DAYS}）",
    )
    parser.add_argument("--json", action="store_true", help="以 JSON 输出结果")
    return parser.parse_args(argv)


def _describe(result: dict[str, object]) -> str:
    return (
        f"{result.get('directory')}：扫描 {result.get('scanned')} 个，"
        f"删除 {result.get('deleted')} 个，保留 {result.get('kept')} 个，"
        f"失败 {result.get('errors')} 个（上限 {result.get('limit_files')} 个 / "
        f"{result.get('limit_days')} 天）"
    )


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    if args.max_files < 0 or args.max_age_days < 0:
        print("[错误] --max-files 与 --max-age-days 不能为负数")
        return 2

    if args.apply:
        summary = archive_retention.prune_all(
            max_files=args.max_files, max_age_days=args.max_age_days
        )
    else:
        # dry-run 用同一套判定，但把删除动作换成计数，避免误删
        from app.config import settings

        results = [
            archive_retention.prune_directory(
                archive_retention._logs_dir(settings) / "launch_errors",  # noqa: SLF001
                patterns=archive_retention.LAUNCH_ERROR_PATTERNS,
                max_files=args.max_files,
                max_age_days=args.max_age_days,
                dry_run=True,
            ),
            archive_retention.prune_directory(
                archive_retention._logs_dir(settings),  # noqa: SLF001
                patterns=archive_retention.PUBLISH_LOG_PATTERNS,
                max_files=args.max_files,
                max_age_days=args.max_age_days,
                dry_run=True,
            ),
        ]
        summary = {
            "ok": True,
            "results": results,
            "deleted": sum(int(item["deleted"]) for item in results),
            "errors": sum(int(item["errors"]) for item in results),
        }

    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        mode = "清理" if args.apply else "试运行（未删除，加 --apply 执行）"
        print(f"[归档清理] {mode}")
        for item in summary["results"]:
            print(f"[归档清理] {_describe(item)}")
        print(f"[归档清理] 合计删除 {summary['deleted']} 个，失败 {summary['errors']} 个")
    return 0 if summary["errors"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())