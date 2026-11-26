"""scripts.doctor_ops.report：doctor.py 拆分实现（R14 纯搬移）。"""

from __future__ import annotations

from typing import Any
from datetime import datetime, timezone
import importlib.metadata
import importlib.util
import sys
from scripts.doctor_ops.config import (
    STATUS_PREFIX,
)


def configure_stdio() -> None:
    """统一标准流为 UTF-8，修复 Windows GBK 控制台/重定向乱码（P1-12）。"""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is None:
            continue
        try:
            reconfigure(encoding="utf-8", errors="replace")
        except (OSError, ValueError):
            continue


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _package_version(dist_name: str) -> str | None:
    try:
        return importlib.metadata.version(dist_name)
    except importlib.metadata.PackageNotFoundError:
        return None


def _installed_versions(
    packages: tuple[tuple[str, str], ...],
) -> dict[str, str | None]:
    return {name: _package_version(dist) for name, dist in packages}


class Report:
    """收集结构化检查项，并按模式输出人类可读文本或纯 JSON。"""

    def __init__(self) -> None:
        self.checks: list[dict[str, Any]] = []
        self.payload: dict[str, Any] = {}

    def add(
        self,
        check_id: str,
        status: str,
        message: str,
        details: dict[str, Any] | None = None,
    ) -> None:
        if status not in STATUS_PREFIX:
            raise ValueError(f"未知检查状态：{status}")
        self.checks.append(
            {
                "id": check_id,
                "status": status,
                "message": message,
                "details": details or {},
            }
        )

    def counts(self) -> dict[str, int]:
        counts = {"ok": 0, "warn": 0, "error": 0, "info": 0}
        for item in self.checks:
            counts[item["status"]] += 1
        counts["total"] = len(self.checks)
        return counts

    def print_human(self) -> None:
        for item in self.checks:
            print(f"{STATUS_PREFIX[item['status']]} {item['message']}")
