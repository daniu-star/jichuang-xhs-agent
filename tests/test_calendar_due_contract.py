"""``/api/calendar/due`` 的契约测试。

R1 失败用例（``test_v4_phase4_m2.py::test_calendar_api_create_list_status_and_reminder``）
暴露出 due 口径此前只有一条"全局必须为空"的间接断言，没有直接固化
"逾期 = planned_at <= now 且未提醒 且未发布 且属于当前账号"这四条语义。
本文件用显式 ``now`` 参数把口径钉死，不依赖真实时钟，也不依赖库里的历史数据。
"""

from __future__ import annotations

from app.db import connect, utc_now
from app.services import owner_accounts


def _make_job(*, account_id: str = "default", title: str = "日历契约内容") -> int:
    now = utc_now()
    with connect() as conn:
        topic_id = conn.execute(
            """
            INSERT INTO topic_cards
                (title, audience, user_problem, angle, content_function, score,
                 evidence_ids, evidence_mode, knowledge_refs, status, created_at,
                 source, source_ref, created_by, account_id)
            VALUES (?, '', '', '', 'test', 0, '[]', 'platform_evidence', '[]',
                    'candidate', ?, 'knowledge', 'test', '', ?)
            """,
            (title, now, account_id),
        ).lastrowid
        job_id = conn.execute(
            """
            INSERT INTO content_jobs
                (topic_card_id, status, selected_title, selected_hook, body,
                 generation_packet, review, created_at, updated_at, account_id)
            VALUES (?, 'approved', ?, '', '', '{}', '{}', ?, ?, ?)
            """,
            (topic_id, title, now, now, account_id),
        ).lastrowid
    return int(job_id)


def _plan(client, job_id: int, planned_at: str) -> dict:
    response = client.post(
        "/api/calendar", json={"job_id": job_id, "planned_at": planned_at}
    )
    assert response.status_code == 200, response.text
    return response.json()


def _due(client, now: str) -> list[dict]:
    response = client.get("/api/calendar/due", params={"now": now})
    assert response.status_code == 200, response.text
    return response.json()


def test_due_requires_past_planned_at(client):
    past = _plan(client, _make_job(title="已到期"), "2026-01-10T10:00:00+08:00")
    future = _plan(client, _make_job(title="未到期"), "2026-01-12T10:00:00+08:00")

    due = _due(client, "2026-01-11T00:00:00+08:00")
    assert [row["id"] for row in due] == [past["id"]]
    # planned_at <= now 才到期：now 早于计划时间时不能出现。
    assert _due(client, "2026-01-10T09:00:00+08:00") == []
    # 时间推进到两条都过期后，按 planned_at 升序返回。
    assert [row["id"] for row in _due(client, "2026-01-13T00:00:00+08:00")] == [
        past["id"],
        future["id"],
    ]


def test_due_excludes_reminded_items_and_remind_is_idempotent(client):
    item = _plan(client, _make_job(), "2026-01-10T10:00:00+08:00")
    now = "2026-01-11T00:00:00+08:00"
    assert item["reminded_at"] == ""
    assert [row["id"] for row in _due(client, now)] == [item["id"]]

    reminded = client.post(f"/api/calendar/{item['id']}/remind")
    assert reminded.status_code == 200, reminded.text
    assert reminded.json()["reminded_at"]
    assert _due(client, now) == []

    # 重复提醒不报错，也不能让该计划位重新变成"待提醒"。
    again = client.post(f"/api/calendar/{item['id']}/remind")
    assert again.status_code == 200, again.text
    assert _due(client, now) == []


def test_due_excludes_published_items(client):
    item = _plan(client, _make_job(), "2026-01-10T10:00:00+08:00")
    now = "2026-01-11T00:00:00+08:00"
    assert [row["id"] for row in _due(client, now)] == [item["id"]]

    for status in ("draft", "review", "ready", "published"):
        updated = client.patch(f"/api/calendar/{item['id']}", json={"status": status})
        assert updated.status_code == 200, (status, updated.text)
    assert _due(client, now) == []


def test_due_is_scoped_to_current_account(client):
    default_item = _plan(client, _make_job(), "2026-01-10T10:00:00+08:00")
    now = "2026-01-11T00:00:00+08:00"
    assert [row["id"] for row in _due(client, now)] == [default_item["id"]]

    other = owner_accounts.create_account("日历契约隔离账号", {})
    activated = client.post(f"/api/owner-accounts/{other['id']}/activate")
    assert activated.status_code == 200, activated.text
    try:
        # 新账号同一时刻没有任何计划位，默认账号的逾期项不能串过来。
        assert _due(client, now) == []
        other_job = _make_job(account_id=other["id"], title="另一个账号的内容")
        other_item = _plan(client, other_job, "2026-01-10T10:00:00+08:00")
        assert [row["id"] for row in _due(client, now)] == [other_item["id"]]
    finally:
        restored = client.post("/api/owner-accounts/default/activate")
        assert restored.status_code == 200, restored.text
    assert [row["id"] for row in _due(client, now)] == [default_item["id"]]


def test_due_orders_by_planned_at_then_id(client):
    late = _plan(client, _make_job(title="晚"), "2026-01-10T12:00:00+08:00")
    early = _plan(client, _make_job(title="早"), "2026-01-10T08:00:00+08:00")
    same_time_a = _plan(client, _make_job(title="同时 A"), "2026-01-10T10:00:00+08:00")
    same_time_b = _plan(client, _make_job(title="同时 B"), "2026-01-10T10:00:00+08:00")

    same_time = sorted([same_time_a["id"], same_time_b["id"]])
    expected = [early["id"], *same_time, late["id"]]
    assert [row["id"] for row in _due(client, "2026-01-11T00:00:00+08:00")] == expected


def test_due_rejects_bad_now_with_400(client):
    response = client.get("/api/calendar/due", params={"now": "不是时间"})
    assert response.status_code == 400, response.text
    assert "ISO" in response.json()["detail"]


def test_remind_unknown_calendar_id_returns_404(client):
    response = client.post("/api/calendar/cal-not-exists/remind")
    assert response.status_code == 404
    assert response.json()["detail"] == "日历计划不存在"


def test_due_boundary_is_inclusive_across_timezone_offsets(client):
    """边界必须是 `planned_at <= now`，且两边不同时区偏移要按同一时刻比较。

    计划位写 `+08:00`，接口内部归一化成 UTC；`now` 用 `Z` 或 `-08:00` 表达
    同一时刻时必须得到同样结果。这里刻意跨 UTC 日界（15:30Z 对应东八区 23:30），
    防止有人把比较改回字符串比较或按本地日期截断。
    """
    item = _plan(client, _make_job(), "2026-01-10T23:30:00+08:00")

    # 与计划时间同一瞬间：到期（闭区间）。
    assert [row["id"] for row in _due(client, "2026-01-10T15:30:00Z")] == [item["id"]]
    # 另一个偏移量表达同一瞬间，结果必须一致。
    assert [row["id"] for row in _due(client, "2026-01-10T07:30:00-08:00")] == [item["id"]]
    # 同一偏移量原样传回也一致。
    assert [row["id"] for row in _due(client, "2026-01-10T23:30:00+08:00")] == [item["id"]]
    # 早 1 秒：未到期。
    assert _due(client, "2026-01-10T15:29:59Z") == []


def test_due_without_now_uses_server_clock(client):
    """不传 `now` 时按服务端当前时间判定：未来的不出现、久远过去的一定出现。"""
    from datetime import datetime, timedelta, timezone

    future = (datetime.now(timezone.utc) + timedelta(days=2)).replace(microsecond=0).isoformat()
    past_item = _plan(client, _make_job(title="很久以前"), "2020-01-01T00:00:00+08:00")
    _plan(client, _make_job(title="两天后"), future)

    response = client.get("/api/calendar/due")
    assert response.status_code == 200, response.text
    assert [row["id"] for row in response.json()] == [past_item["id"]]

