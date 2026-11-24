from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from app.db import connect
from app.services import integrations, secret_store
from app.services.rag_eval import evaluate


class _FakeRag:
    def __init__(self, *, hit: bool = True) -> None:
        self.hit = hit

    def search(self, query: str, top_k: int = 6):
        if not self.hit:
            return {"results": []}
        return {
            "results": [
                {
                    "title": "标题钩子",
                    "content": "标题要具体",
                    "source": {"file": "knowledge/标题.md"},
                }
            ]
        }


def test_secret_store_roundtrip():
    protected = secret_store.protect("sk-test-12345678")
    if os.name == "nt":
        assert protected.startswith("dpapi:")
        assert "sk-test" not in protected
    assert secret_store.unprotect(protected) == "sk-test-12345678"
    assert secret_store.unprotect("plain-key") == "plain-key"


def test_rag_eval_reports_source_backed_hits():
    cases = [{"query": "标题怎么写", "expect": "标题"}]
    ok = evaluate(_FakeRag(hit=True), cases=cases)
    assert ok["ready"] is True
    assert ok["passed"] == ok["total"] == 1
    assert ok["details"][0]["sources"] == ["knowledge/标题.md"]

    miss = evaluate(_FakeRag(hit=False), cases=cases)
    assert miss["passed"] == 0
    assert miss["pass_rate"] == 0.0


def test_chat_json_records_usage_without_affecting_result(monkeypatch):
    monkeypatch.setattr(
        integrations,
        "provider_config",
        lambda kind: {
            "api_key": "sk-test",
            "base_url": "http://example.test/v1",
            "model": "test-model",
            "size": "1024x1536",
        },
    )
    monkeypatch.setattr(
        integrations,
        "_post_json",
        lambda *args, **kwargs: {
            "choices": [{"message": {"content": "hello"}}],
            "usage": {"prompt_tokens": 11, "completion_tokens": 7},
        },
    )
    result = integrations.chat_json("llm", [{"role": "user", "content": "hi"}], job_id=None)
    assert result["text"] == "hello"
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM usage_events ORDER BY created_at DESC, rowid DESC LIMIT 1"
        ).fetchone()
    assert row is not None
    assert row["operation"] == "chat:llm"
    assert row["tokens_in"] == 11
    assert row["tokens_out"] == 7
    assert row["latency_ms"] >= 0


def test_readonly_cli_lists_jobs_without_writes():
    root = Path(__file__).resolve().parents[1]
    env = dict(os.environ)
    # 子进程的 stdout 在 Windows 上会退化成 cp936，父进程按 utf-8 解码会抛
    # UnicodeDecodeError 并让 stdout 变成 None，表现为本用例随机失败。
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    proc = subprocess.run(
        [sys.executable, str(root / "scripts/readonly_cli.py"), "jobs", "--limit", "1", "--json"],
        cwd=root,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
    )
    assert proc.returncode == 0, proc.stderr
    assert isinstance(json.loads(proc.stdout), list)


def test_phase5_scoring_copy_and_ci_contract():
    root = Path(__file__).resolve().parents[1]
    html = (root / "app/static/index.html").read_text(encoding="utf-8")
    app_js = (root / "app/static/app.js").read_text(encoding="utf-8")
    assert "规则初评（排序分）" in html
    assert "排序分" in app_js
    assert "四维潜质" not in html
    assert "四维潜质" not in app_js
    assert (root / ".github/workflows/tests.yml").exists()
    assert (root / "scripts/eval_rag.py").exists()
    assert (root / "scripts/readonly_cli.py").exists()
