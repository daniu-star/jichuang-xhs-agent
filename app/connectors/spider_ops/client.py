"""客户端生命周期、错误映射与结果记忆（SpiderXhsAdapter 的 ClientMixin）。"""

from __future__ import annotations

from typing import Any
import sys
import threading

from app.config import settings
from app.services.collection import FATAL_FAILURE_CLASSES, classify_failure
from app.connectors.spider_ops.config import LOGGER
from app.connectors.spider_ops.errors import ConnectorError
from app.connectors.spider_ops.helpers import _safe_error_text, _utc_now_iso

class ClientMixin:
    """由 SpiderXhsAdapter 多继承混入的方法组。"""

    def __init__(self) -> None:
        self._client = None
        self._lock = threading.Lock()
        self._last_outcome: dict[str, Any] = {}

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
            # T2.4/C2：真实请求前统一过能力闸门。自动采集（调度/账号/趋势）也走
            # 这里，避免「手动接口被拦、后台照发」。
            from app.services.xhs_capability import gate as capability_gate

            decision = capability_gate.check_collection_gate(task_type="collect")
            if decision.blocked:
                risk = (decision.details or {}).get("risk") or {}
                risk_status = str(risk.get("status") or "")
                if risk_status == "login_required" or "身份未就绪" in decision.reason:
                    category = "login_required"
                elif risk_status in {"capture_required", "cooldown"}:
                    category = "captcha"
                else:
                    category = "unknown"
                raise ConnectorError(
                    decision.reason,
                    category=category,
                    stage="capability_gate",
                    stopped_reason=decision.reason,
                )
            spider_path = str(settings.spider_dir)
            if spider_path not in sys.path:
                sys.path.insert(0, spider_path)
            from apis.xhs_pc_apis import XHS_Apis
            from xhs_utils.xhs_pc import XHSPcAuth
            from xhs_utils.xhs_pc.http import PcHttpClient

            from app.services.xhs_capability import gate as capability_gate
            from app.services.xhs_capability import identity as capability_identity
            from app.services.xhs_capability.observer import ObservedHttpClient

            proxies = self._proxies()
            account_id = capability_gate.active_collection_account()
            # T3.1：把上次的设备态原样带回，避免每次重建 client 都 uuid4 新设备。
            try:
                storage = capability_identity.auth_storage(account_id)
            except Exception as exc:  # noqa: BLE001 - 设备态不可用不应阻断采集
                LOGGER.warning("读取采集设备态失败：%s", type(exc).__name__)
                storage = {}
            # T2.1：所有采集 HTTP 请求都经过观测包装，账本只记摘要（不含 Cookie/签名）。
            observed = ObservedHttpClient(
                PcHttpClient(proxies=proxies),
                account_id=account_id,
            )
            auth = XHSPcAuth.from_cookie(
                settings.xhs_cookies,
                proxies=proxies,
                http_client=observed,
                **storage,
            )
            self._client = XHS_Apis(auth).bootstrap(proxies=proxies)
            try:
                # vendor 的设备态挂在 auth.profile（PcDeviceProfile）上，
                # 其 .session 才是 PcSessionState；auth 本身没有 session 属性。
                profile = getattr(auth, "profile", None)
                capability_identity.save_device_state(
                    account_id, getattr(profile, "session", None)
                )
            except Exception as exc:  # noqa: BLE001 - 写回失败不影响本次请求
                LOGGER.warning("写回采集设备态失败：%s", type(exc).__name__)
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
