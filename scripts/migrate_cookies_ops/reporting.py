"""人类可读 / JSON 输出（R14 从 `scripts/migrate_cookies.py` 拆出；输出格式不变）。"""

from __future__ import annotations

import json
from dataclasses import asdict
from typing import Any

from .models import Summary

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
                    "acl_status": summary.acl_status,
                    "acl_failures": len(summary.acl_failures),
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
    if summary.acl_status:
        if summary.acl_failures:
            print(f"ACL 收紧失败 {len(summary.acl_failures)} 个（不中止迁移；可用 icacls 手动收紧）：")
            for item in summary.acl_failures:
                print(f"  ! {item.get('file', '')} {item.get('detail', '')}")
        else:
            print(f"ACL 收紧：{len(summary.acl_status)} 个文件成功")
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
