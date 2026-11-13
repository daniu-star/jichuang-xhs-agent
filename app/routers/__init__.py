"""HTTP 路由集合。

任务书要求把 main.py 里密集的路由按职责拆分；阶段 0 先拆出健康/就绪路由，
其余路由仍留在 main.py，后续阶段再按能力边界逐步迁移。

接线方式（由 main.py 负责，见交付说明）：

    from app.routers import health_router
    app.include_router(health_router)
"""
from __future__ import annotations

from app.routers.health import router as health_router

__all__ = ["health_router"]
