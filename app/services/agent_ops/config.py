"""app.services.agent_ops.config：agent.py 拆分实现（R14 纯搬移）。"""

from __future__ import annotations

# 选题生成要等模型输出 5 张卡；2.1 Pro 在这种长输出上经常超过 120 秒，

# 2.0 Pro 实测约 30 秒，更适合“点一下就能看到进度”的交互。
TOPIC_LLM_MODEL = "bytedance/doubao-seed-2-0-pro"


TOPIC_LLM_TIMEOUT = 75
