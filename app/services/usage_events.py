from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

from app.db import connect, utc_now
from app.services import owner_accounts


def record(
    provider: str,
    model: str,
    operation: str,
    *,
    job_id: int | None = None,
    account_id: str = "",
    images: int = 0,
    tokens_in: int = 0,
    tokens_out: int = 0,
    latency_ms: int = 0,
    retry: int = 0,
    cost_micros: int | None = None,
) -> dict[str, Any]:
    if not account_id and job_id is not None:
        with connect() as conn:
            job = conn.execute(
                "SELECT account_id FROM content_jobs WHERE id = ?", (job_id,)
            ).fetchone()
        if job:
            account_id = str(job["account_id"] or "")
    account_id = account_id or owner_accounts.current_account_id()
    event_id = f"use-{uuid.uuid4().hex[:16]}"
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO usage_events
                (id, job_id, account_id, provider, model, operation, images,
                 tokens_in, tokens_out, latency_ms, retry, cost_micros, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                event_id,
                job_id,
                account_id,
                str(provider or ""),
                str(model or ""),
                str(operation or ""),
                max(0, int(images or 0)),
                max(0, int(tokens_in or 0)),
                max(0, int(tokens_out or 0)),
                max(0, int(latency_ms or 0)),
                max(0, int(retry or 0)),
                None if cost_micros is None else max(0, int(cost_micros)),
                utc_now(),
            ),
        )
    return {"id": event_id, "account_id": account_id}


def summary(*, account_id: str = "", days: int = 30) -> dict[str, Any]:
    account_id = account_id or owner_accounts.current_account_id()
    days = max(1, min(int(days or 30), 3650))
    cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
    with connect() as conn:
        totals = conn.execute(
            """
            SELECT COUNT(*) AS events, COALESCE(SUM(images), 0) AS images,
                   COALESCE(SUM(tokens_in), 0) AS tokens_in,
                   COALESCE(SUM(tokens_out), 0) AS tokens_out,
                   COALESCE(SUM(latency_ms), 0) AS latency_ms,
                   COALESCE(SUM(retry), 0) AS retries,
                   SUM(cost_micros) AS cost_micros,
                   SUM(CASE WHEN cost_micros IS NULL THEN 1 ELSE 0 END) AS unpriced
            FROM usage_events WHERE account_id = ? AND created_at >= ?
            """,
            (account_id, cutoff),
        ).fetchone()
        rows = conn.execute(
            """
            SELECT provider, model, operation,
                   COUNT(*) AS events, COALESCE(SUM(images), 0) AS images,
                   COALESCE(SUM(tokens_in), 0) AS tokens_in,
                   COALESCE(SUM(tokens_out), 0) AS tokens_out,
                   COALESCE(SUM(latency_ms), 0) AS latency_ms,
                   COALESCE(SUM(retry), 0) AS retries,
                   SUM(cost_micros) AS cost_micros
            FROM usage_events WHERE account_id = ? AND created_at >= ?
            GROUP BY provider, model, operation
            ORDER BY events DESC, provider, model
            """,
            (account_id, cutoff),
        ).fetchall()
    events = int(totals["events"] or 0)
    latency = int(totals["latency_ms"] or 0)
    return {
        "account_id": account_id,
        "days": days,
        "totals": {
            "events": events,
            "images": int(totals["images"] or 0),
            "tokens_in": int(totals["tokens_in"] or 0),
            "tokens_out": int(totals["tokens_out"] or 0),
            "latency_ms": latency,
            "avg_latency_ms": round(latency / events) if events else 0,
            "retries": int(totals["retries"] or 0),
            "cost_micros": None if totals["cost_micros"] is None else int(totals["cost_micros"]),
            "unpriced_events": int(totals["unpriced"] or 0),
        },
        "by_provider": [
            {key: (None if key == "cost_micros" and row[key] is None else row[key])
             for key in row.keys()}
            for row in rows
        ],
    }
