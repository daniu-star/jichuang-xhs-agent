"""集成配置/调用的统一异常类型。

单独成模块的原因：``provider_registry`` 会被测试用 ``importlib.reload()``
重新加载（逃生口测试），若异常类定义在其内部，每次 reload 都会产生新的类
对象，导致 ``except`` 捕获失败并让 400 变成 500。把类放在稳定的模块里，
registry reload 时只是重新 import 同一个类，异常身份保持不变。
"""

from __future__ import annotations


class IntegrationError(RuntimeError):
    """供应商配置/调用失败；路由层转成 400，调用层按固定文案外发。"""
