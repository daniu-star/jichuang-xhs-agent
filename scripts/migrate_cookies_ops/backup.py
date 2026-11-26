"""备份、回滚与历史备份封套（R14 从 `scripts/migrate_cookies.py` 拆出）。

搬出时只改了导入与 `ROOT` 的推导方式，函数体逐字节不变（AST 等价证明见 R14 报告）。
"""

from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.services import secret_store

from .config import (
    BACKUP_DIRNAME,
    BACKUP_FORMAT,
    BACKUP_SEAL_FORMAT,  # noqa: F401  re-export：主脚本按原名再导出，调用面不变
    MANIFEST_FIELDS,
    MANIFEST_FILENAME,
)
from .models import FileReport
from .seal import _is_sealed_bytes, _seal_backup_bytes, _unseal_backup_bytes

ROOT = Path(__file__).resolve().parents[2]


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _backup_relative(path: Path, data_dir: Path) -> Path:
    """备份内相对路径：data 目录内保结构；仓库根部文件放 `_root/`；其余放 `_external/`。"""
    try:
        return path.resolve().relative_to(data_dir.resolve())
    except ValueError:
        pass
    try:
        return Path("_root") / path.resolve().relative_to(ROOT.resolve())
    except ValueError:
        pass
    tail = hashlib.sha256(str(path.resolve()).encode("utf-8")).hexdigest()[:12]
    return Path("_external") / f"{tail}-{path.name}"


def _write_json_atomic(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)


def _write_bytes_atomic(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        try:
            os.chmod(path, 0o666)  # Windows：写位存在即清掉只读属性
        except OSError:
            pass
    tmp = path.with_name(path.name + f".restore-{os.getpid()}.tmp")
    tmp.write_bytes(content)
    os.replace(tmp, path)


def _backup_root(data_dir: Path) -> Path:
    return data_dir / BACKUP_DIRNAME


def create_backup(targets: list[FileReport], *, data_dir: Path) -> tuple[str, int, list[str]]:
    """`--apply` 前备份所有将被重写的文件；返回（备份目录，成功数，失败清单）。

    任一文件备份失败时调用方必须中止迁移、不写任何凭证文件。
    """
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    backed_up_at = datetime.now(timezone.utc).isoformat()
    backup_dir = _backup_root(data_dir) / stamp
    try:
        backup_dir.mkdir(parents=True, exist_ok=False)
    except OSError as exc:
        return str(backup_dir), 0, [f"{backup_dir}: {type(exc).__name__}: {exc}"]
    entries: list[dict[str, Any]] = []
    errors: list[str] = []
    for report in targets:
        source = Path(report.path)
        relative = _backup_relative(source, data_dir)
        destination = backup_dir / relative
        try:
            destination.parent.mkdir(parents=True, exist_ok=True)
            # 备份内容一律封套后落盘：data/ 下不允许出现明文凭证副本。
            original = source.read_bytes()
            sealed = _seal_backup_bytes(original)
            destination.write_bytes(sealed)
            entries.append(
                {
                    "original": str(source.resolve()),
                    "relative": str(relative),
                    "sha256": hashlib.sha256(original).hexdigest(),
                    "size": len(original),
                    "sealed": True,
                    "kind": report.kind,
                    "state": report.state,
                    "count": report.count,
                }
            )
        except (OSError, secret_store.SecretStoreError) as exc:
            errors.append(f"{source}: {type(exc).__name__}: {exc}")
    try:
        _write_json_atomic(
            backup_dir / MANIFEST_FILENAME,
            {
                "format": BACKUP_FORMAT,
                "created_at": backed_up_at,
                # R14：manifest 本身是明文，必须能自证"里面没有敏感字段"。
                # fields 是字段说明（不是数据），sealed_at 标记封套完成时刻。
                "sealed_at": backed_up_at,
                "fields": dict(MANIFEST_FIELDS),
                "data_dir": str(data_dir.resolve()),
                "files": entries,
            },
        )
    except OSError as exc:
        errors.append(f"{backup_dir / MANIFEST_FILENAME}: {type(exc).__name__}: {exc}")
    return str(backup_dir), len(entries), errors


def _latest_backup_dir(data_dir: Path) -> Path | None:
    root = _backup_root(data_dir)
    if not root.is_dir():
        return None
    candidates = [item for item in root.iterdir() if item.is_dir() and (item / MANIFEST_FILENAME).is_file()]
    if not candidates:
        return None
    return max(candidates, key=lambda item: item.name)


def _restore_target(entry: dict[str, Any], *, data_dir: Path) -> Path:
    relative = str(entry.get("relative") or "")
    if relative and not relative.startswith(("_root/", "_root\\", "_external/", "_external\\")):
        return data_dir / relative
    original = str(entry.get("original") or "")
    if not original:
        raise ValueError("manifest 缺少 original/relative")
    return Path(original)


def restore_backup(backup_dir: Path, *, data_dir: Path, dry_run: bool) -> dict[str, Any]:
    """校验 manifest 与备份 SHA256 后回写；逐文件失败不中断，整体结果可判定。"""
    manifest_path = backup_dir / MANIFEST_FILENAME
    result: dict[str, Any] = {
        "ok": False,
        "backup_dir": str(backup_dir),
        "dry_run": dry_run,
        "restored": [],
        "failed": [],
        "total": 0,
    }
    if not manifest_path.is_file():
        result["error"] = f"找不到备份清单：{manifest_path}"
        return result
    try:
        payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        result["error"] = f"备份清单不可读：{type(exc).__name__}: {exc}"
        return result
    entries = payload.get("files")
    if not isinstance(entries, list):
        result["error"] = "备份清单缺少 files 列表"
        return result
    result["total"] = len(entries)
    for entry in entries:
        if not isinstance(entry, dict):
            result["failed"].append({"path": str(entry), "error": "manifest 条目不是对象"})
            continue
        relative = str(entry.get("relative") or "")
        expected = str(entry.get("sha256") or "")
        backup_file = backup_dir / relative
        try:
            if not relative:
                raise ValueError("manifest 缺少 relative")
            if not backup_file.is_file():
                raise FileNotFoundError(str(backup_file))
            payload = _unseal_backup_bytes(backup_file.read_bytes())
            actual_payload = hashlib.sha256(payload).hexdigest()
            if expected and actual_payload != expected:
                raise ValueError(
                    f"备份文件校验和不匹配（期望 {expected[:12]}…，实际 {actual_payload[:12]}…）"
                )
            target = _restore_target(entry, data_dir=data_dir)
            action = "would-restore" if dry_run else "restored"
            if not dry_run:
                _write_bytes_atomic(target, payload)
                written = _sha256(target)
                if expected and written != expected:
                    raise ValueError(f"回写后校验和不匹配（期望 {expected[:12]}…，实际 {written[:12]}…）")
            result["restored"].append({"path": str(target), "sha256": actual_payload, "action": action})
        except (OSError, ValueError) as exc:
            result["failed"].append({"path": str(backup_file), "error": f"{type(exc).__name__}: {exc}"})
    result["ok"] = not result["failed"] and bool(result["restored"])
    return result


def seal_existing_backups(*, data_dir: Path, dry_run: bool) -> dict[str, Any]:
    """把历史备份里的明文副本就地封套（幂等）。

    R5 时期的备份是 `shutil.copy2` 原样复制，等于在 `data/credential_backups/`
    里留了一份明文凭证。这里逐文件解明文 → 封套 → 校验 SHA256 → 原子替换，
    并回写 manifest 的 `sealed`/`sha256`（sha256 记的仍是被封字节的摘要）。
    """
    result: dict[str, Any] = {
        "ok": True,
        "dry_run": dry_run,
        "sealed": [],
        "skipped": [],
        "failed": [],
        "backup_dirs": 0,
    }
    root = _backup_root(data_dir)
    if not root.is_dir():
        return result
    for backup_dir in sorted(item for item in root.iterdir() if item.is_dir()):
        manifest_path = backup_dir / MANIFEST_FILENAME
        if not manifest_path.is_file():
            continue
        result["backup_dirs"] += 1
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            result["failed"].append({"manifest": str(manifest_path), "error": f"{type(exc).__name__}: {exc}"})
            continue
        entries = manifest.get("files") if isinstance(manifest, dict) else None
        if not isinstance(entries, list):
            continue
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            backup_file = backup_dir / str(entry.get("relative") or "")
            try:
                if not backup_file.is_file():
                    raise FileNotFoundError(str(backup_file))
                raw = backup_file.read_bytes()
                if _is_sealed_bytes(raw):
                    entry["sealed"] = True
                    result["skipped"].append(str(backup_file))
                    continue
                digest = hashlib.sha256(raw).hexdigest()
                entry["sha256"] = digest
                entry["size"] = len(raw)
                entry["sealed"] = True
                if not dry_run:
                    sealed = _seal_backup_bytes(raw)
                    if _unseal_backup_bytes(sealed) != raw:
                        raise ValueError("封套往返校验失败")
                    _write_bytes_atomic(backup_file, sealed)
                result["sealed"].append(str(backup_file))
            except (OSError, ValueError, secret_store.SecretStoreError) as exc:
                result["failed"].append({"path": str(backup_file), "error": f"{type(exc).__name__}: {exc}"})
        if not dry_run and not result["failed"]:
            # R14：回写时刷新 sealed_at；历史 manifest 没有 fields 时补一份字段说明。
            manifest["sealed_at"] = datetime.now(timezone.utc).isoformat()
            manifest.setdefault("fields", dict(MANIFEST_FIELDS))
            try:
                _write_json_atomic(manifest_path, manifest)
            except OSError as exc:
                result["failed"].append({"manifest": str(manifest_path), "error": f"{type(exc).__name__}: {exc}"})
    result["ok"] = not result["failed"]
    return result
