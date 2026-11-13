"""V2-0-02 验收测试：Windows 环境契约、doctor JSON/严格模式、依赖契约与安装脚本。

覆盖任务书 4.1 P0-02 / 4.2 P1-12 / P2 的依赖核实结论，以及 V2-0-02 验收项：
- ``doctor.py --json`` 输出合法 UTF-8 JSON（不混入表格文本）；
- ``doctor.py --strict`` 在真实采集/发布未就绪时返回非零退出码；
- ``httpx2`` 的来源、必要性与版本锁定结论；
- ``.env.example`` 默认值契约；
- ``scripts/setup_windows.ps1`` 存在且语法可解析。
"""
from __future__ import annotations

import importlib.metadata
import importlib.util
import inspect
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PYTHON = sys.executable
DOCTOR = ROOT / "scripts" / "doctor.py"
SETUP_WINDOWS = ROOT / "scripts" / "setup_windows.ps1"
DOCTOR_PS1 = ROOT / "scripts" / "doctor.ps1"

DOCTOR_KEYS = {
    "tool",
    "format",
    "generated_at",
    "environment",
    "dependencies",
    "playwright",
    "paths",
    "database",
    "capabilities",
    "port",
    "bind",
    "checks",
    "summary",
    "readiness",
    "exit_code",
    "next_actions",
}


def _run(
    cmd: list[str],
    *,
    env_extra: dict[str, str] | None = None,
    timeout: int = 180,
) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    if env_extra:
        env.update(env_extra)
    return subprocess.run(
        cmd,
        cwd=str(ROOT),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        check=False,
    )


@pytest.fixture()
def isolated_env(tmp_path: Path) -> dict[str, str]:
    """隔离数据目录并显式关闭真实采集/发布，保证诊断结论稳定。"""
    return {
        "JICHUANG_DATA_DIR": str(tmp_path / "data"),
        "XHS_COOKIES": "",
        "XHS_COOKIE_FILE": "",
        "ENABLE_XHS_PUBLISH": "false",
        "XHS_GRAY_MODE": "readonly",
        "ENABLE_SCHEDULER": "false",
        "JICHUANG_ACCESS_MODE": "loopback",
        "JICHUANG_ACCESS_TOKEN": "",
    }


def _run_doctor(
    *args: str, env_extra: dict[str, str]
) -> subprocess.CompletedProcess[str]:
    return _run([PYTHON, str(DOCTOR), *args], env_extra=env_extra)


def test_doctor_json_is_pure_utf8_and_structured(isolated_env):
    proc = _run_doctor("--json", env_extra=isolated_env)
    # 直接 json.loads 成功即证明 stdout 没有混入人类可读表格文本
    payload = json.loads(proc.stdout)
    assert proc.stderr.strip() == "", proc.stderr
    assert "\ufffd" not in proc.stdout, "JSON 输出含 UTF-8 解码替换字符，编码链路有问题"
    assert payload["format"] == "jichuang.doctor/1"
    assert DOCTOR_KEYS <= set(payload), DOCTOR_KEYS - set(payload)
    assert payload["exit_code"] == proc.returncode

    summary = payload["summary"]
    checks = payload["checks"]
    assert summary["total"] == len(checks)
    assert summary["ok"] + summary["warn"] + summary["error"] + summary["info"] == len(checks)
    for item in checks:
        assert item["status"] in {"ok", "warn", "error", "info"}, item
        assert item["id"] and item["message"]

    # 隔离数据目录下不应存在应用数据库；真实能力必须判定为未就绪
    assert payload["database"]["exists"] is False
    assert payload["database"]["migration_status"] == "missing"
    assert payload["capabilities"]["cookie_configured"] is False
    assert payload["capabilities"]["collection_ready"] is False
    assert payload["capabilities"]["publish_ready"] is False
    assert payload["readiness"] == {
        "collection_ready": False,
        "publish_ready": False,
        "real_publish_allowed": False,
    }
    assert Path(payload["paths"]["data_dir"]["path"]) == Path(
        isolated_env["JICHUANG_DATA_DIR"]
    )
    # 依赖缺失清单必须是可复制的列表（P0-02）
    assert isinstance(payload["dependencies"]["core"]["missing"], list)
    assert isinstance(payload["dependencies"]["spider"]["missing"], list)
    # 本机绑定事实（V2-0-04）：启动脚本默认只监听 127.0.0.1
    bind = payload["bind"]
    assert bind["host"] == "127.0.0.1"
    assert bind["port"] == 8765
    assert bind["mode"] == "loopback"
    assert bind["source"] in {"scripts/start.ps1", "scripts/start.bat"}
    assert bind["access_mode"] == "loopback"
    assert bind["token_mode"] is False
    assert bind["token_configured"] is False


def test_doctor_strict_returns_nonzero_when_real_capabilities_not_ready(isolated_env):
    normal = _run_doctor("--json", env_extra=isolated_env)
    assert normal.returncode in (0, 2), normal.stdout + normal.stderr

    strict = _run_doctor("--json", "--strict", env_extra=isolated_env)
    assert strict.returncode != 0, "真实采集/发布未就绪时 --strict 必须非零退出"
    payload = json.loads(strict.stdout)
    assert payload["mode"]["strict"] is True
    assert payload["exit_code"] == strict.returncode
    assert payload["readiness"]["collection_ready"] is False
    assert payload["readiness"]["publish_ready"] is False
    assert payload["readiness"]["real_publish_allowed"] is False
    assert strict.returncode in (1, 3), strict.returncode
    if strict.returncode == 3:
        assert any("严格模式" in action for action in payload["next_actions"])


def test_doctor_human_output_is_readable_utf8(isolated_env):
    proc = _run_doctor(env_extra=isolated_env)
    assert proc.returncode == 2, proc.stdout + proc.stderr
    assert "[正常]" in proc.stdout or "[警告]" in proc.stdout
    assert "\ufffd" not in proc.stdout, "终端/重定向输出出现乱码替换字符"
    assert "结果：" in proc.stdout


def _active_env_values(text: str) -> dict[str, str]:
    values: dict[str, str] = {}
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        values[key.strip()] = value.strip()
    return values


def test_env_example_defaults_contract():
    text = (ROOT / ".env.example").read_text(encoding="utf-8")
    values = _active_env_values(text)
    # 真实发布默认关闭、Cookie 默认为空、灰度默认只读（任务 V2-0-02 第 3 步）
    assert values["ENABLE_XHS_PUBLISH"].lower() == "false"
    assert values["XHS_COOKIES"] == ""
    assert values["XHS_COOKIE_FILE"] == ""
    assert values["XHS_GRAY_MODE"] == "readonly"
    # 保留既有调度与热点配置，避免误删
    assert values["ENABLE_SCHEDULER"] in {"true", "false"}
    assert values["SCHEDULER_TICK_SECONDS"].isdigit()
    assert "TREND_KEYWORDS" in values
    # 本机访问边界默认值（P0-06 / V2-0-04）
    assert values["JICHUANG_ACCESS_MODE"] == "loopback"
    assert values["JICHUANG_ACCESS_TOKEN"] == ""
    # 不允许把真实 Cookie 写进模板
    assert "web_session=" not in text


def test_access_defaults_match_settings_contract():
    """`.env.example` 的访问边界默认值必须与 `Settings` 的读取口径一致。"""
    values = _active_env_values((ROOT / ".env.example").read_text(encoding="utf-8"))
    assert values["JICHUANG_ACCESS_MODE"] == "loopback"
    assert values["JICHUANG_ACCESS_TOKEN"] == ""

    config_source = (ROOT / "app" / "config.py").read_text(encoding="utf-8")
    assert re.search(
        r'os\.getenv\(\s*"JICHUANG_ACCESS_MODE"\s*,\s*"loopback"\s*\)', config_source
    ), "app/config.py 的 JICHUANG_ACCESS_MODE 默认值必须与 .env.example 一致"
    assert re.search(
        r'os\.getenv\(\s*"JICHUANG_ACCESS_TOKEN"\s*,\s*""\s*\)', config_source
    ), "app/config.py 的 JICHUANG_ACCESS_TOKEN 默认值必须与 .env.example 一致"

    script = (
        "import json;"
        "from app.config import Settings;"
        "s = Settings();"
        "print(json.dumps({'access_mode': s.access_mode,"
        " 'access_token': s.access_token}))"
    )
    cases = (
        ({"JICHUANG_ACCESS_MODE": "loopback", "JICHUANG_ACCESS_TOKEN": ""},
         ("loopback", "")),
        ({"JICHUANG_ACCESS_MODE": " TOKEN ", "JICHUANG_ACCESS_TOKEN": " local-secret "},
         ("token", "local-secret")),
        ({"JICHUANG_ACCESS_MODE": "open", "JICHUANG_ACCESS_TOKEN": ""},
         ("open", "")),
    )
    for env_extra, expected in cases:
        proc = _run([PYTHON, "-c", script], env_extra=env_extra)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        payload = json.loads(proc.stdout)
        assert (payload["access_mode"], payload["access_token"]) == expected, (
            f"{env_extra} 的读取口径与预期不一致：{payload}"
        )


def _load_doctor_module():
    spec = importlib.util.spec_from_file_location("jc_doctor_under_test", DOCTOR)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_doctor_bind_strict_boundary_unit(tmp_path: Path):
    """脚本绑定非本机 + 未启用 token 模式时，--strict 必须升级为 error 级。"""
    doctor = _load_doctor_module()
    fake_root = tmp_path / "fake_project"
    (fake_root / "scripts").mkdir(parents=True)
    (fake_root / "scripts" / "start.ps1").write_text(
        "& $python.Path -m uvicorn app.main:app --host 0.0.0.0 --port 9000 --reload\n",
        encoding="utf-8",
    )
    bind = doctor._bind_info(fake_root)
    assert bind["host"] == "0.0.0.0"
    assert bind["port"] == 9000
    assert bind["mode"] == "non-loopback"
    assert bind["source"] == "scripts/start.ps1"

    status, message = doctor._classify_bind(
        bind, access_mode="loopback", access_token_configured=False, strict=True
    )
    assert status == "error", message
    assert "token" in message

    warn_status, _ = doctor._classify_bind(
        bind, access_mode="loopback", access_token_configured=False, strict=False
    )
    assert warn_status == "warn"
    token_status, token_message = doctor._classify_bind(
        bind, access_mode="token", access_token_configured=True, strict=True
    )
    assert token_status == "warn", token_message

    # 解析不到 --host/--port 时必须是 unknown，而不是猜测默认值
    empty_root = tmp_path / "empty_project"
    empty_root.mkdir()
    unknown = doctor._bind_info(empty_root)
    assert unknown["host"] == "unknown"
    assert unknown["port"] == "unknown"
    assert unknown["source"] == "unknown"
    assert unknown["mode"] == "unknown"


def test_requirements_dev_dependency_contract():
    """核实 httpx2：它不是 FastAPI 生产依赖，而是 starlette 1.6 TestClient 的真实必需测试依赖。"""
    dev_text = (ROOT / "requirements-dev.txt").read_text(encoding="utf-8")
    prod_text = (ROOT / "requirements.txt").read_text(encoding="utf-8")
    assert "-r requirements.txt" in dev_text
    assert re.search(r"^pytest>=\d+,<\d+$", dev_text, re.MULTILINE), dev_text
    pin = re.search(r"^httpx2>=([\d.]+),<(\d+)$", dev_text, re.MULTILINE)
    assert pin, "requirements-dev.txt 必须锁定 httpx2 版本区间"
    assert pin.group(2) == "3"
    assert "核实结论" in dev_text, "依赖核实结论必须写入版本文件，便于后续审计"
    assert "httpx2" not in prod_text, "httpx2 是测试客户端依赖，不应进入生产 requirements"

    # 证据 1：项目代码没有直接使用 httpx/httpx2
    app_source = "\n".join(
        path.read_text(encoding="utf-8", errors="replace")
        for path in (ROOT / "app").rglob("*.py")
    )
    assert not re.search(r"^\s*(import|from)\s+httpx2?\b", app_source, re.MULTILINE), (
        "app/ 不应直接依赖 httpx/httpx2"
    )

    # 证据 2：本机 starlette 的 TestClient 优先 import httpx2（httpx 仅弃用回退）
    assert importlib.util.find_spec("httpx2") is not None, "测试环境应安装 httpx2"
    starlette_version = importlib.metadata.version("starlette")
    testclient_source = inspect.getsource(
        importlib.import_module("starlette.testclient")
    )
    assert "import httpx2 as httpx" in testclient_source, (
        f"starlette {starlette_version} 的 TestClient 未使用 httpx2；"
        "请重新核实依赖契约并更新 requirements-dev.txt 的注释"
    )
    installed = importlib.metadata.version("httpx2")
    assert installed.split(".")[0] == "2", installed
    from fastapi.testclient import TestClient  # noqa: F401 - 证明测试客户端可用


def _powershell_executable() -> str | None:
    for name in ("pwsh", "powershell"):
        candidate = shutil.which(name)
        if candidate:
            return candidate
    return None


@pytest.mark.parametrize("script_path", [SETUP_WINDOWS, DOCTOR_PS1])
def test_powershell_scripts_exist_and_parse(script_path: Path):
    assert script_path.is_file(), f"缺少脚本：{script_path}"
    content = script_path.read_text(encoding="utf-8-sig")
    assert len(content) > 200

    if script_path == SETUP_WINDOWS:
        for token in (".venv-win", "requirements.txt", "Spider_XHS", "doctor.py", "-Json", "VenvPath"):
            assert token in content, f"setup_windows.ps1 缺少关键内容：{token}"
        assert "bin\\python" in content, "脚本必须识别并拒绝覆盖 Linux 布局 .venv"
    else:
        for token in ("--json", "--strict", "doctor.py"):
            assert token in content, f"doctor.ps1 缺少关键参数：{token}"

    shell = _powershell_executable()
    if not shell:
        pytest.skip("当前环境没有 PowerShell，跳过语法解析检查")
    escaped = str(script_path).replace("'", "''")
    command = (
        "$errors = $null; "
        f"[System.Management.Automation.Language.Parser]::ParseFile('{escaped}', "
        "[ref]$null, [ref]$errors) | Out-Null; "
        "if ($errors.Count -gt 0) { "
        "$errors | ForEach-Object { $_.Message }; exit 1 "
        "} else { 'PARSE_OK' }"
    )
    proc = _run(
        [shell, "-NoProfile", "-NonInteractive", "-Command", command], timeout=120
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "PARSE_OK" in proc.stdout
