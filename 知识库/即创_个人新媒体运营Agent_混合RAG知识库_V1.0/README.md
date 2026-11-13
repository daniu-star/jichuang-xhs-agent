# 即创·个人新媒体运营Agent混合RAG知识库

本知识库将四份大型运营资料重构为“标题目录路由＋Embedding语义召回＋关键词精确检索＋元数据过滤”的混合检索包。它不是把四份Markdown机械拼接，而是对标题树、知识切片、重复内容、来源证据、平台时效与风险边界进行了统一治理。

## 1. 已处理的源资料

| 知识库 | 字符数 | 结构章节 | 缺失占位 | 核心角色 |
|---|---:|---:|---:|---|
| Xixi IP编导私教班第1至7课深度知识库 | 579,753 | 2,259 | 0 | 核心方法、编导、内容生产与IP运营 |
| 短视频全域新媒体运营SOP | 940,242 | 2,820 | 0 | 综合SOP、案例、治理、增长与组织执行 |
| 多平台推流规则（待核验资料） | 8,278 | 30 | 11 | 平台算法假设与待核验规则，禁止直接作为确定事实 |
| 自动化新媒体运营全链路知识库 | 465,316 | 2,088 | 0 | Agent编排、自动化、发布、数据与知识治理 |

## 2. 优化结果

- 原始候选知识块：5,940；
- 移除完全重复知识块：3,563；
- 抽取并合并模板化重复块：202；
- 形成可复用通用模板卡：2；
- 最终知识块：2,175；
- 标题目录节点：6,986；
- 已从正文移除“暂时无法在飞书文档外展示此内容”占位：11处。

## 3. 目录说明

| 路径 | 用途 |
|---|---|
| `data/rag_chunks.jsonl` | Agent和Embedding程序的主输入，每行一个知识块 |
| `data/title_nodes.jsonl` | 完整标题树，用于第一阶段目录路由 |
| `data/hybrid_rag.sqlite` | 可立即使用的标题、知识块与FTS5检索数据库 |
| `knowledge_cards/` | 按业务域拆分的可读Markdown知识卡 |
| `config/retrieval_routes.yaml` | Agent、平台、阶段、证据和状态路由规则 |
| `schemas/chunk.schema.json` | 知识块字段约束 |
| `scripts/build_bge_m3_qdrant.py` | 在本地生成BGE-M3向量并写入Qdrant Local |
| `scripts/hybrid_retrieve.py` | 目录、FTS、向量RRF融合检索示例 |
| `evaluation/rag_eval_queries.jsonl` | 检索评测问题集 |
| `reports/knowledge_quality_report.md` | 数据质量、风险隔离与使用说明 |

## 4. 推荐运行顺序

```powershell
cd D:\新媒体Agent\知识库\即创_混合RAG知识库
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python scripts\build_bge_m3_qdrant.py
python scripts\hybrid_retrieve.py --query "为小红书HR账号生成三个标题，避免机械化表达"
```

首次执行向量构建时会下载`BAAI/bge-m3`。知识原文、SQLite和Qdrant索引均保存在本地；Gemini浏览器连接器只接收最终筛出的4—8条知识卡。

## 5. Agent调用原则

1. 先识别平台、业务阶段和Agent任务，再进入相关标题分支。
2. 在候选分支内执行Embedding和FTS召回，禁止默认全库盲搜。
3. `active`知识可进入普通上下文；`verification_required`必须附带核验提示。
4. `historical_reference`只用于方法演变或历史复盘。
5. `blocked_reference`只能用于风险拦截，绝不能转换为执行步骤。
6. 涉及算法、接口、配额、价格、审核和平台阈值时，以当前官方资料为准。
7. 生成模型只接收检索后的知识包，不接收四份完整原文。

## 6. 推流规则的特殊处理

《推流规则》中的“星云5.0”、精确权重公式、固定流量池、比例和阈值未能由源文件提供的官方资料直接证明，全部标记为`M1 + verification_required`。Agent可以把这些内容当作待验证假设或实验线索，但不得向用户表述为平台公开确认的算法事实，也不得据此自动调整发布决策。

## 7. 建议的上下文包

```json
{
  "task_id": "CONTENT-20260728-001",
  "task": "generate_titles",
  "platform": "xhs",
  "stage": "title_hook",
  "account_profile": {},
  "topic": {},
  "retrieved_chunks": [],
  "risk_rules": [],
  "output_schema": {}
}
```
