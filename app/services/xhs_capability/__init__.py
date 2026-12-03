"""反反爬能力层（任务书 §3 的工程落点）。

模块边界：

- ``contracts``：纯数据契约（响应分类、风险信号、结果四态、闸门判定）；
- ``ledger``：风险与 HTTP 观测账本（SQLite，只记摘要）；
- ``gate``：采集/登录/发布前置闸门；
- ``identity``：采集身份就绪判定（只读，不伪造）；
- ``observer``：观测型 HTTP client（旁路记录，不改请求）。

能力边界：本层只负责「看见 → 停下来 → 记对账 → 可审计」，不负责让请求
更像浏览器，也不绕过验证码或平台风控。
"""

from app.services.xhs_capability import contracts, gate, identity, ledger  # noqa: F401

__all__ = ["contracts", "gate", "identity", "ledger"]
