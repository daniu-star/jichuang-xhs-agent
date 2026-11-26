"""R14：备份 manifest 不含 PII / 凭证值，且历史明文备份仍能回滚。

manifest 是**明文** JSON（逐字段核对后确认不含 PII，所以不加密），因此必须有测试
守住这条边界：任何 Cookie 值 / 创作者昵称都不能出现在 manifest 里。
同时验证 R14 新增的 `sealed_at` / `fields` 自证字段，以及历史 manifest（无这两个
键）在 `--seal-backups` 后自动补齐、回滚链路不受影响。
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import migrate_cookies as mc  # noqa: E402

CANARY_COOKIE = "a1=CANARY-COOKIE-VALUE-DO-NOT-LEAK"
CANARY_NAME = "只属于测试的创作者昵称"
PLAINTEXT = json.dumps(
    {"creator_name": CANARY_NAME, "cookies": [{"name": "a1", "value": CANARY_COOKIE}]},
    ensure_ascii=False,
).encode("utf-8")
RELATIVE = Path("publish_sessions") / "sid" / "account_cookies.json"


def _source(tmp_path: Path) -> Path:
    target = tmp_path / RELATIVE
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(PLAINTEXT)
    return target


def _report(path: Path) -> mc.FileReport:
    return mc.FileReport(path=str(path), kind="session_cookies", state=mc.PLAINTEXT, count=1)


def test_manifest_contains_no_credentials_and_declares_fields(tmp_path: Path) -> None:
    source = _source(tmp_path)
    backup_dir, count, errors = mc.create_backup([_report(source)], data_dir=tmp_path)

    assert errors == []
    assert count == 1
    manifest_path = Path(backup_dir) / mc.MANIFEST_FILENAME
    raw = manifest_path.read_text(encoding="utf-8")

    # 最关键的断言：manifest 明文里既没有 Cookie 值，也没有创作者昵称。
    assert CANARY_COOKIE not in raw
    assert CANARY_NAME not in raw
    assert "cookie_name" not in raw  # 也不放 Cookie 名清单

    manifest = json.loads(raw)
    assert manifest["sealed_at"]
    assert set(manifest["fields"]) == set(mc.MANIFEST_FIELDS)
    assert manifest["files"][0]["sealed"] is True
    # 备份文件本身是封套，同样不含 canary。
    backup_bytes = (Path(backup_dir) / RELATIVE).read_bytes()
    assert CANARY_COOKIE.encode("utf-8") not in backup_bytes
    assert CANARY_NAME.encode("utf-8") not in backup_bytes


def test_legacy_manifest_is_upgraded_and_restore_still_works(tmp_path: Path) -> None:
    # 历史备份：明文副本 + 没有 sealed_at/fields 的 manifest（R13 之前的样子）。
    source = _source(tmp_path)
    backup_dir = tmp_path / mc.BACKUP_DIRNAME / "20250101T000000Z"
    backup_file = backup_dir / RELATIVE
    backup_file.parent.mkdir(parents=True, exist_ok=True)
    backup_file.write_bytes(PLAINTEXT)
    import hashlib

    legacy = {
        "format": mc.BACKUP_FORMAT,
        "data_dir": str(tmp_path),
        "files": [
            {
                "original": str(source),
                "relative": str(RELATIVE),
                "sha256": hashlib.sha256(PLAINTEXT).hexdigest(),
                "size": len(PLAINTEXT),
            }
        ],
    }
    manifest_path = backup_dir / mc.MANIFEST_FILENAME
    manifest_path.write_text(json.dumps(legacy), encoding="utf-8")

    result = mc.seal_existing_backups(data_dir=tmp_path, dry_run=False)

    assert result["ok"] is True
    assert len(result["sealed"]) == 1
    upgraded = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert upgraded["sealed_at"]
    assert set(upgraded["fields"]) == set(mc.MANIFEST_FIELDS)
    assert upgraded["files"][0]["sealed"] is True

    source.write_bytes(b'{"tampered":true}')
    restored = mc.restore_backup(backup_dir, data_dir=tmp_path, dry_run=False)

    assert restored["ok"] is True
    assert source.read_bytes() == PLAINTEXT


def test_manifest_fields_are_descriptions_not_values(tmp_path: Path) -> None:
    source = _source(tmp_path)
    backup_dir, _, _ = mc.create_backup([_report(source)], data_dir=tmp_path)
    manifest = json.loads((Path(backup_dir) / mc.MANIFEST_FILENAME).read_text(encoding="utf-8"))

    # fields 是 8 条「字段说明」，值必须是说明文字，不能是数据。
    assert len(manifest["fields"]) == 8
    for key, description in manifest["fields"].items():
        assert isinstance(description, str) and description
        assert key in mc.MANIFEST_FIELDS
