"""启动前检查：解释器、采集依赖与知识库路径。

只读检查，不创建、不迁移、不重建任何数据。退出码非 0 时启动脚本应停止启动。
知识库路径唯一来源为 app.config.settings.knowledge_db。
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

MIN_PYTHON = (3, 11)
# 与 app/connectors/spider_xhs.py 的 SPIDER_DEPENDENCIES 保持一致；
# 这里不导入连接器，避免采集依赖缺失时连启动前检查本身都失败。
SPIDER_DEPENDENCIES = ("curl_cffi", "execjs", "loguru")


def missing_spider_dependencies() -> list[str]:
    """返回当前解释器缺少的采集依赖；不导入依赖本身，避免检查动作先失败。"""
    return [
        name for name in SPIDER_DEPENDENCIES if importlib.util.find_spec(name) is None
    ]


def main() -> int:
    version = ".".join(str(part) for part in sys.version_info[:3])
    print(f"[检查] 解释器: {sys.executable}")
    print(f"[检查] 版本: {version}")
    if sys.version_info < MIN_PYTHON:
        print(
            f"[错误] 需要 Python "
            f"{'.'.join(str(part) for part in MIN_PYTHON)} 或更高版本，当前为 {version}"
        )
        return 2

    missing = missing_spider_dependencies()
    if missing:
        print(f"[错误] 当前解释器缺少采集依赖：{', '.join(missing)}")
        print(f"       解释器路径：{sys.executable}")
        print("       这不是换个页面能解决的问题：用系统 Python 启动时，")
        print("       .venv-win 里安装的依赖不会被加载。")
        print("       处理方式：运行 start.bat（会自动选择项目虚拟环境），")
        print("       或先运行 scripts\\setup_windows.ps1 安装依赖。")
        return 4
    print("[检查] 采集依赖存在")

    try:
        from app.config import settings
    except Exception as exc:  # noqa: BLE001 - 启动前检查需要把任何导入错误变成明确诊断
        print(f"[错误] 无法加载 app.config：{exc}")
        return 2

    print(f"[检查] 数据目录: {settings.data_dir}")
    knowledge_db = settings.knowledge_db
    print(f"[检查] 知识库: {knowledge_db}")
    if not knowledge_db.exists():
        print("[错误] 知识库数据库不存在，服务不会启动（系统不会自动重建知识库）。")
        print(f"       期望路径：{knowledge_db}")
        print(f"       当前知识库目录配置：{settings.knowledge_dir}")
        print("       处理方式：恢复知识库目录，或用 JICHUANG_KNOWLEDGE_DIR 指向正确位置。")
        return 3
    if not knowledge_db.is_file():
        print(f"[错误] 知识库路径不是文件：{knowledge_db}")
        return 3

    print("[检查] 知识库存在")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
