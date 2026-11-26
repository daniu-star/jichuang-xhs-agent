"""宽泛异常审计（R14，B 维）。

扫描 `app/**` 与 `scripts/**` 里的宽泛捕获（`except Exception` / `except BaseException`
/ 裸 `except:`），按「处理体做了什么」分类：

- ``annotated``：`except` 行或处理体内有 ``# broad-except: ...`` 行内注释（显式白名单）。
- ``handled``：处理体里有 ``raise``、有日志调用（``LOGGER.*`` / ``logger.*`` /
  ``logging.*``）、有 ``_log_suppressed_error(...)``、或有 ``print(...)``（CLI 脚本的
  用户可见输出）。其中 ``print`` 单列 ``via="print"``，便于区分「记账」与「真日志」。
- ``silent``：以上都没有 —— 真正的静默吞。

用法：
    python scripts/audit_broad_except.py            # 人类可读
    python scripts/audit_broad_except.py --json     # 机器可读（评测组直接跑）
    python scripts/audit_broad_except.py --scope app/publish_runtime app/routes
退出码：0（只审计，不当作门禁；存在 silent 也返回 0，避免误伤 CI）。
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SCOPES = ("app", "scripts")
ANNOTATION_RE = re.compile(r"#\s*broad-except\s*:", re.IGNORECASE)
LOG_ATTRS = {"debug", "info", "warning", "warn", "error", "exception", "critical", "log"}
BROAD_NAMES = {"Exception", "BaseException"}


def _iter_files(scopes: list[Path]):
    for scope in scopes:
        if scope.is_file() and scope.suffix == ".py":
            yield scope
            continue
        for path in sorted(scope.rglob("*.py")):
            if "__pycache__" in path.parts:
                continue
            yield path


def _is_broad(node: ast.ExceptHandler) -> bool:
    if node.type is None:
        return True
    if isinstance(node.type, ast.Name):
        return node.type.id in BROAD_NAMES
    if isinstance(node.type, ast.Tuple):
        return any(
            isinstance(item, ast.Name) and item.id in BROAD_NAMES for item in node.type.elts
        )
    return False


def _describe_call(node: ast.AST) -> str:
    if isinstance(node, ast.Call):
        func = node.func
        if isinstance(func, ast.Attribute) and func.attr in LOG_ATTRS:
            return "log"
        if isinstance(func, ast.Attribute) and func.attr == "exception":
            return "log"
        if isinstance(func, ast.Attribute) and func.attr == "_log_suppressed_error":
            return "suppressed-log"
        if isinstance(func, ast.Attribute) and "log" in func.attr.lower():
            return "log"
        if isinstance(func, ast.Name) and func.id == "_log_suppressed_error":
            return "suppressed-log"
        if isinstance(func, ast.Name) and "log" in func.id.lower():
            # 仓内的 log_action / log_cleanup_action 等记账函数
            return "log"
        if isinstance(func, ast.Name) and func.id == "print":
            return "print"
    return ""


def _handler_source(path: Path, node: ast.ExceptHandler, lines: list[str]) -> str:
    start = node.lineno - 1
    end = getattr(node, "end_lineno", node.lineno) or node.lineno
    return "\n".join(lines[start:end])


def _classify(node: ast.ExceptHandler) -> tuple[str, str]:
    """返回 (verdict, via)。verdict ∈ annotated|handled|silent。"""
    has_raise = any(isinstance(child, ast.Raise) for child in ast.walk(node))
    if has_raise:
        return "handled", "raise"
    for child in ast.walk(node):
        via = _describe_call(child)
        if via:
            return "handled", via
    return "silent", ""


def audit(scopes: list[Path]) -> dict:
    entries: list[dict] = []
    for path in _iter_files(scopes):
        try:
            source = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:  # 审计工具自身边界
            print(f"[警告] 跳过无法读取的文件 {path}：{type(exc).__name__}", file=sys.stderr)
            continue
        lines = source.splitlines()
        try:
            tree = ast.parse(source, filename=str(path))
        except SyntaxError as exc:
            print(f"[警告] 跳过无法解析的文件 {path}:{exc.lineno}", file=sys.stderr)
            continue
        for node in ast.walk(tree):
            if not isinstance(node, ast.ExceptHandler) or not _is_broad(node):
                continue
            snippet = _handler_source(path, node, lines)
            verdict, via = _classify(node)
            if ANNOTATION_RE.search(snippet):
                verdict = "annotated"
                via = "comment"
            entries.append(
                {
                    "file": path.relative_to(ROOT).as_posix(),
                    "line": node.lineno,
                    "verdict": verdict,
                    "via": via,
                }
            )
    counts = {"total": len(entries), "silent": 0, "handled": 0, "annotated": 0}
    for entry in entries:
        counts[entry["verdict"]] += 1
    counts["handled_unannotated"] = counts["handled"]
    silent = [entry for entry in entries if entry["verdict"] == "silent"]
    counts["by_file"] = {}
    for entry in entries:
        counts["by_file"].setdefault(entry["file"], {"total": 0, "silent": 0, "annotated": 0})
        bucket = counts["by_file"][entry["file"]]
        bucket["total"] += 1
        if entry["verdict"] == "silent":
            bucket["silent"] += 1
        if entry["verdict"] == "annotated":
            bucket["annotated"] += 1
    return {"counts": counts, "silent": silent, "entries": entries, "scopes": [str(s) for s in scopes]}


def _print_human(report: dict, limit: int) -> None:
    counts = report["counts"]
    print("宽泛异常审计（except Exception / BaseException / bare except）")
    print(f"范围：{', '.join(report['scopes'])}")
    print(
        f"总数 {counts['total']} ｜ silent {counts['silent']} ｜ annotated {counts['annotated']} ｜ "
        f"handled(未标注) {counts['handled_unannotated']}"
    )
    silent = report["silent"]
    if silent:
        print(f"\nsilent 清单（{len(silent)} 条，最多显示 {limit} 条）：")
        for entry in silent[:limit]:
            print(f"  {entry['file']}:{entry['line']}")
        if len(silent) > limit:
            print(f"  … 其余 {len(silent) - limit} 条见 --json")
    else:
        print("\nsilent 清单：空")
    annotated = [entry for entry in report["entries"] if entry["verdict"] == "annotated"]
    if annotated:
        print(f"\nannotated（边界层白名单，{len(annotated)} 条）：")
        for entry in annotated:
            print(f"  {entry['file']}:{entry['line']}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="审计宽泛异常捕获的静默/记账/标注情况")
    parser.add_argument("--json", action="store_true", help="输出 JSON（评测组直接消费）")
    parser.add_argument("--scope", nargs="+", default=list(DEFAULT_SCOPES), help="相对根目录的扫描范围")
    parser.add_argument("--limit", type=int, default=60, help="人类可读输出最多列出的 silent 条数")
    args = parser.parse_args(argv)

    scopes = [ROOT / item for item in args.scope]
    report = audit(scopes)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        _print_human(report, args.limit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())