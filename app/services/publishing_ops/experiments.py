"""发布频率实验：读取/写入实验、计算当日档位。"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from app.config import settings
from app.db import connect, row_dict, utc_now
from app.services import behavior
from app.services.metrics import parse_timestamp
from app.services.publishing_ops.config import DEFAULT_POSTS_PER_DAY, MIN_INTERVAL_MINUTES, PublishError

# --- 4.4 频率实验 ---------------------------------------------------------


def get_active_experiment() -> dict[str, Any]:
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM publish_experiments WHERE status = 'active'"
            " ORDER BY id DESC LIMIT 1"
        ).fetchone()
    if row:
        return row_dict(row)
    return {
        "id": None,
        "name": "default-1-per-day",
        "posts_per_day": DEFAULT_POSTS_PER_DAY,
        "min_interval_minutes": MIN_INTERVAL_MINUTES,
        "status": "default",
        "reason": "尚未建立实验档位，按默认 1 次/日执行",
        "effective_at": "",
    }

def set_experiment(
    posts_per_day: int, *, reason: str, activated_by: str = "human", min_interval_minutes: int | None = None
) -> dict[str, Any]:
    """调整发布档位；任何调整都必须记录原因与生效时间。

    5.5.11：把档位从更低值提升到 2 次/日时，必须先通过稳定性观察周期判定。
    沙盒模式不访问真实账号，因此只记录不阻断。
    """
    if posts_per_day not in (0, 1, 2):
        raise PublishError("只支持 0 / 1 / 2 次每日档位")
    if not (reason or "").strip():
        raise PublishError("调整发布频率必须说明原因")
    interval = min_interval_minutes or MIN_INTERVAL_MINUTES
    if posts_per_day == 2 and interval < 240:
        raise PublishError("2 次/日的最小间隔不得小于 240 分钟，避免连续点击")
    current = get_active_experiment()
    stability: dict[str, Any] = {}
    if posts_per_day > int(current["posts_per_day"]):
        stability = behavior.frequency_expansion_allowed()
        if not stability["allowed"] and not settings.sandbox_publish:
            raise PublishError(f"稳定性观察未通过，暂不允许扩频：{stability['reason']}")
    now = utc_now()
    with connect() as conn:
        conn.execute(
            "UPDATE publish_experiments SET status = 'retired', retired_at = ?"
            " WHERE status = 'active'",
            (now,),
        )
        cursor = conn.execute(
            """
            INSERT INTO publish_experiments
            (name, posts_per_day, min_interval_minutes, status, reason,
             activated_by, effective_at, created_at)
            VALUES (?, ?, ?, 'active', ?, ?, ?, ?)
            """,
            (
                f"freq-{posts_per_day}-per-day",
                posts_per_day,
                interval,
                (reason.strip() if not stability else f"{reason.strip()}｜稳定性判定：{stability.get('status')}"),
                activated_by,
                now,
                now,
            ),
        )
        experiment_id = cursor.lastrowid
    result = get_experiment(experiment_id)
    result["stability"] = stability or {"status": "not_required", "allowed": None}
    result["sandbox"] = settings.sandbox_publish
    return result

def get_experiment(experiment_id: int) -> dict[str, Any]:
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM publish_experiments WHERE id = ?", (experiment_id,)
        ).fetchone()
    if not row:
        raise PublishError("实验档位不存在")
    return row_dict(row)

def list_experiments(limit: int = 20) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM publish_experiments ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [row_dict(row) for row in rows]

def slot_status(now: datetime | None = None) -> dict[str, Any]:
    """当日档位与最小间隔检查，只读。"""
    experiment = get_active_experiment()
    moment = now or datetime.now(timezone.utc)
    day = moment.date().isoformat()
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT id, status, created_at, mode FROM publish_sessions
            WHERE substr(created_at, 1, 10) = ? ORDER BY created_at
            """,
            (day,),
        ).fetchall()
    sessions = [row_dict(row) for row in rows]
    # 演练会话不占用真实账号的每日发布档位，也不参与最小间隔。
    sessions = [item for item in sessions if item.get("mode") != "dry_run"]
    used = [item for item in sessions if item["status"] not in {"cancelled", "failed"}]
    last = sessions[-1]["created_at"] if sessions else None
    minutes_since_last = None
    if last:
        minutes_since_last = round(
            (moment - parse_timestamp(last)).total_seconds() / 60, 1
        )
    cap = int(experiment["posts_per_day"])
    interval = int(experiment["min_interval_minutes"])
    allowed = True
    reason = "档位允许"
    if cap <= 0:
        allowed = False
        reason = "当前档位为 0 次/日"
    elif len(used) >= cap:
        allowed = False
        reason = f"今日已发布 {len(used)}/{cap} 次"
    elif minutes_since_last is not None and minutes_since_last < interval:
        allowed = False
        reason = (
            f"距上次发布会话仅 {minutes_since_last} 分钟，"
            f"小于最小间隔 {interval} 分钟"
        )
    return {
        "experiment_id": experiment["id"],
        "posts_per_day": cap,
        "min_interval_minutes": interval,
        "used": len(used),
        "remaining": max(0, cap - len(used)),
        "last_session_at": last,
        "minutes_since_last": minutes_since_last,
        "allowed": allowed,
        "reason": reason,
    }
