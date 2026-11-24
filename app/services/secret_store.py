"""本机凭证静态保护。

Windows 上用当前用户 DPAPI（CryptProtectData / CryptUnprotectData）加密，
文件搬走或换用户后无法解密。非 Windows 环境没有等价的本机密钥，因此本模块
**fail-closed**：拒绝写入 ``dpapi:`` 文件，而不是用 base64 之类的可逆编码
冒充「加密」——那种写法会让运维以为凭证是密文，实际任何人都能解回明文。

**失败必须显式**（R2-7）：加密失败时不再静默返回明文——旧行为会让调用方
以为写的是密文，实际把 API Key / Cookie 明文落了盘，还没人知道。现在抛
`SecretStoreError`，由上层转成可见错误。解密失败仍返回空串（fail-closed：
拿不到可用凭证就不会发起需要认证的请求）。
"""

from __future__ import annotations

import base64
import ctypes
import logging
import os
import platform
import uuid
from ctypes import wintypes
from pathlib import Path
from typing import Optional

LOGGER = logging.getLogger(__name__)

PREFIX = "dpapi:"


class SecretStoreError(RuntimeError):
    """本机凭证加密失败。

    出现即代表「无法保证凭证以密文落盘」，调用方必须中断写入，不能降级成
    明文或空值继续，否则会静默丢失保护。
    """


def protection_available() -> bool:
    """当前平台是否有真正的静态保护（目前只有 Windows DPAPI）。"""
    return os.name == "nt"


def protection_unavailable_reason() -> str:
    """没有真正加密能力时的可读原因（供 doctor / ``/api/health`` 展示）。"""
    if protection_available():
        return ""
    return (
        f"当前平台（{platform.system() or os.name}）没有 DPAPI 等价的本机密钥；"
        "本产品拒绝用可逆编码冒充加密，因此不会写入 dpapi: 凭证文件。"
        "凭证加密能力仅在 Windows 上可用"
    )


if os.name == "nt":
    from ctypes import POINTER, Structure

    class _DataBlob(Structure):
        _fields_ = [
            ("cbData", wintypes.DWORD),
            ("pbData", POINTER(ctypes.c_ubyte)),
        ]

    _crypt32 = ctypes.windll.crypt32
    _kernel32 = ctypes.windll.kernel32

    def _blob(data: bytes):
        buffer = ctypes.create_string_buffer(data, len(data))
        return buffer, _DataBlob(len(data), ctypes.cast(buffer, POINTER(ctypes.c_ubyte)))

    def _protect(data: bytes, entropy: bytes) -> bytes:
        input_buffer, input_blob = _blob(data)
        entropy_buffer, entropy_blob = _blob(entropy)
        output_blob = _DataBlob()
        if not _crypt32.CryptProtectData(
            ctypes.byref(input_blob),
            None,
            ctypes.byref(entropy_blob),
            None,
            None,
            0,
            ctypes.byref(output_blob),
        ):
            raise OSError("CryptProtectData 失败")
        try:
            return ctypes.string_at(output_blob.pbData, output_blob.cbData)
        finally:
            _kernel32.LocalFree(output_blob.pbData)

    def _unprotect(data: bytes, entropy: bytes) -> bytes:
        input_buffer, input_blob = _blob(data)
        entropy_buffer, entropy_blob = _blob(entropy)
        output_blob = _DataBlob()
        if not _crypt32.CryptUnprotectData(
            ctypes.byref(input_blob),
            None,
            ctypes.byref(entropy_blob),
            None,
            None,
            0,
            ctypes.byref(output_blob),
        ):
            raise OSError("CryptUnprotectData 失败")
        try:
            return ctypes.string_at(output_blob.pbData, output_blob.cbData)
        finally:
            _kernel32.LocalFree(output_blob.pbData)

else:  # pragma: no cover - 本机交付是 Windows，非 Windows 一律 fail-closed
    def _protect(data: bytes, entropy: bytes) -> bytes:
        raise OSError("非 Windows 平台没有 DPAPI：拒绝用可逆编码冒充加密")

    def _unprotect(data: bytes, entropy: bytes) -> bytes:
        raise OSError("非 Windows 平台没有 DPAPI：无法解密 dpapi: 凭证")


def protect(value: str) -> str:
    """加密凭证。

    - 空值或已带前缀的值原样返回（幂等，便于重复写入同一份配置）。
    - 没有任何真正的加密能力（非 Windows）或加密失败 → 抛 `SecretStoreError`，
      **绝不返回明文、也绝不用可逆编码冒充密文**。
    """
    clean = (value or "").strip()
    if not clean or clean.startswith(PREFIX):
        return clean
    if not protection_available():
        raise SecretStoreError(protection_unavailable_reason())
    try:
        return PREFIX + base64.b64encode(_protect(clean.encode("utf-8"), b"jichuang")).decode("ascii")
    except (OSError, ValueError) as exc:
        raise SecretStoreError(
            "本机凭证加密失败（DPAPI 不可用）：为避免明文落盘已中断写入"
        ) from exc


def unprotect(value: str) -> str:
    """解密凭证；解密失败返回空串（fail-closed），并留一条告警。"""
    text = (value or "").strip()
    if not text.startswith(PREFIX):
        return text
    try:
        raw = base64.b64decode(text[len(PREFIX):])
        return _unprotect(raw, b"jichuang").decode("utf-8")
    except (OSError, ValueError, UnicodeDecodeError):
        LOGGER.warning("本机凭证解密失败：按空值处理（fail-closed）")
        return ""


def is_protected(value: str) -> bool:
    return (value or "").strip().startswith(PREFIX)


def hint(value: Optional[str]) -> str:
    clean = (value or "").strip()
    if not clean:
        return ""
    if len(clean) <= 8:
        return "••••"
    return f"••••{clean[-4:]}"


# --- 单行文本型凭证文件（Cookie header） ---------------------------------
#
# `data/xhs_cookies.txt` / `data/creator_cookie.txt` 历史上是一行明文 Cookie。
# 现在写路径一律 `dpapi:` 前缀密文；读路径兼容旧明文并**顺手**就地加密
# （懒迁移），这样已经装了旧版本的机器不需要停服手工迁移。
#
# 懒迁移是 best-effort：只读文件系统、权限不足、DPAPI 不可用都只记一条
# warning —— 读到的数据照常返回。「写不了」不等于「读不到」，否则一次
# 迁移失败就会表现成「掉登录」。
STATE_MISSING = "missing"
STATE_PLAINTEXT = "plaintext"
STATE_PROTECTED = "protected"
STATE_UNDECRYPTABLE = "undecryptable"
STATE_UNREADABLE = "unreadable"


def secret_text_state(path: "os.PathLike[str] | str") -> str:
    """返回凭证文件的保护状态（只读，不写盘、不解密）。"""
    target = Path(path)
    try:
        if not target.is_file():
            return STATE_MISSING
        raw = target.read_text(encoding="utf-8-sig").strip()
    except OSError:
        return STATE_UNREADABLE
    if not raw:
        return STATE_MISSING
    if not raw.startswith(PREFIX):
        return STATE_PLAINTEXT
    # 前缀存在但解不开（换机器 / 换 Windows 用户）——这才是需要重新扫码的情形。
    try:
        base64.b64decode(raw[len(PREFIX):])
        _unprotect(base64.b64decode(raw[len(PREFIX):]), b"jichuang")
    except (OSError, ValueError, UnicodeDecodeError):
        return STATE_UNDECRYPTABLE
    return STATE_PROTECTED


def read_secret_text(path: "os.PathLike[str] | str") -> str:
    """读单行凭证文件，返回明文；解不开时返回空串（fail-closed）。

    读到历史明文时会尝试就地加密重写；重写失败不影响本次返回。
    """
    target = Path(path)
    try:
        if not target.is_file():
            return ""
        raw = target.read_text(encoding="utf-8-sig").strip()
    except OSError:
        return ""
    if not raw:
        return ""
    if not raw.startswith(PREFIX):
        try:
            write_secret_text(target, raw)
        except (OSError, SecretStoreError):
            LOGGER.warning(
                "历史明文凭证文件就地加密失败，本次仍按明文读取：%s", target.name
            )
        return raw
    return unprotect(raw)


def write_secret_text(path: "os.PathLike[str] | str", text: str) -> None:
    """原子写入加密后的单行凭证；加密失败抛错，绝不落明文。"""
    clean = (text or "").strip()
    if not clean:
        raise ValueError("凭证内容为空")
    payload = protect(clean)
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = target.with_name(f".{target.name}.{uuid.uuid4().hex}.tmp")
    try:
        temp.write_text(payload, encoding="utf-8")
        try:
            os.chmod(temp, 0o600)
        except OSError:
            pass
        temp.replace(target)
    except BaseException:
        try:
            temp.unlink(missing_ok=True)
        except OSError:
            pass
        raise
