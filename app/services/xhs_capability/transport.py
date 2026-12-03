"""传输层自洽性检查（任务书 C4：浏览器/传输一致性）。

REA 逆向发现 vendor 的 TLS impersonate 版本与 UA / UA-CH 声明不一致
（``PC_IMPERSONATE = 'chrome146'``，而 UA 与 sec-ch-ua 写 150）。这种
自相矛盾本身就是平台侧可用的识别信号，不需要「伪装」，只需要把同一
客户端的声明统一起来；本模块先把它变成可观测事实，供 health / 能力
快照展示，再决定是否修正。

只读：解析仓库内 vendor 源码常量和 UA 字符串，不导入 vendor、不发请求。
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

_VENDOR_REL = ("vendor", "Spider_XHS", "xhs_utils", "xhs_pc")
_IMPERSONATE_RE = re.compile(r"PC_IMPERSONATE\s*=\s*['\"]([a-z]+)(\d+)['\"]")
_CHROME_UA_RE = re.compile(r"Chrome/(\d+)\.")
_UA_CH_RE = re.compile(r'v="(\d+)"')


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def snapshot(root: Path | None = None) -> dict[str, Any]:
    """返回 TLS/UA/UA-CH 的版本声明与一致性结论。

    ``root`` 可注入用于测试；默认取仓库根目录。
    """
    base = Path(root) if root is not None else Path(__file__).resolve().parents[3]
    pc_dir = base.joinpath(*_VENDOR_REL)
    harmless = {
        "impersonate": "",
        "ua_major": "",
        "ua_ch_major": "",
        "consistent": False,
        "checked": False,
        "gaps": ["未找到 vendor 传输层文件"],
    }
    if not pc_dir.is_dir():
        return harmless

    impersonate = ""
    imp_major = ""
    match = _IMPERSONATE_RE.search(_read(pc_dir / "http.py"))
    if match:
        impersonate = f"{match.group(1)}{match.group(2)}"
        imp_major = match.group(2)

    params_text = _read(pc_dir / "params.py")
    ua_match = _CHROME_UA_RE.search(params_text)
    ua_major = ua_match.group(1) if ua_match else ""
    # UA-CH 的 brand 列表里既有 Chromium/Chrome 主版本，也有 "Not_A Brand";v="8"
    # 这类低版本占位项，取最大值才是浏览器主版本。
    ua_ch_values = [int(value) for value in _UA_CH_RE.findall(params_text)]
    ua_ch_major = str(max(ua_ch_values)) if ua_ch_values else ""

    numbers = {value for value in (imp_major, ua_major, ua_ch_major) if value}
    checked = bool(imp_major and ua_major)
    consistent = checked and len(numbers) == 1
    gaps: list[str] = []
    if not checked:
        gaps.append("缺少 TLS 或 UA 版本常量，无法比对")
    elif not consistent:
        gaps.append(
            "版本声明不一致：TLS={0} / UA={1} / UA-CH={2}".format(
                impersonate or "?", ua_major or "?", ua_ch_major or "?"
            )
        )
    return {
        "impersonate": impersonate,
        "ua_major": ua_major,
        "ua_ch_major": ua_ch_major,
        "consistent": consistent,
        "checked": checked,
        "gaps": gaps,
    }