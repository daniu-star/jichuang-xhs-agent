"""启动前依赖检查的回归用例。

背景：项目依赖装在 .venv-win，若服务误用系统 Python 启动，Spider_XHS 会在
点击采集时才报 curl_cffi/execjs/loguru 缺失。启动前检查必须提前给出可行动的错误。
"""
from __future__ import annotations

import scripts.preflight as preflight


def test_missing_spider_dependencies_lists_every_missing_module(monkeypatch):
    monkeypatch.setattr(
        preflight.importlib.util,
        "find_spec",
        lambda name: None if name in {"curl_cffi", "loguru"} else object(),
    )

    assert preflight.missing_spider_dependencies() == ["curl_cffi", "loguru"]


def test_missing_spider_dependencies_empty_when_all_installed(monkeypatch):
    monkeypatch.setattr(preflight.importlib.util, "find_spec", lambda name: object())

    assert preflight.missing_spider_dependencies() == []
