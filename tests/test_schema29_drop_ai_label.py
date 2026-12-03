"""R13：schema 29 迁移（删除 content_assets.has_ai_label）的验收测试。

R6 已把 AI 标识功能整体移除，``has_ai_label`` 成为残留列。本测试用一份**独立**
数据库验证四件事：

1. 迁移前的旧库里确实有该列（模拟 v28 库）；
2. 迁移后 ``PRAGMA table_info(content_assets)`` 不再有该列；
3. 重复执行迁移不报错（幂等）；
4. 旧库里的素材行在删列后完整保留（不丢数据）。
"""

from __future__ import annotations

import dataclasses
import sqlite3

import pytest

from app import db
from app.config import settings
from app.db import connect, utc_now


@pytest.fixture()
def isolated_db(tmp_path, monkeypatch):
    """把 ``app.db`` 指向一份临时数据目录，避免动到其它用例共享的测试库。"""
    data_dir = tmp_path / "data"
    monkeypatch.setattr(db, "settings", dataclasses.replace(settings, data_dir=data_dir))
    db.init_db()
    return data_dir


def _columns(conn: sqlite3.Connection) -> set[str]:
    return {row["name"] for row in conn.execute("PRAGMA table_info(content_assets)").fetchall()}


def _insert_legacy_asset(conn: sqlite3.Connection, *, with_label: bool) -> int:
    """造一条带 has_ai_label 的历史素材行（模拟 v28 旧库数据）。"""
    now = utc_now()
    job_id = int(
        conn.execute(
            "INSERT INTO content_jobs (status, created_at, updated_at) VALUES ('draft', ?, ?)",
            (now, now),
        ).lastrowid
    )
    conn.execute(
        "INSERT INTO asset_sets (id, job_id, label, source, created_at, updated_at)"
        " VALUES (?, ?, '旧素材', 'legacy', ?, ?)",
        (f"set-{job_id}", job_id, now, now),
    )
    label_col = "has_ai_label, " if with_label else ""
    label_val = "0, " if with_label else ""
    return int(
        conn.execute(
            "INSERT INTO content_assets"
            f" (job_id, set_id, filename, position, role, is_cover, selected, size,"
            f" width, height, model, prompt_hash, generation_ms, {label_col}"
            f" created_at, updated_at)"
            f" VALUES (?, ?, 'legacy.png', 0, 'cover', 1, 1, 10, 100, 100, 'm', 'h', 0, {label_val}?, ?)",
            (job_id, f"set-{job_id}", now, now),
        ).lastrowid
    )


def _downgrade_to_v28(conn: sqlite3.Connection) -> int:
    """在已建好的 v29 库上还原出「v28 带列 + 一条旧数据」的状态。"""
    conn.execute(
        "ALTER TABLE content_assets ADD COLUMN has_ai_label INTEGER NOT NULL DEFAULT 0"
    )
    conn.execute("DELETE FROM schema_migrations WHERE version = 29")
    return _insert_legacy_asset(conn, with_label=True)


def test_fresh_database_is_v29_without_ai_label(isolated_db) -> None:
    version = db.schema_version()
    assert version["current"] == db.SCHEMA_VERSION
    assert (29, "v4_drop_asset_ai_label") in db.MIGRATIONS
    assert db._MIGRATION_HANDLERS[29] is db._migration_v4_drop_asset_ai_label
    with connect() as conn:
        assert "has_ai_label" not in _columns(conn)


def test_migration_before_has_column_and_after_does_not(isolated_db) -> None:
    with connect() as conn:
        asset_id = _downgrade_to_v28(conn)
        # 迁移前：列存在，旧数据带着 has_ai_label=0
        assert "has_ai_label" in _columns(conn)
        assert conn.execute(
            "SELECT has_ai_label FROM content_assets WHERE id = ?", (asset_id,)
        ).fetchone()[0] == 0

        db._apply_migrations(conn)

        # 迁移后：列消失，行还在
        assert "has_ai_label" not in _columns(conn)
        assert conn.execute(
            "SELECT COUNT(*) FROM content_assets WHERE id = ?", (asset_id,)
        ).fetchone()[0] == 1
        assert conn.execute(
            "SELECT filename, position, role, model FROM content_assets WHERE id = ?",
            (asset_id,),
        ).fetchone()[:] == ("legacy.png", 0, "cover", "m")
    applied = [item["version"] for item in db.schema_version()["applied"]]
    assert db.schema_version()["current"] == db.SCHEMA_VERSION
    assert 29 in applied


def test_migration_is_idempotent(isolated_db) -> None:
    with connect() as conn:
        _downgrade_to_v28(conn)
        db._apply_migrations(conn)
        assert "has_ai_label" not in _columns(conn)
        # 重复执行：没有待应用的迁移，直接再跑一遍也不报错
        db._apply_migrations(conn)
        assert "has_ai_label" not in _columns(conn)
        # 迁移函数本身也幂等：列已不存在时应直接返回
        db._migration_v4_drop_asset_ai_label(conn)
        assert "has_ai_label" not in _columns(conn)


def test_migration_on_absent_table_is_safe(isolated_db) -> None:
    """content_assets 不存在（极旧库）时迁移应安全返回，不抛错。"""
    with sqlite3.connect(isolated_db / "jichuang.db") as raw:
        raw.row_factory = sqlite3.Row
        raw.execute("DROP TABLE IF EXISTS content_assets")
        db._migration_v4_drop_asset_ai_label(raw)


def test_init_db_after_migration_still_stable(isolated_db) -> None:
    """迁移完成后再跑一次 init_db：结构不变、版本仍为最新。"""
    db.init_db()
    first = db.schema_version()
    db.init_db()
    assert db.schema_version() == first
    assert first["current"] == db.SCHEMA_VERSION
    with connect() as conn:
        assert "has_ai_label" not in _columns(conn)