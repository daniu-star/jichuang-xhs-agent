"""V2-0-03 验收测试：显式迁移、迁移前后备份、完整性校验与恢复演练。

安全约束：
- 真实库 ``data/jichuang.db`` 只做只读复制，所有写操作都发生在 pytest 临时目录；
- 迁移脚本通过 ``--db`` 指向临时副本，并在脚本内部把 ``JICHUANG_DATA_DIR`` 覆盖为
  副本目录，确保 ``app.db.init_db`` 不会碰真实库；
- 真实库当前已是 schema 10，测试在副本上按任务书回退到 schema 8，再验证 8 → 当前版本。
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
REAL_DB = ROOT / "data" / "jichuang.db"
PYTHON = sys.executable
BASELINE_VERSION = 8

# 迁移演练的“源库”：优先只读复制开发者本机真实库（保留原有证据等级）；
# 干净检出/CI 上没有 data/jichuang.db（.gitignore 忽略 data/）时，由
# _provision_source_database 用当前代码现造一个同结构库，让这 5 条用例在 CI 里
# 真跑，而不是整模块静默 skip。
SOURCE_DB = REAL_DB


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _run_script(
    name: str, *args: str, timeout: int = 300
) -> subprocess.CompletedProcess[str]:
    """在独立进程中执行 scripts/ 入口，输出强制按 UTF-8 解码。"""
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    return subprocess.run(
        [PYTHON, str(ROOT / "scripts" / name), *args],
        cwd=str(ROOT),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        check=False,
    )


def _copy_database(source: Path, destination: Path) -> Path:
    """只读复制库文件（含可能存在的 WAL/SHM 侧车），返回副本路径。"""
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)
    for suffix in ("-wal", "-shm"):
        sidecar = source.with_name(source.name + suffix)
        if sidecar.exists():
            shutil.copy2(sidecar, destination.with_name(destination.name + suffix))
    return destination


def _copy_source_db(destination: Path) -> Path:
    """把当前源库复制到临时目录；写操作只发生在副本上。"""
    return _copy_database(SOURCE_DB, destination)


@pytest.fixture(scope="session", autouse=True)
def _provision_source_database(tmp_path_factory: pytest.TempPathFactory) -> None:
    """没有开发者真实库时，用当前代码现造一个同结构源库。

    CI 是干净检出，`data/` 在 .gitignore 里，缺库时本模块原本整体 skip，
    等于“迁移脚本从来没有在 CI 里被验证过”。这里改为按需现造：init_db 建出
    当前 schema 并写入 schema_migrations，再插 1 条历史任务，让“迁移不丢历史
    数据”的断言仍有真实对象可验证。真实库存在时保持原行为（只读复制）。
    """
    global SOURCE_DB
    # 真实库存在时保持原行为；CI 没有 data/jichuang.db 时走下面的现造分支。
    # JICHUANG_MIGRATION_FORCE_PROVISION=1 用来在本机复现 CI 路径（同一份代码，
    # 不依赖开发者机器上的 data/），避免“只在 CI 才走的分支”永远没人验证。
    if REAL_DB.is_file() and os.environ.get("JICHUANG_MIGRATION_FORCE_PROVISION", "") != "1":
        return
    from app.config import settings
    from app.db import connect, init_db, utc_now
    from app.services import agent

    init_db()
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO topic_cards
            (title, audience, user_problem, angle, content_function, score,
             evidence_ids, evidence_mode, knowledge_refs, status, created_at)
            VALUES ('CI 迁移基线选题', '迁移测试', '验证 8→当前版本不丢历史',
                    '迁移', '教程', 80.0, '[]', 'self_experience_required', '[]',
                    'candidate', ?)
            """,
            (utc_now(),),
        )
        topic_id = cursor.lastrowid
    agent.create_job(topic_id)

    source = Path(settings.data_dir) / "jichuang.db"
    assert source.is_file(), "init_db 之后应存在 jichuang.db"
    SOURCE_DB = _copy_database(source, tmp_path_factory.mktemp("migration-source") / "jichuang.db")


def _db_state(db_path: Path) -> dict:
    """读取版本、全表行数、完整性与外键状态（只读连接）。"""
    uri = f"file:{db_path.resolve().as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True, timeout=15)
    try:
        has_migrations = conn.execute(
            "SELECT name FROM sqlite_master"
            " WHERE type='table' AND name='schema_migrations'"
        ).fetchone()
        version = None
        if has_migrations:
            version = conn.execute(
                "SELECT max(version) FROM schema_migrations"
            ).fetchone()[0]
        tables = [
            str(row[0])
            for row in conn.execute(
                "SELECT name FROM sqlite_master"
                " WHERE type='table' AND name NOT LIKE 'sqlite_%'"
            ).fetchall()
        ]
        counts = {
            table: int(conn.execute(f'SELECT count(*) FROM "{table}"').fetchone()[0])
            for table in tables
        }
        return {
            "schema_version": int(version) if version is not None else None,
            "table_counts": counts,
            "integrity": str(conn.execute("PRAGMA integrity_check").fetchone()[0]),
            "foreign_key_violations": len(
                conn.execute("PRAGMA foreign_key_check").fetchall()
            ),
        }
    finally:
        conn.close()


def _make_schema8(db_path: Path) -> int:
    """把副本回退到 schema 8（任务书基线），用于验证 8 → 当前版本的显式迁移。"""
    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys=OFF")
        version = conn.execute("SELECT max(version) FROM schema_migrations").fetchone()[0]
        if version == BASELINE_VERSION:
            return BASELINE_VERSION
        if version is None:
            raise AssertionError("真实库副本没有 schema_migrations，无法构造基线")
        conn.execute("DROP TABLE IF EXISTS template_candidates")
        columns = [row[1] for row in conn.execute("PRAGMA table_info(content_jobs)")]
        if "publish_mode" in columns:
            try:
                conn.execute("ALTER TABLE content_jobs DROP COLUMN publish_mode")
            except sqlite3.OperationalError:
                # 结构回退失败不影响版本回退：迁移是幂等的，仍可从 8 重新执行。
                pass
        conn.execute(
            "DELETE FROM schema_migrations WHERE version > ?", (BASELINE_VERSION,)
        )
        conn.commit()
    return BASELINE_VERSION


def _parse_json(proc: subprocess.CompletedProcess[str]) -> dict:
    assert proc.stdout.strip(), f"stdout 为空；stderr={proc.stderr}"
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError as exc:  # pragma: no cover - 失败时给出可读证据
        raise AssertionError(
            f"输出不是合法 JSON：{exc}\nstdout={proc.stdout[:2000]}\nstderr={proc.stderr[:2000]}"
        ) from exc


def test_schema8_migration_preserves_history_and_creates_backups(tmp_path: Path):
    """8 → 当前版本：历史表行数不丢、完整性与外键通过、迁移前后都有备份。"""
    data_dir = tmp_path / "data"
    db_path = _copy_source_db(data_dir / "jichuang.db")
    real_hash_before = _sha256(SOURCE_DB)

    real_state = _db_state(db_path)
    assert real_state["schema_version"] is not None, "真实库缺少 schema_migrations"
    assert real_state["schema_version"] >= BASELINE_VERSION

    _make_schema8(db_path)
    baseline = _db_state(db_path)
    baseline_jobs = baseline["table_counts"].get("content_jobs")
    assert baseline_jobs and baseline_jobs >= 1, (
        "真实库 content_jobs 应至少有 1 行历史数据（证据等级：B 级，真实库未改动）"
    )

    result = _run_script("migrate.py", "--json", "--db", str(db_path))
    assert result.returncode == 0, f"迁移失败：{result.stdout}\n{result.stderr}"
    payload = _parse_json(result)

    target = payload["schema"]["target"]
    assert target >= BASELINE_VERSION
    assert payload["status"] == "ok"
    assert payload["schema"]["before"]["schema_version"] == BASELINE_VERSION
    assert payload["schema"]["after"]["schema_version"] == target
    assert payload["verification"]["schema_version_ok"] is True
    assert payload["verification"]["integrity_ok"] is True
    assert payload["verification"]["foreign_key_ok"] is True
    assert payload["verification"]["data_loss"] is False

    after = _db_state(db_path)
    assert after["schema_version"] == target
    assert after["integrity"] == "ok"
    assert after["foreign_key_violations"] == 0
    # 历史业务表行数逐一比对（schema_migrations 由迁移过程维护，单独排除）
    for table, count in baseline["table_counts"].items():
        if table == "schema_migrations":
            continue
        assert after["table_counts"].get(table) == count, (
            f"迁移后表 {table} 行数从 {count} 变为 {after['table_counts'].get(table)}"
        )
    assert after["table_counts"].get("content_jobs") == baseline_jobs

    backups = sorted(path.name for path in (data_dir / "backups").iterdir())
    assert any(name.startswith("pre-migrate-") for name in backups), backups
    assert any(name.startswith("post-migrate-") for name in backups), backups
    for name in backups:
        if name.startswith(("pre-migrate-", "post-migrate-")):
            backup_dir = data_dir / "backups" / name
            assert (backup_dir / "jichuang.db").is_file()
            assert (backup_dir / "manifest.json").is_file()

    # 迁移后 --check 应为最新（退出码 0），再次执行迁移应跳过且不产生新备份
    check = _run_script("migrate.py", "--check", "--json", "--db", str(db_path))
    assert check.returncode == 0, check.stdout + check.stderr
    check_payload = _parse_json(check)
    assert check_payload["status"] == "current"
    assert check_payload["schema"]["current"] == target

    pre_count = len([n for n in backups if n.startswith("pre-migrate-")])
    again = _run_script("migrate.py", "--json", "--db", str(db_path))
    assert again.returncode == 0
    assert _parse_json(again)["status"] == "current"
    backups_after = [
        path.name
        for path in (data_dir / "backups").iterdir()
        if path.name.startswith("pre-migrate-")
    ]
    assert len(backups_after) == pre_count

    assert _sha256(SOURCE_DB) == real_hash_before, "测试不得修改真实库 data/jichuang.db"


def test_check_reports_pending_readonly(tmp_path: Path):
    """--check 只读：检出 8 → 当前版本待迁移，不修改数据库、不创建备份。"""
    data_dir = tmp_path / "data"
    db_path = _copy_source_db(data_dir / "jichuang.db")
    _make_schema8(db_path)
    hash_before = _sha256(db_path)
    version_before = _db_state(db_path)["schema_version"]

    result = _run_script("migrate.py", "--check", "--json", "--db", str(db_path))
    assert result.returncode == 3, f"待迁移应返回退出码 3：{result.stdout}\n{result.stderr}"
    payload = _parse_json(result)
    assert payload["mode"] == "check"
    assert payload["status"] == "pending"
    assert payload["pending"] is True
    assert payload["schema"]["current"] == BASELINE_VERSION
    assert payload["schema"]["target"] >= BASELINE_VERSION

    assert _sha256(db_path) == hash_before, "--check 不得修改数据库文件"
    assert _db_state(db_path)["schema_version"] == version_before
    assert not (data_dir / "backups").exists(), "--check 不应创建备份目录"

    # 最新库上的 --check 返回 0
    migrated = _run_script("migrate.py", "--json", "--db", str(db_path))
    assert migrated.returncode == 0, migrated.stdout + migrated.stderr
    current = _run_script("migrate.py", "--check", "--json", "--db", str(db_path))
    assert current.returncode == 0
    assert _parse_json(current)["status"] == "current"


def test_backup_retention_and_restore_drill(tmp_path: Path):
    """备份完整性与保留策略、恢复演练的 schema/integrity/行数校验与 init_db 启动。"""
    data_dir = tmp_path / "data"
    db_path = _copy_source_db(data_dir / "jichuang.db")
    _make_schema8(db_path)
    expected_jobs = _db_state(db_path)["table_counts"].get("content_jobs")
    backup_root = data_dir / "backups"

    result = _run_script(
        "backup_db.py",
        "--json",
        "--db",
        str(db_path),
        "--backup-root",
        str(backup_root),
    )
    assert result.returncode == 0, result.stdout + result.stderr
    payload = _parse_json(result)
    assert payload["status"] == "ok"
    backup_dir = Path(payload["backup"]["backup_dir"])
    assert re.fullmatch(r"\d{8}-\d{6}", backup_dir.name), backup_dir.name
    verification = payload["backup"]["verification"]
    assert verification["status"] == "ok"
    assert verification["integrity"] == "ok"
    assert verification["schema_version"] == BASELINE_VERSION
    manifest = json.loads(
        (backup_dir / "manifest.json").read_text(encoding="utf-8")
    )
    assert manifest["table_counts"]["content_jobs"] == expected_jobs

    # 保留策略：放入一个 10 天前的可识别备份，第二次备份后应被清理
    old_stamp = (datetime.now() - timedelta(days=10)).strftime("%Y%m%d-%H%M%S")
    old_backup = backup_root / old_stamp
    old_backup.mkdir(parents=True, exist_ok=True)
    (old_backup / "jichuang.db").write_bytes(b"placeholder")
    (old_backup / "manifest.json").write_text(
        json.dumps(
            {
                "format": "jichuang.backup/1",
                "created_at": (
                    datetime.now(timezone.utc) - timedelta(days=10)
                ).isoformat(),
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    second = _run_script(
        "backup_db.py",
        "--json",
        "--db",
        str(db_path),
        "--backup-root",
        str(backup_root),
        "--retain-days",
        "7",
    )
    assert second.returncode == 0, second.stdout + second.stderr
    second_payload = _parse_json(second)
    assert old_stamp in second_payload["retention"]["removed"], second_payload["retention"]
    assert not old_backup.exists()
    assert backup_dir.name in second_payload["retention"]["kept"] or backup_dir.is_dir()

    # 恢复演练：默认临时目录，行数比对 + init_db 启动验证
    restore = _run_script("restore_db.py", "--json", "--backup", str(backup_dir))
    assert restore.returncode == 0, restore.stdout + restore.stderr
    restore_payload = _parse_json(restore)
    assert restore_payload["status"] == "ok"
    assert restore_payload["mode"] == "drill"
    assert restore_payload["target"]["drill"] is True
    restored_verification = restore_payload["restored"]["verification"]
    assert restored_verification["integrity"] == "ok"
    assert restored_verification["schema_version"] == BASELINE_VERSION
    assert restore_payload["restored"]["compare"]["ok"] is True
    assert restore_payload["init_check"]["ok"] is True
    assert restore_payload["init_check"]["schema_version"] is not None
    assert restore_payload["init_check"]["schema_version"] >= BASELINE_VERSION
    restored_dir = Path(restore_payload["target"]["dir"])
    shutil.rmtree(restored_dir, ignore_errors=True)

    # dry-run 只校验备份，不复制
    dry = _run_script(
        "restore_db.py", "--json", "--backup", str(backup_dir), "--dry-run"
    )
    assert dry.returncode == 0
    assert _parse_json(dry)["status"] == "planned"

    # 目标已存在且未加 --force 时拒绝覆盖
    guard = _run_script(
        "restore_db.py",
        "--json",
        "--backup",
        str(backup_dir),
        "--target-dir",
        str(data_dir),
    )
    assert guard.returncode == 2
    assert "已存在" in _parse_json(guard)["error"]

    # 备份目录不存在时返回参数错误
    missing = _run_script(
        "restore_db.py", "--json", "--backup", str(tmp_path / "no-such-backup")
    )
    assert missing.returncode == 2


def test_failed_migration_keeps_source_database_usable(tmp_path: Path):
    """迁移中途失败：保留迁移前备份、副本仍是可读的 schema 8 库、真实库不受影响。

    用触发器让 ``schema_migrations`` 写入失败，模拟迁移在第 9 步抛错；不破坏业务表，
    以便验证「迁移失败时原库仍可用」而不是「数据本来就不完整」。
    """
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    broken = _copy_source_db(data_dir / "jichuang.db")
    _make_schema8(broken)
    expected_jobs = _db_state(broken)["table_counts"].get("content_jobs")
    with sqlite3.connect(broken) as conn:
        conn.execute(
            "CREATE TRIGGER simulate_migration_failure"
            " BEFORE INSERT ON schema_migrations"
            " WHEN NEW.version >= 9"
            " BEGIN SELECT RAISE(ABORT, '模拟迁移失败'); END;"
        )
        conn.commit()

    real_hash_before = _sha256(SOURCE_DB)
    result = _run_script("migrate.py", "--json", "--db", str(broken))
    assert result.returncode == 1, f"迁移应失败：{result.stdout}\n{result.stderr}"
    payload = _parse_json(result)
    assert payload["status"] in ("failed", "aborted")
    assert payload["error"], "失败时必须给出可读错误"
    assert "迁移失败" in payload["error"] or "迁移后校验未通过" in payload["error"]
    pre_backup = payload["backup"]["pre"]
    assert pre_backup is not None
    assert Path(pre_backup["backup_dir"]).is_dir()
    assert (Path(pre_backup["backup_dir"]) / "jichuang.db").is_file()

    # 失败后副本仍是可读 SQLite，版本停留在 8（迁移事务回滚，不重建数据库）
    state = _db_state(broken)
    assert state["schema_version"] == BASELINE_VERSION
    assert state["integrity"] == "ok"
    assert state["table_counts"].get("content_jobs") == expected_jobs

    # 真实库未被测试修改，仍可正常打开
    assert _sha256(SOURCE_DB) == real_hash_before, "迁移失败测试不得修改真实库"
    with sqlite3.connect(f"file:{SOURCE_DB.as_posix()}?mode=ro", uri=True) as conn:
        assert conn.execute("PRAGMA integrity_check").fetchone()[0] == "ok"


def test_corrupt_database_is_rejected_without_side_effects(tmp_path: Path):
    """损坏副本：拒绝迁移（退出码 2），不备份、不改文件、不碰真实库。"""
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    corrupt = data_dir / "jichuang.db"
    corrupt.write_bytes(b"this is not a sqlite database" + b"\x00" * 4096)
    corrupt_hash = _sha256(corrupt)
    real_hash_before = _sha256(SOURCE_DB)

    result = _run_script("migrate.py", "--json", "--db", str(corrupt))
    assert result.returncode == 2, result.stdout + result.stderr
    payload = _parse_json(result)
    assert payload["status"] == "invalid"
    assert "not a database" in (payload["error"] or "")
    assert _sha256(corrupt) == corrupt_hash
    assert not (data_dir / "backups").exists()
    assert _sha256(SOURCE_DB) == real_hash_before

