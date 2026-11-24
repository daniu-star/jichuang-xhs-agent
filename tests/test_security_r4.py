"""R4 安全回归：Node 子进程凭证隔离。

这些用例守的是"证据不能说谎"：所有 Node 子进程入口都必须走 node_child_env()，
不能把凭证经环境变量传给子进程。
"""
from __future__ import annotations

import json

import pytest


def test_node_child_env_strips_credentials(monkeypatch: pytest.MonkeyPatch) -> None:
    pytest.importorskip("xhs_utils.xhs_core.runtime")
    from xhs_utils.xhs_core import runtime as core_runtime

    monkeypatch.setenv("XHS_COOKIES", "SECRET-CANARY")
    env = core_runtime.node_child_env()
    assert "XHS_COOKIES" not in env
    assert "SECRET-CANARY" not in json.dumps(env)
    # 不能把进程环境本身也改掉
    import os

    assert os.environ["XHS_COOKIES"] == "SECRET-CANARY"


def _capture_runs(monkeypatch: pytest.MonkeyPatch, module) -> list[dict]:
    captured: list[dict] = []

    class _Proc:
        returncode = 0
        stdout = ""
        stderr = ""

    def _fake_run(*args, **kwargs):
        captured.append({"args": args, "kwargs": kwargs})
        return _Proc()

    monkeypatch.setattr(module.subprocess, "run", _fake_run)
    return captured


def test_websectiga_node_call_does_not_inherit_credentials(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """generate_websectiga 也必须传 node_child_env()，否则连 env 一起继承。"""
    pytest.importorskip("xhs_utils.xhs_pc.runtime")
    from xhs_utils.xhs_pc import runtime as pc_runtime

    monkeypatch.setenv("XHS_COOKIES", "SECRET-CANARY")
    captured = _capture_runs(monkeypatch, pc_runtime)
    try:
        # 一个足够长的假脚本文本，只为走到 subprocess.run 那一行
        pc_runtime.generate_websectiga("x" * 1200)
    except Exception:  # 解析空 stdout 失败没关系，只看调用参数
        pass

    assert captured, "没有捕获到 Node 子进程调用"
    kwargs = captured[0]["kwargs"]
    assert kwargs.get("env") is not None, "websectiga 缺少 env=node_child_env()"
    assert "XHS_COOKIES" not in (kwargs["env"] or {})
    assert "SECRET-CANARY" not in json.dumps(captured[0]["args"])
