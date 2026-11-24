"""R2-4 不变量：所有写接口都必须命中敏感接口清单。

R1 §5.2 的差集是 35 条写路由未被 `access_control.SENSITIVE_RULES` 覆盖
（`POST /api/jobs` 创建任务、`POST /api/login-accounts/collection/login`
启动浏览器登录、`POST /api/jobs/{id}/images/generate` 付费生图、
`DELETE /api/jobs/{id}/assets/{asset_id}` 删素材、`POST /api/ops/schedule/recover`
等）。人肉维护清单必然再次腐化，所以这里改成**从 `app.routes` 反推**的不变量：

- 遍历真实应用注册的所有 `POST/PUT/PATCH/DELETE` 路由，逐条断言
  `access_control.match_sensitive()` 非空；
- 有意放行的写接口必须写进 `PUBLIC_WRITE_ALLOWLIST` 并注明理由，
  该表默认必须为空（`test_public_write_allowlist_stays_empty` 守着）；
- 反向断言读接口不被误伤，防止「为了过测试把前缀放宽成 `/api`」。
"""
from __future__ import annotations

import pytest

from app.services import access_control

WRITE_METHODS = frozenset({"POST", "PUT", "PATCH", "DELETE"})

# 允许公开（本机外部也可触发）的写接口：(方法, 路径)。默认空。
# 加条目必须同时满足：不写业务库、不触达外部网络、不改变凭证/发布状态，
# 并在代码评审里逐条说明理由。目前没有任何写接口满足这个标准。
PUBLIC_WRITE_ALLOWLIST: frozenset[tuple[str, str]] = frozenset()


def _write_routes() -> list[tuple[str, str]]:
    from app.main import app

    routes: list[tuple[str, str]] = []
    for route in app.routes:
        methods = getattr(route, "methods", None) or set()
        path = getattr(route, "path", "")
        for method in sorted(methods & WRITE_METHODS):
            routes.append((method, path))
    return routes


def test_route_enumeration_is_not_empty():
    """自证：枚举到的是真实应用路由，避免哪天结构变了静默通过。"""
    routes = _write_routes()
    assert len(routes) >= 60, f"只枚举到 {len(routes)} 条写路由，枚举逻辑可能失效"
    assert ("POST", "/api/jobs") in routes
    assert ("POST", "/api/publish/prepare") in routes


def test_every_write_route_is_sensitive():
    offenders = sorted(
        {
            (method, path)
            for method, path in _write_routes()
            if access_control.match_sensitive(method, path) is None
        }
        - PUBLIC_WRITE_ALLOWLIST
    )
    assert not offenders, (
        "以下写接口没有命中 access_control.SENSITIVE_RULES，外部来源可绕过本机边界：\n"
        + "\n".join(f"  - {method} {path}" for method, path in offenders)
        + "\n修法：在 app/services/access_control.py 的 SENSITIVE_RULES 里按"
        "「方法 + 族前缀」补规则；确属公开接口则加入本文件的 PUBLIC_WRITE_ALLOWLIST。"
    )


def test_public_write_allowlist_stays_empty():
    assert PUBLIC_WRITE_ALLOWLIST == frozenset(), (
        "PUBLIC_WRITE_ALLOWLIST 不应有放行条目；如确需放行，请在评审中说明理由并同步 R1/R2 报告"
    )


@pytest.mark.parametrize(
    ("method", "path"),
    [
        # R1 §5.2 Top 高危：付费生图 / 删素材 / 绑定登录态 / 调度恢复 / 上传
        ("POST", "/api/jobs"),
        ("PATCH", "/api/jobs/7"),
        ("POST", "/api/jobs/7/images/generate"),
        ("POST", "/api/jobs/7/images/regenerate"),
        ("POST", "/api/jobs/7/assets"),
        ("DELETE", "/api/jobs/7/assets/12"),
        ("PATCH", "/api/jobs/7/assets/selection"),
        ("POST", "/api/jobs/7/assets/apply-ai-labels"),
        ("POST", "/api/jobs/7/assets/12/evaluate"),
        ("POST", "/api/jobs/7/copy/polish"),
        ("POST", "/api/jobs/7/visual-direction"),
        ("POST", "/api/login-accounts/collection/login"),
        ("PUT", "/api/login-accounts/publish"),
        ("POST", "/api/ops/schedule/recover"),
        ("PUT", "/api/profile"),
        ("POST", "/api/topics/generate"),
        ("POST", "/api/owner-accounts"),
        ("PATCH", "/api/owner-accounts/acc-1"),
        ("POST", "/api/owner-accounts/acc-1/activate"),
        ("DELETE", "/api/calendar/3"),
        ("POST", "/api/rag/import-signals"),
        ("POST", "/api/signals/import"),
        ("POST", "/api/collection/runs/r-1/visual-analysis"),
        ("POST", "/api/engagement/preview"),
    ],
)
def test_high_risk_write_routes_are_sensitive(method: str, path: str):
    rule = access_control.match_sensitive(method, path)
    assert rule is not None, f"{method} {path} 必须命中敏感规则"
    assert rule.description, "规则必须有可读描述（会写进 403 响应与审计）"


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", "/api/health"),
        ("GET", "/api/health/ready"),
        ("GET", "/api/jobs"),
        ("GET", "/api/jobs/7"),
        ("GET", "/api/jobs/7/publish-package"),
        ("GET", "/api/profile"),
        ("GET", "/api/calendar"),
        ("GET", "/api/login-accounts"),
        ("GET", "/api/ops/gate"),
        ("GET", "/api/publish/sessions"),
        ("GET", "/static/app.js"),
    ],
)
def test_read_routes_remain_public(method: str, path: str):
    """族前缀只作用于写方法；读接口与前端资源不能被顺手拦死。"""
    assert access_control.match_sensitive(method, path) is None


def test_rules_are_api_scoped_unique_and_wellformed():
    seen: set[tuple[tuple[str, ...], str]] = set()
    for rule in access_control.SENSITIVE_RULES:
        assert rule.prefix.startswith("/api/"), f"规则前缀必须落在 API 命名空间：{rule.prefix}"
        assert rule.prefix == rule.prefix.rstrip("/"), f"前缀不应带尾斜杠：{rule.prefix}"
        assert rule.description.strip(), f"规则缺少描述：{rule.prefix}"
        assert set(rule.methods) <= WRITE_METHODS, f"规则不应包含读方法：{rule.methods}"
        key = (tuple(sorted(rule.methods)), rule.prefix)
        assert key not in seen, f"重复规则：{rule.prefix} {rule.methods}"
        seen.add(key)


def test_remote_client_is_denied_on_previously_unprotected_route():
    """端到端：非本机来源 POST /api/jobs 必须在中间件层被 403，且不进业务层。"""
    from fastapi.testclient import TestClient

    from app.main import app as real_app

    with TestClient(real_app, client=("203.0.113.9", 50000)) as client:
        response = client.post("/api/jobs", json={})
    assert response.status_code == 403, response.text
    body = response.json()
    assert body["status"] == "forbidden"
    assert body["access"]["allowed"] is False
    assert body["access"]["sensitive"], "403 响应应说明命中的规则，便于用户理解"


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(pytest.main([__file__, "-q"]))