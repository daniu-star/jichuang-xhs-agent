"""Worker 入口：main() 与浏览器生命周期编排。"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from app.config import settings
from app.services.behavior import behavior_profile, circuit_decision, redact

from . import common
from .common import (
    LOGGER,
    _pause,
    _refresh_heartbeat,
    _write_heartbeat,
    cookie_items,
    detect_anomaly,
    log_action,
    log_cleanup_action,
    write_status,
)
from .creator import CREATOR_PUBLISH_URL
from .dom import (
    ParentGone,
    _parent_alive,
    click_generate_image,
    click_publish_button,
    click_publish_note,
    click_upload_image_text,
    click_text_with_image,
    click_write_another,
    fill_title,
    save_debug_snapshot,
    type_text_content,
    upload_images,
    wait_publish_result,
)
from .flow import _run_creator_flow
from .launch import (
    LAUNCH_ATTEMPT_ERROR_CHARS,
    _cleanup_stale_browser,
    _mark_launch_failed,
    classify_launch_error,
    launch_with_retry,
)
from .processes import (
    _CloseWatchdog,
    close_browser_resources,
    close_playwright_connection,
    record_cleanup,
)

def main(session_id: str) -> None:
    from playwright.sync_api import sync_playwright

    common._PROFILE = behavior_profile()

    session_dir = settings.publish_sessions_dir / session_id
    payload = json.loads((session_dir / "payload.json").read_text(encoding="utf-8"))
    # 尽早写心跳：worker 启动（浏览器拉起到第一次 write_status）可能超过服务端
    # 的 prepare 宽限期，心跳能避免恢复逻辑把正在启动的会话误判成残留会话。
    _write_heartbeat(session_dir, "startup")
    # 5.5.8：按账号隔离 Profile，禁止与其他账号共享持久化目录
    profile_dir = Path(payload.get("profile_dir") or settings.browser_profile_dir)
    profile_dir.mkdir(parents=True, exist_ok=True)
    task_id = str(payload.get("task_id") or session_id)
    account_id = str(payload.get("account_id") or "")

    title = payload.get("title", "")
    body = payload.get("body", "")
    publish_mode = str(payload.get("publish_mode") or "text_image")
    images = [str(item) for item in (payload.get("images") or [])]
    tags = [str(item) for item in (payload.get("tags") or []) if str(item).strip()]
    mode = str(payload.get("mode") or "live")
    publish_form = str(payload.get("publish_form") or "image_text")
    allow_unbound = bool(payload.get("allow_unbound"))
    account_key = str(payload.get("account_key") or "")
    # 服务进程退出后 worker 必须自行收尾，否则 Chromium 与账号 Profile 会一直被占用
    parent_pid = int(payload.get("parent_pid") or 0)
    parent_token = str(payload.get("parent_token") or "")
    # 将标题和正文合并为一段完整文字用于"文字配图"
    full_text = f"{title}\n\n{body}" if title else body

    def act(stage: str, action: str, **kwargs: Any) -> None:
        # 每个动作前检查服务进程：进程消失就立即终止，避免孤儿浏览器长期占用 Profile
        if parent_pid and not _parent_alive(parent_pid, parent_token):
            write_status(
                session_dir,
                "cancelled",
                "服务进程已退出，任务已终止",
                kwargs.get("target", ""),
            )
            raise ParentGone("服务进程已退出")
        log_action(session_dir, task_id, stage, action, **kwargs)

    def stop_for(signal: str, page, stage: str) -> dict[str, Any]:
        """熔断：只写状态并转人工，绝不继续执行后续动作。"""
        decision = circuit_decision([signal])
        try:
            url = page.url if page is not None else ""
        except Exception:  # broad-except: 边界层，page 已关闭时读 url 必抛错，url 仅作熔断诊断字段
            url = ""
        act(
            stage,
            "abort_on_anomaly",
            target=signal,
            ok=False,
            detail={"decision": decision, "url": url},
        )
        write_status(
            session_dir,
            decision["status"],
            "；".join(decision["labels"]) + "，已停止后续动作并转人工核对",
            url,
            error_stage=stage,
        )
        return decision

    # 资源所有权见文件头注释：全部在本函数内创建，也由本函数的 finally 关闭
    playwright = None
    context = None
    browser = None
    page = None
    stage = "open"
    cleanup_failures: list[dict[str, Any]] = []
    try:
        write_status(session_dir, "opening_creator", "正在打开发布站点")
        act(
            "open",
            "start",
            target=account_id or "default",
            detail={"profile": profile_dir.name},
        )
        playwright = sync_playwright().start()

        launch_args: dict[str, Any] = {
            "user_data_dir": str(profile_dir),
            "headless": settings.playwright_headless,
            "viewport": {"width": 1440, "height": 960},
            "slow_mo": 80,
        }
        if settings.playwright_channel and settings.playwright_channel != "chromium":
            launch_args["channel"] = settings.playwright_channel
        if settings.playwright_executable:
            launch_args["executable_path"] = settings.playwright_executable

        launch_attempts: list[dict[str, Any]] = []

        def _on_launch_attempt(record: dict[str, Any]) -> None:
            ok = bool(record.get("ok"))
            act(
                "open",
                "launch_browser_attempt",
                ok=ok,
                detail={
                    "attempt": record.get("attempt"),
                    "error": str(record.get("error") or "")[:LAUNCH_ATTEMPT_ERROR_CHARS],
                    "seconds": record.get("seconds"),
                    "classification": record.get("classification", "other"),
                },
            )
            launch_attempts.append(record)
            if not ok:
                # 第二次尝试前只做安全记录；不修改 profile 目录、不 kill 用户进程
                _cleanup_stale_browser(profile_dir)

        try:
            context, _launch_records = launch_with_retry(
                lambda: playwright.chromium.launch_persistent_context(**launch_args),
                on_attempt=_on_launch_attempt,
                profile_dir=profile_dir,
            )
        except Exception as exc:
            common._log_suppressed_error('launch_browser_failed', exc)
            # 失败发生在任何发布动作之前：落完整诊断（含 Browser logs）并写可行动
            # 失败态；绝不伪装成 result_unknown，也绝不自动重试整单发布。
            _mark_launch_failed(session_dir, exc, launch_attempts)
            act(
                "open",
                "launch_browser_failed",
                ok=False,
                detail={
                    "attempts": len(launch_attempts),
                    "error": redact(str(exc))[:LAUNCH_ATTEMPT_ERROR_CHARS],
                    "classification": classify_launch_error(exc),
                },
            )
            return
        # 持久化上下文背后的浏览器对象归本进程所有，关闭顺序排在 context 之后
        browser = context.browser
        act("open", "launch_browser", target=profile_dir.name)
        try:
            # 添加Cookie（沙盒演练时不注入真实 Cookie）。
            # 有账号级快照时优先用它，避免切换账号后仍复用全局旧登录态。
            if not settings.sandbox_publish:
                saved_cookies: list[dict[str, Any]] = []
                saved_key = account_key or account_id
                if saved_key:
                    try:
                        from app.services import publish_accounts

                        saved_cookies = publish_accounts.load_cookie_items(saved_key)
                    except Exception as exc:  # noqa: BLE001 - 快照读取失败降级为无快照
                        common._log_suppressed_error("load_saved_cookies", exc)
                        saved_cookies = []
                if saved_cookies:
                    # 已保存账号可能和当前 Profile 里的账号不同，必须先清再注入。
                    context.clear_cookies()
                    context.add_cookies(saved_cookies)
                    act(
                        "open",
                        "inject_account_cookies",
                        target=saved_key,
                        detail={"count": len(saved_cookies)},
                    )
                elif saved_key:
                    # 用户明确选择了已保存账号，不能静默回退到当前浏览器/全局 Cookie。
                    write_status(
                        session_dir,
                        "failed",
                        "已保存账号的登录状态不存在或为空，请重新选择账号",
                        error_stage="inject_account_cookies",
                    )
                    context.close()
                    return
                else:
                    # 不再回退全局 Cookie：全局登录态可能属于另一个账号，
                    # 静默使用会把 A 的内容发到 B 账号（基线审计 P0-8）。
                    if allow_unbound:
                        # 首次发布（unbound/dry_run）没有已保存快照：快照只在发布成功
                        # 读取身份后才写入，此处 fail-closed 会形成死锁（无快照→不启动
                        # 浏览器→永远读不到身份）。allow_unbound 下沿用已登录的持久化
                        # Profile，不注入账号级或全局 Cookie。
                        act(
                            "open",
                            "inject_account_cookies_skipped_unbound",
                            detail={"profile": profile_dir.name},
                        )
                        LOGGER.warning(
                            "未绑定账号且无已保存登录态，allow_unbound 允许继续："
                            "沿用已登录的浏览器 Profile（%s，默认 data/browser-profile），"
                            "不注入全局 Cookie",
                            profile_dir,
                        )
                    else:
                        act("open", "inject_account_cookies_missing", ok=False)
                        write_status(
                            session_dir,
                            "failed",
                            "未找到与本次发布绑定的账号登录态：请先在发布中心绑定账号并保存 Cookie",
                            error_stage="inject_account_cookies",
                        )
                        context.close()
                        return
            page = context.pages[0] if context.pages else context.new_page()

            # 步骤0：打开入口；真实模式直达创作者发布页，沙盒使用本地模拟站点
            started = time.time()
            entry_url = settings.publish_base_url if settings.sandbox_publish else CREATOR_PUBLISH_URL
            page.goto(
                entry_url,
                wait_until="domcontentloaded",
                timeout=60000,
            )
            act("open", "goto", target=entry_url, elapsed_ms=int((time.time() - started) * 1000))
            _pause(page, 2500)

            # 关键步骤：登录检查（不可随机跳过）
            stage = "check_login"
            signal = detect_anomaly(page)
            if signal:
                stop_for(signal, page, stage)
                time.sleep(0.2 if settings.sandbox_publish else 120)
                return
            act(stage, "check_login", target=page.url, detail={"ok": True})

            # 真实创作者中心与沙盒模拟页的结构完全不同：
            # 沙盒继续走旧流程（测试依赖动作序列），真实站点走新版发布页。
            if not settings.sandbox_publish:
                _run_creator_flow(
                    page,
                    session_dir,
                    title=title,
                    body=body,
                    images=images,
                    tags=tags,
                    mode=mode,
                    publish_form=publish_form,
                    allow_unbound=allow_unbound,
                    account_id=account_id or account_key,
                    act=act,
                    stop_for=stop_for,
                )
                return

            write_status(session_dir, "filling", "正在进入发布流程", page.url)

            # 步骤1：点击"发布"按钮
            stage = "click_publish"
            if not click_publish_button(page):
                save_debug_snapshot(page, session_dir)
                act(stage, "click_publish", ok=False)
                stop_for("structure_changed", page, stage)
                return
            act(stage, "click_publish", target="发布")

            write_status(session_dir, "filling", "已点击\"发布\"，正在选择图文类型", page.url)

            # 步骤2：点击"上传图文"
            stage = "click_upload_image_text"
            if not click_upload_image_text(page):
                save_debug_snapshot(page, session_dir)
                act(stage, "click_upload_image_text", ok=False)
                stop_for("structure_changed", page, stage)
                return
            act(stage, "click_upload_image_text", target="上传图文")

            write_status(session_dir, "filling", "已选择\"上传图文\"，正在点击\"文字配图\"", page.url)

            retry_count = 0
            if publish_mode == "image_text":
                # 上传自有图片素材：找不到上传入口或上传失败就转人工，绝不静默降级成纯文字
                write_status(session_dir, "filling", "已选择\"上传图文\"，正在上传自有图片", page.url)
                stage = "upload_images"
                uploaded, count = upload_images(page, images)
                act(stage, "upload_images", target=f"{count} 张", ok=uploaded)
                if not uploaded:
                    save_debug_snapshot(page, session_dir)
                    stop_for("structure_changed", page, stage)
                    return
                signal = detect_anomaly(page)
                if signal:
                    stop_for(signal, page, stage)
                    return

                if title:
                    stage = "fill_title"
                    if not fill_title(page, title):
                        save_debug_snapshot(page, session_dir)
                        act(stage, "fill_title", ok=False)
                        stop_for("structure_changed", page, stage)
                        return
                    act(stage, "fill_title", detail={"chars": len(title)})

                stage = "type_text_content"
                if not type_text_content(page, body):
                    save_debug_snapshot(page, session_dir)
                    act(stage, "type_text_content", ok=False)
                    stop_for("structure_changed", page, stage)
                    return
                act(stage, "type_text_content", detail={"chars": len(body)})
                ready_message = f"已上传 {count} 张图片并填写文案，请在即创中核对并确认发布"
            else:
                write_status(session_dir, "filling", "已选择\"上传图文\"，正在点击\"文字配图\"", page.url)

                # 步骤3：点击"文字配图"
                stage = "click_text_with_image"
                if not click_text_with_image(page):
                    save_debug_snapshot(page, session_dir)
                    act(stage, "click_text_with_image", ok=False)
                    stop_for("structure_changed", page, stage)
                    return
                act(stage, "click_text_with_image", target="文字配图")
                signal = detect_anomaly(page)
                if signal:
                    stop_for(signal, page, stage)
                    return

                write_status(session_dir, "filling", "已选择\"文字配图\"，正在输入文字内容", page.url)

                # 步骤4：输入文字内容
                stage = "type_text_content"
                if not type_text_content(page, full_text):
                    save_debug_snapshot(page, session_dir)
                    act(stage, "type_text_content", ok=False)
                    stop_for("structure_changed", page, stage)
                    return
                act(stage, "type_text_content", detail={"chars": len(full_text)})

                write_status(session_dir, "filling", "文字已输入，正在点击\"生成图片\"", page.url)

                # 步骤5：点击"生成图片"
                stage = "click_generate_image"
                if not click_generate_image(page):
                    save_debug_snapshot(page, session_dir)
                    act(stage, "click_generate_image", ok=False)
                    stop_for("structure_changed", page, stage)
                    return
                act(stage, "click_generate_image", target="生成图片")

                # 等待图片生成完成
                _pause(page, 5000)

                # 步骤6：如果文字超出，点击"再写一张"继续
                max_retries = 5  # 最多5次"再写一张"
                while retry_count < max_retries:
                    if click_write_another(page):
                        retry_count += 1
                        act(stage, "click_write_another", target=f"第{retry_count}次")
                        write_status(
                            session_dir,
                            "filling",
                            f"文字超出，已点击\"再写一张\"（第{retry_count}次）",
                            page.url,
                        )
                        _pause(page, 3000)
                    else:
                        break
                ready_message = "内容已自动填写并生成图片，请在即创中核对并确认发布"

            signal = detect_anomaly(page)
            if signal:
                stop_for(signal, page, stage)
                return

            write_status(session_dir, "ready_for_confirmation", ready_message, page.url)
            stage = "ready_for_confirmation"
            act(
                stage,
                "ready_for_confirmation",
                detail={"write_another_times": retry_count, "publish_mode": publish_mode},
            )

            # 等待用户确认发布
            deadline = time.time() + 1800
            while time.time() < deadline:
                # 心跳节流刷新：服务端恢复逻辑据此区分「等待很慢」与「worker 已死」
                _refresh_heartbeat(session_dir, stage)
                # 5.2.D：页面存活巡检，崩溃时立即停止而不是空转等待
                try:
                    closed = page.is_closed()
                except Exception:  # broad-except: 边界层，浏览器/上下文关闭属清理边界，失败继续关下一个对象
                    closed = True
                if closed:
                    stop_for("browser_crashed", page, stage)
                    return
                if parent_pid and not _parent_alive(parent_pid, parent_token):
                    act(stage, "cancel", target="服务进程已退出")
                    write_status(
                        session_dir,
                        "cancelled",
                        "服务进程已退出，等待确认的会话自动取消",
                        page.url,
                    )
                    return
                command_path = session_dir / "command.json"
                if command_path.exists():
                    command = json.loads(command_path.read_text(encoding="utf-8"))
                    if command.get("action") == "cancel":
                        act(stage, "cancel", target="人工取消")
                        write_status(
                            session_dir, "cancelled", "发布会话已取消", page.url
                        )
                        return
                    if command.get("action") == "publish":
                        # 关键步骤：发布前再次确认页面状态与登录态
                        stage = "publish_confirm"
                        signal = detect_anomaly(page)
                        if signal:
                            stop_for(signal, page, stage)
                            return
                        act(stage, "publish_confirm", target="人工确认口令")
                        write_status(
                            session_dir, "publishing", "正在点击\"发布笔记\"", page.url
                        )
                        # 步骤7：点击"发布笔记"
                        stage = "click_publish_note"
                        clicked_at = time.time()
                        if click_publish_note(page):
                            act(
                                stage,
                                "click_publish_note",
                                target="发布笔记",
                                elapsed_ms=int((time.time() - clicked_at) * 1000),
                            )
                            _pause(page, 3000)
                            # 关键步骤：结果核对（不可随机跳过）；有界轮询，
                            # 超时才判 result_unknown，避免慢渲染把成功误报成未知。
                            stage = "result_check"
                            success = wait_publish_result(page)
                            if success:
                                act(stage, "result_check", target="发布成功")
                                write_status(
                                    session_dir,
                                    "published",
                                    "沙盒模拟站点发布成功（未连接小红书）"
                                    if settings.sandbox_publish
                                    else "小红书笔记发布成功",
                                    page.url,
                                )
                            else:
                                signal = detect_anomaly(page)
                                if signal:
                                    stop_for(signal, page, stage)
                                    return
                                act(
                                    stage,
                                    "result_check",
                                    target="结果不明确",
                                    ok=False,
                                    detail={"handled": "转人工核对"},
                                )
                                write_status(
                                    session_dir,
                                    "result_unknown",
                                    "已提交发布，但未识别到明确结果；系统不会自动重试",
                                    page.url,
                                    error_stage=stage,
                                )
                        else:
                            save_debug_snapshot(page, session_dir)
                            act(stage, "click_publish_note", ok=False)
                            stop_for("publish_state_unknown", page, stage)
                        time.sleep(0.3 if settings.sandbox_publish else 8)
                        return
                time.sleep(1)

            act(stage, "wait_timeout", target="等待确认超时")
            write_status(
                session_dir,
                "cancelled",
                "等待确认超时，发布会话已关闭",
                page.url,
            )

        except ParentGone as exc:
            # 状态已由 act() 写成 cancelled，这里只负责关闭资源，不再覆盖结果
            LOGGER.info(
                "服务进程退出，按 cancelled 收尾 session=%s stage=%s: %s",
                session_dir.name,
                stage,
                type(exc).__name__,
            )
        except Exception as exc:
            message = redact(str(exc))
            if page is not None:
                save_debug_snapshot(page, session_dir)
            try:
                act(stage, "exception", ok=False, detail={"error": message})
            except ParentGone as exc2:
                LOGGER.info(
                    "写异常动作时服务进程退出 session=%s stage=%s: %s",
                    session_dir.name,
                    stage,
                    type(exc2).__name__,
                )
            else:
                write_status(session_dir, "failed", message, error_stage=stage)
    except ParentGone as exc:
        # 启动 Playwright 或浏览器期间服务进程已退出：状态由 act() 写成 cancelled
        LOGGER.info(
            "启动阶段服务进程退出 session=%s stage=%s: %s",
            session_dir.name,
            stage,
            type(exc).__name__,
        )
    except Exception as exc:
        message = redact(str(exc))
        if page is not None:
            save_debug_snapshot(page, session_dir)
        try:
            act(stage, "exception", ok=False, detail={"error": message})
        except ParentGone as exc2:
            LOGGER.info(
                "写异常动作时服务进程退出 session=%s stage=%s: %s",
                session_dir.name,
                stage,
                type(exc2).__name__,
            )
        else:
            write_status(session_dir, "failed", message, error_stage=stage)
    finally:
        # 成功/失败/取消/ParentGone/异常/超时六种路径统一从这里收尾：
        # 关闭顺序固定 page → context → browser → playwright，失败写 status/cleanup 日志。
        # 看门狗负责「关闭卡死」兜底：到点逐级强杀残留 Chromium/驱动，保证不会无限期挂住。
        watchdog = _CloseWatchdog(session_dir=session_dir, task_id=task_id, stage=stage)
        log_cleanup_action(
            session_dir,
            task_id,
            "cleanup_start",
            target=stage,
            detail={"timeout_risk": "关闭超时可用会话 id 在 worker-shutdown.jsonl 中定位"},
        )
        cleanup_failures: list[dict[str, Any]] = []
        try:
            cleanup_failures = close_browser_resources(
                page,
                context,
                browser,
                session_dir=session_dir,
                task_id=task_id,
                stage=stage,
                watchdog=watchdog,
            )
            cleanup_failures.extend(
                close_playwright_connection(
                    playwright,
                    session_dir=session_dir,
                    task_id=task_id,
                    stage=stage,
                    watchdog=watchdog,
                )
            )
        finally:
            watchdog.stop()
        record_cleanup(
            session_dir,
            task_id,
            cleanup_failures,
            stalled=watchdog.stalled,
            forced_reason=watchdog.forced_reason,
            forced_at=watchdog.forced_at,
        )
