"""时间窗口解析、时间戳归一与内容加载。"""
from __future__ import annotations

from datetime import datetime
from datetime import timedelta
from datetime import timezone

from app.db import connect
from app.services import collection
from app.services.metrics import MetricError
from app.services.metrics import parse_timestamp

from app.services.trends_ops.config import OBSERVATION_WINDOWS, SNAPSHOT_BUCKET_MINUTES

def _now() -> datetime:
    return datetime.now(timezone.utc)

def window_minutes_to_label(minutes: int) -> str:
    """分钟数 → 业务窗口标签；未知粒度显式返回 f"{minutes}min"，不猜测。"""
    normalized = int(minutes)
    for label, value in OBSERVATION_WINDOWS.items():
        if value == normalized:
            return label
    return f"{normalized}min"

def window_label_to_minutes(label: str) -> int:
    """业务窗口标签 → 分钟数；兼容历史遗留的 f"{n}min" 形式。"""
    if label in OBSERVATION_WINDOWS:
        return OBSERVATION_WINDOWS[label]
    text = str(label or "").strip()
    if text.endswith("min"):
        try:
            minutes = int(text[:-3])
        except ValueError as exc:
            raise ValueError(f"不支持的观察窗口：{label}") from exc
        if minutes > 0:
            return minutes
    raise ValueError(
        f"不支持的观察窗口：{label}（可选 {', '.join(OBSERVATION_WINDOWS)}）"
    )

def _positive_minutes(value: Any, field: str) -> int:
    try:
        minutes = int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field} 必须是正整数分钟：{value!r}") from exc
    if minutes <= 0:
        raise ValueError(f"{field} 必须是正整数分钟：{value!r}")
    return minutes

def _resolve_time_window(
    *,
    window_minutes: int | None,
    observation_window: str | None,
    snapshot_bucket_minutes: int | None,
) -> dict[str, Any]:
    """把新旧两套窗口参数归一成明确的业务窗口 + 分桶粒度。

    - 显式传 `observation_window`：新契约，业务窗口由标签决定，按业务窗口筛选；
    - 只传 `window_minutes`：旧契约。旧参数同时承担两种语义，因此
      `window_minutes` 继续作为分桶粒度；只有当它恰好等于已知业务窗口
      （1440/4320/10080）时才反推业务窗口，否则（如 60）只当分桶，
      不擅自假设业务窗口。
    """
    bucket = _positive_minutes(
        snapshot_bucket_minutes
        if snapshot_bucket_minutes is not None
        else (window_minutes if window_minutes is not None else SNAPSHOT_BUCKET_MINUTES),
        "snapshot_bucket_minutes",
    )
    if observation_window is not None:
        label = str(observation_window).strip()
        return {
            "explicit": True,
            "legacy": False,
            "observation_window": label,
            "observation_minutes": window_label_to_minutes(label),
            "snapshot_bucket_minutes": bucket,
            "business_filter": True,
        }
    legacy_minutes = _positive_minutes(
        window_minutes if window_minutes is not None else SNAPSHOT_BUCKET_MINUTES,
        "window_minutes",
    )
    known = legacy_minutes in OBSERVATION_WINDOWS.values()
    return {
        "explicit": False,
        "legacy": True,
        "observation_window": window_minutes_to_label(legacy_minutes),
        "observation_minutes": legacy_minutes if known else None,
        "snapshot_bucket_minutes": bucket,
        "business_filter": known,
    }

def _window_bounds(
    now: datetime,
    minutes: int,
    from_ts: Any = None,
    to_ts: Any = None,
) -> tuple[datetime, datetime]:
    """业务窗口 [now - minutes, now]；显式 from/to 只能收窄，不能放宽窗口。"""
    start = now - timedelta(minutes=minutes)
    end = now
    if from_ts is not None:
        start = max(start, parse_timestamp(from_ts, "from_ts"))
    if to_ts is not None:
        end = min(end, parse_timestamp(to_ts, "to_ts"))
    return start, end

def _iso(moment: datetime) -> str:
    return moment.astimezone(timezone.utc).isoformat()

def _content_time_anchor(latest: dict[str, Any]) -> str | None:
    """内容的业务时间锚点：优先发布时间，缺失时退化为最新快照时间。"""
    return (
        latest.get("published_at")
        or latest.get("captured_at")
        or latest.get("bucket_start")
    )

def _latest_snapshot_at(latest: dict[str, Any]) -> str | None:
    return latest.get("captured_at") or latest.get("bucket_start")

def _within_window(anchor: Any, start: datetime, end: datetime) -> bool:
    """锚点是否落在业务窗口内；无法解析的时间一律视为不可追溯（False）。"""
    if not anchor:
        return False
    try:
        moment = parse_timestamp(anchor, "内容时间锚点")
    except MetricError:
        return False
    return start <= moment <= end

def _topic_author_map(contents: list[dict[str, Any]]) -> dict[str, set[str]]:
    mapping: dict[str, set[str]] = {}
    for item in contents:
        author = item.get("author_id") or ""
        if not author:
            continue
        for topic in item.get("topics") or []:
            mapping.setdefault(topic, set()).add(author)
    return mapping

def _load_contents(window_minutes: int) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT content_id, MAX(bucket_start) AS latest_bucket
            FROM note_snapshots WHERE window_minutes = ?
            GROUP BY content_id
            """,
            (window_minutes,),
        ).fetchall()
    contents: list[dict[str, Any]] = []
    for row in rows:
        snapshots = collection.list_snapshots(
            row["content_id"], window_minutes=window_minutes, limit=100
        )
        if not snapshots:
            continue
        latest = snapshots[0]
        contents.append(
            {
                "content_id": row["content_id"],
                "snapshots": snapshots,
                "latest": latest,
                "topics": latest.get("topics") or [],
                "author_id": latest.get("author_id"),
                "title": latest.get("title") or "",
            }
        )
    return contents
