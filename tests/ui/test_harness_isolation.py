"""UI 脚手架不得把进程级 settings 改动泄漏给其它测试。

背景（R12 并行 flake）：``tests/ui/harness.py`` 为了让「未就绪」断言与操作者本机
是否填了真实 Cookie 解耦，临时把 ``settings.xhs_cookie_file`` 置空、并把
``settings.enable_xhs_publish`` 关掉。settings 是进程级冻结对象，此前没有还原，
于是 xdist ``--dist loadscope`` 把 ``tests/ui`` 与 ``tests/test_test_isolation_guard.py``
分到同一个 worker 时，后者读到空 Cookie 路径直接失败（复现记录：串行
``pytest tests/ui tests/test_test_isolation_guard.py`` → 3 failed；修复后 14 passed）。

本文件守住还原行为，避免将来有人再删掉 harness 里的 ``_restore_settings()``。
"""
from __future__ import annotations

from app.config import settings
from tests.ui import harness


def test_running_server_restores_global_settings():
    before = (settings.xhs_cookie_file, settings.enable_xhs_publish)
    with harness.running_server():
        # 服务运行期间必须是「无 Cookie + 发布关闭」的可复现状态
        assert settings.xhs_cookie_file == ""
        assert settings.enable_xhs_publish is False
    assert (settings.xhs_cookie_file, settings.enable_xhs_publish) == before, (
        "running_server() 退出后必须还原 settings，否则同 worker 后续用例会读到被污染的值"
    )
