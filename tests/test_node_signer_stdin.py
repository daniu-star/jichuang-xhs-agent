"""Node 签名器的凭证传输契约：只走 stdin，绝不进 argv / 环境变量。

背景（R3-1）：xhs_core 的 signer 曾把含完整 Cookie 的 payload 作为
``node sign.js <json>`` 的 argv 传入，creator 版本还先落一个临时文件再传
``@path``。两者都让凭证对本机任意进程可见（ps / WMI CommandLine / 崩溃
转储），且在进程被强杀时留下明文文件。本用例把「payload 只走 stdin」
钉成不变量，防止回退。
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
VENDOR_ROOT = ROOT / "vendor" / "Spider_XHS"
if str(VENDOR_ROOT) not in sys.path:
    sys.path.insert(0, str(VENDOR_ROOT))

from xhs_utils.xhs_core import runtime as core_runtime  # noqa: E402
from xhs_utils.xhs_creator import runtime as creator_runtime  # noqa: E402
from xhs_utils.xhs_pc import runtime as pc_runtime  # noqa: E402

CANARY = "a1=SECRET_CANARY_9f3c; web_session=SECRET_CANARY_web"

_PC_CONTEXT = {
    "loadts": 1,
    "seq": 1,
    "envConst": "x",
    "envFpTail": "y",
    "webBuild": "10.1",
}

_CREATOR_CONTEXT = {
    "now": 1,
    "version": "1",
    "loadts": 1,
    "seq": 1,
    "envConst": "x",
    "envFpTail": "y",
    "deviceTag": "nop",
    "webBuild": "10.1",
    "signVersion": "1",
    "appId": "xhs-pc-web",
    "platform": "PC",
}


class _Capture:
    """替换 subprocess.run，只记录调用参数，不真的起 Node。"""

    def __init__(self, stdout: str = "{}") -> None:
        self.calls: list[dict] = []
        self._stdout = stdout

    def __call__(self, argv, **kwargs):
        self.calls.append({"argv": list(argv), **kwargs})
        return subprocess.CompletedProcess(
            args=list(argv), returncode=0, stdout=self._stdout, stderr=""
        )

    def only(self) -> dict:
        assert len(self.calls) == 1, f"期望 1 次 node 调用，实际 {len(self.calls)}"
        return self.calls[0]


def _assert_secret_not_in_argv(call: dict) -> None:
    for arg in call["argv"]:
        assert "SECRET_CANARY" not in str(arg), "凭证不得出现在 node argv 中"
    assert call.get("input"), "payload 必须通过 stdin 传入"


@pytest.fixture
def capture(monkeypatch):
    def _make(stdout: str = "{}") -> _Capture:
        cap = _Capture(stdout)
        monkeypatch.setattr(subprocess, "run", cap)
        return cap

    return _make


def test_pc_signer_payload_goes_to_stdin_not_argv(capture):
    cap = capture()
    pc_runtime.run_signer(
        "/api/sns/web/v1/user_posted",
        "{}",
        a1="SECRET_CANARY_a1",
        cookie=CANARY,
        b1="",
        dsl_pair="dsllt;x",
        tier="0101",
        sign_context=_PC_CONTEXT,
    )
    call = cap.only()
    assert call["argv"] == ["node", pc_runtime._SIGN_JS]
    _assert_secret_not_in_argv(call)
    payload = json.loads(call["input"])
    assert payload["cookie"] == CANARY
    assert payload["tier"] == "0101"


def test_pc_profile_payload_goes_to_stdin_not_argv(capture):
    value = "a" * 10448
    cap = capture(
        json.dumps(
            {
                "profileData": value,
                "length": len(value),
                "sdkVersion": "4.3.7",
                "algorithm": "base64-des-ecb-zero-padding-hex",
            }
        )
    )
    assert pc_runtime.generate_profile_data(document_cookie=CANARY) == value
    call = cap.only()
    assert call["argv"] == ["node", pc_runtime._PROFILE_JS]
    _assert_secret_not_in_argv(call)
    assert json.loads(call["input"])["documentCookie"] == CANARY


def test_creator_signer_payload_goes_to_stdin_not_argv(capture):
    cap = capture()
    with pytest.raises(RuntimeError):
        # 空 stdout 过不了 tier gate，但调用参数在 gate 之前就已记录。
        creator_runtime.run_signer(
            "/api/sns/web/v1/note",
            "{}",
            cookie=CANARY,
            b1="",
            dsl_pair="dsllt;_dsl",
            tier="0101",
            sign_context=_CREATOR_CONTEXT,
        )
    call = cap.only()
    assert call["argv"] == ["node", creator_runtime._SIGN_JS]
    _assert_secret_not_in_argv(call)
    assert json.loads(call["input"])["cookie"] == CANARY


def test_creator_profile_payload_goes_to_stdin_not_argv(capture):
    value = "b" * 9072
    cap = capture(
        json.dumps({"profileData": value, "length": len(value), "sdkVersion": "4.3.6"})
    )
    assert (
        creator_runtime.generate_profile_data({"documentCookie": CANARY}) == value
    )
    call = cap.only()
    assert call["argv"] == ["node", creator_runtime._PROFILE_JS]
    _assert_secret_not_in_argv(call)
    assert json.loads(call["input"])["documentCookie"] == CANARY


def test_creator_signer_leaves_no_tempfile_behind(tmp_path, monkeypatch, capture):
    cap = capture()
    monkeypatch.setenv("TMP", str(tmp_path))
    monkeypatch.setenv("TEMP", str(tmp_path))
    before = set(tmp_path.iterdir())
    with pytest.raises(RuntimeError):
        creator_runtime.run_signer(
            "/api/sns/web/v1/note",
            "{}",
            cookie=CANARY,
            b1="",
            dsl_pair="dsllt;_dsl",
            tier="0101",
            sign_context=_CREATOR_CONTEXT,
        )
    assert cap.only()["input"]
    assert set(tmp_path.iterdir()) == before, "签名器不得落任何临时文件"


def test_node_child_env_strips_credentials(monkeypatch):
    monkeypatch.setenv("XHS_COOKIES", CANARY)
    env = core_runtime.node_child_env()
    assert "XHS_COOKIES" not in env
    # 只构造子进程环境，不修改本进程环境。
    import os

    assert os.environ["XHS_COOKIES"] == CANARY
    assert core_runtime.SENSITIVE_ENV_KEYS == ("XHS_COOKIES",)


@pytest.mark.skipif(shutil.which("node") is None, reason="需要 Node 运行时")
def test_sign_js_reads_payload_from_stdin():
    js = core_runtime._JS_DIR and str(Path(core_runtime._JS_DIR) / "sign.js")
    if not Path(js).is_file():
        pytest.skip("sign.js 缺失")
    proc = subprocess.run(
        ["node", js],
        input=json.dumps({"cookie": CANARY, "api": "/x", "data": "{}"}),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    # payload 被成功读入并解析 → 报的是业务字段缺失（loadts / a1），
    # 而不是「payload 未提供」。
    assert proc.returncode != 0
    stderr = proc.stderr or ""
    assert "must be provided via argv[2] or stdin" not in stderr
    assert "loadts" in stderr or "a1" in stderr or "cookie" in stderr
