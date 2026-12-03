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
    _response_outcome,
    _save_account_cookies,
    _wait_creator_identity,
    _watch_publish_api,
    publish_capture_entries,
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
from app.services.xhs_capability.contracts import (
    RESULT_CONFIRMED,
    RESULT_FAILED,
    RESULT_UNKNOWN,
    RESULT_UNRESOLVED,
)

def _record_publish_exchange(
    *, response: dict[str, Any], request: dict[str, Any], body: str, account_id: str
) -> None:
    """把发布接口的请求/响应旁路进能力账本（T2.2：发布 POST 也要可观测）。"""
    try:
        from app.services.xhs_capability import observer as capability_observer

        elapsed_ms = 0
        try:
            elapsed_ms = int(
                (float(response.get("at") or 0) - float(request.get("at") or 0)) * 1000
            )
        except (TypeError, ValueError):
            elapsed_ms = 0
        capability_observer.record_publish_exchange(
            url=str(response.get("url") or request.get("url") or ""),
            status_code=response.get("status"),
            body=body,
            elapsed_ms=elapsed_ms,
            account_id=account_id,
        )
    except Exception:  # noqa: BLE001 - 观测失败不能影响发布结果判定
        pass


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
    account_id: str = "",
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
                state = creator_publish_state(page)
                act(
                    stage,
                    "creator_publish_state",
                    target="single_click",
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
                        result_state=RESULT_FAILED,
                        resolution_source="submit_unavailable",
                        extra=account_extra,
                    )
                    return
                act(stage, "creator_click_publish", target="single_click")
                # 单次点击：旧实现「6 秒没看到请求就补点第二次」在响应慢时会造成
                # 重复投稿，这里只点一次、把等待时间拉长，未发出就如实报失败。
                request_deadline = time.time() + 10
                while time.time() < request_deadline and not monitor["requests"]:
                    # 必须用 Playwright 自己的等待来泵事件，time.sleep 下
                    # request/response 回调不会被派发（sync API 限制）。
                    try:
                        page.wait_for_timeout(200)
                    except Exception:  # noqa: BLE001 - 页面已关闭则停止等待
                        break
                clicked_shot = _creator_preview(page, session_dir, "creator-publish-clicked.png")
                if not monitor["requests"]:
                    save_debug_snapshot(page, session_dir)
                    write_status(
                        session_dir,
                        "failed",
                        "点击了发布按钮，但平台没有收到发布请求；已保留浏览器截图，请检查页面后重试",
                        page.url,
                        error_stage=stage,
                        screenshot_path=clicked_shot,
                        failure_code="publish_request_missing",
                        result_state=RESULT_FAILED,
                        resolution_source="no_request",
                        extra=account_extra,
                    )
                    return
                act(
                    stage,
                    "creator_publish_request",
                    target=monitor["requests"][0].get("url", ""),
                    detail={"attempts": 1},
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
                # 线上实测 30 秒内可能只收到请求、响应被窗口截断；拉长到 45 秒，
                # 仍不重试、不补点（重复投稿风险高于多等 15 秒）。
                response_deadline = time.time() + 45
                while time.time() < response_deadline:
                    captured = publish_capture_entries(page)
                    if captured:
                        response = dict(captured[-1])
                        break
                    if monitor["responses"]:
                        response = monitor["responses"][-1]
                        break
                    if page.is_closed():
                        break
                    try:
                        page.wait_for_timeout(300)
                    except Exception:  # noqa: BLE001 - 页面已关闭则停止等待
                        break
                if response and not str(response.get("body") or ""):
                    # 有响应但正文没拿到（捕获器安装晚于请求等）：再读一次页面内捕获。
                    captured = publish_capture_entries(page)
                    if captured:
                        response = dict(captured[-1])
                if response:
                    body = str(response.get("body") or "")
                    if not body:
                        # 有响应但正文不可读：不臆造成功、也不判失败，按未知处理。
                        _record_publish_exchange(
                            response=response,
                            request=monitor["requests"][0] if monitor["requests"] else {},
                            body="",
                            account_id=account_id,
                        )
                        save_debug_snapshot(page, session_dir)
                        write_status(
                            session_dir,
                            "result_unknown",
                            "平台已返回发布响应，但响应正文不可读，无法确认是否已发布；系统不会自动重试，请到创作者中心核对",
                            page.url,
                            error_stage="publish_response",
                            failure_code="publish_response_unreadable",
                            result_state=RESULT_UNKNOWN,
                            resolution_source="api_body_unreadable",
                            screenshot_path=_creator_preview(page, session_dir, "creator-unknown.png"),
                            extra=account_extra,
                        )
                        return
                    _record_publish_exchange(
                        response=response,
                        request=monitor["requests"][0] if monitor["requests"] else {},
                        body=body,
                        account_id=account_id,
                    )
                    state, note_id, platform_message = _response_outcome(body)
                    act(
                        stage,
                        "creator_publish_response",
                        target=str(response.get("status", "")),
                        ok=state == RESULT_CONFIRMED,
                        detail={
                            "message": platform_message[:300],
                            "note_id": note_id,
                            "result_state": state,
                        },
                    )
                    if state == RESULT_CONFIRMED:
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
                            result_state=RESULT_CONFIRMED,
                            resolution_source="api",
                            extra=account_extra,
                        )
                        return
                    if state == RESULT_UNKNOWN:
                        # 平台回了 success 却没有 note_id：可能是降级/风控/接口变化，
                        # 不能写「已发布」，也不能自动重试（重试可能重复投稿）。
                        save_debug_snapshot(page, session_dir)
                        write_status(
                            session_dir,
                            "result_unknown",
                            "平台返回成功但未提供笔记 ID，无法确认是否已发布；系统不会自动重试，请到创作者中心核对",
                            page.url,
                            error_stage="publish_response",
                            failure_code="publish_success_without_note_id",
                            result_state=RESULT_UNKNOWN,
                            resolution_source="api_success_without_note_id",
                            screenshot_path=_creator_preview(page, session_dir, "creator-unknown.png"),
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
                        result_state=RESULT_FAILED,
                        resolution_source="api_rejected",
                        screenshot_path=_creator_preview(page, session_dir, "creator-rejected.png"),
                        extra=account_extra,
                    )
                    return
                # 请求已发出但没有可读响应：只认 note_id 或明确成功文案，其余一律 unknown。
                try:
                    from app.services.xhs_capability import observer as capability_observer

                    capability_observer.record_publish_exchange(
                        url=str(
                            (monitor["requests"][0] or {}).get("url", "") if monitor["requests"] else ""
                        ),
                        status_code=None,
                        body="no_response_within_timeout",
                        elapsed_ms=0,
                        account_id=account_id,
                    )
                except Exception:  # noqa: BLE001 - 观测失败不影响兜底判定
                    pass
                truth = creator_result(page, original_url)
                final_shot = _creator_preview(page, session_dir, "creator-result.png")
                if truth.state == RESULT_CONFIRMED:
                    write_status(
                        session_dir,
                        "published",
                        "小红书笔记发布成功",
                        truth.platform_url or (page.url or ""),
                        screenshot_path=final_shot,
                        result_state=RESULT_CONFIRMED,
                        resolution_source=truth.source,
                        extra=account_extra,
                    )
                else:
                    write_status(
                        session_dir,
                        "result_unknown",
                        "发布请求已发出，但 45 秒内没有收到平台响应，也未确认到 note_id；系统不会自动重试，请到创作者中心核对",
                        page.url,
                        error_stage="result_check",
                        screenshot_path=final_shot,
                        failure_code="publish_result_unknown",
                        result_state=RESULT_UNRESOLVED,
                        resolution_source=truth.source,
                        extra=account_extra,
                    )
                return
        time.sleep(1)
    write_status(session_dir, "cancelled", "等待确认超时，发布会话已关闭", page.url)
