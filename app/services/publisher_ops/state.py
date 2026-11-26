"""进程/线程共享的可变注册表：活动 worker、最近一次 shutdown 报告。"""

from __future__ import annotations

from typing import Any
import subprocess

# 服务进程持有的 worker 句柄：服务退出或测试收尾时用它统一回收，避免孤儿浏览器
_ACTIVE_WORKERS: dict[str, subprocess.Popen] = {}

# 最近一次 shutdown_workers() 的逐步骤结果；服务退出与测试可以用它断言回收是否干净
_SHUTDOWN_REPORT: dict[str, Any] = {}
