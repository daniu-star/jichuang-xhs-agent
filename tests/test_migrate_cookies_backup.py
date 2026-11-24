"""R13：备份本身也必须密文落盘（`data/credential_backups/` 不允许明文凭证副本）。

覆盖四件事：
1. `create_backup` 写出的备份文件里搜不到明文，且 manifest 的 sha256 记的是原始字节；
2. `restore_backup` 能解封回写，逐字节还原；
3. 封套被改动时 restore 失败（不静默回写坏数据）；
4. 历史明文备份可由 `--seal-backups` 就地封套，且幂等。
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import migrate_cookies as mc  # noqa: E402

PLAINTEXT = b'{"creator_name":"\xe8\x8b\xa5\xe5\x9d\x87","cookies":[{"name":"a","value":"b"}]}'
RELATIVE = Path("publish_sessions") / "sid" / "account_cookies.json"


def _source_file(tmp_path: Path) -> Path:
    target = tmp_path / RELATIVE
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(PLAINTEXT)
    return target


def _report(path: Path) -> "mc.FileReport":
    return mc.FileReport(path=str(path), kind="account-cookies", state=mc.PLAINTEXT, count=1)


def test_create_backup_writes_no_plaintext(tmp_path: Path) -> None:
    source = _source_file(tmp_path)
    backup_dir, count, errors = mc.create_backup([_report(source)], data_dir=tmp_path)

    assert errors == []
    assert count == 1
    backup_root = Path(backup_dir)
    backup_file = backup_root / RELATIVE
    raw = backup_file.read_bytes()
    assert PLAINTEXT not in raw
    assert b'"cookies"' not in raw
    assert mc._unseal_backup_bytes(raw) == PLAINTEXT

    manifest = json.loads((backup_root / mc.MANIFEST_FILENAME).read_text(encoding="utf-8"))
    entry = manifest["files"][0]
    assert entry["sealed"] is True
    assert entry["sha256"] == hashlib.sha256(PLAINTEXT).hexdigest()
    assert entry["size"] == len(PLAINTEXT)


def test_restore_roundtrip_writes_original_bytes(tmp_path: Path) -> None:
    source = _source_file(tmp_path)
    backup_dir, _, _ = mc.create_backup([_report(source)], data_dir=tmp_path)
    source.write_bytes(b'{"schema":1,"protected":"dpapi:stub"}')

    dry = mc.restore_backup(Path(backup_dir), data_dir=tmp_path, dry_run=True)
    assert dry["ok"] is True
    assert dry["restored"][0]["action"] == "would-restore"
    assert source.read_bytes() == b'{"schema":1,"protected":"dpapi:stub"}'

    real = mc.restore_backup(Path(backup_dir), data_dir=tmp_path, dry_run=False)
    assert real["ok"] is True
    assert real["restored"][0]["action"] == "restored"
    assert source.read_bytes() == PLAINTEXT


def test_restore_rejects_tampered_envelope(tmp_path: Path) -> None:
    source = _source_file(tmp_path)
    backup_dir, _, _ = mc.create_backup([_report(source)], data_dir=tmp_path)
    backup_file = Path(backup_dir) / RELATIVE
    envelope = json.loads(backup_file.read_text(encoding="utf-8"))
    envelope["sha256"] = "0" * 64  # 封套自带的摘要被改
    backup_file.write_text(json.dumps(envelope), encoding="utf-8")

    result = mc.restore_backup(Path(backup_dir), data_dir=tmp_path, dry_run=False)

    assert result["ok"] is False
    assert result["failed"]
    assert source.read_bytes() == PLAINTEXT  # 未被写坏


def test_seal_existing_backups_is_idempotent(tmp_path: Path) -> None:
    source = _source_file(tmp_path)
    backup_dir = tmp_path / mc.BACKUP_DIRNAME / "20250101T000000Z"
    backup_file = backup_dir / RELATIVE
    backup_file.parent.mkdir(parents=True, exist_ok=True)
    backup_file.write_bytes(PLAINTEXT)  # R5 风格：明文原样复制
    manifest = {
        "format": mc.BACKUP_FORMAT,
        "files": [
            {
                "original": str(source),
                "relative": str(RELATIVE),
                "sha256": hashlib.sha256(PLAINTEXT).hexdigest(),
                "size": len(PLAINTEXT),
            }
        ],
    }
    (backup_dir / mc.MANIFEST_FILENAME).write_text(json.dumps(manifest), encoding="utf-8")

    first = mc.seal_existing_backups(data_dir=tmp_path, dry_run=False)
    assert first["ok"] is True
    assert len(first["sealed"]) == 1
    assert PLAINTEXT not in backup_file.read_bytes()

    second = mc.seal_existing_backups(data_dir=tmp_path, dry_run=False)
    assert second["ok"] is True
    assert second["sealed"] == []
    assert len(second["skipped"]) == 1

    source.write_bytes(b"tampered")
    restored = mc.restore_backup(backup_dir, data_dir=tmp_path, dry_run=False)
    assert restored["ok"] is True
    assert source.read_bytes() == PLAINTEXT