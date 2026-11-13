"""健康与就绪路由（对应任务书 4.1 P0-01 / 7.V2-0-01）。

三个入口的职责：

- ``GET /api/health``：完整健康视图，兼容旧前端与既有测试的字段；
- ``GET /api/health/live``：存活探针，只要进程能响应就 200，不触碰数据库与外部依赖；
- ``GET /api/health/ready``：就绪探针，真实能力未就绪时 503，并给出 blocking_reasons。
"""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.services import health

router = APIRouter(tags=["health"])


@router.get("/api/health")
def health_endpoint() -> dict[str, Any]:
    """完整健康视图：旧字段保持兼容，新增存活/就绪/模式/能力字段。"""
    return health.health_snapshot()


@router.get("/api/health/live")
def health_live() -> dict[str, Any]:
    """存活探针：进程、Python 与 FastAPI 能响应即通过。"""
    return health.liveness_snapshot()


@router.get("/api/health/ready")
def health_ready() -> JSONResponse:
    """就绪探针：真实采集/发布未就绪、数据库或门禁异常时返回 503。"""
    snapshot = health.readiness_snapshot()
    status_code = 200 if snapshot["ready"] else 503
    return JSONResponse(status_code=status_code, content=snapshot)
