"""R2-2 静态凭证：Cookie 必须密文落盘，且旧明文仍可读。

覆盖两类落盘位置（账号快照 `publish_accounts/<key>/cookies.json` 与会话快照
`publish_sessions/<id>/account_cookies.json`）共用的
`publish_accounts.atomic_write_cookies()` / `read_cookies()`，并锁定三条不变量：

1. 写下去的文件里**不含**明文 Cookie 值（DPAPI 密文 + 少量元数据）；
2. 加密不可用时**中断写入**，绝不降级成明文（R2-7 的失败关闭）；
3. 历史明文（顶层 list / `{"cookies": [...]}`）仍能读出来，升级不丢登录态。
"""
from __future__ import annotations

import json

import pytest

from app.services import publish_accounts, secret_store

SENTINEL = "xhs-session-value-3f9a1c0d"
META = {
    "captured_at": "2026-11-20T00:00:00+00:00",
    "creator_name": "测试账号",
    "creator_avatar": "https://example.invalid/a.png",
}


def _cookies(*, value: str = SENTINEL) -> list[dict]:
    return [
        {
            "name": "web_session",
            "value": value,
            "domain": ".xiaohongshu.com",
            "path": "/",
            "expires": 1999999999,
            "httpOnly": True,
            "secure": True,
            "sameSite": "Lax",
        },
        {
            "name": "a1",
            "value": value,
            "domain": ".xiaohongshu.com",
            "path": "/",
            "expires": 1999999999,
            "httpOnly": False,
            "secure": True,
            "sameSite": "Lax",
        },
    ]


def test_protection_is_available_here():
    """R2-2 的前提：本机 DPAPI 可用（交付形态是 Windows，其它平台跳过）。"""
    if not secret_store.protection_available():
        pytest.skip("当前平台没有 DPAPI，Cookie 静态加密用例不适用")


def test_account_snapshot_is_ciphertext_at_rest(tmp_path):
    path = tmp_path / "cookies.json"
    publish_accounts.atomic_write_cookies(path, _cookies(), meta=META)

    raw = path.read_text(encoding="utf-8")
    assert SENTINEL not in raw, "明文 Cookie 值出现在落盘文件里"
    payload = json.loads(raw)
    assert payload["schema"] == publish_accounts.COOKIE_SCHEMA
    assert payload["cookie_count"] == 2
    protected = payload[publish_accounts.COOKIE_PAYLOAD_FIELD]
    assert isinstance(protected, str) and protected.startswith("dpapi:")
    # 元数据（不含凭证）保留，便于 UI 展示与排障
    assert payload["creator_name"] == META["creator_name"]

    restored = publish_accounts.read_cookies(path)
    assert [item["name"] for item in restored] == ["web_session", "a1"]
    assert restored[0]["value"] == SENTINEL


def test_session_snapshot_is_ciphertext_at_rest(tmp_path):
    path = tmp_path / "account_cookies.json"
    publish_accounts.atomic_write_cookies(path, _cookies(), meta=META)
    raw = path.read_text(encoding="utf-8")
    assert SENTINEL not in raw
    assert publish_accounts.read_cookies(path)[1]["value"] == SENTINEL


@pytest.mark.parametrize(
    "legacy",
    [
        _cookies(),
        {"cookies": _cookies()},
        {**META, "cookies": _cookies()},
    ],
)
def test_read_cookies_accepts_legacy_plaintext(tmp_path, legacy):
    """升级前写下的明文文件必须还能读——否则等于把用户登录态读丢。"""
    path = tmp_path / "cookies.json"
    path.write_text(json.dumps(legacy, ensure_ascii=False), encoding="utf-8")
    restored = publish_accounts.read_cookies(path)
    assert len(restored) == 2
    assert restored[0]["value"] == SENTINEL


def test_protect_failure_interrupts_write(tmp_path, monkeypatch):
    """DPAPI 不可用时必须抛错且不产生任何文件，不允许明文兜底。"""
    path = tmp_path / "cookies.json"

    def boom(_value: str) -> str:
        raise secret_store.SecretStoreError("模拟 DPAPI 不可用")

    monkeypatch.setattr(secret_store, "protect", boom)
    with pytest.raises(secret_store.SecretStoreError):
        publish_accounts.atomic_write_cookies(path, _cookies(), meta=META)
    assert not path.exists()
    assert list(tmp_path.iterdir()) == []


def test_corrupt_blob_is_fail_closed(tmp_path):
    path = tmp_path / "cookies.json"
    path.write_text(
        json.dumps({"schema": 1, "protected": "dpapi:bm90LWEtcmVhbC1ibG9i"}),
        encoding="utf-8",
    )
    assert publish_accounts.read_cookies(path) == []


def test_legacy_plaintext_is_migrated_in_place(tmp_path):
    """读到历史明文时顺手加密重写：装机升级后不需要停服手工迁移。"""
    path = tmp_path / "cookies.json"
    path.write_text(
        json.dumps({**META, "cookies": _cookies()}, ensure_ascii=False),
        encoding="utf-8",
    )

    first = publish_accounts.read_cookies(path)

    assert first and first[0]["value"] == SENTINEL
    raw = path.read_text(encoding="utf-8")
    assert SENTINEL not in raw, "迁移后文件里不得再有明文 Cookie"
    assert json.loads(raw)["schema"] == publish_accounts.COOKIE_SCHEMA
    # 迁移后仍能读，且元数据没丢。
    second = publish_accounts.read_cookies(path)
    assert second and second[0]["value"] == SENTINEL
    assert publish_accounts.read_cookie_meta(path).get("creator_name") == META[
        "creator_name"
    ]


def test_migration_write_failure_still_returns_cookies(tmp_path, monkeypatch):
    """迁移是 best-effort：「写不了」绝不能表现成「读不到」（掉登录）。"""
    path = tmp_path / "cookies.json"
    path.write_text(json.dumps({"cookies": _cookies()}), encoding="utf-8")

    def boom(*_args, **_kwargs):
        raise OSError(13, "Permission denied")

    monkeypatch.setattr(publish_accounts, "atomic_write_cookies", boom)
    restored = publish_accounts.read_cookies(path)
    assert len(restored) == 2
    assert restored[0]["value"] == SENTINEL


def test_readonly_plaintext_file_still_reads(tmp_path):
    """文件被设成只读时，懒迁移失败但读取必须成功。"""
    import stat

    path = tmp_path / "cookies.json"
    path.write_text(json.dumps(_cookies(), ensure_ascii=False), encoding="utf-8")
    path.chmod(stat.S_IREAD)
    try:
        restored = publish_accounts.read_cookies(path)
        assert len(restored) == 2
    finally:
        path.chmod(stat.S_IWRITE | stat.S_IREAD)


def test_save_and_load_snapshot_roundtrip(tmp_path, monkeypatch):
    """`/api/publish` 主链路用的 save_snapshot/load_snapshot 必须密文往返。"""
    monkeypatch.setattr(publish_accounts, "_root", lambda: tmp_path / "publish_accounts")
    meta = publish_accounts.save_snapshot("密文账号", "", _cookies(), account_id="")
    directory = tmp_path / "publish_accounts" / meta["key"]
    raw = (directory / "cookies.json").read_text(encoding="utf-8")
    assert SENTINEL not in raw
    # index.json / account.json 只放元数据，不含凭证
    assert SENTINEL not in (directory / "account.json").read_text(encoding="utf-8")
    assert SENTINEL not in (tmp_path / "publish_accounts" / "index.json").read_text(
        encoding="utf-8"
    )

    snapshot = publish_accounts.load_snapshot(meta["key"])
    assert snapshot is not None
    assert len(snapshot["cookies"]) == 2
    assert snapshot["cookies"][0]["value"] == SENTINEL


def test_load_snapshot_without_cookie_file_returns_none(tmp_path, monkeypatch):
    monkeypatch.setattr(publish_accounts, "_root", lambda: tmp_path / "publish_accounts")
    meta = publish_accounts.save_snapshot("残缺账号", "", _cookies(), account_id="")
    (tmp_path / "publish_accounts" / meta["key"] / "cookies.json").unlink()
    assert publish_accounts.load_snapshot(meta["key"]) is None


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(pytest.main([__file__, "-q"]))