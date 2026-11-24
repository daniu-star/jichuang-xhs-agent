"""把历史明文 Cookie 文件就地升级为 DPAPI 密文（R2-2 一次性迁移）。

背景：R2-2 之后，`publish_accounts.save_snapshot()` 与会话快照
（`publish_sessions/<id>/account_cookies.json`）都用
`publish_accounts.atomic_write_cookies()` 以 DPAPI 密文落盘。但升级前已经存在
的明文文件不会自己变，必须显式迁移一次，否则历史登录态仍在磁盘上裸奔。

覆盖两类文件：
- `data/publish_accounts/<key>/cookies.json`（账号快照）
- `data/publish_sessions/<session>/account_cookies.json`（发布会话快照）

用法：
    python scripts/encrypt_stored_cookies.py            # 默认 dry-run，只报告
    python scripts/encrypt_stored_cookies.py --apply    # 真正加密写回
    python scripts/encrypt_stored_cookies.py --apply --tighten-acl
    python scripts/encrypt_stored_cookies.py --json

退出码：
    0  成功（dry-run 也算成功），或没有需要迁移的文件
    1  迁移失败（加密不可用、写盘失败、回读校验不一致）
    2  参数错误 / 数据目录不存在

执行时机：**升级到 R2-2 之后、且服务已停止时**执行一次 `--apply`。旧版本进程
里的 `load_snapshot()` 只认明文列表，读不了密文文件；先停服再迁移可以避免旧
进程在这段时间里把登录态当成「没有 Cookie」。

安全约束：
- **绝不打印任何 Cookie 值**，只打印路径、状态、条数、字段名；
- 只覆盖同一路径，不生产明文备份副本（避免迁移过程再造一份明文）；
- 加密失败一律中断该文件，绝不降级为明文写入（依赖 R2-7 的失败关闭）；
- `--tighten-acl` 在 Windows 上用 icacls 去掉继承并只授权当前用户。
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

ACCOUNT_COOKIE_FILE = "cookies.json"
SESSION_COOKIE_FILE = "account_cookies.json"


def _configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
        except (AttributeError, ValueError):
            pass


def _relative(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def _collect_targets(data_dir: Path) -> list[Path]:
    targets: list[Path] = []
    accounts = data_dir / "publish_accounts"
    if accounts.is_dir():
        targets.extend(sorted(accounts.glob(f"*/{ACCOUNT_COOKIE_FILE}")))
    sessions = data_dir / "publish_sessions"
    if sessions.is_dir():
        targets.extend(sorted(sessions.glob(f"*/{SESSION_COOKIE_FILE}")))
    return targets


def _load_plain(path: Path) -> tuple[list[dict], dict, str]:
    """返回 (cookies, meta, state)。state ∈ plain / encrypted / unknown。"""
    from app.services.publish_accounts import COOKIE_META_FIELDS

    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return [], {}, f"unreadable:{type(exc).__name__}"

    if isinstance(raw, list):
        return [item for item in raw if isinstance(item, dict)], {}, "plain"
    if isinstance(raw, dict):
        protected = raw.get("protected")
        if isinstance(protected, str) and protected.startswith("dpapi:"):
            return [], {}, "encrypted"
        cookies = raw.get("cookies")
        if isinstance(cookies, list):
            meta = {
                key: raw[key] for key in COOKIE_META_FIELDS if isinstance(raw.get(key), str)
            }
            return [item for item in cookies if isinstance(item, dict)], meta, "plain"
        return [], {}, "unknown"
    return [], {}, "unknown"


def _tighten_acl(path: Path) -> str:
    """Windows：去掉继承 ACL，只保留当前用户读写。返回结果描述。"""
    if os.name != "nt":
        return "skipped(非 Windows)"
    user = os.environ.get("USERNAME") or ""
    if not user:
        return "skipped(缺少 USERNAME)"
    try:
        proc = subprocess.run(
            ["icacls", str(path), "/inheritance:r", "/grant:r", f"{user}:(R,W)"],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return f"failed:{type(exc).__name__}"
    return "ok" if proc.returncode == 0 else f"failed:exit{proc.returncode}"


def _migrate_one(path: Path, *, apply: bool, tighten_acl: bool) -> dict:
    from app.services import publish_accounts, secret_store

    entry: dict = {"path": _relative(path), "action": "", "cookies": 0}
    cookies, meta, state = _load_plain(path)
    if state == "encrypted":
        entry["action"] = "already-encrypted"
        return entry
    if state != "plain":
        entry["action"] = f"skipped({state})"
        return entry
    entry["cookies"] = len(cookies)
    if not cookies:
        entry["action"] = "skipped(无可用 Cookie)"
        return entry
    if not apply:
        entry["action"] = "would-encrypt"
        return entry

    try:
        publish_accounts.atomic_write_cookies(path, cookies, meta=meta)
    except (secret_store.SecretStoreError, OSError) as exc:
        entry["action"] = f"failed:{type(exc).__name__}"
        return entry

    restored = publish_accounts.read_cookies(path)
    if len(restored) != len(cookies):
        entry["action"] = f"failed:回读条数不一致（{len(restored)}/{len(cookies)}）"
        return entry
    entry["action"] = "encrypted"
    if tighten_acl:
        entry["acl"] = _tighten_acl(path)
    return entry


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="把历史明文 Cookie 文件升级为 DPAPI 密文（默认 dry-run）",
    )
    parser.add_argument("--apply", action="store_true", help="真正写回（默认只报告）")
    parser.add_argument(
        "--tighten-acl",
        action="store_true",
        help="Windows 上用 icacls 去掉继承并只授权当前用户",
    )
    parser.add_argument("--json", action="store_true", help="以 JSON 输出结果")
    parser.add_argument(
        "--data-dir",
        default="",
        help="覆盖数据目录（默认取 settings.data_dir）",
    )
    args = parser.parse_args(argv)

    _configure_stdio()
    from app.config import settings
    from app.services import secret_store

    data_dir = Path(args.data_dir) if args.data_dir else settings.data_dir
    if not data_dir.is_dir():
        print(f"数据目录不存在：{_relative(data_dir)}", file=sys.stderr)
        return 2
    if args.apply and not secret_store.protection_available():
        print(
            "当前平台不支持 DPAPI，无法加密；已拒绝 --apply（避免明文重写）。",
            file=sys.stderr,
        )
        return 1

    targets = _collect_targets(data_dir)
    results = [
        _migrate_one(path, apply=args.apply, tighten_acl=args.tighten_acl)
        for path in targets
    ]
    failed = [item for item in results if item["action"].startswith("failed")]

    if args.json:
        print(json.dumps({"apply": args.apply, "results": results}, ensure_ascii=False, indent=2))
    else:
        mode = "APPLY" if args.apply else "DRY-RUN"
        print(f"[{mode}] 数据目录：{_relative(data_dir)}；候选文件 {len(targets)} 个")
        for item in results:
            extra = f" acl={item['acl']}" if item.get("acl") else ""
            print(f"  - {item['path']}: {item['action']}（{item['cookies']} 条）{extra}")
        if not targets:
            print("  没有找到需要迁移的 Cookie 文件。")
        if not args.apply and any(item["action"] == "would-encrypt" for item in results):
            print("提示：以上文件仍是明文，加 --apply 执行迁移。")

    if failed:
        print(f"迁移失败 {len(failed)} 个文件，请检查 DPAPI 可用性与文件权限。", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())