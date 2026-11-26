"""连接器常量与只读契约声明（原 spider_xhs.py 模块级常量）。"""

from __future__ import annotations

import logging
import re

CONNECTOR_VERSION = "spider-xhs-readonly-v2.2.1"

LOGGER = logging.getLogger(__name__)

# 上游依赖与本地仓库：缺任何一项都无法构造真实客户端。
SPIDER_DEPENDENCIES: tuple[str, ...] = ("curl_cffi", "execjs", "loguru")

# XHSPcAuth.from_cookie 的硬性要求；缺任意一个都无法通过鉴权。
REQUIRED_COOKIE_NAMES: tuple[str, ...] = ("a1", "web_session")

# 只读边界：连接器只暴露这些操作，发布相关能力不在此模块内。
READ_ONLY_OPERATIONS: tuple[str, ...] = (
    "status",
    "capability_snapshot",
    "search",
    "fetch_user_notes",
    "fetch_user_profile",
)

NETWORK_PROBE_URL = "https://www.xiaohongshu.com/"

NETWORK_PROBE_TIMEOUT = 3.0

_SENSITIVE_PAIR = re.compile(
    r"(xsec_token|xsec_source|web_session|a1)=([^&;\s]+)", re.IGNORECASE
)

_COOKIE_HEADER = re.compile(r"(?i)(cookie:\s*).+")
