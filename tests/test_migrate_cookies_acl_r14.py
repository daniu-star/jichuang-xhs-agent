"""R14：`_tighten_acl` 不再忽略 `icacls` 退出码（失败只 WARNING，不中止迁移）。

覆盖：
1. `icacls` 非 0 退出 → `ok=False` + `returncode` + 详情里带退出码与 stderr；
2. `icacls` 成功 → `ok=True`；
3. 缺少 `USERNAME` → `ok=False`（并给出可读原因）；
4. `--tighten-acl` 的 JSON 输出里能看到 `acl_status` / `acl_failures`。
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import migrate_cookies as mc  # noqa: E402
from scripts.migrate_cookies_ops import acl  # noqa: E402

pytestmark = pytest.mark.skipif(os.name != "nt", reason="icacls 只在 Windows 上可用")


class _Proc:
    def __init__(self, returncode: int, stdout: str = "", stderr: str = "") -> None:
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr


@pytest.fixture()
def cookie_file(tmp_path: Path) -> Path:
    path = tmp_path / "cookies.json"
    path.write_text('{"schema":1}', encoding="utf-8")
    return path


def test_icacls_nonzero_returncode_is_failure(monkeypatch, cookie_file, caplog):
    calls: list[list[str]] = []

    def fake_run(args, **kwargs):  # noqa: ANN001, ANN003 - 只关心参数形状
        calls.append(list(args))
        return _Proc(5, stderr="拒绝访问。")

    monkeypatch.setattr(acl.subprocess, "run", fake_run)
    monkeypatch.setenv("USERNAME", "tester")

    with caplog.at_level("WARNING", logger="migrate_cookies"):
        result = acl._tighten_acl(cookie_file)

    assert result["ok"] is False
    assert result["returncode"] == 5
    assert "5" in result["detail"]
    assert "拒绝访问" in result["detail"]
    assert calls and "/inheritance:r" in calls[0]
    assert "ACL 收紧失败" in caplog.text


def test_icacls_success(monkeypatch, cookie_file):
    monkeypatch.setattr(acl.subprocess, "run", lambda args, **kwargs: _Proc(0))
    monkeypatch.setenv("USERNAME", "tester")

    result = acl._tighten_acl(cookie_file)

    assert result["ok"] is True
    assert result["platform"] in {"nt", "windows"}
    assert "tester" in result["detail"]


def test_missing_username_is_failure(monkeypatch, cookie_file):
    monkeypatch.delenv("USERNAME", raising=False)
    monkeypatch.setattr(acl.subprocess, "run", lambda args, **kwargs: _Proc(0))

    result = acl._tighten_acl(cookie_file)

    assert result["ok"] is False
    assert "USERNAME" in result["detail"]


def test_json_output_exposes_acl_status(capsys):
    summary = mc.Summary()
    summary.files.append(
        mc.FileReport(
            path="data/cookie.json",
            kind="account_cookies",
            state=mc.ENCRYPTED,
            count=12,
            action="encrypted",
            acl_status={"ok": False, "detail": "icacls 退出码 5：拒绝访问", "returncode": 5},
        )
    )
    summary.acl_status = [
        {"file": "data/cookie.json", "ok": False, "detail": "icacls 退出码 5：拒绝访问", "returncode": 5}
    ]

    mc.render(summary, as_json=True)

    payload = json.loads(capsys.readouterr().out)
    assert payload["acl_failures"] == 1
    assert payload["acl_status"][0]["file"] == "data/cookie.json"
    assert "files" in payload and payload["before_plaintext"] == 0
