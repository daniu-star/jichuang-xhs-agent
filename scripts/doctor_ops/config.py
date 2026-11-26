"""scripts.doctor_ops.config：doctor.py 拆分实现（R14 纯搬移）。"""

from __future__ import annotations

import re


MIN_PYTHON = (3, 11)


APP_PORT = 8765


FORMAT = "jichuang.doctor/1"


TOOL = "doctor"


# 运行时核心依赖：import 名 -> 发行包名（用于读取版本）。
CORE_PACKAGES: tuple[tuple[str, str], ...] = (
    ("fastapi", "fastapi"),
    ("uvicorn", "uvicorn"),
    ("pydantic", "pydantic"),
    ("dotenv", "python-dotenv"),
    ("requests", "requests"),
    ("yaml", "PyYAML"),
    ("playwright", "playwright"),
    ("multipart", "python-multipart"),
)


# Spider_XHS 上游依赖（vendor/Spider_XHS/requirements.txt），只用于真实采集。
SPIDER_PACKAGES: tuple[tuple[str, str], ...] = (
    ("curl_cffi", "curl_cffi"),
    ("execjs", "PyExecJS"),
    ("loguru", "loguru"),
    ("retry", "retry"),
    ("openpyxl", "openpyxl"),
    ("aiohttp", "aiohttp"),
)


# 测试依赖不属于运行必需项，但缺失会让回归测试无法执行。
DEV_PACKAGES: tuple[tuple[str, str], ...] = (
    ("pytest", "pytest"),
    ("httpx2", "httpx2"),
)


# 与 app/services/publishing.py 的 GRAY_MODES 保持一致；doctor 保持轻量只读，

# 不 import 发布编排模块。tests/test_environment_contract.py 会断言两者一致。
GRAY_MODES = ("", "readonly", "publish")


# V2-0-04：默认只监听本机。这里只从启动脚本里解析事实，不 import / 不执行脚本。
START_SCRIPT_CANDIDATES = ("scripts/start.ps1", "start.bat")


LOOPBACK_HOSTS = {"127.0.0.1", "localhost", "::1"}


HOST_ARG_RE = re.compile(r"--host[=\s]+([0-9A-Za-z._:\-]+)")


PORT_ARG_RE = re.compile(r"--port[=\s]+(\d{1,5})")


CREATOR_COOKIE_KEYS = {"web_session", "access-token-creator.xiaohongshu.com"}


COOKIE_KEY_NAMES = {
    "web_session",
    "a1",
    "webId",
    "access-token-creator.xiaohongshu.com",
}


STATUS_PREFIX = {"ok": "[正常]", "warn": "[警告]", "error": "[错误]", "info": "[信息]"}
