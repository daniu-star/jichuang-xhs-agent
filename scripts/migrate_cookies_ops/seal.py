"""备份封套的封装/解封（R14 从 `scripts/migrate_cookies.py` 拆出；逻辑逐字节不变）。"""

from __future__ import annotations

import base64
import binascii
import hashlib
import json

from app.services import secret_store

from .config import BACKUP_SEAL_FORMAT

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
