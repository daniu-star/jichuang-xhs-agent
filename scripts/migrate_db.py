#!/usr/bin/env python
"""显式执行数据库结构迁移（v<current> → v<target>）。

什么时候需要它：`scripts/preflight.py --block-on-fail` 报
「数据库 v28 低于代码 v29：请先执行 scripts/migrate_db.py 完成迁移」时。

正常情况下服务启动会经 `app.db.init_db()` 自动迁移；本脚本给「停服后先单独
迁移并确认结果」的操作者一条真正可执行的命令，也便于在启动失败时把迁移与
启动两件事分开排查。

安全性：迁移前 `app.db.pre_migration_backup()` 会把库文件（含 -wal/-shm）复制到
`data/backups/pre-migration-<UTC 时间戳>/`；备份失败会中止迁移，库保持原样。

用法：

    python scripts/migrate_db.py            # 执行迁移
    python scripts/migrate_db.py --check    # 只检查，不改库

只读保证：`--check` 走 SQLite URI 只读打开（`mode=ro`，必要时 `immutable=1`）并设
`PRAGMA query_only=1`，不建库文件、不切换日志模式、不写任何字节；库文件缺失时直接
判定「尚未初始化」。数据目录也不存在时同样不创建。反过来，若数据库既不能以只读方式
打开（例如 WAL 库缺少 -shm 且 immutable 不适用），脚本会报错退出 2，而不是悄悄退回
可写连接。

退出码：

    0  已是最新版本，或迁移成功后达到目标版本
    2  迁移失败 / 迁移后仍落后 / 库版本高于代码（拒绝降级）/ 无法只读读取版本
"""

from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import db  # noqa: E402
from app.config import settings  # noqa: E402


def _read_only_version(path: Path) -> dict:
    """只读读取结构版本，不建文件、不切日志模式、不写任何字节。

    不用 `app.db.schema_version()`：它经 `connect()` 打开可写连接，非 WAL 库还会执行
    `PRAGMA journal_mode = WAL` 落盘，在只读挂载或只读文件上会失败/产生副作用。
    """
    target = db.SCHEMA_VERSION
    if not path.exists():
        return {"current": None, "target": target, "applied": []}
    uri = f"file:{path.as_posix()}"
    last_error: Exception | None = None
    # WAL 库缺 -shm 时 mode=ro 打不开；--check 用于停服检查，immutable=1 可接受。
    for query in ("?mode=ro", "?immutable=1"):
        conn = None
        try:
            conn = sqlite3.connect(uri + query, uri=True, timeout=2)
            conn.execute("PRAGMA query_only = 1")
            exists = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='schema_migrations'"
            ).fetchone()
            if exists is None:
                return {"current": None, "target": target, "applied": []}
            rows = conn.execute(
                "SELECT version, name, applied_at FROM schema_migrations ORDER BY version"
            ).fetchall()
            applied = [
                {"version": int(row[0]), "name": row[1], "applied_at": row[2]}
                for row in rows
            ]
            return {
                "current": max((item["version"] for item in applied), default=None),
                "target": target,
                "applied": applied,
            }
        except sqlite3.Error as exc:
            last_error = exc
        finally:
            if conn is not None:
                conn.close()
    raise RuntimeError(
        f"只读读取数据库版本失败：{type(last_error).__name__}: {last_error}"
    )


def _latest_backup_dir() -> Path | None:
    """返回最近一次迁移前备份目录（没有则 None）。"""
    backups = Path(settings.data_dir) / "backups"
    try:
        candidates = [item for item in backups.glob("pre-migration-*") if item.is_dir()]
    except OSError:
        return None
    if not candidates:
        return None
    return max(candidates, key=lambda item: item.name)


def _describe(version: dict) -> str:
    current = version.get("current")
    target = version.get("target")
    if current is None:
        return f"当前库尚未初始化（代码目标 v{target}）"
    return f"当前结构版本 v{current}，代码目标 v{target}"


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="显式执行数据库结构迁移（迁移前自动备份）。"
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="只检查是否需要迁移，不改动数据库（需要迁移时退出码为 2）",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)

    print(f"[检查] 数据库：{settings.app_db}")
    try:
        before = _read_only_version(settings.app_db)
    except RuntimeError as exc:
        print(f"[失败] {exc}")
        return 2
    print(f"[检查] {_describe(before)}")

    current = before.get("current")
    target = int(before.get("target") or db.SCHEMA_VERSION)

    if current is None:
        print("[提示] 数据库文件尚不存在；服务启动时会自动建库并初始化到目标版本。")
        return 0
    if current > target:
        print(
            f"[阻塞] 数据库 v{current} 高于代码 v{target}：本脚本只做升级，"
            "拒绝降级。请换用与数据库匹配的代码版本。"
        )
        return 2
    if current == target:
        print("[结果] 已是最新结构版本，无需迁移。")
        return 0
    if args.check:
        print("[结果] 需要迁移；去掉 --check 执行迁移，或直接启动服务由 init_db() 自动迁移。")
        return 2

    print(f"[迁移] 开始迁移 v{current} → v{target}（迁移前会自动备份）…")
    try:
        db.init_db()
    except Exception as exc:  # noqa: BLE001 - 脚本要把失败原因完整交给运维
        print(f"[失败] 迁移中止：{type(exc).__name__}: {exc}")
        backup = _latest_backup_dir()
        if backup is not None:
            print(f"[提示] 迁移前备份位于：{backup}")
        return 2

    try:
        after = _read_only_version(settings.app_db)
    except RuntimeError as exc:
        print(f"[失败] 迁移后无法读取结构版本：{exc}")
        return 2
    backup = _latest_backup_dir()
    if backup is not None:
        print(f"[备份] 迁移前备份：{backup}")
    print(f"[结果] {_describe(after)}")
    if after.get("current") != target:
        print("[失败] 迁移后结构版本仍与目标不一致，请查看日志与备份。")
        return 2
    print("[结果] 迁移完成。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())