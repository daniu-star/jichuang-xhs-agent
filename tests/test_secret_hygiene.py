"""凭证卫生不变量：Cookie 不进进程环境、不进 node argv。

R3-2：``xhs_cookie.save_cookie`` 曾把刚保存的 Cookie 写进 ``os.environ``，
使所有子进程（Node 签名器、Playwright、发布 worker）都继承到明文凭证。
现在文件是唯一权威来源，环境变量只做「摘除」不做「写入」。
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
VENDOR_ROOT = ROOT / "vendor" / "Spider_XHS"
if str(VENDOR_ROOT) not in sys.path:
    sys.path.insert(0, str(VENDOR_ROOT))

from app.config import settings  # noqa: E402
from app.services import xhs_cookie  # noqa: E402

COOKIE = "a1=SECRET_CANARY_a1; web_session=SECRET_CANARY_session"


@pytest.fixture
def cookie_file(tmp_path):
    """把 settings 指向临时 Cookie 文件（frozen dataclass 需绕过 __setattr__）。"""
    target = tmp_path / "xhs_cookies.txt"
    original = settings.xhs_cookie_file
    object.__setattr__(settings, "xhs_cookie_file", str(target))
    try:
        yield target
    finally:
        object.__setattr__(settings, "xhs_cookie_file", original)


@pytest.fixture(autouse=True)
def _no_spider_reset(monkeypatch):
    monkeypatch.setattr(xhs_cookie.spider_xhs, "_reset_client", lambda: None)


def test_save_cookie_never_writes_process_env(cookie_file, monkeypatch):
    monkeypatch.setenv("XHS_COOKIES", "a1=STALE; web_session=STALE")

    result = xhs_cookie.save_cookie(COOKIE)

    assert result["saved"] is True
    assert "XHS_COOKIES" not in os.environ, "保存后不得把凭证写进进程环境"
    # 文件仍是权威来源，settings 立刻能看到新值。
    assert cookie_file.is_file()
    assert settings.xhs_cookies == COOKIE


def test_saved_cookie_is_not_reachable_via_child_env(cookie_file, monkeypatch):
    from xhs_utils.xhs_core.runtime import node_child_env

    monkeypatch.setenv("XHS_COOKIES", COOKIE)

    xhs_cookie.save_cookie(COOKIE)

    env = node_child_env()
    assert "XHS_COOKIES" not in env
    assert "SECRET_CANARY" not in json.dumps(env)


def test_saved_cookie_is_encrypted_at_rest(cookie_file):
    xhs_cookie.save_cookie(COOKIE)

    raw = cookie_file.read_text(encoding="utf-8")
    assert raw.startswith("dpapi:")
    assert "SECRET_CANARY" not in raw
    assert settings.xhs_cookies == COOKIE


def test_undecryptable_cookie_reports_need_for_rescan(cookie_file):
    """换机器 / 换 Windows 用户后解不开：状态必须是「需要重新扫码」。"""
    cookie_file.write_text("dpapi:bm90LWEtcmVhbC1ibG9i", encoding="utf-8")

    status = xhs_cookie.get_cookie_status()

    assert status["configured"] is False
    assert status["needs_reauth"] is True
    assert "重新扫码" in status["reattach_hint"]


def test_cookie_status_reports_without_leaking_value(monkeypatch):
    monkeypatch.setenv("XHS_COOKIES", COOKIE)
    status = xhs_cookie.get_cookie_status()
    blob = json.dumps(status, ensure_ascii=False)
    assert "SECRET_CANARY" not in blob
    assert status["configured"] is True
    assert status["masked_preview"]


def test_protect_refuses_to_fake_encryption_without_dpapi(monkeypatch, tmp_path):
    """R4-10：没有 DPAPI 时必须 fail-closed，不能用可逆编码冒充密文。"""
    from app.services import secret_store

    monkeypatch.setattr(secret_store, "protection_available", lambda: False)

    with pytest.raises(secret_store.SecretStoreError):
        secret_store.protect("a1=SECRET_CANARY")

    target = tmp_path / "cookie.txt"
    with pytest.raises(secret_store.SecretStoreError):
        secret_store.write_secret_text(target, "a1=SECRET_CANARY")
    assert not target.exists(), "拒绝加密时不得留下任何文件（包括假密文）"


def test_protection_unavailable_reason_names_windows(monkeypatch):
    from app.services import secret_store

    monkeypatch.setattr(secret_store, "protection_available", lambda: False)

    reason = secret_store.protection_unavailable_reason()
    assert "Windows" in reason and "DPAPI" in reason


def test_read_secret_text_still_reads_plaintext_when_encryption_unavailable(
    monkeypatch, tmp_path
):
    """fail-closed 只针对「写」：读历史明文必须照常返回数据。"""
    from app.services import secret_store

    monkeypatch.setattr(secret_store, "protection_available", lambda: False)
    target = tmp_path / "cookie.txt"
    target.write_text("a1=SECRET_CANARY", encoding="utf-8")

    assert secret_store.read_secret_text(target) == "a1=SECRET_CANARY"
    # 不能把明文改写成可逆编码的假密文。
    assert target.read_text(encoding="utf-8") == "a1=SECRET_CANARY"
