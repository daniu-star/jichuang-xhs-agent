"""观测型 HTTP 客户端：把 vendor 的每次请求旁路记录到账本（任务书 T2.1）。

不修改请求、不生成签名，只在响应返回后做三件事：

1. 记录状态码/耗时/分类/正文摘要；
2. 命中风控时写 ``xhs_risk_events``；
3. 原样返回响应（异常则先记账再抛出）。

``PcHttpClient`` 在导入时需要 ``vendor/Spider_XHS`` 在 ``sys.path`` 上，因此
本模块不在顶层导入 vendor；由 ``client._get_client`` 注入内部客户端。
"""

from __future__ import annotations

import os
import random
import time
from typing import Any

from app.services.xhs_capability import contracts, ledger

DEFAULT_MIN_INTERVAL_MS = 250
DEFAULT_JITTER_MS = 120


def _env_int(name: str, default: int) -> int:
    raw = str(os.getenv(name, "") or "").strip()
    if not raw:
        return default
    try:
        return max(0, int(raw))
    except ValueError:
        return default


def _pacing_delay_seconds() -> float:
    """请求最小间隔 + 抖动（节流，不是伪装）：避免一次采集在秒级打出整串请求。

    默认 250ms + 0..120ms 抖动；可用 ``XHS_HTTP_MIN_INTERVAL_MS`` /
    ``XHS_HTTP_PACING_JITTER_MS`` 覆盖（设为 0 可关闭，便于测试或人工排查）。
    """
    base_ms = _env_int("XHS_HTTP_MIN_INTERVAL_MS", DEFAULT_MIN_INTERVAL_MS)
    jitter_ms = _env_int("XHS_HTTP_PACING_JITTER_MS", DEFAULT_JITTER_MS)
    delay_ms = base_ms + (random.randint(0, jitter_ms) if jitter_ms > 0 else 0)
    return delay_ms / 1000.0


def record_publish_exchange(
    *,
    url: str,
    status_code: int | None,
    body: str,
    elapsed_ms: int = 0,
    account_id: str = "",
    method: str = "POST",
) -> dict[str, Any]:
    """把发布接口的请求/响应记入能力账本（发布链路也要能被风控看见）。

    与采集侧共用同一套分类器：HTTP 461/471/300011、验证码、登录失效都会
    落 ``xhs_risk_events``；失败不影响发布主流程。
    """
    category, signal, retry_after = contracts.classify_http_response(status_code, body)
    event_id: int | None = None
    try:
        event_id = ledger.record_http_event(
            method=method,
            url=url,
            status_code=status_code,
            elapsed_ms=int(elapsed_ms or 0),
            category=category,
            risk_signal=signal,
            retry_after_seconds=retry_after,
            body_snippet=str(body or ""),
            account_id=account_id,
        )
        if signal:
            ledger.record_risk_event(
                signal=signal,
                account_id=account_id,
                source="publish_runtime",
                http_event_id=event_id,
                detail={"status_code": status_code, "url": str(url)[:300]},
            )
    except Exception:  # noqa: BLE001 - 账本失败不能反过来打断发布
        pass
    return {
        "category": category,
        "risk_signal": signal,
        "retry_after_seconds": retry_after,
    }


def _retry_after_seconds(response: Any) -> int:
    try:
        headers = getattr(response, "headers", None) or {}
        raw = headers.get("Retry-After") or headers.get("retry-after")
        return max(0, int(str(raw).strip()))
    except (TypeError, ValueError):
        return 0


class ObservedHttpClient:
    """对 ``PcHttpClient`` 的只读包装（``__getattr__`` 透传其余能力）。"""

    def __init__(self, inner: Any, *, account_id: str = "") -> None:
        self._inner = inner
        self._account_id = str(account_id or "")
        self._last_request_at = time.monotonic()

    def request(self, method: str, url: str, **kwargs: Any):
        delay = _pacing_delay_seconds()
        if delay > 0:
            wait = delay - (time.monotonic() - self._last_request_at)
            if wait > 0:
                time.sleep(wait)
        self._last_request_at = time.monotonic()
        started = time.monotonic()
        try:
            response = self._inner.request(method, url, **kwargs)
        except Exception as exc:
            elapsed_ms = int((time.monotonic() - started) * 1000)
            try:
                ledger.record_http_event(
                    method=method,
                    url=url,
                    status_code=None,
                    elapsed_ms=elapsed_ms,
                    category="transport_error",
                    body_snippet=f"{type(exc).__name__}: {exc}",
                    account_id=self._account_id,
                )
            except Exception:  # noqa: BLE001 - 账本失败不能掩盖原始异常
                pass
            raise
        elapsed_ms = int((time.monotonic() - started) * 1000)
        status_code = getattr(response, "status_code", None)
        text = ""
        try:
            text = str(getattr(response, "text", "") or "")
        except Exception:  # noqa: BLE001 - 解码失败不影响原始响应返回
            text = ""
        category, signal, default_retry = contracts.classify_http_response(
            status_code, text
        )
        retry_after = _retry_after_seconds(response) or default_retry
        try:
            event_id = ledger.record_http_event(
                method=method,
                url=url,
                status_code=status_code,
                elapsed_ms=elapsed_ms,
                category=category,
                risk_signal=signal,
                retry_after_seconds=retry_after,
                body_snippet=text,
                account_id=self._account_id,
            )
            if signal:
                ledger.record_risk_event(
                    signal=signal,
                    account_id=self._account_id,
                    source="http_observer",
                    http_event_id=event_id,
                    detail={"status_code": status_code, "url": str(url)[:300]},
                )
        except Exception:  # noqa: BLE001 - 账本失败不能反过来打断采集
            pass
        return response

    def get(self, url: str, **kwargs: Any):
        return self.request("GET", url, **kwargs)

    def post(self, url: str, **kwargs: Any):
        return self.request("POST", url, **kwargs)

    def put(self, url: str, **kwargs: Any):
        return self.request("PUT", url, **kwargs)

    def delete(self, url: str, **kwargs: Any):
        return self.request("DELETE", url, **kwargs)

    def __getattr__(self, name: str) -> Any:
        return getattr(self._inner, name)
