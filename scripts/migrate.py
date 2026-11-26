"""显式数据库迁移入口（P0-04、任务 V2-0-03）。

应用启动不再是唯一的迁移入口。本命令提供：

- ``--check``：只读比较代码里的 ``SCHEMA_VERSION`` 与库内 ``schema_migrations``
  的最大版本，不写入、不备份；
- 默认执行迁移：迁移前自动备份（db + wal + shm），迁移后再次备份，并校验
  schema 版本、``PRAGMA integrity_check``、``PRAGMA foreign_key_check`` 与
  迁移前后表行数（历史业务表不得丢行）。

用法：
    python scripts\\migrate.py --check [--json] [--db PATH]
    python scripts\\migrate.py [--json] [--db PATH] [--backup-root DIR]

退出码：
    0  迁移完成，或数据库已是最新（``--check`` 时为无需迁移）
    1  迁移/校验/备份失败（迁移前备份会保留，数据库不会被重建）
    2  数据库不存在、无法读取或参数错误
    3  ``--check`` 检出待迁移（用于部署门禁）

真实库默认路径来自 ``app.config.settings.app_db``；显式传 ``--db`` 时只影响本次
命令的数据目录，不会修改 ``.env``。
"""
from __future__ import annotations

import argparse
import json
import os
import sqlite3
import sys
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

from backup_db import (  # noqa: E402 - 复用同目录备份实现，避免两套复制逻辑
    configure_stdio,
    create_backup,
)

TOOL = "migrate"
FORMAT = "jichuang.migrate/1"
# 这些表由迁移过程本身维护，不参与「行数不得减少」的业务数据对比。
INTERNAL_TABLES = frozenset({"schema_migrations"})


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _connect_readonly(db_path: Path) -> sqlite3.Connection:
    """只读打开数据库，避免 --check 与迁移前检查写入数据库文件。"""
    uri = f"file:{db_path.resolve().as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True, timeout=15)
    conn.row_factory = sqlite3.Row
    return conn


def _table_counts(conn: sqlite3.Connection) -> dict[str, int]:
    names = [
        str(row[0])
        for row in conn.execute(
            "SELECT name FROM sqlite_master"
            " WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        ).fetchall()
    ]
    counts: dict[str, int] = {}
    for name in names:
        quoted = name.replace('"', '""')
        counts[name] = int(
            conn.execute(f'SELECT count(*) FROM "{quoted}"').fetchone()[0]
        )
    return counts


def read_database_state(db_path: Path) -> dict[str, Any]:
    """读取库内版本、迁移记录、行数与完整性状态（只读）。"""
    state: dict[str, Any] = {
        "status": "ok",
        "database": str(db_path.resolve()),
        "schema_version": None,
        "applied": [],
        "table_counts": {},
        "integrity": None,
        "foreign_key_violations": None,
        "error": None,
    }
    if not db_path.is_file():
        state["status"] = "missing"
        state["error"] = f"数据库文件不存在：{db_path}"
        return state
    try:
        conn = _connect_readonly(db_path)
        try:
            exists = conn.execute(
                "SELECT name FROM sqlite_master"
                " WHERE type='table' AND name='schema_migrations'"
            ).fetchone()
            if exists:
                rows = conn.execute(
                    "SELECT version, name, applied_at FROM schema_migrations"
                    " ORDER BY version"
                ).fetchall()
                state["applied"] = [
                    {
                        "version": int(row["version"]),
                        "name": row["name"],
                        "applied_at": row["applied_at"],
                    }
                    for row in rows
                ]
                state["schema_version"] = max(
                    (item["version"] for item in state["applied"]), default=None
                )
            state["table_counts"] = _table_counts(conn)
            state["integrity"] = str(
                conn.execute("PRAGMA integrity_check").fetchone()[0]
            )
            state["foreign_key_violations"] = len(
                conn.execute("PRAGMA foreign_key_check").fetchall()
            )
        finally:
            conn.close()
    except sqlite3.Error as exc:
        state["status"] = "invalid"
        state["error"] = f"{type(exc).__name__}: {exc}"
    return state


def _configure_data_dir(db_path: Path | None) -> None:
    """让 app.config 使用 --db 所在目录；必须在 import app.* 之前调用。"""
    if db_path is not None:
        os.environ["JICHUANG_DATA_DIR"] = str(db_path.parent.resolve())


def _load_app_db() -> Any:
    from app.db import SCHEMA_VERSION, init_db

    return SCHEMA_VERSION, init_db


def resolve_database_path(args: argparse.Namespace) -> Path:
    if args.db:
        return Path(args.db).expanduser().resolve()
    from app.config import settings

    return settings.app_db


def resolve_backup_root(args: argparse.Namespace, db_path: Path) -> Path:
    if args.backup_root:
        return Path(args.backup_root).expanduser().resolve()
    return db_path.parent / "backups"


def _digest_state(state: dict[str, Any]) -> dict[str, Any]:
    """精简状态，避免把完整行数清单重复塞进多个 JSON 字段。"""
    return {
        "schema_version": state.get("schema_version"),
        "integrity": state.get("integrity"),
        "foreign_key_violations": state.get("foreign_key_violations"),
        "tables": len(state.get("table_counts") or {}),
        "status": state.get("status"),
    }


def check_only(db_path: Path, target: int) -> tuple[int, dict[str, Any]]:
    """只读比较版本；返回（退出码, 报告）。"""
    started = utc_now()
    state = read_database_state(db_path)
    payload: dict[str, Any] = {
        "tool": TOOL,
        "format": FORMAT,
        "mode": "check",
        "generated_at": utc_now(),
        "started_at": started,
        "database": str(db_path),
        "schema": {
            "current": state["schema_version"],
            "target": target,
            "applied": state["applied"],
        },
        "pending": None,
        "status": "unknown",
        "error": state["error"],
        "next_actions": [],
    }
    if state["status"] == "missing":
        payload["status"] = "missing"
        payload["pending"] = True
        payload["next_actions"] = [
            "数据库尚未创建：首次启动服务会自动建库，或执行 python scripts\\migrate.py 完成初始化",
        ]
        return 2, payload
    if state["status"] == "invalid":
        payload["status"] = "invalid"
        payload["pending"] = None
        payload["next_actions"] = [
            "数据库无法读取，请检查文件权限或从备份恢复：python scripts\\restore_db.py --backup <备份目录>",
            "运行 python scripts\\doctor.py --json 查看环境诊断",
        ]
        return 2, payload

    current = state["schema_version"]
    if current is None:
        # 旧库没有 schema_migrations：init_db 会幂等补齐并重放迁移。
        pending = True
    else:
        pending = current < target
    payload["pending"] = pending
    if current is not None and current > target:
        payload["status"] = "ahead"
        payload["next_actions"] = [
            f"库内版本 {current} 高于代码目标 {target}：可能使用了更新的代码或回滚了版本，请人工确认后再操作",
        ]
        return 2, payload
    if pending:
        payload["status"] = "pending"
        payload["next_actions"] = [
            "执行迁移：python scripts\\migrate.py（会自动备份 db + wal + shm）",
        ]
        return 3, payload
    payload["status"] = "current"
    payload["next_actions"] = ["数据库已是最新版本，无需迁移"]
    return 0, payload


def _compare_counts(
    before: dict[str, int], after: dict[str, int]
) -> dict[str, Any]:
    """迁移只允许新增表/新增列，历史表行数不得减少。"""
    business_before = {
        table: count
        for table, count in before.items()
        if table not in INTERNAL_TABLES
    }
    business_after = {
        table: count
        for table, count in after.items()
        if table not in INTERNAL_TABLES
    }
    missing_tables = sorted(set(business_before) - set(business_after))
    added_tables = sorted(set(business_after) - set(business_before))
    changed = [
        {
            "table": table,
            "before": count,
            "after": business_after[table],
        }
        for table, count in business_before.items()
        if table in business_after and business_after[table] != count
    ]
    return {
        "missing_tables": missing_tables,
        "added_tables": added_tables,
        "changed_tables": changed,
        "data_loss": bool(missing_tables or changed),
        "before": business_before,
        "after": business_after,
    }


def run_migration(args: argparse.Namespace) -> tuple[int, dict[str, Any]]:
    db_path = resolve_database_path(args)
    _configure_data_dir(db_path if args.db else None)
    backup_root = resolve_backup_root(args, db_path)
    target, init_db = _load_app_db()
    started = utc_now()
    payload: dict[str, Any] = {
        "tool": TOOL,
        "format": FORMAT,
        "mode": "migrate",
        "generated_at": utc_now(),
        "started_at": started,
        "finished_at": None,
        "database": str(db_path),
        "backup_root": str(backup_root),
        "schema": {"target": target, "before": None, "after": None},
        "backup": {"pre": None, "post": None},
        "verification": {
            "schema_version_ok": False,
            "integrity_ok": False,
            "foreign_key_ok": False,
            "data_loss": False,
            "tables": {},
        },
        "status": "failed",
        "error": None,
        "next_actions": [],
    }

    if not db_path.is_file():
        payload["status"] = "missing"
        payload["error"] = f"数据库文件不存在：{db_path}"
        payload["next_actions"] = [
            "首次使用先启动服务建库，或运行 python scripts\\doctor.py --json 确认数据目录",
            "确认 --db 路径指向 data\\jichuang.db",
        ]
        payload["finished_at"] = utc_now()
        return 2, payload

    before = read_database_state(db_path)
    payload["schema"]["before"] = _digest_state(before)
    if before["status"] == "invalid":
        payload["status"] = "invalid"
        payload["error"] = before["error"]
        payload["next_actions"] = [
            "数据库无法读取：请从备份恢复 python scripts\\restore_db.py --backup <备份目录>",
        ]
        payload["finished_at"] = utc_now()
        return 2, payload

    current = before["schema_version"]
    if current is not None and current == target:
        payload["status"] = "current"
        payload["schema"]["after"] = _digest_state(before)
        payload["verification"]["schema_version_ok"] = True
        payload["verification"]["integrity_ok"] = before["integrity"] == "ok"
        payload["verification"]["foreign_key_ok"] = (
            before["foreign_key_violations"] == 0
        )
        payload["next_actions"] = ["数据库已是最新版本，无需迁移"]
        payload["finished_at"] = utc_now()
        return 0, payload

    # 1) 迁移前备份：任何后续失败都保留原始文件
    try:
        pre_backup = create_backup(db_path, backup_root, label="pre-migrate")
    except (OSError, sqlite3.Error) as exc:
        payload["error"] = f"迁移前备份失败：{type(exc).__name__}: {exc}"
        payload["next_actions"] = [
            "检查磁盘空间与 data/backups 目录权限后重试",
            "迁移前备份失败时不会执行迁移，数据库保持原状",
        ]
        payload["finished_at"] = utc_now()
        return 1, payload
    payload["backup"]["pre"] = pre_backup
    if pre_backup["verification"]["status"] != "ok":
        payload["error"] = (
            "迁移前备份校验失败，已停止迁移："
            f"{pre_backup['verification'].get('error') or pre_backup['verification']}"
        )
        payload["status"] = "aborted"
        payload["next_actions"] = [
            f"迁移前备份保留在：{pre_backup['backup_dir']}",
            "请先停止应用写入并修复数据库，或从更早备份恢复后再迁移",
            "数据库未被重建或删除，可继续以只读方式排查",
        ]
        payload["finished_at"] = utc_now()
        return 1, payload

    # 2) 执行迁移：app.db.init_db 事务失败会抛错，数据库文件保留不重建
    try:
        init_db()
    except Exception as exc:  # noqa: BLE001 - 迁移失败要转成可读诊断并保留原库  # broad-except: 边界层，迁移工具边界：失败转入 payload 诊断并保留原库
        payload["error"] = f"迁移失败：{type(exc).__name__}: {exc}"
        payload["status"] = "failed"
        payload["next_actions"] = [
            f"迁移前备份：{pre_backup['backup_dir']}（可用 restore_db.py 恢复）",
            "数据库文件未被删除；修复失败原因后重试 python scripts\\migrate.py",
            "运行 python scripts\\doctor.py --json 查看环境诊断",
        ]
        payload["finished_at"] = utc_now()
        return 1, payload

    # 3) 迁移后校验与备份
    after = read_database_state(db_path)
    payload["schema"]["after"] = _digest_state(after)
    try:
        post_backup = create_backup(db_path, backup_root, label="post-migrate")
    except (OSError, sqlite3.Error) as exc:
        post_backup = None
        payload["error"] = f"迁移已完成，但迁移后备份失败：{type(exc).__name__}: {exc}"
    payload["backup"]["post"] = post_backup

    comparison = _compare_counts(before["table_counts"], after["table_counts"])
    payload["verification"]["tables"] = comparison
    payload["verification"]["schema_version_ok"] = (
        after["schema_version"] == target
    )
    payload["verification"]["integrity_ok"] = after["integrity"] == "ok"
    payload["verification"]["foreign_key_ok"] = (
        after["foreign_key_violations"] == 0
    )
    payload["verification"]["data_loss"] = comparison["data_loss"]

    healthy = (
        payload["verification"]["schema_version_ok"]
        and payload["verification"]["integrity_ok"]
        and payload["verification"]["foreign_key_ok"]
        and not payload["verification"]["data_loss"]
        and post_backup is not None
    )
    payload["status"] = "ok" if healthy else "failed"
    if not healthy and not payload["error"]:
        failed_items: list[str] = []
        if not payload["verification"]["schema_version_ok"]:
            failed_items.append(
                f"schema_version={after['schema_version']} 未达到目标 {target}"
            )
        if not payload["verification"]["integrity_ok"]:
            failed_items.append(f"integrity_check={after['integrity']}")
        if not payload["verification"]["foreign_key_ok"]:
            failed_items.append(
                f"foreign_key_check 有 {after['foreign_key_violations']} 条违规"
            )
        if payload["verification"]["data_loss"]:
            failed_items.append("历史业务表行数发生变化")
        payload["error"] = "迁移后校验未通过：" + "；".join(failed_items)
    if healthy:
        payload["next_actions"] = [
            "启动服务：scripts\\start.ps1（启动时 init_db 幂等，不会重复迁移）",
            "备份目录：data\\backups（保留最近 7 天），恢复演练：python scripts\\restore_db.py --backup <备份目录>",
            "执行 python scripts\\migrate.py --check 确认版本已到目标",
        ]
    elif post_backup is None:
        payload["next_actions"].extend(
            [
                "手动备份：python scripts\\backup_db.py --json",
                "确认磁盘空间后重试迁移后备份",
            ]
        )
    else:
        payload["next_actions"].extend(
            [
                f"迁移前备份：{pre_backup['backup_dir']}",
                f"迁移后备份：{post_backup['backup_dir'] if post_backup else '无'}",
                "校验未通过时禁止启动真实采集/发布，先人工核对差异",
            ]
        )
    payload["finished_at"] = utc_now()
    return 0 if healthy else 1, payload


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="即创数据库显式迁移（迁移前后自动备份并校验）",
        epilog=(
            "示例：python scripts\\migrate.py --check --json；"
            "python scripts\\migrate.py --db data\\jichuang.db --json"
        ),
    )
    parser.add_argument("--db", default="", help="数据库路径，默认 app.config 的 data/jichuang.db")
    parser.add_argument(
        "--backup-root", default="", help="备份根目录，默认数据库同级的 backups/"
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="只读比较版本；待迁移时退出码为 3",
    )
    parser.add_argument("--json", action="store_true", help="只输出 UTF-8 JSON")
    return parser


def _print_human(payload: dict[str, Any], exit_code: int) -> None:
    mode = payload.get("mode")
    if mode == "check":
        schema = payload.get("schema", {})
        print(f"[信息] 数据库：{payload.get('database')}")
        print(
            f"[信息] schema_version 当前={schema.get('current')}，"
            f"目标={schema.get('target')}"
        )
        if payload["status"] == "current":
            print("[正常] 数据库已是最新版本，无需迁移")
        elif payload["status"] == "pending":
            print("[警告] 检出待迁移：请执行 python scripts\\migrate.py")
        else:
            print(f"[错误] 检查失败：{payload.get('error') or payload['status']}")
    else:
        schema = payload.get("schema", {})
        before = schema.get("before") or {}
        after = schema.get("after") or {}
        print(f"[信息] 数据库：{payload.get('database')}")
        print(
            f"[信息] schema_version：{before.get('schema_version')} -> "
            f"{after.get('schema_version')}（目标 {schema.get('target')}）"
        )
        pre = payload.get("backup", {}).get("pre")
        if pre:
            print(f"[正常] 迁移前备份：{pre['backup_dir']}")
        if payload["status"] == "current":
            print("[正常] 数据库已是最新版本，无需迁移")
        elif payload["status"] == "ok":
            verification = payload["verification"]
            print(
                "[正常] 迁移完成：integrity="
                f"{after.get('integrity')}，foreign_key_check="
                f"{after.get('foreign_key_violations')} 条违规"
            )
            tables = verification.get("tables", {})
            print(
                "[正常] 历史表行数无变化："
                f"对比 {len(tables.get('before', {}))} 张表，"
                f"新增 {len(tables.get('added_tables', []))} 张表"
            )
            post = payload.get("backup", {}).get("post")
            if post:
                print(f"[正常] 迁移后备份：{post['backup_dir']}")
        else:
            print(f"[错误] 迁移未成功：{payload.get('error') or payload['status']}")
            verification = payload.get("verification", {})
            if verification.get("tables", {}).get("data_loss"):
                print("[错误] 检测到历史表行数变化，禁止继续使用该库做真实运营")
    for action in payload.get("next_actions", []):
        print(f"[下一步] {action}")


def main(argv: list[str] | None = None) -> int:
    configure_stdio()
    parser = _build_parser()
    args = parser.parse_args(argv)
    start = time.perf_counter()
    target = None
    try:
        if args.check:
            db_path = resolve_database_path(args)
            _configure_data_dir(db_path if args.db else None)
            from app.db import SCHEMA_VERSION

            target = SCHEMA_VERSION
            exit_code, payload = check_only(db_path, target)
        else:
            exit_code, payload = run_migration(args)
    except Exception as exc:  # noqa: BLE001 - 顶层兜底：任何异常都要给出 JSON 与退出码  # broad-except: 边界层，迁移工具顶层兜底：任何异常转 JSON + 退出码
        payload = {
            "tool": TOOL,
            "format": FORMAT,
            "status": "error",
            "error": f"{type(exc).__name__}: {exc}",
            "next_actions": [
                "运行 python scripts\\doctor.py --json 查看环境诊断",
                "检查 --db / --backup-root 参数后重试",
            ],
        }
        exit_code = 2
    payload["duration_ms"] = int((time.perf_counter() - start) * 1000)
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        _print_human(payload, exit_code)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
