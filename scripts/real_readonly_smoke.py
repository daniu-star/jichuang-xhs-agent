"""真实只读冒烟：连接器能力探测 + 有限只读采集（任务 V2-2-01）。

只做三件事：
1. 探测五个独立能力事实；
2. 按预算做一次串行只读请求（搜索关键词或读目标账号公开内容）；
3. 把原始层 hash、标准层快照、失败分类和动作日志写入同一个 run_id。

硬约束：
- 只 import 只读模块，不 import publisher / publishing / publish_worker / content_gate；
- 不读取、不打印、不落盘 Cookie 值；证据里只保留字段名与长度；
- 遇 login_required / captcha / structure_changed 立即停止，不重试；
- 空结果单独分类，不计入失败；指标缺失保持 NULL，不补 0。
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, TextIO

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.connectors.spider_xhs import (  # noqa: E402 - 需要先补 ROOT 到 sys.path
    READ_ONLY_OPERATIONS,
    ConnectorError,
    spider_xhs,
)
from app.services import collection, run_context  # noqa: E402
from app.services.account_identity import (  # noqa: E402
    looks_like_url,
    parse_platform_user_id,
)
from app.services.metrics import field_status  # noqa: E402

SCRIPT_VERSION = "V2-2-01"
TASK_TYPE = "real_readonly_smoke"
DEFAULT_LIMIT = 10
MAX_LIMIT = 20
METRIC_FIELDS: tuple[str, ...] = ("likes", "saves", "comments", "shares")

EXIT_OK = 0
EXIT_NOT_READY = 2
EXIT_STOPPED = 3
EXIT_FAILED = 4

_SENSITIVE_PAIR = re.compile(
    r"(xsec_token|xsec_source|web_session|a1)=([^&;\s]+)", re.IGNORECASE
)
_COOKIE_HEADER = re.compile(r"(?i)(cookie:\s*).+")


def _utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _configure_utf8_stdout() -> None:
    """Windows 控制台默认编码会把中文 JSON 变成乱码；输出前统一切到 UTF-8。"""
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):  # 非文本流（如测试里的 StringIO）保持原样
        pass


def _safe_text(value: Any, limit: int = 300) -> str:
    """输出前脱敏：会话材料、xsec 参数一律替换为 ***。"""
    text = str(value or "")
    text = _SENSITIVE_PAIR.sub(lambda match: f"{match.group(1)}=***", text)
    text = _COOKIE_HEADER.sub(r"\1***", text)
    return text[:limit]


def _base_payload(
    run_id: str, correlation_id: str, mode: str, args: argparse.Namespace, requested_limit: int
) -> dict[str, Any]:
    return {
        "script": "real_readonly_smoke",
        "version": SCRIPT_VERSION,
        "mode": mode,
        "status": "running",
        "run_id": run_id,
        "correlation_id": correlation_id,
        "started_at": _utc_now(),
        "finished_at": None,
        "params": {
            "keyword": args.keyword,
            "account": args.account,
            "requested_limit": requested_limit,
            "limit": args.limit,
            "limit_clamped": requested_limit != args.limit,
            "dry_run": bool(args.dry_run),
            "read_only_operations": list(READ_ONLY_OPERATIONS),
        },
        "capabilities": None,
        "saved_notes": [],
        "metrics_missing": [],
        "empty_result": None,
        "failures": [],
        "stopped": None,
        "blocking_reasons": [],
        "database": {"run_id": None, "written": False, "raw_notes": 0, "snapshots_created": 0},
    }


def _blocking_reasons(snapshot: dict[str, Any]) -> list[str]:
    """把五项事实里真正阻断真实采集的原因单独列出来。"""
    reasons: list[str] = []
    deps = snapshot["deps_installed"]
    cookie = snapshot["cookie_configured"]
    usable = snapshot["cookie_usable"]
    network = snapshot["network_reachable"]
    if not deps["ok"]:
        reasons.append(f"deps_installed: {deps['reason']}")
    if not cookie["ok"]:
        reasons.append(f"cookie_configured: {cookie['reason']}")
    elif deps["ok"] and not usable["ok"]:
        reasons.append(f"cookie_usable: {usable['reason']}")
    if not network["ok"]:
        reasons.append(f"network_reachable: {network['reason']}")
    return [_safe_text(reason, 300) for reason in reasons]


def _dry_run(
    args: argparse.Namespace,
    run_id: str,
    correlation_id: str,
    payload: dict[str, Any],
) -> tuple[dict[str, Any], int]:
    """只探测能力，不建库、不写库、不采集。"""
    snapshot = spider_xhs.capability_snapshot(probe_online=True)
    payload["capabilities"] = snapshot
    payload["blocking_reasons"] = _blocking_reasons(snapshot)
    payload["finished_at"] = _utc_now()
    if payload["blocking_reasons"]:
        payload["status"] = "not_ready"
        return payload, EXIT_NOT_READY
    payload["status"] = "dry_run"
    return payload, EXIT_OK


def _resolve_account(account: str) -> dict[str, str]:
    """把 --account 归一化为平台用户 ID / 来源链接；本地账号优先查观察列表。"""
    value = str(account or "").strip()
    if not value:
        return {"account_id": "", "platform_user_id": "", "source_url": ""}
    if looks_like_url(value):
        return {
            "account_id": value,
            "platform_user_id": parse_platform_user_id(value) or "",
            "source_url": value,
        }
    row = None
    try:
        with collection.connect() as conn:
            row = conn.execute(
                "SELECT account_id, platform_user_id, source_url "
                "FROM watch_targets WHERE account_id = ?",
                (value,),
            ).fetchone()
    except sqlite3.Error:
        row = None
    if row:
        return {
            "account_id": str(row["account_id"]),
            "platform_user_id": str(row["platform_user_id"] or ""),
            "source_url": str(row["source_url"] or ""),
        }
    return {"account_id": value, "platform_user_id": value, "source_url": ""}


def _published_at_iso(value: Any) -> str | None:
    """平台时间戳（毫秒或秒）转 UTC ISO；无法确定时返回 None，不做猜测。"""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        seconds = float(value)
        if seconds > 1e11:  # 毫秒时间戳
            seconds /= 1000.0
        try:
            return datetime.fromtimestamp(seconds, tz=timezone.utc).isoformat()
        except (OverflowError, OSError, ValueError):
            return None
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        if text.isdigit():
            return _published_at_iso(int(text))
        try:
            moment = datetime.fromisoformat(text.replace("Z", "+00:00"))
        except ValueError:
            return None
        if moment.tzinfo is None or moment.utcoffset() is None:
            return None
        return moment.astimezone(timezone.utc).isoformat()
    if isinstance(value, datetime):
        moment = value if value.tzinfo else value.replace(tzinfo=timezone.utc)
        return moment.astimezone(timezone.utc).isoformat()
    return None


def _note_topics(note: dict[str, Any]) -> list[str]:
    topics: list[str] = []
    for item in note.get("topics") or []:
        name = (
            str(item.get("name") or "").strip()
            if isinstance(item, dict)
            else str(item).strip()
        )
        if name:
            topics.append(name)
    return topics


def _log_action(
    run_id: str,
    correlation_id: str,
    *,
    stage: str,
    action: str,
    detail: dict[str, Any],
    ok: bool = True,
    target: str = "",
    account_id: str = "",
    elapsed_ms: int | None = None,
) -> None:
    collection.record_run_action(
        run_id=run_id,
        correlation_id=correlation_id,
        task_id=run_id,
        task_type=TASK_TYPE,
        stage=stage,
        action=action,
        target=target,
        account_id=account_id,
        ok=ok,
        elapsed_ms=elapsed_ms,
        detail=detail,
    )


def _save_notes(
    run_id: str,
    correlation_id: str,
    notes: list[dict[str, Any]],
    payload: dict[str, Any],
) -> int:
    """保存原始层 hash 与标准层快照；返回本次新建快照数。"""
    missing_ids = [
        index
        for index, note in enumerate(notes)
        if not str(note.get("content_id") or note.get("source_id") or "").strip()
    ]
    if missing_ids:
        raise ConnectorError(
            f"第 {missing_ids[0]} 条笔记缺少 content_id，页面结构可能已变化",
            category="structure_changed",
            stage="normalize",
        )
    created_count = 0
    for note in notes:
        content_id = str(note.get("content_id") or note.get("source_id")).strip()
        source_id = str(note.get("source_id") or content_id).strip()
        raw_payload = note.get("raw") if isinstance(note.get("raw"), dict) else {}
        raw = collection.save_raw_note(
            run_id=run_id,
            source=str(note.get("source") or "spider_xhs"),
            source_id=source_id,
            payload=raw_payload,
            collected_at=_utc_now(),
        )
        counts = {name: note.get(name) for name in METRIC_FIELDS}
        statuses = field_status(counts, METRIC_FIELDS)
        missing = [name for name, status in statuses.items() if status != "present"]
        snapshot = collection.save_note_snapshot(
            content_id=content_id,
            source=str(note.get("source") or "spider_xhs"),
            counts=counts,
            run_id=run_id,
            captured_at=_utc_now(),
            content_type=note.get("content_type"),
            author_id=note.get("author_id"),
            published_at=_published_at_iso(note.get("published_at")),
            title=note.get("title"),
            body=note.get("content"),
            topics=_note_topics(note),
            music=note.get("music"),
            media_refs=note.get("media_refs") or [],
            source_tier="A",
        )
        if snapshot["created"]:
            created_count += 1
        payload["saved_notes"].append(
            {
                "content_id": content_id,
                "source_id": source_id,
                "raw_note_id": raw["raw_note_id"],
                "raw_hash": raw["payload_hash"],
                "snapshot_created": snapshot["created"],
                "field_status": snapshot["field_status"],
                "metrics_missing": missing,
            }
        )
        if missing:
            payload["metrics_missing"].append(
                {
                    "content_id": content_id,
                    "missing": missing,
                    "field_status": statuses,
                }
            )
    payload["database"]["raw_notes"] = len(notes)
    payload["database"]["snapshots_created"] = created_count
    _log_action(
        run_id,
        correlation_id,
        stage="persist",
        action="save_notes",
        detail={
            "notes": len(notes),
            "snapshots_created": created_count,
            "metrics_missing": len(payload["metrics_missing"]),
        },
    )
    return created_count


def _as_connector_error(exc: Exception, *, stage: str) -> ConnectorError:
    if isinstance(exc, ConnectorError):
        return exc
    return ConnectorError(
        _safe_text(exc),
        category=collection.classify_failure(str(exc)),
        stage=stage,
    )


def _record_failure(
    payload: dict[str, Any],
    run_id: str,
    correlation_id: str,
    exc: Exception,
    *,
    stage: str,
    target: str = "",
    account_id: str = "",
    elapsed_ms: int | None = None,
) -> tuple[dict[str, Any], int]:
    error = _as_connector_error(exc, stage=stage)
    error_type = (
        error.category if error.category in collection.FAILURE_CLASSES else "unknown"
    )
    policy = collection.failure_policy(error_type)
    recorded = collection.record_failure(
        run_id,
        stage=stage if stage in collection.STAGES else "fetch_list",
        error_type=error_type,
        message=_safe_text(str(error), 500),
    )
    entry = {
        "category": error_type,
        "stage": stage,
        "message": _safe_text(str(error), 300),
        "retryable": bool(recorded["retryable"]),
        "next_action": policy["next_action"],
        "failure_id": recorded["failure_id"],
    }
    payload["failures"].append(entry)
    _log_action(
        run_id,
        correlation_id,
        stage=entry["stage"],
        action="stop",
        ok=False,
        target=target,
        account_id=account_id,
        elapsed_ms=elapsed_ms,
        detail={key: entry[key] for key in ("category", "message", "retryable")},
    )
    payload["finished_at"] = _utc_now()
    if error_type in collection.FATAL_FAILURE_CLASSES:
        payload["status"] = "stopped"
        payload["stopped"] = {
            "category": error_type,
            "reason": _safe_text(error.stopped_reason or str(error), 300),
            "stage": stage,
            "retryable": False,
        }
        return payload, EXIT_STOPPED
    payload["status"] = "failed"
    return payload, EXIT_FAILED


def _finish_success(
    payload: dict[str, Any],
    run_id: str,
    correlation_id: str,
    notes: list[dict[str, Any]],
    created_count: int,
) -> tuple[dict[str, Any], int]:
    empty = not notes
    status = collection.RUN_PARTIAL if empty else collection.RUN_COMPLETED
    payload["status"] = "empty_result" if empty else "completed"
    payload["empty_result"] = {
        "empty": empty,
        "category": "empty_result" if empty else "ok",
        "count": len(notes),
        "reason": (
            "本次返回 0 条笔记；空结果不记为失败，不重试"
            if empty
            else "返回了可保存的笔记"
        ),
    }
    collection.finish_run(
        run_id,
        status,
        collected_count=len(notes),
        new_count=created_count,
        updated_count=0,
    )
    _log_action(
        run_id,
        correlation_id,
        stage="persist",
        action="finish_run",
        detail={
            "status": status,
            "collected_count": len(notes),
            "new_count": created_count,
        },
    )
    payload["finished_at"] = _utc_now()
    return payload, EXIT_OK


def _run_real(
    args: argparse.Namespace,
    run_id: str,
    correlation_id: str,
    payload: dict[str, Any],
) -> tuple[dict[str, Any], int]:
    snapshot = spider_xhs.capability_snapshot(probe_online=True)
    payload["capabilities"] = snapshot
    payload["blocking_reasons"] = _blocking_reasons(snapshot)
    cookie_category = str(snapshot["cookie_usable"].get("category") or "")
    fatal_auth = cookie_category in collection.FATAL_FAILURE_CLASSES
    # Cookie 已配置但已失效（登录/验证码）不属于「未就绪」：真实运行必须先建任务、
    # 落结构化失败证据，再以退出码 3 停止；缺依赖/缺 Cookie 才是 not_ready。
    if payload["blocking_reasons"] and not fatal_auth:
        payload["status"] = "not_ready"
        payload["finished_at"] = _utc_now()
        return payload, EXIT_NOT_READY

    from app.db import init_db

    init_db()

    if args.account:
        target = _resolve_account(args.account)
        target_kind = "account"
        target_value = target["account_id"]
        config = {
            "correlation_id": correlation_id,
            "limit": args.limit,
            "account": args.account,
        }
    else:
        target = {"account_id": "", "platform_user_id": "", "source_url": ""}
        target_kind = "keyword"
        target_value = args.keyword
        config = {
            "correlation_id": correlation_id,
            "limit": args.limit,
            "keyword": args.keyword,
        }

    created = collection.create_run(
        task_type=TASK_TYPE,
        target_kind=target_kind,
        target_value=target_value,
        config=config,
        requested_limit=args.limit,
    )
    run_id = created["run"]["id"]
    payload["run_id"] = run_id
    collection.set_run_correlation(run_id, correlation_id)
    run_context.bind(run_id=run_id, correlation_id=correlation_id)
    payload["database"]["run_id"] = run_id
    payload["database"]["written"] = True

    collection.set_stage(run_id, "open")
    _log_action(
        run_id,
        correlation_id,
        stage="open",
        action="capability_snapshot",
        detail={
            "ready": snapshot["summary"]["ready"],
            "probe_online": True,
            "run_id": run_id,
            "correlation_id": correlation_id,
        },
    )

    scope_id = target.get("account_id") or args.keyword
    if fatal_auth:
        collection.set_stage(run_id, "authenticate")
        reason = str(snapshot["cookie_usable"]["reason"])
        error = ConnectorError(
            reason,
            category=cookie_category,
            stage="authenticate",
            stopped_reason=f"{cookie_category}: {reason}",
        )
        return _record_failure(
            payload,
            run_id,
            correlation_id,
            error,
            stage="authenticate",
            target=_safe_text(scope_id, 300),
            account_id=target.get("account_id", ""),
        )

    notes: list[dict[str, Any]] = []
    started = time.monotonic()
    try:
        collection.set_stage(run_id, "fetch_list")
        if args.account:
            notes = spider_xhs.fetch_user_notes(
                target["platform_user_id"],
                args.limit,
                source_url=target["source_url"],
            )
            action = "fetch_user_notes"
        else:
            notes = spider_xhs.search(args.keyword, limit=args.limit)
            action = "search_keyword"
        elapsed_ms = int((time.monotonic() - started) * 1000)
        _log_action(
            run_id,
            correlation_id,
            stage="fetch_list",
            action=action,
            target=_safe_text(scope_id, 300),
            account_id=target.get("account_id", ""),
            elapsed_ms=elapsed_ms,
            detail={
                "result_count": len(notes),
                "empty": not notes,
                "last_outcome": spider_xhs.last_outcome(),
            },
        )

        collection.set_stage(run_id, "snapshot")
        created_count = _save_notes(run_id, correlation_id, notes, payload)

        if args.account and target["platform_user_id"] and not looks_like_url(
            target["platform_user_id"]
        ):
            collection.set_stage(run_id, "fetch_detail")
            profile = spider_xhs.fetch_user_profile(target["platform_user_id"])
            payload["account_profile"] = profile
            collection.set_stage(run_id, "persist")
            collection.upsert_author(
                author_id=target["platform_user_id"],
                name=str(profile.get("name") or ""),
                description=str(profile.get("description") or ""),
                follower_count=profile.get("follower_count"),
                following_count=profile.get("following_count"),
                note_count=profile.get("note_count"),
                observed_at=_utc_now(),
            )
            collection.save_author_snapshot(
                author_id=target["platform_user_id"],
                counts={
                    "follower_count": profile.get("follower_count"),
                    "following_count": profile.get("following_count"),
                    "note_count": profile.get("note_count"),
                    "likes_total": profile.get("likes_total"),
                },
                run_id=run_id,
                captured_at=_utc_now(),
            )
            _log_action(
                run_id,
                correlation_id,
                stage="fetch_detail",
                action="fetch_user_profile",
                target=target["platform_user_id"],
                account_id=target.get("account_id", ""),
                detail={
                    "name": _safe_text(profile.get("name"), 120),
                    "fields_missing": [
                        name
                        for name in (
                            "follower_count",
                            "following_count",
                            "note_count",
                            "likes_total",
                        )
                        if profile.get(name) is None
                    ],
                },
            )

        return _finish_success(payload, run_id, correlation_id, notes, created_count)
    except Exception as exc:  # noqa: BLE001 - 失败必须分类、落库并停止  # broad-except: 边界层，冒烟脚本边界：异常统一分类落库并停止，已写 run 失败记录
        elapsed_ms = int((time.monotonic() - started) * 1000)
        return _record_failure(
            payload,
            run_id,
            correlation_id,
            exc,
            stage=collection.get_run(run_id).get("current_stage") or "fetch_list",
            target=_safe_text(scope_id, 300),
            account_id=target.get("account_id", ""),
            elapsed_ms=elapsed_ms,
        )


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="真实只读冒烟：能力探测 + 有限串行采集（不发布）",
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--keyword", default="", help="搜索关键词（真实运行时必填其一）")
    group.add_argument("--account", default="", help="目标账号：本地 account_id 或平台用户 ID/主页链接")
    parser.add_argument(
        "--limit",
        type=int,
        default=DEFAULT_LIMIT,
        help=f"单次采集上限，默认 {DEFAULT_LIMIT}，最大 {MAX_LIMIT}",
    )
    parser.add_argument("--dry-run", action="store_true", help="只探测能力，不采集、不写库")
    return parser


def main(argv: list[str] | None = None, stream: TextIO | None = None) -> int:
    if stream is None:
        _configure_utf8_stdout()
    parser = _build_parser()
    args = parser.parse_args(argv)
    output = stream or sys.stdout

    requested_limit = int(args.limit)
    args.limit = max(1, min(requested_limit, MAX_LIMIT))
    correlation_id = run_context.new_id()
    run_id = uuid.uuid4().hex
    # 用 scope 而不是 bind：脚本被进程内调用（测试、其它工具）时，退出后必须
    # 还原调用方的链路上下文，不能把自己的 run_id/correlation_id 留在线程里。
    with run_context.scope(correlation_id=correlation_id, run_id=run_id):
        payload = _base_payload(
            run_id,
            correlation_id,
            "dry_run" if args.dry_run else "real",
            args,
            requested_limit,
        )

        if not args.dry_run and not args.keyword and not args.account:
            payload["status"] = "not_ready"
            payload["blocking_reasons"] = ["真实运行必须指定 --keyword 或 --account"]
            payload["finished_at"] = _utc_now()
            print(json.dumps(payload, ensure_ascii=False, indent=2), file=output)
            return EXIT_NOT_READY

        if args.dry_run:
            payload, code = _dry_run(args, run_id, correlation_id, payload)
        else:
            payload, code = _run_real(args, run_id, correlation_id, payload)

    print(json.dumps(payload, ensure_ascii=False, indent=2), file=output)
    return code


if __name__ == "__main__":
    sys.exit(main())
