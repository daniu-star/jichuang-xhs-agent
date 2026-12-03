from __future__ import annotations

from importlib import import_module
from pathlib import Path

# 注册顺序与原 main.py 中的出现顺序保持一致的域优先序；
# 同一 router 内部的顺序就是原文件里的顺序，静态路径先于参数路径的规则不受影响。
MODULE_ORDER = (
    "capability",
    "content",
    "xhs",
    "accounts",
    "jobs",
    "calendar",
    "assets",
    "creator",
    "ops",
    "publish",
)


def register_routers(app) -> None:
    """把按域拆分的业务路由挂到 app 上；main.py 只留装配与基础设施。"""
    package_dir = Path(__file__).parent
    for name in MODULE_ORDER:
        if not (package_dir / f"{name}.py").exists():
            continue
        module = import_module(f"app.routes.{name}")
        # FastAPI 0.162 的 include_router 是懒加载包装（_IncludedRouter），
        # app.routes 里只剩包装对象；而仓库里 access_control 覆盖测试、写路由
        # 清单等工具都直接枚举 app.routes，所以这里按「无 prefix、无额外
        # dependencies」的前提把 route 对象直接展开进 app.router.routes，
        # 语义与旧版 include_router 一致，同时让 app.routes 保持扁平可枚举。
        app.router.routes.extend(module.router.routes)
