"""收紧凭证文件 ACL（R14 从 `scripts/migrate_cookies.py` 拆出；逻辑不变，改为返回结构化结果）。"""

from __future__ import annotations

import logging
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

LOGGER = logging.getLogger("migrate_cookies")

def _tighten_acl(path: Path) -> dict[str, Any]:
    """去掉继承权限，只留当前用户（Windows）；其它平台改 0600。

    R14：不再静默。`icacls` 退出码非 0、`USERNAME` 为空、命令起不来都要打 WARNING
    并返回结构化结果（由调用方写进 `acl_status`），但**绝不中止迁移**——
    ACL 是纵深防御，失败不该让凭证继续以明文躺着。

    返回：``{path, ok, platform, detail, returncode?}``。
    """
    result: dict[str, Any] = {
        "path": str(path),
        "ok": False,
        "platform": os.name,
        "detail": "",
    }
    if os.name == "nt":
        user = str(os.environ.get("USERNAME") or "").strip()
        if not user:
            result["detail"] = "环境变量 USERNAME 为空，无法构造 icacls 授权参数"
            LOGGER.warning("ACL 收紧跳过 %s：%s", path, result["detail"])
            return result
        try:
            completed = subprocess.run(
                ["icacls", str(path), "/inheritance:r", "/grant:r", f"{user}:F"],
                capture_output=True,
                text=True,
                timeout=15,
                check=False,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        except (OSError, subprocess.SubprocessError) as exc:
            result["detail"] = f"icacls 调用失败：{type(exc).__name__}"
            LOGGER.warning("ACL 收紧失败 %s：%s", path, result["detail"])
            return result
        if completed.returncode != 0:
            output = (completed.stderr or completed.stdout or "").strip()
            result["returncode"] = int(completed.returncode)
            result["detail"] = f"icacls 退出码 {completed.returncode}：{output[:200]}"
            LOGGER.warning("ACL 收紧失败 %s：%s", path, result["detail"])
            return result
        result.update(
            ok=True,
            returncode=0,
            detail=f"已移除继承，仅保留 {user} 的完全控制",
        )
        return result
    try:
        os.chmod(path, 0o600)
    except OSError as exc:
        result["detail"] = f"chmod 0600 失败：{type(exc).__name__}"
        LOGGER.warning("ACL 收紧失败 %s：%s", path, result["detail"])
        return result
    result.update(ok=True, detail="已设为 0600")
    return result
