"""publish 常量：回收窗口阈值、worker 环境变量旗标。"""

from __future__ import annotations

import logging

LOGGER = logging.getLogger(__name__)

# --- R3：进行中发布会话的恢复与「全局单活跃」原子插入 ----------------------
#
# 全局闸门只靠「库里没有状态属于 ACTIVE 的会话」保证。服务崩溃、服务重启或
# worker 进程启动失败都会留下 status 仍是 ACTIVE 的行；旧代码没有任何回收机制，
# 之后每次发布都会 409，用户只能手工改库。这里补两条：
#   1. recover_stale_sessions()：按可审计的证据把残留行收敛到终态；
#   2. _insert_active_session()：BEGIN IMMEDIATE + NOT EXISTS 的单语句插入，
#      把「全局单活跃」做成数据库层原子不变量（不依赖应用层先查后插）。
#
# stale 判定证据（按可信度排序，逐条落盘到 data/logs/session-recovery.jsonl）：
#   a. 本进程登记的 worker 句柄 poll() 仍为 None，或 heartbeat.json 的
#      pid+token 仍然存活 → 不 stale（「慢」不等于「死」）；
#   b. payload.json 的 parent_pid+parent_token 仍存活，且属主是另一个进程
#      → 不 stale（可能是另一个服务实例，不能替它收尾，避免双活）；
#   c. 属主是当前进程：小于 PREPARE_REGISTRATION_GRACE_SECONDS 视为
#      prepare 的 INSERT→Popen 窗口，不 stale；超过宽限仍没有 worker 登记
#      → stale；
#   d. 属主进程已退出（token 不一致也算退出，防 Windows PID 复用）→ stale；
#   e. 没有任何 pid 证据时（旧版本会话、payload 丢失）才用时间戳兜底：
#      心跳超过 STALE_HEARTBEAT_AGE_SECONDS，或会话目录 45 分钟无写入。
RECOVERY_LOG_FILENAME = "session-recovery.jsonl"

PREPARE_REGISTRATION_GRACE_SECONDS = 60.0

STALE_HEARTBEAT_AGE_SECONDS = 180.0

STALE_SESSION_TIMESTAMP_WINDOW_SECONDS = 45 * 60

_WORKER_ENV_FLAGS = {
    "PLAYWRIGHT_HEADLESS": "playwright_headless",
    "ENABLE_XHS_PUBLISH": "enable_xhs_publish",
    "JICHUANG_ALLOW_AUTO_PUBLISH": "allow_auto_publish",
}

_WORKER_ENV_STRINGS = {
    "XHS_PUBLISH_BASE_URL": "publish_base_url",
    "JICHUANG_DATA_DIR": "data_dir",
    "XHS_GRAY_MODE": "gray_mode",
}
