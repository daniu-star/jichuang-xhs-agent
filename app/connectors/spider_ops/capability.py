"""能力快照/依赖探测/代理与 Cookie 状态（SpiderXhsAdapter 的 CapabilityMixin）。"""

from __future__ import annotations

from typing import Any
from urllib.request import getproxies
import importlib.util
import os
import urllib.request

from app.config import settings
from app.connectors.spider_ops.config import CONNECTOR_VERSION, NETWORK_PROBE_TIMEOUT, NETWORK_PROBE_URL, READ_ONLY_OPERATIONS, REQUIRED_COOKIE_NAMES, SPIDER_DEPENDENCIES
from app.connectors.spider_ops.helpers import _safe_error_text, _utc_now_iso
from app.services.error_logging import _log_suppressed_error

class CapabilityMixin:
    """由 SpiderXhsAdapter 多继承混入的方法组。"""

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
            # broad-except: 边界层，网络探测边界，失败如实返回
            _log_suppressed_error("网络连通性探测失败", exc)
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
            # broad-except: 边界层，第三方接口/网络，失败如实返回
            _log_suppressed_error("Cookie 登录态校验失败", exc)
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
