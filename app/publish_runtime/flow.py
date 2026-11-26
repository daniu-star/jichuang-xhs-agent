"""创作者发布主流程编排（_run_creator_flow）。"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from .common import _pause, _refresh_heartbeat, detect_anomaly, write_status
from .creator import (
    CREATOR_PUBLISH_URL,
    _creator_preview,
    _parse_publish_response,
    _save_account_cookies,
    _wait_creator_identity,
    _watch_publish_api,
    creator_choose_image_tab,
    creator_click_publish,
    creator_fill_body,
    creator_fill_title,
    creator_identity,
    creator_publish_state,
    creator_result,
    creator_upload_images,
)
from .dom import save_debug_snapshot

def _run_creator_flow(
    page,
    session_dir: Path,
    *,
    title: str,
    body: str,
    images: list[str],
    tags: list[str],
    mode: str,
    publish_form: str,
    allow_unbound: bool = False,
    depth: int = 0,
    act,
    stop_for,
) -> None:
    """真实创作者中心页：上传自有图 → 填标题/正文/标签 → 演练截图或等待人工确认。"""
    stage = "creator_open"
    started = time.time()
    if "creator.xiaohongshu.com/publish/publish" not in (page.url or ""):
        page.goto(CREATOR_PUBLISH_URL, wait_until="domcontentloaded", timeout=60000)
    act(stage, "creator_goto", target="creator.xiaohongshu.com", elapsed_ms=int((time.time() - started) * 1000))
    _pause(page, 2500)
    signal = detect_anomaly(page)
    if signal:
        stop_for(signal, page, stage)
        return

    creator_name, creator_avatar = creator_identity(page)
    if not creator_name and allow_unbound:
        # 本机没有登录态时，给用户时间在已经拉起的浏览器里完成登录。
        act("creator_identity", "waiting_login", target=page.url)
        write_status(
            session_dir,
            "waiting_login",
            "请在已打开的浏览器里登录小红书，登录完成后会自动继续",
            page.url,
        )
        creator_name, creator_avatar = _wait_creator_identity(page)
    if not creator_name:
        save_debug_snapshot(page, session_dir)
        write_status(
            session_dir,
            "failed",
            "没有读取到当前登录账号，无法确认发布到哪个账号；请在浏览器里重新登录后重试",
            page.url,
            error_stage="creator_identity",
            failure_code="account_unreadable",
        )
        return
    _save_account_cookies(page, session_dir, creator_name, creator_avatar)
    account_extra = {
        "creator_name": creator_name,
        "creator_avatar": creator_avatar,
        "publish_form": publish_form,
    }
    write_status(
        session_dir,
        "filling",
        f"已读取账号「{creator_name}」，正在切换上传图文并上传图片",
        page.url,
        extra=account_extra,
    )
    stage = "creator_choose_tab"
    switched = creator_choose_image_tab(page)
    act(stage, "creator_choose_image_tab", target="上传图文", ok=switched)
    stage = "creator_upload_images"
    uploaded, count = creator_upload_images(page, images)
    act(stage, "creator_upload_images", target=f"{count} 张", ok=uploaded)
    if not uploaded:
        save_debug_snapshot(page, session_dir)
        stop_for("structure_changed", page, stage)
        return

    if publish_form == "image_only":
        # 纯图笔记不要求标题/正文；只保留图片，避免把空字段写进编辑器。
        act("creator_fill_title", "skip_image_only")
        act("creator_fill_body", "skip_image_only")
        body_with_tags = ""
    else:
        stage = "creator_fill_title"
        if not creator_fill_title(page, title):
            save_debug_snapshot(page, session_dir)
            act(stage, "creator_fill_title", ok=False)
            stop_for("structure_changed", page, stage)
            return
        act(stage, "creator_fill_title", detail={"chars": len(title)})

        body_with_tags = body
        if tags:
            body_with_tags = f"{body}\n\n" + " ".join(f"#{tag}" for tag in tags[:10])
        stage = "creator_fill_body"
        if not creator_fill_body(page, body_with_tags):
            save_debug_snapshot(page, session_dir)
            act(stage, "creator_fill_body", ok=False)
            stop_for("structure_changed", page, stage)
            return
        act(stage, "creator_fill_body", detail={"chars": len(body_with_tags)})

    signal = detect_anomaly(page)
    if signal:
        stop_for(signal, page, stage)
        return

    screenshot = _creator_preview(page, session_dir)
    if mode == "dry_run":
        write_status(
            session_dir,
            "ready_for_confirmation",
            f"演练完成：当前账号「{creator_name}」，已按正式页面填表并截图，未提交发布。",
            page.url,
            screenshot_path=screenshot,
            extra=account_extra,
        )
        act("creator_ready", "dry_run_ready", detail={"screenshot": bool(screenshot)})
        return

    write_status(
        session_dir,
        "ready_for_confirmation",
        f"当前账号「{creator_name}」，已上传 {count} 张图片并填写标题与正文，请核对后确认发布",
        page.url,
        screenshot_path=screenshot,
        extra=account_extra,
    )
    act("creator_ready", "live_ready", detail={"screenshot": bool(screenshot)})

    # 等待即创确认；1800 秒与旧流程保持一致
    deadline = time.time() + 1800
    while time.time() < deadline:
        # 心跳节流刷新：服务端恢复逻辑据此区分「等待很慢」与「worker 已死」
        _refresh_heartbeat(session_dir, stage)
        try:
            closed = page.is_closed()
        except Exception:  # broad-except: 边界层，同上：关闭浏览器上下文属清理边界，失败不改变发布结论
            closed = True
        if closed:
            stop_for("browser_crashed", page, "creator_wait_confirm")
            return
        command_path = session_dir / "command.json"
        if command_path.exists():
            command = json.loads(command_path.read_text(encoding="utf-8"))
            if command.get("action") == "cancel":
                write_status(session_dir, "cancelled", "发布会话已取消", page.url)
                return
            if command.get("action") == "switch_account":
                if depth >= 5:
                    write_status(
                        session_dir,
                        "failed",
                        "账号切换次数过多，请关闭会话后重新发起",
                        page.url,
                        error_stage="switch_account",
                        failure_code="too_many_account_switches",
                    )
                    return
                _save_account_cookies(page, session_dir, creator_name, creator_avatar)
                act(
                    "creator_wait_confirm",
                    "switch_account",
                    target=creator_name,
                )
                try:
                    page.context.clear_cookies()
                except Exception as exc:  # noqa: BLE001 - 清不掉旧登录态绝不能继续切换
                    # 旧 Cookie 残留会让新账号沿用上一个账号的登录态，必须转失败态
                    raise RuntimeError(
                        f"清除旧账号登录态失败，已停止账号切换：{type(exc).__name__}"
                    ) from exc
                try:
                    command_path.unlink(missing_ok=True)
                except OSError as exc:
                    # 旧 publish 指令残留会被新会话误消费，必须转失败态
                    raise RuntimeError(
                        f"清理旧发布指令失败，已停止账号切换：{type(exc).__name__}"
                    ) from exc
                page.goto(
                    "https://creator.xiaohongshu.com/login",
                    wait_until="domcontentloaded",
                    timeout=60000,
                )
                write_status(
                    session_dir,
                    "waiting_login",
                    f"已保存「{creator_name}」的登录状态，请在浏览器登录新的小红书账号",
                    page.url,
                    extra={"creator_name": creator_name, "publish_form": publish_form},
                )
                new_name, new_avatar = _wait_creator_identity(page, previous=creator_name)
                if not new_name:
                    save_debug_snapshot(page, session_dir)
                    write_status(
                        session_dir,
                        "failed",
                        "等待登录新账号超时，请关闭会话后重新发起",
                        page.url,
                        error_stage="switch_account",
                        failure_code="login_timeout",
                    )
                    return
                write_status(
                    session_dir,
                    "filling",
                    f"已切换到账号「{new_name}」，正在重新填表",
                    page.url,
                    extra={"creator_name": new_name, "creator_avatar": new_avatar},
                )
                _run_creator_flow(
                    page,
                    session_dir,
                    title=title,
                    body=body,
                    images=images,
                    tags=tags,
                    mode=mode,
                    publish_form=publish_form,
                    allow_unbound=True,
                    depth=depth + 1,
                    act=act,
                    stop_for=stop_for,
                )
                return
            if command.get("action") == "publish":
                stage = "creator_publish_confirm"
                signal = detect_anomaly(page)
                if signal:
                    stop_for(signal, page, stage)
                    return
                original_url = page.url
                monitor = _watch_publish_api(page)
                clicked = False
                for attempt in range(2):
                    state = creator_publish_state(page)
                    act(
                        stage,
                        "creator_publish_state",
                        target=f"attempt={attempt + 1}",
                        ok=bool(state.get("found") and not state.get("disabled")),
                        detail=state,
                    )
                    if not creator_click_publish(page):
                        save_debug_snapshot(page, session_dir)
                        write_status(
                            session_dir,
                            "failed",
                            "没有找到可点击的发布按钮，或按钮仍处于禁用/加载状态；请检查页面后重试",
                            page.url,
                            error_stage=stage,
                            failure_code="submit_unavailable",
                            screenshot_path=_creator_preview(page, session_dir),
                            extra=account_extra,
                        )
                        return
                    act(stage, "creator_click_publish", target=f"attempt={attempt + 1}")
                    # 点击后最多等 6 秒确认平台真的收到请求；没有请求再补点一次。
                    request_deadline = time.time() + 6
                    while time.time() < request_deadline and not monitor["requests"]:
                        time.sleep(0.2)
                    if monitor["requests"]:
                        clicked = True
                        break
                    act(stage, "creator_click_no_request", target=f"attempt={attempt + 1}", ok=False)
                clicked_shot = _creator_preview(page, session_dir, "creator-publish-clicked.png")
                if not clicked:
                    save_debug_snapshot(page, session_dir)
                    write_status(
                        session_dir,
                        "failed",
                        "点击了发布按钮，但平台没有收到发布请求；已保留浏览器截图，请检查页面后重试",
                        page.url,
                        error_stage=stage,
                        screenshot_path=clicked_shot,
                        failure_code="publish_request_missing",
                        extra=account_extra,
                    )
                    return
                act(
                    stage,
                    "creator_publish_request",
                    target=monitor["requests"][0].get("url", ""),
                    detail={"attempts": 2 if len(monitor["requests"]) > 1 else 1},
                )
                write_status(
                    session_dir,
                    "publishing",
                    f"正在提交到账号「{creator_name}」",
                    page.url,
                    screenshot_path=clicked_shot,
                    extra=account_extra,
                )
                response = None
                response_deadline = time.time() + 30
                while time.time() < response_deadline:
                    if monitor["responses"]:
                        response = monitor["responses"][-1]
                        break
                    if page.is_closed():
                        break
                    time.sleep(0.3)
                if response:
                    body = str(response.get("body") or "")
                    ok, note_id, platform_message = _parse_publish_response(body)
                    act(
                        stage,
                        "creator_publish_response",
                        target=str(response.get("status", "")),
                        ok=ok,
                        detail={"message": platform_message[:300], "note_id": note_id},
                    )
                    if ok:
                        platform_url = (
                            f"https://www.xiaohongshu.com/explore/{note_id}"
                            if note_id
                            else (page.url or "")
                        )
                        write_status(
                            session_dir,
                            "published",
                            "小红书笔记发布成功",
                            platform_url,
                            screenshot_path=_creator_preview(page, session_dir, "creator-published.png"),
                            extra=account_extra,
                        )
                        return
                    save_debug_snapshot(page, session_dir)
                    write_status(
                        session_dir,
                        "failed",
                        f"平台拒绝了发布：{platform_message or '未返回原因'}",
                        page.url,
                        error_stage="publish_response",
                        failure_code="publish_rejected",
                        screenshot_path=_creator_preview(page, session_dir, "creator-rejected.png"),
                        extra=account_extra,
                    )
                    return
                # 请求已发出但没有可读响应：保留兜底校验，但明确区分 result_unknown。
                ok, platform_url = creator_result(page, original_url)
                final_shot = _creator_preview(page, session_dir, "creator-result.png")
                if ok:
                    write_status(
                        session_dir,
                        "published",
                        "小红书笔记发布成功",
                        platform_url,
                        screenshot_path=final_shot,
                        extra=account_extra,
                    )
                else:
                    write_status(
                        session_dir,
                        "result_unknown",
                        "发布请求已发出，但30秒内没有收到平台响应，也未识别到成功页面；系统不会自动重试",
                        page.url,
                        error_stage="result_check",
                        screenshot_path=final_shot,
                        failure_code="publish_result_unknown",
                        extra=account_extra,
                    )
                return
        time.sleep(1)
    write_status(session_dir, "cancelled", "等待确认超时，发布会话已关闭", page.url)
