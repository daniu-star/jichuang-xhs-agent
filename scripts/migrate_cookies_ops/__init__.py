"""`scripts/migrate_cookies.py` 的拆分模块（R14：主文件从 850+ 行收到 ≤800）。

拆分约束：搬出去的函数体逐字节不变，只改导入；AST 等价证明见 R14 报告。
"""

from __future__ import annotations
