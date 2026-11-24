"""健康与就绪路由（对应任务书 4.1 P0-01 / 7.V2-0-01）。

三个入口的职责：

- ``GET /api/health``：完整健康视图，兼容旧前端与既有测试的字段；
- ``GET /api/health/live``：存活探针，只要进程能响应就 200，不触碰数据库与外部依赖；
- ``GET /api/health/ready``：就绪探针，真实能力未就绪时 503，并给出 blocking_reasons。
"""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from app.services import health

router = APIRouter(tags=["health"])


def _request_scope(request: Request) -> dict[str, Any]:
    """只取 local_guard 判定需要的 server/client 二元组，不把整份 ASGI scope 传下去。"""
    scope = request.scope
    return {
        "server": tuple(scope.get("server") or ()),
        "client": tuple(scope.get("client") or ()),
    }


@router.get("/api/health")
def health_endpoint(request: Request) -> dict[str, Any]:
    """完整健康视图：旧字段保持兼容，新增存活/就绪/模式/能力字段。

    local_guard 组件按真实 bind 地址判定：绑到 0.0.0.0 时整体 degraded，
    并在 blocking_reasons 里写明原因（否则防护被静默关掉也没人知道）。
    """
    return health.health_snapshot(_request_scope(request))


@router.get("/api/health/live")
def health_live() -> dict[str, Any]:
    """存活探针：进程、Python 与 FastAPI 能响应即通过。"""
    return health.liveness_snapshot()


@router.get("/api/health/ready")
def health_ready(request: Request) -> JSONResponse:
    """就绪探针：真实采集/发布未就绪、数据库或门禁异常时返回 503。"""
    snapshot = health.readiness_snapshot(_request_scope(request))
    status_code = 200 if snapshot["ready"] else 503
    return JSONResponse(status_code=status_code, content=snapshot)
