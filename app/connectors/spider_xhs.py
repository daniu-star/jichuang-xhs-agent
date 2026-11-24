from __future__ import annotations

import importlib.util
import logging
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Any
from urllib.request import getproxies

from app.config import settings
from app.services.account_identity import (
    IdentityError,
    looks_like_url,
    parse_platform_user_id,
)
from app.services.collection import (
    FAILURE_CLASSES,
    FATAL_FAILURE_CLASSES,
    classify_failure,
)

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


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _safe_error_text(value: Any, limit: int = 300) -> str:
    """错误/证据文本脱敏：去掉可能出现在 URL 或请求头里的会话材料。"""
    text = str(value or "")
    text = _SENSITIVE_PAIR.sub(lambda match: f"{match.group(1)}=***", text)
    text = _COOKIE_HEADER.sub(r"\1***", text)
    return text[:limit]


class ConnectorError(RuntimeError):
    """只读连接器失败。

    `category` 与 `app.services.collection.FAILURE_CLASSES` 的六类对齐；
    登录失效、验证码、结构变化会带 `stopped_reason`，调用方必须立即停止，
    不允许对同一账号继续发起请求。
    """

    def __init__(
        self,
        message: str,
        *,
        category: str = "unknown",
        stage: str = "",
        stopped_reason: str = "",
        detail: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.category = category if category in FAILURE_CLASSES else "unknown"
        self.stage = stage
        self.detail = dict(detail or {})
        self.retryable = self.category == "network"
        self.stopped_reason = stopped_reason or (
            f"{self.category}: {message}"
            if self.category in FATAL_FAILURE_CLASSES
            else ""
        )


def _pick(obj: dict[str, Any], *keys: str, default: Any = "") -> Any:
    for key in keys:
        if key in obj and obj[key] is not None:
            return obj[key]
    return default


def _legacy_profile_slug(url: str) -> str:
    """兼容旧调用：历史版本把用户主页链接直接传给采集方法。

    只从 `/user/profile/<slug>` 形态里取出 slug；其它链接一律返回空串。
    该结果只用于本次请求，不写库、不参与身份判定，身份字段仍以
    `app.services.account_identity` 的解析结果为准。
    """
    match = re.search(r"/user/profile/([^/?#\s]+)", str(url or ""))
    return match.group(1) if match else ""


def _note_media_refs(card: dict[str, Any]) -> list[str]:
    refs: list[str] = []
    for image in card.get("image_list") or []:
        url = _pick(image, "url_default", "url", "url_pre") if isinstance(image, dict) else ""
        if url:
            refs.append(str(url))
    video = card.get("video") or {}
    if isinstance(video, dict):
        consumer = (video.get("consumer") or {}).get("origin_video_key")
        if consumer:
            refs.append(str(consumer))
    return refs


def _note_music(card: dict[str, Any]) -> dict[str, Any] | None:
    """只有平台返回时才记录音乐线索，不做任何推断。"""
    video = card.get("video") or {}
    if not isinstance(video, dict):
        return None
    capsule = video.get("capa") or {}
    if isinstance(capsule, dict) and (capsule.get("name") or capsule.get("id")):
        return {
            "music_id": str(capsule.get("id")) if capsule.get("id") else None,
            "music_name": str(capsule.get("name")) if capsule.get("name") else None,
            "source": "platform",
        }
    return None


class SpiderXhsAdapter:
    """Spider_XHS 的窄适配层；主业务不依赖其内部签名实现。

    只读边界：这里只做搜索、读公开笔记、读公开账号资料；
    不 import 任何发布模块，也不提供发布入口。
    """

    def __init__(self) -> None:
        self._client = None
        self._lock = threading.Lock()
        self._last_outcome: dict[str, Any] = {}

    # --- 环境探测 ---------------------------------------------------------

    @staticmethod
    def _effective_proxy() -> tuple[str, str]:
        if settings.xhs_proxy:
            return settings.xhs_proxy, "manual"
        system = getproxies()
        proxy = str(system.get("https") or system.get("http") or "").strip()
        return proxy, "system" if proxy else "direct"

    @classmethod
    def _proxies(cls) -> dict[str, str] | None:
        proxy, _ = cls._effective_proxy()
        return {"http": proxy, "https": proxy} if proxy else None

    @staticmethod
    def _dependency_state() -> dict[str, Any]:
        """依赖与上游仓库是否就绪；只做本地检查，不联网。"""
        missing = [
            package
            for package in SPIDER_DEPENDENCIES
            if importlib.util.find_spec(package) is None
        ]
        spider_exists = bool(settings.spider_dir.exists())
        return {
            "ok": spider_exists and not missing,
            "missing": missing,
            "spider_dir": str(settings.spider_dir),
            "spider_dir_exists": spider_exists,
        }

    @classmethod
    def _cookie_state(cls) -> dict[str, Any]:
        """Cookie 是否配置及结构线索；绝不返回 Cookie 值本身。"""
        raw = settings.xhs_cookies or ""
        names = sorted(
            {
                part.split("=", 1)[0].strip()
                for part in raw.split(";")
                if "=" in part
            }
        )
        source = ""
        if raw:
            source = (
                "XHS_COOKIES"
                if os.getenv("XHS_COOKIES", "").strip()
                else "XHS_COOKIE_FILE"
            )
        cookie_file = str(settings.xhs_cookie_file or "")
        return {
            "configured": bool(raw),
            "names": names,
            "length": len(raw),
            "source": source or "未配置",
            "cookie_file": cookie_file,
            "cookie_file_exists": bool(cookie_file and os.path.isfile(cookie_file)),
        }

    def _probe_network(self, timeout: float = NETWORK_PROBE_TIMEOUT) -> dict[str, Any]:
        """一次轻量 HTTPS HEAD，只判断链路是否到达小红书，不读取任何账号数据。"""
        proxy, proxy_mode = self._effective_proxy()
        proxy_map = {"http": proxy, "https": proxy} if proxy else {}
        opener = urllib.request.build_opener(urllib.request.ProxyHandler(proxy_map))
        request = urllib.request.Request(
            NETWORK_PROBE_URL,
            method="HEAD",
            headers={"User-Agent": "Mozilla/5.0 (jichuang-readonly-probe)"},
        )
        try:
            with opener.open(request, timeout=timeout) as response:
                return {
                    "ok": True,
                    "status": int(getattr(response, "status", 0) or 0),
                    "proxy_mode": proxy_mode,
                }
        except urllib.error.HTTPError as exc:
            # 4xx/5xx 说明网络已到达小红书，只是请求被拒绝，链路本身可达
            return {
                "ok": True,
                "status": int(exc.code),
                "proxy_mode": proxy_mode,
            }
        except Exception as exc:  # noqa: BLE001 - 探测失败必须如实返回
            return {
                "ok": False,
                "error": _safe_error_text(f"{type(exc).__name__}: {exc}", 200),
                "proxy_mode": proxy_mode,
            }

    def _probe_cookie_online(self) -> dict[str, Any]:
        """用一次 user/me 校验 Cookie 是否仍然登录；bootstrap 内部即调用该接口。"""
        try:
            # 已缓存的客户端不会再 bootstrap；必须显式再请求一次，
            # 否则会把上一次成功的登录态误当成「本次在线校验通过」。
            had_client = self._client is not None
            client = self._get_client()
            if had_client:
                success, message, _payload = client.get_user_me(
                    proxies=self._proxies()
                )
                if not success:
                    raise self._error_from_response(message, stage="authenticate")
        except Exception as exc:  # noqa: BLE001 - 探测失败必须如实返回
            error = self._as_connector_error(exc, stage="authenticate")
            return {
                "ok": False,
                "category": error.category,
                "error": _safe_error_text(str(error), 200),
                "upstream": _safe_error_text(str(exc), 300),
                "stopped_reason": error.stopped_reason,
            }
        return {
            "ok": True,
            "category": "ok",
            "client": type(client).__name__,
            "endpoint": "/api/sns/web/v2/user/me",
        }

    @staticmethod
    def _fact(
        ok: bool,
        *,
        method: str,
        checked_at: str,
        detail: dict[str, Any],
        reason: str,
        category: str = "",
    ) -> dict[str, Any]:
        fact = {
            "ok": bool(ok),
            "evidence": {
                "method": method,
                "checked_at": checked_at,
                "detail": detail,
            },
            "reason": reason,
        }
        if category:
            fact["category"] = category
        return fact

    def capability_snapshot(self, *, probe_online: bool = False) -> dict[str, Any]:
        """五个独立能力事实，禁止用一个 ready 掩盖差异。

        - `deps_installed`：本地依赖与 vendor/Spider_XHS 是否齐全；
        - `cookie_configured`：是否配置了 Cookie（只记录来源与字段名）；
        - `cookie_usable`：Cookie 是否真的还能登录；只有 `probe_online=True`
          才会发一次 user/me，否则明确标记「未验证」；
        - `network_reachable`：到小红书的网络链路是否可达；
        - `real_collection_available`：四项前置条件是否同时满足。
          它只证明「可以发起真实采集」，不证明「已经采集成功」。

        `probe_online=False` 时不做任何网络请求，适合频繁调用的状态接口。
        """
        checked_at = _utc_now_iso()
        deps = self._dependency_state()
        cookie = self._cookie_state()

        if deps["ok"]:
            deps_reason = "上游依赖齐全，vendor/Spider_XHS 目录存在"
        elif deps["missing"] and not deps["spider_dir_exists"]:
            deps_reason = (
                f"缺少依赖：{', '.join(deps['missing'])}；"
                "且 vendor/Spider_XHS 目录不存在"
            )
        elif deps["missing"]:
            deps_reason = f"缺少依赖：{', '.join(deps['missing'])}"
        else:
            deps_reason = "vendor/Spider_XHS 目录不存在"
        deps_fact = self._fact(
            deps["ok"],
            method="importlib.util.find_spec + Path.exists（本地检查，未联网）",
            checked_at=checked_at,
            detail={
                "required": list(SPIDER_DEPENDENCIES),
                "missing": deps["missing"],
                "spider_dir": deps["spider_dir"],
                "spider_dir_exists": deps["spider_dir_exists"],
            },
            reason=deps_reason,
            category="ok" if deps["ok"] else "dependency_missing",
        )

        if cookie["configured"]:
            cookie_reason = (
                f"Cookie 已配置（来源 {cookie['source']}，"
                f"{len(cookie['names'])} 个字段）"
            )
        elif cookie["cookie_file"] and not cookie["cookie_file_exists"]:
            cookie_reason = (
                "未配置 Cookie：XHS_COOKIES 为空，"
                f"XHS_COOKIE_FILE 指向的 {cookie['cookie_file']} 不存在"
            )
        else:
            cookie_reason = "未配置 Cookie：XHS_COOKIES 为空"
        cookie_configured = self._fact(
            cookie["configured"],
            method="读取 XHS_COOKIES / XHS_COOKIE_FILE（只记录字段名与长度）",
            checked_at=checked_at,
            detail={
                "source": cookie["source"],
                "cookie_names": cookie["names"],
                "length": cookie["length"],
                "cookie_file": cookie["cookie_file"],
                "cookie_file_exists": cookie["cookie_file_exists"],
            },
            reason=cookie_reason,
            category="ok" if cookie["configured"] else "not_configured",
        )

        missing_names = [
            name for name in REQUIRED_COOKIE_NAMES if name not in cookie["names"]
        ]
        if not cookie["configured"]:
            cookie_usable = self._fact(
                False,
                method="Cookie 结构校验（未配置，未联网）",
                checked_at=checked_at,
                detail={"required": list(REQUIRED_COOKIE_NAMES), "missing": []},
                reason="Cookie 未配置，未发起任何请求",
                category="not_configured",
            )
        elif not deps["ok"]:
            cookie_usable = self._fact(
                False,
                method="Cookie 结构校验（依赖缺失，未联网）",
                checked_at=checked_at,
                detail={
                    "required": list(REQUIRED_COOKIE_NAMES),
                    "missing_dependencies": deps["missing"],
                },
                reason="依赖缺失，无法联网校验 Cookie 是否可用",
                category="dependency_missing",
            )
        elif missing_names:
            cookie_usable = self._fact(
                False,
                method="Cookie 结构校验（未联网）",
                checked_at=checked_at,
                detail={
                    "required": list(REQUIRED_COOKIE_NAMES),
                    "missing": missing_names,
                },
                reason=f"Cookie 结构不完整，缺少 {', '.join(missing_names)}",
                category="cookie_structure_incomplete",
            )
        elif not probe_online:
            cookie_usable = self._fact(
                False,
                method="Cookie 结构校验（未联网）",
                checked_at=checked_at,
                detail={"required": list(REQUIRED_COOKIE_NAMES), "structural_ok": True},
                reason=(
                    "Cookie 结构完整，但未执行在线校验；"
                    "是否仍然登录未验证（probe_online=False）"
                ),
                category="unverified",
            )
        else:
            probe = self._probe_cookie_online()
            ok = bool(probe.get("ok"))
            detail = {
                "structural_ok": True,
                "endpoint": "/api/sns/web/v2/user/me",
                "category": probe.get("category", ""),
            }
            if not ok:
                detail["error"] = probe.get("error", "")
                detail["upstream"] = probe.get("upstream", "")
            cookie_usable = self._fact(
                ok,
                method="XHS_Apis.bootstrap → GET /api/sns/web/v2/user/me（联网）",
                checked_at=checked_at,
                detail=detail,
                reason=(
                    "Cookie 在线校验通过（user/me 返回用户信息）"
                    if ok
                    else f"Cookie 在线校验失败：{probe.get('error') or probe.get('category') or '未知原因'}"
                ),
                category=str(probe.get("category") or ("ok" if ok else "unknown")),
            )

        if not probe_online:
            network = self._fact(
                False,
                method="HTTPS HEAD（未执行：probe_online=False）",
                checked_at=checked_at,
                detail={"url": NETWORK_PROBE_URL, "probe": "skipped"},
                reason="未执行联网探测，网络是否可达未验证",
                category="unverified",
            )
        else:
            probe = self._probe_network()
            ok = bool(probe.get("ok"))
            detail = {
                "url": NETWORK_PROBE_URL,
                "timeout_seconds": NETWORK_PROBE_TIMEOUT,
                "proxy_mode": probe.get("proxy_mode", ""),
            }
            if ok:
                detail["status"] = probe.get("status", 0)
            else:
                detail["error"] = probe.get("error", "")
            network = self._fact(
                ok,
                method="HTTPS HEAD https://www.xiaohongshu.com/（联网，超时 3s）",
                checked_at=checked_at,
                detail=detail,
                reason=(
                    f"网络可达（HTTP {probe.get('status', 0)}）"
                    if ok
                    else f"网络不可达：{probe.get('error') or '连接失败'}"
                ),
                category="ok" if ok else "network_unreachable",
            )

        failed_reasons: list[str] = []
        if not deps_fact["ok"]:
            failed_reasons.append(deps_fact["reason"])
        if not cookie_configured["ok"]:
            failed_reasons.append(cookie_configured["reason"])
        elif not cookie_usable["ok"]:
            failed_reasons.append(cookie_usable["reason"])
        if not network["ok"]:
            failed_reasons.append(network["reason"])
        real_ok = all(
            fact["ok"]
            for fact in (deps_fact, cookie_configured, cookie_usable, network)
        )
        real_collection = self._fact(
            real_ok,
            method=(
                "由 deps_installed / cookie_configured / cookie_usable / "
                "network_reachable 四项前置条件合成（不代表已采集成功）"
            ),
            checked_at=checked_at,
            detail={
                "deps_installed": deps_fact["ok"],
                "cookie_configured": cookie_configured["ok"],
                "cookie_usable": cookie_usable["ok"],
                "network_reachable": network["ok"],
            },
            reason=(
                "四项前置条件满足，可以发起真实只读采集；"
                "是否真正成功仍需一次真实请求验证"
                if real_ok
                else "前置条件未满足：" + "；".join(failed_reasons)
            ),
            category="ok" if real_ok else "blocked",
        )

        return {
            "version": CONNECTOR_VERSION,
            "checked_at": checked_at,
            "probe_online": bool(probe_online),
            "deps_installed": deps_fact,
            "cookie_configured": cookie_configured,
            "cookie_usable": cookie_usable,
            "network_reachable": network,
            "real_collection_available": real_collection,
            "summary": {
                "ready": real_ok,
                "verified_online": bool(probe_online),
                "blocking_reasons": failed_reasons,
                "read_only_operations": list(READ_ONLY_OPERATIONS),
            },
        }

    def status(self) -> dict[str, Any]:
        """兼容旧调用方的摘要状态；五项能力判定请用 `capability_snapshot()`。

        这里的 `ready` 只表示「依赖齐全且 Cookie 已配置」，不代表 Cookie 可用、
        网络可达或真实采集已验证，不能用它替代五项独立事实。
        """
        deps = self._dependency_state()
        proxy, proxy_mode = self._effective_proxy()
        return {
            "installed": deps["spider_dir_exists"],
            "configured": bool(settings.xhs_cookies),
            "ready": deps["ok"] and bool(settings.xhs_cookies),
            "missing_dependencies": deps["missing"],
            "publish_enabled": settings.enable_xhs_publish,
            "mode": "cookie" if settings.xhs_cookies else "未配置",
            "proxy_mode": proxy_mode,
            "proxy_configured": bool(proxy),
            "read_only": True,
            "operations": list(READ_ONLY_OPERATIONS),
            "version": CONNECTOR_VERSION,
            "safety": "单次最多 100 条、串行请求；不绕过验证码；遇到鉴权异常立即停止",
        }

    # --- 客户端与错误 -----------------------------------------------------

    def _reset_client(self) -> None:
        if self._client is not None:
            try:
                self._client.http.close()
            except Exception:  # noqa: BLE001 - 关闭失败只影响资源回收
                LOGGER.debug("关闭上游 HTTP 客户端失败", exc_info=True)
        self._client = None

    @classmethod
    def _friendly_error(cls, exc: Exception | str) -> str:
        raw = _safe_error_text(str(exc), 300)
        lower = raw.lower()
        proxy, proxy_mode = cls._effective_proxy()
        if any(token in lower for token in ("resolving timed out", "could not resolve", "resolve host")):
            if proxy:
                return f"小红书网络解析超时；已尝试{'系统' if proxy_mode == 'system' else '手动'}代理，请确认本地代理服务正在运行"
            return "无法解析小红书网络域名；请检查 DNS 或在 .env 中配置 XHS_PROXY"
        if any(token in lower for token in ("timeout", "timed out", "failed to perform", "connection")):
            return "连接小红书超时；请检查本地代理后重试，系统不会高频自动重试"
        # 上游可能返回中文提示，验证码优先级高于登录失效：验证码必须人工处理
        if "captcha" in lower or "验证码" in raw or "要求完成验证" in raw:
            return "小红书要求完成验证，采集已停止；请先在浏览器中手动处理"
        login_tokens = ("login", "cookie", "unauthorized", "30001", "300012", "登录", "未登录")
        if any(token in lower for token in login_tokens):
            return "小红书登录状态已失效，请更新 Cookie 后重试"
        return raw or "小红书采集失败"

    @classmethod
    def _as_connector_error(cls, exc: Exception, *, stage: str) -> ConnectorError:
        if isinstance(exc, ConnectorError):
            if not exc.stage:
                exc.stage = stage
            if not exc.stopped_reason and exc.category in FATAL_FAILURE_CLASSES:
                exc.stopped_reason = f"{exc.category}: {exc}"
            return exc
        if isinstance(exc, (KeyError, TypeError, IndexError, AttributeError)):
            category = "structure_changed"
        else:
            category = classify_failure(str(exc))
        return ConnectorError(
            cls._friendly_error(exc),
            category=category,
            stage=stage,
        )

    @classmethod
    def _error_from_response(cls, message: str, *, stage: str) -> ConnectorError:
        text = str(message or "").strip() or "小红书接口返回失败"
        return ConnectorError(
            cls._friendly_error(text),
            category=classify_failure(text),
            stage=stage,
        )

    @staticmethod
    def _structure_error(message: str, *, stage: str) -> ConnectorError:
        return ConnectorError(message, category="structure_changed", stage=stage)

    def _get_client(self):
        status = self.status()
        if not status["installed"]:
            raise ConnectorError(
                "Spider_XHS 尚未安装",
                category="unknown",
                stage="open",
                stopped_reason="Spider_XHS 尚未安装，未发起请求",
            )
        if not status["configured"]:
            raise ConnectorError(
                "请先在 .env 中配置 XHS_COOKIES",
                category="unknown",
                stage="open",
                stopped_reason="未配置 Cookie，未发起请求",
            )
        if status["missing_dependencies"]:
            raise ConnectorError(
                "Spider_XHS 依赖未安装："
                + ", ".join(status["missing_dependencies"])
                + "。请关闭当前服务，改用 start.bat 启动；"
                "若仍缺失，运行 scripts\\setup_windows.ps1 安装依赖。",
                category="unknown",
                stage="open",
                stopped_reason="上游依赖缺失，未发起请求",
            )
        if self._client is None:
            spider_path = str(settings.spider_dir)
            if spider_path not in sys.path:
                sys.path.insert(0, spider_path)
            from apis.xhs_pc_apis import XHS_Apis
            from xhs_utils.xhs_pc import XHSPcAuth

            proxies = self._proxies()
            auth = XHSPcAuth.from_cookie(settings.xhs_cookies, proxies=proxies)
            self._client = XHS_Apis(auth).bootstrap(proxies=proxies)
        return self._client

    # --- 只读操作：搜索 ---------------------------------------------------

    def _remember_outcome(self, notes: list[dict[str, Any]], *, operation: str) -> None:
        self._last_outcome = {
            "operation": operation,
            "category": "empty_result" if not notes else "ok",
            "count": len(notes),
            "empty": not notes,
            "checked_at": _utc_now_iso(),
        }

    def last_outcome(self) -> dict[str, Any]:
        """最近一次只读操作的结果分类；空结果单独记为 empty_result。"""
        return dict(self._last_outcome)

    def search(self, keyword: str, limit: int = 10, sort: int = 0) -> list[dict[str, Any]]:
        """关键词搜索；网络错误最多重试一次，其余类别立即停止。"""
        with self._lock:
            last_error: ConnectorError | None = None
            for attempt in range(2):
                try:
                    client = self._get_client()
                    success, message, notes = client.search_some_note(
                        keyword,
                        min(limit, 100),
                        sort_type_choice=sort,
                        proxies=self._proxies(),
                    )
                    if not success:
                        raise self._error_from_response(message, stage="fetch_list")
                    if notes is None or not isinstance(notes, list):
                        raise self._structure_error(
                            "搜索响应缺少笔记列表，页面结构可能已变化",
                            stage="fetch_list",
                        )
                    result = [self._normalise_note(note, keyword) for note in notes]
                    self._remember_outcome(result, operation="search")
                    return result
                except Exception as exc:  # noqa: BLE001 - 统一转成带分类的连接器错误
                    error = self._as_connector_error(exc, stage="fetch_list")
                    last_error = error
                    self._reset_client()
                    if attempt == 0 and error.retryable:
                        time.sleep(0.8)
                        continue
                    raise error
            raise last_error or ConnectorError(
                "小红书搜索失败", category="unknown", stage="fetch_list"
            )

    def fetch_note_detail(self, url: str) -> dict[str, Any]:
        """读取单篇笔记详情，补全正文与收藏/评论/转发计数。

        搜索列表通常只返回点赞数；详情接口是唯一可靠的补全路径。失败不做
        自动重试：批量采集时单篇失败不应拖垮整批，由调用方决定是否降级。
        """
        target = str(url or "").strip()
        if not target:
            raise ConnectorError(
                "缺少笔记链接",
                category="unknown",
                stage="fetch_detail",
                stopped_reason="没有可请求的笔记链接",
            )
        with self._lock:
            try:
                client = self._get_client()
                success, message, payload = client.get_note_info(
                    target, proxies=self._proxies()
                )
                if not success:
                    raise self._error_from_response(message, stage="fetch_detail")
                data = payload.get("data") if isinstance(payload, dict) else None
                items = data.get("items") if isinstance(data, dict) else None
                if not items or not isinstance(items, list):
                    raise self._structure_error(
                        "笔记详情响应缺少 data.items，页面结构可能已变化",
                        stage="fetch_detail",
                    )
                note = items[0]
                if not isinstance(note, dict):
                    raise self._structure_error(
                        "笔记详情条目不是对象，页面结构可能已变化",
                        stage="fetch_detail",
                    )
                result = self._normalise_note(note, keyword="")
                self._remember_outcome([result], operation="fetch_note_detail")
                return result
            except Exception as exc:  # noqa: BLE001 - 统一转成带分类的连接器错误
                self._reset_client()
                raise self._as_connector_error(exc, stage="fetch_detail") from exc

    def search_users(self, query: str, limit: int = 15) -> list[dict[str, Any]]:
        """按用户昵称/小红书号/赛道关键词搜索用户。

        平台接口只接受一个 keyword；所谓「精准/模糊」是调用方对结果的
        排序与标注策略，不是两种不同的平台接口。这里只负责取回并标准化，
        不伪造精确匹配。
        """
        with self._lock:
            try:
                client = self._get_client()
                success, message, users = client.search_some_user(
                    query, min(limit, 30), proxies=self._proxies()
                )
                if not success:
                    raise self._error_from_response(message, stage="fetch_list")
                if users is None or not isinstance(users, list):
                    raise self._structure_error(
                        "用户搜索响应缺少用户列表，页面结构可能已变化",
                        stage="fetch_list",
                    )
                result = [
                    self._normalise_user(user, query)
                    for user in users
                    if isinstance(user, dict)
                ]
                self._last_outcome = {
                    "operation": "search_users",
                    "category": "empty_result" if not result else "ok",
                    "count": len(result),
                    "empty": not result,
                    "checked_at": _utc_now_iso(),
                }
                return result
            except Exception as exc:  # noqa: BLE001
                raise self._as_connector_error(exc, stage="fetch_list") from exc

    @staticmethod
    def _normalise_user(user: dict[str, Any], query: str) -> dict[str, Any]:
        info = user.get("user_info") or user.get("user") or user
        uid = str(_pick(info, "user_id", "id", "userId"))
        red_id = str(_pick(info, "red_id", "redId", "red_id_str"))
        nickname = str(_pick(info, "nickname", "name", "nick_name"))
        avatar = str(_pick(info, "avatar", "image", "images"))
        fans = _pick(info, "fans", "fans_count", "fansCount", default=None)
        desc = str(_pick(info, "desc", "description", "user_desc"))
        notes = _pick(info, "note_count", "notes_count", default=None)
        home_url = (
            f"https://www.xiaohongshu.com/user/profile/{uid}" if uid else ""
        )
        haystack = f"{nickname} {red_id} {desc}".lower()
        return {
            "source": "spider_xhs",
            "user_id": uid,
            "red_id": red_id,
            "nickname": nickname,
            "avatar": avatar,
            "description": desc,
            "fans": fans,
            "note_count": notes,
            "home_url": home_url,
            "query": query,
            "matched_text": haystack,
            "match": "related",
        }

    # --- 标准化 -----------------------------------------------------------

    @staticmethod
    def _normalise_note(note: dict[str, Any], keyword: str) -> dict[str, Any]:
        card = note.get("note_card") or note.get("note") or note
        user = card.get("user") or {}
        interact = card.get("interact_info") or {}
        note_id = str(_pick(note, "id", "note_id", default=_pick(card, "note_id", "id")))
        xsec = _pick(note, "xsec_token", default=_pick(card, "xsec_token"))
        url = f"https://www.xiaohongshu.com/explore/{note_id}"
        if xsec:
            url += f"?xsec_token={xsec}"
        return {
            "source": "spider_xhs",
            "source_id": note_id,
            "content_id": note_id,
            "keyword": keyword,
            "title": str(_pick(card, "display_title", "title")),
            "content": str(_pick(card, "desc", "content")),
            "author": str(_pick(user, "nickname", "name")),
            "author_id": _pick(user, "user_id", "userId", default=None),
            "published_at": _pick(card, "time", "publish_time", default=None),
            "topics": [
                {
                    "name": _pick(tag, "name", "title")
                    if isinstance(tag, dict)
                    else str(tag)
                }
                for tag in (card.get("tag_list") or [])
            ],
            "media_refs": _note_media_refs(card),
            "music": _note_music(card),
            "url": url,
            "metrics": {
                "liked": _pick(interact, "liked_count", "likedCount", default=None),
                "collected": _pick(
                    interact, "collected_count", "collectedCount", default=None
                ),
                "comments": _pick(
                    interact, "comment_count", "commentCount", default=None
                ),
                "shares": _pick(
                    interact, "share_count", "shared_count", "shareCount", default=None
                ),
            },
            "likes": _pick(interact, "liked_count", "likedCount", default=None),
            "saves": _pick(interact, "collected_count", "collectedCount", default=None),
            "comments": _pick(interact, "comment_count", "commentCount", default=None),
            "shares": _pick(
                interact, "share_count", "shared_count", "shareCount", default=None
            ),
            "content_type": "video"
            if str(_pick(card, "type", "note_type")).lower() == "video"
            else "image",
            "platform": "xiaohongshu",
            "content_format": "video"
            if str(_pick(card, "type", "note_type")).lower() == "video"
            else "image_text",
            "raw": note,
        }

    # --- 只读操作：目标账号 -------------------------------------------------

    @staticmethod
    def _resolve_notes_ref(
        platform_user_id: str, source_url: str
    ) -> tuple[str, str, str]:
        """把采集入参归一化为（平台用户 ID, xsec_token, xsec_source）。

        平台用户 ID 优先；来源链接只用于解析（补 xsec 参数或兼容历史入参）。
        拿不到平台用户 ID 时抛 `IdentityError`，由调用方在发起请求前停止。
        """
        ref = str(platform_user_id or "").strip()
        link = str(source_url or "").strip()
        if looks_like_url(ref):
            # 兼容旧调用：第一个参数是用户主页链接，只解析、不直接当 ID
            link = link or ref
            ref = ""
        user_id = ref or parse_platform_user_id(link) or _legacy_profile_slug(link)
        if not user_id:
            raise IdentityError(
                "缺少可用于采集的平台用户 ID，已停止且未发起请求；"
                "请先在账号详情中解析或补录平台用户 ID",
                code="platform_user_id_missing",
            )
        parsed_id = parse_platform_user_id(link) if link else ""
        if parsed_id and parsed_id != user_id:
            raise IdentityError(
                f"来源链接指向平台用户 ID {parsed_id}，与采集参数 {user_id} 不一致",
                code="identity_conflict",
            )
        params = urllib.parse.parse_qs(urllib.parse.urlparse(link).query) if link else {}
        xsec_token = (params.get("xsec_token") or [""])[0]
        xsec_source = (params.get("xsec_source") or ["pc_search"])[0]
        return user_id, xsec_token, xsec_source

    def fetch_user_notes(
        self, platform_user_id: str = "", limit: int = 30, *, source_url: str = ""
    ) -> list[dict[str, Any]]:
        """抓取目标账号的已发布笔记；分页由本方法自己控制，单次不超过上限。

        `platform_user_id` 是唯一允许传给平台接口的用户标识；`source_url`
        只用于补 xsec_token / xsec_source。缺少平台用户 ID 时不发起任何请求。
        失败不做重试：账号维度以「立即停止 + 人工确认」为准。
        """
        user_id, xsec_token, xsec_source = self._resolve_notes_ref(
            platform_user_id, source_url
        )
        cap = max(1, min(limit, 100))
        with self._lock:
            try:
                client = self._get_client()
                collected: list[dict[str, Any]] = []
                cursor = ""
                while len(collected) < cap:
                    success, message, res_json = client.get_user_note_info(
                        user_id, cursor, xsec_token, xsec_source, proxies=self._proxies()
                    )
                    if not success:
                        raise self._error_from_response(message, stage="fetch_list")
                    data = res_json.get("data") if isinstance(res_json, dict) else None
                    if not isinstance(data, dict) or "notes" not in data:
                        raise self._structure_error(
                            "目标账号笔记响应缺少 data.notes，页面结构可能已变化",
                            stage="fetch_list",
                        )
                    notes = data.get("notes") or []
                    if not isinstance(notes, list):
                        raise self._structure_error(
                            "目标账号笔记列表不是数组，页面结构可能已变化",
                            stage="fetch_list",
                        )
                    collected.extend(notes)
                    if not notes or not data.get("has_more") or "cursor" not in data:
                        break
                    cursor = str(data["cursor"])
                result = [
                    self._normalise_note(note, keyword="") for note in collected[:cap]
                ]
                self._remember_outcome(result, operation="fetch_user_notes")
                return result
            except Exception as exc:  # noqa: BLE001 - 统一转成带分类的连接器错误
                self._reset_client()
                raise self._as_connector_error(exc, stage="fetch_list") from exc

    def fetch_user_profile(self, platform_user_id: str) -> dict[str, Any]:
        """抓取目标账号的公开资料；无法获取的字段一律为 None。

        只接受平台用户 ID：传完整链接会被直接拒绝，避免资料接口收到 URL。
        """
        user_id = str(platform_user_id or "").strip()
        if not user_id:
            raise IdentityError(
                "缺少平台用户 ID，资料采集不发起请求", code="platform_user_id_missing"
            )
        if looks_like_url(user_id):
            raise IdentityError(
                "资料接口只接受平台用户 ID，不能传入完整链接",
                code="platform_user_id_invalid",
            )
        with self._lock:
            try:
                client = self._get_client()
                success, message, res_json = client.get_user_info(
                    user_id, proxies=self._proxies()
                )
                if not success:
                    raise self._error_from_response(message, stage="fetch_detail")
                if not isinstance(res_json, dict):
                    raise self._structure_error(
                        "目标账号资料响应不是 JSON 对象，页面结构可能已变化",
                        stage="fetch_detail",
                    )
                data = res_json.get("data")
                if data is not None and not isinstance(data, dict):
                    raise self._structure_error(
                        "目标账号资料响应 data 不是对象，页面结构可能已变化",
                        stage="fetch_detail",
                    )
                info = (data or {}).get("basic_info") or {}
                if not isinstance(info, dict):
                    raise self._structure_error(
                        "目标账号资料缺少 basic_info，页面结构可能已变化",
                        stage="fetch_detail",
                    )
                return {
                    "author_id": user_id,
                    "name": str(_pick(info, "nickname", "name")),
                    "description": str(_pick(info, "desc", "description")),
                    "follower_count": _pick(info, "fans", "follower_count", default=None),
                    "following_count": _pick(
                        info, "follows", "following_count", default=None
                    ),
                    "note_count": _pick(info, "note_num", "note_count", default=None),
                    "likes_total": _pick(info, "liked", "likes_total", default=None),
                }
            except Exception as exc:  # noqa: BLE001
                self._reset_client()
                raise self._as_connector_error(exc, stage="fetch_detail") from exc


spider_xhs = SpiderXhsAdapter()
