"""浏览器启动重试与启动失败诊断（R7）。"""
from __future__ import annotations

import time
from pathlib import Path
from typing import Any

from app.config import settings
from app.services.behavior import redact

from .common import LOGGER, _log_suppressed_error, write_status

# 浏览器启动重试：只重试「拉起浏览器」这一步，绝不重试整单发布。
# R5-N8 取证：Chromium 已 <launched> 但在 Playwright 通过 --remote-debugging-pipe
# 连上之前退出，日志里只有安全软件 hook 打出的
# "ANOMALY: meaningless REX prefix used"，没有 profile 占用类报错；失败发生在
# 任何发布动作之前，因此第二次 launch 安全，且不改动 Profile 目录以保留登录态。
LAUNCH_ATTEMPTS = 2
LAUNCH_BACKOFF_SECONDS = 1.5
# Profile 被占用不是「安全软件拦截」：同一账号上一个 paused 会话可能还持有
# browser-profile。此时给足释放时间再试，并单独归类，避免把等待问题误诊成环境问题。
LAUNCH_PROFILE_IN_USE_ATTEMPTS = 3
LAUNCH_PROFILE_WAIT_SECONDS = 15.0
LAUNCH_PROFILE_WAIT_POLL_SECONDS = 0.5
LAUNCH_ATTEMPT_ERROR_CHARS = 400
LAUNCH_ERROR_FILENAME = "launch_error.txt"
LAUNCH_ERROR_MAX_CHARS = 8000
LAUNCH_FAILED_MESSAGE = (
    "浏览器启动失败，本次未发布任何内容，可直接重试。"
    "若持续失败，请检查本机安全软件是否拦截 chrome.exe"
)
PROFILE_IN_USE_MESSAGE = (
    "该账号有正在进行的发布会话占用浏览器配置，本次未发布任何内容。"
    "请等待该会话结束后重试"
)

# Playwright 异常串里会带 Chromium 自己的输出；识别 profile 占用的特征。
# exitCode=21 即 Chromium 的 CHROME_RESULT_CODE_PROFILE_IN_USE。
_PROFILE_IN_USE_MARKERS = (
    "exitcode=21",
    "profile_in_use",
    "profile in use",
    "user data directory is already in use",
    "failed to create a processsingleton",
)
_PROFILE_LOCK_NAMES = ("lockfile", "SingletonLock", "SingletonCookie", "SingletonSocket")


def classify_launch_error(exc: BaseException) -> str:
    """把 launch 异常归类：profile_in_use=浏览器配置被其它会话占用；other=其余。

    只看异常文本里的 Chromium 特征，不改变异常类型；未识别一律按 other，
    保持 R7「其它失败 2 次 + 1.5s 退避」的既有行为。
    """
    text = str(exc).lower()
    for marker in _PROFILE_IN_USE_MARKERS:
        if marker in text:
            return "profile_in_use"
    return "other"


def _profile_locked(profile_dir: Path | None) -> bool:
    """Profile 目录是否仍有 Chromium 锁文件；无法判断时按「仍占用」处理。"""
    if profile_dir is None:
        return True
    try:
        return any((profile_dir / name).exists() for name in _PROFILE_LOCK_NAMES)
    except OSError:
        return True


def _wait_profile_release(
    profile_dir: Path | None, timeout: float, poll: float
) -> float:
    """在 timeout 内轮询 profile 锁是否消失；返回实际等待秒数（不超过 timeout）。"""
    started = time.time()
    window = max(0.0, float(timeout))
    deadline = started + window
    interval = max(0.05, float(poll))
    while _profile_locked(profile_dir):
        remaining = deadline - time.time()
        if remaining <= 0:
            break
        time.sleep(min(interval, remaining))
    return min(time.time() - started, window)


def launch_with_retry(
    launch,
    *,
    attempts: int = LAUNCH_ATTEMPTS,
    backoff: float = LAUNCH_BACKOFF_SECONDS,
    on_attempt=None,
    profile_dir: Path | None = None,
    profile_attempts: int = LAUNCH_PROFILE_IN_USE_ATTEMPTS,
    profile_wait: float = LAUNCH_PROFILE_WAIT_SECONDS,
    profile_poll: float = LAUNCH_PROFILE_WAIT_POLL_SECONDS,
) -> tuple[object, list[dict[str, Any]]]:
    """拉起浏览器；失败重试，最终仍失败则原样抛出最后一次异常（保留根因）。

    只做「重试 + 记录」，不吞异常、不包装异常类型。on_attempt(record) 在每次
    尝试结束后调用（成功/失败都调用），record 形如
    {"attempt": 1, "ok": False, "error": "<脱敏且截断>", "seconds": 0.8}。

    普通失败沿用 R7 的 2 次 + backoff；若异常被 classify_launch_error 判为
    profile_in_use（同一账号上一个会话还占着浏览器配置），则最多尝试 3 次，
    并在总窗口 profile_wait 内轮询 profile 锁释放后再试。等待有硬上限，
    不改动/不删除 profile 目录（登录态必须保留）。
    """
    total = max(1, int(attempts))
    profile_total = max(total, int(profile_attempts))
    limit = total
    waited = 0.0
    records: list[dict[str, Any]] = []
    attempt = 0
    while attempt < limit:
        attempt += 1
        started = time.time()
        try:
            context = launch()
        except Exception as exc:
            classification = classify_launch_error(exc)
            record = {
                "attempt": attempt,
                "ok": False,
                "error": redact(str(exc))[:LAUNCH_ATTEMPT_ERROR_CHARS],
                "seconds": round(time.time() - started, 3),
                "classification": classification,
            }
            records.append(record)
            if on_attempt is not None:
                on_attempt(record)
            if classification == "profile_in_use" and profile_total > limit:
                limit = profile_total
            if attempt >= limit:
                # 原样抛出：调用方据此把完整异常落到 launch_error.txt 并写失败态
                raise
            if classification == "profile_in_use":
                remaining = max(0.0, float(profile_wait) - waited)
                if remaining > 0:
                    waited += _wait_profile_release(
                        profile_dir, remaining, profile_poll
                    )
            else:
                time.sleep(backoff)
            continue
        record = {
            "attempt": attempt,
            "ok": True,
            "error": "",
            "seconds": round(time.time() - started, 3),
        }
        records.append(record)
        if on_attempt is not None:
            on_attempt(record)
        return context, records
    raise RuntimeError("launch_with_retry 未执行任何尝试")  # pragma: no cover


def _cleanup_stale_browser(profile_dir: Path) -> dict[str, Any]:
    """第二次启动前记录疑似残留（不删数据、不 kill 进程）。

    R11 已确认 profile 确实会被同账号的 paused 会话占用（Chromium exitCode=21），
    但占用者可能是另一个仍在工作的会话，清理动作不能误杀它；这里只把可疑残留
    记进日志供排障，真正的等待/分类交给 classify_launch_error 与 profile 锁轮询。
    返回信息供测试与排障引用。
    """
    info: dict[str, Any] = {
        "profile": profile_dir.name,
        "chrome_debug_log": False,
        "singleton_files": [],
        "removed": [],
    }
    try:
        debug_log = profile_dir / "chrome_debug.log"
        if debug_log.exists():
            info["chrome_debug_log"] = True
            try:
                size = debug_log.stat().st_size
            except OSError:
                size = -1
            LOGGER.info(
                "浏览器重试前发现 chrome_debug.log（不删除）：profile=%s size=%s",
                profile_dir.name,
                size,
            )
        singleton_files = sorted(path.name for path in profile_dir.glob("Singleton*"))
        if singleton_files:
            info["singleton_files"] = singleton_files
            LOGGER.info(
                "浏览器重试前发现疑似陈旧锁文件（不删除）：profile=%s files=%s",
                profile_dir.name,
                singleton_files,
            )
    except OSError as exc:
        _log_suppressed_error("cleanup_stale_browser", exc, stage="launch_browser")
        info["error"] = type(exc).__name__
    return info


def _mark_launch_failed(
    session_dir: Path,
    exc: BaseException,
    attempts: list[dict[str, Any]],
) -> None:
    """launch 最终失败：完整诊断写 launch_error.txt，状态写可行动的 failed。

    绝不写 result_unknown（本次没有发出任何发布动作），也绝不重试整单发布。
    """
    classification = classify_launch_error(exc)
    lines = [f"attempts: {len(attempts)}", f"classification: {classification}"]
    for record in attempts:
        lines.append(
            "attempt {attempt}: ok={ok} seconds={seconds} error={error}".format(
                attempt=record.get("attempt"),
                ok=record.get("ok"),
                seconds=record.get("seconds"),
                error=record.get("error", ""),
            )
        )
    lines.append("")
    lines.append(str(exc))
    text = redact("\n".join(lines))[:LAUNCH_ERROR_MAX_CHARS]
    try:
        (session_dir / LAUNCH_ERROR_FILENAME).write_text(text, encoding="utf-8")
    except OSError as write_exc:
        _log_suppressed_error(
            "launch_error_write",
            write_exc,
            session_dir=session_dir,
            stage="launch_browser",
        )
    # 会话目录属于临时产物，可能被清理或随会话归档；用户报障需要一份能直接
    # 发出来的证据。这里在同一次失败里额外留一份到 data/logs/launch_errors/，
    # 内容与脱敏口径完全一致，不额外记录任何凭证。
    try:
        archive_dir = settings.data_dir / "logs" / "launch_errors"
        archive_dir.mkdir(parents=True, exist_ok=True)
        (archive_dir / f"{session_dir.name}-{LAUNCH_ERROR_FILENAME}").write_text(
            text, encoding="utf-8"
        )
    except OSError as archive_exc:
        _log_suppressed_error(
            "launch_error_archive",
            archive_exc,
            session_dir=session_dir,
            stage="launch_browser",
        )
    write_status(
        session_dir,
        "failed",
        PROFILE_IN_USE_MESSAGE
        if classification == "profile_in_use"
        else LAUNCH_FAILED_MESSAGE,
        error_stage="launch_browser",
        failure_code="browser_launch_failed",
    )
