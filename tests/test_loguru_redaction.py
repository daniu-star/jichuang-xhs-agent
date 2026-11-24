"""loguru 输出也要经过统一脱敏。

``vendor/Spider_XHS`` 的采集器用 loguru 打日志，默认 sink 是 stderr，
完全绕过 ``logging`` 的 ``SecretRedactingFilter``。一旦有人（或未来的调试
提交）把 Cookie 打进 debug 日志，凭证会直接落到控制台与重定向文件里。
"""
from __future__ import annotations

import builtins
import io

import pytest

from app import logging_setup

SECRET = "web_session=SECRETCANARY123456; a1=SECRETCANARY7890"


def test_loguru_sink_redacts_cookie_values():
    pytest.importorskip("loguru")
    from loguru import logger

    buffer = io.StringIO()
    assert logging_setup.install_loguru_redaction(buffer) is True

    logger.info("初始 Cookie 字段: " + SECRET)

    output = buffer.getvalue()
    assert "SECRETCANARY" not in output, output
    assert "初始 Cookie 字段" in output


def test_loguru_redaction_is_idempotent():
    pytest.importorskip("loguru")
    from loguru import logger

    buffer = io.StringIO()
    logging_setup.install_loguru_redaction(buffer)
    logging_setup.install_loguru_redaction(buffer)

    logger.info("一次输出")

    assert buffer.getvalue().count("一次输出") == 1
    assert len(logger._core.handlers) == 1  # noqa: SLF001 - 断言没有重复挂 sink


def test_loguru_redaction_degrades_when_loguru_missing(monkeypatch):
    real_import = builtins.__import__

    def fake_import(name, *args, **kwargs):
        if name == "loguru":
            raise ImportError("loguru is not installed")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", fake_import)

    assert logging_setup.install_loguru_redaction(io.StringIO()) is False


def test_install_file_logging_wires_loguru(monkeypatch, tmp_path):
    """install_file_logging 必须把 loguru 接管进来（否则 vendor 日志仍裸奔）。"""
    called: list[bool] = []

    def fake_install_loguru_redaction(*args, **kwargs):
        called.append(True)
        return True

    monkeypatch.setattr(
        logging_setup, "install_loguru_redaction", fake_install_loguru_redaction
    )
    try:
        logging_setup.install_file_logging(tmp_path)
        assert called, "install_file_logging 没有调用 install_loguru_redaction"
    finally:
        logging_setup.reset_file_logging()
