"""运行知识库检索评估：python scripts/eval_rag.py [--json]"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.services.rag_eval import evaluate  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="知识库检索评估（只读）")
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    args = parser.parse_args()
    report = evaluate()
    if not report.get("ready"):
        print(report.get("reason") or "知识库未就绪，跳过评估")
        return 0
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"RAG 评估：{report['passed']}/{report['total']} 通过，命中率 {report['pass_rate']:.2%}")
        for item in report["details"]:
            mark = "OK" if item["ok"] else "MISS"
            print(f"- [{mark}] {item['query']} · hits={item.get('hits', 0)}")
    return 0 if report["total"] and report["passed"] == report["total"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
