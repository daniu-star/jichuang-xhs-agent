"""把历史明文的登录凭证就地迁移成 DPAPI 密文（R4 凭证存量迁移入口）。

为什么需要这个脚本
------------------
R2/R3 之后所有**新写入**的凭证都走 DPAPI（`app/services/secret_store.py`），
但老版本留下的文件仍是明文 JSON / 明文单行文本。正常启动后首次读取会触发
**懒迁移**（`publish_accounts.read_cookies()` / `read_secret_text()`），所以
多数用户不需要手工执行本脚本。本脚本用于：

1. 停机窗口里一次性迁移完，避免懒迁移把慢路径散落在业务请求里；
2. 迁移前先看清"这台机器上到底还有多少明文文件"（`--dry-run`）。

安全约定
--------
- **不打印任何凭证内容**：只输出文件路径、条数、当前形态；
- 默认 `--dry-run`，只有显式 `--apply` 才写盘；
- 幂等：已加密的文件在 `--apply` 下不会重写（除非 `--rewrite`）；
- 逐文件独立：单个文件失败只记一条，不中断其余文件，最后汇总退出码。

用法
----
    python scripts/migrate_cookies.py                  # 只体检，不写盘（等价 --dry-run）
    python scripts/migrate_cookies.py --dry-run        # 显式体检，不写盘
    python scripts/migrate_cookies.py --json           # 机器可读输出
    python scripts/migrate_cookies.py --apply          # 备份 → 迁移（可逆）
    python scripts/migrate_cookies.py --apply --tighten-acl   # 顺带收紧 Windows ACL
    python scripts/migrate_cookies.py --seal-backups          # 把历史明文备份就地封套
    python scripts/migrate_cookies.py --restore <备份目录>     # 从指定备份回滚
    python scripts/migrate_cookies.py --restore-latest        # 从最近一次备份回滚

可逆性（R5）
-------------
- `--apply` 写盘前**强制**自动备份到 `data/credential_backups/<UTC 时间戳>/`，
  保持相对路径结构，并写 `backup-manifest.json`（原路径 + SHA256 + 大小）。
  任一文件备份失败即中止迁移（不写盘），以非零码退出。
- `--restore <目录>` / `--restore-latest`：逐文件比对备份与 manifest 的 SHA256，
  回写后再次校验；任一文件失败都非零退出并列出失败清单。`--dry-run` 可与
  restore 组合，只做校验不写盘。
- 备份**同样加密落盘**（R13）：备份文件是 DPAPI 封套，manifest 里的 SHA256 记的
  是被封字节的原始摘要，`--restore` 先校验摘要再解密回写。历史遗留的明文备份可用
  `--seal-backups` 就地封套（幂等），封完再校验一次 SHA256 才替换。

注意
----
`data/` 正在被运行中的实例使用时**不要** `--apply`：旧进程读不了密文，会表现为
"登录态失效"。正确顺序是：停服 → `--apply` → 启动新版本；或者直接启动新版本，
让懒迁移自己完成。
"""
from __future__ import annotations

import argparse
import base64
import binascii
import hashlib
import json
import logging
import os
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# 控制台可能是 cp936：路径含中文时很容易 UnicodeEncodeError（见 readonly_cli 的教训）。
for stream in (sys.stdout, sys.stderr):
    try:
        stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
    except (AttributeError, ValueError):
        pass

from app import config  # noqa: E402
from app.services import publish_accounts, secret_store  # noqa: E402

# R14：备份/封套/ACL/输出拆到 `scripts/migrate_cookies_ops/`（主文件从 850+ 行收到 ≤800）。
# 这里按原名再导出：测试与外部脚本继续 `mc.create_backup(...)` 即可，调用面不变。
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from migrate_cookies_ops.acl import LOGGER, _tighten_acl  # noqa: E402,F401
from migrate_cookies_ops.backup import (  # noqa: E402,F401
    BACKUP_DIRNAME,
    BACKUP_FORMAT,
    BACKUP_SEAL_FORMAT,
    MANIFEST_FIELDS,
    MANIFEST_FILENAME,
    _backup_relative,
    _backup_root,
    _is_sealed_bytes,
    _latest_backup_dir,
    _restore_target,
    _seal_backup_bytes,
    _sha256,
    _unseal_backup_bytes,
    _write_bytes_atomic,
    _write_json_atomic,
    create_backup,
    restore_backup,
    seal_existing_backups,
)
from migrate_cookies_ops.models import (  # noqa: E402,F401
    EMPTY,
    ENCRYPTED,
    PLAINTEXT,
    PROTECTED_BASE64,
    UNKNOWN,
    UNREADABLE,
    FileReport,
    Summary,
)
from migrate_cookies_ops.reporting import _render_restore, render  # noqa: E402,F401










ENV_CREDENTIAL_KEYS = (
    "XHS_COOKIES",
    "XHS_COOKIE",
    "XHS_WEB_SESSION",
    "WEB_MODEL_COOKIE",
    "OPENAI_API_KEY",
    "GEMINI_API_KEY",
)


def env_credential_sources() -> list[str]:
    """列出 `.env` 里仍以明文承载凭证的变量名（只读键名与行号，绝不读值）。

    `app/config.py` 的 `xhs_cookies` 是**环境变量优先**：只要 `.env` 里还有
    `XHS_COOKIES`，加密后的 `cookie .md` 就永远不会被读到。所以这一项必须查。
    """
    found: list[str] = []
    for candidate in (ROOT / ".env", ROOT / "(2).env"):
        if not candidate.is_file():
            continue
        try:
            lines = candidate.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for index, line in enumerate(lines, start=1):
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or "=" not in stripped:
                continue
            key, _, value = stripped.partition("=")
            key = key.strip()
            if key in ENV_CREDENTIAL_KEYS and value.strip():
                found.append(f"{candidate.name}:{index} {key}=<已隐藏>")
    return found


def _settings() -> Any:
    return config.settings


def _session_dirs() -> list[Path]:
    for name in ("publish_sessions_dir", "publish_sessions"):
        value = getattr(_settings(), name, None)
        if value:
            path = Path(str(value))
            if path.exists():
                return sorted(path.iterdir())
    return []


def discover() -> list[tuple[Path, str]]:
    """列出所有可能承载凭证的文件（只做路径枚举，不读内容）。"""
    found: list[tuple[Path, str]] = []
    settings = _settings()

    accounts_dir = Path(str(getattr(settings, "publish_accounts_dir", "") or ""))
    if not accounts_dir.name:
        data_dir = Path(str(getattr(settings, "data_dir", "") or ""))
        accounts_dir = data_dir / "publish_accounts"
    if accounts_dir.exists():
        for child in sorted(accounts_dir.iterdir()):
            candidate = child / "cookies.json"
            if candidate.is_file():
                found.append((candidate, "account_cookies"))

    for child in _session_dirs():
        candidate = child / "account_cookies.json"
        if candidate.is_file():
            found.append((candidate, "session_cookies"))

    for attr, kind in (
        ("xhs_cookie_file", "xhs_cookie_text"),
        ("web_model_cookie_file", "web_model_cookie_text"),
    ):
        value = getattr(settings, attr, None)
        if value:
            candidate = Path(str(value))
            if candidate.is_file():
                found.append((candidate, kind))

    return found


def _inspect_json_file(path: Path) -> tuple[str, int, list[dict[str, Any]] | None]:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return UNREADABLE, 0, None
    if isinstance(raw, list):
        return PLAINTEXT, len(raw), publish_accounts._clean_cookies(raw)
    if not isinstance(raw, dict):
        return UNKNOWN, 0, None
    protected = raw.get(publish_accounts.COOKIE_PAYLOAD_FIELD)
    if isinstance(protected, str) and protected.strip():
        if protected.startswith(secret_store.PREFIX):
            plain = secret_store.unprotect(protected)
            return (ENCRYPTED if plain else UNREADABLE), int(raw.get("cookie_count") or 0), None
        return PROTECTED_BASE64, int(raw.get("cookie_count") or 0), None
    legacy = raw.get("cookies")
    if isinstance(legacy, list):
        return PLAINTEXT, len(legacy), publish_accounts._clean_cookies(legacy)
    return UNKNOWN, 0, None


def inspect(path: Path, kind: str) -> FileReport:
    report = FileReport(path=str(path), kind=kind, state=UNKNOWN)
    if kind.endswith("_text"):
        try:
            text = path.read_text(encoding="utf-8").strip()
        except OSError:
            report.state = UNREADABLE
            return report
        if not text:
            report.state = EMPTY
        elif text.startswith(secret_store.PREFIX):
            report.state = ENCRYPTED if secret_store.unprotect(text) else UNREADABLE
            report.count = 1
        else:
            report.state = PLAINTEXT
            report.count = 1
        return report

    state, count, _ = _inspect_json_file(path)
    report.state = state
    report.count = count
    return report


def migrate(report: FileReport, *, tighten_acl: bool) -> FileReport:
    path = Path(report.path)
    if report.state == EMPTY:
        report.action = "skipped-empty"
        return report
    if report.kind.endswith("_text"):
        try:
            text = path.read_text(encoding="utf-8").strip()
            secret_store.write_secret_text(path, text)
        except Exception as exc:  # noqa: BLE001 - 单文件失败不中断整体  # broad-except: 边界层，单文件迁移边界：失败记入该文件报告（action=failed/error 类型名）
            report.action = "failed"
            report.error = type(exc).__name__
            return report
        report.action = "encrypted"
    else:
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
            cookies = raw if isinstance(raw, list) else raw.get("cookies") or []
            meta = publish_accounts.read_cookie_meta(path)
            publish_accounts.atomic_write_cookies(path, cookies, meta=meta)
        except Exception as exc:  # noqa: BLE001 - 同上  # broad-except: 边界层，同上：单文件迁移失败不中断整体批次
            report.action = "failed"
            report.error = type(exc).__name__
            return report
        report.action = "encrypted"

    if tighten_acl:
        # R14：把 ok/detail/returncode 带回家，由 render() 输出；失败只 WARNING。
        report.acl_status = _tighten_acl(path)
    return report































def run(*, apply: bool, rewrite: bool, tighten_acl: bool) -> Summary:
    summary = Summary()
    summary.env_sources = env_credential_sources()
    for path, kind in discover():
        summary.files.append(inspect(path, kind))
    summary.before_plaintext = len(summary.plaintext_files)

    if apply:
        targets = [
            item
            for item in summary.files
            if item.is_plaintext or (rewrite and item.state == ENCRYPTED)
        ]
        if targets:
            data_dir = Path(str(getattr(_settings(), "data_dir", "") or ROOT / "data"))
            backup_dir, backup_count, backup_errors = create_backup(targets, data_dir=data_dir)
            summary.backup_dir = backup_dir
            summary.backup_count = backup_count
            summary.backup_errors = backup_errors
            if backup_errors:
                # 备份不完整绝不写盘：标记后中止，退出码由 main 判定。
                for item in targets:
                    item.action = "skipped-backup-failed"
                summary.after_plaintext = summary.before_plaintext
                return summary
        for item in summary.files:
            if item.is_plaintext:
                migrate(item, tighten_acl=tighten_acl)
            elif rewrite and item.state == ENCRYPTED:
                result = migrate(item, tighten_acl=tighten_acl)
                if result.action == "encrypted":
                    result.action = "rewritten"
    else:
        for item in summary.files:
            if item.is_plaintext:
                item.action = "would-encrypt"
            elif rewrite and item.state == ENCRYPTED:
                item.action = "would-rewrite"

    for item in summary.files:
        if item.action in {"encrypted", "rewritten"}:
            try:
                refreshed = inspect(Path(item.path), item.kind)
            except Exception:  # noqa: BLE001 - 迁移后复检失败不影响迁移结果  # broad-except: 边界层，迁移后复检边界：复检失败不影响已完成的迁移结果
                continue
            item.after_state = refreshed.state
            item.after_count = refreshed.count
            item.state = refreshed.state
            item.count = refreshed.count

    summary.encrypted_count = sum(1 for item in summary.files if item.action == "encrypted")
    summary.after_plaintext = sum(
        1
        for item in summary.files
        if (item.after_state or item.state) in {PLAINTEXT, PROTECTED_BASE64}
    )
    if tighten_acl:
        summary.acl_status = [
            {"file": item.path, **item.acl_status}
            for item in summary.files
            if item.acl_status
        ]
    return summary






def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="把历史明文凭证迁移为 DPAPI 密文（默认 dry-run；apply 前自动备份，可 restore 回滚）"
    )
    parser.add_argument("--apply", action="store_true", help="真正写盘（写前自动备份到 data/credential_backups/）")
    parser.add_argument("--dry-run", action="store_true", help="只体检，不写盘（默认行为，显式写法）")
    parser.add_argument("--rewrite", action="store_true", help="连已加密文件也重写（换机/换用户后重加密）")
    parser.add_argument("--tighten-acl", action="store_true", help="迁移后收紧文件 ACL（Windows 去继承）")
    parser.add_argument("--seal-backups", action="store_true", help="把历史备份里的明文副本就地封套（幂等）")
    parser.add_argument("--restore", default="", metavar="备份目录", help="从指定备份目录回滚（先校验 SHA256）")
    parser.add_argument("--restore-latest", action="store_true", help="从最近一次备份回滚")
    parser.add_argument("--json", action="store_true", help="输出机器可读 JSON")
    args = parser.parse_args(argv)

    restoring = bool(args.restore) or args.restore_latest
    if args.apply and args.dry_run:
        parser.error("--apply 与 --dry-run 不能同时使用")
    if args.seal_backups and (args.apply or args.rewrite or args.tighten_acl or restoring):
        parser.error("--seal-backups 不能与其它写盘动作同时使用")
    if restoring and (args.apply or args.rewrite or args.tighten_acl):
        parser.error("--restore 不能与 --apply/--rewrite/--tighten-acl 同时使用")
    if args.restore and args.restore_latest:
        parser.error("--restore 与 --restore-latest 只能二选一")

    data_dir_for_backups = Path(str(getattr(_settings(), "data_dir", "") or ROOT / "data"))
    if args.seal_backups:
        sealed = seal_existing_backups(data_dir=data_dir_for_backups, dry_run=args.dry_run)
        if args.json:
            print(json.dumps(sealed, ensure_ascii=False, indent=2))
        else:
            print(f"备份目录数：{sealed['backup_dirs']}；已封套：{len(sealed['sealed'])}；"
                  f"跳过（已是封套）：{len(sealed['skipped'])}；失败：{len(sealed['failed'])}")
            for item in sealed["failed"]:
                print(f"  失败 {item}", file=sys.stderr)
        return 0 if sealed["ok"] else 1

    if restoring:
        data_dir = data_dir_for_backups
        backup_dir = Path(args.restore).expanduser() if args.restore else _latest_backup_dir(data_dir)
        if backup_dir is None:
            print(f"没有可用备份：{_backup_root(data_dir)}", file=sys.stderr)
            return 2
        result = restore_backup(backup_dir, data_dir=data_dir, dry_run=args.dry_run)
        _render_restore(result, as_json=args.json)
        return 0 if result.get("ok") else 1

    if not secret_store.protection_available() and args.apply:
        print("当前平台没有 DPAPI，无法加密；已中止。", file=sys.stderr)
        return 2

    summary = run(apply=args.apply, rewrite=args.rewrite, tighten_acl=args.tighten_acl)
    render(summary, as_json=args.json)
    if summary.backup_errors or summary.failed:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
