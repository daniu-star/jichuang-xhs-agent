"""知识库检索的最小评估集。

不依赖 LLM，只检查每个业务问题能否召回带来源的知识块；适合放进 CI
或手动脚本，作为“降级是否仍然可用”的回归，不冒充语义相关性评测。
"""

from __future__ import annotations

from typing import Any

from app.config import settings
from app.services.rag import RagService, rag_service
from app.services.error_logging import _log_suppressed_error

DEFAULT_CASES: list[dict[str, str]] = [
    {"query": "小红书标题怎么写才有钩子", "expect": "标题"},
    {"query": "选题怎么结合热点和账号定位", "expect": "选题"},
    {"query": "图文正文文案怎么写得像真人", "expect": "文案"},
    {"query": "发布后怎么获得搜索流量", "expect": "流量"},
    {"query": "运营复盘看哪些数据指标", "expect": "指标"},
    {"query": "内容合规和版权风险怎么处理", "expect": "合规"},
    {"query": "账号定位和人设怎么定", "expect": "定位"},
]


def evaluate(
    service: RagService | None = None,
    cases: list[dict[str, str]] | None = None,
) -> dict[str, Any]:
    engine = service or rag_service
    if not settings.knowledge_db.exists():
        return {
            "ready": False,
            "total": 0,
            "passed": 0,
            "pass_rate": 0.0,
            "reason": "知识库数据库不存在；跳过评估，不影响服务启动",
            "details": [],
        }
    selected = cases or DEFAULT_CASES
    details: list[dict[str, Any]] = []
    passed = 0
    for case in selected:
        query = str(case.get("query") or "").strip()
        expect = str(case.get("expect") or "").strip()
        if not query:
            continue
        try:
            result = engine.search(query, top_k=6)
        except Exception as exc:  # noqa: BLE001 - 评估需要把失败写进报告
            _log_suppressed_error("检索评估单条失败", exc)
            details.append(
                {"query": query, "ok": False, "reason": f"检索失败：{exc}", "sources": []}
            )
            continue
        results = result.get("results") or []
        haystack = "\n".join(
            f"{item.get('title', '')}\n{item.get('content', '')}" for item in results
        )
        sources = [
            str((item.get("source") or {}).get("file") or "")
            for item in results
            if item.get("source")
        ]
        ok = bool(results) and (not expect or expect in haystack) and any(sources)
        passed += 1 if ok else 0
        details.append(
            {
                "query": query,
                "ok": ok,
                "hits": len(results),
                "expect": expect,
                "sources": [source for source in sources if source][:5],
            }
        )
    total = len(details)
    return {
        "ready": bool(total),
        "total": total,
        "passed": passed,
        "pass_rate": round(passed / total, 4) if total else 0.0,
        "mode": "FTS5 + 标题目录 + RRF（无向量索引时仍可降级检索）",
        "details": details,
    }
