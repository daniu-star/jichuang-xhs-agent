"""素材检查：MissingAssetFiles、_safe_size、_asset_files。"""

from __future__ import annotations

from pathlib import Path

from app.config import settings
from app.services.content_gate_ops.config import IMAGE_EXTS, LOGGER

class MissingAssetFiles(ValueError):
    """选中的素材行还在库/清单里，但磁盘上的文件已经缺失。

    素材被手工删除是真实场景；这属于"数据与文件不一致"的用户错误，调用方
    应该回 409/422 与可读文案，而不是把 FileNotFoundError 冒成 500。
    """

def _safe_size(path: Path) -> int:
    """取文件字节数；文件缺失/不可读时返回 0，让检查项给出可读结论而不抛异常。"""
    try:
        return int(path.stat().st_size)
    except OSError:
        return 0

def _asset_files(content_job_id: int) -> tuple[list[Path], str]:
    """发布闸门检查用户选中的图片，同时保留目录里的视频/未知文件用于拦截。

    返回 ``(素材路径, 清单读取失败原因)``。读不到素材清单时不能静默降级成
    「没有图片」：那会让 ``text_image`` 被放行、``image_text`` 报出误导性的
    「没有选中图片」，真实原因（DB 锁/权限/迁移）被吞掉。失败原因交给
    ``evaluate()`` 转成结构化 BLOCK 项。
    """
    from app.services.asset_sets import package_assets

    selected: list[Path] = []
    manifest_error = ""
    try:
        selected = [Path(item["path"]) for item in package_assets(content_job_id)]
    except Exception:  # noqa: BLE001 - 记日志后由闸门给出可读拦截，不静默降级
        LOGGER.exception("发布闸门读取素材清单失败 content_job_id=%s", content_job_id)
        manifest_error = "素材清单读取失败，请重试或检查 data 目录权限（详情见服务端日志）"
    asset_dir = settings.assets_dir / str(content_job_id)
    if not asset_dir.exists():
        return selected, manifest_error
    # package_assets 只收图片；视频/未知文件不进入发布包，但必须让闸门明确拦截。
    selected_names = {path.name for path in selected}
    extras = sorted(
        path
        for path in asset_dir.iterdir()
        if path.is_file()
        and path.name not in selected_names
        and not path.name.lower().endswith(".ai.json")
        and path.suffix.lower() not in IMAGE_EXTS
    )
    return selected + extras, manifest_error
