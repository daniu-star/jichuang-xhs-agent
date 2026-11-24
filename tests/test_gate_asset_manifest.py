"""R10-1 回归：素材清单读取失败不能降级成「没有图片」。

修复前 ``content_gate._asset_files`` 用 ``except Exception: pass`` 吞掉
``asset_sets.package_assets`` 的异常：
- ``image_text``/``image_only`` 会被拦，但原因误报成「没有选中图片」；
- ``text_image`` 会被**静默放行**（该形态允许无图）；
- 真实原因（DB 锁、权限、迁移未完成）零日志。
本文件用 monkeypatch 造一个 ``PermissionError``，验证现在会：
1) 记 ERROR 日志且带 content_job_id；
2) 追加结构化 ``asset_manifest`` BLOCK 项（``blocked=True``，带 ``action=retry``）；
3) 对外文案可读、不含异常原文；
4) 正常路径不受影响。
"""
from __future__ import annotations

import logging

import pytest

from app.db import connect, utc_now
from app.services import agent, asset_sets, content_gate


def _make_job(title: str, body: str = "这是用于门禁测试的正文内容，长度足够通过最基础的长度检查，不涉及任何外部事实。") -> dict:
    """创建一个内容任务（与 tests/test_copy_guard.py 的夹具同构）。"""
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO topic_cards
            (title, audience, user_problem, angle, content_function, score,
             evidence_ids, evidence_mode, knowledge_refs, status, created_at)
            VALUES (?, '测试人群', '测试问题', '测试角度', '教程', 80.0, '[]',
                    'self_experience_required', '[]', 'candidate', ?)
            """,
            (f"选题-{title}", utc_now()),
        )
        topic_id = cursor.lastrowid
    job = agent.create_job(topic_id)
    return agent.update_job(job["id"], {"selected_title": title, "body": body})


def _blocking_codes(gate: dict) -> list[str]:
    return [str(item.get("code")) for item in gate.get("blocking", [])]


def test_asset_manifest_failure_blocks_and_logs(monkeypatch, caplog):
    """package_assets 抛 PermissionError → BLOCK + ERROR 日志（含 job_id）。"""
    job = _make_job("素材清单失败要拦")

    def _boom(*args, **kwargs):
        raise PermissionError("permission denied on data/assets")

    monkeypatch.setattr(asset_sets, "package_assets", _boom)

    with caplog.at_level(logging.ERROR, logger="app.services.content_gate"):
        gate = content_gate.evaluate(job["id"])

    assert gate["blocked"] is True
    assert gate["can_publish"] is False
    assert "asset_manifest" in _blocking_codes(gate)

    item = next(i for i in gate["blocking"] if i["code"] == "asset_manifest")
    assert item["status"] == content_gate.BLOCK
    assert item["action"] == "retry"
    assert item["allowed_actions"] == ["retry"]
    assert "素材清单读取失败" in item["detail"]

    error_records = [r for r in caplog.records if r.levelno == logging.ERROR]
    assert error_records, "素材清单读取失败必须留下 ERROR 日志"
    assert any(f"content_job_id={job['id']}" in r.getMessage() for r in error_records)


def test_asset_manifest_block_does_not_leak_exception_text(monkeypatch):
    """对外 detail 不能包含异常原文（权限/路径等内部信息）。"""
    job = _make_job("素材清单失败不泄漏")

    def _boom(*args, **kwargs):
        raise PermissionError("permission denied on data/assets/secret-path")

    monkeypatch.setattr(asset_sets, "package_assets", _boom)

    gate = content_gate.evaluate(job["id"])
    item = next(i for i in gate["blocking"] if i["code"] == "asset_manifest")
    assert "PermissionError" not in item["detail"]
    assert "secret-path" not in item["detail"]
    assert "data/assets" not in item["detail"]


def test_normal_path_has_no_asset_manifest_check(caplog):
    """正常路径：没有 asset_manifest 检查项，也不产生素材清单错误日志。"""
    job = _make_job("素材清单正常路径")

    with caplog.at_level(logging.ERROR, logger="app.services.content_gate"):
        gate = content_gate.evaluate(job["id"])

    codes = [str(item.get("code")) for item in gate.get("checks", [])]
    assert "asset_manifest" not in codes
    # 账号/发布开关等其它检查可能因测试环境未就绪而 BLOCK，这里只断言
    # 「素材清单」这一项没有被误报。
    assert "asset_manifest" not in _blocking_codes(gate)
    assert not [
        r for r in caplog.records if "读取素材清单失败" in r.getMessage()
    ], "正常路径不应记录素材清单读取失败"


def test_text_image_form_is_not_silently_passed_on_manifest_failure(monkeypatch):
    """text_image 形态在清单读取失败时也必须 BLOCK（修复前会被静默放行）。"""
    job = _make_job("文字配图形态也要拦")

    def _boom(*args, **kwargs):
        raise RuntimeError("database is locked")

    monkeypatch.setattr(asset_sets, "package_assets", _boom)

    gate = content_gate.evaluate(job["id"], publish_form="text_image")

    assert gate["publish_form"] == "text_image"
    assert "asset_manifest" in _blocking_codes(gate)
    assert gate["blocked"] is True