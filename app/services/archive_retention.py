"""诊断归档的保留策略：``launch_errors/`` 与 ``publish-*.out/.err.log`` 只增不删。

两条归档都在「发布出问题时」写入，长期运行后单目录可上千个文件：既拖慢目录列举，
也让真正要看的那次失败被淹掉。这里按「最近 N 个文件 / N 天，二者先到」保留，
超出的删最旧。

安全边界（有意收窄，不要扩大）：

- 只处理**指定目录的直接子文件**，不递归、不跟随链接；
- 只删除 ``patterns`` 命中的文件名。``data/logs/`` 根目录还混着 ``app.log``、
  ``web-model-*.out.log``、``xhs-cookie-login.out.log`` 等其它日志，绝不能被顺带清掉；
- 只删文件，不碰会话目录（``data/publish_sessions/``）与数据库；
- 任何失败都只记 warning，**不抛异常、不中断发布**——清理是维护动作，不该成为新的故障点。
"""

from __future__ import annotations

import fnmatch
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

LOGGER = logging.getLogger(__name__)

DEFAULT_MAX_FILES = 200
DEFAULT_MAX_AGE_DAYS = 30

# 与写入点一一对应：
#   app/services/publisher.py   -> publish-{session_id}.out.log / .err.log
#   app/publish_runtime/launch.py -> logs/launch_errors/{session_id}-launch_error.txt
PUBLISH_LOG_PATTERNS = ("publish-*.out.log", "publish-*.err.log")
LAUNCH_ERROR_PATTERNS = ("*.txt",)

# 相对 data_dir/logs 的子路径（_logs_dir 已经带上 "logs" 这一层）
_LAUNCH_ERROR_SUBPATH = ("launch_errors",)


def _matched_files(directory: Path, patterns: Iterable[str]) -> list[Path]:
    """目录的直接子文件里，匹配任一模样的普通文件（不递归、跳过目录）。"""
    try:
        entries = list(directory.iterdir())
    except OSError:
        return []
    patterns = tuple(patterns)
    matched: list[Path] = []
    for entry in entries:
        try:
            if not entry.is_file():
                continue
        except OSError:
            continue
        if any(fnmatch.fnmatch(entry.name, pattern) for pattern in patterns):
            matched.append(entry)
    return matched


def _mtime(path: Path) -> float:
    try:
        return path.stat().st_mtime
    except OSError:
        return 0.0


def prune_directory(
    directory: Path | str,
    *,
    patterns: Iterable[str],
    max_files: int = DEFAULT_MAX_FILES,
    max_age_days: int = DEFAULT_MAX_AGE_DAYS,
    now: datetime | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    """按「最近 ``max_files`` 个文件 / ``max_age_days`` 天」清理一个目录。

    保留规则：文件既不超过 ``max_age_days`` 天，又排不进「超出最近 max_files 个」的名次
    之外，就保留；任一条件触发即删除。删除顺序是从最旧的开始。

    ``dry_run=True`` 只统计「本该删几个」，不动盘（`scripts/prune_archives.py` 的默认行为）。

    返回统计而不是 True/False：调用方要能记「删了几个、上限多少」，测试也要能断言。
    """
    target = Path(directory)
    result: dict[str, Any] = {
        "directory": str(target),
        "scanned": 0,
        "deleted": 0,
        "kept": 0,
        "errors": 0,
        "limit_files": int(max_files),
        "limit_days": int(max_age_days),
        "dry_run": bool(dry_run),
    }
    if max_files < 0 or max_age_days < 0:
        raise ValueError("max_files/max_age_days 不能为负数")

    files = _matched_files(target, patterns)
    result["scanned"] = len(files)
    if not files:
        return result

    moment = now or datetime.now(timezone.utc)
    cutoff = moment.timestamp() - int(max_age_days) * 86400
    ordered = sorted(files, key=lambda item: (_mtime(item), item.name))
    total = len(ordered)

    for index, path in enumerate(ordered):
        rank_from_newest = total - index - 1
        too_old = _mtime(path) < cutoff
        over_limit = rank_from_newest >= int(max_files)
        if not (too_old or over_limit):
            continue
        if not dry_run:
            try:
                path.unlink()
            except OSError as exc:
                # 权限不足/文件被占用：跳过，继续清其它文件
                result["errors"] += 1
                LOGGER.warning(
                    "归档清理：删除失败 %s（%s）", path.name, exc.strerror or type(exc).__name__
                )
                continue
        result["deleted"] += 1

    result["kept"] = result["scanned"] - result["deleted"]
    return result


def _logs_dir(settings_obj: Any) -> Path:
    return Path(getattr(settings_obj, "data_dir")) / "logs"


def prune_launch_errors(
    *,
    settings_obj: Any = None,
    max_files: int = DEFAULT_MAX_FILES,
    max_age_days: int = DEFAULT_MAX_AGE_DAYS,
    now: datetime | None = None,
) -> dict[str, Any]:
    if settings_obj is None:
        from app.config import settings as settings_obj
    directory = _logs_dir(settings_obj).joinpath(*_LAUNCH_ERROR_SUBPATH)
    return prune_directory(
        directory,
        patterns=LAUNCH_ERROR_PATTERNS,
        max_files=max_files,
        max_age_days=max_age_days,
        now=now,
    )


def prune_publish_logs(
    *,
    settings_obj: Any = None,
    max_files: int = DEFAULT_MAX_FILES,
    max_age_days: int = DEFAULT_MAX_AGE_DAYS,
    now: datetime | None = None,
) -> dict[str, Any]:
    if settings_obj is None:
        from app.config import settings as settings_obj
    return prune_directory(
        _logs_dir(settings_obj),
        patterns=PUBLISH_LOG_PATTERNS,
        max_files=max_files,
        max_age_days=max_age_days,
        now=now,
    )


def prune_all(
    *,
    settings_obj: Any = None,
    max_files: int = DEFAULT_MAX_FILES,
    max_age_days: int = DEFAULT_MAX_AGE_DAYS,
    now: datetime | None = None,
) -> dict[str, Any]:
    """清理两类归档，每个目录记一条日志。**永不抛异常**。

    R13 起由调度器每日 ``archive_prune`` 任务调用（23:40，best-effort）；
    发布主链路 ``publishing.prepare()`` 不再做文件清理，避免维护动作影响发布。
    """
    results: dict[str, dict[str, Any]] = {}
    try:
        results["launch_errors"] = prune_launch_errors(
            settings_obj=settings_obj,
            max_files=max_files,
            max_age_days=max_age_days,
            now=now,
        )
        results["publish_logs"] = prune_publish_logs(
            settings_obj=settings_obj,
            max_files=max_files,
            max_age_days=max_age_days,
            now=now,
        )
    except Exception as exc:  # noqa: BLE001 - 维护动作绝不阻断发布
        LOGGER.warning("归档清理失败（不影响发布）：%s", type(exc).__name__)
        return {"ok": False, "results": results, "deleted": 0, "errors": 0}

    deleted = 0
    errors = 0
    for name, item in results.items():
        deleted += int(item.get("deleted") or 0)
        errors += int(item.get("errors") or 0)
        if item.get("deleted") or item.get("errors"):
            LOGGER.warning(
                "归档清理：%s 删除 %d 个（上限 %d 个文件 / %d 天），保留 %d 个，失败 %d 个",
                name,
                int(item.get("deleted") or 0),
                int(item.get("limit_files") or 0),
                int(item.get("limit_days") or 0),
                int(item.get("kept") or 0),
                int(item.get("errors") or 0),
            )
        else:
            LOGGER.info(
                "归档清理：%s 无需清理（上限 %d 个文件 / %d 天，现有 %d 个）",
                name,
                int(item.get("limit_files") or 0),
                int(item.get("limit_days") or 0),
                int(item.get("scanned") or 0),
            )
    return {"ok": True, "results": results, "deleted": deleted, "errors": errors}


__all__ = [
    "DEFAULT_MAX_FILES",
    "DEFAULT_MAX_AGE_DAYS",
    "PUBLISH_LOG_PATTERNS",
    "LAUNCH_ERROR_PATTERNS",
    "prune_directory",
    "prune_launch_errors",
    "prune_publish_logs",
    "prune_all",
]