---
title: 即创混合RAG知识卡｜automation
schema_version: 1.0.0
build_date: 2026-07-29
chunk_count: 557
---

# automation 知识卡

> 每个二级标题对应一个可独立检索的知识块。JSONL与SQLite中的chunk_id与此处一致。

## KB-AUTO-8C5D747D6213｜0. 文档定位与使用方法

```yaml
title_path:
- 0. 文档定位与使用方法
source_id: automation_ops
source_file: 自动化新媒体运营_RAG知识库_25万字_完整版(3).md
source_lines:
- 39
- 44
platforms:
- platform_agnostic
stages:
- automation_workflow
- account_positioning
- publishing_distribution
content_type: platform_rule
evidence_labels:
- P1
- V1
- W1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 自动化
- webhook
- 知识库
- 账号定位
- 定位
- 发布
- 一人公司
- api
- W1
- V1
- P1
- AI
- 采访
- 选题
- 谈单
- 矩阵
is_reusable_template: false
```

本知识库面向“一个人或小团队，借助AI与自动化系统完成新媒体运营”的真实业务场景。它不把自动化理解为“让AI批量写文章并一键群发”，而是把自动化定义为一套可审计、可回滚、有人类决策闸门、能够持续学习的运营操作系统。

PDF提出的核心前提是：一人公司的核心决策仍由人负责，AI、自动化工具与外包承担大量执行工作；AI擅长输入、输出与格式明确的任务，人类必须保留方向判断、关系建立、专业洞察、审美校准与异常处置。[P1] 七节课程进一步补充了账号定位、选题、采访、拍摄、剪辑、发布、流量、直播、谈单、矩阵和投放的完整业务链。[V1] 本知识库将二者合并，并依据官方开发文档补充API、Webhook、结构化输出、人工审批、权限管理、平台发布和数据治理机制。[W1]

## KB-AUTO-D7BECDA6FD1C｜0.1 自动化的四个层次

```yaml
title_path:
- 0. 文档定位与使用方法
- 0.1 自动化的四个层次
source_id: automation_ops
source_file: 自动化新媒体运营_RAG知识库_25万字_完整版(3).md
source_lines:
- 45
- 51
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
- topic_planning
content_type: risk_control
evidence_labels:
- E1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 自动化
- 选题
- 发布时间
- 发布
- 工作流
- crm
- 风险
- 评论
- 脚本
- 线索
- 标题
- 归档
- 审核
- 定位
- 复盘
- 命名
is_reusable_template: false
```

1. **动作自动化**：把复制、粘贴、重命名、转录、同步、提醒、归档等重复动作交给工作流。
2. **判断辅助**：AI对选题、脚本、评论、线索、数据异常进行分类和建议，但不替代高风险决策。
3. **闭环自动化**：一个事件触发多个环节，数据从内容库流向生产、审核、发布、互动、CRM和复盘。
4. **自适应运营**：系统根据历史表现调整选题优先级、标题结构、发布时间和素材复用计划，但所有调整必须可解释、可撤销。

## KB-AUTO-D362F13B72CD｜0.3 推荐的知识库使用方式

```yaml
title_path:
- 0. 文档定位与使用方法
- 0.3 推荐的知识库使用方式
source_id: automation_ops
source_file: 自动化新媒体运营_RAG知识库_25万字_完整版(3).md
source_lines:
- 61
- 67
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- publishing_distribution
content_type: checklist
evidence_labels:
- E1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 工作流
- 检索
- 自动化
- 知识库
- rag
- 编排
- 指标
- 定位
- 复盘
- 发布
- 分发
- 互动
is_reusable_template: false
```

- **RAG检索**：按业务阶段、平台、工作流、Agent角色、异常类型检索。
- **Agent编排**：一个总控Agent负责分发任务，专业Agent分别完成研究、策划、生成、质检、发布、互动和复盘。
- **团队SOP**：每个工作流都包含触发条件、输入、步骤、人工闸门、输出、指标、异常和回滚。
- **系统建设**：先搭最小闭环，再逐步扩大自动化范围。不要一次性建设几十条无人维护的流程。

## KB-AUTO-97691BCD8AE9｜1.1 PDF的六层操作系统如何转化为自动化架构

```yaml
title_path:
- 1. 来源知识的自动化重构
- 1.1 PDF的六层操作系统如何转化为自动化架构
source_id: automation_ops
source_file: 自动化新媒体运营_RAG知识库_25万字_完整版(3).md
source_lines:
- 70
- 80
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
- analytics_review
content_type: platform_rule
evidence_labels:
- E1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 自动化
- 提示词版本
- agent
- 转化
- 实验
- 品牌声音
- 一人公司
- 工作流
- roi
- rag
- crm
- api
- SLA
- ROI
- LLM
- CRM
is_reusable_template: false
```

| PDF层级 | 原始问题 | 自动化运营中的系统化表达 | 对应模块 |
|---|---|---|---|
| 战略层 | 为什么现在适合一人公司 | 自动化目标、业务边界、组织模式、ROI | 项目诊断、能力地图、优先级 |
| 工具层 | AI如何替代团队功能 | LLM、工作流引擎、数据库、API、审批、监控 | 技术架构与Agent编排 |
| 变现层 | 靠什么赚钱 | 内容到线索、成交、交付、复购的数据闭环 | CRM、产品库、转化归因 |
| 品牌层 | 如何建立信任 | 内容分层、品牌声音、真实案例、互动历史 | 内容系统、评论与社群 |
| 生活层 | 如何异步协作 | 异步沟通、时区、远程审批、权限与备份 | 通知、SLA、值班与灾备 |
| 成长层 | 如何持续进化 | 数据复盘、实验、知识回写、提示词版本管理 | 评测、实验、RAG更新 |

## KB-AUTO-CD0170C7A5CE｜1.2 AI虚拟团队的自动化边界

```yaml
title_path:
- 1. 来源知识的自动化重构
- 1.2 AI虚拟团队的自动化边界
source_id: automation_ops
source_file: 自动化新媒体运营_RAG知识库_25万字_完整版(3).md
source_lines:
- 81
- 84
platforms:
- platform_agnostic
stages:
- automation_workflow
- script_copy
content_type: guidance
evidence_labels:
- P1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 自动化
- SEO
- P1
- 脚本
is_reusable_template: false
```

PDF把内容、客服、代码、设计、数据、会议、SEO、社媒、视频脚本和翻译视为AI可高度辅助的职能，同时强调人类保留方向、关系、洞察、审美和异常处理。[P1] 在系统设计中应把任务分为三类：

## KB-AUTO-97C176FF44E3｜A类：可以高度自动化

```yaml
title_path:
- 1. 来源知识的自动化重构
- 1.2 AI虚拟团队的自动化边界
- A类：可以高度自动化
source_id: automation_ops
source_file: 自动化新媒体运营_RAG知识库_25万字_完整版(3).md
source_lines:
- 85
- 91
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
- risk_compliance
content_type: checklist
evidence_labels:
- E1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 自动化
- 失败重试
- 内容排期
- api
- 镜头
- 重试
- 检索
- 审核
- 字幕
- 命名
- 发布
is_reusable_template: false
```

- 录音转写、格式转换、信息抽取、标签分类、文件命名、任务创建。
- 已确认资料的摘要、改写、平台格式适配、字幕初稿、镜头清单。
- 标准FAQ检索、常规状态通知、数据汇总、日报周报初稿。
- 已经通过审核的内容排期、官方API发布、状态回写和失败重试。

## KB-AUTO-CA1A96E43A3D｜1.3 “完整简报”原则

```yaml
title_path:
- 1. 来源知识的自动化重构
- 1.3 “完整简报”原则
source_id: automation_ops
source_file: 自动化新媒体运营_RAG知识库_25万字_完整版(3).md
source_lines:
- 104
- 126
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
- user_research
content_type: agent_protocol
evidence_labels:
- P1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 品牌声音
- 自动化
- 工作流
- P1
- 线索
- 痛点
- 成交
- 审核
- 发布
is_reusable_template: false
```

PDF指出，低质量指令的问题在于AI缺少受众、目标、约束、风格和事实背景。[P1] 因此所有生产型工作流必须传入标准简报：

```yaml
brief:
  business_goal: "本次内容解决什么业务问题"
  audience: "具体用户、阶段、痛点、语言习惯"
  platform: "平台与内容形态"
  content_goal: "认知/认可/信任/线索/成交/留存"
  core_claim: "必须表达的核心判断"
  evidence: []
  personal_experience: []
  product_connection: "与产品或服务的关系"
  tone: "品牌声音"
  forbidden_phrases: []
  compliance_notes: []
  output_schema: "结构化输出格式"
  human_owner: "最终审核人"
```

没有完整简报，Agent只能生成草稿，不能进入发布队列。

## KB-FULL-C8A6446EED84｜2.2 统一状态机

```yaml
title_path:
- 2. 全链路运营总模型：从市场信号到业务资产
- 2.2 统一状态机
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 131
- 136
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 状态机
is_reusable_template: false
```

建议使用以下状态管理内容任务：`idea → validated → researching → outlined → scripted → scheduled_for_shoot → shot → ingesting → editing → compliance_review → approved → scheduled → publishing → published → measuring → repurpose → archived/update_due`。

每次状态变化必须记录操作者、时间、版本、输入附件、检查结果、失败原因和下一负责人。不得通过“群里说过”“口头确认”来替代状态记录。任何内容只要缺少事实来源、授权或必要审批，就不能进入`approved`。

## KB-FULL-1FD81E17ACC6｜24. 当前官方平台与法规补充（2026-07核验）

```yaml
title_path:
- 24. 当前官方平台与法规补充（2026-07核验）
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2672
- 2675
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
is_reusable_template: false
```

本节的作用是校正旧模板，不替代各平台实时后台。接口、文件规格、权限和规则可能继续变化，Agent在执行前必须读取官方来源或要求人工核验。

## KB-FULL-BA49089082D9｜27. 自动化运营与Agent工作流扩展

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3040
- 3043
platforms:
- wechat_private
stages:
- automation_workflow
- risk_compliance
- private_domain_crm
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 知识库
- 风险
- 编排
- 私域
- 直播
is_reusable_template: false
```

本节纳入已经工程化的自动化新媒体运营体系，用于把上述短视频、直播、私域和增长SOP转为可编排的数据库、Agent与工作流。为避免重复，保留其原有编号。执行时仍以本知识库0章的来源优先级和风险规则为总约束。

## KB-FULL-00CA9E4B2468｜第一层：业务战略层

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 第一层：业务战略层
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3060
- 3062
platforms:
- platform_agnostic
stages:
- automation_workflow
- account_positioning
- risk_compliance
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 自动化
- agent
- 账号定位
- 业务目标
- 工作流
- 风险
- 转化
- 定位
is_reusable_template: false
```

定义账号定位、产品、受众、内容目标、转化路径和风险边界。任何自动化必须服务于业务目标，不能把“自动化运行次数”当成业务成果。

## KB-FULL-5B6D17084334｜第二层：内容与用户知识层

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 第二层：内容与用户知识层
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3063
- 3065
platforms:
- platform_agnostic
stages:
- automation_workflow
- user_research
- topic_planning
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 用户画像
- 品牌声音
- 自动化
- 工作流
- rag
- 选题
is_reusable_template: false
```

存储品牌声音、用户画像、产品资料、案例证据、选题历史、素材、平台规则、历史表现、FAQ和禁用表达。该层是RAG的主要语料来源。

## KB-FULL-B8F7C5AC176F｜第三层：Agent决策层

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 第三层：Agent决策层
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3066
- 3068
platforms:
- platform_agnostic
stages:
- automation_workflow
- script_copy
- risk_compliance
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 风险
- 采访
- 脚本
- 线索
- 复盘
- 互动
is_reusable_template: false
```

专业Agent负责研究、策划、采访、脚本、改编、质检、互动、线索和复盘。Agent输出必须结构化，并附置信度、证据、风险和下一步建议。

## KB-FULL-BF2855E3E21B｜第四层：工作流编排层

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 第四层：工作流编排层
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3069
- 3071
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- webhook
- 工作流
- agent
- 自动化
- api
- 重试
- 编排
- 发布
is_reusable_template: false
```

使用n8n、Make、Zapier、Airtable Automations或自研服务接收Webhook、定时任务和人工动作，执行数据同步、调用模型、审批、发布、通知、重试和回滚。

## KB-FULL-E031B8E0B9E9｜第五层：数据与资产层

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 第五层：数据与资产层
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3072
- 3074
platforms:
- platform_agnostic
stages:
- automation_workflow
- private_domain_crm
- knowledge_governance
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 自动化
- 工作流
- crm
- CRM
- 实验
- 向量
is_reusable_template: false
```

包括内容数据库、素材对象存储、CRM、实验表、日志、向量库、权限表和备份。内容文件与元数据分离，所有版本可追踪。

## KB-FULL-E372E0825592｜第六层：平台适配与发布层

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 第六层：平台适配与发布层
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3075
- 3077
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
- script_copy
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- api
- agent
- 发布
- 自动化
- 工作流
- 脚本
- 合规
is_reusable_template: false
```

对接官方API、第三方合规调度平台，或生成“待人工发布包”。平台不支持稳定API时，不应以浏览器脚本绕过权限。

## KB-FULL-C507971DDF7B｜第七层：监控、审批与安全层

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 第七层：监控、审批与安全层
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3078
- 3080
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 人工审核
- 事实核验
- 自动化
- 工作流
- 审核
is_reusable_template: false
```

负责访问控制、密钥管理、人工审核、敏感词、事实核验、异常报警、审计日志、速率限制和灾备。

## KB-FULL-8EB72996D15A｜第八层：复盘、实验与知识回写层

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 第八层：复盘、实验与知识回写层
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3081
- 3083
platforms:
- platform_agnostic
stages:
- automation_workflow
- analytics_review
- conversion
content_type: agent_protocol
evidence_labels:
- P1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 实验
- 自动化
- 工作流
- P1
- 选题
- 线索
- 成交
- 复盘
- 发布
is_reusable_template: false
```

把发布表现、用户反馈、线索、成交和失败原因回写选题库、提示词库、策略库，形成输入—处理—输出—反馈—实验的学习飞轮。[P1]

## KB-FULL-5A83FC134CA6｜2.3 状态机

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 2.3 状态机
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3104
- 3129
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 状态机
- 工作流
- 禁止
is_reusable_template: false
```

```yaml
content_status:
  - captured
  - researched
  - candidate
  - approved_topic
  - drafting
  - awaiting_evidence
  - compliance_review
  - human_review
  - revision_required
  - approved
  - adapted
  - scheduled
  - publishing
  - published
  - failed
  - monitoring
  - recycled
  - archived
```

状态变化必须由明确事件触发。禁止直接从`drafting`跳到`published`。

## KB-FULL-9D567EBDBB0B｜3.1 最小可行栈

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 3.1 最小可行栈
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3132
- 3144
platforms:
- wechat_private
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: template
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- api
- webhook
- 工作流
- 检索
- agent
- 失败重试
- 向量
- 合规
- 发布
- 企业微信
- 自动化
- rag
- SLA
- RAG
- NAS
- API
is_reusable_template: false
```

| 层 | 推荐选择 | 适用理由 | 替代方案 |
|---|---|---|---|
| 编排 | n8n自托管或云端 | 可视化工作流、Webhook、API、AI节点、人类回退 | Make、Zapier、自研队列 |
| 内容中台 | Notion或Airtable | 表单、数据库、状态、协作、模板 | 飞书多维表、Supabase |
| 模型 | OpenAI Responses API或其他合规模型 | 工具调用、结构化输出、文本与图像输入 | 本地模型、其他API |
| 存储 | S3兼容对象存储 | 保存原始视频、音频、图像、字幕与版本 | 云盘、NAS |
| 向量检索 | pgvector/Qdrant/托管向量库 | RAG、语义检索、过滤元数据 | Elasticsearch混合检索 |
| 发布 | 官方平台API或Buffer等合规工具 | 授权、排期、状态反馈 | 人工发布包 |
| 通知 | 企业微信/飞书/Slack/邮件 | 审批、失败报警、日报 | 短信、Webhook |
| 监控 | 工作流日志+错误看板 | 失败重试、成本、SLA | Sentry、Grafana |

## KB-FULL-73213FBCFFA5｜3.2 为什么首选事件驱动

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 3.2 为什么首选事件驱动
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3145
- 3154
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: sop
evidence_labels:
- W1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- webhook
- 自动化
- agent
- 工作流
- W1
is_reusable_template: false
```

定时轮询会产生无效调用、延迟和重复处理。Notion、Airtable等平台提供Webhook或自动化触发能力；n8n和Make可以将Webhook作为流程入口。[W1] 推荐优先级：

1. 官方Webhook；
2. 数据库状态变化；
3. 消息队列；
4. 低频定时轮询；
5. 人工按钮。

## KB-FULL-8E18E03647BA｜3.3 LLM调用模式

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 3.3 LLM调用模式
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3155
- 3161
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- topic_planning
content_type: platform_rule
evidence_labels:
- W1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 自动化
- 工作流
- W1
- 风险
- 选题
- 评论
- 脚本
- 线索
- 审核
is_reusable_template: false
```

- **实时调用**：评论分类、即时客服、编辑辅助。
- **异步批处理**：历史内容打标签、批量摘要、素材转写、周报数据解释。OpenAI Batch适合不要求即时返回的大规模任务，并使用独立异步队列。[W1]
- **结构化输出**：选题评分、脚本字段、风险标签、线索字段应使用JSON Schema约束，避免缺字段和非法枚举。[W1]
- **工具调用**：Agent不能直接拥有所有权限。只暴露最小工具，例如“创建草稿”“查询产品”“生成审核任务”，不暴露任意数据库写入。

## KB-FULL-DA5D915E27D6｜3.4 人在回路的默认规则

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 3.4 人在回路的默认规则
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3162
- 3172
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- engagement
content_type: platform_rule
evidence_labels:
- W1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 自动化
- 工作流
- agent
- W1
- L3
- L2
- L1
- L0
- 隐私
- 评论
- 脚本
- 线索
- 标题
- 审核
- 回复
- 危机
is_reusable_template: false
```

n8n官方AI工作流支持人工回退与工具调用审批思路。[W1] 推荐四级审批：

| 等级 | 内容类型 | 自动化权限 |
|---|---|---|
| L0 | 文件整理、标签、内部摘要 | 可自动执行 |
| L1 | 已审核内容的格式适配与排期 | 自动执行，抽样检查 |
| L2 | 新脚本、标题、评论回复、线索建议 | 必须人审后执行 |
| L3 | 敏感立场、危机回应、付费承诺、隐私 | 指定负责人双审 |

## KB-FULL-810BEDD1DE80｜4. 数据库与知识对象设计

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 4. 数据库与知识对象设计
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3173
- 3176
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 自动化
- agent
- 工作流
is_reusable_template: false
```

自动化失败最常见的原因不是模型不够聪明，而是数据没有统一对象、状态和主键。以下数据模型适合Notion、Airtable、飞书多维表或关系数据库。

## KB-FULL-51BB06671ACA｜4.6 项目表 project

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 4.6 项目表 project
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3177
- 3194
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- conversion
content_type: schema
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- agent
- 用户画像
- 自动化
- 工作流
- 风险
- 隐私
- 线索
- 标题
- 成交
is_reusable_template: false
```

**用途：**保存品牌、账号、目标、负责人和风险边界

| 字段 | 类型 | 说明 |
|---|---|---|
| `project_id` | `string` | 全局唯一ID |
| `brand_name` | `string` | 品牌或IP名称 |
| `business_goal` | `enum` | 增长/线索/成交/留存/品牌 |
| `main_product_id` | `relation` | 关联产品 |
| `target_audience_ids` | `relation[]` | 关联用户画像 |
| `platforms` | `multi_enum` | 运营平台 |
| `owner` | `user` | 业务负责人 |
| `risk_level` | `enum` | 低/中/高 |
| `status` | `enum` | 筹备/运行/暂停/结束 |

**设计规则：**所有关联对象使用稳定ID，不以标题或昵称作为主键；删除采用软删除；关键状态变化写入审计日志；隐私字段单独加密并限制访问。

## KB-FULL-09A16CED19D1｜4.7 账号表 account

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 4.7 账号表 account
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3195
- 3212
platforms:
- platform_agnostic
stages:
- automation_workflow
- title_hook
- risk_compliance
content_type: schema
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- api
- 隐私
- 矩阵
- 标题
- 投放
- 发布
is_reusable_template: false
```

**用途：**管理矩阵账号、授权状态、平台、角色和健康度

| 字段 | 类型 | 说明 |
|---|---|---|
| `account_id` | `string` | 账号主键 |
| `project_id` | `relation` | 所属项目 |
| `platform` | `enum` | 平台 |
| `account_role` | `enum` | 主号/垂直号/案例号/员工IP/地区号/投放号 |
| `auth_status` | `enum` | 未授权/有效/将过期/失效 |
| `publishing_mode` | `enum` | 官方API/调度工具/人工 |
| `daily_limit` | `number` | 内部安全上限 |
| `health_score` | `number` | 账号健康度 |
| `last_success_at` | `datetime` | 最近成功发布 |

**设计规则：**所有关联对象使用稳定ID，不以标题或昵称作为主键；删除采用软删除；关键状态变化写入审计日志；隐私字段单独加密并限制访问。

## KB-FULL-05DD8CCFC6D1｜4.9 产品表 product

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 4.9 产品表 product
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3230
- 3247
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- title_hook
content_type: schema
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- 隐私
- 标题
- 商业
- 合规
is_reusable_template: false
```

**用途：**让内容和商业路径连接

| 字段 | 类型 | 说明 |
|---|---|---|
| `product_id` | `string` | 主键 |
| `name` | `string` | 产品名 |
| `price` | `number` | 价格 |
| `currency` | `string` | 币种 |
| `promise` | `text` | 合规价值承诺 |
| `deliverables` | `text[]` | 交付物 |
| `evidence_ids` | `relation[]` | 证据 |
| `cta` | `text` | 行动指令 |
| `capacity` | `number` | 当前承接能力 |

**设计规则：**所有关联对象使用稳定ID，不以标题或昵称作为主键；删除采用软删除；关键状态变化写入审计日志；隐私字段单独加密并限制访问。

## KB-FULL-BD5018C1DE47｜4.10 证据表 evidence

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 4.10 证据表 evidence
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3248
- 3263
platforms:
- platform_agnostic
stages:
- automation_workflow
- title_hook
- risk_compliance
content_type: schema
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- 隐私
- 标题
is_reusable_template: false
```

**用途：**保存观点、数据、案例和权利信息

| 字段 | 类型 | 说明 |
|---|---|---|
| `evidence_id` | `string` | 主键 |
| `type` | `enum` | 个人经历/客户案例/内部数据/官方来源/第三方研究 |
| `claim` | `text` | 支持的主张 |
| `source_location` | `text` | 来源位置 |
| `permission` | `enum` | 公开/内部/需授权/不可用 |
| `verified_at` | `date` | 核验时间 |
| `expires_at` | `date` | 时效到期 |

**设计规则：**所有关联对象使用稳定ID，不以标题或昵称作为主键；删除采用软删除；关键状态变化写入审计日志；隐私字段单独加密并限制访问。

## KB-FULL-2517DAE502FE｜4.11 信号表 signal

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 4.11 信号表 signal
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3264
- 3280
platforms:
- platform_agnostic
stages:
- automation_workflow
- user_research
- topic_planning
content_type: schema
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- agent
- 竞品
- 热点
- 自动化
- 工作流
- 隐私
- 销售
- 评论
- 标题
is_reusable_template: false
```

**用途：**统一保存热点、用户问题、竞品动作和搜索趋势

| 字段 | 类型 | 说明 |
|---|---|---|
| `signal_id` | `string` | 主键 |
| `source` | `string` | 来源 |
| `signal_type` | `enum` | 热点/问题/评论/搜索词/竞品/销售反馈 |
| `raw_text` | `text` | 原始内容 |
| `captured_at` | `datetime` | 采集时间 |
| `relevance` | `number` | 相关性 |
| `urgency` | `number` | 时效性 |
| `evidence_level` | `enum` | 未核验/单源/多源/官方 |

**设计规则：**所有关联对象使用稳定ID，不以标题或昵称作为主键；删除采用软删除；关键状态变化写入审计日志；隐私字段单独加密并限制访问。

## KB-FULL-C9FAE94C39B6｜4.12 选题表 topic

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 4.12 选题表 topic
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3281
- 3300
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
- title_hook
content_type: schema
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- agent
- 选题
- 标题
- 自动化
- 工作流
- 隐私
- 线索
- 成交
- 发布
is_reusable_template: false
```

**用途：**管理选题生命周期和评分

| 字段 | 类型 | 说明 |
|---|---|---|
| `topic_id` | `string` | 主键 |
| `title` | `string` | 内部标题 |
| `source_signal_ids` | `relation[]` | 来源信号 |
| `persona_id` | `relation` | 目标用户 |
| `content_goal` | `enum` | 认知/认可/信任/线索/成交 |
| `novelty` | `number` | 新颖度 |
| `evidence_strength` | `number` | 证据强度 |
| `brand_fit` | `number` | 品牌匹配 |
| `production_cost` | `number` | 生产成本 |
| `priority` | `number` | 综合优先级 |
| `status` | `enum` | 候选/批准/制作/发布/淘汰 |

**设计规则：**所有关联对象使用稳定ID，不以标题或昵称作为主键；删除采用软删除；关键状态变化写入审计日志；隐私字段单独加密并限制访问。

## KB-FULL-51E15465C5E8｜4.13 内容表 content

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 4.13 内容表 content
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3301
- 3319
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- topic_planning
content_type: schema
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- agent
- 品牌声音
- 自动化
- 状态机
- 工作流
- 风险
- 隐私
- 选题
- 访谈
- 直播
- 标题
- 图文
is_reusable_template: false
```

**用途：**单一内容真源与版本管理

| 字段 | 类型 | 说明 |
|---|---|---|
| `content_id` | `string` | 主键 |
| `topic_id` | `relation` | 选题 |
| `master_format` | `enum` | 长文/长视频/直播/访谈/图文 |
| `master_copy` | `text` | 母稿 |
| `voice_profile_version` | `string` | 品牌声音版本 |
| `evidence_ids` | `relation[]` | 引用证据 |
| `risk_tags` | `enum[]` | 风险标签 |
| `status` | `enum` | 状态机 |
| `owner` | `user` | 负责人 |
| `version` | `integer` | 版本号 |

**设计规则：**所有关联对象使用稳定ID，不以标题或昵称作为主键；删除采用软删除；关键状态变化写入审计日志；隐私字段单独加密并限制访问。

## KB-FULL-EF782062C9C5｜4.14 平台版本表 content_variant

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 4.14 平台版本表 content_variant
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3320
- 3338
platforms:
- platform_agnostic
stages:
- automation_workflow
- title_hook
- script_copy
content_type: schema
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- agent
- 标题
- 自动化
- 工作流
- 隐私
- 正文
- 图文
- 发布
is_reusable_template: false
```

**用途：**管理一源多用和平台差异

| 字段 | 类型 | 说明 |
|---|---|---|
| `variant_id` | `string` | 主键 |
| `content_id` | `relation` | 母内容 |
| `platform` | `enum` | 平台 |
| `format` | `enum` | 图文/短视频/长视频/文章/动态 |
| `title` | `string` | 平台标题 |
| `body` | `text` | 正文 |
| `asset_ids` | `relation[]` | 素材 |
| `publish_time` | `datetime` | 计划时间 |
| `approval_status` | `enum` | 待审/通过/退回 |
| `platform_post_id` | `string` | 发布后ID |

**设计规则：**所有关联对象使用稳定ID，不以标题或昵称作为主键；删除采用软删除；关键状态变化写入审计日志；隐私字段单独加密并限制访问。

## KB-FULL-B61B72D42C7C｜4.15 素材表 asset

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 4.15 素材表 asset
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3339
- 3356
platforms:
- platform_agnostic
stages:
- automation_workflow
- editing_packaging
- title_hook
content_type: schema
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 标题
- 封面
- 字幕
is_reusable_template: false
```

**用途：**保存原始与衍生资产

| 字段 | 类型 | 说明 |
|---|---|---|
| `asset_id` | `string` | 主键 |
| `asset_type` | `enum` | 视频/音频/图片/字幕/封面/文档 |
| `storage_url` | `string` | 对象存储地址 |
| `checksum` | `string` | 校验值 |
| `rights_owner` | `string` | 权利人 |
| `usage_scope` | `enum` | 全平台/指定平台/内部/到期 |
| `transcript_id` | `relation` | 转写稿 |
| `derived_from` | `relation` | 来源素材 |
| `quality_score` | `number` | 技术质量 |

**设计规则：**所有关联对象使用稳定ID，不以标题或昵称作为主键；删除采用软删除；关键状态变化写入审计日志；隐私字段单独加密并限制访问。

## KB-FULL-EAA10AF097FE｜4.16 发布任务表 publish_job

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 4.16 发布任务表 publish_job
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3357
- 3374
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
- title_hook
content_type: schema
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 重试
- 发布
- 自动化
- 工作流
- api
- API
- 隐私
- 标题
is_reusable_template: false
```

**用途：**发布、重试、回滚和审计

| 字段 | 类型 | 说明 |
|---|---|---|
| `job_id` | `string` | 主键 |
| `variant_id` | `relation` | 平台版本 |
| `account_id` | `relation` | 账号 |
| `mode` | `enum` | API/调度/人工 |
| `scheduled_at` | `datetime` | 时间 |
| `attempt` | `integer` | 重试次数 |
| `status` | `enum` | 待执行/执行中/成功/失败/取消 |
| `error_code` | `string` | 错误码 |
| `response_snapshot` | `json` | 平台响应 |

**设计规则：**所有关联对象使用稳定ID，不以标题或昵称作为主键；删除采用软删除；关键状态变化写入审计日志；隐私字段单独加密并限制访问。

## KB-FULL-456E132FF49A｜4.19 指标表 metric_snapshot

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 4.19 指标表 metric_snapshot
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3413
- 3433
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
- analytics_review
content_type: schema
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 指标
- 自动化
- 工作流
- 隐私
- 线索
- 标题
- 成交
- 互动
is_reusable_template: false
```

**用途：**保存按内容、账号、平台、时间的指标快照

| 字段 | 类型 | 说明 |
|---|---|---|
| `snapshot_id` | `string` | 主键 |
| `entity_type` | `enum` | 内容/账号/活动/产品 |
| `entity_id` | `string` | 对象ID |
| `captured_at` | `datetime` | 采集时间 |
| `impressions` | `number` | 曝光 |
| `views` | `number` | 播放或阅读 |
| `engagements` | `number` | 互动 |
| `clicks` | `number` | 点击 |
| `leads` | `number` | 线索 |
| `orders` | `number` | 成交 |
| `revenue` | `number` | 收入 |
| `cost` | `number` | 成本 |

**设计规则：**所有关联对象使用稳定ID，不以标题或昵称作为主键；删除采用软删除；关键状态变化写入审计日志；隐私字段单独加密并限制访问。

## KB-FULL-C96EDF0857C2｜4.20 实验表 experiment

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 4.20 实验表 experiment
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3434
- 3453
platforms:
- platform_agnostic
stages:
- automation_workflow
- analytics_review
- title_hook
content_type: schema
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- agent
- 实验
- 自动化
- 工作流
- 隐私
- 标题
- 指标
is_reusable_template: false
```

**用途：**管理可验证的运营实验

| 字段 | 类型 | 说明 |
|---|---|---|
| `experiment_id` | `string` | 主键 |
| `hypothesis` | `text` | 假设 |
| `variable` | `string` | 唯一主变量 |
| `control` | `json` | 对照 |
| `variants` | `json[]` | 变体 |
| `start_at` | `datetime` | 开始 |
| `end_at` | `datetime` | 结束 |
| `success_metric` | `string` | 成功指标 |
| `min_sample` | `number` | 最小样本 |
| `result` | `enum` | 胜/负/无结论 |
| `learning` | `text` | 结论 |

**设计规则：**所有关联对象使用稳定ID，不以标题或昵称作为主键；删除采用软删除；关键状态变化写入审计日志；隐私字段单独加密并限制访问。

## KB-FULL-BBE07ABC5D49｜4.21 知识条目表 knowledge_item

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 4.21 知识条目表 knowledge_item
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3454
- 3473
platforms:
- platform_agnostic
stages:
- automation_workflow
- title_hook
- knowledge_governance
content_type: schema
evidence_labels:
- E1
- P1
- V1
- W1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- agent
- 标题
- 自动化
- 工作流
- rag
- W1
- V1
- P1
- E1
- 隐私
- 正文
- 切片
is_reusable_template: false
```

**用途：**用于RAG切片和时效管理

| 字段 | 类型 | 说明 |
|---|---|---|
| `knowledge_id` | `string` | 主键 |
| `title` | `string` | 知识标题 |
| `body` | `text` | 正文 |
| `source_label` | `enum` | P1/V1/W1/E1 |
| `source_ref` | `text` | 来源 |
| `topic_tags` | `enum[]` | 主题 |
| `platform_tags` | `enum[]` | 平台 |
| `valid_from` | `date` | 生效 |
| `review_at` | `date` | 复核 |
| `confidence` | `number` | 置信度 |
| `requires_verification` | `boolean` | 需否二次核验 |

**设计规则：**所有关联对象使用稳定ID，不以标题或昵称作为主键；删除采用软删除；关键状态变化写入审计日志；隐私字段单独加密并限制访问。

## KB-FULL-6C40C205FB00｜4.22 工作流运行表 workflow_run

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 4.22 工作流运行表 workflow_run
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3474
- 3492
platforms:
- platform_agnostic
stages:
- automation_workflow
- title_hook
- risk_compliance
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 工作流
- 自动化
- api
- agent
- API
- 隐私
- 标题
is_reusable_template: false
```

**用途：**监控自动化质量与成本

| 字段 | 类型 | 说明 |
|---|---|---|
| `run_id` | `string` | 主键 |
| `workflow_id` | `string` | 工作流 |
| `trigger_id` | `string` | 触发事件 |
| `started_at` | `datetime` | 开始 |
| `ended_at` | `datetime` | 结束 |
| `status` | `enum` | 成功/部分成功/失败/人工接管 |
| `model_cost` | `number` | 模型成本 |
| `api_cost` | `number` | 接口成本 |
| `human_minutes` | `number` | 人工分钟 |
| `error_class` | `enum` | 数据/模型/API/权限/平台/人工 |

**设计规则：**所有关联对象使用稳定ID，不以标题或昵称作为主键；删除采用软删除；关键状态变化写入审计日志；隐私字段单独加密并限制访问。

## KB-FULL-0EBDA2BB01FD｜5. 工作流设计规范

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 5. 工作流设计规范
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3493
- 3517
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 工作流
- 自动化
- WF-XXX
- L0-L3
is_reusable_template: false
```

每条自动化工作流都使用相同的工程模板，便于团队维护与Agent调用。

```yaml
workflow_spec:
  workflow_id: "WF-XXX"
  name: ""
  business_owner: ""
  technical_owner: ""
  objective: ""
  trigger: ""
  preconditions: []
  inputs_schema: {}
  steps: []
  human_gates: []
  outputs_schema: {}
  metrics: []
  retry_policy: ""
  rollback_policy: ""
  security_level: "L0-L3"
  dependencies: []
  version: ""
```

## KB-FULL-34EADBB9795B｜5.1 幂等性

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 5.1 幂等性
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3518
- 3525
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
- publishing_distribution
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 选题
- 线索
- 幂等
- 发布
is_reusable_template: false
```

同一事件重复进入时不得生成重复选题、重复发布或重复线索。建议使用：

```text
idempotency_key = source_system + source_object_id + event_type + version
```

## KB-FULL-6E308778D65E｜5.2 重试策略

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 5.2 重试策略
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3526
- 3533
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
content_type: schema
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 重试
- agent
- 自动化
- 工作流
- 发布
is_reusable_template: false
```

- 网络超时、平台5xx：指数退避，最多3次。
- 认证失效：不自动无限重试，立即通知管理员刷新授权。
- 数据校验失败：进入隔离队列，由人工修复。
- 模型输出不合Schema：自动重试1次并简化输入；仍失败则人工接管。
- 发布失败：保留媒体与请求快照，不重复上传可能产生重复内容的平台对象。

## KB-FULL-67563C990906｜5.3 可观测性

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 5.3 可观测性
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3534
- 3537
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 工作流
- 提示词版本
- agent
- 自动化
is_reusable_template: false
```

每次运行至少记录：工作流版本、触发来源、输入摘要、模型版本、提示词版本、输出ID、耗时、成本、失败节点、人工修改量和最终结果。

## KB-FULL-F922AA195281｜6. WF-001｜多源市场信号采集

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 6. WF-001｜多源市场信号采集
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3538
- 3545
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
- user_research
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- webhook
- agent
- 销售
- 业务目标
- 自动化
- 工作流
- 关键词
- WF-001
- 竞品
is_reusable_template: false
```

**业务目标：**把官方公告、行业新闻、用户问题、搜索词、销售反馈和竞品动作统一沉淀为可追踪信号。

**触发器：**每小时/每日定时；RSS或Webhook；人工提交。

**输入对象：**订阅源列表；平台允许获取的数据；销售与客服反馈；关键词与排除词。

## KB-FULL-BB323B168EBD｜6.1 逐步实施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 6.1 逐步实施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3546
- 3556
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
- title_hook
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 销售
- 选题
- 正文
- 标题
is_reusable_template: false
```

1. 从官方RSS、新闻源、搜索订阅、内部客服表和销售纪要获取新增项。
2. 标准化标题、正文、时间、来源和原链接标识。
3. 用哈希和语义相似度去重。
4. 识别信号类型、关联行业、相关人物、时间敏感度。
5. 检查是否为官方源、单一媒体或用户传闻。
6. 为高时效信号创建人工核验任务。
7. 写入signal表并关联项目。
8. 将高相关信号推送给选题Agent。

## KB-FULL-597433CCE27B｜6.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 6.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3557
- 3561
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 涉及突发事件、真人声誉或公共安全的信号必须人工核验。
- 非公开数据不得进入外部模型。

## KB-FULL-58C71F1F6B3D｜6.3 输出与数据回写

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 6.3 输出与数据回写
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3562
- 3567
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- signal记录。
- 高优先级提醒。
- 来源可信度标签。

## KB-FULL-C28DA65D1D3D｜6.4 核心指标

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 6.4 核心指标
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3568
- 3574
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
- conversion
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 自动化
- 工作流
- 选题
- 转化
- 指标
is_reusable_template: false
```

- 有效信号率。
- 重复率。
- 从信号到选题转化率。
- 误报率。

## KB-FULL-F2220B90BCD0｜6.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 6.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3575
- 3580
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: schema
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 来源不可访问时保留上次游标。
- 时间字段缺失时标为待核验。
- 大量重复时调整去重阈值。

## KB-FULL-F3F977B88C57｜6.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 6.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3581
- 3584
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- HR
- 销售
is_reusable_template: false
```

HR Agent项目监测“AI筛简历、校招、HR降本、面试作弊”等词，同时收集销售群中客户高频问题。

## KB-FULL-095A5ECEFFDB｜7.1 逐步实施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 7.1 逐步实施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3609
- 3620
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- topic_planning
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 风险
- 自动化
- 工作流
- 选题
- 互动
is_reusable_template: false
```

1. 对互动去除手机号、邮箱、姓名等直接标识。
2. 识别意图、情绪和问题类型。
3. 抽取用户原话中的任务、障碍、期望结果和反对意见。
4. 按语义聚类并生成簇名称。
5. 统计每个簇的数量、增长率、来源平台和关联内容。
6. 区分“内容问题”“产品问题”“服务问题”“风险投诉”。
7. 将可用于内容的簇写入选题候选。
8. 将产品问题推给产品负责人。
9. 将高风险投诉直接人工处理。

## KB-FULL-9CDDEE0029E0｜7.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 7.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3621
- 3625
platforms:
- platform_agnostic
stages:
- automation_workflow
- engagement
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 回复
is_reusable_template: false
```

- 负面投诉不能由AI自动公开回复。
- 用户原话用于公开案例需取得许可或彻底匿名。

## KB-FULL-401A8C4287BD｜7.4 核心指标

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 7.4 核心指标
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3633
- 3639
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
- analytics_review
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 选题
- 指标
is_reusable_template: false
```

- 聚类纯度。
- 人工改标率。
- VOC到选题采用率。
- 投诉响应时长。

## KB-FULL-AC3155495A2D｜7.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 7.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3640
- 3645
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 样本过少时不生成趋势结论。
- 多语言混合时分语言处理。
- 讽刺与反问低置信时标记人工。

## KB-FULL-4E26B3BBBCA7｜7.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 7.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3646
- 3649
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 选题
is_reusable_template: false
```

系统发现“AI筛选会不会错杀候选人”一周内出现28次，自动生成证据型选题和FAQ更新任务。

## KB-FULL-D8E2CD2FF3BF｜8.1 逐步实施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 8.1 逐步实施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3674
- 3685
platforms:
- platform_agnostic
stages:
- automation_workflow
- user_research
- title_hook
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 竞品
- 发布时间
- 自动化
- 工作流
- 镜头
- 评论
- 栏目
- 标题
- 开头
- 定位
- 发布
- 互动
is_reusable_template: false
```

1. 确定研究目标，不做无边界抓取。
2. 通过公开页面或官方数据获取允许的样本。
3. 记录标题、形式、发布时间、主题、互动和可见CTA。
4. 只保存必要摘要与链接标识，避免大段复制。
5. 分析开头、冲突、证据、叙事、镜头和评论区问题。
6. 识别竞品稳定栏目、目标用户与产品连接。
7. 生成“可借鉴机制”和“不可复制资产”。
8. 与本品牌定位比较，提出差异化空位。
9. 写入竞品研究库并设置复核日期。

## KB-FULL-F9645EF9C569｜8.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 8.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3686
- 3690
platforms:
- platform_agnostic
stages:
- automation_workflow
- user_research
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 竞品
- 禁止
is_reusable_template: false
```

- 不使用绕过登录或反爬的手段。
- 禁止将竞品内容直接改写成我方内容。

## KB-FULL-57DDD0D20E59｜8.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 8.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3704
- 3709
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
- engagement
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 热点
- 互动
is_reusable_template: false
```

- 数据不可得时用人工样本。
- 互动量不可比时只做定性。
- 热点内容不代表长期策略，单独标记。

## KB-FULL-E7454B530BBE｜8.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 8.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3710
- 3713
platforms:
- platform_agnostic
stages:
- automation_workflow
- analytics_review
- account_positioning
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 定位
- 复盘
is_reusable_template: false
```

研究招聘工具账号时，将“产品演示、HR焦虑、案例复盘、行业观点”分开，不用单条爆款代表整体定位。

## KB-FULL-2AAC10F79C96｜9.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 9.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3751
- 3755
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 选题
- 自动化
- 工作流
is_reusable_template: false
```

- AI不得单独批准选题。
- 高争议选题需要负责人确认立场和证据。

## KB-FULL-3005AB76C14C｜9.3 输出与数据回写

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 9.3 输出与数据回写
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3756
- 3762
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- topic记录。
- 评分解释。
- 所需证据清单。
- 建议形式。

## KB-FULL-091E97439110｜9.4 核心指标

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 9.4 核心指标
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3763
- 3769
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
- publishing_distribution
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 选题
- 指标
- 发布
is_reusable_template: false
```

- 选题批准率。
- 生产后取消率。
- 发布后中位表现。
- 人工改写程度。

## KB-FULL-FE19C28DF863｜9.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 9.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3770
- 3775
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 选题
- 热点
is_reusable_template: false
```

- 选题过宽时拆分问题。
- 只有热点无品牌连接时降分。
- 只有产品卖点无用户问题时退回。

## KB-FULL-DD40764EA332｜9.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 9.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3776
- 3779
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

“AI会取代HR吗”被拆成职业焦虑叙事、岗位任务拆解、工具边界案例和管理决策四种机制。

## KB-FULL-BDC7421EFD44｜10. WF-005｜周/月内容策划会自动准备

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 10. WF-005｜周/月内容策划会自动准备
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3796
- 3803
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
- interview_shooting
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 业务目标
- 自动化
- 工作流
- WF-005
- 选题
- 拍摄
is_reusable_template: false
```

**业务目标：**自动生成有数据、有证据、有资源约束的策划会材料。

**触发器：**每周四或每月倒数第三个工作日。

**输入对象：**候选选题；历史表现；库存素材；拍摄日程；业务活动；产品库存/产能。

## KB-FULL-4D351E4882EE｜10.1 逐步实施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 10.1 逐步实施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3804
- 3816
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
- risk_compliance
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 选题
- 自动化
- 工作流
- 风险
- 转化
- 漏斗
- 拍摄
is_reusable_template: false
```

1. 汇总待选题并按目标分组。
2. 展示上周期内容漏斗和异常。
3. 识别表现好的结构与需要停止的模式。
4. 检查拍摄资源、IP时间和素材库存。
5. 生成下周期建议配比：流量、权威、信任、转化。
6. 为每个选题列出证据、形式、负责人、截止时间和风险。
7. 自动生成会议议程与待决策问题。
8. 会议结束后解析纪要并回写批准、驳回和修改项。
9. 创建任务与提醒。
10. 冻结已批准的本周版本，变更需记录原因。

## KB-FULL-32A37375183F｜10.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 10.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3817
- 3821
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 业务负责人确认目标配比。
- 内容负责人确认产能和质量。

## KB-FULL-4CBFC372848A｜10.4 核心指标

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 10.4 核心指标
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3829
- 3835
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
- analytics_review
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 选题
- 指标
is_reusable_template: false
```

- 按时交付率。
- 临时插单比例。
- 选题变更率。
- 产能偏差。

## KB-FULL-5A74E2EA5776｜10.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 10.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3836
- 3841
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
content_type: sop
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- agent
- 自动化
- 工作流
- 选题
- 热点
is_reusable_template: false
```

- 数据不完整时标出空缺，不伪造结论。
- 紧急热点走单独快速通道。
- 资源冲突时自动给出替代选题。

## KB-FULL-602BA9932EA8｜10.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 10.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3842
- 3845
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 销售
is_reusable_template: false
```

月度活动期自动提高案例与产品解释内容比例，但保留至少一半非销售内容以维持信任。

## KB-FULL-7DA64C0BB8F2｜11. WF-006｜采访与会议转写知识化

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 11. WF-006｜采访与会议转写知识化
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3862
- 3869
platforms:
- platform_agnostic
stages:
- automation_workflow
- interview_shooting
- topic_planning
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 采访
- 业务目标
- 自动化
- 工作流
- WF-006
- 选题
- 直播
- 检索
is_reusable_template: false
```

**业务目标：**把采访、直播、播客和会议转成可检索事实、故事、观点、选题和行动项。

**触发器：**音视频上传完成。

**输入对象：**原始音视频；参与者；主题；授权范围；已知问题清单。

## KB-FULL-84CC3E3ACD59｜11.1 逐步实施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 11.1 逐步实施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3870
- 3882
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
- knowledge_governance
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 自动化
- 工作流
- 选题
- 切片
is_reusable_template: false
```

1. 生成文件校验值并备份原始素材。
2. 转写并保留时间戳和说话人。
3. 标记低置信段落。
4. 抽取人物经历、事件、冲突、数字、观点、案例和产品信息。
5. 将主张与证据分开，数字进入待核验列表。
6. 识别适合短视频的高密度片段。
7. 生成追问缺口和补采清单。
8. 建立内容切片与原始时间码映射。
9. 经人工确认后写入人物档案、证据库和选题池。
10. 敏感信息设置访问权限。

## KB-FULL-11838B7E5165｜11.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 11.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3883
- 3887
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- business_strategy
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- 隐私
- 商业
is_reusable_template: false
```

- 涉及第三方隐私、客户数据和未公开商业信息必须人工处理。
- 转写不能替代原始文件。

## KB-FULL-C14F9A31FE5E｜11.3 输出与数据回写

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 11.3 输出与数据回写
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3888
- 3895
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 切片
is_reusable_template: false
```

- 带时间戳转写稿。
- 知识条目。
- 切片清单。
- 待核验项。
- 补采问题。

## KB-FULL-D8FB1E53B0B5｜11.4 核心指标

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 11.4 核心指标
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3896
- 3902
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- analytics_review
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 指标
- 切片
is_reusable_template: false
```

- 说话人准确率。
- 数字核验通过率。
- 可用切片数量。
- 人工校对时间。

## KB-FULL-6E1FF2A0F974｜11.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 11.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3903
- 3908
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 收音差时不强行补词。
- 多人重叠语音标记不确定。
- 专有名词用词典二次校正。

## KB-FULL-D0EC01EA03A0｜11.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 11.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3909
- 3912
platforms:
- platform_agnostic
stages:
- automation_workflow
- interview_shooting
content_type: case
evidence_labels:
- P1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- P1
- 采访
- 访谈
is_reusable_template: false
```

一次60分钟访谈可产出长文母稿、5—8条短内容、FAQ和下次采访问题，这与PDF的内容再利用思路一致。[P1]

## KB-FULL-57261B31D37C｜12.1 逐步实施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 12.1 逐步实施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3937
- 3949
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- topic_planning
content_type: template
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- rag
- 选题
- 检索
- 标题
- 审核
is_reusable_template: false
```

1. 读取选题目标和用户阶段。
2. 从RAG只检索相关证据与品牌示例。
3. 先生成3种结构，不直接写全文。
4. 人工选择或修改结构。
5. 按结构生成分段草稿并引用证据ID。
6. 检查每个关键主张是否有来源。
7. 插入真实经历、失败、数字、矛盾和具体人物，但遵守授权。
8. 删除空洞术语、模板化转折和无法证明的承诺。
9. 生成标题候选、摘要和CTA。
10. 写入内容表并进入事实审核。

## KB-FULL-4284097F5204｜12.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 12.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3950
- 3954
platforms:
- platform_agnostic
stages:
- automation_workflow
- script_copy
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 正文
is_reusable_template: false
```

- 母稿必须人工改写个人观点部分。
- 没有证据的数字不能进入正文。

## KB-FULL-2C830B995CEF｜12.4 核心指标

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 12.4 核心指标
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3962
- 3968
platforms:
- platform_agnostic
stages:
- automation_workflow
- analytics_review
- account_positioning
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 品牌声音
- 自动化
- 工作流
- 指标
is_reusable_template: false
```

- 人工保留率。
- 事实问题数。
- 品牌声音评分。
- 从批准到初稿时长。

## KB-FULL-D1939CF5BD84｜12.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 12.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3969
- 3974
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 检索
is_reusable_template: false
```

- 检索不到证据时停止生成对应段落。
- 观点冲突时并列呈现并请求决策。
- 长度超限时按段落压缩。

## KB-FULL-432315D6209E｜12.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 12.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3975
- 3978
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
content_type: case
evidence_labels:
- P1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- P1
- 审核
is_reusable_template: false
```

“AI写初稿+作者改稿”采用PDF中的人机分工原则：AI负责结构与初稿，人负责洞察、案例和最终审核。[P1]

## KB-FULL-0247197A6A8C｜13.1 逐步实施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 13.1 逐步实施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4003
- 4015
platforms:
- platform_agnostic
stages:
- automation_workflow
- title_hook
- script_copy
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 拍摄
- 开头
- 自动化
- 工作流
- B-
- 需求
- 脚本
- 正文
- 字幕
- 合规
is_reusable_template: false
```

1. 确定单条视频唯一核心结论。
2. 选择开头机制：冲突、结果、问题、反常识、现场。
3. 按口语节奏拆成句组。
4. 在每个句组标注证据、情绪和画面。
5. 生成A-roll、B-roll、屏录、字幕和音效需求。
6. 设计可删减段，保证超时时能压缩。
7. 生成三个不同开头变量，正文保持一致用于测试。
8. 加入平台合规与禁用词检查。
9. 输出拍摄顺序而非成片顺序。
10. 拍摄后根据实际素材更新脚本版本。

## KB-FULL-249D7394D17B｜13.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 13.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4016
- 4020
platforms:
- platform_agnostic
stages:
- automation_workflow
- script_copy
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 口播
is_reusable_template: false
```

- 真人口播必须由本人确认。
- 涉及客户案例需检查授权。

## KB-FULL-303755D83212｜13.4 核心指标

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 13.4 核心指标
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4029
- 4035
platforms:
- platform_agnostic
stages:
- automation_workflow
- title_hook
- script_copy
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 前3秒
- 脚本
- 指标
- 拍摄
is_reusable_template: false
```

- 拍摄一次通过率。
- 成片可用率。
- 前3秒留存。
- 脚本到成片偏差。

## KB-FULL-8DF36CF73E27｜13.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 13.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4036
- 4041
platforms:
- platform_agnostic
stages:
- automation_workflow
- interview_shooting
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 采访
is_reusable_template: false
```

- IP不擅长背稿时改采访式提问。
- 场景不足时用屏录与图表。
- 证据复杂时拆成系列。

## KB-FULL-A75241871121｜13.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 13.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4042
- 4045
platforms:
- platform_agnostic
stages:
- automation_workflow
- script_copy
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 口播
is_reusable_template: false
```

招聘产品演示视频把“上传简历—解析—推荐依据—AI面试—报告”拆成可视化步骤，不用连续口播堆功能。

## KB-FULL-07126B25F2F4｜14. WF-009｜一源多用内容再生产

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 14. WF-009｜一源多用内容再生产
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4062
- 4069
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- business_strategy
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 业务目标
- 自动化
- 工作流
- WF-009
- 审核
is_reusable_template: false
```

**业务目标：**从一个经过验证的母内容生成多平台版本，同时保持语境差异和去重。

**触发器：**母内容通过审核。

**输入对象：**母内容；平台清单；平台语气规则；历史重复度；素材。

## KB-FULL-77A058EFDBDC｜14.1 逐步实施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 14.1 逐步实施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4070
- 4081
platforms:
- platform_agnostic
stages:
- automation_workflow
- title_hook
- script_copy
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- CTA
- 直播
- 标题
- 开头
- 字幕
- 图文
is_reusable_template: false
```

1. 识别母内容中的观点、故事、步骤、案例、数字和FAQ。
2. 建立内容树：长文、短视频、图文、问答、邮件、直播提纲。
3. 为每个平台重新选择核心价值，不直接等长改写。
4. 按平台调整标题、开头、段落、CTA、画幅和字幕。
5. 控制跨账号重复：更换切入、叙事顺序、案例或形式。
6. 保留主张和证据一致，避免平台版本事实漂移。
7. 生成平台版本并附差异说明。
8. 通过语义相似度与人工抽检。
9. 进入各平台审批和排期。

## KB-FULL-2F94C76C9F8F｜14.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 14.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4082
- 4086
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 审核
is_reusable_template: false
```

- 平台版本不能新增未经审核的承诺。
- 不允许为了去重扭曲原意。

## KB-FULL-6EE7E7FB5607｜14.4 核心指标

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 14.4 核心指标
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4094
- 4100
platforms:
- platform_agnostic
stages:
- automation_workflow
- analytics_review
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 指标
is_reusable_template: false
```

- 单母内容衍生数。
- 平台适配修改量。
- 跨平台表现。
- 重复投诉或降权信号。

## KB-FULL-BD61773D9FE8｜14.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 14.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4101
- 4106
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 发布
is_reusable_template: false
```

- 平台不适合该主题时不强行发布。
- 篇幅不足时增加原生案例而非填充。
- 画面比例不符时重新构图。

## KB-FULL-EC16CCFDC063｜14.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 14.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4107
- 4110
platforms:
- platform_agnostic
stages:
- automation_workflow
- live_streaming
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 直播
is_reusable_template: false
```

60分钟直播转为1篇长文、6条短视频、10条问答和1封邮件，但每个平台只选择最匹配的子主题。

## KB-FULL-AB8099F01CBB｜15.1 逐步实施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 15.1 逐步实施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4135
- 4147
platforms:
- platform_agnostic
stages:
- automation_workflow
- title_hook
- script_copy
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 标题
- 自动化
- 工作流
- 风险
- 矩阵
- 正文
- 封面
- 实验
- 发布
is_reusable_template: false
```

1. 抽取结果、冲突、对象、时间、数字和风险。
2. 生成不同机制标题，不做简单同义替换。
3. 检查标题与正文承诺一致。
4. 避免夸大、恐吓、绝对化和虚假稀缺。
5. 为封面生成信息层级：主句、辅句、主体、对比。
6. 从素材库选择清晰人像、产品界面或场景。
7. 输出变量矩阵：只改变一个主变量。
8. 人工选择2—3个版本。
9. 建立实验ID并关联发布任务。
10. 达到样本后自动分析但不提前下结论。

## KB-FULL-BE376DFB5951｜15.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 15.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4148
- 4152
platforms:
- platform_agnostic
stages:
- automation_workflow
- editing_packaging
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 封面
is_reusable_template: false
```

- 涉及收益、就业、健康等结果不得使用无证据保证。
- 封面不得误导或使用无授权人物。

## KB-FULL-48EBF26DC5F5｜15.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 15.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4167
- 4172
platforms:
- platform_agnostic
stages:
- automation_workflow
- analytics_review
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 实验
is_reusable_template: false
```

- 点击高停留低视为承诺不匹配。
- 多个变量同时变化则实验无效。
- 样本不足标记无结论。

## KB-FULL-1F6166A9F758｜15.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 15.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4173
- 4176
platforms:
- platform_agnostic
stages:
- automation_workflow
- title_hook
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 开头
is_reusable_template: false
```

同一内容测试“HR会被AI替代吗”与“我把HR一天的工作拆给5个Agent”，只改变开头承诺。

## KB-FULL-BA36FB0EDBB5｜16.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 16.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4214
- 4218
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 审核
is_reusable_template: false
```

- L3内容双人审核。
- 无法核验的关键主张必须删除或改为明确观点。

## KB-FULL-CD5781F400EA｜16.4 核心指标

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 16.4 核心指标
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4226
- 4232
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- publishing_distribution
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 风险
- 指标
- 审核
- 发布
is_reusable_template: false
```

- 发布后事实更正数。
- 高风险拦截率。
- 误报率。
- 审核时长。

## KB-FULL-D3B6A16FD7C2｜16.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 16.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4233
- 4238
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- 版权
is_reusable_template: false
```

- 官方资料冲突时以最新版本为准并记录冲突。
- 网页不可访问时不把旧缓存当当前事实。
- 版权不明素材直接隔离。

## KB-FULL-334E4A244DA8｜16.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 16.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4239
- 4242
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: case
evidence_labels:
- P1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 自动化
- 工作流
- P1
is_reusable_template: false
```

PDF中的工具价格、平台政策和收入案例仅作为作者经验口径，不应在2026年后长期作为当前标准。[P1]

## KB-FULL-8E7E1274BB1F｜17. WF-012｜人工审核与版本回写

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 17. WF-012｜人工审核与版本回写
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4259
- 4266
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- business_strategy
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 品牌声音
- 人工审核
- 业务目标
- 自动化
- 工作流
- WF-012
- 审核
is_reusable_template: false
```

**业务目标：**让人类修改成为知识资产，而不是一次性编辑。

**触发器：**质检通过后进入人审。

**输入对象：**草稿；质检报告；品牌声音规则；历史优秀样本。

## KB-FULL-CB148D4DFBAF｜17.1 逐步实施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 17.1 逐步实施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4267
- 4278
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- publishing_distribution
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 品牌声音
- 自动化
- 工作流
- 风险
- 审核
- 发布
is_reusable_template: false
```

1. 把审核任务分配给内容负责人。
2. 展示关键差异、证据和风险，而非只展示全文。
3. 记录逐段修改、拒绝原因和新增证据。
4. 区分事实修改、语气修改、策略修改和个人偏好。
5. 通过后生成新版本并锁定。
6. 将高频修改模式聚合为品牌规则候选。
7. 每月由负责人批准是否更新提示词和品牌声音。
8. 保留模型原稿与最终稿用于评测。
9. 发布任务只读取已批准版本。

## KB-FULL-5EB956220E4F｜17.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 17.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4279
- 4283
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 自动化
- agent
- 工作流
- 风险
- 审核
is_reusable_template: false
```

- 审核人不能同时审批自己配置的高风险自动化。
- 重大品牌规则变化需负责人批准。

## KB-FULL-D441BB563E33｜17.4 核心指标

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 17.4 核心指标
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4291
- 4297
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- publishing_distribution
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 指标
- 审核
- 发布
is_reusable_template: false
```

- 人工修改率。
- 重复修改类型。
- 审核SLA。
- 发布后返工率。

## KB-FULL-DADEBB0F78B8｜17.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 17.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4298
- 4303
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- publishing_distribution
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 审核
- 发布
is_reusable_template: false
```

- 审核超时自动提醒但不越权发布。
- 多人意见冲突时升级业务负责人。
- 版本冲突采用合并而非覆盖。

## KB-FULL-508748785FC2｜17.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 17.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4304
- 4307
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

负责人多次删除“赋能、颠覆、全链路”等空洞词，系统将其加入禁用词候选而非每次重新修改。

## KB-FULL-00C61ADFA119｜18.1 逐步实施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 18.1 逐步实施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4332
- 4344
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
- engagement
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 发布
- webhook
- api
- agent
- 发布时间
- 自动化
- 工作流
- 重试
- 幂等
- 互动
is_reusable_template: false
```

1. 验证账号授权、权限、配额和内容状态。
2. 检查媒体格式、比例、大小、时长和公开范围。
3. 生成幂等键，确认未发布。
4. 根据平台选择官方API、Buffer或人工发布包。
5. API模式先上传媒体，再创建内容并保存平台ID。
6. 需要异步处理的平台轮询状态或接收Webhook。
7. 失败按错误类型重试或转人工。
8. 成功后写入发布时间、ID和链接标识。
9. 启动数据采集和互动监控。
10. 发布后关键字段不得直接覆盖，修改需新任务。

## KB-FULL-180B76DD1C80｜18.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 18.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4345
- 4349
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 发布
- 自动化
- 工作流
is_reusable_template: false
```

- 敏感内容不允许无人值守定时发布。
- 新账号前若干次发布建议人工确认。

## KB-FULL-FB3CB3DB93FE｜18.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 18.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4364
- 4369
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 重试
- 审核
is_reusable_template: false
```

- 授权过期立即暂停同账号队列。
- 媒体处理失败转码后重试一次。
- 平台审核中不得重复提交。

## KB-FULL-E9CC0FEEE1A2｜18.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 18.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4370
- 4373
platforms:
- douyin
- bilibili
- tiktok
- youtube
stages:
- automation_workflow
- risk_compliance
content_type: case
evidence_labels:
- W1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- youtube
- tiktok
- agent
- 自动化
- 工作流
- api
- W1
- 抖音
- 审核
- b站
is_reusable_template: false
```

YouTube可通过官方Data API上传视频并设置元数据；TikTok、抖音、B站需按各自授权和审核能力接入。[W1]

## KB-FULL-188D0A6F72D8｜19.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 19.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4411
- 4415
platforms:
- platform_agnostic
stages:
- automation_workflow
- engagement
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 舆情
is_reusable_template: false
```

- 账号封禁、重大限流或舆情必须人工处理。
- 不自动尝试更换设备、IP等规避行为。

## KB-FULL-6D0BF906D707｜19.4 核心指标

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 19.4 核心指标
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4423
- 4429
platforms:
- platform_agnostic
stages:
- automation_workflow
- analytics_review
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 指标
is_reusable_template: false
```

- 平均发现时间。
- 平均恢复时间。
- 重复事故率。
- 误报警率。

## KB-FULL-755CF6F10B65｜19.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 19.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4430
- 4435
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 平台接口暂时不可用时区分平台故障和账号故障。
- 状态未知时不判定成功。
- 异常删除保留本地证据。

## KB-FULL-82C394A5457A｜19.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 19.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4436
- 4439
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 自动化
- 工作流
- 发布
is_reusable_template: false
```

连续三次发布返回权限错误，系统暂停账号队列并提醒刷新Token，而非继续消耗调用。

## KB-FULL-E6812E3204AD｜20.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 20.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4477
- 4481
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- engagement
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 风险
- 回复
is_reusable_template: false
```

- 默认只草拟，不自动发送；只有低风险标准问答可配置自动回复。
- 不得模拟真人情感欺骗用户。

## KB-FULL-FB9701900899｜20.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 20.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4496
- 4501
platforms:
- platform_agnostic
stages:
- automation_workflow
- engagement
- conversion
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 评论
- 线索
is_reusable_template: false
```

- 上下文不足时先提澄清问题。
- 讽刺和隐喻低置信转人工。
- 重复评论不重复创建线索。

## KB-FULL-CE61966E309F｜20.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 20.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4502
- 4505
platforms:
- platform_agnostic
stages:
- automation_workflow
- engagement
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 评论
- 回复
is_reusable_template: false
```

用户评论“筛选错了谁负责”，系统引用产品边界和人工复核机制，而不是回复“我们的准确率100%”。

## KB-FULL-C679F0D80BDC｜21. WF-016｜私信与客服分流

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 21. WF-016｜私信与客服分流
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4522
- 4529
platforms:
- platform_agnostic
stages:
- automation_workflow
- engagement
- conversion
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 业务目标
- 自动化
- 工作流
- WF-016
- FAQ
- 私信
- 咨询
is_reusable_template: false
```

**业务目标：**把标准问题、账户问题、购买咨询和情绪投诉分流，减少人工重复。

**触发器：**官方渠道收到新消息。

**输入对象：**消息文本；用户同意范围；订单或账户状态；FAQ；服务SLA。

## KB-FULL-3CC1892CD22F｜21.1 逐步实施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 21.1 逐步实施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4530
- 4542
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- engagement
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 自动化
- agent
- 回复
- 知识库
- 工作流
- 检索
is_reusable_template: false
```

1. 验证渠道是否允许自动化处理。
2. 脱敏后识别意图和紧急度。
3. 标准FAQ从知识库检索并生成回答。
4. 付款、退款、账户问题只提供流程，不自动做不可逆决定。
5. 复杂或情绪性问题立即转人工。
6. 为人工坐席生成对话摘要、用户历史和建议。
7. 记录回复、解决状态和满意度。
8. 未解决问题在SLA前提醒。
9. 高频新问题进入FAQ更新。
10. 每天抽检自动回复。

## KB-FULL-5A60DA3F77E9｜21.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 21.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4543
- 4547
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- business_strategy
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- 隐私
- 合同
is_reusable_template: false
```

- 退款、封禁、合同、隐私必须人工确认。
- 不得将敏感对话用于公开内容。

## KB-FULL-F3CCCA110ACE｜21.4 核心指标

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 21.4 核心指标
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4555
- 4562
platforms:
- platform_agnostic
stages:
- automation_workflow
- engagement
- analytics_review
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 指标
- 回复
is_reusable_template: false
```

- 自动解决率。
- 转人工率。
- 平均解决时长。
- 满意度。
- 错误回复率。

## KB-FULL-B5300D974479｜21.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 21.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4563
- 4568
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
content_type: template
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 知识库
- 工作流
is_reusable_template: false
```

- 知识库无答案时明确不知道并转人工。
- 用户身份无法验证时不披露账户信息。
- 模型超时使用固定安全模板。

## KB-FULL-968DBDAF3B22｜21.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 21.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4569
- 4572
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: case
evidence_labels:
- P1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 自动化
- agent
- 工作流
- P1
is_reusable_template: false
```

PDF案例中客服自动化可覆盖大量标准询问，但异常和情感问题由人处理；系统应保留这一边界。[P1]

## KB-FULL-767017ED9F19｜22.1 逐步实施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 22.1 逐步实施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4597
- 4609
platforms:
- platform_agnostic
stages:
- automation_workflow
- engagement
- user_research
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 互动
- 自动化
- 工作流
- crm
- MQL
- 需求
- 线索
- 归因
is_reusable_template: false
```

1. 从互动中抽取需求、角色、公司、时间和预算信号。
2. 不确定信息保持空值，不推断敏感属性。
3. 计算匹配度、紧急度、决策权和互动深度。
4. 按规则分为培育、MQL、SQL或不合格。
5. 创建CRM记录并保存来源内容、平台和活动。
6. 按地区、行业或产品分配跟进人。
7. 发送内部提醒，不自动对外群发。
8. 跟进结果回写线索和内容归因。
9. 流失原因进入产品和内容反馈。
10. 定期清理无合法保留依据的数据。

## KB-FULL-215287DC1F25｜22.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 22.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4610
- 4614
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 销售
is_reusable_template: false
```

- 用户未主动提供的信息不得通过外部搜索补齐。
- 自动评分只辅助销售，不替代公平决策。

## KB-FULL-25B15D809BA9｜22.4 核心指标

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 22.4 核心指标
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4622
- 4629
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
- analytics_review
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 线索
- 指标
- 成交
is_reusable_template: false
```

- 线索响应时间。
- MQL到SQL率。
- 成交率。
- 来源内容贡献。
- 误判率。

## KB-FULL-E3AFC3383D83｜22.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 22.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4630
- 4635
platforms:
- platform_agnostic
stages:
- automation_workflow
- engagement
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 自动化
- 工作流
- api
- 私信
is_reusable_template: false
```

- 重复用户合并记录。
- 来源丢失时标记未知。
- 不支持私信API的平台只创建人工待办。

## KB-FULL-EF12D764956A｜22.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 22.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4636
- 4639
platforms:
- platform_agnostic
stages:
- automation_workflow
- user_research
- conversion
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 需求
- 销售
is_reusable_template: false
```

“想试用闪电筛，团队50人”评分高于“这个看起来不错”，但仍由销售确认真实需求。

## KB-FULL-C59FBF912377｜23.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 23.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4677
- 4681
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 价格、优惠、库存和承诺由业务负责人确认。
- 重大活动必须彩排。

## KB-FULL-777459C1F088｜23.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 23.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4696
- 4701
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
- script_copy
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 风险
- 脚本
- 热点
is_reusable_template: false
```

- 讲师无法按脚本时改成提问卡。
- 演示系统不稳定时准备录屏。
- 高风险热点取消即兴回应。

## KB-FULL-67C635C987A4｜23.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 23.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4702
- 4705
platforms:
- platform_agnostic
stages:
- automation_workflow
- script_copy
- live_streaming
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 销售
- 脚本
- 直播
- 互动
is_reusable_template: false
```

直播脚本按知识段—互动—案例—产品连接循环，而不是连续销售。

## KB-FULL-716180B2D503｜24.1 逐步实施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 24.1 逐步实施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4730
- 4741
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- live_streaming
content_type: schema
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 风险
- 自动化
- 工作流
- 评论
- 看板
- 直播
- 检索
- 主播
is_reusable_template: false
```

1. 接收实时转写和允许获取的评论。
2. 识别高频问题、购买意向和风险问题。
3. 在后台看板显示前三个待回答问题。
4. 提示当前模块剩余时间和下一个节点。
5. 检索证据、案例或产品字段供主播参考。
6. 风险问题只提示转人工或延后回答。
7. 记录精彩片段时间码和情绪峰值。
8. 直播结束生成摘要和待办。
9. 所有提示仅后台可见，由人决定是否使用。

## KB-FULL-24CCC6D2D7BA｜24.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 24.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4742
- 4746
platforms:
- platform_agnostic
stages:
- automation_workflow
- live_streaming
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 直播
is_reusable_template: false
```

- 不在直播中自动发言或承诺。
- 涉及具体个人情况不公开分析。

## KB-FULL-843B79E5BC01｜24.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 24.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4761
- 4766
platforms:
- platform_agnostic
stages:
- automation_workflow
- live_streaming
- engagement
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 评论
- 直播
is_reusable_template: false
```

- 转写延迟时降低频率。
- 评论量过大时只聚类。
- 系统故障时直播可独立继续。

## KB-FULL-61EC1E3DBD11｜24.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 24.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4767
- 4770
platforms:
- platform_agnostic
stages:
- automation_workflow
- live_streaming
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 主播
is_reusable_template: false
```

系统发现“能否免费试用”高频出现，提示主播在下一轮统一说明试用规则。

## KB-FULL-F6ECA6384D28｜25.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 25.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4808
- 4812
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- knowledge_governance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- 隐私
- 成交
- 切片
is_reusable_template: false
```

- 切片公开前检查用户隐私和过期承诺。
- 不得只根据成交额忽略退款和交付。

## KB-FULL-1452BB4C8581｜25.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 25.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4827
- 4832
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 音画不同步时人工修正。
- 活动信息过期时删除或加明确说明。
- 数据口径变化时不直接同比。

## KB-FULL-E5EDF2331A92｜25.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 25.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4833
- 4836
platforms:
- platform_agnostic
stages:
- automation_workflow
- live_streaming
- analytics_review
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 直播
- 复盘
is_reusable_template: false
```

一场直播拆出“HR常见误区、产品演示、用户问答、案例复盘”四类内容，而非机械每5分钟切一段。

## KB-FULL-04E729FCE734｜26. WF-021｜内容数据采集与统一口径

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 26. WF-021｜内容数据采集与统一口径
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4853
- 4860
platforms:
- platform_agnostic
stages:
- automation_workflow
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 指标
- 业务目标
- 自动化
- 工作流
- WF-021
- 漏斗
- 发布
is_reusable_template: false
```

**业务目标：**把不同平台的指标映射为统一漏斗，同时保留平台原始字段。

**触发器：**发布后1小时、24小时、7天、30天。

**输入对象：**平台内容ID；官方接口或导出数据；指标映射表；时区。

## KB-FULL-3DE7E2DD28A8｜26.1 逐步实施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 26.1 逐步实施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4861
- 4873
platforms:
- platform_agnostic
stages:
- automation_workflow
- analytics_review
- conversion
content_type: schema
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 指标
- agent
- 自动化
- 工作流
- 线索
- 成交
- 互动
is_reusable_template: false
```

1. 读取平台原始指标并保存快照。
2. 保留平台字段名和采集时间。
3. 映射到曝光、点击、消费、互动、关注、线索、成交。
4. 区分播放开始、有效播放、完播等不同定义。
5. 处理平台延迟和回补。
6. 用内容ID、账号ID和活动ID关联。
7. 计算派生指标但保存公式版本。
8. 异常零值与数据断流单独标记。
9. 不把不同平台的同名指标直接等同。
10. 写入metric_snapshot。

## KB-FULL-B5BF31691171｜26.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 26.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4874
- 4878
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 只有官方或授权数据进入核心经营报表。
- 估算数据必须明确标记。

## KB-FULL-A21CAD7390E6｜26.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 26.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4892
- 4897
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: schema
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 自动化
- 工作流
- api
is_reusable_template: false
```

- API限流时延迟采集。
- 字段废弃时更新映射版本。
- 历史数据不可补时保留缺口。

## KB-FULL-6552E01CC311｜26.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 26.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4898
- 4901
platforms:
- youtube
stages:
- automation_workflow
content_type: metric
evidence_labels:
- W1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- youtube
- agent
- 自动化
- 工作流
- W1
is_reusable_template: false
```

YouTube Shorts观看次数定义变化时，系统按生效日期保存不同公式，不强行重算旧数据。[W1]

## KB-FULL-3C3DE2F9635D｜27.1 逐步实施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 27.1 逐步实施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4926
- 4938
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
- conversion
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 发布时间
- 自动化
- 工作流
- 选题
- 线索
- 指标
- 成交
- 开头
- 实验
- 发布
- 互动
is_reusable_template: false
```

1. 检查数据完整性和口径版本。
2. 按内容目标选择对应指标。
3. 分解曝光—点击—消费—互动—关注—线索—成交。
4. 识别趋势、异常、结构性差异和样本不足。
5. 将表现与选题、开头、形式、账号、发布时间和CTA关联。
6. 生成“继续、停止、加强、验证”四类建议。
7. 每条建议附证据和置信度。
8. 只推荐1—3个下周期重点，避免任务泛滥。
9. 人工确认后创建实验和任务。
10. 把结论回写策略库。

## KB-FULL-A33F3A4F1448｜27.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 27.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4939
- 4943
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- AI建议不直接改预算或账号策略。
- 统计显著性不足时不得写成确定规律。

## KB-FULL-32C4F04EE421｜27.4 核心指标

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 27.4 核心指标
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4952
- 4958
platforms:
- platform_agnostic
stages:
- automation_workflow
- analytics_review
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 指标
is_reusable_template: false
```

- 报告阅读率。
- 建议采纳率。
- 重复问题关闭率。
- 预测准确度。

## KB-FULL-095DCAA15DF0｜27.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 27.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4959
- 4964
platforms:
- platform_agnostic
stages:
- automation_workflow
- analytics_review
- conversion
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 指标
- 成交
- 归因
is_reusable_template: false
```

- 成交归因缺失时只报告内容指标。
- 极端爆款不代表基线。
- 平台故障日排除或单列。

## KB-FULL-0290E1A400DE｜27.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 27.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4965
- 4968
platforms:
- platform_agnostic
stages:
- automation_workflow
- title_hook
- conversion
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 标题
- 自动化
- 工作流
- 线索
is_reusable_template: false
```

某标题点击高但线索低，系统建议检查用户匹配和CTA，而不是简单复制标题。

## KB-FULL-E3FB52B0BF1A｜28. WF-023｜异常检测与自动降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 28. WF-023｜异常检测与自动降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4985
- 4992
platforms:
- platform_agnostic
stages:
- automation_workflow
- engagement
- publishing_distribution
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 工作流
- agent
- 业务目标
- 自动化
- WF-023
- 评论
- 舆情
- 指标
- 发布
is_reusable_template: false
```

**业务目标：**发现数据、成本、发布、内容或舆情异常，并把系统切换到安全模式。

**触发器：**实时监控或每小时。

**输入对象：**工作流日志；平台状态；指标基线；成本预算；评论情绪。

## KB-FULL-0419B9FBBE47｜28.1 逐步实施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 28.1 逐步实施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4993
- 5005
platforms:
- platform_agnostic
stages:
- automation_workflow
- analytics_review
- risk_compliance
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 工作流
- agent
- 自动化
- 重试
- 线索
- 指标
- 复盘
- 危机
- 互动
is_reusable_template: false
```

1. 建立每类指标的正常区间和最小样本。
2. 检测连续失败、成本突增、互动异常、负面情绪、线索骤降。
3. 区分真实业务异常和数据采集异常。
4. 给异常分级：提示、限制、暂停、危机。
5. 低级异常自动重试或降低频率。
6. 中级异常暂停单条工作流。
7. 高级异常暂停相关账号或活动并通知负责人。
8. 生成事件时间线和受影响对象。
9. 修复后人工批准恢复。
10. 复盘根因并更新规则。

## KB-FULL-BB9C62CE3C96｜28.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 28.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5006
- 5010
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- publishing_distribution
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 自动化
- agent
- 工作流
- 发布
- 危机
is_reusable_template: false
```

- 自动化只能暂停和降级，不自动发布危机声明。
- 账号级暂停需通知业务负责人。

## KB-FULL-90E4A27E5ADA｜28.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 28.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5025
- 5030
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 发布
is_reusable_template: false
```

- 基线不足时使用保守阈值。
- 多个异常同时出现先保护数据和发布安全。
- 报警风暴时聚合事件。

## KB-FULL-D273963122C4｜28.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 28.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5031
- 5034
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 发布
is_reusable_template: false
```

模型调用成本突然增加5倍，系统暂停批量改写任务，但保留客服和发布监控。

## KB-FULL-062D348D7A65｜29. WF-024｜旧内容更新、再发布与衰减管理

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 29. WF-024｜旧内容更新、再发布与衰减管理
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5051
- 5058
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
- business_strategy
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 发布
- 业务目标
- 自动化
- 工作流
- WF-024
is_reusable_template: false
```

**业务目标：**识别可更新内容、过时内容和可复用资产，避免无脑重复发布。

**触发器：**每月或内容达到设定年龄。

**输入对象：**历史内容；表现；时效字段；证据到期；当前产品和平台规则。

## KB-FULL-3648861EA704｜29.1 逐步实施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 29.1 逐步实施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5059
- 5071
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
- publishing_distribution
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 转化
- 自动化
- 工作流
- 归档
- 发布
is_reusable_template: false
```

1. 按常青、时效、活动、案例和政策类分类。
2. 检查证据、数字、产品功能和平台规则是否过期。
3. 识别仍有搜索或转化价值的内容。
4. 决定更新、重剪、重写、合并、下架或归档。
5. 更新时保留变更说明和新证据。
6. 重新生成平台适配版本，不原样刷屏。
7. 对曾表现好但转化差的内容调整CTA。
8. 对错误或过期内容优先纠正。
9. 建立新旧内容关联。
10. 发布后比较增量效果。

## KB-FULL-183E0A904A7E｜29.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 29.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5072
- 5076
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 重大事实变化必须明确更正。
- 不能通过删除负面历史掩盖错误。

## KB-FULL-C0429A843B6D｜29.4 核心指标

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 29.4 核心指标
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5084
- 5090
platforms:
- platform_agnostic
stages:
- automation_workflow
- analytics_review
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 指标
is_reusable_template: false
```

- 常青内容贡献。
- 更新后增量。
- 过期内容发现率。
- 重复负反馈。

## KB-FULL-04A0A56D45FA｜29.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 29.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5091
- 5096
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 发布
- 自动化
- 工作流
is_reusable_template: false
```

- 无法确认时效时不再发布。
- 旧素材权利过期时替换。
- 平台不支持编辑时发布新版并标注。

## KB-FULL-A4F27642B838｜29.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 29.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5097
- 5100
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

一篇“2026工具栈价格”在季度复核时发现价格变化，转为“选型框架”并删除过时价格。

## KB-FULL-673EB4F388AA｜30. WF-025｜矩阵账号内容编排

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 30. WF-025｜矩阵账号内容编排
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5117
- 5124
platforms:
- platform_agnostic
stages:
- automation_workflow
- matrix_scaling
- business_strategy
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 矩阵
- agent
- 业务目标
- 自动化
- 工作流
- WF-025
- 编排
is_reusable_template: false
```

**业务目标：**在主账号模型验证后，管理不同账号角色、内容边界、排期、复用和资源冲突。

**触发器：**月度矩阵计划；主内容批准。

**输入对象：**矩阵拓扑；账号角色；用户细分；内容树；账号健康度；产能。

## KB-FULL-D67B406D96B6｜30.1 逐步实施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 30.1 逐步实施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5125
- 5137
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
- topic_planning
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 发布时间
- 自动化
- 工作流
- 禁止
- 矩阵
- 栏目
- 商业
- 发布
is_reusable_template: false
```

1. 确认矩阵启动条件：主号模型、商业闭环、产能和治理。
2. 为每个账号定义受众、承诺、栏目和禁止范围。
3. 母内容进入内容树后分配最适合账号。
4. 控制同平台账号的重复度和发布时间间隔。
5. 为账号增加独有案例、人物或地区语境。
6. 检查产品承接和客服能力。
7. 按账号健康度与资源优先级排期。
8. 失败账号不通过换壳规避处罚。
9. 每周评估账号贡献和内容互相蚕食。
10. 连续周期无战略价值的账号暂停或合并。

## KB-FULL-B96B85D24779｜30.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 30.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5138
- 5142
platforms:
- platform_agnostic
stages:
- automation_workflow
- matrix_scaling
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 矩阵
is_reusable_template: false
```

- 新增账号需负责人批准。
- 矩阵不能在主账号尚未验证时用来掩盖问题。

## KB-FULL-DB292B36013C｜30.4 核心指标

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 30.4 核心指标
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5150
- 5157
platforms:
- platform_agnostic
stages:
- automation_workflow
- matrix_scaling
- conversion
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 线索
- 矩阵
- 指标
is_reusable_template: false
```

- 矩阵增量覆盖。
- 账号间重叠。
- 单账号成本。
- 线索质量。
- 管理负担。

## KB-FULL-5162EEC16249｜30.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 30.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5158
- 5163
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- publishing_distribution
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 风险
- 发布
is_reusable_template: false
```

- 账号角色不清时停止扩张。
- 产能不足优先主号。
- 平台风险上升时收缩发布。

## KB-FULL-B078E97DB022｜30.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 30.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5164
- 5167
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

主号讲完整招聘决策，案例号只讲客户实践，求职者号讲面试准备，避免三个账号同时发同一产品演示。

## KB-FULL-BF50F706C807｜31. WF-026｜投放素材变量与小额测试

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 31. WF-026｜投放素材变量与小额测试
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5184
- 5191
platforms:
- platform_agnostic
stages:
- automation_workflow
- paid_growth
- conversion
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 业务目标
- 自动化
- 工作流
- WF-026
- 转化
- 投放
is_reusable_template: false
```

**业务目标：**把已验证的自然内容拆成可控变量，进行小额测试、止损和放大。

**触发器：**自然内容达到内部资格；活动开始。

**输入对象：**自然内容数据；目标人群；转化事件；素材变量；预算上限；承接产能。

## KB-FULL-DAB016D4A3FC｜31.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 31.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5205
- 5209
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 合规
is_reusable_template: false
```

- 预算调整超过阈值需负责人批准。
- 合规和落地页必须先审。

## KB-FULL-2F976BC98669｜31.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 31.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5226
- 5231
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
- analytics_review
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 线索
- 实验
is_reusable_template: false
```

- 数据回传断裂立即暂停。
- 线索便宜但质量差不判胜。
- 多个变量混用导致实验无效。

## KB-FULL-CC940543EA00｜31.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 31.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5232
- 5235
platforms:
- platform_agnostic
stages:
- automation_workflow
- title_hook
- script_copy
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 开头
- 自动化
- 工作流
- 正文
is_reusable_template: false
```

只测试“焦虑开头”与“效率结果开头”，正文、落地页和人群保持一致。

## KB-FULL-A87DD38CD00A｜32. WF-027｜知识库与提示词持续回写

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 32. WF-027｜知识库与提示词持续回写
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5252
- 5259
platforms:
- platform_agnostic
stages:
- automation_workflow
- analytics_review
- knowledge_governance
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 复盘
- 业务目标
- 自动化
- 知识库
- 工作流
- WF-027
- 检索
- 审核
- 实验
is_reusable_template: false
```

**业务目标：**把人工修改、用户反馈、数据结论和平台变化转为可检索的新知识。

**触发器：**周复盘、重大规则变化、提示词评测。

**输入对象：**审核差异；客服新问题；实验结果；官方文档更新；事故复盘。

## KB-FULL-B8DD996F959C｜32.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 32.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5273
- 5277
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 模型不能自行把推测写成正式知识。
- 外部资料优先官方来源。

## KB-FULL-475A09AEFC4C｜32.4 核心指标

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 32.4 核心指标
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5285
- 5291
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- analytics_review
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 检索
- 指标
is_reusable_template: false
```

- 知识采用率。
- 过期命中率。
- 检索准确率。
- 回归失败数。

## KB-FULL-E9F81332CCB1｜32.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 32.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5292
- 5297
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 来源不清不入库。
- 规则冲突并列保留并升级。
- 大规模更新先灰度。

## KB-FULL-45257D94612A｜32.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 32.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5298
- 5301
platforms:
- douyin
stages:
- automation_workflow
- risk_compliance
- knowledge_governance
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 自动化
- 知识库
- 工作流
- api
- 抖音
- 审核
is_reusable_template: false
```

负责人连续修正“抖音所有账号都能API直发”的错误，知识库更新为按应用类型、审核和授权能力核验。

## KB-FULL-C5B05C238521｜33. WF-028｜远程异步协作与跨时区交接

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 33. WF-028｜远程异步协作与跨时区交接
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5318
- 5325
platforms:
- platform_agnostic
stages:
- automation_workflow
- business_strategy
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 业务目标
- 一人公司
- 自动化
- 工作流
- WF-028
is_reusable_template: false
```

**业务目标：**让一人公司或分布式小团队减少实时会议，保证任务上下文完整。

**触发器：**任务状态变化；每日交接。

**输入对象：**任务；负责人时区；截止时间；当前进展；阻塞。

## KB-FULL-862905993E2B｜33.1 逐步实施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 33.1 逐步实施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5326
- 5338
platforms:
- platform_agnostic
stages:
- automation_workflow
- engagement
- analytics_review
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 评论
- 复盘
is_reusable_template: false
```

1. 为每个任务生成书面简报和验收标准。
2. 明确唯一负责人和审批人。
3. 自动计算各时区可用窗口。
4. 优先用录屏、文档和评论完成异步沟通。
5. 状态变化触发通知而非频繁询问。
6. 每日生成“完成、进行、阻塞、待决策”摘要。
7. 关键决策必须写入决策日志。
8. 紧急问题使用预定义升级通道。
9. 交接时附文件、版本和下一步。
10. 周期复盘会议数量和等待时间。

## KB-FULL-50F3537BB758｜33.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 33.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5339
- 5343
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 异步不等于无人负责。
- 涉及重大决策必须明确确认。

## KB-FULL-63A08DADA8A9｜33.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 33.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5358
- 5363
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 通知过多时合并。
- 时区配置错误时以用户确认时间为准。
- 没有负责人不允许进入执行。

## KB-FULL-432CA6A2FA0A｜33.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 33.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5364
- 5367
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: case
evidence_labels:
- P1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 工作流
- agent
- 自动化
- P1
is_reusable_template: false
```

PDF建议固定联络窗口、使用异步视频和详细书面记录；工作流把这些做成默认机制。[P1]

## KB-FULL-9718E4AA2C8A｜34. WF-029｜成本、配额与资源治理

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 34. WF-029｜成本、配额与资源治理
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5384
- 5391
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
- business_strategy
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- 自动化
- agent
- 业务目标
- api
- WF-029
- 发布
is_reusable_template: false
```

**业务目标：**控制模型、工作流、存储、发布和人工成本，避免自动化越跑越贵。

**触发器：**每日成本同步；达到预算阈值。

**输入对象：**模型用量；工作流运行；API配额；存储；人工工时；预算。

## KB-FULL-DABBA24C2B62｜34.1 逐步实施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 34.1 逐步实施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5392
- 5404
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 自动化
- 工作流
- agent
- 线索
- 成交
is_reusable_template: false
```

1. 按项目、工作流和内容归集成本。
2. 区分一次性建设和持续运行。
3. 计算每条内容、每个线索和每个成交的自动化成本。
4. 识别高调用低价值流程。
5. 对异步任务使用批处理或低成本模型。
6. 设置日、周、月预算和告警。
7. 接近上限时降级非关键任务。
8. 保留客服、监控和安全流程。
9. 每月评估工具重叠和闲置订阅。
10. 将节省的人工时间与质量变化同时报告。

## KB-FULL-7A3242194138｜34.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 34.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5405
- 5409
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 审核
is_reusable_template: false
```

- 不能为了省成本关闭安全和审核。
- 更换模型前必须回归评测。

## KB-FULL-8A3B7DA190A1｜34.4 核心指标

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 34.4 核心指标
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5417
- 5424
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
- analytics_review
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 失败重试
- 自动化
- 工作流
- 重试
- 线索
- 指标
is_reusable_template: false
```

- 单内容成本。
- 单线索成本。
- 模型失败重试成本。
- 人工节省时间。
- 质量变化。

## KB-FULL-1DACC327357F｜34.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 34.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5425
- 5430
platforms:
- platform_agnostic
stages:
- automation_workflow
- paid_growth
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- roi
is_reusable_template: false
```

- 成本数据缺失时不做精确ROI。
- 计费口径变化更新版本。
- 预算告警失败需备用渠道。

## KB-FULL-5324B7A221D6｜34.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 34.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5431
- 5434
platforms:
- platform_agnostic
stages:
- automation_workflow
- engagement
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 评论
- 回复
is_reusable_template: false
```

批量给历史内容打标签使用异步批处理，评论回复保留实时调用。

## KB-FULL-7659112E8408｜35.1 逐步实施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 35.1 逐步实施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5459
- 5471
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
- engagement
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 发布
- 自动化
- 工作流
- 评论
- 回复
is_reusable_template: false
```

1. 立即冻结相关发布和自动回复。
2. 保存内容、评论、请求、授权和修改日志。
3. 确认事件范围和是否仍在扩散。
4. 建立单一事实源和事件负责人。
5. 区分事实、未知、推测和外部说法。
6. 通知法务、平台、客户或管理者。
7. 只由授权人员发布回应。
8. 修复内容、权限或数据问题。
9. 记录用户补救和平台处理。
10. 事件结束后完成根因和流程改进。

## KB-FULL-B3225CF7B1DA｜35.2 人工闸门

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 35.2 人工闸门
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5472
- 5476
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 危机
is_reusable_template: false
```

- AI不得自动公开回应危机。
- 删除内容、承认责任或赔偿由授权人员决定。

## KB-FULL-8C80F18EA25F｜35.5 异常与降级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 35.5 异常与降级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5491
- 5496
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 信息不全先停止传播。
- 多方口径冲突以事件负责人为准。
- 日志缺失视为系统缺陷整改。

## KB-FULL-3F3AFE0D4274｜35.6 示例

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 35.6 示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5497
- 5500
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
- account_positioning
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 定位
- 发布
is_reusable_template: false
```

错误引用客户内部数据时，系统先暂停所有衍生版本，定位来源和发布范围，再由负责人联系客户。

## KB-FULL-1A62E0E26BB7｜36. 平台适配总则

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 36. 平台适配总则
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5517
- 5520
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 自动化
- agent
- 审核
- 工作流
- api
is_reusable_template: false
```

平台自动化必须以官方API、用户授权、开发者审核和平台政策为前提。一个平台“技术上可以发”不代表任何账号、任何应用、任何内容都能直发。系统必须为每个平台维护：权限、Scope、Token有效期、媒体限制、审核流程、状态查询、速率限制、人工回退和最近核验日期。

## KB-FULL-EFDBC87E4A2F｜36.1 微信公众号

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 36.1 微信公众号
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5530
- 5543
platforms:
- wechat_mp
- wechat_private
stages:
- automation_workflow
- publishing_distribution
- script_copy
content_type: platform_rule
evidence_labels:
- P1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 自动化
- 公众号
- 发布
- 微信公众号
- agent
- 私域
- 正文
- 工作流
- P1-P2
- 标题
- 封面
is_reusable_template: false
```

**适合场景：**公众号文章与私域沉淀。

**推荐自动化等级：**P1-P2。

**官方能力与接入策略：**优先通过官方草稿、素材与发布能力；若账号权限不足，生成草稿包并人工群发。

**发布输入：**文章标题、作者、摘要、正文HTML、封面、原文链接、留言设置。

**技术实施：**AppID/AppSecret仅放后端；Token缓存；图片先上传；正文样式需兼容；发布后保存媒体ID和任务ID。

**运营实施：**公众号适合深度文章、案例、方法论和私域承接。自动化重点是“素材入库—文章草稿—人工审校—草稿箱—发布—数据回写”，不应让模型直接群发。

## KB-FULL-AFB182206458｜标准发布步骤

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 标准发布步骤
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5544
- 5555
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
- title_hook
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 发布
- agent
- 自动化
- 知识库
- 工作流
- api
- 标题
- 指标
- 审核
- 互动
is_reusable_template: false
```

1. 检查账号授权、主体与Scope；
2. 检查内容版本已经批准；
3. 生成平台原生版本与媒体包；
4. 校验格式、大小、时长、比例、标题和声明；
5. 执行API发布、上传草稿或生成人工发布包；
6. 保存平台返回ID和状态；
7. 监控审核、公开和失败；
8. 采集指标与互动；
9. 将平台差异回写知识库。

## KB-FULL-4BF6C958B4D1｜36.6 TikTok

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 36.6 TikTok
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5660
- 5673
platforms:
- tiktok
stages:
- automation_workflow
- risk_compliance
- publishing_distribution
content_type: sop
evidence_labels:
- P1
- W1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- webhook
- 自动化
- 发布
- tiktok
- agent
- 审核
- 工作流
- api
- W1
- P1-P2
- 隐私
- 标题
- 商业
- 互动
is_reusable_template: false
```

**适合场景：**国际短视频与图片。

**推荐自动化等级：**P1-P2。

**官方能力与接入策略：**Content Posting API提供Direct Post和Upload draft；Direct Post需应用、Scope、用户授权与审核，未审核客户端发布可受可见性限制。[W1]

**发布输入：**创作者信息、视频/图片、标题、隐私、互动设置、商业声明。

**技术实施：**发布前查询创作者能力；支持文件上传或验证域名URL；异步查询状态或Webhook；草稿模式提醒用户在App内完成。

**运营实施：**优先使用Upload draft实现人审，成熟后再申请Direct Post。每个用户Token的请求限制与媒体规则需实时核验。

## KB-FULL-9DCC8021B68A｜36.7 LinkedIn

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 36.7 LinkedIn
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5686
- 5699
platforms:
- linkedin
stages:
- automation_workflow
- publishing_distribution
- private_domain_crm
content_type: risk_control
evidence_labels:
- W1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 自动化
- linkedin
- api
- agent
- 工作流
- crm
- W1
- P2-P3
- 评论
- 线索
- 发布
is_reusable_template: false
```

**适合场景：**B端品牌、专业观点、招聘与线索。

**推荐自动化等级：**P2-P3。

**官方能力与接入策略：**Posts API支持多类有机和赞助内容，并使用版本化请求头；权限与组织管理员角色有关。[W1]

**发布输入：**文本、图片、视频、文档、文章、作者/组织、可见范围。

**技术实施：**维护API版本；媒体先上传再创建帖子；组织账号权限校验；评论与反应数据按授权读取。

**运营实施：**适合B端案例、白皮书、招聘和专业洞察。自动化可连接CRM，但不得用未经授权的数据做群发拓客。

## KB-FULL-DD4C00ACE494｜36.8 Instagram/Meta

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 36.8 Instagram/Meta
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5712
- 5725
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
- engagement
content_type: platform_rule
evidence_labels:
- P1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 自动化
- 发布
- api
- agent
- 工作流
- P1-P3
- 风险
- 评论
- 私信
- 封面
- 审核
- 回复
is_reusable_template: false
```

**适合场景：**图像、Reels、品牌与电商。

**推荐自动化等级：**P1-P3。

**官方能力与接入策略：**使用Meta官方Graph API与支持的内容发布能力，账号类型、权限和审核决定可用范围。

**发布输入：**图片/视频、Caption、封面、位置、账号。

**技术实施：**媒体需公开可访问或按官方上传流程；Token与页面/业务账号关系复杂；发布前检查账号与权限。

**运营实施：**建议通过成熟调度工具或官方API实现，评论与私信采用低风险分类和人工回复。

## KB-FULL-F94639B000EF｜36.9 X/Twitter

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 36.9 X/Twitter
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5738
- 5751
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
- engagement
content_type: platform_rule
evidence_labels:
- P1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 自动化
- agent
- 热点
- 工作流
- api
- P1-P2
- 编排
- 回复
- 合规
- 发布
- 互动
is_reusable_template: false
```

**适合场景：**实时观点、线程、国际受众。

**推荐自动化等级：**P1-P2。

**官方能力与接入策略：**使用官方API或Buffer等合规调度工具；权限、套餐和限制需核验。

**发布输入：**文本、线程、图片/视频、引用关系、时间。

**技术实施：**控制线程顺序、字符、媒体和速率；热点内容必须人审；避免自动化回复形成垃圾互动。

**运营实施：**适合实时观点和国际传播，自动化重点是线程编排、内容复用和监测，不是自动追热点表态。

## KB-FULL-E4A5A08ADFFC｜36.10 知乎

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 36.10 知乎
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5764
- 5777
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
- knowledge_governance
content_type: checklist
evidence_labels:
- P1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 自动化
- 发布
- agent
- 知识库
- 工作流
- api
- P0-P1
- 评论
- 检索
is_reusable_template: false
```

**适合场景：**专业问答、搜索与权威。

**推荐自动化等级：**P0-P1。

**官方能力与接入策略：**若无稳定官方发布API，默认生成回答草稿与人工发布清单。

**发布输入：**问题、回答、引用、图片、产品连接。

**技术实施：**避免批量回答和同质内容；保留引用与原创；评论问题回写知识库。

**运营实施：**自动化重点是问题发现、证据检索、回答结构和旧回答更新。

## KB-FULL-63AC250C255E｜36.11 企业微信/飞书/Slack

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 36.11 企业微信/飞书/Slack
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5790
- 5803
platforms:
- wechat_private
stages:
- automation_workflow
- publishing_distribution
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- webhook
- 自动化
- agent
- 企业微信
- 工作流
- P3
- 发布
is_reusable_template: false
```

**适合场景：**内部协作、审批和通知。

**推荐自动化等级：**P3。

**官方能力与接入策略：**通过官方Bot、Webhook或应用完成任务提醒、审批、日报和异常告警。

**发布输入：**任务、消息、卡片、审批链接、角色。

**技术实施：**Webhook地址视为密钥；消息去重；高频告警聚合；敏感内容仅发摘要和安全链接。

**运营实施：**这是自动化运营的“控制面”，不应把完整敏感数据直接推送到群聊。

## KB-FULL-947110740F92｜37. Agent系统设计

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 37. Agent系统设计
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5816
- 5819
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 工作流
- 自动化
- 重试
is_reusable_template: false
```

单个“大Agent”容易出现上下文过长、权限过宽、责任不清和错误扩散。推荐“总控Agent＋专业Agent＋确定性工作流”的组合。Agent负责理解和生成，工作流负责状态、权限、调用、重试和审计。

## KB-FULL-0A06D43E4F03｜37.1 A-00｜运营总控Agent

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 37.1 A-00｜运营总控Agent
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5820
- 5829
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 工作流
- 发布
- 自动化
- 状态机
- A-00
- 风险
is_reusable_template: false
```

**使命：**读取项目目标和当前状态，选择下一条工作流，不直接写内容或发布。

**输入：**项目状态；待办；风险；资源。

**输出：**选择workflow_id；分配Agent；判断是否需人审。

**边界：**不得绕过状态机；不得拥有发布和数据库管理员权限。

## KB-FULL-705B1B9EA693｜评测维度

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 评测维度
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5842
- 5850
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 工作流
- agent
- 自动化
- 合规
is_reusable_template: false
```

- 任务完成度；
- 结构化输出合规率；
- 事实与证据一致性；
- 边界遵守率；
- 人工修改率；
- 对后续工作流的可用性。

## KB-FULL-AFF53846C3C4｜37.2 A-01｜研究Agent

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 37.2 A-01｜研究Agent
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5851
- 5860
platforms:
- platform_agnostic
stages:
- automation_workflow
- user_research
- topic_planning
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- A-01
- 选题
- 竞品
is_reusable_template: false
```

**使命：**处理市场信号、官方资料、竞品和用户问题，输出有来源的研究卡。

**输入：**研究问题；允许来源；时间范围。

**输出：**事实；来源；不确定性；可用选题。

**边界：**优先官方源；不大段复制；不把推测写成事实。

## KB-FULL-E88D46ABE651｜37.3 A-02｜用户洞察Agent

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 37.3 A-02｜用户洞察Agent
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5882
- 5891
platforms:
- platform_agnostic
stages:
- automation_workflow
- user_research
- engagement
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- A-02
- 痛点
- 互动
is_reusable_template: false
```

**使命：**把VOC转为用户任务、痛点、异议、语言和阶段。

**输入：**脱敏互动；画像库。

**输出：**主题簇；原话样本；趋势；产品反馈。

**边界：**不推断敏感属性；投诉转人工。

## KB-FULL-F96C70E5CD6F｜37.5 A-04｜采访Agent

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 37.5 A-04｜采访Agent
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5944
- 5953
platforms:
- platform_agnostic
stages:
- automation_workflow
- interview_shooting
- topic_planning
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 采访
- 自动化
- 工作流
- A-04
- 选题
is_reusable_template: false
```

**使命：**生成采访提纲、追问树、现场提示和补采清单。

**输入：**人物档案；选题；已有证据。

**输出：**问题；追问；禁问；证据目标。

**边界：**尊重授权；不诱导虚假故事。

## KB-FULL-AB1B26ACAC13｜37.6 A-05｜脚本Agent

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 37.6 A-05｜脚本Agent
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5975
- 5984
platforms:
- platform_agnostic
stages:
- automation_workflow
- script_copy
- live_streaming
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 品牌声音
- 自动化
- 工作流
- A-05
- 脚本
- 直播
is_reusable_template: false
```

**使命：**生成长文、短视频或直播初稿。

**输入：**完整简报；证据；品牌声音。

**输出：**结构；草稿；引用映射；待确认。

**边界：**无证据不写数字；个人洞察需人补。

## KB-FULL-85B2BE8E32D7｜37.7 A-06｜平台适配Agent

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 37.7 A-06｜平台适配Agent
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6006
- 6015
platforms:
- platform_agnostic
stages:
- automation_workflow
- title_hook
- script_copy
content_type: platform_rule
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- agent
- 自动化
- 工作流
- A-06
- 正文
- 标题
is_reusable_template: false
```

**使命：**将母内容改为平台原生版本。

**输入：**母内容；平台规则；素材。

**输出：**标题；正文；媒体清单；差异说明。

**边界：**不新增承诺；不原样搬运。

## KB-FULL-E6D909FDEF62｜37.9 A-08｜发布Agent

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 37.9 A-08｜发布Agent
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6068
- 6077
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 发布
- 自动化
- 工作流
- A-08
- 幂等
is_reusable_template: false
```

**使命：**执行已经批准的发布任务并监控状态。

**输入：**publish_job；授权；媒体。

**输出：**平台ID；状态；错误。

**边界：**只读批准版本；幂等；最小权限。

## KB-FULL-53ECAF1A7551｜37.11 A-10｜直播助手Agent

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 37.11 A-10｜直播助手Agent
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6130
- 6139
platforms:
- platform_agnostic
stages:
- automation_workflow
- live_streaming
- knowledge_governance
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 直播
- 复盘
- 切片
- 自动化
- 工作流
- A-10
- 评论
- 脚本
- 字幕
is_reusable_template: false
```

**使命：**准备直播、实时聚类问题、标记切片和生成复盘。

**输入：**直播脚本；实时字幕；评论。

**输出：**提示；问题榜；切片；复盘。

**边界：**后台辅助；不自动公开发言。

## KB-FULL-81F1550AAA9F｜37.13 A-12｜线索Agent

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 37.13 A-12｜线索Agent
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6192
- 6201
platforms:
- platform_agnostic
stages:
- automation_workflow
- user_research
- risk_compliance
content_type: schema
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- crm
- A-12
- 需求
- 隐私
- 线索
- 互动
is_reusable_template: false
```

**使命：**抽取需求、评分和分配CRM。

**输入：**互动；画像；产品。

**输出：**lead字段；评分理由；跟进建议。

**边界：**不补齐未提供的隐私；评分仅辅助。

## KB-FULL-2FEACF605C2B｜37.14 A-13｜知识治理Agent

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 37.14 A-13｜知识治理Agent
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6223
- 6232
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 知识治理
- 自动化
- 工作流
- A-13
is_reusable_template: false
```

**使命：**整理新知识、冲突、版本和复核日期。

**输入：**候选知识；来源；修改差异。

**输出：**知识条目；版本；失效建议。

**边界：**没有来源不入正式库；平台规则需复核。

## KB-FULL-0196684D33B8｜37.15 A-14｜安全与异常Agent

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 37.15 A-14｜安全与异常Agent
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6254
- 6263
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- engagement
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 风险
- 自动化
- 工作流
- A-14
- 舆情
- 指标
- 危机
is_reusable_template: false
```

**使命：**识别权限、成本、失败和舆情风险，触发暂停和人工接管。

**输入：**日志；指标；风险规则。

**输出：**事件；等级；暂停建议；证据。

**边界：**只能暂停/告警；不能自动危机回应。

## KB-FULL-ACA7797ADA54｜38.2 Chunk类型

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 38.2 Chunk类型
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6304
- 6315
platforms:
- platform_agnostic
stages:
- automation_workflow
- analytics_review
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- agent
- 自动化
- 指标
is_reusable_template: false
```

| 类型 | 推荐长度 | 目的 |
|---|---:|---|
| 概念卡 | 300—800字 | 定义、边界、适用场景 |
| SOP卡 | 800—2000字 | 完整步骤与闸门 |
| 工作流卡 | 1500—3500字 | 触发、节点、异常、指标 |
| 平台规则卡 | 500—1500字 | 能力、权限、格式、日期 |
| 案例卡 | 800—2500字 | 背景、动作、结果、局限 |
| Prompt卡 | 300—1200字 | 角色、输入、输出、限制 |
| 故障卡 | 500—1500字 | 症状、诊断、恢复、预防 |

## KB-FULL-F57A79BD6163｜38.6 评测集

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 38.6 评测集
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6354
- 6370
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
- script_copy
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- agent
- 自动化
- 知识库
- api
- 风险
- 选题
- 评论
- 脚本
- 线索
- 矩阵
- 发布
is_reusable_template: false
```

建立至少200条金标准问题，覆盖：

- 从VOC生成选题；
- 有证据与无证据的脚本；
- 平台API是否可用；
- 高风险内容阻断；
- 评论分类与投诉升级；
- 线索字段抽取；
- 发布失败恢复；
- 数据口径冲突；
- 旧知识失效；
- 矩阵内容差异化。

每次提示词、模型、知识库或工作流升级前运行回归评测。

## KB-FULL-EFCAD0464F5B｜39.1 密钥管理

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 39.1 密钥管理
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6373
- 6379
platforms:
- platform_agnostic
stages:
- automation_workflow
- script_copy
content_type: agent_protocol
evidence_labels:
- W1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- webhook
- 工作流
- api
- agent
- 自动化
- W1
- API
- 正文
is_reusable_template: false
```

- API Key、AppSecret、Refresh Token和Webhook URL只存放在服务器密钥管理系统或工作流凭据库。
- 不写入前端、Notion正文、共享表格、日志或提示词。
- OpenAI官方建议不要把API Key部署在浏览器或移动端，应通过自有后端转发。[W1]
- 按项目、环境和人员分离密钥；定期轮换；离职立即撤销。

## KB-FULL-93AFC5247D1F｜39.2 最小权限

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 39.2 最小权限
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6380
- 6389
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
- script_copy
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 工作流
- 发布
- 自动化
- 脚本
- 互动
is_reusable_template: false
```

每个Agent和工作流只拥有完成当前任务所需的权限：

- 研究Agent只读公开资料和信号库；
- 脚本Agent只读项目知识，写草稿；
- 发布Agent只能读取已批准版本和指定账号；
- 互动Agent默认只草拟；
- 安全Agent可以暂停流程，但不能发布公开声明。

## KB-FULL-7F0F92D3EF1C｜39.3 隐私

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 39.3 隐私
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6390
- 6396
platforms:
- platform_agnostic
stages:
- automation_workflow
- engagement
- risk_compliance
content_type: schema
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- 自动化
- agent
- 工作流
- 隐私
- 评论
- 私信
is_reusable_template: false
```

- 评论、私信、客户资料进入模型前脱敏。
- 只保存业务必要字段，设置保留期限和删除流程。
- 用户案例公开需授权；匿名不能仅删姓名，还要防止组合信息重新识别。
- 不通过自动化推断健康、政治、宗教、性取向等敏感属性。

## KB-FULL-9BCFF0C74694｜39.4 版权与内容权利

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 39.4 版权与内容权利
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6397
- 6403
platforms:
- platform_agnostic
stages:
- automation_workflow
- user_research
- risk_compliance
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- 竞品
- 版权
- 商业
is_reusable_template: false
```

- 素材表必须记录权利人、授权范围、平台、期限和来源。
- 竞品研究只保存必要摘要、结构和链接标识，不建立复制库。
- AI生成图像、音乐、声音和视频需检查平台标识、商业使用和真人授权。
- 内容再利用只处理自有、授权或合法可用素材。

## KB-FULL-2F8C8DEE2974｜39.5 安全评审

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 39.5 安全评审
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6404
- 6415
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- publishing_distribution
content_type: agent_protocol
evidence_labels:
- W1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 自动化
- 工作流
- api
- W1
- 幂等
- 发布
- 危机
is_reusable_template: false
```

OpenAI官方安全建议包括内容过滤、对抗测试和人类监督。[W1] 上线前至少执行：

1. 提示词注入测试；
2. 越权工具调用测试；
3. 敏感数据泄露测试；
4. 错误来源与虚构事实测试；
5. 重复发布和幂等测试；
6. Token过期、API限流、平台故障测试；
7. 危机暂停和恢复演练。

## KB-FULL-F436E60A989C｜40.1 矩阵启动门槛

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 40.1 矩阵启动门槛
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6418
- 6428
platforms:
- platform_agnostic
stages:
- automation_workflow
- matrix_scaling
- conversion
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 账号定位
- 矩阵
- 自动化
- 工作流
- 销售
- 转化
- 舆情
- 栏目
- 归因
- 审核
- 定位
- 发布
is_reusable_template: false
```

只有同时满足下列条件才进入矩阵：

- 主账号定位、栏目和内容模型已经稳定；
- 至少存在一个可重复的流量或转化路径；
- 团队能够稳定生产并审核内容；
- 产品、客服、销售和交付可以承接增量；
- 有账号权限、素材权利和数据归因能力；
- 已建立发布、失败、舆情和账号暂停机制。

## KB-FULL-5EAF5C446C8C｜40.2 矩阵角色

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 40.2 矩阵角色
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6429
- 6440
platforms:
- platform_agnostic
stages:
- automation_workflow
- analytics_review
- paid_growth
content_type: schema
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 自动化
- agent
- 线索
- 内容资产
- 工作流
- crm
- 需求
- 选题
- 矩阵
- 漏斗
- 投放
- 广告
- 审核
- 实验
- 复盘
is_reusable_template: false
```

| 角色 | 主要目的 | 内容边界 | 自动化重点 |
|---|---|---|---|
| 主账号 | 品牌与完整价值 | 核心观点、代表案例、产品闭环 | 高质量审核、全漏斗 |
| 垂直问题号 | 捕获细分需求 | 单一人群或问题 | VOC到选题、搜索词 |
| 案例号 | 建立证据 | 客户过程、结果、复盘 | 授权、证据、匿名 |
| 员工/IP号 | 建立人格信任 | 个人经历、岗位视角 | 品牌边界、个性化 |
| 地区号 | 本地线索 | 地区案例、活动、政策 | 地区字段、线索路由 |
| 投放号 | 素材测试 | 广告变量、落地页 | 实验、成本、止损 |
| 资料号 | 搜索与留资 | 清单、模板、工具 | 内容资产与CRM |

## KB-FULL-A961A944876E｜40.3 矩阵内容分配算法

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 40.3 矩阵内容分配算法
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6441
- 6449
platforms:
- platform_agnostic
stages:
- automation_workflow
- matrix_scaling
- topic_planning
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 矩阵
- 自动化
- 工作流
- 风险
- 栏目
- 商业
- 发布
- 人设
is_reusable_template: false
```

```text
账号匹配分 = 用户匹配×0.30 + 栏目匹配×0.20 + 人设匹配×0.15
            + 商业目标匹配×0.15 + 账号健康×0.10 + 素材独占性×0.10
```

算法只给建议。涉及同平台同主题密集发布、账号风险或重大活动时由矩阵负责人决策。

## KB-FULL-B09596B8EA72｜40.4 去重不是改几个词

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 40.4 去重不是改几个词
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6450
- 6464
platforms:
- platform_agnostic
stages:
- automation_workflow
- title_hook
- matrix_scaling
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- CTA
- 矩阵
- 开头
is_reusable_template: false
```

矩阵差异化至少改变三项：

- 用户问题；
- 叙事角色；
- 案例或证据；
- 内容目标；
- 开头机制；
- 画面与场景；
- 结论层级；
- CTA。

不得通过同义词替换、镜像、变速、裁边等方式制造伪原创。

## KB-FULL-05673B1B4821｜每日

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 每日
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6467
- 6473
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- publishing_distribution
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 风险
- 评论
- 线索
- 审核
- 发布
is_reusable_template: false
```

- 发布成功与审核状态；
- 账号异常和评论风险；
- 内容冲突与紧急插单；
- 线索分配与SLA。

## KB-FULL-268B113B8718｜每周

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 每周
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6474
- 6480
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
- engagement
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 线索
- 成交
- 互动
is_reusable_template: false
```

- 各账号流量、互动、线索、成交和成本；
- 账号内容结构和重复度；
- 主号与辅号增量贡献；
- 暂停、合并或新增建议。

## KB-FULL-CE440D77B50C｜每月

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 每月
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6481
- 6488
platforms:
- platform_agnostic
stages:
- automation_workflow
- matrix_scaling
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 自动化
- agent
- 工作流
- 矩阵
is_reusable_template: false
```

- 矩阵战略是否仍成立；
- 账号角色是否重叠；
- 自动化是否增加管理负担；
- 产品与交付是否承接；
- 权限、Token、素材授权和平台规则复核。

## KB-FULL-7C9A5B7F0BE8｜40.6 停止条件

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 40.6 停止条件
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6489
- 6497
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 自动化
- agent
- 工作流
- 风险
- 审核
is_reusable_template: false
```

- 连续两个评估周期没有增量价值；
- 账号间互相蚕食而非扩大人群；
- 自动化成本和审核负担超过收益；
- 产品承接不足；
- 平台风险升高；
- 账号角色无法说清楚。

## KB-FULL-B25851F53445｜41.1 第0—7天：诊断与基础设施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 41.1 第0—7天：诊断与基础设施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6500
- 6513
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- publishing_distribution
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 用户画像
- 审核
- 发布
- 人工审核
- 业务目标
- 自动化
- 状态机
- 工作流
- 风险
- 选题
- 命名
is_reusable_template: false
```

目标是建立“单一内容真源”和最小数据闭环。

1. 明确业务目标、主平台、产品、用户和负责人；
2. 建项目表、账号表、用户画像、产品表、内容表和发布任务表；
3. 统一文件命名与对象存储；
4. 选择n8n/Make和Notion/Airtable；
5. 配置密钥管理、通知和日志；
6. 建立人工审核状态机；
7. 只上线转写、文件整理、任务创建和通知四条低风险流程。

验收：任何内容都能从选题追溯到版本、证据、审核和发布状态。

## KB-FULL-BA3247BF744A｜41.2 第8—30天：内容生产自动化

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 41.2 第8—30天：内容生产自动化
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6514
- 6524
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
- topic_planning
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 自动化
- 发布
- agent
- 品牌声音
- 工作流
- api
- VOC
- 采访
- 选题
- 脚本
is_reusable_template: false
```

1. 上线信号采集、VOC、选题评分；
2. 上线采访转写、母稿、短视频脚本和平台适配；
3. 建品牌声音、证据和禁用表达库；
4. 质检与人审必须先于自动发布；
5. 选择一个支持稳定API的平台做发布试点，其余平台生成发布包；
6. 每周评估人工修改率和错误类型。

验收：内容生产周期缩短，同时事实错误和品牌偏差不增加。

## KB-FULL-259E22E867C9｜41.5 第91—180天：规模化和自适应

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 41.5 第91—180天：规模化和自适应
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6547
- 6557
platforms:
- platform_agnostic
stages:
- automation_workflow
- paid_growth
- publishing_distribution
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 规模化
- 自动化
- 工作流
- roi
- api
- 直播
- 投放
- 发布
- 切片
is_reusable_template: false
```

1. 增加官方API平台和发布闭环；
2. 上线直播助手、切片和投放素材工厂；
3. 引入批处理、模型路由和成本治理；
4. 建知识回写和回归评测；
5. 对高频流程做自研节点或服务；
6. 季度审计工具、权限、平台规则和业务ROI。

验收：系统在关键人员短时离开时仍可安全运转，但重大判断仍由人负责。

## KB-FULL-4EF1121308E7｜42. 行业实施案例库

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 42. 行业实施案例库
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6558
- 6561
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 工作流
- 自动化
is_reusable_template: false
```

以下均为实施示范，不代表实际结果承诺。案例用于说明如何组合工作流、Agent和数据对象。

## KB-FULL-C59320D78854｜42.1 HR Agent产品新媒体自动化

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 42.1 HR Agent产品新媒体自动化
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6562
- 6569
platforms:
- wechat_mp
stages:
- automation_workflow
- topic_planning
- script_copy
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 公众号
- WF-
- HR
- 选题
- 脚本
- 线索
- 复盘
- 合规
- 发布
is_reusable_template: false
```

**背景：**面向HR、招聘负责人和求职者，内容涉及闪电筛、极速面/伯乐招。

**系统架构：**主号负责招聘决策与产品闭环；案例号负责客户实践；求职者号负责AI面试和简历；公众号沉淀深度文章。

**核心工作流：**WF-001行业信号、WF-002客户问题、WF-004选题、WF-008演示脚本、WF-011事实合规、WF-013发布、WF-017线索、WF-022复盘。

## KB-FULL-9E38CA5C7CCD｜30天实施步骤

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 30天实施步骤
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6570
- 6579
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
- topic_planning
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 自动化
- agent
- 业务目标
- 工作流
- crm
- 选题
- 转化
- 评论
- 脚本
- 线索
- 复盘
- 发布
is_reusable_template: false
```

1. 明确唯一业务目标和主平台；
2. 建立用户、产品、证据、内容和线索对象；
3. 选择三类稳定内容：流量、权威、信任/转化；
4. 上线研究、选题、脚本、质检和发布包；
5. 接通评论问题和CRM；
6. 每周只优化一个主要瓶颈；
7. 第四周复盘是否扩大自动化。

## KB-FULL-06A393FD6FF9｜关键风险

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 关键风险
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6580
- 6586
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- 风险
- 隐私
is_reusable_template: false
```

- 产品功能必须与当前版本一致。
- 准确率、效果和客户数据需证据。
- 候选人隐私脱敏。
- AI不能自动做录用决策宣传。

## KB-FULL-344D7480DE9E｜决策规则

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 决策规则
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6595
- 6601
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
- topic_planning
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 线索
- 自动化
- 工作流
- 选题
- 指标
- 发布
is_reusable_template: false
```

- 内容数据好但业务指标差：检查受众、产品连接和CTA；
- 线索多但质量差：调整选题承诺和线索评分，不盲目加量；
- 人工修改率高：更新品牌知识和简报，不直接换模型；
- 发布稳定但增长停滞：回到市场信号和用户洞察，不增加账号数量掩盖问题。

## KB-FULL-88FEB6A763DE｜42.2 知识型个人IP一人公司

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 42.2 知识型个人IP一人公司
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6602
- 6609
platforms:
- wechat_mp
stages:
- automation_workflow
- conversion
- private_domain_crm
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 自动化
- 工作流
- agent
- 一人公司
- 公众号
- WF-
- 访谈
- 线索
- 社群
- 咨询
is_reusable_template: false
```

**背景：**专家把经验转为课程、咨询、社群和数字产品。

**系统架构：**每周一次长内容，自动拆为多个平台版本；邮件和公众号建立深度信任；客服FAQ和预约自动化。

**核心工作流：**WF-006访谈转写、WF-007母稿、WF-009再利用、WF-016客服、WF-017线索、WF-027知识回写。

## KB-FULL-42446685D7B4｜关键风险

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 关键风险
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6620
- 6625
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 自动化
- 工作流
- 风险
is_reusable_template: false
```

- AI只做初稿，个人洞察与故事必须本人确认。
- 预售和价格由人决定。
- 不虚构学员案例。

## KB-FULL-45183263DD39｜核心指标

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 核心指标
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6626
- 6633
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
- analytics_review
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 转化
- 指标
- 咨询
is_reusable_template: false
```

- 深度内容阅读。
- 邮件订阅。
- 咨询预约。
- 产品转化。
- 会员留存。

## KB-FULL-C7D32DB7B479｜42.3 B2B SaaS内容增长

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 42.3 B2B SaaS内容增长
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6641
- 6648
platforms:
- wechat_mp
- bilibili
- linkedin
stages:
- automation_workflow
- conversion
- private_domain_crm
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- linkedin
- 销售
- 工作流
- crm
- agent
- 自动化
- 公众号
- WF-017CRM
- WF-
- B2B
- 竞品
- 发布
- b站
is_reusable_template: false
```

**背景：**面向企业客户，销售周期长，需要案例、白皮书、演示和销售跟进。

**系统架构：**LinkedIn/公众号/B站为核心，内容与CRM、销售反馈、产品更新打通。

**核心工作流：**WF-001信号、WF-003竞品、WF-005策划会、WF-007长文、WF-013发布、WF-017CRM、WF-022月报。

## KB-FULL-68BD8C049BEF｜关键风险

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 关键风险
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6659
- 6664
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- conversion
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 风险
- 线索
is_reusable_template: false
```

- 产品能力、集成和安全描述必须核验。
- 线索评分不能歧视。
- 不自动群发陌生人。

## KB-FULL-7C9D08AB644C｜核心指标

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 核心指标
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6665
- 6673
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
- engagement
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- SQL
- MQL
- 销售
- 指标
- 成交
- 互动
is_reusable_template: false
```

- 目标账户互动。
- 白皮书下载。
- MQL。
- SQL。
- 销售周期。
- 内容辅助成交。

## KB-FULL-1D076EB52ABE｜42.4 本地生活服务矩阵

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 42.4 本地生活服务矩阵
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6681
- 6688
platforms:
- platform_agnostic
stages:
- automation_workflow
- matrix_scaling
- topic_planning
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 工作流
- agent
- 矩阵
- 自动化
- WF-002VOC
- WF-
- 选题
- 咨询
is_reusable_template: false
```

**背景：**地区门店、咨询、培训或服务需要地区号、案例号和主品牌号。

**系统架构：**主号讲品牌与方法，地区号讲本地场景和活动，案例号讲真实过程。

**核心工作流：**WF-002VOC、WF-004选题、WF-025矩阵、WF-013排期、WF-017地区路由、WF-023异常。

## KB-FULL-AD4BBE28AFB9｜关键风险

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 关键风险
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6699
- 6704
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- 风险
is_reusable_template: false
```

- 地址、价格、营业时间及时更新。
- 客户肖像和评价授权。
- 避免虚假探店和刷评。

## KB-FULL-BC5F920BBAD0｜核心指标

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 核心指标
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6705
- 6712
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
- analytics_review
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 线索
- 指标
- 咨询
is_reusable_template: false
```

- 到店咨询。
- 地区线索成本。
- 预约率。
- 核销率。
- 重复客户。

## KB-FULL-9B196B235AB7｜关键风险

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 关键风险
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6738
- 6743
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- live_streaming
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- 风险
- 隐私
- 评论
- 直播
- 切片
is_reusable_template: false
```

- 优惠、退款、课程承诺由人确认。
- 实时评论不公开分析个人隐私。
- 直播切片检查过期信息。

## KB-FULL-658D3FA9C8E7｜42.6 海外英文内容矩阵

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 42.6 海外英文内容矩阵
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6761
- 6768
platforms:
- tiktok
- youtube
- linkedin
stages:
- automation_workflow
- publishing_distribution
- matrix_scaling
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- linkedin
- youtube
- 工作流
- tiktok
- agent
- 自动化
- WF-
- 矩阵
- 发布
is_reusable_template: false
```

**背景：**面向国际受众使用YouTube、TikTok、LinkedIn和Newsletter。

**系统架构：**一份英文母稿衍生长视频、Shorts、帖子和邮件，跨时区异步协作。

**核心工作流：**WF-009再利用、WF-013平台发布、WF-021数据、WF-028异步协作、WF-029成本。

## KB-FULL-FED7558A45BB｜关键风险

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 关键风险
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6779
- 6784
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- api
- 风险
is_reusable_template: false
```

- 翻译需语境审校。
- 不同市场法律和文化核验。
- API权限分别申请。

## KB-FULL-ED97AE5C7023｜核心指标

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 核心指标
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6785
- 6792
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
- analytics_review
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 转化
- 线索
- 指标
is_reusable_template: false
```

- 跨平台覆盖。
- 订阅增长。
- 网站转化。
- 地区线索。
- 内容生产成本。

## KB-FULL-24D7DA8A6ECA｜42.7 品牌电商内容工厂

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 42.7 品牌电商内容工厂
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6800
- 6807
platforms:
- platform_agnostic
stages:
- automation_workflow
- paid_growth
- title_hook
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 工作流
- agent
- 投放
- 自动化
- WF-002VOC
- WF-
- 评论
- 矩阵
- 标题
- 封面
- 合规
is_reusable_template: false
```

**背景：**产品教育、测评、场景、用户案例和投放素材需要高频生产。

**系统架构：**自然内容先验证，再进入素材变量测试；评论问题回写产品和FAQ。

**核心工作流：**WF-002VOC、WF-010标题封面、WF-011合规、WF-025矩阵、WF-026投放、WF-024衰减。

## KB-FULL-10E03EFB22E4｜关键风险

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 关键风险
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6818
- 6823
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- paid_growth
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: true
requires_verification: true
risk_level: critical
keywords:
- agent
- 自动化
- 工作流
- 风险
- 广告
is_reusable_template: false
```

- 广告法、功效、价格和库存。
- 达人和用户授权。
- 不得伪造评价。

## KB-FULL-97A3FE05F8DB｜42.8 企业雇主品牌与招聘内容

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 42.8 企业雇主品牌与招聘内容
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6840
- 6847
platforms:
- platform_agnostic
stages:
- automation_workflow
- script_copy
- publishing_distribution
content_type: template
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 工作流
- agent
- 自动化
- WF-
- 采访
- 脚本
- 线索
- 矩阵
- 发布
is_reusable_template: false
```

**背景：**面向候选人展示岗位、文化、员工故事和招聘活动。

**系统架构：**员工IP、岗位号和主品牌号协同，内容与职位库和申请表单连接。

**核心工作流：**WF-006员工采访、WF-008脚本、WF-025矩阵、WF-013发布、WF-017申请线索。

## KB-FULL-F1E0AB233DCA｜关键风险

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 关键风险
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6858
- 6864
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- 风险
is_reusable_template: false
```

- 员工自愿和肖像授权。
- 职位信息实时同步。
- 不夸大薪酬和晋升。
- 公平招聘。

## KB-FULL-59C981A91F7A｜核心指标

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 核心指标
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6865
- 6872
platforms:
- platform_agnostic
stages:
- automation_workflow
- engagement
- analytics_review
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 指标
- 互动
is_reusable_template: false
```

- 职位点击。
- 申请完成。
- 合格候选人。
- 雇主品牌互动。
- 员工参与率。

## KB-FULL-20904DED4732｜45.6 Airtable/Notion状态触发

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 45.6 Airtable/Notion状态触发
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7179
- 7188
platforms:
- platform_agnostic
stages:
- automation_workflow
- asset_management
- analytics_review
content_type: schema
evidence_labels:
- W1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- webhook
- 自动化
- api
- agent
- 工作流
- W1
- 看板
- 命名
is_reusable_template: false
```

Airtable官方自动化以Trigger和Action组成，Webhook可在外部事件到达时启动流程；Notion API可以创建和更新页面、数据源，并通过Webhook监听内容变化。[W1] 实施时应注意：

- Webhook URL视为密钥；
- Notion API使用版本头，并跟踪最新版本变更；
- 数据库字段重命名不应破坏代码，应使用内部字段映射；
- 大批量写入使用队列和速率限制；
- 自动化运行次数和失败次数纳入成本看板。

## KB-FULL-DE994CA18F06｜46.1 六层指标

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 46.1 六层指标
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7191
- 7201
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
- engagement
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 自动化
- agent
- 指标
- 分发
- 工作流
- 选题
- 线索
- 私信
- 成交
- 审核
- 商业
- 发布
- 互动
is_reusable_template: false
```

| 层 | 指标 | 解释 |
|---|---|---|
| 供给 | 选题数、产出数、周期、成本 | 系统能否稳定生产 |
| 质量 | 审核通过率、修改率、事实错误、重复度 | 内容是否可靠 |
| 分发 | 曝光、点击、有效播放、阅读 | 平台是否给到分发 |
| 关系 | 互动、收藏、关注、私信、复访 | 用户是否认可和信任 |
| 商业 | 线索、试用、成交、收入、退款 | 是否产生业务价值 |
| 系统 | 发布成功、故障、人工接管、模型成本 | 自动化是否健康 |

## KB-FULL-50184B439FED｜46.3 实验设计

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 46.3 实验设计
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7210
- 7219
platforms:
- platform_agnostic
stages:
- automation_workflow
- analytics_review
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 实验
- 自动化
- 工作流
- 指标
is_reusable_template: false
```

1. 明确假设；
2. 一次只改变一个主变量；
3. 设定样本、窗口和成功指标；
4. 预先定义停止规则；
5. 不因短期波动提前结束；
6. 记录失败实验；
7. 将结论限制在样本和平台范围内。

## KB-FULL-FED9A56BD1BD｜46.4 常见错误

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 46.4 常见错误
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7220
- 7228
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
- title_hook
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 自动化
- agent
- 发布时间
- 点击率
- 工作流
- 线索
- 标题
- 投放
- 封面
- 发布
is_reusable_template: false
```

- 同时更换标题、封面、发布时间和人群；
- 只看点击率，不看内容兑现和线索质量；
- 用爆款单条指导全部内容；
- 忽略平台算法、节假日、投放和外部事件；
- 只记录胜出版本，不记录失败原因；
- 用自动化产量证明自动化有效。

## KB-FULL-97C316395C00｜47.1 工作流上线前

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 47.1 工作流上线前
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7231
- 7243
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- agent
- 自动化
- 重试
- 幂等
is_reusable_template: false
```

- [ ] 有业务负责人和技术负责人；
- [ ] 输入、输出和Schema明确；
- [ ] 幂等键已设计；
- [ ] 权限最小化；
- [ ] 人工闸门已配置；
- [ ] 失败、重试、暂停和回滚已测试；
- [ ] 日志不含密钥和敏感数据；
- [ ] 成本和配额告警已配置；
- [ ] 有测试数据和金标准；
- [ ] 已在沙盒或小范围灰度。

## KB-FULL-FE3283BEFD1C｜47.3 每日运营

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 47.3 每日运营
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7257
- 7266
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
- risk_compliance
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- agent
- 自动化
- 评论
- 线索
- 热点
- 审核
- 发布
is_reusable_template: false
```

- [ ] 发布成功和审核状态；
- [ ] 授权与配额；
- [ ] 评论、投诉和高意向线索；
- [ ] 工作流失败与成本异常；
- [ ] 当日数据是否断流；
- [ ] 热点是否需要人工响应；
- [ ] 明日内容与素材是否齐备。

## KB-FULL-AC1177334817｜47.4 每周运营

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 47.4 每周运营
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7267
- 7277
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
- analytics_review
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 线索
- 矩阵
- 漏斗
- 成交
- 实验
- 回复
is_reusable_template: false
```

- [ ] 内容漏斗；
- [ ] 用户问题和异议变化；
- [ ] 人工修改率；
- [ ] 自动回复抽检；
- [ ] 线索质量和成交反馈；
- [ ] 实验进度；
- [ ] 账号健康与矩阵重复；
- [ ] 下周唯一优化重点。

## KB-FULL-E2C35496DDBB｜47.5 每月治理

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 47.5 每月治理
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7278
- 7288
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- agent
- 自动化
- rag
- api
is_reusable_template: false
```

- [ ] 平台规则和API权限复核；
- [ ] Token和密钥轮换检查；
- [ ] 过期知识和证据；
- [ ] 工具订阅和成本；
- [ ] 账号和工作流停用建议；
- [ ] 数据保留与删除；
- [ ] 事故与安全演练；
- [ ] 提示词和RAG回归评测。

## KB-FULL-F6441D24F6DC｜48. 外部官方资料补充要点与来源登记

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 48. 外部官方资料补充要点与来源登记
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7289
- 7292
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 自动化
- 知识库
- 工作流
is_reusable_template: false
```

本节记录知识库建设时使用的官方资料主题。实际接入前应再次查看最新版本。

## KB-FULL-AEF71D0B5DF5｜48.1 n8n

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 48.1 n8n
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7293
- 7298
platforms:
- platform_agnostic
stages:
- automation_workflow
- analytics_review
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- agent
- 自动化
- api
- AI
- 实验
is_reusable_template: false
```

- 官方AI工作流教程：AI节点、工具调用、API数据源、人工回退和human-in-the-loop。
- AI Workflow Builder：可用自然语言创建、优化和调试工作流。
- 自托管AI Starter Kit：用于本地或自托管的AI工作流实验。

## KB-FULL-6C506C5B3FD4｜48.2 Notion Developers

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 48.2 Notion Developers
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7299
- 7304
platforms:
- platform_agnostic
stages:
- automation_workflow
- engagement
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- webhook
- api
- agent
- 自动化
- 工作流
- REST
- 评论
is_reusable_template: false
```

- REST API可读写页面、数据库/数据源、评论等工作区对象。
- Webhook支持内容变化事件。
- API采用日期版本；2026年文档显示最新版本和数据源模型存在变更，系统必须维护版本头和迁移计划。

## KB-FULL-D060719AC267｜48.3 Airtable

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 48.3 Airtable
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7305
- 7310
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: schema
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- webhook
- 自动化
- agent
- 工作流
- api
is_reusable_template: false
```

- Automations由触发器和一个或多个动作构成。
- Incoming Webhook可让外部系统触发自动化。
- Webhooks API可对记录创建、字段更新和视图变化发送通知。

## KB-FULL-66BA692EFBF3｜48.4 Make

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 48.4 Make
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7311
- 7316
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- webhook
- agent
- 自动化
- 工作流
- api
- MCP
is_reusable_template: false
```

- Scenario由模块构成，用于传输和转换应用间数据。
- Make MCP Server可把选定Scenario暴露为AI可调用工具，权限由Scope控制。
- CLI与API可管理Scenario、连接、数据存储和Webhook，适合版本化运维。

## KB-FULL-FAA5F12A31D5｜48.5 Buffer

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 48.5 Buffer
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7317
- 7322
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 自动化
- 发布
- 工作流
- api
is_reusable_template: false
```

- API支持Agent和自动化工具连接社媒渠道。
- Post对象包含渠道、文本、媒体、计划时间和状态。
- 可创建草稿、排队、立即发送或通知式发布，并可检查日发布限制。

## KB-FULL-25C9A6986202｜48.6 OpenAI Developers

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 48.6 OpenAI Developers
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7323
- 7330
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- api
- 工作流
- agent
- 自动化
- API
is_reusable_template: false
```

- Responses API支持文本与图像输入、工具和函数调用。
- Structured Outputs可按JSON Schema约束结果，适合字段抽取和工作流分支。
- Batch API适合非实时大批量任务。
- 安全实践强调Moderation、对抗测试和人类监督。
- API Key不得暴露在客户端。

## KB-FULL-C00973E5C45F｜48.7 平台发布

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 48.7 平台发布
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7331
- 7339
platforms:
- xhs
- douyin
- bilibili
- tiktok
- youtube
- linkedin
stages:
- automation_workflow
- publishing_distribution
- risk_compliance
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- api
- 发布
- linkedin
- youtube
- tiktok
- agent
- 审核
- 自动化
- 工作流
- 小红书
- 抖音
- 字幕
- b站
is_reusable_template: false
```

- YouTube Data API支持视频上传、元数据、缩略图、字幕和统计。
- TikTok Content Posting API提供Direct Post和Upload draft，需要应用、权限、用户授权和审核。
- LinkedIn Posts API支持文本、图片、视频、文档、文章等内容，并采用版本化API。
- 抖音开放平台提供内容发布方案，但能力与应用、授权、审核和使用场景相关。
- B站开放平台提供账号授权、视频稿件发布、删除、查询和数据能力。
- 小红书开放平台公开能力需按具体业务和当前文档核验，默认采用人工发布包。

## KB-FULL-56D255F0E280｜49.1 一人公司不是无人公司

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 49.1 一人公司不是无人公司
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7342
- 7352
platforms:
- platform_agnostic
stages:
- automation_workflow
- business_strategy
- publishing_distribution
content_type: platform_rule
evidence_labels:
- P1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 一人公司
- 自动化
- 工作流
- agent
- 知识库
- P1
- 分发
is_reusable_template: false
```

PDF把“一人公司”定义为核心决策者可以只有一个人，但AI、工具和外部协作者承担执行。[P1] 自动化系统应强化这个结构：

- 人决定服务谁、解决什么问题和承担什么责任；
- AI负责研究、结构化、生成、分类和建议；
- 工作流负责状态、权限、调用、审计和恢复；
- 平台负责分发和规则；
- 数据负责反馈；
- 知识库负责积累。

## KB-FULL-100B58FD4A4E｜49.2 产品先于自动化规模

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 49.2 产品先于自动化规模
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7353
- 7360
platforms:
- platform_agnostic
stages:
- automation_workflow
- user_research
- matrix_scaling
content_type: sop
evidence_labels:
- P1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 自动化
- 需求
- agent
- 工作流
- P1
- 转化
- 矩阵
is_reusable_template: false
```

PDF强调从“帮谁解决什么问题、对方愿意付多少钱”出发，并用预售验证需求。[P1] 因此不要在需求未验证时建设复杂内容工厂。自动化优先级应按：

```text
真实需求 > 可交付产品 > 内容与信任 > 转化闭环 > 自动化效率 > 矩阵规模
```

## KB-FULL-51C4B3ECA351｜49.3 品牌的稀缺资源是信任

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 49.3 品牌的稀缺资源是信任
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7361
- 7364
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: sop
evidence_labels:
- P1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 自动化
- agent
- 工作流
- P1
is_reusable_template: false
```

PDF把内容分为信息、洞察、叙事三层，并认为具体失败、数字、非共识观点、真实矛盾和具体人物能建立记忆。[P1] 自动化只能扩大表达效率，不能制造这些资产。系统必须为个人洞察、真实故事和用户关系保留人类环节。

## KB-FULL-3DC392ACE7EF｜49.5 学习飞轮就是自动化的优化引擎

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 49.5 学习飞轮就是自动化的优化引擎
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7369
- 7383
platforms:
- platform_agnostic
stages:
- automation_workflow
- analytics_review
- publishing_distribution
content_type: agent_protocol
evidence_labels:
- P1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 自动化
- 工作流
- 实验
- agent
- P1
- 复盘
- 商业
- 发布
- 互动
is_reusable_template: false
```

PDF提出输入—处理—输出—反馈—实验的学习飞轮。[P1] 自动化系统对应为：

```text
市场和用户信号
→ 数据清洗与知识处理
→ 内容生产与发布
→ 用户互动和商业结果
→ 复盘与实验
→ 更新知识、提示词、工作流和策略
```

如果没有最后的回写和实验，系统只是流水线，不是学习系统。

## KB-FULL-4D054CB0DC77｜49.6 能量管理与自动化优先级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 49.6 能量管理与自动化优先级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7384
- 7387
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
content_type: risk_control
evidence_labels:
- P1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 自动化
- agent
- 工作流
- P1
- 风险
is_reusable_template: false
```

自动化的价值不是让人全天工作，而是把高能时间留给方向、洞察、创意和关系。优先自动化低判断、高重复、可标准化的工作；把高风险、高情感、高责任任务保留给人。[P1]

## KB-FULL-374F063FE27F｜50.2 标题点击高但完播低

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 50.2 标题点击高但完播低
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7408
- 7423
platforms:
- platform_agnostic
stages:
- automation_workflow
- title_hook
- knowledge_governance
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- 标题
- 提示词版本
- agent
- 自动化
- 正文
- 检索
- 指标
- 开头
is_reusable_template: false
```

**常见原因：**标题承诺与正文不一致；开头拖延；受众过宽。

**诊断步骤：**

1. 查工作流运行日志、提示词版本、知识检索结果和人工修改；
2. 区分数据、模型、流程、权限、平台和业务根因；
3. 找到第一次异常发生的节点，不只修复最后表现；
4. 评估影响范围并决定继续、降级或暂停；
5. 修复后用历史案例回归测试。

**处置：**检查兑现度；把结论前置；重新定义用户；停止复制高点击标题。

**预防：**为该故障建立监控指标、阈值、负责人和演练案例，写入事故库并关联受影响工作流。

## KB-FULL-DE13FA76E376｜50.3 内容很多但没有线索

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 50.3 内容很多但没有线索
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7424
- 7439
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- conversion
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- 提示词版本
- agent
- 自动化
- 线索
- 检索
- 指标
is_reusable_template: false
```

**常见原因：**内容目标只有流量；产品连接生硬或不存在；CTA不清。

**诊断步骤：**

1. 查工作流运行日志、提示词版本、知识检索结果和人工修改；
2. 区分数据、模型、流程、权限、平台和业务根因；
3. 找到第一次异常发生的节点，不只修复最后表现；
4. 评估影响范围并决定继续、降级或暂停；
5. 修复后用历史案例回归测试。

**处置：**增加问题—方案—证据—下一步；检查产品匹配；记录来源和CTA点击。

**预防：**为该故障建立监控指标、阈值、负责人和演练案例，写入事故库并关联受影响工作流。

## KB-FULL-C9CE5510F1F9｜50.4 自动回复引发反感

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 50.4 自动回复引发反感
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7440
- 7455
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- engagement
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- 自动化
- 提示词版本
- agent
- 回复
- 检索
- 指标
is_reusable_template: false
```

**常见原因：**语气模板化；没有上下文；对投诉自动化。

**诊断步骤：**

1. 查工作流运行日志、提示词版本、知识检索结果和人工修改；
2. 区分数据、模型、流程、权限、平台和业务根因；
3. 找到第一次异常发生的节点，不只修复最后表现；
4. 评估影响范围并决定继续、降级或暂停；
5. 修复后用历史案例回归测试。

**处置：**默认草拟；缩短回复；引用具体问题；投诉人工。

**预防：**为该故障建立监控指标、阈值、负责人和演练案例，写入事故库并关联受影响工作流。

## KB-FULL-B6D27294C138｜50.5 重复发布

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 50.5 重复发布
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7456
- 7471
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- publishing_distribution
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- 提示词版本
- agent
- 幂等
- 自动化
- 重试
- 检索
- 指标
- 发布
is_reusable_template: false
```

**常见原因：**缺少幂等键；失败状态未知；重试重新创建。

**诊断步骤：**

1. 查工作流运行日志、提示词版本、知识检索结果和人工修改；
2. 区分数据、模型、流程、权限、平台和业务根因；
3. 找到第一次异常发生的节点，不只修复最后表现；
4. 评估影响范围并决定继续、降级或暂停；
5. 修复后用历史案例回归测试。

**处置：**使用平台对象ID和幂等键；状态未知先查询；锁定任务。

**预防：**为该故障建立监控指标、阈值、负责人和演练案例，写入事故库并关联受影响工作流。

## KB-FULL-435C111BCB3B｜50.6 平台Token频繁失效

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 50.6 平台Token频繁失效
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7472
- 7487
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- analytics_review
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- 提示词版本
- agent
- 自动化
- 检索
- 指标
is_reusable_template: false
```

**常见原因：**Refresh Token未维护；权限变更；多人重复授权。

**诊断步骤：**

1. 查工作流运行日志、提示词版本、知识检索结果和人工修改；
2. 区分数据、模型、流程、权限、平台和业务根因；
3. 找到第一次异常发生的节点，不只修复最后表现；
4. 评估影响范围并决定继续、降级或暂停；
5. 修复后用历史案例回归测试。

**处置：**建立授权表、到期提醒和单一连接负责人；失效暂停队列。

**预防：**为该故障建立监控指标、阈值、负责人和演练案例，写入事故库并关联受影响工作流。

## KB-FULL-968FD995DF01｜50.7 工作流成本失控

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 50.7 工作流成本失控
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7488
- 7503
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- analytics_review
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- 提示词版本
- agent
- 自动化
- 检索
- 指标
is_reusable_template: false
```

**常见原因：**循环、重复触发、上下文过长、所有任务用高价模型。

**诊断步骤：**

1. 查工作流运行日志、提示词版本、知识检索结果和人工修改；
2. 区分数据、模型、流程、权限、平台和业务根因；
3. 找到第一次异常发生的节点，不只修复最后表现；
4. 评估影响范围并决定继续、降级或暂停；
5. 修复后用历史案例回归测试。

**处置：**限制触发；去重；模型路由；异步批处理；成本阈值。

**预防：**为该故障建立监控指标、阈值、负责人和演练案例，写入事故库并关联受影响工作流。

## KB-FULL-DFBFE7B2A0A8｜50.8 知识库回答过时

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 50.8 知识库回答过时
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7504
- 7519
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- analytics_review
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- 提示词版本
- agent
- 自动化
- 知识库
- 检索
- 指标
is_reusable_template: false
```

**常见原因：**没有review_at；平台规则与课程经验混合；旧条目未失效。

**诊断步骤：**

1. 查工作流运行日志、提示词版本、知识检索结果和人工修改；
2. 区分数据、模型、流程、权限、平台和业务根因；
3. 找到第一次异常发生的节点，不只修复最后表现；
4. 评估影响范围并决定继续、降级或暂停；
5. 修复后用历史案例回归测试。

**处置：**添加时效元数据；官方来源优先；定期复核和软删除。

**预防：**为该故障建立监控指标、阈值、负责人和演练案例，写入事故库并关联受影响工作流。

## KB-FULL-4EE661767375｜50.9 选题越来越同质

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 50.9 选题越来越同质
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7520
- 7535
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
- knowledge_governance
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 工作流
- 提示词版本
- 检索
- 自动化
- 选题
- 热点
- 母题
- 指标
is_reusable_template: false
```

**常见原因：**历史内容未检索；Agent追逐同一热点；评分只看流量。

**诊断步骤：**

1. 查工作流运行日志、提示词版本、知识检索结果和人工修改；
2. 区分数据、模型、流程、权限、平台和业务根因；
3. 找到第一次异常发生的节点，不只修复最后表现；
4. 评估影响范围并决定继续、降级或暂停；
5. 修复后用历史案例回归测试。

**处置：**语义去重；增加差异化和证据分；限制同一母题比例。

**预防：**为该故障建立监控指标、阈值、负责人和演练案例，写入事故库并关联受影响工作流。

## KB-FULL-4FFC0E9FF341｜50.10 矩阵账号互相蚕食

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 50.10 矩阵账号互相蚕食
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7536
- 7551
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- matrix_scaling
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- 提示词版本
- agent
- 自动化
- 矩阵
- 检索
- 指标
is_reusable_template: false
```

**常见原因：**角色不清；同平台同内容；受众和CTA相同。

**诊断步骤：**

1. 查工作流运行日志、提示词版本、知识检索结果和人工修改；
2. 区分数据、模型、流程、权限、平台和业务根因；
3. 找到第一次异常发生的节点，不只修复最后表现；
4. 评估影响范围并决定继续、降级或暂停；
5. 修复后用历史案例回归测试。

**处置：**重定义角色；改变用户、证据和目标；暂停重叠账号。

**预防：**为该故障建立监控指标、阈值、负责人和演练案例，写入事故库并关联受影响工作流。

## KB-FULL-CFE36EE0D7EC｜50.11 数据报表互相矛盾

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 50.11 数据报表互相矛盾
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7552
- 7567
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- analytics_review
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- 提示词版本
- agent
- 自动化
- 检索
- 指标
is_reusable_template: false
```

**常见原因：**平台口径不同；时区不同；快照时间不同。

**诊断步骤：**

1. 查工作流运行日志、提示词版本、知识检索结果和人工修改；
2. 区分数据、模型、流程、权限、平台和业务根因；
3. 找到第一次异常发生的节点，不只修复最后表现；
4. 评估影响范围并决定继续、降级或暂停；
5. 修复后用历史案例回归测试。

**处置：**保存原始字段；口径版本；统一时区；报告展示采集时间。

**预防：**为该故障建立监控指标、阈值、负责人和演练案例，写入事故库并关联受影响工作流。

## KB-FULL-09A2FE4FB5CD｜50.12 线索很多但销售认为差

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 50.12 线索很多但销售认为差
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7568
- 7583
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
- knowledge_governance
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- 提示词版本
- agent
- 销售
- 线索
- 自动化
- 需求
- 检索
- 标题
- 指标
is_reusable_template: false
```

**常见原因：**标题过度承诺；线索评分不含需求和角色；内容吸引错人。

**诊断步骤：**

1. 查工作流运行日志、提示词版本、知识检索结果和人工修改；
2. 区分数据、模型、流程、权限、平台和业务根因；
3. 找到第一次异常发生的节点，不只修复最后表现；
4. 评估影响范围并决定继续、降级或暂停；
5. 修复后用历史案例回归测试。

**处置：**调整承诺；增加用户阶段；销售结果回写内容。

**预防：**为该故障建立监控指标、阈值、负责人和演练案例，写入事故库并关联受影响工作流。

## KB-FULL-488C1490CD5F｜50.13 人工审核成为瓶颈

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 50.13 人工审核成为瓶颈
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7584
- 7599
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- knowledge_governance
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- 风险
- 提示词版本
- agent
- 人工审核
- 自动化
- 检索
- 指标
- 审核
is_reusable_template: false
```

**常见原因：**任务过多、没有风险分级、界面展示全文无差异。

**诊断步骤：**

1. 查工作流运行日志、提示词版本、知识检索结果和人工修改；
2. 区分数据、模型、流程、权限、平台和业务根因；
3. 找到第一次异常发生的节点，不只修复最后表现；
4. 评估影响范围并决定继续、降级或暂停；
5. 修复后用历史案例回归测试。

**处置：**按风险分层；只展示变更和关键证据；批量审批低风险。

**预防：**为该故障建立监控指标、阈值、负责人和演练案例，写入事故库并关联受影响工作流。

## KB-FULL-FE3A143147CF｜50.14 直播助手干扰主播

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 50.14 直播助手干扰主播
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7600
- 7615
platforms:
- platform_agnostic
stages:
- automation_workflow
- live_streaming
- knowledge_governance
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- 提示词版本
- agent
- 主播
- 自动化
- 脚本
- 直播
- 检索
- 指标
is_reusable_template: false
```

**常见原因：**提示过多、延迟、不按脚本优先级。

**诊断步骤：**

1. 查工作流运行日志、提示词版本、知识检索结果和人工修改；
2. 区分数据、模型、流程、权限、平台和业务根因；
3. 找到第一次异常发生的节点，不只修复最后表现；
4. 评估影响范围并决定继续、降级或暂停；
5. 修复后用历史案例回归测试。

**处置：**只显示前三项；设置节奏阈值；允许主播关闭模块。

**预防：**为该故障建立监控指标、阈值、负责人和演练案例，写入事故库并关联受影响工作流。

## KB-FULL-9E94846C28CA｜50.15 素材库找不到文件

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 50.15 素材库找不到文件
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7616
- 7631
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- asset_management
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- 提示词版本
- agent
- 自动化
- 检索
- 指标
- 命名
is_reusable_template: false
```

**常见原因：**命名不统一、没有元数据、派生关系缺失。

**诊断步骤：**

1. 查工作流运行日志、提示词版本、知识检索结果和人工修改；
2. 区分数据、模型、流程、权限、平台和业务根因；
3. 找到第一次异常发生的节点，不只修复最后表现；
4. 评估影响范围并决定继续、降级或暂停；
5. 修复后用历史案例回归测试。

**处置：**对象存储+asset表；checksum；derived_from；统一ID。

**预防：**为该故障建立监控指标、阈值、负责人和演练案例，写入事故库并关联受影响工作流。

## KB-FULL-FAEAC344C364｜50.16 外部资料被模型误当事实

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 50.16 外部资料被模型误当事实
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7632
- 7647
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- analytics_review
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- 提示词版本
- agent
- 自动化
- 检索
- 指标
is_reusable_template: false
```

**常见原因：**来源质量未标；搜索摘要进入正式库。

**诊断步骤：**

1. 查工作流运行日志、提示词版本、知识检索结果和人工修改；
2. 区分数据、模型、流程、权限、平台和业务根因；
3. 找到第一次异常发生的节点，不只修复最后表现；
4. 评估影响范围并决定继续、降级或暂停；
5. 修复后用历史案例回归测试。

**处置：**研究区与正式知识分开；人工批准；来源与核验时间必填。

**预防：**为该故障建立监控指标、阈值、负责人和演练案例，写入事故库并关联受影响工作流。

## KB-FULL-3C6C7A5B5663｜50.17 模型输出Schema失败

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 50.17 模型输出Schema失败
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7648
- 7663
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- analytics_review
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- 提示词版本
- agent
- 自动化
- 重试
- 检索
- 指标
is_reusable_template: false
```

**常见原因：**Schema过复杂；枚举不清；文本中混入代码块。

**诊断步骤：**

1. 查工作流运行日志、提示词版本、知识检索结果和人工修改；
2. 区分数据、模型、流程、权限、平台和业务根因；
3. 找到第一次异常发生的节点，不只修复最后表现；
4. 评估影响范围并决定继续、降级或暂停；
5. 修复后用历史案例回归测试。

**处置：**拆分任务；简化Schema；自动校验和一次重试。

**预防：**为该故障建立监控指标、阈值、负责人和演练案例，写入事故库并关联受影响工作流。

## KB-FULL-F38521D6C1CC｜50.18 Webhook被恶意触发

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 50.18 Webhook被恶意触发
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7664
- 7679
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- analytics_review
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- webhook
- 提示词版本
- agent
- 自动化
- IP
- 检索
- 指标
- 幂等
is_reusable_template: false
```

**常见原因：**URL泄露；没有签名；没有速率限制。

**诊断步骤：**

1. 查工作流运行日志、提示词版本、知识检索结果和人工修改；
2. 区分数据、模型、流程、权限、平台和业务根因；
3. 找到第一次异常发生的节点，不只修复最后表现；
4. 评估影响范围并决定继续、降级或暂停；
5. 修复后用历史案例回归测试。

**处置：**轮换URL；签名验证；IP/Token；速率限制；幂等。

**预防：**为该故障建立监控指标、阈值、负责人和演练案例，写入事故库并关联受影响工作流。

## KB-FULL-0E73B4715BEB｜50.19 账号异常后自动化继续发

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 50.19 账号异常后自动化继续发
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7680
- 7695
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- publishing_distribution
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- 自动化
- 提示词版本
- agent
- 检索
- 指标
- 发布
is_reusable_template: false
```

**常见原因：**健康监控与队列未联动。

**诊断步骤：**

1. 查工作流运行日志、提示词版本、知识检索结果和人工修改；
2. 区分数据、模型、流程、权限、平台和业务根因；
3. 找到第一次异常发生的节点，不只修复最后表现；
4. 评估影响范围并决定继续、降级或暂停；
5. 修复后用历史案例回归测试。

**处置：**账号状态设为暂停即阻断发布；恢复需人工批准。

**预防：**为该故障建立监控指标、阈值、负责人和演练案例，写入事故库并关联受影响工作流。

## KB-FULL-3F60BDE46E49｜50.20 危机时多个Agent给不同口径

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 50.20 危机时多个Agent给不同口径
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7696
- 7711
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 工作流
- 提示词版本
- 自动化
- 检索
- 指标
- 危机
is_reusable_template: false
```

**常见原因：**没有单一事件负责人和事实源。

**诊断步骤：**

1. 查工作流运行日志、提示词版本、知识检索结果和人工修改；
2. 区分数据、模型、流程、权限、平台和业务根因；
3. 找到第一次异常发生的节点，不只修复最后表现；
4. 评估影响范围并决定继续、降级或暂停；
5. 修复后用历史案例回归测试。

**处置：**冻结生成；指定负责人；只从incident事实表读取。

**预防：**为该故障建立监控指标、阈值、负责人和演练案例，写入事故库并关联受影响工作流。

## KB-FULL-51D4A77DD19B｜08:30 系统健康

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 08:30 系统健康
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7716
- 7722
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- publishing_distribution
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- webhook
- 工作流
- agent
- 自动化
- api
- 风险
- 发布
- 互动
is_reusable_template: false
```

- 夜间工作流成功率；
- Token、Webhook、API和存储；
- 当日发布队列；
- 高风险互动和未解决工单。

## KB-FULL-FA79398976DC｜09:00 市场与用户信号

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 09:00 市场与用户信号
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7723
- 7728
platforms:
- platform_agnostic
stages:
- automation_workflow
- engagement
- topic_planning
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 销售
- 评论
- 私信
- 热点
is_reusable_template: false
```

- 官方公告和行业变化；
- 昨日评论、私信、销售和客服问题；
- 热点只进入候选，不直接生产。

## KB-FULL-A759A98341C7｜10:00 高能创作窗口

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 10:00 高能创作窗口
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7729
- 7734
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 人类负责人做方向、洞察、案例和关键稿件；
- Agent准备结构、证据和初稿；
- 不安排低价值通知和行政任务。

## KB-FULL-2BFAC4C8E776｜51.2 每周节奏

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 51.2 每周节奏
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7753
- 7761
platforms:
- platform_agnostic
stages:
- automation_workflow
- interview_shooting
- analytics_review
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 自动化
- 工作流
- agent
- 采访
- 拍摄
- 归档
- 实验
- 复盘
- 发布
- 剪辑
is_reusable_template: false
```

- 周一：上周复盘、唯一重点、实验开始；
- 周二：采访或母内容生产；
- 周三：拍摄、剪辑和平台版本；
- 周四：下周策划会自动准备；
- 周五：知识回写、工作流维护、素材归档；
- 周末：只保留必要发布、客服和监控，避免自动化让团队永远在线。

## KB-FULL-C6DB78077B58｜51.3 每季度节奏

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 51.3 每季度节奏
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7762
- 7772
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
- analytics_review
content_type: platform_rule
evidence_labels:
- P1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 自动化
- agent
- 业务目标
- 工作流
- P1
- 线索
- 矩阵
- 成交
- 实验
- 复盘
is_reusable_template: false
```

按照PDF的季度复盘思路，保留4—8小时战略时间：[P1]

1. 收入、内容、用户、线索、成交和成本；
2. 业务目标是否仍成立；
3. 平台和市场发生什么变化；
4. 自动化是否真的节省高价值时间；
5. 下季度一个关键目标、三个行动、一个实验和一件停止做的事；
6. 工具、权限、知识、提示词和矩阵的清理。

## KB-FULL-8175BE8FA736｜53. 术语表

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 53. 术语表
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7831
- 7852
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- user_research
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- webhook
- 工作流
- 检索
- 实验
- 自动化
- 知识库
- 多账号
- rag
- api
- VOC
- RAG
- 销售
- 重试
- 竞品
- 矩阵
is_reusable_template: false
```

- **Agent**：能理解上下文、调用限定工具并输出结构化结果的AI角色。
- **工作流**：由触发器、节点、分支、状态、重试和日志构成的确定性执行链。
- **RAG**：先从知识库检索相关内容，再让模型基于检索结果生成。
- **Webhook**：系统发生事件时向指定地址主动发送通知。
- **幂等**：同一请求执行多次仍只产生一次业务结果。
- **人在回路**：关键节点需要人类审核、批准或接管。
- **单一内容真源**：一个母内容对象作为事实和版本中心，各平台版本从其派生。
- **内容树**：母内容拆成不同主题、形式和平台版本的关系结构。
- **信号**：来自市场、用户、竞品、销售、搜索和平台的可行动信息。
- **VOC**：用户声音，包括问题、痛点、异议、期望和原始表达。
- **证据映射**：内容主张与来源、案例、数据和核验时间的关联。
- **发布包**：平台不支持API时，系统生成的标题、正文、素材、标签和检查清单。
- **平台适配**：按平台用户、格式、语境和分发机制重新设计内容。
- **矩阵**：角色明确、目标互补、数据可治理的多账号系统，不是账号数量堆积。
- **素材变量**：在实验中有意改变的开头、人物、证据、画面、CTA等因素。
- **降级**：系统异常时关闭非关键能力，保留安全、监控和核心服务。
- **隔离队列**：存放数据错误、模型低置信或权限问题任务的安全区域。
- **回归评测**：系统更新后用固定测试集检查旧能力是否退化。
- **知识回写**：把人工修改、实验、用户反馈和事故转成新知识。

## KB-FULL-6AACE7BEA302｜54. 最终原则

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 54. 最终原则
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7853
- 7868
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- publishing_distribution
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 自动化
- 工作流
- agent
- 发布
- 人工审核
- 状态机
- api
- 隐私
- 评论
- 私信
- 矩阵
- 投放
- 审核
- 复盘
- 危机
is_reusable_template: false
```

1. 自动化先服务真实业务，再追求技术完整。
2. 先建立单一真源、状态机和人工审核，再连接发布。
3. AI负责执行和建议，人负责方向、洞察、关系、审美和责任。
4. 内容规模必须建立在证据、品牌和用户信任上。
5. 官方API优先；没有官方能力时使用人工发布包，不绕过平台。
6. 评论和私信默认草拟，投诉、隐私、退款和危机人工接管。
7. 主账号闭环未验证，不扩矩阵；自然内容未验证，不盲目投放。
8. 所有自动化必须可观察、可暂停、可回滚、可审计。
9. 平台规则和工具能力都有时效，知识条目必须有复核日期。
10. 复盘必须回写知识、提示词和工作流，形成真正的学习飞轮。

这套系统的最终目标，不是让一个人像机器一样高强度生产，而是让重复劳动被系统接管，让人的高能时间用于判断、创作、关系和长期资产建设。

## KB-FULL-0AC718149D63｜55. 工作流逐项验收卡

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 55. 工作流逐项验收卡
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7869
- 7872
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- agent
- 自动化
- rag
- 检索
is_reusable_template: false
```

本章用于上线评审、RAG故障检索和团队交接。每张验收卡均从数据、内容、权限、质量、监控和恢复六个维度检查。

## KB-FULL-7B7BF82901A4｜数据

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 数据
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7875
- 7882
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: schema
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 幂等
is_reusable_template: false
```

- 输入字段已定义必填与可选；
- 主键和幂等键已验证；
- 敏感字段已脱敏；
- 来源、时间和版本可追踪；
- 测试数据覆盖正常、缺失、重复和异常。

## KB-FULL-47E45F0F419E｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7883
- 7891
platforms:
- platform_agnostic
stages:
- automation_workflow
- title_hook
- script_copy
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 工作流
- agent
- 业务目标
- 自动化
- 销售
- 正文
- 标题
is_reusable_template: false
```

- 已验证：从官方RSS、新闻源、搜索订阅、内部客服表和销售纪要获取新增项；
- 已验证：标准化标题、正文、时间、来源和原链接标识；
- 已验证：用哈希和语义相似度去重；
- 已验证：识别信号类型、关联行业、相关人物、时间敏感度；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-650E5DD31AB1｜权限与安全

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 权限与安全
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7892
- 7898
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- publishing_distribution
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- 隐私
- 线索
- 回复
- 发布
is_reusable_template: false
```

- 使用最小权限凭据；
- 不可逆动作有人工闸门；
- 日志不保存密钥、完整隐私或未授权素材；
- 失败不会触发重复发布、重复回复或重复线索。

## KB-FULL-3269F8AFA488｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7899
- 7907
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
- conversion
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 自动化
- 工作流
- 选题
- 转化
is_reusable_template: false
```

- 已建立基线：有效信号率；
- 已建立基线：重复率；
- 已建立基线：从信号到选题转化率；
- 已建立基线：误报率；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-BC1A266E9A95｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7908
- 7916
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: schema
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 已配置处置：来源不可访问时保留上次游标；
- 已配置处置：时间字段缺失时标为待核验；
- 已配置处置：大量重复时调整去重阈值；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-3891327CB470｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7927
- 7935
platforms:
- platform_agnostic
stages:
- automation_workflow
- engagement
- business_strategy
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 工作流
- agent
- 业务目标
- 自动化
- 互动
is_reusable_template: false
```

- 已验证：对互动去除手机号、邮箱、姓名等直接标识；
- 已验证：识别意图、情绪和问题类型；
- 已验证：抽取用户原话中的任务、障碍、期望结果和反对意见；
- 已验证：按语义聚类并生成簇名称；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-47BBD8B6E2CA｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7943
- 7951
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 选题
is_reusable_template: false
```

- 已建立基线：聚类纯度；
- 已建立基线：人工改标率；
- 已建立基线：VOC到选题采用率；
- 已建立基线：投诉响应时长；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-72CEF1D3A0D0｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7952
- 7960
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 已配置处置：样本过少时不生成趋势结论；
- 已配置处置：多语言混合时分语言处理；
- 已配置处置：讽刺与反问低置信时标记人工；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-1AB44B64B29F｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7971
- 7979
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
- title_hook
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- agent
- 发布时间
- 业务目标
- 自动化
- 标题
- 发布
- 互动
is_reusable_template: false
```

- 已验证：确定研究目标，不做无边界抓取；
- 已验证：通过公开页面或官方数据获取允许的样本；
- 已验证：记录标题、形式、发布时间、主题、互动和可见CTA；
- 已验证：只保存必要摘要与链接标识，避免大段复制；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-3BE5A295D308｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7987
- 7994
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 选题
is_reusable_template: false
```

- 已建立基线：研究采用率；
- 已建立基线：重复选题下降；
- 已建立基线：差异化内容表现；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-3C01C78975EB｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7995
- 8003
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
- engagement
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 热点
- 互动
is_reusable_template: false
```

- 已配置处置：数据不可得时用人工样本；
- 已配置处置：互动量不可比时只做定性；
- 已配置处置：热点内容不代表长期策略，单独标记；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-4DF5D00D7767｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8014
- 8022
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
- title_hook
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 工作流
- agent
- 业务目标
- 自动化
- 风险
- 选题
- 标题
is_reusable_template: false
```

- 已验证：为每个信号匹配目标用户和内容目标；
- 已验证：生成不超过5个不同机制的选题，而非同义标题；
- 已验证：检查是否有真实经历、数据、案例或官方证据；
- 已验证：评估时效性、用户价值、品牌匹配、差异化、生产成本和风险；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-EBD258E17F24｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8030
- 8038
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
- publishing_distribution
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 选题
- 发布
is_reusable_template: false
```

- 已建立基线：选题批准率；
- 已建立基线：生产后取消率；
- 已建立基线：发布后中位表现；
- 已建立基线：人工改写程度；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-752163F9EDB8｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8039
- 8047
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 选题
- 热点
is_reusable_template: false
```

- 已配置处置：选题过宽时拆分问题；
- 已配置处置：只有热点无品牌连接时降分；
- 已配置处置：只有产品卖点无用户问题时退回；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-7005BAC2ED72｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8058
- 8066
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
- interview_shooting
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 工作流
- agent
- 业务目标
- 自动化
- 选题
- 漏斗
- 拍摄
is_reusable_template: false
```

- 已验证：汇总待选题并按目标分组；
- 已验证：展示上周期内容漏斗和异常；
- 已验证：识别表现好的结构与需要停止的模式；
- 已验证：检查拍摄资源、IP时间和素材库存；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-B10C6E6F1183｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8074
- 8082
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 选题
is_reusable_template: false
```

- 已建立基线：按时交付率；
- 已建立基线：临时插单比例；
- 已建立基线：选题变更率；
- 已建立基线：产能偏差；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-5C3F055EF804｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8083
- 8091
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
content_type: sop
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- agent
- 自动化
- 工作流
- 选题
- 热点
is_reusable_template: false
```

- 已配置处置：数据不完整时标出空缺，不伪造结论；
- 已配置处置：紧急热点走单独快速通道；
- 已配置处置：资源冲突时自动给出替代选题；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-A197E39EED31｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8102
- 8110
platforms:
- platform_agnostic
stages:
- automation_workflow
- business_strategy
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 工作流
- agent
- 业务目标
- 自动化
is_reusable_template: false
```

- 已验证：生成文件校验值并备份原始素材；
- 已验证：转写并保留时间戳和说话人；
- 已验证：标记低置信段落；
- 已验证：抽取人物经历、事件、冲突、数字、观点、案例和产品信息；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-371153E809B0｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8118
- 8126
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 切片
is_reusable_template: false
```

- 已建立基线：说话人准确率；
- 已建立基线：数字核验通过率；
- 已建立基线：可用切片数量；
- 已建立基线：人工校对时间；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-073C3360E3BC｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8127
- 8135
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 已配置处置：收音差时不强行补词；
- 已配置处置：多人重叠语音标记不确定；
- 已配置处置：专有名词用词典二次校正；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-50552CF0D711｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8146
- 8154
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- topic_planning
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 工作流
- agent
- 业务目标
- 自动化
- rag
- 选题
- 检索
is_reusable_template: false
```

- 已验证：读取选题目标和用户阶段；
- 已验证：从RAG只检索相关证据与品牌示例；
- 已验证：先生成3种结构，不直接写全文；
- 已验证：人工选择或修改结构；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-BB532581BB56｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8162
- 8170
platforms:
- platform_agnostic
stages:
- automation_workflow
- account_positioning
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 品牌声音
- 自动化
- 工作流
is_reusable_template: false
```

- 已建立基线：人工保留率；
- 已建立基线：事实问题数；
- 已建立基线：品牌声音评分；
- 已建立基线：从批准到初稿时长；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-B379ECC8551A｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8171
- 8179
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 检索
is_reusable_template: false
```

- 已配置处置：检索不到证据时停止生成对应段落；
- 已配置处置：观点冲突时并列呈现并请求决策；
- 已配置处置：长度超限时按段落压缩；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-D70C93FAA3A4｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8190
- 8198
platforms:
- platform_agnostic
stages:
- automation_workflow
- title_hook
- business_strategy
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 工作流
- agent
- 业务目标
- 自动化
- 开头
is_reusable_template: false
```

- 已验证：确定单条视频唯一核心结论；
- 已验证：选择开头机制：冲突、结果、问题、反常识、现场；
- 已验证：按口语节奏拆成句组；
- 已验证：在每个句组标注证据、情绪和画面；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-1DA4D6568311｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8206
- 8214
platforms:
- platform_agnostic
stages:
- automation_workflow
- title_hook
- script_copy
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 前3秒
- 脚本
- 拍摄
is_reusable_template: false
```

- 已建立基线：拍摄一次通过率；
- 已建立基线：成片可用率；
- 已建立基线：前3秒留存；
- 已建立基线：脚本到成片偏差；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-74761EA28782｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8215
- 8223
platforms:
- platform_agnostic
stages:
- automation_workflow
- interview_shooting
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 采访
is_reusable_template: false
```

- 已配置处置：IP不擅长背稿时改采访式提问；
- 已配置处置：场景不足时用屏录与图表；
- 已配置处置：证据复杂时拆成系列；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-35C1B1CAB904｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8234
- 8242
platforms:
- platform_agnostic
stages:
- automation_workflow
- title_hook
- script_copy
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 工作流
- agent
- 业务目标
- 自动化
- CTA
- 直播
- 标题
- 开头
- 字幕
- 图文
is_reusable_template: false
```

- 已验证：识别母内容中的观点、故事、步骤、案例、数字和FAQ；
- 已验证：建立内容树：长文、短视频、图文、问答、邮件、直播提纲；
- 已验证：为每个平台重新选择核心价值，不直接等长改写；
- 已验证：按平台调整标题、开头、段落、CTA、画幅和字幕；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-1F5FD46A5E1F｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8250
- 8258
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 已建立基线：单母内容衍生数；
- 已建立基线：平台适配修改量；
- 已建立基线：跨平台表现；
- 已建立基线：重复投诉或降权信号；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-C1372C325C66｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8259
- 8267
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 发布
is_reusable_template: false
```

- 已配置处置：平台不适合该主题时不强行发布；
- 已配置处置：篇幅不足时增加原生案例而非填充；
- 已配置处置：画面比例不符时重新构图；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-901AF5A8A741｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8278
- 8286
platforms:
- platform_agnostic
stages:
- automation_workflow
- title_hook
- script_copy
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 工作流
- agent
- 标题
- 业务目标
- 自动化
- 风险
- 正文
is_reusable_template: false
```

- 已验证：抽取结果、冲突、对象、时间、数字和风险；
- 已验证：生成不同机制标题，不做简单同义替换；
- 已验证：检查标题与正文承诺一致；
- 已验证：避免夸大、恐吓、绝对化和虚假稀缺；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-2F28C5CF4723｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8294
- 8302
platforms:
- platform_agnostic
stages:
- automation_workflow
- title_hook
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 点击率
- 工作流
- 标题
is_reusable_template: false
```

- 已建立基线：点击率；
- 已建立基线：有效播放率；
- 已建立基线：负反馈率；
- 已建立基线：标题兑现度；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-6418D10D68AD｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8303
- 8311
platforms:
- platform_agnostic
stages:
- automation_workflow
- analytics_review
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 实验
is_reusable_template: false
```

- 已配置处置：点击高停留低视为承诺不匹配；
- 已配置处置：多个变量同时变化则实验无效；
- 已配置处置：样本不足标记无结论；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-89C7B0E5D594｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8322
- 8330
platforms:
- platform_agnostic
stages:
- automation_workflow
- business_strategy
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 工作流
- agent
- 业务目标
- 自动化
is_reusable_template: false
```

- 已验证：抽取所有事实主张、数字、日期、人物和产品能力；
- 已验证：逐条匹配证据ID与核验日期；
- 已验证：标记只有单一非官方来源的内容；
- 已验证：检查是否把案例经验写成普遍规律；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-8A71A1F4D9D5｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8338
- 8346
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- publishing_distribution
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 风险
- 审核
- 发布
is_reusable_template: false
```

- 已建立基线：发布后事实更正数；
- 已建立基线：高风险拦截率；
- 已建立基线：误报率；
- 已建立基线：审核时长；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-7B505B63EBD9｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8347
- 8355
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- 版权
is_reusable_template: false
```

- 已配置处置：官方资料冲突时以最新版本为准并记录冲突；
- 已配置处置：网页不可访问时不把旧缓存当当前事实；
- 已配置处置：版权不明素材直接隔离；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-F8E41A3C54E7｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8366
- 8374
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- business_strategy
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 工作流
- agent
- 业务目标
- 自动化
- 风险
- 审核
is_reusable_template: false
```

- 已验证：把审核任务分配给内容负责人；
- 已验证：展示关键差异、证据和风险，而非只展示全文；
- 已验证：记录逐段修改、拒绝原因和新增证据；
- 已验证：区分事实修改、语气修改、策略修改和个人偏好；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-0EBD93EE5526｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8382
- 8390
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- publishing_distribution
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 审核
- 发布
is_reusable_template: false
```

- 已建立基线：人工修改率；
- 已建立基线：重复修改类型；
- 已建立基线：审核SLA；
- 已建立基线：发布后返工率；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-B75E1D232C38｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8391
- 8399
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- publishing_distribution
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 审核
- 发布
is_reusable_template: false
```

- 已配置处置：审核超时自动提醒但不越权发布；
- 已配置处置：多人意见冲突时升级业务负责人；
- 已配置处置：版本冲突采用合并而非覆盖；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-F0DC4584B44C｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8410
- 8418
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
- business_strategy
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- agent
- 发布
- 业务目标
- 自动化
- api
- 幂等
is_reusable_template: false
```

- 已验证：验证账号授权、权限、配额和内容状态；
- 已验证：检查媒体格式、比例、大小、时长和公开范围；
- 已验证：生成幂等键，确认未发布；
- 已验证：根据平台选择官方API、Buffer或人工发布包；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-94A0773AA795｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8426
- 8434
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 发布
- 自动化
- 工作流
is_reusable_template: false
```

- 已建立基线：发布成功率；
- 已建立基线：延迟；
- 已建立基线：重复发布数；
- 已建立基线：授权失效率；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-F6712017353C｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8435
- 8443
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 重试
- 审核
is_reusable_template: false
```

- 已配置处置：授权过期立即暂停同账号队列；
- 已配置处置：媒体处理失败转码后重试一次；
- 已配置处置：平台审核中不得重复提交；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-774114EC1CB4｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8454
- 8462
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
- risk_compliance
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- agent
- 发布时间
- 业务目标
- 自动化
- 审核
- 发布
is_reusable_template: false
```

- 已验证：查询异步处理状态和审核状态；
- 已验证：对比计划发布时间和实际公开时间；
- 已验证：检测账号授权剩余有效期；
- 已验证：检测连续失败、数据为零、异常删除或不可见；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-070A45960A51｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8470
- 8478
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 已建立基线：平均发现时间；
- 已建立基线：平均恢复时间；
- 已建立基线：重复事故率；
- 已建立基线：误报警率；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-29A7306BAC20｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8479
- 8487
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 已配置处置：平台接口暂时不可用时区分平台故障和账号故障；
- 已配置处置：状态未知时不判定成功；
- 已配置处置：异常删除保留本地证据；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-8E679F36414C｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8498
- 8506
platforms:
- platform_agnostic
stages:
- automation_workflow
- engagement
- risk_compliance
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 工作流
- agent
- 业务目标
- 自动化
- 风险
- 评论
- 检索
- 回复
is_reusable_template: false
```

- 已验证：对评论做垃圾、赞同、问题、异议、购买、投诉、风险分类；
- 已验证：检索关联内容和FAQ，避免答非所问；
- 已验证：生成不超过2个回复草稿；
- 已验证：优先使用具体、短、有人味的表达；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-0477C4E86F93｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8514
- 8522
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 已建立基线：首响时间；
- 已建立基线：人工接受率；
- 已建立基线：转人工率；
- 已建立基线：负反馈率；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-E3A5F382B4AB｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8523
- 8531
platforms:
- platform_agnostic
stages:
- automation_workflow
- engagement
- conversion
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 评论
- 线索
is_reusable_template: false
```

- 已配置处置：上下文不足时先提澄清问题；
- 已配置处置：讽刺和隐喻低置信转人工；
- 已配置处置：重复评论不重复创建线索；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-2C5B5FF2F271｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8542
- 8550
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- business_strategy
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 自动化
- 工作流
- agent
- 业务目标
- 知识库
- 检索
is_reusable_template: false
```

- 已验证：验证渠道是否允许自动化处理；
- 已验证：脱敏后识别意图和紧急度；
- 已验证：标准FAQ从知识库检索并生成回答；
- 已验证：付款、退款、账户问题只提供流程，不自动做不可逆决定；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-8A31B61B8E3F｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8558
- 8567
platforms:
- platform_agnostic
stages:
- automation_workflow
- engagement
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 回复
is_reusable_template: false
```

- 已建立基线：自动解决率；
- 已建立基线：转人工率；
- 已建立基线：平均解决时长；
- 已建立基线：满意度；
- 已建立基线：错误回复率；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-8F36C8C954B2｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8568
- 8576
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
content_type: template
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 知识库
- 工作流
is_reusable_template: false
```

- 已配置处置：知识库无答案时明确不知道并转人工；
- 已配置处置：用户身份无法验证时不披露账户信息；
- 已配置处置：模型超时使用固定安全模板；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-9BDE696A602B｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8587
- 8595
platforms:
- platform_agnostic
stages:
- automation_workflow
- engagement
- user_research
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 工作流
- agent
- 互动
- 业务目标
- 自动化
- MQL
- 需求
is_reusable_template: false
```

- 已验证：从互动中抽取需求、角色、公司、时间和预算信号；
- 已验证：不确定信息保持空值，不推断敏感属性；
- 已验证：计算匹配度、紧急度、决策权和互动深度；
- 已验证：按规则分为培育、MQL、SQL或不合格；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-61B8D4FDFFFD｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8603
- 8612
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 线索
- 成交
is_reusable_template: false
```

- 已建立基线：线索响应时间；
- 已建立基线：MQL到SQL率；
- 已建立基线：成交率；
- 已建立基线：来源内容贡献；
- 已建立基线：误判率；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-14B4517AC790｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8613
- 8621
platforms:
- platform_agnostic
stages:
- automation_workflow
- engagement
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 自动化
- 工作流
- api
- 私信
is_reusable_template: false
```

- 已配置处置：重复用户合并记录；
- 已配置处置：来源丢失时标记未知；
- 已配置处置：不支持私信API的平台只创建人工待办；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-85723A729986｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8632
- 8640
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
- live_streaming
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 工作流
- agent
- 业务目标
- 自动化
- 转化
- 线索
- 直播
- 成交
is_reusable_template: false
```

- 已验证：明确直播目标：留人、教学、线索或成交；
- 已验证：从VOC和历史数据生成主题候选；
- 已验证：设计3分钟自我介绍、知识循环和转化节点；
- 已验证：生成演示步骤、案例、问题和备选模块；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-F7D1A013DF08｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8648
- 8655
platforms:
- platform_agnostic
stages:
- automation_workflow
- live_streaming
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 直播
is_reusable_template: false
```

- 已建立基线：准备按时率；
- 已建立基线：彩排问题关闭率；
- 已建立基线：直播事故数；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-8D814E8357B5｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8656
- 8664
platforms:
- platform_agnostic
stages:
- automation_workflow
- topic_planning
- script_copy
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 风险
- 脚本
- 热点
is_reusable_template: false
```

- 已配置处置：讲师无法按脚本时改成提问卡；
- 已配置处置：演示系统不稳定时准备录屏；
- 已配置处置：高风险热点取消即兴回应；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-0D00115D1827｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8675
- 8683
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- engagement
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- agent
- 业务目标
- 自动化
- 风险
- 评论
- 看板
is_reusable_template: false
```

- 已验证：接收实时转写和允许获取的评论；
- 已验证：识别高频问题、购买意向和风险问题；
- 已验证：在后台看板显示前三个待回答问题；
- 已验证：提示当前模块剩余时间和下一个节点；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-9332D14DFB57｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8691
- 8699
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- live_streaming
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 风险
- 主播
is_reusable_template: false
```

- 已建立基线：问题覆盖率；
- 已建立基线：主播采纳率；
- 已建立基线：节奏偏差；
- 已建立基线：风险拦截；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-3A51D3E8D762｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8700
- 8708
platforms:
- platform_agnostic
stages:
- automation_workflow
- live_streaming
- engagement
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 评论
- 直播
is_reusable_template: false
```

- 已配置处置：转写延迟时降低频率；
- 已配置处置：评论量过大时只聚类；
- 已配置处置：系统故障时直播可独立继续；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-B2644C350080｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8719
- 8727
platforms:
- platform_agnostic
stages:
- automation_workflow
- title_hook
- knowledge_governance
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 工作流
- agent
- 业务目标
- 自动化
- 转化
- 标题
- 开头
- 字幕
- 切片
is_reusable_template: false
```

- 已验证：备份录像并转写；
- 已验证：按话题、情绪峰值、问答和转化节点切分；
- 已验证：筛选有完整上下文的片段；
- 已验证：生成切片标题、开头和字幕初稿；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-80D6267C1E21｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8735
- 8743
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- analytics_review
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 切片
- 自动化
- 工作流
- 直播
- 漏斗
- 实验
is_reusable_template: false
```

- 已建立基线：切片可用数；
- 已建立基线：切片表现；
- 已建立基线：直播漏斗；
- 已建立基线：实验完成率；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-862526789D67｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8744
- 8752
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 已配置处置：音画不同步时人工修正；
- 已配置处置：活动信息过期时删除或加明确说明；
- 已配置处置：数据口径变化时不直接同比；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-A038E682C0A7｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8763
- 8771
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
- engagement
content_type: schema
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- agent
- 业务目标
- 自动化
- 线索
- 指标
- 成交
- 互动
is_reusable_template: false
```

- 已验证：读取平台原始指标并保存快照；
- 已验证：保留平台字段名和采集时间；
- 已验证：映射到曝光、点击、消费、互动、关注、线索、成交；
- 已验证：区分播放开始、有效播放、完播等不同定义；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-0656519C8B1F｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8779
- 8787
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 已建立基线：数据完整率；
- 已建立基线：延迟；
- 已建立基线：口径错误数；
- 已建立基线：快照成功率；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-CBEA962D580B｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8788
- 8796
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: schema
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 自动化
- 工作流
- api
is_reusable_template: false
```

- 已配置处置：API限流时延迟采集；
- 已配置处置：字段废弃时更新映射版本；
- 已配置处置：历史数据不可补时保留缺口；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-6D9020E46027｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8807
- 8815
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
- engagement
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- agent
- 业务目标
- 自动化
- 线索
- 指标
- 成交
- 互动
is_reusable_template: false
```

- 已验证：检查数据完整性和口径版本；
- 已验证：按内容目标选择对应指标；
- 已验证：分解曝光—点击—消费—互动—关注—线索—成交；
- 已验证：识别趋势、异常、结构性差异和样本不足；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-1AE9D8E3E75C｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8823
- 8831
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 已建立基线：报告阅读率；
- 已建立基线：建议采纳率；
- 已建立基线：重复问题关闭率；
- 已建立基线：预测准确度；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-C54EA5CD69AB｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8832
- 8840
platforms:
- platform_agnostic
stages:
- automation_workflow
- analytics_review
- conversion
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 指标
- 成交
- 归因
is_reusable_template: false
```

- 已配置处置：成交归因缺失时只报告内容指标；
- 已配置处置：极端爆款不代表基线；
- 已配置处置：平台故障日排除或单列；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-0065B2E574EA｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8851
- 8859
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- engagement
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 工作流
- agent
- 业务目标
- 自动化
- 线索
- 指标
- 危机
- 互动
is_reusable_template: false
```

- 已验证：建立每类指标的正常区间和最小样本；
- 已验证：检测连续失败、成本突增、互动异常、负面情绪、线索骤降；
- 已验证：区分真实业务异常和数据采集异常；
- 已验证：给异常分级：提示、限制、暂停、危机；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-AAD608292697｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8867
- 8875
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 已建立基线：发现时间；
- 已建立基线：误报率；
- 已建立基线：损失避免；
- 已建立基线：恢复时间；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-442584C8B25C｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8876
- 8884
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 发布
is_reusable_template: false
```

- 已配置处置：基线不足时使用保守阈值；
- 已配置处置：多个异常同时出现先保护数据和发布安全；
- 已配置处置：报警风暴时聚合事件；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-D509E2F6827D｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8895
- 8903
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
- business_strategy
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- agent
- 业务目标
- 自动化
- 转化
- 归档
is_reusable_template: false
```

- 已验证：按常青、时效、活动、案例和政策类分类；
- 已验证：检查证据、数字、产品功能和平台规则是否过期；
- 已验证：识别仍有搜索或转化价值的内容；
- 已验证：决定更新、重剪、重写、合并、下架或归档；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-2EE36666434B｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8911
- 8919
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 已建立基线：常青内容贡献；
- 已建立基线：更新后增量；
- 已建立基线：过期内容发现率；
- 已建立基线：重复负反馈；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-AE1932840C4E｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8920
- 8928
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 发布
- 自动化
- 工作流
is_reusable_template: false
```

- 已配置处置：无法确认时效时不再发布；
- 已配置处置：旧素材权利过期时替换；
- 已配置处置：平台不支持编辑时发布新版并标注；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-964DC9C52F2F｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8939
- 8947
platforms:
- platform_agnostic
stages:
- automation_workflow
- publishing_distribution
- business_strategy
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- agent
- 发布时间
- 业务目标
- 自动化
- 禁止
- 矩阵
- 栏目
- 商业
- 发布
is_reusable_template: false
```

- 已验证：确认矩阵启动条件：主号模型、商业闭环、产能和治理；
- 已验证：为每个账号定义受众、承诺、栏目和禁止范围；
- 已验证：母内容进入内容树后分配最适合账号；
- 已验证：控制同平台账号的重复度和发布时间间隔；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-EA021829914D｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8955
- 8964
platforms:
- platform_agnostic
stages:
- automation_workflow
- matrix_scaling
- conversion
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 线索
- 矩阵
is_reusable_template: false
```

- 已建立基线：矩阵增量覆盖；
- 已建立基线：账号间重叠；
- 已建立基线：单账号成本；
- 已建立基线：线索质量；
- 已建立基线：管理负担；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-3ACFED53E133｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8965
- 8973
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- publishing_distribution
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 风险
- 发布
is_reusable_template: false
```

- 已配置处置：账号角色不清时停止扩张；
- 已配置处置：产能不足优先主号；
- 已配置处置：平台风险上升时收缩发布；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-B250AC1E68CC｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 8984
- 8992
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
- title_hook
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- agent
- 业务目标
- 自动化
- 线索
- 矩阵
- 投放
- 成交
- 开头
- 互动
is_reusable_template: false
```

- 已验证：明确投放目标：曝光、互动、线索或成交，只选一个主目标；
- 已验证：确认落地页、客服、库存和交付能承接；
- 已验证：从自然内容抽取有效开头、证据、人物和CTA；
- 已验证：建立变量矩阵，每次只改变一个主变量；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-51DA2922774F｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9011
- 9019
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
- analytics_review
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 线索
- 实验
is_reusable_template: false
```

- 已配置处置：数据回传断裂立即暂停；
- 已配置处置：线索便宜但质量差不判胜；
- 已配置处置：多个变量混用导致实验无效；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-7D8302F03A92｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9030
- 9038
platforms:
- platform_agnostic
stages:
- automation_workflow
- business_strategy
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 工作流
- agent
- 业务目标
- 自动化
is_reusable_template: false
```

- 已验证：收集候选知识并标记来源；
- 已验证：区分事实、经验、偏好、平台规则和假设；
- 已验证：合并重复条目并保留版本；
- 已验证：为平台规则设置复核日期和需核验标记；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-43C4B5CB46C1｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9046
- 9054
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- 检索
is_reusable_template: false
```

- 已建立基线：知识采用率；
- 已建立基线：过期命中率；
- 已建立基线：检索准确率；
- 已建立基线：回归失败数；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-0D903CCA3C3C｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9055
- 9063
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 已配置处置：来源不清不入库；
- 已配置处置：规则冲突并列保留并升级；
- 已配置处置：大规模更新先灰度；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-01D56C6CBEA0｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9074
- 9082
platforms:
- platform_agnostic
stages:
- automation_workflow
- engagement
- business_strategy
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 工作流
- agent
- 业务目标
- 自动化
- 评论
is_reusable_template: false
```

- 已验证：为每个任务生成书面简报和验收标准；
- 已验证：明确唯一负责人和审批人；
- 已验证：自动计算各时区可用窗口；
- 已验证：优先用录屏、文档和评论完成异步沟通；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-973472C07175｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9090
- 9098
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 已建立基线：等待时长；
- 已建立基线：会议时长；
- 已建立基线：上下文缺失率；
- 已建立基线：逾期率；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-25FF7006E060｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9099
- 9107
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 已配置处置：通知过多时合并；
- 已配置处置：时区配置错误时以用户确认时间为准；
- 已配置处置：没有负责人不允许进入执行；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-6A8BE0EC4806｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9118
- 9126
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
- business_strategy
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 工作流
- 自动化
- agent
- 业务目标
- 线索
- 成交
is_reusable_template: false
```

- 已验证：按项目、工作流和内容归集成本；
- 已验证：区分一次性建设和持续运行；
- 已验证：计算每条内容、每个线索和每个成交的自动化成本；
- 已验证：识别高调用低价值流程；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-E9874F6892C6｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9134
- 9143
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 失败重试
- 自动化
- 工作流
- 重试
- 线索
is_reusable_template: false
```

- 已建立基线：单内容成本；
- 已建立基线：单线索成本；
- 已建立基线：模型失败重试成本；
- 已建立基线：人工节省时间；
- 已建立基线：质量变化；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-E3ACD422654D｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9144
- 9152
platforms:
- platform_agnostic
stages:
- automation_workflow
- paid_growth
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- roi
is_reusable_template: false
```

- 已配置处置：成本数据缺失时不做精确ROI；
- 已配置处置：计费口径变化更新版本；
- 已配置处置：预算告警失败需备用渠道；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-B92C059D654F｜内容与业务

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容与业务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9163
- 9171
platforms:
- platform_agnostic
stages:
- automation_workflow
- engagement
- publishing_distribution
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 工作流
- agent
- 业务目标
- 自动化
- 评论
- 回复
- 发布
is_reusable_template: false
```

- 已验证：立即冻结相关发布和自动回复；
- 已验证：保存内容、评论、请求、授权和修改日志；
- 已验证：确认事件范围和是否仍在扩散；
- 已验证：建立单一事实源和事件负责人；
- 输出与业务目标一致，不以运行成功替代业务成功；
- 输出能够被下一工作流直接消费。

## KB-FULL-D315B6D24827｜质量与评测

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 质量与评测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9179
- 9187
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: agent_protocol
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 已建立基线：冻结时间；
- 已建立基线：事实确认时间；
- 已建立基线：重复扩散；
- 已建立基线：补救完成率；
- 有至少10个正常案例、5个边界案例和3个故障案例；
- 模型或提示词升级后运行回归测试。

## KB-FULL-D0EE0DAFD1BB｜监控与恢复

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 监控与恢复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9188
- 9197
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
is_reusable_template: false
```

- 已配置处置：信息不全先停止传播；
- 已配置处置：多方口径冲突以事件负责人为准；
- 已配置处置：日志缺失视为系统缺陷整改；
- 负责人收到可理解的报警；
- 可以从安全检查点重放；
- 暂停和恢复都记录审计日志。

## KB-FULL-ADDB22FB6D7B｜56.1 `项目表 project.project_id`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.1 `项目表 project.project_id`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9200
- 9207
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`string`。**业务含义：**全局唯一ID。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-39E4FCB7D5FF｜56.2 `项目表 project.brand_name`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.2 `项目表 project.brand_name`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9208
- 9215
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`string`。**业务含义：**品牌或IP名称。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-3B3BC7CF8419｜56.3 `项目表 project.business_goal`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.3 `项目表 project.business_goal`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9216
- 9223
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- conversion
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 线索
- 检索
- 成交
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**增长/线索/成交/留存/品牌。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-CE540C7D0CB6｜56.4 `项目表 project.main_product_id`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.4 `项目表 project.main_product_id`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9224
- 9231
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`relation`。**业务含义：**关联产品。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-FAB4076E707A｜56.5 `项目表 project.target_audience_ids`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.5 `项目表 project.target_audience_ids`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9232
- 9239
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- user_research
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 用户画像
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`relation[]`。**业务含义：**关联用户画像。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-50367D9596D8｜56.6 `项目表 project.platforms`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.6 `项目表 project.platforms`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9240
- 9247
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`multi_enum`。**业务含义：**运营平台。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-2166E48DA83C｜56.7 `项目表 project.owner`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.7 `项目表 project.owner`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9248
- 9255
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`user`。**业务含义：**业务负责人。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-68A175E3932F｜56.8 `项目表 project.risk_level`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.8 `项目表 project.risk_level`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9256
- 9263
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**低/中/高。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-963F12AD23F6｜56.9 `项目表 project.status`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.9 `项目表 project.status`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9264
- 9271
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**筹备/运行/暂停/结束。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-B7BAD0DACE42｜56.10 `账号表 account.account_id`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.10 `账号表 account.account_id`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9272
- 9279
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`string`。**业务含义：**账号主键。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-659BF2713415｜56.11 `账号表 account.project_id`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.11 `账号表 account.project_id`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9280
- 9287
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`relation`。**业务含义：**所属项目。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-3150E7FAB7EE｜56.12 `账号表 account.platform`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.12 `账号表 account.platform`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9288
- 9295
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**平台。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-6737C8D11F64｜56.13 `账号表 account.account_role`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.13 `账号表 account.account_role`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9296
- 9303
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 投放
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**主号/垂直号/案例号/员工IP/地区号/投放号。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-EB76A1AE2F6F｜56.14 `账号表 account.auth_status`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.14 `账号表 account.auth_status`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9304
- 9311
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**未授权/有效/将过期/失效。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-838149370B62｜56.15 `账号表 account.publishing_mode`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.15 `账号表 account.publishing_mode`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9312
- 9319
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- api
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**官方API/调度工具/人工。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-66D0A1124FC3｜56.16 `账号表 account.daily_limit`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.16 `账号表 account.daily_limit`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9320
- 9327
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`number`。**业务含义：**内部安全上限。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-5C9DA54A1286｜56.17 `账号表 account.health_score`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.17 `账号表 account.health_score`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9328
- 9335
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`number`。**业务含义：**账号健康度。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-5223F60EFEE0｜56.18 `账号表 account.last_success_at`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.18 `账号表 account.last_success_at`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9336
- 9343
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 发布
is_reusable_template: false
```

**类型：**`datetime`。**业务含义：**最近成功发布。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-99CFF0C12C30｜56.19 `用户画像表 persona.persona_id`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.19 `用户画像表 persona.persona_id`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9344
- 9351
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- user_research
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 用户画像
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`string`。**业务含义：**主键。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-DC3737D57D03｜56.20 `用户画像表 persona.segment`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.20 `用户画像表 persona.segment`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9352
- 9359
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- user_research
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 用户画像
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`string`。**业务含义：**用户细分。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-A4D32F032FF3｜56.21 `用户画像表 persona.job_to_be_done`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.21 `用户画像表 persona.job_to_be_done`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9360
- 9367
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- user_research
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 用户画像
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`text`。**业务含义：**要完成的任务。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-97EE6173F1FD｜56.22 `用户画像表 persona.pain_points`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.22 `用户画像表 persona.pain_points`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9368
- 9375
platforms:
- platform_agnostic
stages:
- automation_workflow
- user_research
- knowledge_governance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 用户画像
- 自动化
- 工作流
- rag
- 隐私
- 痛点
- 检索
is_reusable_template: false
```

**类型：**`text[]`。**业务含义：**痛点。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-6695DD494856｜56.23 `用户画像表 persona.triggers`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.23 `用户画像表 persona.triggers`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9376
- 9383
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- user_research
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 用户画像
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`text[]`。**业务含义：**行动触发。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-786B32CEF9A8｜56.24 `用户画像表 persona.objections`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.24 `用户画像表 persona.objections`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9384
- 9391
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- user_research
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 用户画像
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`text[]`。**业务含义：**异议。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-277138F4F58A｜56.25 `用户画像表 persona.preferred_formats`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.25 `用户画像表 persona.preferred_formats`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9392
- 9399
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- user_research
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 用户画像
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`enum[]`。**业务含义：**偏好形式。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-2A3FD6AD6049｜56.26 `用户画像表 persona.product_fit`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.26 `用户画像表 persona.product_fit`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9400
- 9407
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- user_research
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 用户画像
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`number`。**业务含义：**产品匹配度。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-0262AC3C2820｜56.28 `产品表 product.name`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.28 `产品表 product.name`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9416
- 9423
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`string`。**业务含义：**产品名。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-7827E8509118｜56.29 `产品表 product.price`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.29 `产品表 product.price`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9424
- 9431
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`number`。**业务含义：**价格。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-F16B87D9D77A｜56.30 `产品表 product.currency`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.30 `产品表 product.currency`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9432
- 9439
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`string`。**业务含义：**币种。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-2410A7142E68｜56.31 `产品表 product.promise`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.31 `产品表 product.promise`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9440
- 9447
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- knowledge_governance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 合规
is_reusable_template: false
```

**类型：**`text`。**业务含义：**合规价值承诺。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-6475219B5B75｜56.32 `产品表 product.deliverables`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.32 `产品表 product.deliverables`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9448
- 9455
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`text[]`。**业务含义：**交付物。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-1AE55EBD95A3｜56.33 `产品表 product.evidence_ids`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.33 `产品表 product.evidence_ids`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9456
- 9463
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`relation[]`。**业务含义：**证据。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-E48AB96E205E｜56.34 `产品表 product.cta`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.34 `产品表 product.cta`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9464
- 9471
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`text`。**业务含义：**行动指令。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-8FC330B87576｜56.35 `产品表 product.capacity`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.35 `产品表 product.capacity`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9472
- 9479
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`number`。**业务含义：**当前承接能力。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-5A91BA9C7FE5｜56.37 `证据表 evidence.type`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.37 `证据表 evidence.type`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9488
- 9495
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**个人经历/客户案例/内部数据/官方来源/第三方研究。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-BC449C4E4675｜56.38 `证据表 evidence.claim`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.38 `证据表 evidence.claim`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9496
- 9503
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`text`。**业务含义：**支持的主张。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-12718FCAEF7A｜56.39 `证据表 evidence.source_location`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.39 `证据表 evidence.source_location`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9504
- 9511
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`text`。**业务含义：**来源位置。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-E06E0C933044｜56.40 `证据表 evidence.permission`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.40 `证据表 evidence.permission`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9512
- 9519
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**公开/内部/需授权/不可用。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-AB0EE17F9D87｜56.41 `证据表 evidence.verified_at`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.41 `证据表 evidence.verified_at`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9520
- 9527
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`date`。**业务含义：**核验时间。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-E3315C75A466｜56.42 `证据表 evidence.expires_at`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.42 `证据表 evidence.expires_at`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9528
- 9535
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`date`。**业务含义：**时效到期。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-E42829460178｜56.44 `信号表 signal.source`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.44 `信号表 signal.source`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9544
- 9551
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`string`。**业务含义：**来源。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-EB5AC23231CE｜56.45 `信号表 signal.signal_type`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.45 `信号表 signal.signal_type`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9552
- 9559
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- user_research
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 销售
- 评论
- 竞品
- 热点
- 检索
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**热点/问题/评论/搜索词/竞品/销售反馈。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-CB77239EBAA0｜56.46 `信号表 signal.raw_text`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.46 `信号表 signal.raw_text`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9560
- 9567
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`text`。**业务含义：**原始内容。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-A23E082A17D4｜56.47 `信号表 signal.captured_at`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.47 `信号表 signal.captured_at`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9568
- 9575
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`datetime`。**业务含义：**采集时间。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-6189895B760B｜56.48 `信号表 signal.relevance`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.48 `信号表 signal.relevance`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9576
- 9583
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`number`。**业务含义：**相关性。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-2E2A9AB1AE44｜56.49 `信号表 signal.urgency`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.49 `信号表 signal.urgency`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9584
- 9591
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`number`。**业务含义：**时效性。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-2E38FD34384E｜56.50 `信号表 signal.evidence_level`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.50 `信号表 signal.evidence_level`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9592
- 9599
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**未核验/单源/多源/官方。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-36251D954CCD｜56.52 `选题表 topic.title`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.52 `选题表 topic.title`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9608
- 9615
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- topic_planning
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 选题
- 检索
- 标题
is_reusable_template: false
```

**类型：**`string`。**业务含义：**内部标题。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-E134BABFE98D｜56.53 `选题表 topic.source_signal_ids`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.53 `选题表 topic.source_signal_ids`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9616
- 9623
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- topic_planning
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 选题
- 检索
is_reusable_template: false
```

**类型：**`relation[]`。**业务含义：**来源信号。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-7F0789B081DB｜56.54 `选题表 topic.persona_id`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.54 `选题表 topic.persona_id`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9624
- 9631
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- topic_planning
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 选题
- 检索
is_reusable_template: false
```

**类型：**`relation`。**业务含义：**目标用户。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-5286777D72EA｜56.55 `选题表 topic.content_goal`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.55 `选题表 topic.content_goal`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9632
- 9639
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- conversion
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 选题
- 线索
- 检索
- 成交
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**认知/认可/信任/线索/成交。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-90E5C8C51493｜56.56 `选题表 topic.novelty`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.56 `选题表 topic.novelty`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9640
- 9647
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- topic_planning
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 选题
- 检索
is_reusable_template: false
```

**类型：**`number`。**业务含义：**新颖度。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-FABAF2D7C6FA｜56.57 `选题表 topic.evidence_strength`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.57 `选题表 topic.evidence_strength`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9648
- 9655
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- topic_planning
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 选题
- 检索
is_reusable_template: false
```

**类型：**`number`。**业务含义：**证据强度。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-8D4DA92EE4F1｜56.58 `选题表 topic.brand_fit`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.58 `选题表 topic.brand_fit`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9656
- 9663
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- topic_planning
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 选题
- 检索
is_reusable_template: false
```

**类型：**`number`。**业务含义：**品牌匹配。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-BAB994149ABE｜56.59 `选题表 topic.production_cost`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.59 `选题表 topic.production_cost`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9664
- 9671
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- topic_planning
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 选题
- 检索
is_reusable_template: false
```

**类型：**`number`。**业务含义：**生产成本。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-68CEEB29FE06｜56.60 `选题表 topic.priority`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.60 `选题表 topic.priority`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9672
- 9679
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- topic_planning
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 选题
- 检索
is_reusable_template: false
```

**类型：**`number`。**业务含义：**综合优先级。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-CF690E616179｜56.61 `选题表 topic.status`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.61 `选题表 topic.status`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9680
- 9687
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- topic_planning
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 选题
- 检索
- 发布
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**候选/批准/制作/发布/淘汰。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-D6DFEC48CE46｜56.63 `内容表 content.topic_id`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.63 `内容表 content.topic_id`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9696
- 9703
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- topic_planning
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 选题
- 检索
is_reusable_template: false
```

**类型：**`relation`。**业务含义：**选题。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-F0B8FC5AA091｜56.64 `内容表 content.master_format`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.64 `内容表 content.master_format`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9704
- 9711
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- script_copy
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 访谈
- 直播
- 检索
- 图文
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**长文/长视频/直播/访谈/图文。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-869AB1E1DD4A｜56.65 `内容表 content.master_copy`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.65 `内容表 content.master_copy`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9712
- 9719
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`text`。**业务含义：**母稿。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-39077C2694EF｜56.66 `内容表 content.voice_profile_version`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.66 `内容表 content.voice_profile_version`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9720
- 9727
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 品牌声音
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`string`。**业务含义：**品牌声音版本。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-BC0C0FBED017｜56.67 `内容表 content.evidence_ids`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.67 `内容表 content.evidence_ids`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9728
- 9735
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`relation[]`。**业务含义：**引用证据。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-A07E609BB579｜56.68 `内容表 content.risk_tags`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.68 `内容表 content.risk_tags`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9736
- 9743
platforms:
- platform_agnostic
stages:
- automation_workflow
- risk_compliance
- knowledge_governance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 风险
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`enum[]`。**业务含义：**风险标签。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-A7BB767CC832｜56.69 `内容表 content.status`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.69 `内容表 content.status`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9744
- 9751
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 状态机
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**状态机。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-09667B1FF43D｜56.70 `内容表 content.owner`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.70 `内容表 content.owner`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9752
- 9759
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`user`。**业务含义：**负责人。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-AAC954F9751B｜56.71 `内容表 content.version`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.71 `内容表 content.version`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9760
- 9767
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`integer`。**业务含义：**版本号。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-082FDB144902｜56.73 `平台版本表 content_variant.content_id`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.73 `平台版本表 content_variant.content_id`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9776
- 9783
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`relation`。**业务含义：**母内容。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-C8FAC2E84041｜56.75 `平台版本表 content_variant.format`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.75 `平台版本表 content_variant.format`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9792
- 9799
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- script_copy
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 图文
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**图文/短视频/长视频/文章/动态。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-CB283A080A9E｜56.76 `平台版本表 content_variant.title`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.76 `平台版本表 content_variant.title`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9800
- 9807
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- title_hook
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 标题
is_reusable_template: false
```

**类型：**`string`。**业务含义：**平台标题。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-B9559E487A27｜56.77 `平台版本表 content_variant.body`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.77 `平台版本表 content_variant.body`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9808
- 9815
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- script_copy
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 正文
- 检索
is_reusable_template: false
```

**类型：**`text`。**业务含义：**正文。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-C1DB85AFA88F｜56.78 `平台版本表 content_variant.asset_ids`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.78 `平台版本表 content_variant.asset_ids`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9816
- 9823
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`relation[]`。**业务含义：**素材。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-290DCFDEF470｜56.79 `平台版本表 content_variant.publish_time`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.79 `平台版本表 content_variant.publish_time`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9824
- 9831
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`datetime`。**业务含义：**计划时间。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-53CA24E322F6｜56.80 `平台版本表 content_variant.approval_status`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.80 `平台版本表 content_variant.approval_status`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9832
- 9839
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**待审/通过/退回。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-EDF811004ACD｜56.81 `平台版本表 content_variant.platform_post_id`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.81 `平台版本表 content_variant.platform_post_id`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9840
- 9847
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 发布
is_reusable_template: false
```

**类型：**`string`。**业务含义：**发布后ID。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-F802B20A0692｜56.83 `素材表 asset.asset_type`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.83 `素材表 asset.asset_type`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9856
- 9863
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- editing_packaging
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 封面
- 字幕
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**视频/音频/图片/字幕/封面/文档。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-2221F06002C6｜56.85 `素材表 asset.checksum`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.85 `素材表 asset.checksum`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9872
- 9879
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`string`。**业务含义：**校验值。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-0B9B4EA7A45E｜56.86 `素材表 asset.rights_owner`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.86 `素材表 asset.rights_owner`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9880
- 9887
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`string`。**业务含义：**权利人。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-5776AE135706｜56.87 `素材表 asset.usage_scope`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.87 `素材表 asset.usage_scope`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9888
- 9895
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**全平台/指定平台/内部/到期。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-EC26B57C92B7｜56.88 `素材表 asset.transcript_id`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.88 `素材表 asset.transcript_id`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9896
- 9903
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`relation`。**业务含义：**转写稿。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-38696894FB64｜56.89 `素材表 asset.derived_from`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.89 `素材表 asset.derived_from`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9904
- 9911
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`relation`。**业务含义：**来源素材。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-F870A9F32C5F｜56.90 `素材表 asset.quality_score`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.90 `素材表 asset.quality_score`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9912
- 9919
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`number`。**业务含义：**技术质量。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-F89262D4B106｜56.92 `发布任务表 publish_job.variant_id`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.92 `发布任务表 publish_job.variant_id`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9928
- 9935
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 发布
is_reusable_template: false
```

**类型：**`relation`。**业务含义：**平台版本。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-5AE542282013｜56.93 `发布任务表 publish_job.account_id`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.93 `发布任务表 publish_job.account_id`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9936
- 9943
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 发布
is_reusable_template: false
```

**类型：**`relation`。**业务含义：**账号。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-9C8EFE7EE361｜56.94 `发布任务表 publish_job.mode`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.94 `发布任务表 publish_job.mode`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9944
- 9951
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- api
- API
- 隐私
- 检索
- 发布
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**API/调度/人工。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-163222BF2CBD｜56.95 `发布任务表 publish_job.scheduled_at`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.95 `发布任务表 publish_job.scheduled_at`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9952
- 9959
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 发布
is_reusable_template: false
```

**类型：**`datetime`。**业务含义：**时间。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-9D6F7D77786B｜56.96 `发布任务表 publish_job.attempt`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.96 `发布任务表 publish_job.attempt`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9960
- 9967
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 重试
- 检索
- 发布
is_reusable_template: false
```

**类型：**`integer`。**业务含义：**重试次数。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-0025AAB8392D｜56.97 `发布任务表 publish_job.status`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.97 `发布任务表 publish_job.status`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9968
- 9975
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 发布
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**待执行/执行中/成功/失败/取消。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-93E12E08A704｜56.98 `发布任务表 publish_job.error_code`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.98 `发布任务表 publish_job.error_code`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9976
- 9983
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 发布
is_reusable_template: false
```

**类型：**`string`。**业务含义：**错误码。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-245FFD6C0E46｜56.99 `发布任务表 publish_job.response_snapshot`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.99 `发布任务表 publish_job.response_snapshot`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9984
- 9991
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 发布
is_reusable_template: false
```

**类型：**`json`。**业务含义：**平台响应。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-C7DBC0AE3549｜56.102 `互动表 interaction.post_id`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.102 `互动表 interaction.post_id`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10008
- 10015
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 互动
is_reusable_template: false
```

**类型：**`string`。**业务含义：**内容ID。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-4DEFC0F7445A｜56.103 `互动表 interaction.user_ref`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.103 `互动表 interaction.user_ref`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10016
- 10023
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 互动
is_reusable_template: false
```

**类型：**`string`。**业务含义：**脱敏用户标识。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-2629540B16E1｜56.105 `互动表 interaction.raw_text`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.105 `互动表 interaction.raw_text`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10032
- 10039
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 互动
is_reusable_template: false
```

**类型：**`text`。**业务含义：**原文。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-51B2FB319EED｜56.106 `互动表 interaction.intent`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.106 `互动表 interaction.intent`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10040
- 10047
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 互动
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**赞同/提问/异议/投诉/购买/垃圾。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-69D65F3BB178｜56.107 `互动表 interaction.sentiment`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.107 `互动表 interaction.sentiment`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10048
- 10055
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 互动
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**正/中/负。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-30D9D1FD8293｜56.109 `互动表 interaction.reply_status`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.109 `互动表 interaction.reply_status`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10064
- 10071
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- engagement
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 回复
- 互动
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**无需/待草拟/待人工/已回复。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-D0D315C4FFB5｜56.111 `线索表 lead.source_interaction_id`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.111 `线索表 lead.source_interaction_id`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10080
- 10087
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 线索
- 检索
- 互动
is_reusable_template: false
```

**类型：**`relation`。**业务含义：**来源互动。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-6A09A556BCEF｜56.112 `线索表 lead.source_content_id`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.112 `线索表 lead.source_content_id`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10088
- 10095
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 线索
- 检索
is_reusable_template: false
```

**类型：**`relation`。**业务含义：**来源内容。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-9ACC118DFD71｜56.113 `线索表 lead.persona_id`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.113 `线索表 lead.persona_id`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10096
- 10103
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- user_research
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 用户画像
- 自动化
- 工作流
- rag
- 隐私
- 线索
- 检索
is_reusable_template: false
```

**类型：**`relation`。**业务含义：**用户画像。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-4B2B8F08A808｜56.114 `线索表 lead.need`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.114 `线索表 lead.need`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10104
- 10111
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- user_research
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 需求
- 隐私
- 线索
- 检索
is_reusable_template: false
```

**类型：**`text`。**业务含义：**需求。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-D0AE99DD4DA1｜56.115 `线索表 lead.budget_signal`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.115 `线索表 lead.budget_signal`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10112
- 10119
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 线索
- 检索
is_reusable_template: false
```

**类型：**`text`。**业务含义：**预算信号。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-27AFC1948044｜56.117 `线索表 lead.score`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.117 `线索表 lead.score`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10128
- 10135
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- conversion
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 线索
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`number`。**业务含义：**线索分。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-BF3D32BB4218｜56.118 `线索表 lead.owner`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.118 `线索表 lead.owner`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10136
- 10143
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 线索
- 检索
is_reusable_template: false
```

**类型：**`user`。**业务含义：**跟进人。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-C16BC55856A9｜56.121 `指标表 metric_snapshot.entity_type`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.121 `指标表 metric_snapshot.entity_type`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10160
- 10167
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 指标
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**内容/账号/活动/产品。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-B4415F43F378｜56.122 `指标表 metric_snapshot.entity_id`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.122 `指标表 metric_snapshot.entity_id`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10168
- 10175
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 指标
is_reusable_template: false
```

**类型：**`string`。**业务含义：**对象ID。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-B18044294C6B｜56.124 `指标表 metric_snapshot.impressions`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.124 `指标表 metric_snapshot.impressions`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10184
- 10191
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 指标
is_reusable_template: false
```

**类型：**`number`。**业务含义：**曝光。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-A2427EDCF48B｜56.125 `指标表 metric_snapshot.views`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.125 `指标表 metric_snapshot.views`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10192
- 10199
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 指标
is_reusable_template: false
```

**类型：**`number`。**业务含义：**播放或阅读。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-983732EFF2B0｜56.126 `指标表 metric_snapshot.engagements`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.126 `指标表 metric_snapshot.engagements`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10200
- 10207
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 指标
- 互动
is_reusable_template: false
```

**类型：**`number`。**业务含义：**互动。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-E171AF71A2EF｜56.127 `指标表 metric_snapshot.clicks`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.127 `指标表 metric_snapshot.clicks`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10208
- 10215
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 指标
is_reusable_template: false
```

**类型：**`number`。**业务含义：**点击。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-0A1781FB1959｜56.128 `指标表 metric_snapshot.leads`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.128 `指标表 metric_snapshot.leads`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10216
- 10223
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 线索
- 检索
- 指标
is_reusable_template: false
```

**类型：**`number`。**业务含义：**线索。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-5387D7E6E011｜56.129 `指标表 metric_snapshot.orders`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.129 `指标表 metric_snapshot.orders`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10224
- 10231
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 指标
- 成交
is_reusable_template: false
```

**类型：**`number`。**业务含义：**成交。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-4A72A95C5E1E｜56.130 `指标表 metric_snapshot.revenue`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.130 `指标表 metric_snapshot.revenue`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10232
- 10239
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 指标
is_reusable_template: false
```

**类型：**`number`。**业务含义：**收入。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-04D016EDC9CD｜56.131 `指标表 metric_snapshot.cost`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.131 `指标表 metric_snapshot.cost`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10240
- 10247
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 指标
is_reusable_template: false
```

**类型：**`number`。**业务含义：**成本。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-C7C9881C030A｜56.133 `实验表 experiment.hypothesis`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.133 `实验表 experiment.hypothesis`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10256
- 10263
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 实验
is_reusable_template: false
```

**类型：**`text`。**业务含义：**假设。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-2511A8188C9B｜56.134 `实验表 experiment.variable`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.134 `实验表 experiment.variable`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10264
- 10271
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 实验
is_reusable_template: false
```

**类型：**`string`。**业务含义：**唯一主变量。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-C1BC02E8D584｜56.135 `实验表 experiment.control`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.135 `实验表 experiment.control`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10272
- 10279
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 实验
is_reusable_template: false
```

**类型：**`json`。**业务含义：**对照。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-118EC40FB0FC｜56.136 `实验表 experiment.variants`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.136 `实验表 experiment.variants`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10280
- 10287
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 实验
is_reusable_template: false
```

**类型：**`json[]`。**业务含义：**变体。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-88B80B5F2871｜56.137 `实验表 experiment.start_at`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.137 `实验表 experiment.start_at`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10288
- 10295
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 实验
is_reusable_template: false
```

**类型：**`datetime`。**业务含义：**开始。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-406E1F273B04｜56.138 `实验表 experiment.end_at`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.138 `实验表 experiment.end_at`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10296
- 10303
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 实验
is_reusable_template: false
```

**类型：**`datetime`。**业务含义：**结束。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-E04D0CDF1FA3｜56.139 `实验表 experiment.success_metric`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.139 `实验表 experiment.success_metric`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10304
- 10311
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- analytics_review
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 指标
- 实验
is_reusable_template: false
```

**类型：**`string`。**业务含义：**成功指标。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-F229DA8CEA7B｜56.140 `实验表 experiment.min_sample`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.140 `实验表 experiment.min_sample`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10312
- 10319
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 实验
is_reusable_template: false
```

**类型：**`number`。**业务含义：**最小样本。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-B180ECC8B333｜56.141 `实验表 experiment.result`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.141 `实验表 experiment.result`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10320
- 10327
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 实验
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**胜/负/无结论。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-9B419E3BD03C｜56.142 `实验表 experiment.learning`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.142 `实验表 experiment.learning`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10328
- 10335
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 实验
is_reusable_template: false
```

**类型：**`text`。**业务含义：**结论。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-B34D4AA8CEC9｜56.144 `知识条目表 knowledge_item.title`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.144 `知识条目表 knowledge_item.title`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10344
- 10351
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- title_hook
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
- 标题
is_reusable_template: false
```

**类型：**`string`。**业务含义：**知识标题。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-DE3F8DC227A8｜56.146 `知识条目表 knowledge_item.source_label`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.146 `知识条目表 knowledge_item.source_label`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10360
- 10367
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- E1
- P1
- V1
- W1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- W1
- V1
- P1
- E1
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**P1/V1/W1/E1。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-719EBF122B0C｜56.147 `知识条目表 knowledge_item.source_ref`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.147 `知识条目表 knowledge_item.source_ref`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10368
- 10375
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`text`。**业务含义：**来源。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-0358BDD00CF4｜56.148 `知识条目表 knowledge_item.topic_tags`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.148 `知识条目表 knowledge_item.topic_tags`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10376
- 10383
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`enum[]`。**业务含义：**主题。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-109635202751｜56.150 `知识条目表 knowledge_item.valid_from`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.150 `知识条目表 knowledge_item.valid_from`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10392
- 10399
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`date`。**业务含义：**生效。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-B844FD39CF93｜56.151 `知识条目表 knowledge_item.review_at`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.151 `知识条目表 knowledge_item.review_at`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10400
- 10407
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`date`。**业务含义：**复核。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-18CFAFFD33F0｜56.152 `知识条目表 knowledge_item.confidence`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.152 `知识条目表 knowledge_item.confidence`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10408
- 10415
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`number`。**业务含义：**置信度。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-4D4396A7D78E｜56.153 `知识条目表 knowledge_item.requires_verification`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.153 `知识条目表 knowledge_item.requires_verification`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10416
- 10423
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- 自动化
- 工作流
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`boolean`。**业务含义：**需否二次核验。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-AB2421490D5C｜56.155 `工作流运行表 workflow_run.workflow_id`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.155 `工作流运行表 workflow_run.workflow_id`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10432
- 10439
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 工作流
- agent
- 自动化
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`string`。**业务含义：**工作流。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-F21C04D5A28A｜56.156 `工作流运行表 workflow_run.trigger_id`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.156 `工作流运行表 workflow_run.trigger_id`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10440
- 10447
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 工作流
- agent
- 自动化
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`string`。**业务含义：**触发事件。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-A9898372FF3A｜56.159 `工作流运行表 workflow_run.status`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.159 `工作流运行表 workflow_run.status`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10464
- 10471
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 工作流
- agent
- 自动化
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**成功/部分成功/失败/人工接管。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-5AE4D84DAA33｜56.160 `工作流运行表 workflow_run.model_cost`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.160 `工作流运行表 workflow_run.model_cost`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10472
- 10479
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 工作流
- agent
- 自动化
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`number`。**业务含义：**模型成本。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-7DA25E7E9DD6｜56.161 `工作流运行表 workflow_run.api_cost`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.161 `工作流运行表 workflow_run.api_cost`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10480
- 10487
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 工作流
- agent
- 自动化
- rag
- api
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`number`。**业务含义：**接口成本。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-66913F06D852｜56.162 `工作流运行表 workflow_run.human_minutes`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.162 `工作流运行表 workflow_run.human_minutes`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10488
- 10495
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 工作流
- agent
- 自动化
- rag
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`number`。**业务含义：**人工分钟。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-B72AABEA5089｜56.163 `工作流运行表 workflow_run.error_class`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.163 `工作流运行表 workflow_run.error_class`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10496
- 10505
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 工作流
- agent
- 自动化
- rag
- api
- API
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**数据/模型/API/权限/平台/人工。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-26C28DBF0980｜57. 七节课程方法的自动化适配深拆附录

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 57. 七节课程方法的自动化适配深拆附录
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10506
- 10509
platforms:
- platform_agnostic
stages:
- automation_workflow
- interview_shooting
- publishing_distribution
content_type: checklist
evidence_labels:
- V1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 自动化
- agent
- 工作流
- 知识库
- V1
- 采访
- 拍摄
- 投流
- 定位
- 复盘
- 发布
- 互动
is_reusable_template: false
```

本附录来自七节新媒体课程深度知识库的工程化模块，并重新置于自动化运营语境中。[V1] 它用于补足自动化系统的业务前置能力：项目判断、定位、内容策划、采访、拍摄、素材工程、发布、互动与复盘。使用时应将每个模块接入前文定义的数据对象、Agent、工作流、人工闸门和审计机制。课程中的平台阈值、价格、投流和案例数据均属于经验口径，实际执行前必须核验当前规则。

## KB-FULL-663B881C9509｜标准交付物

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 账号运营与分发深拆-05｜账号周复盘
- 标准交付物
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 14443
- 14446
platforms:
- platform_agnostic
stages:
- automation_workflow
- analytics_review
- risk_compliance
content_type: template
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 复盘
- agent
- 自动化
- 工作流
- 风险
- 分发
is_reusable_template: false
```

- `账号周复盘_brief.md`：任务目标、边界、输入、假设、负责人和完成时间。
- `账号周复盘_checklist.csv`：逐项检查动作、证据、状态、风险和备注。

## KB-FULL-B97B6DEB201D｜58. PDF页码知识映射

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 58. PDF页码知识映射
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 14447
- 14461
platforms:
- platform_agnostic
stages:
- automation_workflow
- conversion
- business_strategy
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 自动化
- agent
- 一人公司
- 知识库
- 社群
- 复盘
- 商业
- 工作流
- 冷启动
- rag
- crm
- WF-006
- 需求
- 销售
- 转化
- 线索
is_reusable_template: false
```

本节用于RAG回溯原始PDF的位置，避免把二次工程化内容误认为原书原话。

| PDF页码 | 原始主题 | 本知识库的自动化转译 |
|---:|---|---|
| 3—5 | 一人公司、AI工具与操作系统定位 | 自动化系统的战略、工具、变现、品牌、协作与成长六层架构 |
| 6—11 | AI规模经济、低分发成本、远程基础设施、三类一人公司路径 | 自动化项目诊断、业务模式与最小闭环优先级 |
| 12—19 | AI虚拟团队地图、完整简报、内容、客服、再利用、销售文案、数据复盘 | Agent角色、brief字段、WF-006/007/009/016/022与人在回路 |
| 21—28 | 六类商业模式、需求验证、定价与冷启动 | 内容到产品、线索、成交、预售验证与CRM归因 |
| 29—35 | 个人品牌、1+1平台、信息/洞察/叙事、信任三阶段 | 品牌知识库、内容层次、平台选择、真实证据与低摩擦转化 |
| 36—43 | 慢游、基地、时区、异步协作、保险、税务、孤独 | 跨时区交接、书面记录、权限、合规与业务连续性；生活类信息不直接作为新媒体平台规则 |
| 44—50 | 学习飞轮、能量管理、季度复盘、社群与长期主义 | 知识回写、实验、成本治理、运营日历与季度系统审计 |
| 51—52 | 社群产品推广与版权说明 | 仅作为PDF的商业承接案例，不纳入通用效果承诺 |

## KB-FULL-400E5297BBCE｜59. 官方互联网资料登记

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 59. 官方互联网资料登记
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 14462
- 14478
platforms:
- xhs
- douyin
- bilibili
- tiktok
- youtube
- linkedin
stages:
- automation_workflow
- publishing_distribution
- knowledge_governance
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- api
- webhook
- 抖音
- 发布
- linkedin
- youtube
- tiktok
- agent
- 哔哩哔哩
- 自动化
- 工作流
- 小红书
- MCP
- CLI
- API
- AI
is_reusable_template: false
```

以下资料均为官方文档或官方开发者平台，检索日期为2026年7月15日。平台能力、权限、配额和版本在实施前仍需重新核验。

1. n8n Docs：《Tutorial: Build an AI workflow》《Advanced AI》《AI Workflow Builder》《Human-in-the-loop for tool calls》。
2. Notion Developers：《Using the Notion API》《Webhooks》《API versioning》《Upgrade guide 2026-03-11》。
3. Airtable Support：《Getting started with Airtable automations》《Incoming webhook trigger》《Webhooks API Overview》。
4. Make Developers：《Scenarios》《Make MCP Server》《Make CLI》。
5. Buffer Developers：《Quick Start》《Posts & Scheduling》《Create Text Post》《Create Image Post》。
6. OpenAI Developers：《Responses API》《Structured Outputs》《Batch API》《Safety best practices》；OpenAI Help：《API Key Safety》。
7. Google Developers：《YouTube Data API》《Videos: insert》《Thumbnails: set》《Captions: insert》。
8. TikTok for Developers：《Content Posting API》《Direct Post》《Upload draft》《Get post status》。
9. Microsoft Learn / LinkedIn：《Posts API》《Images API》《Documents API》《Social Metadata API》。
10. 抖音开放平台：《抖音内容发布接入方案》《发布内容至抖音》《代替用户发布内容到抖音》等能力说明。
11. 哔哩哔哩开放平台：账号授权、视频稿件管理、服务端投稿、稿件查询等官方能力。
12. 小红书开放平台：公开API、服务市场、小程序与电商相关开发文档；内容发布权限按当前官方开放范围核验。

## KB-FULL-A244ED804FFD｜60. 版本维护说明

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 60. 版本维护说明
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 14479
- 14486
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- publishing_distribution
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 工作流
- 自动化
- 知识库
- rag
- RAG
- 矩阵
- 归档
- 发布
- 互动
is_reusable_template: false
```

- `1.0.0`：整合PDF、七节新媒体课程知识库与2026年7月官方互联网资料，建立自动化全链路、30条工作流、平台适配、Agent、RAG、矩阵、案例、故障和实施路线。
- 每次平台接口、模型、工作流或品牌规则变化均提升版本号并写变更记录。
- 重大变更上线前运行回归评测；失效知识保留在归档区，不直接物理删除。
- 建议每月复核平台发布与互动能力，每季度复核工具、成本、权限和数据口径，每半年做一次知识库结构治理。

## KB-FULL-CBCD5ED12C3B｜61. 七节课程自动化运营深拆附录（二）

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 61. 七节课程自动化运营深拆附录（二）
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 14487
- 14493
platforms:
- wechat_private
stages:
- automation_workflow
- analytics_review
- paid_growth
content_type: platform_rule
evidence_labels:
- V1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 自动化
- 工作流
- 复盘
- agent
- 投流
- 状态机
- V1
- 私域
- 矩阵
- 直播
- 报价
- 归因
- 合规
- 分发
is_reusable_template: false
```

本附录继续补充账号运营、分发、直播、矩阵、投流、商务交付、私域与数据复盘等高颗粒度模块。[V1] 各模块中的动作应通过前文工作流状态机执行；涉及平台权限、投流阈值、报价、收入、分成与合规要求时，仅作为课程经验和工程参考，必须在当前项目中重新核验。

- `账号周复盘_experiment.yaml`：测试变量、对照、样本量、预算、周期、成功与止损条件。
- `账号周复盘_review.md`：结果、偏差、归因、保留动作、停止动作和下一轮计划。

## KB-FULL-C8C75B2D5DA0｜内容模型卡 095｜行业观点

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容模型卡 095｜行业观点
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20188
- 20200
platforms:
- platform_agnostic
stages:
- automation_workflow
- title_hook
- topic_planning
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 开头
- 自动化
- 工作流
- CTA
- 镜头
- 选题
- 转化
- 评论
- 矩阵
- 直播
- 发布
- 切片
is_reusable_template: false
```

- **适用目标**：用于拉新、建立专业度、增强信任或承接转化；发布前必须指定唯一主目标。
- **选题公式**：行业变化＋具体受影响人群＋可验证证据＋明确判断＋行动建议。
- **开头模板**：先给判断，再交代判断成立的证据和适用边界，避免只复述行业新闻。
- **主体结构**：变化事实→影响机制→常见误判→作者判断→案例验证→未来行动。
- **证据要求**：至少引用一项官方规则、公开数据、真实项目案例或连续观察记录；区分事实、推断与建议。
- **画面设计**：人物观点镜头与数据、新闻截图、产品演示交替出现；关键信息用简洁图表呈现。
- **CTA**：优先引导读者表达判断、收藏观察清单或领取行业跟踪模板。
- **变体测试**：测试趋势判断、利益影响、反常识结论三类开头，并保持论据主体一致。
- **失败信号**：只有情绪没有证据、观点与受众利益无关、预测口径过度确定、结论无法转成行动。
- **复用方法**：可改编为长文评论、短视频观点、直播圆桌、矩阵账号行业切片和客户简报。

## KB-FULL-D708802D8843｜内容模型卡 096｜反常识判断

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容模型卡 096｜反常识判断
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20201
- 20213
platforms:
- platform_agnostic
stages:
- automation_workflow
- title_hook
- topic_planning
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 开头
- 自动化
- 工作流
- CTA
- 销售
- 选题
- 评论
- 访谈
- 直播
- 实验
is_reusable_template: false
```

- **适用目标**：打破用户既有认知，建立差异化观点并引发高质量讨论。
- **选题公式**：主流认知＋相反结论＋成立条件＋证据链＋适用边界。
- **开头模板**：“大多数人认为A，但在B场景里，真正决定结果的是C。”
- **主体结构**：主流做法→为何失效→反例证据→新判断→执行步骤→不适用场景。
- **证据要求**：不得为了冲突而制造伪反常识；必须有项目数据、用户访谈、连续实验或公开资料支撑。
- **画面设计**：用左右对比、前后结果、错误路径与正确路径强化冲突。
- **CTA**：引导用户提交自己的场景，便于后续形成问答和案例内容。
- **变体测试**：分别测试直接否定、案例悬念、数据差异三种开头。
- **失败信号**：结论绝对化、反例样本过小、只制造争议不提供方法、评论区集中质疑证据。
- **复用方法**：可延展为系列辩论、深度文章、直播答疑和销售异议处理素材。

## KB-FULL-72A80432479A｜内容模型卡 097｜用户问答

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容模型卡 097｜用户问答
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20214
- 20226
platforms:
- platform_agnostic
stages:
- automation_workflow
- engagement
- user_research
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 知识库
- 工作流
- CTA
- 风险
- 需求
- 销售
- 选题
- 评论
- 直播
- 开头
- 图文
- 互动
is_reusable_template: false
```

- **适用目标**：覆盖真实搜索需求，降低理解成本，建立“懂用户问题”的专业形象。
- **选题公式**：用户原话＋问题场景＋决策难点＋可执行答案。
- **开头模板**：直接复述用户问题，并说明答案适用于谁、在什么条件下成立。
- **主体结构**：问题澄清→关键变量→分情况回答→操作步骤→风险提醒→下一步。
- **证据要求**：保留用户原始措辞并做匿名化处理；答案中引用真实经验或平台规则。
- **画面设计**：问题卡片、聊天截图脱敏版、步骤演示和结果页面交替呈现。
- **CTA**：引导用户留言同类问题或提交必要背景，不诱导无意义互动。
- **变体测试**：比较“直接答案”“先指出误区”“分场景回答”的留存和收藏差异。
- **失败信号**：回答过于泛化、忽略问题条件、只讲原则不讲动作、评论区反复追问基础步骤。
- **复用方法**：沉淀为FAQ、客服知识库、直播题库、搜索型图文和销售异议库。

## KB-FULL-16913E58E8AF｜内容模型卡 098｜成本拆解

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容模型卡 098｜成本拆解
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20227
- 20239
platforms:
- platform_agnostic
stages:
- automation_workflow
- title_hook
- business_strategy
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 工作流
- CTA
- 销售
- 选题
- 直播
- 标题
- 报价
- 开头
- 商业
is_reusable_template: false
```

- **适用目标**：帮助用户评估投入产出，增强商业决策内容的可信度。
- **选题公式**：目标结果＋完整成本项＋隐性成本＋收益区间＋回收周期。
- **开头模板**：“完成这件事真正要付出的，不只有表面的X元，还包括三类容易忽略的成本。”
- **主体结构**：目标定义→显性成本→隐性成本→机会成本→收益测算→敏感性分析→决策建议。
- **证据要求**：标明数据时间、币种、样本和假设；课程或案例数字不得被当作普遍承诺。
- **画面设计**：表格、成本瀑布图、不同方案对比和计算过程。
- **CTA**：提供可复制的成本测算表或邀请用户输入自己的参数。
- **变体测试**：测试总价冲击、隐性成本、投入回报三类标题。
- **失败信号**：遗漏关键成本、用极端案例代表平均水平、收益预测没有假设、数字口径前后不一致。
- **复用方法**：可转成报价说明、项目预算、客户提案、直播算账环节和销售页面FAQ。

## KB-FULL-74FA50637B54｜内容模型卡 099｜失败复盘

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容模型卡 099｜失败复盘
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20240
- 20252
platforms:
- platform_agnostic
stages:
- automation_workflow
- analytics_review
- title_hook
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 复盘
- 开头
- 自动化
- 工作流
- CTA
- 选题
- 评论
- 包装
is_reusable_template: false
```

- **适用目标**：通过透明经验建立信任，形成可迁移的避坑方法。
- **选题公式**：原目标＋错误决策＋损失结果＋根因＋修复动作＋复测结果。
- **开头模板**：先交代具体损失或失败结果，再说明这次复盘能帮助哪类人避免什么代价。
- **主体结构**：背景→当时判断→执行过程→失败信号→根因→修复→再次验证→边界。
- **证据要求**：保留时间、数据、决策依据和关键材料；不得把无法验证的故事包装成真实案例。
- **画面设计**：时间线、错误版本、后台数据、修复前后对比。
- **CTA**：引导用户对照检查自己的项目，而非只留下情绪化评论。
- **变体测试**：比较损失数字、错误决定、意外结果三类开头。
- **失败信号**：只讲惨痛不讲根因、甩锅外部环境、修复动作不可复用、结论与证据不匹配。
- **复用方法**：可进入团队复盘库、培训案例、风控清单和Agent异常诊断语料。

## KB-FULL-8B80E6109416｜内容模型卡 100｜幕后过程

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 内容模型卡 100｜幕后过程
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20253
- 20267
platforms:
- platform_agnostic
stages:
- automation_workflow
- title_hook
- conversion
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 开头
- 自动化
- 工作流
- CTA
- 需求
- 镜头
- 销售
- 选题
- 转化
- 复盘
- 商业
is_reusable_template: false
```

- **适用目标**：展示真实生产过程、团队能力和质量标准，增强信任与转化。
- **选题公式**：一个最终成果＋关键过程节点＋困难与取舍＋验收标准。
- **开头模板**：先展示最终结果，再倒推“它是如何一步步被做出来的”。
- **主体结构**：任务背景→准备→关键操作→问题→调整→交付→复盘。
- **证据要求**：使用真实素材、版本记录、操作画面和决策说明；涉及客户信息必须脱敏并获得必要授权。
- **画面设计**：屏幕录制、现场花絮、版本对比、流程板和负责人讲解。
- **CTA**：引导用户查看完整案例、领取流程模板或预约需求诊断。
- **变体测试**：测试结果先行、过程冲突、工具揭秘三类开头。
- **失败信号**：过程流水账、缺少决策解释、商业秘密泄露、镜头信息多但没有主线。
- **复用方法**：可改编为品牌纪录短片、招聘内容、客户案例、课程演示和销售证明材料。

---

## KB-FULL-FE4DFE8E35BB｜结语：把自动化建设成可审计的运营系统

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 结语：把自动化建设成可审计的运营系统
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20268
- 20283
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- analytics_review
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 自动化
- 知识库
- 提示词版本
- 选题
- 复盘
- 工作流
- api
- 脚本
- 矩阵
- 指标
- 投放
- 审核
- 商业
- 合规
- 发布
is_reusable_template: false
```

自动化新媒体运营的目标不是尽可能减少人工，而是把重复劳动交给系统，把判断、创意、关系、审美和异常责任留给人。一个可靠的系统应同时具备以下能力：

1. 每项任务都有明确输入、状态、负责人、截止时间和验收标准。
2. 每次模型生成都能追溯提示词版本、知识来源、模型版本和人工修改记录。
3. 每次发布都遵守平台授权、素材规格、审核和账号安全要求。
4. 每条内容都能连接到选题依据、目标受众、商业目标和后续数据。
5. 每个异常都有告警、暂停、人工接管、恢复和复盘路径。
6. 每次数据复盘都能产生下一轮选题、脚本、矩阵、投放或产品调整动作。
7. 每条高价值经验都能结构化回写知识库，并通过评测后进入Agent正式调用范围。

本知识库应作为持续更新的“运营操作系统”使用。平台规则、API能力、模型版本、费用、指标基准和合规要求均属于时效性知识；上线前必须以当期官方文档、账号后台和组织内部制度为准。

**文档结束。**

## KB-FULL-5B1BFF4E6C3E｜41.3 活动工作流状态

```yaml
title_path:
- 41. 自动化和RAG的增量数据模型
- 41.3 活动工作流状态
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21736
- 21743
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 自动化
- 工作流
- rag
is_reusable_template: false
```

`idea → research → approved → design → configuration → material_production → preflight → warmup → live → conversion → fulfillment → followup → retrospective → archived`

每次状态变化记录：

`from_status, to_status, actor, timestamp, evidence, reason, approval, incident`

## KB-FULL-A1B10F30B01E｜41.5 Agent新增能力

```yaml
title_path:
- 41. 自动化和RAG的增量数据模型
- 41.5 Agent新增能力
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21759
- 21775
platforms:
- xhs
stages:
- automation_workflow
- risk_compliance
- knowledge_governance
content_type: template
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 自动化
- 小红书
- rag
- 风险
- 采访
- 定位
is_reusable_template: false
```

- 创始人IP定位Agent
- 个人故事采访Agent
- 小红书Brief Agent
- 新品上市排期Agent
- 活动PMO Agent
- 会员权益设计Agent
- RFM与下一动作Agent
- 利润与LTV Agent
- 绩效审计Agent
- 历史模板风险校正Agent

每个Agent必须输出来源文件、来源标签、时效、假设和人工审批点。

---

## KB-XIXI-1DEB027A81EE｜0.1 知识证据标签

```yaml
title_path:
- 0. 文档定位
- 0.1 知识证据标签
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 56
- 65
platforms:
- platform_agnostic
stages:
- automation_workflow
- script_copy
- editing_packaging
content_type: schema
evidence_labels:
- C1
- C2
- E1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- E1
- C2
- C1
- 定位
- 字幕
- 口播
is_reusable_template: false
```

为避免Agent把课程经验、个案数据和工程化推导混为一谈，本文采用三类标签：

- **[C1｜课程明确]**：视频、字幕、PPT或讲师口播明确提出。
- **[C2｜案例归纳]**：由课程案例、演示和多个片段交叉整理得到。
- **[E1｜工程化展开]**：不额外引入新的平台结论，仅把课程方法拆成可执行步骤、字段、闸门、决策树和Agent协议。

Agent输出时应优先引用C1和C2。E1用于执行，不应伪装成讲师逐字原话。

## KB-XIXI-D3B6B1C24809｜25.1 Agent不应只有一个“大提示词”

```yaml
title_path:
- 25. Agent系统设计
- 25.1 Agent不应只有一个“大提示词”
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1972
- 1994
platforms:
- wechat_private
stages:
- automation_workflow
- editing_packaging
- topic_planning
content_type: agent_protocol
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 脚本
- 定位
- 复盘
- 自然流
- 需求
- 镜头
- 采访
- 选题
- 转化
- 谈单
- 评论
- 线索
- 私域
- 矩阵
- 直播
is_reusable_template: false
```

建议拆成以下模块：

1. **项目诊断Agent**：判断项目是否值得进入；
2. **IP资产Agent**：抽取人物经历、能力、证据和边界；
3. **定位Agent**：生成并评分定位方案；
4. **内容战略Agent**：生成母题、栏目和内容配比；
5. **选题Agent**：生成、评分、去重和排期；
6. **采访Agent**：生成问题、追问树和现场提示；
7. **脚本/划稿Agent**：从转写中抽取主题和重组；
8. **拍摄Agent**：生成场景、镜头和设备清单；
9. **剪辑质检Agent**：审查开头、结构、字幕、标题和封面；
10. **发布运营Agent**：生成文案、话题、评论互动和排期；
11. **流量Agent**：判断自然流问题、投流条件和实验；
12. **直播Agent**：生成脚本、产品循环和复盘；
13. **私域转化Agent**：标签线索、匹配产品、回流问题；
14. **谈单Agent**：需求诊断、合作模式、报价边界；
15. **矩阵Agent**：选择拓扑、账号角色和上线节奏；
16. **投放素材Agent**：拆解和生成测试变量；
17. **数据复盘Agent**：从内容、用户、商业三层给结论；
18. **合规Agent**：拦截敏感和不可证实内容。

## KB-XIXI-C7064C6AB902｜25.4 回答协议

```yaml
title_path:
- 25. Agent系统设计
- 25.4 回答协议
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2026
- 2037
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: schema
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
is_reusable_template: false
```

Agent必须：

- 先判断项目处于哪个阶段；
- 说明依赖哪些输入；
- 区分课程明确内容、案例经验和工程化建议；
- 给出步骤、输出物、检查点和下一动作；
- 对时效性平台结论提醒二次核验；
- 不承诺播放、涨粉、GMV和收益；
- 信息不足时指出缺失字段，不能凭空补全。

## KB-XIXI-EF735E8F26C0｜32. 专题强化二：单账号0—1的30／60／90天执行路线

```yaml
title_path:
- 32. 专题强化二：单账号0—1的30／60／90天执行路线
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2765
- 2770
platforms:
- platform_agnostic
stages:
- automation_workflow
content_type: sop
evidence_labels:
- E1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- E1
is_reusable_template: false
```

**[E1｜沿七课流程工程化展开]**

该路线用于帮助Agent将课程方法转为项目日程。具体数量应根据IP时间和团队产能调整。

## KB-XIXI-3421694C865C｜36.6 Agent角色拆分

```yaml
title_path:
- 36. 专题强化六：Agent与RAG知识工程落地方案
- 36.6 Agent角色拆分
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 3735
- 3749
platforms:
- wechat_private
stages:
- automation_workflow
- topic_planning
- live_streaming
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 直播
- 定位
- 风险
- 采访
- 选题
- 矩阵
- 拍摄
- 发布
- 自然流
- rag
- 谈单
- 脚本
- 私域
- 热点
- 母题
is_reusable_template: false
```

| Agent | 主要职责 | 关键输入 | 关键输出 |
|---|---|---|---|
| 项目诊断Agent | 评估业务、产品、IP和风险 | 项目资料 | 筛选结论和缺口 |
| 定位策划Agent | 用户、定位、母题、栏目 | IP档案、产品 | 定位方案和选题架构 |
| 采访Agent | 提纲、追问、现场控制 | 选题和人物档案 | 采访提纲与追问树 |
| 生产Agent | 拍摄、素材、划稿、剪辑 | 拍摄包和原素材 | 制作任务单 |
| 发布运营Agent | 标题、封面、文案和排期 | 成片和平台 | 发布卡和互动计划 |
| 流量Agent | 自然流、热点、投流诊断 | 内容数据 | 流量实验和下一动作 |
| 直播私域Agent | 直播脚本、承接、标签 | 产品和用户问题 | 直播与跟进SOP |
| 商务Agent | 谈单、报价、边界 | 客户信息 | 合作方案和风险条款 |
| 矩阵Agent | 账号角色、排期、归因 | 已验证模型 | 矩阵章程和试运行计划 |
| 复盘Agent | 汇总内容和商业数据 | 多源数据 | 学习规则和知识回写 |

## KB-XIXI-2070608DC34E｜36.7 Agent编排协议

```yaml
title_path:
- 36. 专题强化六：Agent与RAG知识工程落地方案
- 36.7 Agent编排协议
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 3750
- 3775
platforms:
- platform_agnostic
stages:
- automation_workflow
- script_copy
- risk_compliance
content_type: risk_control
evidence_labels:
- C1
- C2
- E1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- rag
- E1
- C2
- C1
- 风险
- 编排
- 文案
- 指标
is_reusable_template: false
```

```yaml
agent_run:
  task_id: ""
  user_goal: ""
  project_stage: ""
  missing_inputs: []
  retrieved_chunks: []
  evidence_distribution:
    C1: 0
    C2: 0
    E1: 0
  assumptions: []
  diagnosis: ""
  decision: ""
  plan: []
  deliverables: []
  metrics: []
  risks: []
  verification_needed: []
  writeback: []
```

Agent不得只输出文案。对于运营任务，至少应包含判断、流程、交付物、指标和风险。

## KB-XIXI-D05C464095E8｜一、文档用途与使用边界

```yaml
title_path:
- 一、文档用途与使用边界
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4132
- 4141
platforms:
- platform_agnostic
stages:
- automation_workflow
- business_strategy
- knowledge_governance
content_type: schema
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 账号定位
- 知识库
- 工作流
- rag
- 采访
- 选题
- 谈单
- 直播
- 指标
- 拍摄
- 报价
- 定位
- 字幕
- 商业
- 剪辑
is_reusable_template: false
```

本文件将七节课程整理为适合大语言模型、知识库Agent、RAG系统和新媒体工作流Agent学习的结构化文本。内容重点保留：

- 课程提出的核心概念、职业认知与判断逻辑；
- 可复用的账号定位、采访、拍摄、剪辑、运营、直播、谈单与商业化SOP；
- PPT中的清单、案例、数据指标、报价方式、职业阶段模型和选题公式；
- 实拍字幕与屏幕演示中能够确认的方法、流程与案例；
- 适合Agent执行的条件判断、输入字段、输出模板和检查清单。

## KB-XIXI-78F0BC91A8D6｜1.1 重要说明

```yaml
title_path:
- 一、文档用途与使用边界
- 1.1 重要说明
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4142
- 4150
platforms:
- platform_agnostic
stages:
- automation_workflow
- paid_growth
- risk_compliance
content_type: platform_rule
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 放量
- 报价
- 投流
- 成交
- 审核
- 字幕
is_reusable_template: false
```

1. 当前已收到第1—7课，共7个视频，课程总时长约9小时01分钟。
2. 本稿是面向Agent学习的“知识抽取稿”，重点是结构、方法和可执行规则，不是逐字逐句的完整音频转写稿。
3. 第一课没有独立字幕轨，主要依据PPT、屏幕演示、案例页面和可确认的课程表达进行整理；无法稳定辨识的小字未擅自补写。
4. 投流金额、数据阈值、平台审核、导流方式、报价、薪资和案例收入均来自课程讲授时的经验口径。平台规则和市场价格会变化，Agent实际应用时必须再次核验。
5. 播放量、涨粉、获客和成交案例属于个案材料，不应被Agent转换为无条件保证，也不能直接外推到所有行业、账号和团队。
6. 课程中部分平台判断带有明确年份背景。Agent引用时应保留时间戳，并优先使用最新官方规则和实时数据修正。

## KB-XIXI-0C2DF2D7263C｜4.2.4 Agent应提炼的趋势判断

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.2 IP发展的三个阶段
- 4.2.4 Agent应提炼的趋势判断
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4256
- 4273
platforms:
- wechat_private
stages:
- automation_workflow
- private_domain_crm
- live_streaming
content_type: principle
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 私域
- 直播
- 商业
is_reusable_template: false
```

课程的趋势判断可以抽象为：

```text
娱乐流量红利
→ 专业内容红利
→ 商业闭环红利
→ 专业能力与信任资产成为长期竞争力
```

Agent不能把“做IP”理解为单纯涨粉。成熟IP至少需要同时处理四个问题：

- 用户为什么看；
- 用户为什么信；
- 用户为什么持续关注；
- 用户如何进入产品、服务、直播或私域。

## KB-XIXI-85E524364462｜4.6.3 Agent晋升诊断公式

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.6 职业发展地图
- 4.6.3 Agent晋升诊断公式
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4449
- 4461
platforms:
- platform_agnostic
stages:
- automation_workflow
- paid_growth
- conversion
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 转化
- 放量
is_reusable_template: false
```

```text
当前阶段
= 可独立承担的链路长度
+ 是否有0—1案例
+ 是否有可验证结果
+ 是否能获得客户
+ 是否能管理转化和团队
```

Agent不能只根据粉丝量或单条播放量判断职业层级。

## KB-XIXI-1A6D502FCBF8｜目标

```yaml
title_path:
- 深度模块：Agent与RAG工程深拆
- Agent与RAG工程深拆-02｜课程原生与外部知识分层
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 13617
- 13619
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
content_type: platform_rule
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- rag
is_reusable_template: false
```

避免Agent把讲师经验、平台规则和工程化建议混为同一权威层级。

## KB-XIXI-7BCD831058D2｜目标

```yaml
title_path:
- 深度模块：Agent与RAG工程深拆
- Agent与RAG工程深拆-03｜Agent角色与任务路由
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 13693
- 13695
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
- topic_planning
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- rag
- 采访
- 选题
- 矩阵
- 直播
- 投放
- 定位
is_reusable_template: false
```

将定位、选题、采访、制作、运营、直播、矩阵、投放和商务分配给专门Agent。

## KB-XIXI-DD7FDA80C252｜目标

```yaml
title_path:
- 深度模块：Agent与RAG工程深拆
- Agent与RAG工程深拆-07｜评测集与Agent验收
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 13997
- 13999
platforms:
- platform_agnostic
stages:
- automation_workflow
- knowledge_governance
content_type: checklist
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- rag
is_reusable_template: false
```

用真实业务问题测试召回完整性、建议可执行性和来源准确性。

## KB-XIXI-DD7C6CBEACB5｜W1-04 自动化投放与素材优选

```yaml
title_path:
- 外部官方资料补充与时效性说明
- W1-04 自动化投放与素材优选
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 17018
- 17021
platforms:
- platform_agnostic
stages:
- automation_workflow
- paid_growth
- knowledge_governance
content_type: guidance
evidence_labels:
- W1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 自动化
- 投放
- 知识库
- W1-04
- 转化
is_reusable_template: false
```

巨量学官方资料把自动化投放描述为覆盖创编、起量、预算调控和投中诊断的产品组合。知识库因此增加自动化能力的使用边界：自动化可以提升操作效率，但不能替代产品、素材、转化事件和承接链路的正确性。
