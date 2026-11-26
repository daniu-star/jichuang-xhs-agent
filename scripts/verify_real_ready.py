"""真实联调就绪自查：解释器 / 依赖 / Cookie 字段 / （可选）在线登录态。

设计目标：把「还差什么」一次说清楚，让使用者只需要填 Cookie。
- 只读：不写库、不建表、不迁移、不发发布请求；
- 不泄密：只打印 Cookie 的字段名与长度，绝不打印字段值；
- `--online` 才会联网（一次 user/me + 一次 HTTPS HEAD）。

退出码：0 = 采集能力已验证就绪（含 --online 且登录态有效）；4 = 前置条件就绪但
登录态未验证（离线检查）；2 = 未就绪；3 = 运行环境异常（无法导入 app）。
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Iterable

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# 只读采集依赖（Spider_XHS 运行所需）；发布另有 playwright，doctor 会检查。
SPIDER_DEPENDENCIES = ("curl_cffi", "execjs", "loguru", "retry", "aiohttp")
COLLECT_REQUIRED = ("a1", "web_session")
PUBLISH_REQUIRED = ("web_session", "access-token-creator.xiaohongshu.com")
VENV_WIN = ROOT / ".venv-win" / "Scripts" / "python.exe"


# --- 纯函数（便于测试，不依赖全局 settings） --------------------------------


def parse_cookie_fields(cookie_text: str) -> list[str]:
    """按 `;` 拆出字段名，去重保序；只返回名字，不返回值。"""
    names: list[str] = []
    for part in str(cookie_text or "").split(";"):
        if "=" not in part:
            continue
        name = part.split("=", 1)[0].strip()
        if name and name not in names:
            names.append(name)
    return names


def missing_fields(names: Iterable[str], required: Iterable[str]) -> list[str]:
    present = {name.lower() for name in names}
    return [name for name in required if name.lower() not in present]


def dependency_report(
    find_spec: Callable[[str], Any] = importlib.util.find_spec,
    required: Iterable[str] = SPIDER_DEPENDENCIES,
) -> dict[str, Any]:
    missing = [name for name in required if find_spec(name) is None]
    return {"ok": not missing, "required": list(required), "missing": missing}


def interpreter_report(
    executable: str,
    version: tuple[int, ...],
    *,
    deps: dict[str, Any],
    venv_win: Path = VENV_WIN,
) -> dict[str, Any]:
    is_venv_win = False
    try:
        is_venv_win = Path(executable).resolve() == Path(venv_win).resolve()
    except OSError:  # 解释器路径不可解析时只影响「是否 venv」的判断，不影响其余检查
        is_venv_win = False
    return {
        "executable": str(executable),
        "version": ".".join(str(part) for part in version[:3]),
        "is_venv_win": is_venv_win,
        "venv_win_exists": Path(venv_win).exists(),
        "deps": deps,
        "ok": bool(deps.get("ok")),
    }


def cookie_report(
    cookie_text: str,
    cookie_file: str,
    *,
    exists: bool,
    mtime: str = "",
    source: str = "",
) -> dict[str, Any]:
    names = parse_cookie_fields(cookie_text)
    return {
        "configured": bool(str(cookie_text or "").strip()),
        "source": source or ("未配置"),
        "field_count": len(names),
        "fields": names,
        "length": len(str(cookie_text or "")),
        "file": str(cookie_file or ""),
        "file_exists": bool(exists),
        "file_mtime": mtime,
        "missing_collect": missing_fields(names, COLLECT_REQUIRED),
        "missing_publish": missing_fields(names, PUBLISH_REQUIRED),
        "collect_ready": bool(names) and not missing_fields(names, COLLECT_REQUIRED),
        "publish_fields_ready": bool(names) and not missing_fields(names, PUBLISH_REQUIRED),
    }


def build_report(
    *,
    online: bool = False,
    executable: str | None = None,
    version: tuple[int, ...] | None = None,
    cookie_text: str | None = None,
    cookie_file: str | None = None,
    find_spec: Callable[[str], Any] | None = None,
    adapter: Any = None,
    health: dict[str, Any] | None = None,
    now: Callable[[], datetime] = datetime.now,
) -> dict[str, Any]:
    """组装报告；参数都可注入，测试无需真实 Cookie / 网络。"""
    from app.config import settings

    text = settings.xhs_cookies if cookie_text is None else cookie_text
    file_value = settings.xhs_cookie_file if cookie_file is None else cookie_file
    file_path = Path(file_value) if file_value else None
    exists = bool(file_path and file_path.exists() and file_path.is_file())
    mtime = ""
    if exists and file_path is not None:
        try:
            mtime = datetime.fromtimestamp(file_path.stat().st_mtime).strftime(
                "%Y-%m-%d %H:%M:%S"
            )
        except OSError:
            mtime = ""
    source = "XHS_COOKIES" if os.getenv("XHS_COOKIES", "").strip() else "XHS_COOKIE_FILE"

    deps = dependency_report(find_spec or importlib.util.find_spec)
    interpreter = interpreter_report(
        executable or sys.executable,
        version or tuple(sys.version_info[:3]),
        deps=deps,
    )
    cookie = cookie_report(
        text,
        file_value,
        exists=exists,
        mtime=mtime,
        source=source if str(text or "").strip() else "未配置",
    )

    report: dict[str, Any] = {
        "generated_at": now().strftime("%Y-%m-%dT%H:%M:%S"),
        "interpreter": interpreter,
        "cookie": cookie,
        "online": {"checked": False, "reason": "未加 --online，未联网（登录态未验证）"},
    }

    if health is None:
        try:
            from app.services.publisher import publisher_health

            health = publisher_health()
        except Exception as exc:  # noqa: BLE001 - 发布健康检查失败不阻塞采集自查  # broad-except: 边界层，自查脚本边界：健康探测异常转成 {error} 证据字段
            health = {"error": f"{type(exc).__name__}: {exc}"}
    report["publish"] = publish_report(health or {})

    if online:
        report["online"] = _online_report(adapter)

    report["collection_preconditions_ready"] = bool(
        interpreter["ok"] and cookie["collect_ready"]
    )
    # 「就绪」只认登录态已验证且可用；离线检查只说明前置条件是否满足。
    report["collection_ready"] = bool(
        report["collection_preconditions_ready"]
        and online
        and report["online"]["cookie_usable"] is True
    )
    report["publish_ready"] = bool(
        report["publish"].get("creator_cookie_ready")
        and report["publish"].get("publish_enabled")
        and report["publish"].get("playwright_installed")
        and not report["publish"].get("sandbox", True)
    )
    report["unverified"] = _unverified_items(report, online)
    return report


def publish_report(health: dict[str, Any]) -> dict[str, Any]:
    return {
        "playwright_installed": bool(health.get("playwright_installed")),
        "publish_enabled": bool(health.get("publish_enabled")),
        "creator_cookie_ready": bool(health.get("creator_cookie_ready")),
        "sandbox": bool(health.get("sandbox")),
        "base_url": str(health.get("base_url") or ""),
        "error": str(health.get("error") or ""),
    }


def _online_report(adapter: Any = None) -> dict[str, Any]:
    if adapter is None:
        from app.connectors.spider_xhs import SpiderXhsAdapter

        adapter = SpiderXhsAdapter()
    snapshot = adapter.capability_snapshot(probe_online=True)
    usable = dict(snapshot.get("cookie_usable") or {})
    network = dict(snapshot.get("network_reachable") or {})
    return {
        "checked": True,
        "cookie_usable": bool(usable.get("ok")),
        "cookie_category": str(usable.get("category") or ""),
        "cookie_reason": str(usable.get("reason") or ""),
        "network_reachable": bool(network.get("ok")),
        "network_detail": str(network.get("reason") or ""),
        "real_collection_available": bool(snapshot.get("real_collection_available", {}).get("ok")),
        "summary": dict(snapshot.get("summary") or {}),
    }


def _unverified_items(report: dict[str, Any], online: bool) -> list[str]:
    items = []
    if not online:
        items.append("登录态是否有效：未验证（未加 --online）")
        items.append("真实采集是否成功：未验证（只验证了能力前置条件）")
    elif report["online"].get("cookie_usable") is not True:
        items.append("登录态：无效，真实采集与发布都不可用")
    else:
        items.append("真实采集是否成功：仍需跑一次 --keyword 采集才能确认")
    if not report["publish"].get("creator_cookie_ready"):
        items.append("Creator Cookie（发布）：缺少 access-token-creator.xiaohongshu.com")
    if not report["publish"].get("publish_enabled"):
        items.append("发布开关：ENABLE_XHS_PUBLISH=false（填好 Cookie 且只读灰度通过后再开）")
    return items


# --- 输出 -------------------------------------------------------------------


def render_text(report: dict[str, Any]) -> str:
    interp = report["interpreter"]
    cookie = report["cookie"]
    publish = report["publish"]
    online = report["online"]
    lines: list[str] = []
    mark = lambda ok: "✅" if ok else "❌"  # noqa: E731 - 输出用的小工具
    lines.append("=" * 72)
    lines.append("真实能力就绪自查（只读，不写库）")
    lines.append("=" * 72)
    lines.append("")
    lines.append("【1. 解释器与依赖】")
    lines.append(f"  {mark(interp['ok'])} 当前解释器：{interp['executable']}（Python {interp['version']}）")
    if interp["is_venv_win"]:
        lines.append("  ✅ 正在使用 .venv-win（Spider 依赖齐全的运行环境）")
    else:
        lines.append(
            "  ⚠ 不是 .venv-win；若依赖显示缺失，请改用 scripts\\py.cmd 运行命令"
        )
    if interp["deps"]["missing"]:
        lines.append(f"  {mark(False)} 缺少依赖：{', '.join(interp['deps']['missing'])}")
        lines.append("     处理：scripts\\setup_windows.ps1 或 pip install -r vendor/Spider_XHS/requirements.txt")
    else:
        lines.append("  ✅ Spider 依赖齐全（curl_cffi / execjs / loguru / retry / aiohttp）")

    lines.append("")
    lines.append("【2. Cookie 配置】")
    lines.append(f"  {mark(cookie['configured'])} Cookie {'已读取' if cookie['configured'] else '未配置'}"
                 f"：{cookie['field_count']} 个字段，来源 {cookie['source']}")
    lines.append(f"     文件：{cookie['file']}")
    lines.append(f"     存在：{cookie['file_exists']}" + (f"；修改时间：{cookie['file_mtime']}" if cookie["file_mtime"] else ""))
    lines.append(f"  {mark(cookie['collect_ready'])} 采集必需字段：a1、web_session"
                 + (f"（缺：{', '.join(cookie['missing_collect'])}）" if cookie["missing_collect"] else ""))
    lines.append(f"  {mark(cookie['publish_fields_ready'])} 发布必需字段：web_session、access-token-creator.xiaohongshu.com"
                 + (f"（缺：{', '.join(cookie['missing_publish'])}）" if cookie["missing_publish"] else ""))
    if cookie["fields"]:
        lines.append(f"     已读字段名（不含值）：{', '.join(cookie['fields'])}")

    lines.append("")
    lines.append("【3. 发布能力】")
    lines.append(f"  {mark(publish['playwright_installed'])} Playwright 已安装")
    lines.append(f"  {mark(publish['publish_enabled'])} 发布开关 ENABLE_XHS_PUBLISH={str(publish['publish_enabled']).lower()}")
    lines.append(f"  {mark(publish['creator_cookie_ready'])} Creator Cookie 完整（web_session + access-token-creator）")
    lines.append(f"     目标站点：{publish['base_url']}" + ("（沙盒，不会对外发布）" if publish["sandbox"] else ""))
    if publish.get("error"):
        lines.append(f"  ⚠ 发布健康检查失败：{publish['error']}")

    lines.append("")
    lines.append("【4. 在线探测】")
    if online["checked"]:
        lines.append(f"  {mark(online['cookie_usable'])} 登录态：{online['cookie_category'] or '未知'}"
                     f"（{online['cookie_reason']}）")
        lines.append(f"  {mark(online['network_reachable'])} 网络可达小红书：{online['network_detail']}")
        lines.append(f"  {mark(online['real_collection_available'])} 真实采集前置条件全部满足")
    else:
        lines.append(f"  ○ {online['reason']}")

    lines.append("")
    lines.append("【结论】")
    if report["collection_ready"]:
        lines.append("  采集能力：就绪（依赖、Cookie 字段、登录态均已验证）")
    elif report["collection_preconditions_ready"]:
        lines.append(
            "  采集能力：前置条件就绪（Cookie 字段齐全，登录态尚未验证；加 --online 验证）"
        )
    else:
        lines.append("  采集能力：未就绪（见上面 ❌ 项）")
    lines.append(f"  发布能力：{'就绪' if report['publish_ready'] else '未就绪'}")
    if report["unverified"]:
        lines.append("  未验证项：")
        lines.extend(f"    - {item}" for item in report["unverified"])
    lines.append("=" * 72)
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="真实能力就绪自查（只读）")
    parser.add_argument("--online", action="store_true", help="联网验证登录态（user/me）")
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    args = parser.parse_args(argv)

    try:
        report = build_report(online=args.online)
    except Exception as exc:  # noqa: BLE001 - 环境异常要给出可执行的诊断
        print(f"[错误] 自查失败：{type(exc).__name__}: {exc}")
        return 3

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(render_text(report))
    if report["collection_ready"]:
        return 0
    if report["collection_preconditions_ready"]:
        return 4
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
