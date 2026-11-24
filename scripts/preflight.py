"""启动前检查：解释器、采集依赖、数据目录、数据库、登录态、Playwright、端口。

只读检查，不创建、不迁移、不重建任何数据（唯一例外：在数据目录写一个随即删除的
探针文件，用来证明「启动后能写盘」——``os.access`` 在 Windows 上不可靠）。
知识库路径唯一来源为 app.config.settings.knowledge_db。

两种语义：

- **默认（兼容 start.ps1）**：保持历史退出码——解释器过低 / 配置导入失败 2、
  缺采集依赖 4、知识库缺失 3、其余通过 0。新增的检查项只作为提示打印，不改变退出码，
  避免让既有启动脚本因为「端口被占用」这类与检查无关的原因误判。
- **``--block-on-fail``（启动门禁）**：跑完全部检查后，只要存在阻塞项就返回 2，
  全部通过返回 0；警告只打印、不影响退出码。

检查项复用 ``app.services.startup_gate``（与 ``/api/health`` 的 ``preflight`` 组件
同一套判定），本文件只负责命令行输出与退出码。

用法：
    python scripts/preflight.py --block-on-fail
    python scripts/preflight.py --block-on-fail --port 8790
"""

from __future__ import annotations

import argparse
import importlib
import importlib.util
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.services import startup_gate  # noqa: E402 - 必须先补 sys.path

MIN_PYTHON = startup_gate.MIN_PYTHON
# 与 app/connectors/spider_xhs.py 的 SPIDER_DEPENDENCIES 保持一致（由 startup_gate 维护）。
SPIDER_DEPENDENCIES = startup_gate.SPIDER_DEPENDENCIES

_STATUS_LABEL = {
    startup_gate.PASS: "[检查]",
    startup_gate.WARN: "[警告]",
    startup_gate.BLOCK: "[阻塞]",
}


def missing_spider_dependencies() -> list[str]:
    """返回当前解释器缺少的采集依赖；不导入依赖本身，避免检查动作先失败。"""
    return [name for name in SPIDER_DEPENDENCIES if importlib.util.find_spec(name) is None]


def _print_check(item: dict[str, object]) -> None:
    label = _STATUS_LABEL.get(str(item.get("status")), "[检查]")
    print(f"{label} {item.get('label')}: {item.get('detail')}")


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="启动前检查：默认只报告，--block-on-fail 时以退出码表示能否启动"
    )
    parser.add_argument(
        "--block-on-fail",
        action="store_true",
        help="把阻塞项变成退出码 2（0=可以启动，2=有阻塞项）",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=int(os.environ.get("JICHUANG_PORT", startup_gate.DEFAULT_PORT)),
        help=f"要检查的监听端口（默认 {startup_gate.DEFAULT_PORT}）",
    )
    parser.add_argument(
        "--host",
        default=os.environ.get("JICHUANG_HOST", startup_gate.DEFAULT_HOST),
        help=f"要检查的监听地址（默认 {startup_gate.DEFAULT_HOST}）",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    version = ".".join(str(part) for part in sys.version_info[:3])
    print(f"[检查] 解释器: {sys.executable}")
    print(f"[检查] 版本: {version}")

    if sys.version_info[:2] < MIN_PYTHON:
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
        print("       或先运行 scripts\\\\setup_windows.ps1 安装依赖。")
        if not args.block_on_fail:
            return 4

    try:
        from app.config import settings
    except Exception as exc:  # noqa: BLE001 - 启动前检查需要把任何导入错误变成明确诊断
        print(f"[错误] 无法加载 app.config：{exc}")
        return 2

    print(f"[检查] 数据目录: {settings.data_dir}")
    print(f"[检查] 知识库: {settings.knowledge_db}")

    gate = startup_gate.evaluate_startup(
        host=args.host, port=args.port, settings_obj=settings
    )
    for item in gate["checks"]:
        # 采集依赖在 flag 模式下已经在上面打印过，避免重复
        if args.block_on_fail and item.get("id") == "dependencies":
            continue
        _print_check(item)

    # 知识库的历史提示语（start.bat/start.ps1 的排错指引依赖这段文字）
    if any(item.get("id") == "knowledge" and item.get("status") == startup_gate.BLOCK for item in gate["checks"]):
        print("       期望路径：{}".format(settings.knowledge_db))
        print(f"       当前知识库目录配置：{settings.knowledge_dir}")
        print("       处理方式：恢复知识库目录，或用 JICHUANG_KNOWLEDGE_DIR 指向正确位置。")

    # schema 阻塞时把「解除阻塞的命令」直接渲染出来（消息里只有文件名，这里给可复制调用）
    if any(item.get("id") == "schema" and item.get("status") == startup_gate.BLOCK for item in gate["checks"]):
        print(f'       处理方式："{sys.executable}" scripts/migrate_db.py          # 迁移前自动备份')
        print(f'                 "{sys.executable}" scripts/migrate_db.py --check  # 只读判定，不改库')

    blocking = gate["blocking"]
    warnings = gate["warnings"]
    if blocking and args.block_on_fail:
        print(f"[结果] 存在 {len(blocking)} 项阻塞：")
        for item in blocking:
            print(f"       - {item.get('label')}：{item.get('detail')}")
        if warnings:
            print(f"[结果] 另有 {len(warnings)} 项警告（不影响退出码）：")
            for item in warnings:
                print(f"       - {item.get('label')}：{item.get('detail')}")
    elif blocking:
        # 默认模式为兼容 start.ps1 不改退出码，但问题必须打印出来，不能静默放行
        print(f"[提示] 存在 {len(blocking)} 项问题，默认模式不改退出码：")
        for item in blocking:
            print(f"       - {item.get('label')}：{item.get('detail')}")
        print("       加 --block-on-fail 可把这些问题当作启动门禁（此时退出码为 2）。")
        if warnings:
            print(f"[提示] 另有 {len(warnings)} 项警告：")
            for item in warnings:
                print(f"       - {item.get('label')}：{item.get('detail')}")
    elif warnings:
        print(f"[结果] 可以启动，但有 {len(warnings)} 项警告（不影响退出码）：")
        for item in warnings:
            print(f"       - {item.get('label')}：{item.get('detail')}")
    else:
        print(f"[结果] 全部 {len(gate['checks'])} 项检查通过，可以启动")

    if args.block_on_fail:
        return 0 if gate["ok"] else 2

    # 兼容语义：只保留历史退出码，新增门禁项不影响 start.ps1 的既有判断
    if any(
        item.get("id") == "knowledge" and item.get("status") == startup_gate.BLOCK
        for item in gate["checks"]
    ):
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())