"""scripts.doctor_ops.cli：doctor.py 拆分实现（R14 纯搬移）。"""

from __future__ import annotations

from typing import Any
import argparse
import json
from scripts.doctor_ops.report import (
    Report,
    configure_stdio,
)
from scripts.doctor_ops.checks import (
    run_checks,
)


def build_payload(
    report: Report,
    *,
    args: argparse.Namespace,
    exit_code: int,
) -> dict[str, Any]:
    """把检查结果组装为稳定的 JSON 合同（tests/test_environment_contract.py 依赖）。"""
    counts = report.counts()
    payload = dict(report.payload)
    summary_status = "ok"
    if counts["error"]:
        summary_status = "failed"
    elif counts["warn"]:
        summary_status = "degraded"
    capabilities = payload.get("capabilities") or {}
    payload.update(
        {
            "mode": {"json": bool(args.json), "strict": bool(args.strict)},
            "checks": report.checks,
            "summary": {
                "ok": counts["ok"],
                "warn": counts["warn"],
                "error": counts["error"],
                "info": counts["info"],
                "total": counts["total"],
                "status": summary_status,
            },
            "readiness": {
                "collection_ready": bool(capabilities.get("collection_ready")),
                "publish_ready": bool(capabilities.get("publish_ready")),
                "real_publish_allowed": bool(capabilities.get("publish_ready")),
            },
            "exit_code": exit_code,
            "next_actions": _next_actions(payload, args),
        }
    )
    return payload


def _next_actions(payload: dict[str, Any], args: argparse.Namespace) -> list[str]:
    actions: list[str] = []
    database = payload.get("database") or {}
    dependencies = payload.get("dependencies") or {}
    capabilities = payload.get("capabilities") or {}
    venv = (payload.get("environment") or {}).get("venv") or {}
    if dependencies.get("core", {}).get("missing"):
        actions.append("安装运行依赖：pip install -r requirements.txt")
    if venv.get("layout") == "linux":
        actions.append(
            "Windows 下创建可复现环境：powershell -File scripts\\setup_windows.ps1"
        )
    if database.get("migration_status") == "pending":
        actions.append(
            "执行显式迁移（自动备份 db+wal+shm）：python scripts\\migrate.py"
        )
    if dependencies.get("spider", {}).get("missing"):
        actions.append(
            "安装采集依赖：powershell -File scripts\\setup_windows.ps1，"
            "或 pip install -r vendor\\Spider_XHS\\requirements.txt"
        )
    if not capabilities.get("cookie_configured"):
        actions.append(
            "配置小红书 Cookie：在 .env 中设置 XHS_COOKIES 或 XHS_COOKIE_FILE"
            "（模板见 .env.example，禁止提交到 Git）"
        )
    if capabilities.get("publish_switch") and not capabilities.get("publish_ready"):
        actions.append(
            "真实发布未就绪：保持 ENABLE_XHS_PUBLISH=false，"
            "补齐 Cookie/Creator 授权并完成闸门验证后再打开"
        )
    bind = payload.get("bind") or {}
    if bind.get("mode") == "non-loopback" and not bind.get("token_mode"):
        actions.append(
            "启动脚本绑定非本机地址且未启用 token 模式：改回 --host 127.0.0.1，"
            "或设置 JICHUANG_ACCESS_MODE=token 并配置 JICHUANG_ACCESS_TOKEN"
        )
    if args.strict and not (
        capabilities.get("collection_ready") and capabilities.get("publish_ready")
    ):
        actions.append(
            "严格模式判定真实采集/发布未就绪（退出码 3）：当前只允许沙盒与只读联调"
        )
    if not actions:
        actions.append("环境正常，可执行 scripts\\start.ps1 启动服务")
    return actions


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="即创运行前诊断：环境、依赖、路径、迁移版本与真实能力开关",
        epilog=(
            "退出码：0 正常；1 阻断错误；2 有警告但可启动；"
            "3 --strict 下真实采集/发布未就绪。"
            "JSON 重定向示例：python scripts\\doctor.py --json > doctor.json"
        ),
    )
    parser.add_argument(
        "--json", action="store_true", help="只输出 UTF-8 JSON，不混入表格文本"
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="严格模式：真实采集或真实发布未就绪时返回非零退出码（3）",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    configure_stdio()
    args = _build_parser().parse_args(argv)
    report = run_checks(strict=args.strict)
    counts = report.counts()
    if counts["error"]:
        exit_code = 1
    elif args.strict and report.payload.get("capabilities"):
        capabilities = report.payload["capabilities"]
        if not (capabilities.get("collection_ready") and capabilities.get("publish_ready")):
            exit_code = 3
        elif counts["warn"]:
            exit_code = 2
        else:
            exit_code = 0
    elif counts["warn"]:
        exit_code = 2
    else:
        exit_code = 0

    payload = build_payload(report, args=args, exit_code=exit_code)
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return exit_code

    print("即创 · 运行前诊断")
    print("=" * 56)
    report.print_human()
    print("=" * 56)
    summary = payload["summary"]
    print(
        f"结果：正常 {summary['ok']} 项，警告 {summary['warn']} 项，"
        f"错误 {summary['error']} 项"
    )
    if exit_code == 1:
        print("存在阻断启动的问题，请先按上面的错误项修复。")
    elif exit_code == 3:
        print("严格模式：真实采集/发布未就绪，禁止进入真实灰度。")
    elif exit_code == 2:
        print("可启动，但部分能力受限；请按警告项确认影响范围。")
    else:
        print("环境正常。")
    for action in payload["next_actions"]:
        print(f"[下一步] {action}")
    return exit_code
