"""备份相关常量（R14 从 `scripts/migrate_cookies.py` 拆出；数值不变）。"""

from __future__ import annotations

BACKUP_DIRNAME = "credential_backups"


MANIFEST_FILENAME = "backup-manifest.json"


BACKUP_FORMAT = "jichuang-credential-backup/1"


BACKUP_SEAL_FORMAT = "jichuang-credential-backup-seal/1"


MANIFEST_FIELDS = {
    "original": "本地绝对路径（默认布局下不含用户名；restore 优先用 relative）",
    "relative": "相对数据目录的备份内路径",
    "sha256": "被封套字节的原始摘要（非明文凭证摘要）",
    "size": "被封套字节数",
    "kind": "凭证类型（account_cookies / session_cookies / xhs_cookie_text）",
    "state": "封套前的状态（plaintext / encrypted）",
    "count": "Cookie 条数（数值，不含 Cookie 名与值）",
    "sealed": "备份文件是否已封套（恒为 true）",
}
