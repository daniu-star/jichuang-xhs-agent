"""从备份恢复数据库，并执行恢复演练校验（P0-04、P1-09、任务 V2-0-03）。

默认行为是「恢复演练」：把备份集合恢复到系统临时目录，校验完整性、schema
版本与关键表行数，再用 ``app.db.init_db`` 验证服务能在恢复后的库上启动，
最后保留目录供人工核对（``--cleanup`` 可清理）。

用法：
    python scripts\\restore_db.py --backup data\\backups\\20261104-120000 --json
    python scripts\\restore_db.py --backup <备份目录> --target-dir <目录> --force
    python scripts\\restore_db.py --backup <备份目录> --dry-run

退出码：
    0  恢复/演练成功，或 --dry-run 计划输出
    1  恢复或校验失败（目标目录保留现场，便于排查）
    2  参数错误：备份目录不存在、缺少数据库文件、目标已存在且未加 --force

安全约束：
- 恢复前先校验备份集合，校验失败不覆盖目标；
- 显式 ``--target-dir`` 覆盖已有数据库必须加 ``--force``；
- 显式目标默认不执行 init_db（避免恢复动作顺带迁移生产库）；
  演练到临时目录时默认执行 init_db，证明服务可以启动。
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from backup_db import (  # noqa: E402 - 复用同目录备份实现
    DB_NAME,
    MANIFEST_NAME,
    configure_stdio,
    copy_database_set,
    verify_backup_dir,
    verify_database_set,
)

TOOL = "restore_db"
FORMAT = "jichuang.restore/1"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_manifest(backup_dir: Path) -> dict[str, Any] | None:
    manifest_path = backup_dir / MANIFEST_NAME
    if not manifest_path.is_file():
        return None
    try:
        return json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def _required_tables() -> tuple[str, ...]:
    """关键表清单来自 app.db；导入失败时退化为空清单，仅做全表比对。"""
    try:
        from app.db import REQUIRED_TABLES

        return tuple(REQUIRED_TABLES)
    except Exception:  # noqa: BLE001 - 恢复不应因诊断模块导入失败而中断  # broad-except: 边界层，恢复工具边界：诊断模块导入失败时退化为空清单，不做全表比对
        return ()


def _compare_counts(
    expected: dict[str, int],
    actual: dict[str, int],
    key_tables: tuple[str, ...],
) -> dict[str, Any]:
    missing_tables = sorted(set(expected) - set(actual))
    added_tables = sorted(set(actual) - set(expected))
    changed = [
        {"table": table, "expected": count, "actual": actual.get(table)}
        for table, count in expected.items()
        if table in actual and actual[table] != count
    ]
    key_mismatch = [
        {"table": table, "expected": expected.get(table), "actual": actual.get(table)}
        for table in key_tables
        if table in expected and actual.get(table) != expected[table]
    ]
    return {
        "missing_tables": missing_tables,
        "added_tables": added_tables,
        "changed_tables": changed,
        "key_tables": list(key_tables),
        "key_mismatch": key_mismatch,
        "ok": not missing_tables and not changed and not key_mismatch,
    }


def _run_init_check(target_dir: Path) -> dict[str, Any]:
    """在独立子进程里用 app.db.init_db 验证恢复后的库可启动。

    独立进程可以避免污染当前诊断进程里已固化的 settings；环境变量只指向恢复副本。
    """
    code = (
        "from app.db import init_db, schema_version; "
        "init_db(); "
        "print(schema_version()['current'])"
    )
    env = os.environ.copy()
    env["JICHUANG_DATA_DIR"] = str(target_dir)
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    existing = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = (
        f"{ROOT}{os.pathsep}{existing}" if existing else str(ROOT)
    )
    try:
        completed = subprocess.run(
            [sys.executable, "-c", code],
            cwd=str(ROOT),
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=180,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return {
            "ok": False,
            "error": f"{type(exc).__name__}: {exc}",
            "exit_code": None,
            "schema_version": None,
        }
    stdout = (completed.stdout or "").strip()
    version: int | None = None
    if stdout:
        try:
            version = int(stdout.splitlines()[-1])
        except ValueError:
            version = None
    return {
        "ok": completed.returncode == 0 and version is not None,
        "exit_code": completed.returncode,
        "schema_version": version,
        "stdout": stdout[-2000:],
        "stderr": (completed.stderr or "").strip()[-2000:],
        "error": None,
    }


def _resolve_target_dir(args: argparse.Namespace) -> tuple[Path, bool]:
    """返回（目标目录, 是否临时演练）。"""
    if args.target_dir:
        return Path(args.target_dir).expanduser().resolve(), False
    return Path(tempfile.mkdtemp(prefix="jichuang-restore-drill-")), True


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="从备份恢复即创数据库并校验（默认演练到临时目录）",
        epilog=(
            "示例：python scripts\\restore_db.py --backup data\\backups\\20261104-120000 --json；"
            "覆盖已有库：--target-dir data --force"
        ),
    )
    parser.add_argument(
        "--backup", required=True, help="备份目录（包含 jichuang.db 与 manifest.json）"
    )
    parser.add_argument(
        "--target-dir",
        default="",
        help="恢复目标目录，默认创建系统临时目录做演练",
    )
    parser.add_argument(
        "--force", action="store_true", help="目标已有数据库时允许覆盖"
    )
    parser.add_argument(
        "--dry-run", action="store_true", help="只校验备份并输出计划，不复制文件"
    )
    parser.add_argument(
        "--verify-init",
        action="store_true",
        help="强制用 init_db 子进程验证恢复后的库可启动",
    )
    parser.add_argument(
        "--skip-verify-init",
        action="store_true",
        help="跳过 init_db 启动验证（只做完整性/行数校验）",
    )
    parser.add_argument(
        "--cleanup", action="store_true", help="演练成功后删除临时目录"
    )
    parser.add_argument("--json", action="store_true", help="只输出 UTF-8 JSON")
    return parser


def _print_human(payload: dict[str, Any]) -> None:
    print(f"[信息] 备份目录：{payload['backup']['dir']}")
    print(
        f"[信息] 目标目录：{payload['target']['dir']}"
        f"（{'演练' if payload['target']['drill'] else '显式恢复'}）"
    )
    status = payload["status"]
    if status == "planned":
        print("[正常] dry-run：备份校验通过，未复制任何文件")
    elif status == "ok":
        restored = payload["restored"]
        verification = restored["verification"]
        print(
            f"[正常] 恢复完成：integrity={verification['integrity']}，"
            f"foreign_key_check={verification['foreign_key_violations']} 条违规，"
            f"schema_version={verification['schema_version']}"
        )
        compare = restored.get("compare") or {}
        print(
            "[正常] 行数比对："
            f"{len(compare.get('key_tables', []))} 张关键表"
            f"{'全部一致' if compare.get('ok') else '存在差异'}"
        )
        init_check = payload.get("init_check")
        if init_check:
            if init_check.get("ok"):
                print(
                    f"[正常] init_db 启动验证通过：schema_version="
                    f"{init_check.get('schema_version')}"
                )
            else:
                print(f"[错误] init_db 启动验证失败：{init_check.get('error') or init_check}")
    else:
        print(f"[错误] 恢复未完成：{payload.get('error') or status}")
    for action in payload.get("next_actions", []):
        print(f"[下一步] {action}")


def main(argv: list[str] | None = None) -> int:
    configure_stdio()
    args = _build_parser().parse_args(argv)
    started = utc_now()
    start = time.perf_counter()
    backup_dir = Path(args.backup).expanduser().resolve()
    backup_db = backup_dir / DB_NAME
    payload: dict[str, Any] = {
        "tool": TOOL,
        "format": FORMAT,
        "generated_at": utc_now(),
        "started_at": started,
        "finished_at": None,
        "mode": "drill",
        "backup": {
            "dir": str(backup_dir),
            "manifest": None,
            "verification": None,
        },
        "target": {"dir": None, "database": None, "drill": None},
        "restored": None,
        "init_check": None,
        "status": "failed",
        "error": None,
        "next_actions": [],
    }

    def _finish(code: int) -> int:
        payload["finished_at"] = utc_now()
        payload["duration_ms"] = int((time.perf_counter() - start) * 1000)
        if args.json:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            _print_human(payload)
        return code

    if not backup_dir.is_dir() or not backup_db.is_file():
        payload["error"] = f"备份目录或数据库文件不存在：{backup_db}"
        payload["next_actions"] = [
            "列出可用备份：python scripts\\backup_db.py --help；备份默认写入 data\\backups",
            "确认 --backup 指向包含 jichuang.db 的备份目录",
        ]
        return _finish(2)

    payload["backup"]["manifest"] = _read_manifest(backup_dir)
    verification = verify_backup_dir(backup_dir)
    payload["backup"]["verification"] = verification
    if verification["status"] != "ok":
        payload["error"] = (
            "备份集合校验失败：" + (verification.get("error") or str(verification))
        )
        payload["status"] = "failed"
        payload["next_actions"] = [
            "该备份不可用，请选择其它备份目录",
            "如需继续排查，请复制备份文件后用 sqlite3 打开检查",
        ]
        return _finish(1)

    target_dir, drill = _resolve_target_dir(args)
    target_db = target_dir / DB_NAME
    payload["target"] = {
        "dir": str(target_dir),
        "database": str(target_db),
        "drill": drill,
    }
    payload["mode"] = "dry-run" if args.dry_run else ("drill" if drill else "restore")

    if args.dry_run:
        payload["status"] = "planned"
        payload["next_actions"] = [
            "去掉 --dry-run 执行实际恢复",
            "恢复演练默认写入系统临时目录；正式恢复请显式指定 --target-dir 并确认服务已停止",
        ]
        return _finish(0)

    if target_db.exists() and not args.force:
        payload["error"] = f"目标数据库已存在：{target_db}（如需覆盖请加 --force）"
        payload["next_actions"] = [
            "先停止应用再恢复，避免覆盖正在写入的数据库",
            "确认无误后重试：--force；或改用默认临时目录做演练",
        ]
        return _finish(2)

    try:
        files = copy_database_set(backup_db, target_dir)
    except OSError as exc:
        payload["error"] = f"复制备份文件失败：{type(exc).__name__}: {exc}"
        payload["next_actions"] = [
            "检查目标目录写权限与磁盘空间后重试",
            f"演练目录：{target_dir}",
        ]
        return _finish(1)

    restored = verify_database_set(target_db)
    manifest = payload["backup"]["manifest"] or {}
    expected_counts = manifest.get("table_counts") or {}
    compare = None
    if expected_counts:
        key_tables = _required_tables()
        compare = _compare_counts(expected_counts, restored["table_counts"], key_tables)
    restored_payload = {
        "files": files,
        "verification": {
            key: value
            for key, value in restored.items()
            if key != "table_counts"
        },
        "compare": compare,
    }
    payload["restored"] = restored_payload

    verify_init = True
    if args.skip_verify_init:
        verify_init = False
    elif args.verify_init:
        verify_init = True
    elif not drill:
        # 显式目标目录默认只做只读校验，避免恢复动作顺带迁移目标库
        verify_init = False
    if verify_init:
        payload["init_check"] = _run_init_check(target_dir)

    healthy = restored["status"] == "ok"
    if compare is not None and not compare["ok"]:
        healthy = False
        payload["error"] = "恢复后的表行数与备份 manifest 不一致"
    if payload["init_check"] is not None and not payload["init_check"]["ok"]:
        healthy = False
        payload["error"] = (
            payload["error"] or "恢复后的数据库无法通过 init_db 启动验证"
        )

    payload["status"] = "ok" if healthy else "failed"
    if healthy:
        if args.cleanup and drill:
            shutil.rmtree(target_dir, ignore_errors=True)
            payload["next_actions"] = [
                "恢复演练通过，临时目录已清理",
                "每周至少执行一次恢复演练：python scripts\\restore_db.py --backup <备份目录> --json",
            ]
        else:
            payload["next_actions"] = [
                f"演练目录保留供核对：{target_dir}",
                "正式恢复：停止服务后执行 --target-dir data --force",
                "每周至少执行一次恢复演练，确认备份可用",
            ]
    else:
        payload["next_actions"] = [
            f"恢复现场保留在：{target_dir}",
            "检查备份是否来自同一数据库实例、恢复期间是否有写入",
            "必要时改用更早的备份重新恢复",
        ]
    return _finish(0 if healthy else 1)


if __name__ == "__main__":
    raise SystemExit(main())
