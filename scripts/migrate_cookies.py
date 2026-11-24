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

PLAINTEXT = "plaintext"
ENCRYPTED = "encrypted"
PROTECTED_BASE64 = "protected-base64"  # 非 Windows 的 base64 直通：不是加密
EMPTY = "empty"
UNREADABLE = "unreadable"
UNKNOWN = "unknown"

# R5 可逆性：--apply 前强制备份；备份目录固定放在数据目录下，避免散落。
BACKUP_DIRNAME = "credential_backups"
MANIFEST_FILENAME = "backup-manifest.json"
BACKUP_FORMAT = "jichuang-credential-backup/1"
# R13：备份文件也是凭证副本，不能明文躺在 data/ 下。备份内容一律装进 DPAPI 封套，
# manifest 里的 sha256 仍记「被封字节」的摘要，restore 先按摘要校验再解密回写。
BACKUP_SEAL_FORMAT = "jichuang-credential-backup-seal/1"


@dataclass
class FileReport:
    path: str
    kind: str
    state: str
    count: int = 0
    action: str = "none"
    note: str = ""
    error: str = ""
    after_state: str = ""
    after_count: int = 0

    @property
    def is_plaintext(self) -> bool:
        return self.state in {PLAINTEXT, PROTECTED_BASE64}


@dataclass
class Summary:
    files: list[FileReport] = field(default_factory=list)
    env_sources: list[str] = field(default_factory=list)
    backup_dir: str = ""
    backup_count: int = 0
    backup_errors: list[str] = field(default_factory=list)
    before_plaintext: int = 0
    after_plaintext: int = 0
    encrypted_count: int = 0

    @property
    def plaintext_files(self) -> list[FileReport]:
        return [item for item in self.files if item.is_plaintext]

    @property
    def failed(self) -> list[FileReport]:
        return [item for item in self.files if item.action == "failed"]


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
        except Exception as exc:  # noqa: BLE001 - 单文件失败不中断整体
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
        except Exception as exc:  # noqa: BLE001 - 同上
            report.action = "failed"
            report.error = type(exc).__name__
            return report
        report.action = "encrypted"

    if tighten_acl:
        _tighten_acl(path)
    return report


def _tighten_acl(path: Path) -> None:
    """去掉继承权限，只留当前用户（Windows）；其它平台改 0600。"""
    if os.name == "nt":
        try:
            subprocess.run(
                ["icacls", str(path), "/inheritance:r", "/grant:r", f"{os.environ.get('USERNAME', '')}:F"],
                capture_output=True,
                text=True,
                timeout=15,
                check=False,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        except (OSError, subprocess.SubprocessError):
            pass
        return
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _seal_backup_bytes(data: bytes) -> bytes:
    """把备份内容封成 DPAPI 密文封套（备份同样不允许明文落盘）。

    没有真加密能力时抛 `SecretStoreError` —— 让 `create_backup` 记为备份失败，
    调用方随即中止迁移、不写任何凭证文件（fail-closed）。
    """
    if not secret_store.protection_available():
        raise secret_store.SecretStoreError(secret_store.protection_unavailable_reason())
    encoded = base64.b64encode(data).decode("ascii")
    sealed = secret_store.protect(encoded)
    if not sealed or not sealed.startswith(secret_store.PREFIX):
        raise secret_store.SecretStoreError("DPAPI 未返回密文，拒绝写明文备份")
    envelope = {
        "format": BACKUP_SEAL_FORMAT,
        "sealed": True,
        "protected": sealed,
        "sha256": hashlib.sha256(data).hexdigest(),
        "size": len(data),
    }
    return json.dumps(envelope, ensure_ascii=False, indent=2).encode("utf-8")


def _is_sealed_bytes(raw: bytes) -> bool:
    try:
        payload = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return False
    return isinstance(payload, dict) and payload.get("format") == BACKUP_SEAL_FORMAT


def _unseal_backup_bytes(raw: bytes) -> bytes:
    """解开封套；历史明文备份（无封套）原样返回，保持可回滚。"""
    try:
        payload = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return raw
    if not isinstance(payload, dict) or payload.get("format") != BACKUP_SEAL_FORMAT:
        return raw
    protected = payload.get("protected")
    if not isinstance(protected, str) or not protected:
        raise ValueError("备份封套缺少 protected 字段")
    encoded = secret_store.unprotect(protected)
    if not encoded:
        raise ValueError("备份解密失败（DPAPI 不可用，或备份来自其他用户/机器）")
    try:
        data = base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError(f"备份封套内容不是合法 base64：{type(exc).__name__}") from exc
    expected = str(payload.get("sha256") or "")
    if expected and hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("备份解封后 SHA256 与封套记录不一致")
    return data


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
                "created_at": datetime.now(timezone.utc).isoformat(),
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
            try:
                _write_json_atomic(manifest_path, manifest)
            except OSError as exc:
                result["failed"].append({"manifest": str(manifest_path), "error": f"{type(exc).__name__}: {exc}"})
    result["ok"] = not result["failed"]
    return result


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
            except Exception:  # noqa: BLE001 - 迁移后复检失败不影响迁移结果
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
    return summary


def render(summary: Summary, *, as_json: bool) -> None:
    if as_json:
        print(
            json.dumps(
                {
                    "files": [asdict(item) for item in summary.files],
                    "env_sources": summary.env_sources,
                    "backup_dir": summary.backup_dir,
                    "backup_count": summary.backup_count,
                    "backup_errors": summary.backup_errors,
                    "before_plaintext": summary.before_plaintext,
                    "after_plaintext": summary.after_plaintext,
                    "encrypted_count": summary.encrypted_count,
                    "plaintext_files": len(summary.plaintext_files),
                    "failed": len(summary.failed),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return
    print(f"扫描到 {len(summary.files)} 个凭证文件（只列路径与条数，不含任何值）")
    for item in summary.files:
        mark = {"would-encrypt": "→", "would-rewrite": "↻", "encrypted": "✓", "rewritten": "✓", "skipped-empty": "-", "failed": "✗", "skipped-backup-failed": "!"}.get(item.action, " ")
        print(f"  {mark} [{item.state:16s}] {item.kind:22s} {item.path}  ({item.count} 条) {item.action}{(' → ' + item.after_state) if item.after_state else ''}{item.error and ' ' + item.error or ''}")
    if summary.backup_dir:
        print(f"备份目录：{summary.backup_dir}（{summary.backup_count} 个文件；含明文凭证副本，敏感）")
    if summary.backup_errors:
        print(f"备份失败 {len(summary.backup_errors)} 个：迁移已中止，未写任何凭证文件")
        for error in summary.backup_errors:
            print(f"  ✗ {error}")
    if summary.backup_dir or summary.before_plaintext != summary.after_plaintext:
        print(f"明文前后：{summary.before_plaintext} → {summary.after_plaintext} 个；本次加密 {summary.encrypted_count} 个")
    if summary.failed:
        print(f"失败清单（{len(summary.failed)} 个）：")
        for item in summary.failed:
            print(f"  ✗ {item.path} {item.error}")
    plain = len(summary.plaintext_files)
    print(f"\n明文待迁移：{plain} 个；失败：{len(summary.failed)} 个")
    if summary.env_sources:
        print("\n⚠ .env 里仍有明文凭证（环境变量优先级高于文件，加密不会生效）：")
        for item in summary.env_sources:
            print(f"  - {item}")
        print("  处理：把该值迁移到文件后从 .env 删除对应行；本脚本不会修改 .env。")
    if plain:
        print("下一步：停服后执行 `python scripts/migrate_cookies.py --apply`，")
        print("或直接启动新版本——懒迁移会在首次读取时就地加密。")


def _render_restore(result: dict[str, Any], *, as_json: bool) -> None:
    if as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    label = "RESTORE-CHECK" if result.get("dry_run") else "RESTORE"
    print(f"[{label}] 备份目录：{result.get('backup_dir', '')}；文件 {result.get('total', 0)} 个")
    if result.get("error"):
        print(f"  ✗ {result['error']}")
    for item in result.get("restored", []):
        print(f"  ✓ {item['path']} sha256={str(item['sha256'])[:16]}… ({item['action']})")
    for item in result.get("failed", []):
        print(f"  ✗ {item['path']} {item['error']}")
    print(f"成功 {len(result.get('restored', []))} 个；失败 {len(result.get('failed', []))} 个")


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
