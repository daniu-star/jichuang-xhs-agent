"""R13：`scripts/migrate_db.py --check` 的只读行为（CI 与用户机器都安全）。

覆盖点：
1. 正常库只读读取版本，不依赖 `app.db.schema_version()` 的可写连接；
2. 库文件不存在时返回「未初始化」，且**不创建文件/目录**；
3. 库文件被标记只读（模拟只读挂载/只读文件）时仍能读取；
4. `--check` 前后库文件 sha256 不变，退出码 2（需迁移）/ 0（已最新）。
"""

from __future__ import annotations

import dataclasses
import hashlib
import importlib.util
import sqlite3
from pathlib import Path

import pytest

from app.config import settings

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "migrate_db.py"


def _load_script():
    spec = importlib.util.spec_from_file_location("r13_migrate_db", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


@pytest.fixture()
def migrate_module(tmp_path, monkeypatch):
    module = _load_script()
    monkeypatch.setattr(
        module, "settings", dataclasses.replace(settings, data_dir=tmp_path)
    )
    return module


def _make_db(path: Path, version: int) -> None:
    conn = sqlite3.connect(path)
    try:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS schema_migrations (version INTEGER PRIMARY KEY, name TEXT, applied_at TEXT)"
        )
        conn.execute("DELETE FROM schema_migrations")
        for item in range(1, version + 1):
            conn.execute(
                "INSERT INTO schema_migrations (version, name, applied_at) VALUES (?, ?, ?)",
                (item, f"v{item}", "2026-01-01T00:00:00Z"),
            )
        conn.commit()
    finally:
        conn.close()


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_read_only_version_reads_existing_db(migrate_module, tmp_path):
    db_path = tmp_path / "jichuang.db"
    _make_db(db_path, 28)
    version = migrate_module._read_only_version(db_path)
    assert version["current"] == 28
    assert version["target"] >= 28
    assert len(version["applied"]) == 28


def test_missing_db_is_not_initialised_and_not_created(migrate_module, tmp_path):
    db_path = tmp_path / "missing" / "jichuang.db"
    version = migrate_module._read_only_version(db_path)
    assert version["current"] is None
    assert not db_path.exists()
    assert not db_path.parent.exists()


def test_check_reads_write_protected_db(migrate_module, tmp_path):
    db_path = tmp_path / "jichuang.db"
    _make_db(db_path, 28)
    db_path.chmod(0o444)  # Windows 上等价于只读属性
    try:
        version = migrate_module._read_only_version(db_path)
        assert version["current"] == 28
    finally:
        db_path.chmod(0o666)


def test_check_does_not_modify_db_and_returns_exit_codes(migrate_module, tmp_path, capsys):
    db_path = tmp_path / "jichuang.db"
    _make_db(db_path, migrate_module.db.SCHEMA_VERSION - 1)
    before = _sha256(db_path)

    assert migrate_module.main(["--check"]) == 2
    assert _sha256(db_path) == before
    printed = capsys.readouterr().out
    assert "需要迁移" in printed

    _make_db(db_path, migrate_module.db.SCHEMA_VERSION)
    before = _sha256(db_path)
    assert migrate_module.main(["--check"]) == 0
    assert _sha256(db_path) == before
    assert "已是最新结构版本" in capsys.readouterr().out
