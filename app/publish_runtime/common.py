"""发布 Worker 公共基础设施。

状态写库、心跳、被抑制异常记录、动作日志与页面操作节流等被其余模块共用的能力。
"""
from __future__ import annotations

import json
import logging
import os
import random
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app import proc
from app.config import settings
from app.services.behavior import BehaviorProfile, redact
from app.services.xhs_capability import contracts as capability_contracts

LOGGER = logging.getLogger("app.publish_worker")

_PROFILE: BehaviorProfile | None = None

# 版本号随发布流程重大变更递增，便于排查旧会话与 selector 漂移
WORKER_VERSION = "publish-worker-v3"


def _redact_detail(detail: dict[str, Any]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in detail.items():
        result[str(key)] = redact(value) if isinstance(value, str) else value
    return result


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _write_status_payload(session_dir: Path, payload: dict[str, Any]) -> None:
    """原子写 status.json；Windows 上目标文件被占用时短暂退避重试。"""
    temp = session_dir / "status.tmp"
    target = session_dir / "status.json"
    temp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    # Windows 上目标文件正被服务进程或前端读取时 os.replace 会抛 WinError 5；
    # 短暂退避重试即可，连续失败则退化为直接写入（读取方容忍解析失败并会重试）。
    for attempt in range(6):
        try:
            temp.replace(target)
            return
        except PermissionError:
            time.sleep(0.05 * (attempt + 1))
    target.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")


def _derive_result_state(status: str) -> str:
    """按 worker 终态补结果四态；非终态返回空串（不猜）。"""
    if status == "published":
        return capability_contracts.RESULT_CONFIRMED
    if status == "result_unknown":
        return capability_contracts.RESULT_UNKNOWN
    if status in {"failed", "cancelled"}:
        return capability_contracts.RESULT_FAILED
    return ""


def write_status(
    session_dir: Path,
    status: str,
    message: str,
    platform_url: str = "",
    error_stage: str = "",
    *,
    screenshot_path: str = "",
    failure_code: str = "",
    result_state: str = "",
    resolution_source: str = "",
    extra: dict[str, Any] | None = None,
) -> None:
    payload = {
        "status": status,
        "message": message,
        "platform_url": platform_url,
        "error_stage": error_stage,
        "updated_at": now(),
        "worker_version": WORKER_VERSION,
    }
    if screenshot_path:
        payload["screenshot_path"] = screenshot_path
    if failure_code:
        payload["failure_code"] = failure_code
    # 结果四态兜底：旧调用点只传 status 时，这里按终态补齐，避免新行永远空串
    # 被监控归到 unrecorded（任务书 T1.4：发布结果必须可对账）。
    if not result_state:
        result_state = _derive_result_state(status)
    if not resolution_source and result_state:
        resolution_source = f"status:{status}"
    if result_state:
        payload["result_state"] = result_state
    if resolution_source:
        payload["resolution_source"] = resolution_source
    if extra:
        payload.update({key: value for key, value in extra.items() if value is not None})
    _write_status_payload(session_dir, payload)
    _write_heartbeat(session_dir)


# 心跳：服务端 recover_stale_sessions() 用它区分「会话慢」与「会话死」。
# 只写存活证明，不承载业务状态；10s 节流，避免等待循环里刷屏。
HEARTBEAT_FILENAME = "heartbeat.json"
HEARTBEAT_INTERVAL_SECONDS = 10.0
_heartbeat_last_write = 0.0


def _write_heartbeat(session_dir: Path, stage: str = "") -> None:
    global _heartbeat_last_write
    _heartbeat_last_write = time.time()
    payload = {
        "pid": os.getpid(),
        "token": proc.start_token(os.getpid()),
        "at": now(),
        "stage": stage,
        "worker_version": WORKER_VERSION,
    }
    temp = session_dir / "heartbeat.tmp"
    try:
        temp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        temp.replace(session_dir / HEARTBEAT_FILENAME)
    except OSError as exc:
        # 心跳写不出去时恢复逻辑会退化为时间戳兜底，但运维必须能在 .err.log 看到
        _log_suppressed_error("heartbeat_write", exc, session_dir=session_dir, stage=stage)


def _refresh_heartbeat(session_dir: Path, stage: str = "") -> None:
    """周期性刷新心跳（最长 HEARTBEAT_INTERVAL_SECONDS 一次）。"""
    if time.time() - _heartbeat_last_write < HEARTBEAT_INTERVAL_SECONDS:
        return
    _write_heartbeat(session_dir, stage)


_suppressed_error_counts: dict[str, int] = {}
SUPPRESSED_ERROR_LOG_LIMIT = 3


def _log_suppressed_error(
    action: str,
    exc: BaseException,
    *,
    session_dir: Path | None = None,
    stage: str = "",
) -> None:
    """best-effort 分支吞掉异常时至少留痕（带会话 id 与阶段，写 stderr）。

    这些分支的存在意义是「局部失败不中断主流程」，但不能连发生了什么都不知道；
    LOGGER 的输出会进 publish-<session>.err.log。轮询类分支只记前几次，
    避免页面持续异常时把日志刷爆（计数仍会保留）。
    """
    count = _suppressed_error_counts.get(action, 0) + 1
    _suppressed_error_counts[action] = count
    if count > SUPPRESSED_ERROR_LOG_LIMIT:
        return
    session = session_dir.name if session_dir is not None else "-"
    LOGGER.error(
        "已忽略异常 action=%s session=%s stage=%s count=%d: %s: %s",
        action,
        session,
        stage or "-",
        count,
        type(exc).__name__,
        redact(str(exc)),
    )

def cookie_items(raw: str) -> list[dict[str, Any]]:
    result = []
    for part in raw.split(";"):
        if "=" not in part:
            continue
        name, value = part.strip().split("=", 1)
        if not name:
            continue
        result.append(
            {
                "name": name,
                "value": value,
                "domain": ".xiaohongshu.com",
                "path": "/",
                "secure": True,
                "sameSite": "Lax",
            }
        )
    return result


def _pause(page, ms: int) -> None:
    """按行为策略缩放等待；沙盒演练压缩上限，正式站点保持原节奏。"""
    profile = _PROFILE or BehaviorProfile()
    wait = int(ms * profile.scale)
    if settings.sandbox_publish:
        wait = min(wait, 250)
    else:
        # 真实模式加入非负抖动，避免每次等待完全一致
        wait += random.randint(0, 350)
    page.wait_for_timeout(max(1, wait))


# 5.2.D：页面出现这些文字时立即停止，不再执行后续动作
ANOMALY_TEXTS: dict[str, tuple[str, ...]] = {
    "captcha": ("请完成验证", "安全验证", "验证码", "拖动滑块", "人机验证", "完成验证后继续"),
    "account_abnormal": ("账号异常", "操作过于频繁", "访问频繁", "当前环境异常", "请求异常"),
    "login_expired": ("扫码登录", "手机号登录", "登录后查看"),
}


def page_text(page) -> str:
    try:
        return page.evaluate("() => (document.body && document.body.innerText || '').slice(0, 4000)")
    except Exception as exc:  # noqa: BLE001 - 记账后继续（R14）
        _log_suppressed_error('page_text', exc)
        return ""


def detect_anomaly(page) -> str:
    """返回熔断信号名；空字符串表示页面正常。"""
    try:
        if page.is_closed():
            return "browser_crashed"
        url = (page.url or "").lower()
    except Exception as exc:  # noqa: BLE001 - 记账后继续（R14）
        return "browser_crashed"
        _log_suppressed_error('detect_anomaly_url', exc)
    if "login" in url:
        return "login_expired"
    text = page_text(page)
    for signal in ("captcha", "account_abnormal", "login_expired"):
        if any(token in text for token in ANOMALY_TEXTS[signal]):
            return signal
    return ""


def log_action(
    session_dir: Path,
    task_id: str,
    stage: str,
    action: str,
    *,
    target: str = "",
    ok: bool = True,
    elapsed_ms: int | None = None,
    detail: dict[str, Any] | None = None,
) -> None:
    """动作日志落盘；写入前统一脱敏，Cookie 与令牌不会进入日志。"""
    entry = {
        "task_id": task_id,
        "stage": stage,
        "action": action,
        "target": redact(target)[:300],
        "ok": bool(ok),
        "elapsed_ms": elapsed_ms,
        "detail": _redact_detail(detail or {}),
        "at": now(),
    }
    try:
        with (session_dir / "actions.jsonl").open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception as exc:  # noqa: BLE001 - 动作日志失败不能中断发布
        _log_suppressed_error("log_action", exc, session_dir=session_dir, stage=stage)


def log_cleanup_action(
    session_dir: Path,
    task_id: str,
    action: str,
    *,
    stage: str = "cleanup",
    target: str = "",
    ok: bool = True,
    elapsed_ms: int | None = None,
    detail: dict[str, Any] | None = None,
) -> None:
    """关闭动作写 cleanup.jsonl，与业务动作流 actions.jsonl 分开。

    actions.jsonl 会由 behavior.import_action_file() 增量导入数据库，并用最后
    一条的 stage 作为任务 summary.final_stage（既有口径是「业务最后阶段」）。
    清理属于收尾动作，混进去会把 final_stage 变成 cleanup、破坏既有契约，所以
    单独落盘；记录仍带 task_id/stage/ok，可审计、可 grep。写盘失败打到 stderr，
    不静默吞掉（清理日志本身就是失败排查入口）。
    """
    entry = {
        "task_id": task_id,
        "stage": stage,
        "action": action,
        "target": redact(target)[:300],
        "ok": bool(ok),
        "elapsed_ms": elapsed_ms,
        "detail": _redact_detail(detail or {}),
        "at": now(),
    }
    try:
        with (session_dir / "cleanup.jsonl").open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception as exc:
        print(f"[cleanup] 写入 cleanup.jsonl 失败：{type(exc).__name__}: {exc}", file=sys.stderr)
