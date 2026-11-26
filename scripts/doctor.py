"""运行前诊断：只读检查环境、依赖、路径、迁移版本与真实能力开关。

由 ``scripts/doctor.ps1``（``-Json`` / ``-Strict``）与 ``scripts/doctor.sh`` 调用。

退出码（结构化含义，便于 CI 与运维脚本判断）：

- ``0``：全部正常，真实采集/发布能力也已就绪；
- ``1``：存在阻断启动的错误（Python 版本、核心依赖、知识库缺失、数据目录不可写等）；
- ``2``：可启动，但存在警告（例如采集依赖缺失、Cookie 未配置、待迁移）；
- ``3``：``--strict`` 模式下真实采集或真实发布未就绪（能力降级，禁止进入真实灰度）。

输出约定：

- 默认输出中文表格化诊断；
- ``--json`` 只输出 UTF-8 JSON（不混入任何表格文本），字段见 ``build_payload``；
- 无论终端还是重定向文件，输出统一按 UTF-8 编码，修复 Windows GBK 乱码问题。
"""
from __future__ import annotations

import argparse
import importlib.metadata
import importlib.util
import json
import os
import platform
import re
import shutil
import socket
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.doctor_ops.config import (
    APP_PORT,
    COOKIE_KEY_NAMES,
    CORE_PACKAGES,
    CREATOR_COOKIE_KEYS,
    DEV_PACKAGES,
    FORMAT,
    GRAY_MODES,
    HOST_ARG_RE,
    LOOPBACK_HOSTS,
    MIN_PYTHON,
    PORT_ARG_RE,
    SPIDER_PACKAGES,
    START_SCRIPT_CANDIDATES,
    STATUS_PREFIX,
    TOOL,
)
from scripts.doctor_ops.report import (
    Report,
    _installed_versions,
    _package_version,
    configure_stdio,
    utc_now,
)
from scripts.doctor_ops.probes import (
    _cookie_file_info,
    _cookie_names,
    _count_rows,
    _count_rows_in_db,
    _database_diagnostics,
    _playwright_browsers_dir,
    _publisher_flags,
    _read_schema_version,
    _venv_info,
)
from scripts.doctor_ops.network import (
    _bind_info,
    _classify_bind,
    _parse_start_bind_sources,
)
from scripts.doctor_ops.checks import (
    run_checks,
)
from scripts.doctor_ops.cli import (
    _build_parser,
    _next_actions,
    build_payload,
    main,
)

import sys as _sys
import types as _types

from scripts.doctor_ops import config as _m_config
from scripts.doctor_ops import paths as _m_paths
from scripts.doctor_ops import report as _m_report
from scripts.doctor_ops import probes as _m_probes
from scripts.doctor_ops import network as _m_network
from scripts.doctor_ops import checks as _m_checks
from scripts.doctor_ops import cli as _m_cli

_IMPL_MODULES = (_m_config, _m_paths, _m_report, _m_probes, _m_network, _m_checks, _m_cli,)


class DoctorShimModule(_types.ModuleType):
    """把对 shim 的属性赋值转发到真正持有该名字的实现模块。"""

    def __setattr__(self, name: str, value: object) -> None:
        for _module in _IMPL_MODULES:
            if name in vars(_module):
                setattr(_module, name, value)
        super().__setattr__(name, value)


_self = _sys.modules.get(__name__)
if _self is not None:
    _self.__class__ = DoctorShimModule

if __name__ == "__main__":
    raise SystemExit(main())
