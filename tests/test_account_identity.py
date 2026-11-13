"""V2-1-01 账号身份规范化验收。

覆盖三层：
1. `app.services.account_identity` 纯函数：链接解析、身份归一化、状态语义；
2. `app.services.accounts` 服务层：三个字段独立落库、平台 ID 冲突拒绝、
   `resolve_identity` 重新解析、采集归属键与历史快照兼容；
3. `app.connectors.spider_xhs` 采集层：只接受平台用户 ID、缺 ID 不发起请求。

数据库由 `tests/conftest.py` 指向临时目录（`JICHUANG_DATA_DIR`），不触碰真实库。
"""
from __future__ import annotations

import hashlib
from datetime import datetime, timedelta, timezone

import pytest

from app.connectors.spider_xhs import SpiderXhsAdapter
from app.db import connect
from app.services import account_identity as identity
from app.services import accounts, content_gate


def _pid(seed: str) -> str:
    """生成稳定且唯一的 24 位十六进制平台用户 ID（真实平台 ID 形态）。"""
    return hashlib.md5(seed.encode("utf-8")).hexdigest()[:24]


def _profile_url(pid: str, query: str = "") -> str:
    url = f"https://www.xiaohongshu.com/user/profile/{pid}"
    return f"{url}?{query}" if query else url


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


def _note(content_id: str, *, title: str = "露营装备清单", likes: int = 100) -> dict:
    return {
        "content_id": content_id,
        "title": title,
        "body": "正文",
        "type": "image",
        "tag_list": [{"name": "露营装备"}],
        "published_at": (_now() - timedelta(days=1)).isoformat(),
        "likes": likes,
        "saves": 20,
        "comments": 5,
        "shares": 3,
    }


def _make_account(account_id: str, **overrides) -> dict:
    payload = {
        "account_id": account_id,
        "display_name": f"身份测试 {account_id}",
        "refresh_policy": "daily",
        "analysis_allowed": True,
    }
    payload.update(overrides)
    return accounts.create_watch_target(payload)


def _patch_identity(account_id: str, **fields) -> None:
    """直接改库以模拟迁移前的老数据（这些字段只有迁移/解析会写）。"""
    allowed = {"source_url", "platform_user_id", "identity_status", "identity_source"}
    assert set(fields) <= allowed, f"不支持的身份字段：{set(fields) - allowed}"
    assignments = ", ".join(f"{key} = ?" for key in fields)
    with connect() as conn:
        conn.execute(
            f"UPDATE watch_targets SET {assignments} WHERE account_id = ?",
            (*fields.values(), account_id),
        )


# --- 1. 链接解析 -----------------------------------------------------------


def test_parse_platform_user_id_covers_common_link_forms():
    pid = _pid("parse-forms")
    cases = {
        "完整主页链接": _profile_url(pid),
        "带分享参数": _profile_url(pid, "xsec_token=AB12&xsec_source=pc_search"),
        "结尾斜杠": f"{_profile_url(pid)}/",
        "锚点": f"{_profile_url(pid)}#/",
        "省略协议头": f"www.xiaohongshu.com/user/profile/{pid}",
        "分享文案夹带链接": (
            "【小红书】@某人 的主页 "
            + _profile_url(pid, "xsec_token=CD34")
            + " 复制本条信息，打开小红书查看"
        ),
        "只粘贴了 ID": pid,
    }
    for label, raw in cases.items():
        assert identity.parse_platform_user_id(raw) == pid, label


def test_parse_platform_user_id_normalises_hex_case():
    pid = _pid("parse-case")
    upper = pid.upper()
    assert identity.parse_platform_user_id(_profile_url(upper)) == pid


def test_parse_platform_user_id_returns_empty_instead_of_guessing():
    bad_inputs = [
        "",  # 空
        "   ",  # 空白
        "https://xhslink.com/a/AbCdEf12",  # 短链需要联网跳转，本地不猜测
        "https://www.xiaohongshu.com/explore/abc123",  # 笔记链接不是用户主页
        "https://www.xiaohongshu.com/user/profile/",  # 只有路径没有 ID
        "https://www.xiaohongshu.com/user/profile/stage3-crud",  # 非 24 位十六进制
        f"https://example.com/user/profile/{_pid('parse-host')}",  # 非小红书域名
        "露营账号",  # 纯昵称，不能当 ID
    ]
    for raw in bad_inputs:
        assert identity.parse_platform_user_id(raw) == "", raw


# --- 2. 身份归一化 ---------------------------------------------------------


def test_normalise_prefers_explicit_platform_user_id():
    pid = _pid("norm-explicit")
    manual = identity.normalise_account_ref(
        internal_account_key="acc-1", platform_user_id=pid, identity_source="manual"
    )
    assert manual == {
        "internal_account_key": "acc-1",
        "platform_user_id": pid,
        "identity_status": identity.IDENTITY_VERIFIED,
        "identity_source": "manual",
    }
    reused = identity.normalise_account_ref(
        internal_account_key="acc-1", platform_user_id=pid, identity_source="reused"
    )
    assert reused["identity_status"] == identity.IDENTITY_VERIFIED
    assert reused["identity_source"] == "reused"


def test_normalise_resolves_from_link_and_keeps_url_out_of_id():
    pid = _pid("norm-url")
    resolved = identity.normalise_account_ref(
        internal_account_key="acc-2", source_url=_profile_url(pid, "xsec_token=T")
    )
    assert resolved["platform_user_id"] == pid
    assert resolved["identity_status"] == identity.IDENTITY_RESOLVED
    assert resolved["identity_source"] == "url"

    # 链接被误填进平台用户 ID 字段：只解析，不把 URL 当 ID
    mis_filled = identity.normalise_account_ref(
        internal_account_key="acc-3", platform_user_id=_profile_url(pid)
    )
    assert mis_filled["platform_user_id"] == pid
    assert mis_filled["platform_user_id"] != _profile_url(pid)
    assert mis_filled["identity_source"] == "url"

    # 解析不了的链接同样不落库，状态是 unresolved
    unresolved = identity.normalise_account_ref(
        internal_account_key="acc-4", platform_user_id="https://xhslink.com/a/AbCdEf12"
    )
    assert unresolved["platform_user_id"] == ""
    assert unresolved["identity_status"] == identity.IDENTITY_UNRESOLVED


def test_normalise_marks_unverified_without_platform_id():
    only_key = identity.normalise_account_ref(internal_account_key="acc-5")
    assert only_key["platform_user_id"] == ""
    assert only_key["identity_status"] == identity.IDENTITY_UNVERIFIED

    bad_link = identity.normalise_account_ref(
        internal_account_key="acc-6", source_url="https://xhslink.com/a/AbCdEf12"
    )
    assert bad_link["platform_user_id"] == ""
    assert bad_link["identity_status"] == identity.IDENTITY_UNRESOLVED

    # 显式链接可解析、旧来源链接解析不出来：仍以显式链接为准
    pid = _pid("norm-explicit-url")
    explicit_over_bad_link = identity.normalise_account_ref(
        internal_account_key="acc-6b",
        platform_user_id=_profile_url(pid),
        source_url="https://xhslink.com/a/AbCdEf12",
    )
    assert explicit_over_bad_link["platform_user_id"] == pid
    assert explicit_over_bad_link["identity_status"] == identity.IDENTITY_RESOLVED


def test_normalise_treats_two_conflicting_links_as_conflict():
    pid_a, pid_b = _pid("norm-links-a"), _pid("norm-links-b")
    conflict = identity.normalise_account_ref(
        internal_account_key="acc-6c",
        platform_user_id=_profile_url(pid_a),
        source_url=_profile_url(pid_b),
    )
    assert conflict["identity_status"] == identity.IDENTITY_CONFLICT
    assert conflict["platform_user_id"] == ""


def test_normalise_flags_conflict_between_id_and_link():
    pid_a, pid_b = _pid("norm-conflict-a"), _pid("norm-conflict-b")
    conflict = identity.normalise_account_ref(
        internal_account_key="acc-7",
        platform_user_id=pid_a,
        source_url=_profile_url(pid_b),
    )
    assert conflict["identity_status"] == identity.IDENTITY_CONFLICT
    assert conflict["platform_user_id"] == ""  # 冲突时两个值都不接受
    assert conflict["identity_source"] == ""

    same = identity.normalise_account_ref(
        internal_account_key="acc-8",
        platform_user_id=pid_a,
        source_url=_profile_url(pid_a, "xsec_token=T"),
    )
    assert same["identity_status"] == identity.IDENTITY_VERIFIED
    assert same["platform_user_id"] == pid_a


def test_normalise_rejects_malformed_values():
    with pytest.raises(identity.IdentityError):
        identity.normalise_account_ref(
            internal_account_key="acc-9", platform_user_id="not-a-platform-id"
        )
    with pytest.raises(identity.IdentityError):
        identity.normalise_account_ref(
            internal_account_key="acc-9", identity_source="peking"
        )


# --- 3. 服务层：三字段独立保存 --------------------------------------------


def test_watch_target_stores_internal_key_platform_id_and_source_url():
    account_id, pid = "v2id-store", _pid("store")
    url = _profile_url(pid, "xsec_token=EF56&xsec_source=pc_search")
    created = _make_account(account_id, source_url=url)

    assert created["account_id"] == account_id
    assert created["internal_account_key"] == account_id
    assert created["platform_user_id"] == pid
    assert created["source_url"] == url  # 来源链接原样保留，可回溯
    assert created["identity_status"] == identity.IDENTITY_RESOLVED
    assert created["identity_source"] == "url"
    assert created["identity"]["ready_for_capture"] is True
    assert created["identity"]["status_label"] == identity.IDENTITY_LABELS[
        identity.IDENTITY_RESOLVED
    ]

    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM watch_targets WHERE account_id = ?", (account_id,)
        ).fetchone()
    assert row["internal_account_key"] == account_id
    assert row["platform_user_id"] == pid
    assert row["source_url"] == url

    listed = {item["account_id"]: item for item in accounts.list_watch_targets()}
    assert listed[account_id]["platform_user_id"] == pid
    assert listed[account_id]["internal_account_key"] == account_id


def test_watch_target_with_url_only_never_stores_url_as_platform_id():
    account_id, pid = "v2id-urlonly", _pid("urlonly")
    created = _make_account(account_id, source_url=_profile_url(pid))
    assert created["platform_user_id"] == pid
    assert created["platform_user_id"] != created["source_url"]


def test_platform_id_cannot_bind_two_internal_accounts():
    first, second = "v2id-dup-a", "v2id-dup-b"
    pid = _pid("dup")
    _make_account(first, source_url=_profile_url(pid))

    # 同一个平台账号的另一个链接形态：也不能创建第二个观察目标
    with pytest.raises(accounts.WatchTargetError):
        _make_account(
            second, source_url=_profile_url(pid, "xsec_token=XYZ&xsec_source=pc_search")
        )
    with pytest.raises(accounts.WatchTargetError):
        _make_account(second, platform_user_id=pid)

    with pytest.raises(accounts.WatchTargetError):
        accounts.get_watch_target(second)  # 冲突时整条创建被拒绝

    with connect() as conn:
        owners = [
            row["account_id"]
            for row in conn.execute(
                "SELECT account_id FROM watch_targets WHERE platform_user_id = ?",
                (pid,),
            ).fetchall()
        ]
    assert owners == [first]


def test_update_rejects_conflicting_platform_id_and_keeps_record():
    owner_id, other_id = "v2id-upd-owner", "v2id-upd-other"
    pid = _pid("upd-owner")
    _make_account(owner_id, source_url=_profile_url(pid))
    _make_account(other_id)

    with pytest.raises(accounts.WatchTargetError):
        accounts.update_watch_target(other_id, {"platform_user_id": pid})

    kept = accounts.get_watch_target(other_id)
    assert kept["platform_user_id"] == ""
    assert kept["identity_status"] == identity.IDENTITY_UNVERIFIED
    assert kept["identity_source"] == ""


def test_update_can_confirm_platform_id_but_link_cannot_silently_change_it():
    account_id, pid, other_pid = "v2id-upd-set", _pid("upd-set"), _pid("upd-other")
    _make_account(account_id)

    confirmed = accounts.update_watch_target(account_id, {"platform_user_id": pid})
    assert confirmed["platform_user_id"] == pid
    assert confirmed["identity_status"] == identity.IDENTITY_VERIFIED
    assert confirmed["identity_source"] == "manual"

    # 来源链接指向另一个平台账号：拒绝，不覆盖已确认身份
    with pytest.raises(accounts.WatchTargetError):
        accounts.update_watch_target(
            account_id, {"source_url": _profile_url(other_pid)}
        )
    assert accounts.get_watch_target(account_id)["platform_user_id"] == pid

    # 同一账号的另一种链接形态：允许更新链接，平台 ID 不变
    updated = accounts.update_watch_target(
        account_id, {"source_url": _profile_url(pid, "xsec_token=T&xsec_source=pc_search")}
    )
    assert updated["platform_user_id"] == pid
    assert "xsec_token" in updated["source_url"]


def test_update_accepts_link_in_platform_id_field_and_keeps_it_as_source():
    account_id, pid = "v2id-upd-url", _pid("upd-url")
    _make_account(account_id, source_url="https://xhslink.com/a/AbCdEf12")

    updated = accounts.update_watch_target(
        account_id, {"platform_user_id": _profile_url(pid, "xsec_token=T")}
    )
    assert updated["platform_user_id"] == pid
    assert updated["platform_user_id"] != updated["source_url"]
    # 用户填进 ID 字段的链接被保留为来源链接，便于回溯
    assert updated["source_url"] == _profile_url(pid, "xsec_token=T")
    assert updated["identity_status"] == identity.IDENTITY_RESOLVED
    assert updated["identity_source"] == "url"


def test_create_accepts_link_in_platform_id_field_and_keeps_it_as_source():
    account_id, pid = "v2id-create-url", _pid("create-url")
    created = _make_account(account_id, platform_user_id=_profile_url(pid))
    assert created["platform_user_id"] == pid
    assert created["source_url"] == _profile_url(pid)
    assert created["identity"]["ready_for_capture"] is True


# --- 4. 服务层：resolve_identity ------------------------------------------


def test_resolve_identity_parses_legacy_url_and_is_idempotent():
    account_id, pid = "v2id-resolve", _pid("resolve")
    _make_account(account_id, source_url="https://xhslink.com/a/AbCdEf12")
    assert accounts.get_watch_target(account_id)["identity_status"] == (
        identity.IDENTITY_UNRESOLVED
    )
    # 迁移前的老行：只有来源链接、状态为 legacy/unverified
    _patch_identity(
        account_id,
        source_url=_profile_url(pid, "xsec_token=TOKEN"),
        platform_user_id="",
        identity_status="unverified",
        identity_source="legacy",
    )

    result = accounts.resolve_identity(account_id)
    assert result["updated"] is True
    assert result["platform_user_id"] == pid
    assert result["identity_status"] == identity.IDENTITY_RESOLVED
    assert result["identity_source"] == "url"
    assert result["requires_manual_review"] is False
    assert result["source_url"] == _profile_url(pid, "xsec_token=TOKEN")
    assert accounts.get_watch_target(account_id)["platform_user_id"] == pid

    again = accounts.resolve_identity(account_id)
    assert again["updated"] is False
    assert again["platform_user_id"] == pid


def test_resolve_identity_reports_failure_without_guessing():
    no_link, bad_link = "v2id-resolve-none", "v2id-resolve-bad"
    _make_account(no_link)
    _make_account(bad_link, source_url="https://xhslink.com/a/AbCdEf12")

    none_result = accounts.resolve_identity(no_link)
    assert none_result["platform_user_id"] == ""
    assert none_result["identity_status"] == identity.IDENTITY_UNVERIFIED
    assert none_result["requires_manual_review"] is True
    assert "没有来源链接" in none_result["reason"]

    bad_result = accounts.resolve_identity(bad_link)
    assert bad_result["platform_user_id"] == ""
    assert bad_result["identity_status"] == identity.IDENTITY_UNRESOLVED
    assert bad_result["requires_manual_review"] is True
    assert accounts.get_watch_target(bad_link)["platform_user_id"] == ""


def test_resolve_identity_detects_conflict_without_overwriting():
    owner_id, other_id = "v2id-conflict-owner", "v2id-conflict-other"
    pid = _pid("conflict")
    _make_account(owner_id, source_url=_profile_url(pid))
    _make_account(other_id, source_url="https://xhslink.com/a/AbCdEf12")
    # 老数据：链接指向已被别的内部账号占用的平台 ID
    _patch_identity(
        other_id,
        source_url=_profile_url(pid),
        identity_status="unverified",
        identity_source="legacy",
    )

    result = accounts.resolve_identity(other_id)
    assert result["identity_status"] == identity.IDENTITY_CONFLICT
    assert result["platform_user_id"] == ""
    assert result["conflict_with"] == owner_id
    assert result["requires_manual_review"] is True

    # 双方都没有被覆盖
    assert accounts.get_watch_target(owner_id)["platform_user_id"] == pid
    assert accounts.get_watch_target(other_id)["platform_user_id"] == ""
    assert accounts.get_watch_target(other_id)["identity_status"] == (
        identity.IDENTITY_CONFLICT
    )


def test_resolve_identity_does_not_override_confirmed_id():
    account_id, pid, other_pid = "v2id-resolve-keep", _pid("keep"), _pid("keep-other")
    _make_account(account_id, platform_user_id=pid)
    _patch_identity(account_id, source_url=_profile_url(other_pid))

    result = accounts.resolve_identity(account_id)
    assert result["updated"] is False
    assert result["platform_user_id"] == pid
    assert result["requires_manual_review"] is True
    assert result["candidate_platform_user_id"] == other_pid
    assert accounts.get_watch_target(account_id)["platform_user_id"] == pid


# --- 5. 采集归属：快照/作者使用平台用户 ID --------------------------------


def _snapshot_author(content_id: str) -> str:
    with connect() as conn:
        row = conn.execute(
            "SELECT author_id FROM note_snapshots WHERE content_id = ?", (content_id,)
        ).fetchone()
    return str(row["author_id"]) if row else ""


def test_capture_uses_platform_user_id_as_author_key():
    account_id, pid = "v2id-capture", _pid("capture")
    _make_account(account_id, source_url=_profile_url(pid))

    result = accounts.capture_account(
        account_id,
        {"notes": [_note(f"{account_id}-n1")], "account": {"name": "账号A"}},
        captured_at=_now().isoformat(),
    )
    assert result["author_key"] == pid
    assert result["identity"]["warning"] == ""
    assert _snapshot_author(f"{account_id}-n1") == pid

    with connect() as conn:
        author = conn.execute(
            "SELECT author_id FROM authors WHERE author_id = ?", (pid,)
        ).fetchone()
    assert author is not None  # 作者也挂在平台用户 ID 上

    summary = accounts.account_summary(account_id, days=30)
    assert summary["sample_size"] == 1
    assert summary["identity"]["platform_user_id"] == pid


def test_capture_without_platform_id_keeps_internal_key_and_records_reason():
    account_id = "v2id-capture-legacy"
    _make_account(account_id, source_url="https://xhslink.com/a/AbCdEf12")

    result = accounts.capture_account(
        account_id,
        {"notes": [_note(f"{account_id}-n1")], "account": {}},
        captured_at=_now().isoformat(),
    )
    assert result["author_key"] == account_id  # 内部键，不是链接
    assert result["identity"]["platform_user_id"] == ""
    assert result["identity"]["requires_manual_review"] is True
    assert "平台用户 ID" in result["identity"]["warning"]
    assert _snapshot_author(f"{account_id}-n1") == account_id


def test_capture_repairs_status_claiming_verified_without_platform_id():
    account_id = "v2id-capture-repair"
    _make_account(account_id)
    # 模拟脏数据：状态说已验证，却没有平台用户 ID
    _patch_identity(account_id, identity_status="verified")

    accounts.capture_account(
        account_id,
        {"notes": [_note(f"{account_id}-n1")], "account": {}},
        captured_at=_now().isoformat(),
    )
    repaired = accounts.get_watch_target(account_id)
    assert repaired["platform_user_id"] == ""
    assert repaired["identity_status"] == identity.IDENTITY_UNVERIFIED


def test_summary_reads_history_written_under_internal_key():
    account_id, pid = "v2id-history", _pid("history")
    _make_account(account_id, source_url="https://xhslink.com/a/AbCdEf12")
    accounts.capture_account(
        account_id,
        {"notes": [_note(f"{account_id}-n1")], "account": {}},
        captured_at=_now().isoformat(),
    )
    # 之后补上平台 ID：历史快照仍按内部键归属，不能被读丢
    _patch_identity(account_id, source_url=_profile_url(pid))
    accounts.resolve_identity(account_id)
    accounts.capture_account(
        account_id,
        {"notes": [_note(f"{account_id}-n2")], "account": {}},
        captured_at=_now().isoformat(),
    )
    assert _snapshot_author(f"{account_id}-n1") == account_id
    assert _snapshot_author(f"{account_id}-n2") == pid
    assert accounts.account_summary(account_id, days=30)["sample_size"] == 2


# --- 6. 采集入口：使用平台用户 ID，缺 ID 不发起请求 ----------------------


class _FakeSpider:
    def __init__(self, notes: list[dict] | None = None) -> None:
        self.notes = notes or []
        self.calls: list[tuple] = []

    def fetch_user_notes(self, platform_user_id: str = "", limit: int = 30, *, source_url: str = ""):
        self.calls.append(("notes", platform_user_id, limit, source_url))
        return list(self.notes)

    def fetch_user_profile(self, platform_user_id: str = ""):
        self.calls.append(("profile", platform_user_id))
        return {"author_id": platform_user_id, "name": "账号A"}


def test_fetch_account_via_spider_passes_platform_user_id(monkeypatch):
    account_id, pid = "v2id-fetch", _pid("fetch")
    url = _profile_url(pid, "xsec_token=T1&xsec_source=pc_search")
    _make_account(account_id, source_url=url)
    fake = _FakeSpider(notes=[_note(f"{account_id}-n1")])
    monkeypatch.setattr("app.connectors.spider_xhs.spider_xhs", fake)

    payload = accounts.fetch_account_via_spider(account_id, 7)
    assert payload["account"]["author_id"] == pid
    assert fake.calls == [
        ("notes", pid, 7, url),
        ("profile", pid),
    ]
    for call in fake.calls:
        assert url not in call[1]  # 平台接口不会收到完整链接


def test_fetch_account_via_spider_resolves_legacy_url_before_request(monkeypatch):
    account_id, pid = "v2id-fetch-legacy", _pid("fetch-legacy")
    _make_account(account_id)
    _patch_identity(
        account_id,
        source_url=_profile_url(pid),
        platform_user_id="",
        identity_status="unverified",
        identity_source="legacy",
    )
    fake = _FakeSpider()
    monkeypatch.setattr("app.connectors.spider_xhs.spider_xhs", fake)

    payload = accounts.fetch_account_via_spider(account_id, 5)
    assert payload["account"]["author_id"] == pid
    assert fake.calls[0][1] == pid
    assert accounts.get_watch_target(account_id)["platform_user_id"] == pid


def test_fetch_account_via_spider_stops_without_platform_id(monkeypatch):
    account_id = "v2id-fetch-missing"
    _make_account(account_id)  # 没有来源链接，也没有平台用户 ID
    fake = _FakeSpider()
    monkeypatch.setattr("app.connectors.spider_xhs.spider_xhs", fake)

    with pytest.raises(ValueError, match="平台用户 ID"):
        accounts.fetch_account_via_spider(account_id, 5)
    assert fake.calls == []  # 缺 ID 时不发起任何请求


def test_missing_platform_id_is_classified_and_pauses_account(monkeypatch):
    account_id = "v2id-collect-missing"
    _make_account(account_id, refresh_policy="hourly")

    def fake_fetch(fetch_account_id: str, limit: int) -> dict:
        raise identity.IdentityError(
            "观察账号缺少平台用户 ID，无法采集：来源链接无法解析", code="platform_user_id_missing"
        )

    monkeypatch.setattr(accounts, "fetch_account_via_spider", fake_fetch)
    result = accounts.collect_due_targets()
    entry = next(item for item in result["results"] if item["account_id"] == account_id)
    assert entry["ok"] is False
    assert entry["error_type"] == "identity_unverified"
    assert entry["paused"] is True
    assert accounts.get_watch_target(account_id)["status"] == accounts.STATUS_PAUSED


# --- 7. 选题复制检测：复用发布闸门规则（task 1-04） ----------------------


def _proposal_count(account_id: str) -> int:
    with connect() as conn:
        return int(
            conn.execute(
                "SELECT COUNT(*) AS n FROM account_topic_proposals WHERE account_id = ?",
                (account_id,),
            ).fetchone()["n"]
        )


def test_copy_guard_reuses_publish_gate_rule_version():
    account_id, pid = "v2id-copy-ok", _pid("copy-ok")
    _make_account(account_id, source_url=_profile_url(pid))
    accounts.capture_account(
        account_id,
        {"notes": [_note(f"{account_id}-n1", title=f"目标原文标题{account_id}")]},
        captured_at=_now().isoformat(),
    )

    proposal = accounts.propose_topic(
        account_id, {"title": f"原创选题{account_id}", "angle": "从供应链视角重做"}
    )
    report = proposal["evidence"]["copy_guard"]
    # 规则版本只有一处来源：与发布闸门同一常量
    assert report["rule_version"] == content_gate.COPY_GUARD_VERSION
    assert report["scope"] == "target_account"
    assert report["source_content_ids"] == []
    assert report["hits"] == []
    # 选题没有正文可比对：必须是 insufficient，不能算 pass
    assert report["data_status"] == content_gate.INSUFFICIENT
    assert report["status"] == content_gate.INSUFFICIENT
    assert report["status"] != content_gate.PASS
    assert any("正文" in reason for reason in report["insufficient_reasons"])
    assert report["observed"]["count"] >= 1
    assert proposal["evidence"]["copied_text"] is False

    # 报告随选题一起落库，事后可审计
    from app.db import json_load

    with connect() as conn:
        row = conn.execute(
            "SELECT evidence_json FROM account_topic_proposals WHERE id = ?",
            (proposal["id"],),
        ).fetchone()
    stored = json_load(row["evidence_json"], {})
    assert stored["copy_guard"]["rule_version"] == content_gate.COPY_GUARD_VERSION


def test_copy_guard_blocks_title_copied_from_target_account():
    account_id, pid = "v2id-copy-block", _pid("copy-block")
    _make_account(account_id, source_url=_profile_url(pid))
    title = f"目标原文标题{account_id}"
    accounts.capture_account(
        account_id,
        {"notes": [_note(f"{account_id}-n1", title=title)]},
        captured_at=_now().isoformat(),
    )

    before = _proposal_count(account_id)
    with pytest.raises(accounts.WatchTargetError) as excinfo:
        # 只差空白：旧实现按原字符串比较会漏判，规范化哈希必须命中
        accounts.propose_topic(account_id, {"title": f"  {title} "})
    message = str(excinfo.value)
    assert content_gate.COPY_GUARD_VERSION in message
    assert f"{account_id}-n1" in message  # 命中来源 content_id 可见
    assert _proposal_count(account_id) == before  # 复制被拒绝，不落库


def test_copy_guard_only_blocks_hits_from_target_account():
    owner_id, pid = "v2id-copy-owner", _pid("copy-owner")
    other_id = "v2id-copy-other"
    title = f"同题标题{owner_id}"
    _make_account(owner_id, source_url=_profile_url(pid))
    accounts.capture_account(
        owner_id,
        {"notes": [_note(f"{owner_id}-n1", title=title)]},
        captured_at=_now().isoformat(),
    )
    _make_account(other_id)

    # 同一标题属于另一个被观察账号：对当前账号不算复制，只留提示计数
    proposal = accounts.propose_topic(other_id, {"title": title})
    report = proposal["evidence"]["copy_guard"]
    assert report["scope"] == "target_account"
    assert report["hits"] == []
    assert report["source_content_ids"] == []
    assert report["other_observed_hits"] >= 1
    assert report["status"] != content_gate.BLOCK


def test_copy_guard_keeps_hard_reject_of_source_material_fields():
    account_id = "v2id-copy-fields"
    _make_account(account_id)
    for field, value in (
        ("body", "对方完整原文"),
        ("content", "对方完整原文"),
        ("media_refs", ["https://x/1.jpg"]),
        ("images", ["https://x/1.jpg"]),
        ("music", {"music_id": "m1"}),
        ("copy_text", "对方完整原文"),
    ):
        with pytest.raises(accounts.WatchTargetError):
            accounts.propose_topic(account_id, {"title": "另一个标题", field: value})
    assert _proposal_count(account_id) == 0



# --- 8. 采集适配器：只接受平台用户 ID ------------------------------------


class _FakeClient:
    def __init__(self, pages: list[tuple] | None = None, profile: tuple | None = None) -> None:
        self.pages = list(pages or [])
        self.profile = profile or (True, "", {"data": {"basic_info": {"nickname": "账号A"}}})
        self.note_calls: list[tuple] = []
        self.profile_calls: list[str] = []

    def get_user_note_info(self, user_id, cursor, xsec_token, xsec_source, proxies=None):
        self.note_calls.append((user_id, cursor, xsec_token, xsec_source))
        index = min(len(self.note_calls) - 1, len(self.pages) - 1)
        return self.pages[index]

    def get_user_info(self, user_id, proxies=None):
        self.profile_calls.append(user_id)
        return self.profile


def _forbid_client(monkeypatch, adapter: SpiderXhsAdapter) -> list[int]:
    created: list[int] = []

    def boom():
        created.append(1)
        raise AssertionError("缺少平台用户 ID 时不应创建客户端")

    monkeypatch.setattr(adapter, "_get_client", boom)
    return created


def test_connector_notes_requires_platform_user_id(monkeypatch):
    pid = _pid("conn-missing")
    adapter = SpiderXhsAdapter()
    created = _forbid_client(monkeypatch, adapter)

    for kwargs in (
        {},
        {"platform_user_id": ""},
        {"platform_user_id": "   "},
        {"platform_user_id": "https://xhslink.com/a/AbCdEf12"},  # 短链无 ID，不兜底
        {"platform_user_id": "", "source_url": "https://www.xiaohongshu.com/explore/abc"},
    ):
        with pytest.raises(identity.IdentityError):
            adapter.fetch_user_notes(**kwargs)
    assert created == []


def test_connector_notes_passes_platform_user_id_and_xsec_params(monkeypatch):
    pid = _pid("conn-ok")
    page = (
        True,
        "",
        {
            "data": {
                "notes": [
                    {
                        "id": "n1",
                        "note_card": {
                            "display_title": "标题",
                            "desc": "正文",
                            "user": {"user_id": pid, "nickname": "账号A"},
                        },
                    }
                ],
                "has_more": False,
            }
        },
    )
    client = _FakeClient(pages=[page])
    adapter = SpiderXhsAdapter()
    monkeypatch.setattr(adapter, "_get_client", lambda: client)

    notes = adapter.fetch_user_notes(
        pid,
        5,
        source_url=_profile_url(pid, "xsec_token=TOKEN9&xsec_source=pc_user"),
    )
    assert len(notes) == 1
    assert client.note_calls == [(pid, "", "TOKEN9", "pc_user")]

    # 兼容旧调用：第一个参数仍是主页链接时只解析出 ID，绝不把 URL 传给平台
    client.note_calls.clear()
    legacy_notes = adapter.fetch_user_notes(_profile_url(pid, "xsec_token=T2"), 5)
    assert len(legacy_notes) == 1
    assert client.note_calls == [(pid, "", "T2", "pc_search")]


def test_connector_notes_rejects_mismatched_source_url(monkeypatch):
    pid_a, pid_b = _pid("conn-mismatch-a"), _pid("conn-mismatch-b")
    client = _FakeClient(pages=[(True, "", {"data": {"notes": [], "has_more": False}})])
    adapter = SpiderXhsAdapter()
    monkeypatch.setattr(adapter, "_get_client", lambda: client)

    with pytest.raises(identity.IdentityError):
        adapter.fetch_user_notes(pid_a, 5, source_url=_profile_url(pid_b))
    assert client.note_calls == []


def test_connector_profile_refuses_url_and_missing_id(monkeypatch):
    pid = _pid("conn-profile")
    adapter = SpiderXhsAdapter()
    created = _forbid_client(monkeypatch, adapter)

    with pytest.raises(identity.IdentityError):
        adapter.fetch_user_profile("")
    with pytest.raises(identity.IdentityError):
        adapter.fetch_user_profile(_profile_url(pid))
    with pytest.raises(identity.IdentityError):
        adapter.fetch_user_profile("https://xhslink.com/a/AbCdEf12")
    assert created == []


def test_connector_profile_accepts_platform_user_id(monkeypatch):
    pid = _pid("conn-profile-ok")
    client = _FakeClient()
    adapter = SpiderXhsAdapter()
    monkeypatch.setattr(adapter, "_get_client", lambda: client)

    profile = adapter.fetch_user_profile(pid)
    assert client.profile_calls == [pid]
    assert profile["author_id"] == pid
