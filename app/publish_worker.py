"""发布Worker：使用小红书"文字配图"功能自动生成图片并发布笔记。

流程：登录小红书 → 点击"发布" → 点击"上传图文" → 点击"文字配图" →
     输入文字 → 点击"生成图片" → (超出则"再写一张") → 点击"发布笔记"

资源所有权（V2-0-05）：本模块运行在 `python -m app.publish_worker <session_id>`
子进程里，浏览器资源只在进程内创建，也必须在进程内确定性关闭：
- sync_playwright() 连接（含其驱动子进程）：main() 创建，finally 最后关闭；
- browser（launch_persistent_context 背后的浏览器）：context.browser 取得，
  由 close_browser_resources() 在 context 之后关闭；
- context（持久化上下文，独占账号 Profile 目录）：launch_persistent_context()
  创建，由 close_browser_resources() 关闭；
- page：context.pages[0] 或 context.new_page() 创建，先于 context 关闭；
- 子进程本身：由 app.services.publisher.prepare_publish() 创建，worker 不回收
  自己；父进程消失时通过 ParentGone 自行收尾，服务侧由
  publisher.shutdown_workers() 先取消再强制终止。
关闭顺序固定 page → context → browser → playwright；成功、失败、取消、
ParentGone、异常、超时六种退出路径都走同一个 finally，每个资源的关闭结果都写入
cleanup.jsonl（收尾动作流，不污染业务动作流），失败还会写进 status.json 的
cleanup 字段，不允许静默吞异常。浏览器关闭超时由 _CloseWatchdog 逐级兜底回收。
"""

from __future__ import annotations

import sys
import time

from app import proc
from app.config import settings

from app.publish_runtime.common import (
    LOGGER,
    WORKER_VERSION,
    _redact_detail,
    now,
    _write_status_payload,
    write_status,
    HEARTBEAT_FILENAME,
    HEARTBEAT_INTERVAL_SECONDS,
    _write_heartbeat,
    _refresh_heartbeat,
    SUPPRESSED_ERROR_LOG_LIMIT,
    _log_suppressed_error,
    cookie_items,
    _pause,
    ANOMALY_TEXTS,
    page_text,
    detect_anomaly,
    log_action,
    log_cleanup_action,
)

from app.publish_runtime.launch import (
    LAUNCH_ATTEMPTS,
    LAUNCH_BACKOFF_SECONDS,
    LAUNCH_ATTEMPT_ERROR_CHARS,
    LAUNCH_ERROR_FILENAME,
    LAUNCH_ERROR_MAX_CHARS,
    LAUNCH_FAILED_MESSAGE,
    launch_with_retry,
    _cleanup_stale_browser,
    _mark_launch_failed,
)

from app.publish_runtime.processes import (
    CLOSE_STALL_SECONDS,
    CLOSE_ABORT_SECONDS,
    _TH32CS_SNAPPROCESS,
    _MAX_PATH,
    _iter_processes,
    _descendant_processes,
    _terminate_process_tree,
    _pid_exited,
    _wait_pids_gone,
    _reap_processes,
    _dedupe_failures,
    _CloseWatchdog,
    _close_one,
    close_browser_resources,
    close_playwright_connection,
    record_cleanup,
)

from app.publish_runtime.dom import (
    first_visible,
    _parent_alive,
    ParentGone,
    wait_visible,
    RESULT_CHECK_TIMEOUT_MS_SANDBOX,
    RESULT_CHECK_TIMEOUT_MS_REAL,
    wait_publish_result,
    click_publish_button,
    click_upload_image_text,
    upload_images,
    click_text_with_image,
    type_text_content,
    click_generate_image,
    click_write_another,
    click_publish_note,
    fill_title,
    save_debug_snapshot,
)

from app.publish_runtime.creator import (
    CREATOR_PUBLISH_URL,
    creator_identity,
    creator_choose_image_tab,
    creator_upload_images,
    creator_fill_title,
    creator_fill_body,
    _cdp_find_node,
    _cdp_attrs,
    creator_publish_state,
    creator_click_publish,
    _watch_publish_api,
    _parse_publish_response,
    creator_result,
    _creator_preview,
    _save_account_cookies,
    _wait_creator_identity,
)

from app.publish_runtime.flow import (
    _run_creator_flow,
)

from app.publish_runtime.entry import main

# R8 拆分说明：以下模块级可变状态不能做值拷贝（否则 shim 上的读写会与实际
# 状态脱钩），改为动态代理到 app.publish_runtime.common，保证读写同一对象。
from app.publish_runtime import common as _state_module

_STATE_NAMES = frozenset({
    "_PROFILE",
    "_heartbeat_last_write",
    "_suppressed_error_counts",
})


def __getattr__(name: str):
    if name in _STATE_NAMES:
        return getattr(_state_module, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


if __name__ == "__main__":
    main(sys.argv[1])
