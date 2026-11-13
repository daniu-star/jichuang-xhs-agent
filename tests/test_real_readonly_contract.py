"""V2-2-01 真实只读契约：能力五元组、失败六分类、只读边界与零写入。

这些用例全部用假响应/monkeypatch，不访问小红书、不需要真实 Cookie。
真实平台能力只能由真实运行证明，本文件不把 C 级测试写成 A 级能力。
"""
from __future__ import annotations

import ast
import importlib.util
import io
import json
import sqlite3
import uuid
from pathlib import Path
from types import SimpleNamespace

import pytest

from app.connectors import spider_xhs as connector
from app.connectors.spider_xhs import ConnectorError, SpiderXhsAdapter
from app.db import connect
from app.services import collection

ROOT = Path(__file__).resolve().parents[1]

FACT_KEYS = (
    "deps_installed",
    "cookie_configured",
    "cookie_usable",
    "network_reachable",
    "real_collection_available",
)
# 仅用于测试的假值，不是真实 Cookie；仍要断言它不会出现在证据里。
FAKE_SESSION = "fake-session-token-for-leak-check"
FAKE_COOKIE = f"a1=fake-a1-value; web_session={FAKE_SESSION}"
ROW_TABLES = (
    "collection_runs",
    "raw_notes",
    "note_snapshots",
    "author_snapshots",
    "action_logs",
    "collection_failures",
)
FORBIDDEN_IMPORT_MARKERS = ("publish", "publisher", "publishing", "publish_worker")


# --- 公共夹具 ---------------------------------------------------------------


@pytest.fixture
def settings_override(monkeypatch, tmp_path):
    """替换连接器读到的 settings，避免依赖本机 .env 与真实 Cookie 文件。"""

    def _install(*, cookies: str = "", cookie_file: str = "") -> SimpleNamespace:
        spider_dir = tmp_path / "Spider_XHS"
        spider_dir.mkdir(exist_ok=True)
        fake = SimpleNamespace(
            spider_dir=spider_dir,
            xhs_cookies=cookies,
            xhs_cookie_file=cookie_file,
            xhs_proxy="",
            enable_xhs_publish=False,
        )
        monkeypatch.setattr(connector, "settings", fake)
        monkeypatch.delenv("XHS_COOKIES", raising=False)
        return fake

    return _install


@pytest.fixture
def deps_present(monkeypatch):
    """把上游依赖标记为已安装；真实环境是否存在由 `--dry-run` 如实报告。"""
    monkeypatch.setattr(connector.importlib.util, "find_spec", lambda name: object())


@pytest.fixture
def adapter(monkeypatch):
    instance = SpiderXhsAdapter()
    monkeypatch.setattr(connector.time, "sleep", lambda *_: None)
    return instance


def _network_ok(_self) -> dict:
    return {"ok": True, "status": 200, "proxy_mode": "direct"}


def _cookie_ok(_self) -> dict:
    return {"ok": True, "category": "ok", "endpoint": "/api/sns/web/v2/user/me"}


def _assert_fact_shape(snapshot: dict) -> None:
    for key in FACT_KEYS:
        fact = snapshot[key]
        assert isinstance(fact["ok"], bool), key
        assert isinstance(fact["reason"], str) and fact["reason"], key
        evidence = fact["evidence"]
        assert evidence["method"], key
        assert evidence["checked_at"], key
        assert isinstance(evidence["detail"], dict), key


def _inject(adapter: SpiderXhsAdapter, client) -> object:
    adapter._get_client = lambda: client
    return client


class _SearchClient:
    def __init__(self, result) -> None:
        self.result = result
        self.search_calls = 0

    def search_some_note(self, keyword, limit, sort_type_choice=0, proxies=None):
        self.search_calls += 1
        if isinstance(self.result, Exception):
            raise self.result
        return self.result


class _NotesClient:
    def __init__(self, pages) -> None:
        self.pages = list(pages)
        self.calls = 0

    def get_user_note_info(self, user_id, cursor, xsec_token, xsec_source, proxies=None):
        self.calls += 1
        return self.pages[min(self.calls - 1, len(self.pages) - 1)]


# --- 能力五元组：依赖缺失 / Cookie 缺失 / Cookie 过期 ----------------------


def test_capabilities_dependency_missing(monkeypatch, settings_override):
    settings_override(cookies=FAKE_COOKIE)
    monkeypatch.setattr(connector.importlib.util, "find_spec", lambda name: None)
    monkeypatch.setattr(
        SpiderXhsAdapter,
        "_probe_cookie_online",
        lambda self: pytest.fail("依赖缺失时不得发起在线 Cookie 校验"),
    )
    monkeypatch.setattr(SpiderXhsAdapter, "_probe_network", _network_ok)

    snapshot = connector.spider_xhs.capability_snapshot(probe_online=True)

    assert snapshot["deps_installed"]["ok"] is False
    assert "缺少依赖" in snapshot["deps_installed"]["reason"]
    assert snapshot["cookie_configured"]["ok"] is True
    assert snapshot["cookie_usable"]["ok"] is False
    assert "依赖缺失" in snapshot["cookie_usable"]["reason"]
    assert snapshot["network_reachable"]["ok"] is True
    assert snapshot["real_collection_available"]["ok"] is False
    _assert_fact_shape(snapshot)
    # 证据里只能出现字段名/长度，不能出现 Cookie 值
    assert FAKE_SESSION not in json.dumps(snapshot, ensure_ascii=False)


def test_capabilities_cookie_missing(monkeypatch, settings_override, deps_present):
    settings_override(cookies="")
    monkeypatch.setattr(
        SpiderXhsAdapter,
        "_probe_cookie_online",
        lambda self: pytest.fail("Cookie 未配置时不得发起联网校验"),
    )
    monkeypatch.setattr(SpiderXhsAdapter, "_probe_network", _network_ok)

    snapshot = connector.spider_xhs.capability_snapshot(probe_online=True)

    assert snapshot["deps_installed"]["ok"] is True
    assert snapshot["cookie_configured"]["ok"] is False
    assert "未配置 Cookie" in snapshot["cookie_configured"]["reason"]
    assert snapshot["cookie_usable"]["ok"] is False
    assert snapshot["network_reachable"]["ok"] is True
    assert snapshot["real_collection_available"]["ok"] is False
    assert "Cookie" in "".join(snapshot["summary"]["blocking_reasons"])
    _assert_fact_shape(snapshot)


def test_capabilities_cookie_expired(monkeypatch, settings_override, deps_present):
    settings_override(cookies=FAKE_COOKIE)
    monkeypatch.setattr(
        SpiderXhsAdapter,
        "_probe_cookie_online",
        lambda self: {
            "ok": False,
            "category": "login_required",
            "error": "小红书登录状态已失效，请更新 Cookie 后重试",
            "stopped_reason": "login_required: 登录失效",
        },
    )
    monkeypatch.setattr(SpiderXhsAdapter, "_probe_network", _network_ok)

    snapshot = connector.spider_xhs.capability_snapshot(probe_online=True)

    assert snapshot["deps_installed"]["ok"] is True
    assert snapshot["cookie_configured"]["ok"] is True
    assert snapshot["cookie_usable"]["ok"] is False
    assert snapshot["cookie_usable"]["category"] == "login_required"
    assert "在线校验失败" in snapshot["cookie_usable"]["reason"]
    assert "登录" in snapshot["cookie_usable"]["reason"]
    assert snapshot["cookie_usable"]["evidence"]["detail"]["category"] == "login_required"
    assert snapshot["network_reachable"]["ok"] is True
    assert snapshot["real_collection_available"]["ok"] is False
    assert FAKE_SESSION not in json.dumps(snapshot, ensure_ascii=False)
    _assert_fact_shape(snapshot)


def test_capabilities_cookie_valid(monkeypatch, settings_override, deps_present):
    settings_override(cookies=FAKE_COOKIE)
    monkeypatch.setattr(SpiderXhsAdapter, "_probe_cookie_online", _cookie_ok)
    monkeypatch.setattr(SpiderXhsAdapter, "_probe_network", _network_ok)

    snapshot = connector.spider_xhs.capability_snapshot(probe_online=True)

    assert snapshot["cookie_usable"]["ok"] is True
    assert snapshot["real_collection_available"]["ok"] is True
    assert snapshot["summary"]["ready"] is True
    assert snapshot["summary"]["blocking_reasons"] == []
    assert FAKE_SESSION not in json.dumps(snapshot, ensure_ascii=False)


def test_cached_client_is_rechecked_for_fresh_cookie_evidence(
    monkeypatch, settings_override, deps_present, adapter
):
    """缓存客户端不能把旧登录态当成本次在线证据；必须再请求一次 user/me。"""
    settings_override(cookies=FAKE_COOKIE)
    monkeypatch.setattr(SpiderXhsAdapter, "_probe_network", _network_ok)

    class _CachedClient:
        def __init__(self) -> None:
            self.calls = 0

        def get_user_me(self, proxies=None):
            self.calls += 1
            return False, "登录已过期", {}

    client = _CachedClient()
    adapter._client = client
    adapter._get_client = lambda: client

    snapshot = adapter.capability_snapshot(probe_online=True)

    assert client.calls == 1
    assert snapshot["cookie_usable"]["ok"] is False
    assert snapshot["cookie_usable"]["category"] == "login_required"


def test_capabilities_offline_marks_would_be_online_facts_unverified(
    monkeypatch, settings_override, deps_present
):
    settings_override(cookies=FAKE_COOKIE)
    monkeypatch.setattr(
        SpiderXhsAdapter,
        "_probe_network",
        lambda self: pytest.fail("probe_online=False 不得联网"),
    )
    monkeypatch.setattr(
        SpiderXhsAdapter,
        "_probe_cookie_online",
        lambda self: pytest.fail("probe_online=False 不得联网"),
    )

    snapshot = connector.spider_xhs.capability_snapshot(probe_online=False)

    assert snapshot["cookie_configured"]["ok"] is True
    assert snapshot["cookie_usable"]["ok"] is False
    assert "未执行在线校验" in snapshot["cookie_usable"]["reason"]
    assert snapshot["network_reachable"]["ok"] is False
    assert "未执行联网探测" in snapshot["network_reachable"]["reason"]
    assert snapshot["real_collection_available"]["ok"] is False
    _assert_fact_shape(snapshot)


def test_cookie_missing_required_names_is_not_usable(
    monkeypatch, settings_override, deps_present
):
    settings_override(cookies="only=one-field")
    monkeypatch.setattr(
        SpiderXhsAdapter,
        "_probe_cookie_online",
        lambda self: pytest.fail("Cookie 结构不完整时不得联网校验"),
    )
    monkeypatch.setattr(SpiderXhsAdapter, "_probe_network", _network_ok)

    snapshot = connector.spider_xhs.capability_snapshot(probe_online=True)

    assert snapshot["cookie_usable"]["ok"] is False
    assert "a1" in snapshot["cookie_usable"]["reason"]
    assert "web_session" in snapshot["cookie_usable"]["reason"]


# --- 六类失败分类：每类都停止或单独归类 ------------------------------------


def test_failure_classes_cover_six_categories():
    for name in (
        "network",
        "login_required",
        "captcha",
        "structure_changed",
        "empty_result",
        "unknown",
    ):
        assert name in collection.FAILURE_CLASSES
        assert name in collection.ERROR_POLICY
        assert collection.failure_policy(name)["category"] == name

    # 历史名称仍可回溯，但分类统一到规范类别
    assert collection.failure_class("login_expired") == "login_required"
    assert collection.failure_class("network_transient") == "network"
    assert collection.classify_failure("connection timed out") == "network"
    assert collection.classify_failure("captcha required") == "captcha"
    assert collection.classify_failure("300012 登录已过期") == "login_required"
    assert collection.classify_failure("页面结构可能已变化") == "structure_changed"
    assert collection.classify_failure("完全无法归类的异常") == "unknown"


@pytest.mark.parametrize(
    ("message", "category"),
    [
        ("300012 登录已过期", "login_required"),
        ("请完成验证码后重试", "captcha"),
    ],
)
def test_search_stops_on_login_or_captcha_without_retry(
    adapter, message, category
):
    client = _inject(adapter, _SearchClient((False, message, None)))

    with pytest.raises(ConnectorError) as caught:
        adapter.search("通勤穿搭")

    assert caught.value.category == category
    assert caught.value.retryable is False
    assert caught.value.stopped_reason
    assert client.search_calls == 1


def test_search_stops_on_structure_change_without_retry(adapter):
    client = _inject(adapter, _SearchClient((True, "", None)))

    with pytest.raises(ConnectorError) as caught:
        adapter.search("通勤穿搭")

    assert caught.value.category == "structure_changed"
    assert caught.value.retryable is False
    assert caught.value.stopped_reason
    assert client.search_calls == 1


def test_fetch_user_notes_stops_on_structure_change_without_retry(adapter):
    client = _inject(
        adapter,
        _NotesClient([(True, "", {"data": {"has_more": False}})]),
    )

    with pytest.raises(ConnectorError) as caught:
        adapter.fetch_user_notes(
            "https://www.xiaohongshu.com/user/profile/u-1"
        )

    assert caught.value.category == "structure_changed"
    assert client.calls == 1


def test_search_network_error_is_retried_only_once(adapter):
    client = _inject(
        adapter,
        _SearchClient(RuntimeError("Failed to perform, connection timeout")),
    )

    with pytest.raises(ConnectorError) as caught:
        adapter.search("通勤穿搭")

    assert caught.value.category == "network"
    assert caught.value.retryable is True
    assert client.search_calls == 2


def test_search_unknown_error_is_not_retried(adapter):
    client = _inject(adapter, _SearchClient((False, "完全无法归类的异常", None)))

    with pytest.raises(ConnectorError) as caught:
        adapter.search("通勤穿搭")

    assert caught.value.category == "unknown"
    assert caught.value.retryable is False
    assert client.search_calls == 1


def test_empty_result_is_classified_separately(adapter):
    _inject(adapter, _SearchClient((True, "", [])))

    assert adapter.search("冷门关键词") == []
    outcome = adapter.last_outcome()
    assert outcome["category"] == "empty_result"
    assert outcome["empty"] is True
    assert outcome["count"] == 0

    policy = collection.failure_policy("empty_result")
    assert policy["category"] == "empty_result"
    assert policy["retryable"] is False
    assert policy["status"] == collection.RUN_PARTIAL
    assert "empty_result" not in collection.FATAL_FAILURE_CLASSES


def test_missing_metrics_are_null_not_zero():
    content_id = f"readonly-missing-{uuid.uuid4().hex[:10]}"
    note = SpiderXhsAdapter._normalise_note(
        {"note_card": {"id": content_id, "display_title": "无互动字段"}},
        keyword="",
    )
    assert note["metrics"]["liked"] is None
    assert note["likes"] is None and note["saves"] is None

    result = collection.save_note_snapshot(
        content_id=content_id,
        source="spider_xhs",
        counts={name: note.get(name) for name in ("likes", "saves", "comments", "shares")},
        title=note["title"],
        body=note["content"],
    )

    assert result["field_status"]["likes"] == "missing"
    with connect() as conn:
        row = conn.execute(
            "SELECT likes, saves, comments, shares, field_status_json "
            "FROM note_snapshots WHERE content_id = ?",
            (content_id,),
        ).fetchone()
    assert row["likes"] is None
    assert row["saves"] is None
    assert row["comments"] is None
    assert row["shares"] is None
    assert json.loads(row["field_status_json"])["likes"] == "missing"


# --- 只读边界 ---------------------------------------------------------------


def _imported_modules(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    modules: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            modules.add(node.module)
    return modules


def test_readonly_modules_do_not_import_publish_modules():
    for path in (
        ROOT / "scripts" / "real_readonly_smoke.py",
        ROOT / "app" / "connectors" / "spider_xhs.py",
    ):
        modules = _imported_modules(path)
        offenders = sorted(
            module
            for module in modules
            if any(marker in module for marker in FORBIDDEN_IMPORT_MARKERS)
        )
        assert offenders == [], f"{path.name} 引用了发布模块：{offenders}"


def test_connector_exposes_only_read_only_operations():
    assert "search" in connector.READ_ONLY_OPERATIONS
    assert "fetch_user_notes" in connector.READ_ONLY_OPERATIONS
    assert "fetch_user_profile" in connector.READ_ONLY_OPERATIONS
    assert not any(
        "publish" in name for name in connector.READ_ONLY_OPERATIONS
    )


# --- dry-run 零写入 ---------------------------------------------------------


def _load_smoke_module():
    path = ROOT / "scripts" / "real_readonly_smoke.py"
    spec = importlib.util.spec_from_file_location("real_readonly_smoke_test", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _row_counts() -> dict[str, int]:
    with connect() as conn:
        counts: dict[str, int] = {}
        for table in ROW_TABLES:
            try:
                counts[table] = int(
                    conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
                )
            except sqlite3.Error:  # 老库缺少某张表时也要给出可比对的基线
                counts[table] = -1
        return counts


def test_dry_run_reports_not_ready_and_writes_nothing(
    monkeypatch, settings_override, deps_present
):
    settings_override(cookies="")
    monkeypatch.setattr(SpiderXhsAdapter, "_probe_network", _network_ok)
    monkeypatch.setattr(
        SpiderXhsAdapter,
        "_probe_cookie_online",
        lambda self: pytest.fail("Cookie 未配置时不得联网校验"),
    )
    smoke = _load_smoke_module()
    before = _row_counts()
    stream = io.StringIO()

    code = smoke.main(["--dry-run"], stream=stream)

    after = _row_counts()
    payload = json.loads(stream.getvalue())
    assert code == smoke.EXIT_NOT_READY
    assert payload["status"] == "not_ready"
    assert payload["blocking_reasons"]
    assert payload["saved_notes"] == []
    assert payload["failures"] == []
    assert payload["capabilities"]["deps_installed"]["ok"] is True
    assert payload["capabilities"]["cookie_configured"]["ok"] is False
    assert before == after


def test_dry_run_with_usable_cookie_reports_ready_without_writes(
    monkeypatch, settings_override, deps_present
):
    settings_override(cookies=FAKE_COOKIE)
    monkeypatch.setattr(SpiderXhsAdapter, "_probe_network", _network_ok)
    monkeypatch.setattr(SpiderXhsAdapter, "_probe_cookie_online", _cookie_ok)
    smoke = _load_smoke_module()
    before = _row_counts()
    stream = io.StringIO()

    code = smoke.main(["--dry-run", "--limit", "99"], stream=stream)

    after = _row_counts()
    payload = json.loads(stream.getvalue())
    assert code == smoke.EXIT_OK
    assert payload["status"] == "dry_run"
    assert payload["params"]["limit"] == smoke.MAX_LIMIT
    assert payload["params"]["limit_clamped"] is True
    assert payload["capabilities"]["real_collection_available"]["ok"] is True
    assert payload["saved_notes"] == []
    assert before == after
    assert FAKE_SESSION not in stream.getvalue()


# --- 真实运行的持久化链路（假响应，不联网） --------------------------------


def _fake_note() -> dict:
    content_id = f"readonly-note-{uuid.uuid4().hex[:10]}"
    return {
        "source": "spider_xhs",
        "source_id": content_id,
        "content_id": content_id,
        "keyword": "契约测试",
        "title": "只读契约测试笔记",
        "content": "正文",
        "author": "测试作者",
        "author_id": "readonly-author-1",
        "published_at": 1710000000000,
        "topics": [{"name": "测试"}],
        "media_refs": [],
        "music": None,
        "url": f"https://www.xiaohongshu.com/explore/{content_id}",
        "metrics": {"liked": "1200", "collected": None, "comments": "5", "shares": None},
        "likes": "1200",
        "saves": None,
        "comments": "5",
        "shares": None,
        "content_type": "image",
        "content_format": "image_text",
        "raw": {"note_card": {"id": content_id}},
    }


def test_real_run_writes_same_run_id_into_runs_snapshots_and_action_logs(
    monkeypatch, settings_override, deps_present
):
    settings_override(cookies=FAKE_COOKIE)
    monkeypatch.setattr(SpiderXhsAdapter, "_probe_network", _network_ok)
    monkeypatch.setattr(SpiderXhsAdapter, "_probe_cookie_online", _cookie_ok)
    monkeypatch.setattr(
        connector.spider_xhs,
        "search",
        lambda keyword, limit=10, sort=0: [_fake_note()],
    )
    smoke = _load_smoke_module()
    stream = io.StringIO()

    code = smoke.main(["--keyword", "契约测试", "--limit", "2"], stream=stream)

    payload = json.loads(stream.getvalue())
    assert code == smoke.EXIT_OK
    assert payload["status"] == "completed"
    assert payload["empty_result"]["empty"] is False
    run_id = payload["run_id"]
    correlation_id = payload["correlation_id"]
    content_id = payload["saved_notes"][0]["content_id"]
    assert run_id and correlation_id

    with connect() as conn:
        run = conn.execute(
            "SELECT id, correlation_id, status, collected_count, new_count "
            "FROM collection_runs WHERE id = ?",
            (run_id,),
        ).fetchone()
        assert run is not None
        assert run["correlation_id"] == correlation_id
        assert run["status"] == collection.RUN_COMPLETED
        assert run["collected_count"] == 1
        assert run["new_count"] == 1

        snapshot = conn.execute(
            "SELECT run_id, likes, saves, comments, shares "
            "FROM note_snapshots WHERE content_id = ?",
            (content_id,),
        ).fetchone()
        assert snapshot is not None
        assert snapshot["run_id"] == run_id
        assert snapshot["likes"] == 1200
        assert snapshot["comments"] == 5
        # 缺失指标保持 NULL，绝不补 0
        assert snapshot["saves"] is None
        assert snapshot["shares"] is None

        raw = conn.execute(
            "SELECT payload_hash FROM raw_notes WHERE run_id = ?",
            (run_id,),
        ).fetchone()
        assert raw is not None
        assert raw["payload_hash"] == payload["saved_notes"][0]["raw_hash"]

        actions = conn.execute(
            "SELECT count(*) FROM action_logs WHERE run_id = ? AND correlation_id = ?",
            (run_id, correlation_id),
        ).fetchone()[0]
        assert actions >= 3

    assert payload["metrics_missing"] == [
        {
            "content_id": content_id,
            "missing": ["saves", "shares"],
            "field_status": {
                "likes": "present",
                "saves": "missing",
                "comments": "present",
                "shares": "missing",
            },
        }
    ]


def test_real_run_empty_result_is_separate_and_exits_0(
    monkeypatch, settings_override, deps_present
):
    settings_override(cookies=FAKE_COOKIE)
    monkeypatch.setattr(SpiderXhsAdapter, "_probe_network", _network_ok)
    monkeypatch.setattr(SpiderXhsAdapter, "_probe_cookie_online", _cookie_ok)
    monkeypatch.setattr(connector.spider_xhs, "search", lambda *args, **kwargs: [])
    smoke = _load_smoke_module()
    stream = io.StringIO()

    code = smoke.main(["--keyword", "冷门关键词", "--limit", "3"], stream=stream)

    payload = json.loads(stream.getvalue())
    assert code == smoke.EXIT_OK == 0
    assert payload["status"] == "empty_result"
    assert payload["empty_result"]["count"] == 0
    assert payload["empty_result"]["category"] == "empty_result"
    assert payload["failures"] == []
    assert payload["saved_notes"] == []
    with connect() as conn:
        run = conn.execute(
            "SELECT status, collected_count FROM collection_runs WHERE id = ?",
            (payload["run_id"],),
        ).fetchone()
        assert run["status"] == collection.RUN_PARTIAL
        assert run["collected_count"] == 0


def test_real_run_preflight_login_expiry_saves_evidence_and_exits_3(
    monkeypatch, settings_override, deps_present
):
    settings_override(cookies=FAKE_COOKIE)
    monkeypatch.setattr(SpiderXhsAdapter, "_probe_network", _network_ok)
    monkeypatch.setattr(
        SpiderXhsAdapter,
        "_probe_cookie_online",
        lambda self: {
            "ok": False,
            "category": "login_required",
            "error": "小红书登录状态已失效，请更新 Cookie 后重试",
            "stopped_reason": "login_required: 登录失效",
        },
    )
    monkeypatch.setattr(
        connector.spider_xhs,
        "search",
        lambda *args, **kwargs: pytest.fail("Cookie 已失效时不得再发起搜索"),
    )
    smoke = _load_smoke_module()
    stream = io.StringIO()

    code = smoke.main(["--keyword", "契约测试", "--limit", "3"], stream=stream)

    payload = json.loads(stream.getvalue())
    assert code == smoke.EXIT_STOPPED == 3
    assert payload["status"] == "stopped"
    assert payload["saved_notes"] == []
    assert payload["stopped"]["category"] == "login_required"
    assert payload["stopped"]["stage"] == "authenticate"
    with connect() as conn:
        run = conn.execute(
            "SELECT status, current_stage, correlation_id "
            "FROM collection_runs WHERE id = ?",
            (payload["run_id"],),
        ).fetchone()
        assert run["status"] == collection.RUN_PAUSED_LOGIN
        assert run["current_stage"] == "authenticate"
        assert run["correlation_id"] == payload["correlation_id"]
        failure = conn.execute(
            "SELECT error_type, retryable FROM collection_failures "
            "WHERE run_id = ? ORDER BY id DESC LIMIT 1",
            (payload["run_id"],),
        ).fetchone()
        assert failure["error_type"] == "login_required"
        assert failure["retryable"] == 0


def test_real_run_stops_and_records_evidence_on_login_required(
    monkeypatch, settings_override, deps_present
):
    settings_override(cookies=FAKE_COOKIE)
    monkeypatch.setattr(SpiderXhsAdapter, "_probe_network", _network_ok)
    monkeypatch.setattr(SpiderXhsAdapter, "_probe_cookie_online", _cookie_ok)
    calls = {"search": 0}

    def _stop(*args, **kwargs):
        calls["search"] += 1
        raise ConnectorError(
            "小红书登录状态已失效，请更新 Cookie 后重试",
            category="login_required",
            stage="fetch_list",
        )

    monkeypatch.setattr(connector.spider_xhs, "search", _stop)
    smoke = _load_smoke_module()
    stream = io.StringIO()

    code = smoke.main(["--keyword", "契约测试"], stream=stream)

    payload = json.loads(stream.getvalue())
    assert code == smoke.EXIT_STOPPED == 3
    assert calls["search"] == 1  # 登录失效后不再重试
    assert payload["status"] == "stopped"
    assert payload["stopped"]["category"] == "login_required"
    assert payload["failures"][0]["category"] == "login_required"
    assert payload["failures"][0]["retryable"] is False

    with connect() as conn:
        run = conn.execute(
            "SELECT status, current_stage FROM collection_runs WHERE id = ?",
            (payload["run_id"],),
        ).fetchone()
        assert run["status"] == collection.RUN_PAUSED_LOGIN
        failure = conn.execute(
            "SELECT error_type, retryable FROM collection_failures "
            "WHERE run_id = ? ORDER BY id DESC LIMIT 1",
            (payload["run_id"],),
        ).fetchone()
        assert failure["error_type"] == "login_required"
        assert failure["retryable"] == 0

