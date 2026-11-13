"""数据库备份与保留策略（P0-04、P1-09、任务 V2-0-03）。

职责：
- 把 SQLite 主库与 ``-wal`` / ``-shm`` 侧车文件作为一个集合复制到独立备份目录；
- 在临时副本上执行 ``integrity_check`` / ``foreign_key_check``，不污染备份文件；
- 记录表清单（行数）写入 ``manifest.json``，供恢复演练比对；
- 按备份时间清理超过保留天数的目录，默认保留最近 7 天。

用法：
    python scripts\\backup_db.py [--json] [--db PATH] [--backup-root DIR] [--retain-days 7]

退出码：
    0  备份成功且完整性校验通过
    1  备份或校验失败（备份文件保留，便于人工排查）
    2  参数或数据库路径错误

注意：本命令直接复制数据库文件集合。为得到一致的快照，执行时应用必须停止写入
（迁移命令会在数据库静止时自动调用本模块）；复制 WAL/SHM 后再校验，可发现
文件集合不一致的情况。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sqlite3
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

TOOL = "backup_db"
FORMAT = "jichuang.backup/1"
DB_NAME = "jichuang.db"
MANIFEST_NAME = "manifest.json"
SIDECAR_SUFFIXES = ("-wal", "-shm")
_TIMESTAMP_RE = re.compile(r"(\d{8}-\d{6})")


def configure_stdio() -> None:
    """修复 Windows 控制台/重定向编码：统一按 UTF-8 输出诊断文本。"""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is None:
            continue
        try:
            reconfigure(encoding="utf-8", errors="replace")
        except (OSError, ValueError):
            continue


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def database_file_set(db_path: Path) -> list[Path]:
    """主库 + 已存在的 WAL/SHM 侧车文件，顺序固定：db、-wal、-shm。"""
    paths = [db_path]
    for suffix in SIDECAR_SUFFIXES:
        sidecar = db_path.with_name(db_path.name + suffix)
        if sidecar.exists():
            paths.append(sidecar)
    return paths


def copy_database_set(db_path: Path, dest_dir: Path) -> list[dict[str, Any]]:
    """复制数据库文件集合到 ``dest_dir``，返回每个文件的大小与 sha256。

    WAL 可能在复制期间被 checkpoint 合并而消失，此时侧车文件缺失属正常情况；
    主库缺失则说明调用方路径有误，直接抛出 ``FileNotFoundError``。
    """
    dest_dir.mkdir(parents=True, exist_ok=True)
    copied: list[dict[str, Any]] = []
    for source in database_file_set(db_path):
        target = dest_dir / source.name
        try:
            shutil.copy2(source, target)
        except FileNotFoundError:
            if source.name == db_path.name:
                raise
            continue
        copied.append(
            {
                "name": source.name,
                "size": target.stat().st_size,
                "sha256": file_sha256(target),
            }
        )
    return copied


def table_inventory(conn: sqlite3.Connection) -> dict[str, int]:
    """返回用户表行数清单；表名来自 sqlite_master，可信，按名称排序保证可比对。"""
    names = [
        str(row[0])
        for row in conn.execute(
            "SELECT name FROM sqlite_master"
            " WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        ).fetchall()
    ]
    inventory: dict[str, int] = {}
    for name in names:
        quoted = name.replace('"', '""')
        inventory[name] = int(
            conn.execute(f'SELECT count(*) FROM "{quoted}"').fetchone()[0]
        )
    return inventory


def _schema_version(conn: sqlite3.Connection) -> int | None:
    exists = conn.execute(
        "SELECT name FROM sqlite_master"
        " WHERE type='table' AND name='schema_migrations'"
    ).fetchone()
    if not exists:
        return None
    value = conn.execute("SELECT max(version) FROM schema_migrations").fetchone()[0]
    return int(value) if value is not None else None


def verify_database_set(db_path: Path) -> dict[str, Any]:
    """在临时副本上校验数据库集合，绝不修改备份目录中的原始文件。

    返回结构固定包含 ``status`` / ``integrity`` / ``foreign_key_violations`` /
    ``schema_version`` / ``tables`` / ``table_counts``；失败时附带 ``error``。
    ``status`` 以 ``PRAGMA integrity_check`` 为准：备份是否可读可用；
    ``foreign_key_ok`` 单独记录外键检查结果，供迁移后门禁使用。
    """
    result: dict[str, Any] = {
        "status": "failed",
        "integrity": None,
        "foreign_key_violations": None,
        "schema_version": None,
        "tables": None,
        "table_counts": {},
        "error": None,
    }
    if not db_path.is_file():
        result["error"] = f"数据库文件不存在：{db_path}"
        return result

    with tempfile.TemporaryDirectory(prefix="jichuang-verify-") as temp_dir:
        work = Path(temp_dir) / db_path.name
        shutil.copy2(db_path, work)
        for suffix in SIDECAR_SUFFIXES:
            sidecar = db_path.with_name(db_path.name + suffix)
            if sidecar.exists():
                shutil.copy2(sidecar, work.with_name(work.name + suffix))
        try:
            conn = sqlite3.connect(work)
            try:
                result["integrity"] = str(
                    conn.execute("PRAGMA integrity_check").fetchone()[0]
                )
                result["foreign_key_violations"] = len(
                    conn.execute("PRAGMA foreign_key_check").fetchall()
                )
                result["schema_version"] = _schema_version(conn)
                counts = table_inventory(conn)
                result["tables"] = len(counts)
                result["table_counts"] = counts
            finally:
                conn.close()
        except sqlite3.Error as exc:
            result["error"] = f"{type(exc).__name__}: {exc}"
            return result

    healthy = result["integrity"] == "ok"
    result["status"] = "ok" if healthy else "failed"
    result["foreign_key_ok"] = result["foreign_key_violations"] == 0
    return result


def verify_backup_dir(backup_dir: Path) -> dict[str, Any]:
    """校验备份目录中的数据库集合。"""
    return verify_database_set(backup_dir / DB_NAME)


def _unique_backup_dir(backup_root: Path, label: str) -> Path:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    base = f"{label}-{stamp}" if label else stamp
    candidate = backup_root / base
    counter = 2
    while candidate.exists():
        candidate = backup_root / f"{base}-{counter}"
        counter += 1
    return candidate


def create_backup(
    db_path: Path,
    backup_root: Path,
    *,
    label: str = "",
    include_counts: bool = True,
) -> dict[str, Any]:
    """创建一份备份并校验；返回可直接写入 JSON 的报告字典。

    ``label`` 用于迁移前/后区分（例如 ``pre-migrate``），目录名形如
    ``pre-migrate-20261104-120000``；不传 label 时目录名就是时间戳。
    """
    if not db_path.is_file():
        raise FileNotFoundError(f"数据库文件不存在：{db_path}")
    backup_root.mkdir(parents=True, exist_ok=True)
    backup_dir = _unique_backup_dir(backup_root, label)
    files = copy_database_set(db_path, backup_dir)
    verification = verify_database_set(backup_dir / db_path.name)
    manifest = {
        "format": FORMAT,
        "tool": TOOL,
        "created_at": utc_now(),
        "label": label,
        "source_database": str(db_path.resolve()),
        "backup_dir": str(backup_dir.resolve()),
        "files": files,
        "verification": {
            key: value
            for key, value in verification.items()
            if key != "table_counts"
        },
        "table_counts": verification["table_counts"] if include_counts else {},
        "database_name": db_path.name,
        "note": "备份要求应用停止写入；文件集合包含 db/wal/shm，恢复请使用 restore_db.py",
    }
    manifest_path = backup_dir / MANIFEST_NAME
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return {
        "backup_dir": str(backup_dir.resolve()),
        "manifest": str(manifest_path.resolve()),
        "label": label,
        "files": files,
        "verification": verification,
    }


def _backup_created_at(directory: Path) -> datetime | None:
    manifest_path = directory / MANIFEST_NAME
    if manifest_path.is_file():
        try:
            data = json.loads(manifest_path.read_text(encoding="utf-8"))
            raw = str(data.get("created_at", "")).strip()
            if raw:
                parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
                return parsed if parsed.tzinfo else parsed.astimezone()
        except (OSError, ValueError, json.JSONDecodeError):
            pass
    match = _TIMESTAMP_RE.search(directory.name)
    if match:
        try:
            return datetime.strptime(match.group(1), "%Y%m%d-%H%M%S").astimezone()
        except ValueError:
            return None
    return None


def _looks_like_backup(directory: Path) -> bool:
    """只清理可识别的备份目录，避免误删用户放进 data/backups 的其它文件。"""
    return (directory / DB_NAME).is_file() and (
        (directory / MANIFEST_NAME).is_file()
        or _TIMESTAMP_RE.search(directory.name) is not None
    )


def prune_backups(
    backup_root: Path,
    retain_days: int,
    *,
    now: datetime | None = None,
) -> dict[str, Any]:
    """删除超过保留天数的备份目录；无法判断时间的目录一律跳过。"""
    if retain_days < 0:
        raise ValueError("retain_days 不能为负数")
    cutoff = (now or datetime.now(timezone.utc)) - timedelta(days=retain_days)
    removed: list[str] = []
    kept: list[str] = []
    skipped: list[str] = []
    if backup_root.is_dir():
        for child in sorted(backup_root.iterdir()):
            if not child.is_dir():
                continue
            if not _looks_like_backup(child):
                skipped.append(child.name)
                continue
            created = _backup_created_at(child)
            if created is None:
                skipped.append(child.name)
                continue
            if created < cutoff:
                shutil.rmtree(child)
                removed.append(child.name)
            else:
                kept.append(child.name)
    return {
        "retain_days": retain_days,
        "cutoff": cutoff.isoformat(),
        "removed": removed,
        "kept": kept,
        "skipped": skipped,
    }


def _resolve_paths(args: argparse.Namespace) -> tuple[Path, Path]:
    """解析数据库与备份根目录；未显式指定时读取 app.config 的公开配置。"""
    if args.db:
        db_path = Path(args.db).expanduser()
        backup_root = (
            Path(args.backup_root).expanduser()
            if args.backup_root
            else db_path.parent / "backups"
        )
        return db_path, backup_root

    from app.config import settings

    backup_root = (
        Path(args.backup_root).expanduser()
        if args.backup_root
        else settings.data_dir / "backups"
    )
    return settings.app_db, backup_root


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="备份即创数据库（db + wal + shm）并校验完整性、清理过期备份",
        epilog=(
            "示例：python scripts\\backup_db.py --json；"
            "恢复演练：python scripts\\restore_db.py --backup <备份目录>"
        ),
    )
    parser.add_argument("--db", default="", help="数据库路径，默认使用 app.config 的 data/jichuang.db")
    parser.add_argument(
        "--backup-root", default="", help="备份根目录，默认 data/backups"
    )
    parser.add_argument(
        "--retain-days", type=int, default=7, help="保留最近多少天的备份，默认 7"
    )
    parser.add_argument("--label", default="", help="备份目录前缀，例如 pre-migrate")
    parser.add_argument("--json", action="store_true", help="只输出 UTF-8 JSON")
    return parser


def _print_human(payload: dict[str, Any]) -> None:
    status = payload.get("status")
    if status == "ok":
        print(f"[正常] 备份完成：{payload['backup']['backup_dir']}")
        verification = payload["backup"]["verification"]
        print(
            "[正常] 完整性校验："
            f"integrity={verification['integrity']}, "
            f"foreign_key_check={verification['foreign_key_violations']} 条违规, "
            f"schema_version={verification['schema_version']}"
        )
        if not verification.get("foreign_key_ok", True):
            print(
                "[警告] 备份中检测到外键违规：数据可能来自未开启 foreign_keys 的旧连接，"
                "恢复后请先运行迁移校验"
            )
        for item in payload["backup"]["files"]:
            print(f"[信息] 已复制 {item['name']}（{item['size']} 字节）")
        retention = payload.get("retention")
        if retention:
            print(
                f"[信息] 保留策略：保留 {retention['retain_days']} 天，"
                f"清理 {len(retention['removed'])} 个过期备份"
            )
    else:
        print(f"[错误] 备份未完成：{payload.get('error', '未知错误')}")
        if payload.get("backup"):
            print(f"[信息] 已保留的备份目录：{payload['backup']['backup_dir']}")
    for action in payload.get("next_actions", []):
        print(f"[下一步] {action}")


def main(argv: list[str] | None = None) -> int:
    configure_stdio()
    args = _build_parser().parse_args(argv)
    payload: dict[str, Any] = {
        "tool": TOOL,
        "format": FORMAT,
        "generated_at": utc_now(),
        "status": "failed",
        "database": None,
        "backup_root": None,
        "backup": None,
        "retention": None,
        "error": None,
        "next_actions": [],
    }
    try:
        db_path, backup_root = _resolve_paths(args)
        payload["database"] = str(db_path.resolve())
        payload["backup_root"] = str(backup_root.resolve())
        if not db_path.is_file():
            raise FileNotFoundError(
                f"数据库文件不存在：{db_path}（请检查 --db 或先启动服务建库）"
            )
        backup = create_backup(db_path, backup_root, label=args.label)
        retention = prune_backups(backup_root, args.retain_days)
        payload["backup"] = backup
        payload["retention"] = retention
        healthy = backup["verification"]["status"] == "ok"
        payload["status"] = "ok" if healthy else "failed"
        if healthy:
            payload["next_actions"] = [
                "备份可用于恢复演练：python scripts\\restore_db.py --backup <备份目录> --json",
                f"保留策略：最近 {args.retain_days} 天，过期目录已自动清理",
            ]
        else:
            payload["error"] = (
                "备份文件完整性校验失败："
                f"{backup['verification'].get('error') or backup['verification']}"
            )
            payload["next_actions"] = [
                "停止应用写入后重试备份（WAL 正在写入时文件集合可能不一致）",
                "如源数据库已损坏，请从更早的备份恢复：python scripts\\restore_db.py --backup <备份目录>",
            ]
    except FileNotFoundError as exc:
        payload["error"] = str(exc)
        payload["next_actions"] = [
            "确认数据库路径：--db data\\jichuang.db",
            "首次使用请先启动服务或执行 scripts\\migrate.py 建库",
        ]
        if args.json:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            _print_human(payload)
        return 2
    except (OSError, ValueError, sqlite3.Error) as exc:
        payload["error"] = f"{type(exc).__name__}: {exc}"
        payload["next_actions"] = [
            "检查磁盘空间与数据库文件权限后重试",
            "运行 scripts\\doctor.py --json 查看环境诊断",
        ]
        if args.json:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            _print_human(payload)
        return 1

    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        _print_human(payload)
    return 0 if payload["status"] == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
