"""R12：诊断归档保留策略（launch_errors / publish-*.log）的行为测试。

覆盖评测组要求的三条硬用例：
- 造 250 个假文件 → 清理后剩 200；
- 目录不存在时不报错；
- 权限不足时只 warning（不影响其它文件的清理）。

另覆盖 dry_run（只统计不删）、只删命中模式的文件、按天数淘汰、永不抛异常。
"""

from __future__ import annotations

import os
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from app.services import archive_retention


def _make_files(directory: Path, count: int, *, prefix: str = "archive-", mtime_base: float | None = None) -> list[Path]:
    """在 directory 里造 count 个文件，并给每个文件一个递增的 mtime。"""
    directory.mkdir(parents=True, exist_ok=True)
    base = time.time() - 10 * 86400 if mtime_base is None else mtime_base
    created: list[Path] = []
    for index in range(count):
        path = directory / f"{prefix}{index:04d}.txt"
        path.write_text("x", encoding="utf-8")
        stamp = base + index * 60
        os.utime(path, (stamp, stamp))
        created.append(path)
    return created


# --- 三条硬用例 -----------------------------------------------------------


def test_prunes_oldest_files_beyond_limit(tmp_path: Path) -> None:
    """250 个文件、上限 200 → 只留最新的 200 个，最旧 50 个被删。"""
    directory = tmp_path / "launch_errors"
    _make_files(directory, 250)

    result = archive_retention.prune_directory(
        directory,
        patterns=("*.txt",),
        max_files=200,
        max_age_days=3650,
    )

    assert result["scanned"] == 250
    assert result["deleted"] == 50
    assert result["kept"] == 200
    assert result["errors"] == 0
    assert result["limit_files"] == 200

    remaining = sorted(item.name for item in directory.iterdir())
    assert len(remaining) == 200
    # mtime 递增，最旧的 archive-0000..0049 应被删掉
    assert remaining[0] == "archive-0050.txt"
    assert remaining[-1] == "archive-0249.txt"


def test_missing_directory_is_not_an_error(tmp_path: Path) -> None:
    """目录不存在时返回空统计，不抛异常。"""
    result = archive_retention.prune_directory(
        tmp_path / "does-not-exist",
        patterns=("*.txt",),
    )

    assert result["scanned"] == 0
    assert result["deleted"] == 0
    assert result["kept"] == 0
    assert result["errors"] == 0


def test_permission_error_is_warning_only(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture) -> None:
    """单个文件删不掉只记 warning，其它文件照常清理。"""
    directory = tmp_path / "launch_errors"
    _make_files(directory, 5)
    locked = directory / "archive-0000.txt"

    original_unlink = Path.unlink

    def fake_unlink(self: Path, *args: object, **kwargs: object) -> None:
        if self.name == locked.name:
            raise PermissionError(13, "拒绝访问", str(self))
        original_unlink(self, *args, **kwargs)

    monkeypatch.setattr(Path, "unlink", fake_unlink)
    with caplog.at_level("WARNING", logger=archive_retention.LOGGER.name):
        result = archive_retention.prune_directory(
            directory,
            patterns=("*.txt",),
            max_files=2,
            max_age_days=3650,
        )

    # 上限 2 → 应删 archive-0000/0001/0002；0000 删失败 → deleted=2, errors=1
    assert result["deleted"] == 2
    assert result["errors"] == 1
    assert locked.exists()
    assert "删除失败" in caplog.text


# --- 其它行为 -------------------------------------------------------------


def test_dry_run_counts_without_deleting(tmp_path: Path) -> None:
    directory = tmp_path / "logs"
    _make_files(directory, 10)

    result = archive_retention.prune_directory(
        directory,
        patterns=("*.txt",),
        max_files=3,
        max_age_days=3650,
        dry_run=True,
    )

    assert result["dry_run"] is True
    assert result["deleted"] == 7  # 「本该删」的数量
    assert result["errors"] == 0
    assert len(list(directory.iterdir())) == 10  # 一个都没少


def test_prunes_files_older_than_max_age(tmp_path: Path) -> None:
    directory = tmp_path / "launch_errors"
    directory.mkdir(parents=True)
    old = directory / "old.txt"
    fresh = directory / "fresh.txt"
    old.write_text("x", encoding="utf-8")
    fresh.write_text("x", encoding="utf-8")
    long_ago = time.time() - 40 * 86400
    os.utime(old, (long_ago, long_ago))

    result = archive_retention.prune_directory(
        directory,
        patterns=("*.txt",),
        max_files=200,
        max_age_days=30,
    )

    assert result["deleted"] == 1
    assert not old.exists()
    assert fresh.exists()


def test_publish_logs_only_touch_publish_patterns(tmp_path: Path) -> None:
    """只清 publish-*.out.log / publish-*.err.log，绝不碰其它日志。"""
    logs = tmp_path / "logs"
    logs.mkdir(parents=True)
    for name in (
        "publish-aaa.out.log",
        "publish-bbb.err.log",
        "web-model-ccc.out.log",
        "xhs-cookie-login.out.log",
        "notes.txt",
    ):
        (logs / name).write_text("x", encoding="utf-8")

    result = archive_retention.prune_publish_logs(
        settings_obj=SimpleNamespace(data_dir=tmp_path),
        max_files=1,
        max_age_days=3650,
    )

    assert result["scanned"] == 2
    assert result["deleted"] == 1
    assert (logs / "web-model-ccc.out.log").exists()
    assert (logs / "xhs-cookie-login.out.log").exists()
    assert (logs / "notes.txt").exists()


def test_prune_all_is_best_effort(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """prune_all 内部异常不抛出，只返回 ok=False。"""

    def boom(**_: object) -> dict[str, object]:
        raise RuntimeError("boom")

    monkeypatch.setattr(archive_retention, "prune_launch_errors", boom)

    result = archive_retention.prune_all(settings_obj=SimpleNamespace(data_dir=tmp_path))

    assert result["ok"] is False
    assert result["deleted"] == 0


def test_prune_all_logs_and_counts(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    logs = tmp_path / "logs"
    _make_files(logs / "launch_errors", 5, prefix="s1-")
    for index in range(4):
        (logs / f"publish-s{index}.out.log").write_text("x", encoding="utf-8")

    with caplog.at_level("WARNING", logger=archive_retention.LOGGER.name):
        result = archive_retention.prune_all(
            settings_obj=SimpleNamespace(data_dir=tmp_path),
            max_files=2,
            max_age_days=3650,
        )

    assert result["ok"] is True
    assert result["deleted"] == 5  # launch_errors 3 + publish_logs 2
    assert result["errors"] == 0
    assert "归档清理" in caplog.text
    assert "上限 2 个文件" in caplog.text


def test_negative_limits_are_rejected(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        archive_retention.prune_directory(tmp_path, patterns=("*.txt",), max_files=-1)


def test_non_matching_entries_are_ignored(tmp_path: Path) -> None:
    """子目录与本目录里不匹配模式的文件都不应被扫描/删除。"""
    directory = tmp_path / "launch_errors"
    directory.mkdir(parents=True)
    (directory / "keep.me").write_text("x", encoding="utf-8")
    nested = directory / "nested"
    nested.mkdir()
    (nested / "deep.txt").write_text("x", encoding="utf-8")

    result = archive_retention.prune_directory(
        directory,
        patterns=("*.txt",),
        max_files=0,
        max_age_days=3650,
    )

    assert result["scanned"] == 0
    assert result["deleted"] == 0
    assert (directory / "keep.me").exists()
    assert (nested / "deep.txt").exists()