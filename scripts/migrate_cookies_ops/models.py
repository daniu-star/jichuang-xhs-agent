"""迁移报告的数据结构（R14 从 `scripts/migrate_cookies.py` 拆出；字段不变）。"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

PLAINTEXT = "plaintext"


ENCRYPTED = "encrypted"


PROTECTED_BASE64 = "protected-base64"  # 非 Windows 的 base64 直通：不是加密


EMPTY = "empty"


UNREADABLE = "unreadable"


UNKNOWN = "unknown"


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
    # R14：--tighten-acl 的结构化结果（ok/detail/returncode），失败不中止迁移。
    acl_status: dict[str, Any] = field(default_factory=dict)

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
    # R14：--tighten-acl 的逐文件结果（只覆盖本次实际写入的文件；失败不中止迁移）。
    acl_status: list[dict[str, Any]] = field(default_factory=list)

    @property
    def plaintext_files(self) -> list[FileReport]:
        return [item for item in self.files if item.is_plaintext]

    @property
    def acl_failures(self) -> list[dict[str, Any]]:
        return [item for item in self.acl_status if not item.get("ok")]

    @property
    def failed(self) -> list[FileReport]:
        return [item for item in self.files if item.action == "failed"]
