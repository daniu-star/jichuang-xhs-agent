"""本机 API Key 静态保护。

Windows 上用当前用户 DPAPI（CryptProtectData / CryptUnprotectData）加密，
文件搬走或换用户后无法解密；非 Windows 环境没有等价的本机密钥，保留原值，
调用方仍会按 ASCII Key 校验，不会把损坏值当成可用 Key。
"""

from __future__ import annotations

import base64
import ctypes
import os
from ctypes import wintypes
from typing import Optional

PREFIX = "dpapi:"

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

else:  # pragma: no cover - 本机交付是 Windows，非 Windows 只做兼容
    def _protect(data: bytes, entropy: bytes) -> bytes:
        return data

    def _unprotect(data: bytes, entropy: bytes) -> bytes:
        return data


def protect(value: str) -> str:
    clean = (value or "").strip()
    if not clean or clean.startswith(PREFIX):
        return clean
    try:
        return PREFIX + base64.b64encode(_protect(clean.encode("utf-8"), b"jichuang")).decode("ascii")
    except (OSError, ValueError):
        return clean


def unprotect(value: str) -> str:
    text = (value or "").strip()
    if not text.startswith(PREFIX):
        return text
    try:
        raw = base64.b64decode(text[len(PREFIX):])
        return _unprotect(raw, b"jichuang").decode("utf-8")
    except (OSError, ValueError, UnicodeDecodeError):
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
