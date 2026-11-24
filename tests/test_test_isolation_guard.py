"""测试环境隔离守卫：真实凭证绝不能被测试进程读写。

背景（R3 收尾 P1）：``tests/conftest.py`` 早期只隔离了 ``JICHUANG_DATA_DIR``，
没有隔离 ``XHS_COOKIE_FILE`` / ``WEB_MODEL_COOKIE_FILE`` / ``XHS_COOKIES``。
个人 ``.env`` 里 ``XHS_COOKIE_FILE`` 指向用户真实小红书 Cookie 文件，于是：

* 任何读 ``settings.xhs_cookies`` 的用例都会读到用户真实 Cookie；
* 任何走 ``xhs_cookie.save_cookie()`` 的用例都会改写用户真实凭证文件。

这里守三件事，避免将来有人删掉 conftest 里那几行 env 设置而静默回归：

1. settings 里的数据/凭证路径必须落在本会话临时目录内，且不在仓库 ``data/`` 下；
2. ``.env`` 里的真实凭证路径与 settings 实际使用的路径必须不同；
3. 走一次真实落盘（``save_cookie``）后，真实凭证文件的 mtime/size 一纳秒都不变，
   且真实文件里绝不会出现测试值。

注意：**不要假设真实凭证是明文**。2026-11-20 12:42:40 的懒迁移已把用户真实
Cookie 重写成 DPAPI 密文（``{"schema":1,"protected":"dpapi:..."}``），所以本文件
只做「不读内容、不打印内容」的隔离断言，且必须在密文状态下也能通过。
"""
from __future__ import annotations

import os
from pathlib import Path

from app.config import ROOT, settings
from app.services import xhs_cookie

_COOKIE_ENV_KEYS = ("XHS_COOKIE_FILE", "WEB_MODEL_COOKIE_FILE")


def _test_data_dir() -> Path:
    return Path(os.environ["JICHUANG_DATA_DIR"])


def _within(child: Path, parent: Path) -> bool:
    try:
        Path(child).resolve().relative_to(Path(parent).resolve())
        return True
    except (ValueError, OSError):
        return False


def _dotenv_paths() -> dict[str, Path]:
    """从仓库 .env 里读出真实凭证路径（只读路径，不读取/不打印内容）。"""
    found: dict[str, Path] = {}
    env_file = ROOT / ".env"
    if not env_file.exists():
        return found
    for line in env_file.read_text(encoding="utf-8", errors="replace").splitlines():
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key in _COOKIE_ENV_KEYS and value:
            found[key] = Path(value)
    return found


def _stat(path: Path) -> tuple[int, int] | None:
    try:
        info = path.stat()
    except OSError:
        return None
    return (info.st_mtime_ns, info.st_size)


def test_settings_paths_are_isolated_under_test_data_dir():
    tmp = _test_data_dir()
    assert _within(settings.data_dir, tmp), f"data_dir 未隔离: {settings.data_dir}"
    assert _within(settings.xhs_cookie_file, tmp), (
        f"xhs_cookie_file 未隔离: {settings.xhs_cookie_file}; "
        "conftest.py 必须在导入 app.* 之前设置 XHS_COOKIE_FILE"
    )
    assert _within(settings.web_model_cookie_file, tmp), (
        f"web_model_cookie_file 未隔离: {settings.web_model_cookie_file}"
    )
    real_data = ROOT / "data"
    assert not _within(settings.xhs_cookie_file, real_data)
    assert not _within(settings.web_model_cookie_file, real_data)


def test_settings_cookie_paths_differ_from_dotenv_real_paths():
    real = _dotenv_paths()
    if "XHS_COOKIE_FILE" in real:
        assert Path(settings.xhs_cookie_file).resolve() != real["XHS_COOKIE_FILE"].resolve()
    if "WEB_MODEL_COOKIE_FILE" in real:
        assert (
            settings.web_model_cookie_file.resolve()
            != real["WEB_MODEL_COOKIE_FILE"].resolve()
        )


def test_making_a_cookie_does_not_write_the_real_file():
    """真实落盘一次，确认真实凭证文件一个字节都没变、且没有被写入测试值。

    不断言「读回的是 test-only」：那会隐含「真实凭证是明文且可被读成测试值」的假设。
    当前真实凭证已是 DPAPI 密文（见模块 docstring），测试必须在密文状态下正常工作。
    """
    watched: dict[Path, tuple[int, int] | None] = {
        path: _stat(path) for path in _dotenv_paths().values()
    }
    watched.setdefault(ROOT / "data" / "xhs_cookies.txt", None)
    watched = {path: _stat(path) for path in watched}

    cookie_file = Path(settings.xhs_cookie_file)
    try:
        result = xhs_cookie.save_cookie("web_session=test-only; a1=test-only")
        assert result["saved"] is True
        assert cookie_file.exists(), "保存应写进临时目录里的测试凭证文件"
        # 落盘即密文：R3 之后 save_cookie() 统一走 secret_store，明文不落盘。
        assert cookie_file.read_text(encoding="utf-8", errors="replace").startswith(
            "dpapi:"
        ), "凭证应以 DPAPI 密文落盘"
        # 读路径能解密回测试值：证明密文状态下测试链路仍然可用（真实文件同理）。
        assert "web_session=test-only" in settings.xhs_cookies
    finally:
        # 清掉自己造的凭证，避免污染同 session 的其它用例（“自持数据+清理”模式）。
        cookie_file.unlink(missing_ok=True)

    for path, before in watched.items():
        assert _stat(path) == before, f"真实凭证文件被测试改写: {path}"
        # 真实文件内容（无论明文还是密文）都不允许出现测试值——出现即说明隔离失效。
        # 只做子串判定，不打印、不外传任何真实内容。
        if path.exists():
            assert b"test-only" not in path.read_bytes(), (
                f"测试值被写进了真实凭证文件: {path}"
            )