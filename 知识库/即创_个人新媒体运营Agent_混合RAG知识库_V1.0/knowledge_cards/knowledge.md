---
title: 即创混合RAG知识卡｜knowledge
schema_version: 1.0.0
build_date: 2026-07-29
chunk_count: 33
---

# knowledge 知识卡

> 每个二级标题对应一个可独立检索的知识块。JSONL与SQLite中的chunk_id与此处一致。

## KB-DIST-377829F29EA8｜一、 底层架构：双塔召回模型（Two-Tower）

```yaml
title_path:
- 新媒体运营关键点
- 抖音：“深度价值挖掘”
- 一、 底层架构：双塔召回模型（Two-Tower）
source_id: distribution_rules_unverified
source_file: 推流规则(1).md
source_lines:
- 122
- 126
platforms:
- douyin
stages:
- knowledge_governance
- title_hook
- script_copy
content_type: platform_rule
evidence_labels:
- M1
status: verification_required
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 向量
- 账号标签
- 内容标签
- OCR
- NLP
- ASR
- 评论
- 标题
- 文案
- 抖音
- 字幕
is_reusable_template: false
```

算法摒弃了以往简单的人工标签匹配逻辑，采用双塔召回模型：
- 用户塔：根据用户观看时长、点赞、评论、收藏、分享、搜索等行为形成兴趣标签，并结合账号历史内容形成账号标签，生成动态用户向量。
- 内容塔：平台会综合视频标题、文案、话题标签、字幕、语音、画面内容及背景音乐等多模态信息，利用 NLP、OCR、ASR 及计算机视觉等技术生成内容标签，生成内容向量。
- 匹配机制：通过计算两个向量在空间中的余弦相似度进行毫秒级匹配，大幅降低了信息茧房效应，提升了内容与潜在兴趣用户的匹配精度。

## KB-FULL-2B5E776E34E2｜总说明：这不是模板堆叠，而是一套可运行的运营操作系统

```yaml
title_path:
- 总说明：这不是模板堆叠，而是一套可运行的运营操作系统
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 17
- 29
platforms:
- douyin
- wechat_private
stages:
- knowledge_governance
- automation_workflow
- publishing_distribution
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: true
requires_verification: true
risk_level: critical
keywords:
- 知识库
- agent
- 风险
- 私域
- 直播
- 市场研究
- 复盘
- 发布时间
- 发布
- 企业微信
- 自动化
- 状态机
- 工作流
- rag
- PDF
- 销售
is_reusable_template: false
```

本知识库对上传文件夹中的表格、PDF、文档、课件和图片资产进行了全量盘点。原始资料覆盖短视频账号策划、抖音起号、脚本、拍摄、剪辑、直播、私域、企业微信、社群、裂变、活动、销售、数据、绩效与项目管理。由于资料主要形成于2018—2021年前后，其中既有仍然有效的运营基本功，也包含已经过时的平台经验、难以验证的经验阈值，以及“水军、虚拟下单、刷量、搬运伪原创”等不应执行的高风险做法。

本知识库因此采用“提取—校正—重构—工程化”四步法：

1. **提取**：保留原模板中的字段、流程、角色、表单、数据口径和案例经验。
2. **校正**：将固定发布时间、所谓养号秘诀、首五条决定论、绝对播放阈值等内容降级为历史经验，不作为现行规则。
3. **重构**：把零散表格连成从市场研究到流量承接、从短视频到直播私域、从发布到复盘的闭环。
4. **工程化**：补充状态机、决策门、异常处理、数据字典、Agent输入输出、RAG元数据和自动化工作流。

知识库的目标不是告诉执行者“多发内容、做好互动、持续复盘”这类口号，而是回答：谁在什么时候，基于什么输入，按什么顺序做哪些动作；每一步交付什么；用什么数据判断继续、修改或停止；发生异常时谁接管；哪些内容必须人工确认；哪些旧方法已经失效或存在风险。

## KB-FULL-D8F70E0F7D27｜19.3 元数据

```yaml
title_path:
- 19. 数据库与RAG知识工程
- 19.3 元数据
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 750
- 753
platforms:
- platform_agnostic
stages:
- knowledge_governance
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- rag
is_reusable_template: false
```

`knowledge_id, title, domain, subdomain, platform, lifecycle_stage, content_type, source_file, source_layer, source_date, effective_date, expiry_date, confidence, risk_level, audience, task, prerequisites, inputs, outputs, metrics, owner, reviewer, version, related_ids, keywords`。

## KB-FULL-4B5D3B98319F｜19.4 检索优先级

```yaml
title_path:
- 19. 数据库与RAG知识工程
- 19.4 检索优先级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 754
- 757
platforms:
- platform_agnostic
stages:
- knowledge_governance
- risk_compliance
- automation_workflow
content_type: risk_control
evidence_labels:
- D1
- E1
- F1
- F2
- H1
- M1
- O1
status: blocked_reference
time_sensitive: true
requires_verification: true
risk_level: critical
keywords:
- agent
- rag
- F2
- 检索
- 实验
- d1
is_reusable_template: false
```

当前官方O1 > 已批准企业规则E1 > 文件中仍有效的F1/F2 > 历史H1 > 实验M1。涉及平台接口、规格、法律和限制时，若知识日期过旧，Agent应提示核验而不是直接回答。D1始终阻断执行。

## KB-FULL-EC1040B2BD8F｜20. 一百套可执行SOP卡

```yaml
title_path:
- 20. 一百套可执行SOP卡
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 768
- 771
platforms:
- platform_agnostic
stages:
- knowledge_governance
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
- 检索
- 编排
- 指标
- 实验
- 合规
is_reusable_template: false
```

以下卡片用于Agent检索和任务编排。所有指标阈值必须由项目基线和实验设定，卡片不给出所谓“行业必过线”。每张卡执行前先检索平台与合规规则。

## KB-FULL-F2FF0DEA241D｜25. 上传文件全量目录与建议检索标签（1/20）

```yaml
title_path:
- 25. 上传文件全量目录与建议检索标签
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2714
- 3011
platforms:
- platform_agnostic
stages:
- knowledge_governance
- risk_compliance
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 检索
- rag
- 风险
is_reusable_template: false
```

以下目录用于RAG来源追踪。文件名中带有年份、旧工具、联系方式或历史营销表达，不代表其内容在当前仍有效。检索时必须同时带来源标签与风险标签。

## KB-FULL-2F6BD7AC5B40｜32.1 逐步实施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 32.1 逐步实施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5260
- 5272
platforms:
- platform_agnostic
stages:
- knowledge_governance
- automation_workflow
- publishing_distribution
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 知识库
- agent
- 自动化
- 工作流
- 检索
- 向量
- 发布
is_reusable_template: false
```

1. 收集候选知识并标记来源。
2. 区分事实、经验、偏好、平台规则和假设。
3. 合并重复条目并保留版本。
4. 为平台规则设置复核日期和需核验标记。
5. 人工批准后进入知识库。
6. 生成嵌入并写入向量库。
7. 更新检索测试集。
8. 运行回归评测，确认新知识未破坏旧任务。
9. 发布知识库版本说明。
10. 旧条目软删除或标记失效。

## KB-FULL-2817D6ADEE78｜38.4 检索路由

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 38.4 检索路由
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6337
- 6346
platforms:
- platform_agnostic
stages:
- knowledge_governance
- automation_workflow
- risk_compliance
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 检索
- agent
- 风险
- 品牌声音
- 自动化
- 工作流
- 互动
is_reusable_template: false
```

1. 识别用户问题属于战略、内容、平台、技术、数据、互动或风险；
2. 识别平台和时间要求；
3. 先检索项目专属知识，再检索通用方法；
4. 时效问题只返回`current`且复核日期有效的规则卡；
5. 输出前检索品牌声音与风险边界；
6. 若来源冲突，优先级为：当前官方资料＞项目内部已核验事实＞课程经验＞工程建议；
7. 无证据时明确询问或返回待核验。

## KB-FULL-43510527444E｜38.5 混合检索

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 38.5 混合检索
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6347
- 6353
platforms:
- platform_agnostic
stages:
- knowledge_governance
- automation_workflow
- topic_planning
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 检索
- agent
- 自动化
- 工作流
- 关键词
- 选题
- 向量
is_reusable_template: false
```

- 关键词检索适合产品名、平台名、错误码、字段名；
- 向量检索适合用户问题、案例、语义相近选题；
- 元数据过滤保证平台、时间、权限和项目正确；
- 重排序模型优先考虑来源权威、时效和任务匹配。

## KB-FULL-C5B8E9871509｜50.1 模型生成大量空话

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 50.1 模型生成大量空话
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7392
- 7407
platforms:
- platform_agnostic
stages:
- knowledge_governance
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
- 检索
- 提示词版本
- agent
- 品牌声音
- 自动化
- rag
- 指标
is_reusable_template: false
```

**常见原因：**简报缺少用户、证据和约束；RAG检索过宽；品牌声音过于抽象。

**诊断步骤：**

1. 查工作流运行日志、提示词版本、知识检索结果和人工修改；
2. 区分数据、模型、流程、权限、平台和业务根因；
3. 找到第一次异常发生的节点，不只修复最后表现；
4. 评估影响范围并决定继续、降级或暂停；
5. 修复后用历史案例回归测试。

**处置：**补全brief；限制检索；要求逐段证据；用最终稿与原稿差异更新规则。

**预防：**为该故障建立监控指标、阈值、负责人和演练案例，写入事故库并关联受影响工作流。

## KB-FULL-8565C18F45DC｜56.84 `素材表 asset.storage_url`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.84 `素材表 asset.storage_url`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 9864
- 9871
platforms:
- platform_agnostic
stages:
- knowledge_governance
- automation_workflow
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- rag
- agent
- 自动化
- 工作流
- 隐私
- 检索
is_reusable_template: false
```

**类型：**`string`。**业务含义：**对象存储地址。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-0BE4FC683B2C｜32.4 新品上市四周SOP

```yaml
title_path:
- 32. 小红书0—1、内容生产与新品上市系统
- 32.4 新品上市四周SOP
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20728
- 20731
platforms:
- xhs
stages:
- knowledge_governance
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 知识库
- 小红书
is_reusable_template: false
```

补充资料将新品上市拆为上市前一个月、前7天和上市后7—10天。本知识库采用以下结构：

## KB-FULL-40CE408294C7｜41.1 新增对象

```yaml
title_path:
- 41. 自动化和RAG的增量数据模型
- 41.1 新增对象
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21690
- 21710
platforms:
- platform_agnostic
stages:
- knowledge_governance
- automation_workflow
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 自动化
- 知识库
- rag
is_reusable_template: false
```

在主知识库数据对象基础上增加：

- `ip_asset`
- `positioning_hypothesis`
- `brand_story`
- `content_brief`
- `launch_plan`
- `campaign_rule`
- `material_request`
- `membership_tier`
- `points_ledger`
- `growth_value_ledger`
- `rfm_snapshot`
- `next_best_action`
- `performance_scorecard`
- `profit_model`
- `ltv_model`
- `source_template`

## KB-FULL-D1FD294C6124｜SUP-001｜补充资料接入与去重审计

```yaml
title_path:
- 42. 增补材料衍生的50套高颗粒度SOP卡
- SUP-001｜补充资料接入与去重审计
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21778
- 21798
platforms:
- platform_agnostic
stages:
- knowledge_governance
- risk_compliance
- analytics_review
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 知识库
- agent
- 风险
- 指标
- rag
- SUP-001
- SF2
- 标题
is_reusable_template: false
```

- **知识域**：知识工程
- **触发条件**：收到新的压缩包、模板包或案例库。
- **必要输入**：文件清单、原知识库、文件时间、平台与行业。
- **执行步骤**：

1. 生成文件哈希、扩展名、大小、页数/工作表数和可读取状态。
2. 按文件名与内容建立主题标签，识别同名、同模板和不同年份版本。
3. 抽取表头、流程、公式、案例、话术、指标和风险做法。
4. 将内容标为SF1、SF2、SH1或SE1；无法读取的文件只保留索引。
5. 与原知识库比对，形成新增、修订、冲突和废弃清单。
6. 经人工审阅后进入RAG，保留source_file与source_sheet。

- **交付物**：资产清单、差异报告、知识条目、不可读取清单。
- **指标**：读取成功率、重复识别率、来源可追溯率、冲突关闭率。
- **关键风险**：把文件标题当内容；把历史阈值当规则；无法读取却推测内容。
- **来源**：补充.zip全量资产；主知识库第0、19章
- **Agent执行要求**：输出时必须附项目、平台、用户阶段、负责人、截止时间、数据口径、人工闸门和回写位置；未取得必要输入时不得自行补造。

## KB-FULL-A07B73C6D74C｜SRC｜抖音短视频平台运营策略表.xls

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜抖音短视频平台运营策略表.xls
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23980
- 23987
platforms:
- douyin
stages:
- knowledge_governance
- risk_compliance
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 抖音
- 知识库
- SRC
- 风险
- 检索
is_reusable_template: false
```

- **分类**：抖音短视频
- **结构**：文件类型：.xls；读取状态：encrypted
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**读取说明**：该文件为加密、图片型或文本层极少的资料。本知识库仅保留文件级索引；相关知识由视觉检查或同类模板交叉归纳，不推测未读取文本。

## KB-FULL-3301150F6CBA｜44.1 Agent检索顺序

```yaml
title_path:
- 44. 增补融合版最终使用协议
- 44.1 Agent检索顺序
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28783
- 28792
platforms:
- platform_agnostic
stages:
- knowledge_governance
- risk_compliance
- automation_workflow
content_type: schema
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 检索
- agent
- 风险
- 知识库
- SOP
- 指标
is_reusable_template: false
```

1. 先识别平台、行业、业务阶段、用户阶段、任务和风险。
2. 检索当前官方规则与企业内部批准规则。
3. 检索主知识库中对应的定义、SOP、决策树和表单。
4. 检索本增补卷的高颗粒度SOP卡。
5. 必要时进入来源卡，核对具体文件和工作表字段。
6. 检查内容年份、适用条件、风险和是否有冲突。
7. 输出“动作、负责人、时间、交付物、指标、停止条件、人工闸门和回写位置”。

## KB-XIXI-8B89CF43C06D｜0. 文档定位

```yaml
title_path:
- 0. 文档定位
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 34
- 55
platforms:
- xhs
- wechat_private
stages:
- knowledge_governance
- business_strategy
- topic_planning
content_type: agent_protocol
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- rag
- agent
- 项目筛选
- 账号定位
- 素材管理
- 定位
- 商业
- 产品阶梯
- 自然流
- 知识库
- 采访
- 选题
- 转化
- 谈单
- 脚本
- 笔记
is_reusable_template: false
```

本文件不是课程摘要，也不是普通培训笔记。本版在七节课程原有结构基础上进行逐环节深拆，加入执行动作、决策阈值、案例模式、异常处理、表单字段与RAG切片规范。它将七节课程重构为一套可以被团队执行、被Agent调用、被RAG检索、被数据系统记录的新媒体IP运营知识底座。

知识库围绕一条完整业务链展开：

```text
行业认知与职业心法
→ 项目筛选与目标澄清
→ IP资产盘点与商业诊断
→ 账号定位与平台选择
→ 流量母题、栏目和选题系统
→ 采访、脚本、拍摄与素材管理
→ 划稿、剪辑、标题、封面与发布
→ 自然流测试、热点、投流与直播
→ 私域承接、产品阶梯与商业转化
→ 商务谈单、合同、交付与复盘
→ 编导个人IP
→ 单账号闭环验证
→ 矩阵搭建与投放素材放量
```

## KB-XIXI-E4799F8AEF94｜26.2 Chunk粒度

```yaml
title_path:
- 26. RAG知识库架构
- 26.2 Chunk粒度
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2082
- 2096
platforms:
- platform_agnostic
stages:
- knowledge_governance
- risk_compliance
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 知识库
- rag
- 风险
- 检索
is_reusable_template: false
```

建议每个chunk只解决一个问题，长度约500—1200个中文字符；复杂SOP可拆为：

- 定义；
- 适用条件；
- 输入；
- 步骤；
- 输出；
- 决策规则；
- 风险；
- 示例。

表格与其解释应尽量放在同一chunk，避免检索时断裂。

## KB-XIXI-C24101203371｜查询改写

```yaml
title_path:
- 26. RAG知识库架构
- 26.4 检索策略
- 查询改写
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2120
- 2127
platforms:
- platform_agnostic
stages:
- knowledge_governance
- topic_planning
- script_copy
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 账号标签
- 检索
- 知识库
- 冷启动
- rag
- 选题
- 文案
- 投流
- 封面
- 定位
- 复盘
- 发布
is_reusable_template: false
```

用户问“账号没流量怎么办”，检索不应只搜“没流量”，还应扩展：

```text
定位、选题、封面、前三秒、完播、发布文案、目标人群、冷启动、投流、账号标签、复盘
```

## KB-XIXI-F2D8E31D3735｜分阶段检索

```yaml
title_path:
- 26. RAG知识库架构
- 26.4 检索策略
- 分阶段检索
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2128
- 2135
platforms:
- platform_agnostic
stages:
- knowledge_governance
- paid_growth
- matrix_scaling
content_type: sop
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 检索
- 知识库
- rag
- 矩阵
- 投放
- 成交
- 定位
is_reusable_template: false
```

先检索项目阶段，再检索对应SOP。例如：

- 定位未完成，不直接检索矩阵；
- 闭环未验证，不直接给大额投放；
- 没有产品，不直接生成成交话术。

## KB-XIXI-3C1C5B697471｜冲突处理

```yaml
title_path:
- 26. RAG知识库架构
- 26.4 检索策略
- 冲突处理
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2136
- 2144
platforms:
- platform_agnostic
stages:
- knowledge_governance
content_type: principle
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 知识库
- rag
- 检索
is_reusable_template: false
```

当课程历史经验与当前官方规则冲突时：

1. 当前官方规则优先；
2. 保留课程方法的原则部分；
3. 标注历史数据已失效；
4. 不删除原始知识，更新其版本和适用时间。

## KB-XIXI-E2F8D87DA699｜36. 专题强化六：Agent与RAG知识工程落地方案

```yaml
title_path:
- 36. 专题强化六：Agent与RAG知识工程落地方案
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 3623
- 3626
platforms:
- platform_agnostic
stages:
- knowledge_governance
- automation_workflow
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
- 编排
- 检索
- 向量
is_reusable_template: false
```

本章把七课内容转换为可检索、可编排、可更新的知识系统。它不把整份Markdown作为一个超长Chunk直接塞入向量库。

## KB-XIXI-8BA9BBEB80FA｜36.2 Chunk类型

```yaml
title_path:
- 36. 专题强化六：Agent与RAG知识工程落地方案
- 36.2 Chunk类型
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 3648
- 3661
platforms:
- platform_agnostic
stages:
- knowledge_governance
- analytics_review
- risk_compliance
content_type: schema
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 数据分析
- rag
- YAML
- 风险
- 检索
- 指标
- 成交
is_reusable_template: false
```

| Chunk类型 | 建议内容 | 检索用途 |
|---|---|---|
| definition | 概念、区别、公式 | 回答“是什么” |
| principle | 原则、判断逻辑 | 回答“为什么” |
| procedure | 分步骤SOP | 回答“怎么做” |
| decision_rule | 条件、闸门、决策树 | 诊断和选择 |
| template | 表单、YAML、检查清单 | 直接生成交付物 |
| case | 课程案例和结果 | 提供例证 |
| risk | 违规、失败和边界 | 风险拦截 |
| metric | 指标、口径、诊断 | 数据分析 |
| source_extract | 逐课抽取 | 回溯课程来源 |

## KB-XIXI-83274283E656｜路由示例

```yaml
title_path:
- 36. 专题强化六：Agent与RAG知识工程落地方案
- 36.5 检索路由
- 路由示例
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 3716
- 3734
platforms:
- platform_agnostic
stages:
- knowledge_governance
- matrix_scaling
- paid_growth
content_type: platform_rule
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 检索
- 矩阵
- agent
- 账号定位
- 投流
- 自然流
- rag
- 指标
- 归因
- 定位
is_reusable_template: false
```

用户问“新账号怎么投流”：

1. 检索项目阶段和账号定位Chunk；
2. 检索起号期自然流与小额测试Chunk；
3. 检索投前资格检查；
4. 检索投流决策树与止损；
5. 若涉及具体平台规则，触发实时核验；
6. 输出前置条件、操作步骤、监控指标和停止条件。

用户问“要不要开矩阵”：

1. 检索矩阵启动门槛；
2. 检索单账号闭环定义；
3. 检索团队产能和归因；
4. 选择MVM而不是默认大矩阵；
5. 输出“启动／暂缓／拒绝”及依据。

## KB-XIXI-F11EB885B63D｜36.8 冲突处理

```yaml
title_path:
- 36. 专题强化六：Agent与RAG知识工程落地方案
- 36.8 冲突处理
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 3776
- 3788
platforms:
- platform_agnostic
stages:
- knowledge_governance
- automation_workflow
content_type: platform_rule
evidence_labels:
- C1
- C2
- E1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- rag
- 检索
is_reusable_template: false
```

当检索内容冲突时，按以下顺序处理：

1. 当前平台官方规则；
2. 用户真实项目数据；
3. 七课C1明确原则；
4. 七课C2案例归纳；
5. E1工程化建议；
6. 其他外部经验。

平台规则、价格和阈值发生变化时，应保留课程历史知识，并新增当前版本，不直接删除原记录。

## KB-XIXI-6C9D38FA8567｜36.9 知识回写

```yaml
title_path:
- 36. 专题强化六：Agent与RAG知识工程落地方案
- 36.9 知识回写
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 3789
- 3810
platforms:
- platform_agnostic
stages:
- knowledge_governance
- automation_workflow
content_type: schema
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- rag
is_reusable_template: false
```

每次真实项目执行后，应形成：

```yaml
project_learning:
  project_id: ""
  hypothesis: ""
  action: ""
  sample: ""
  result: ""
  effective_factors: []
  ineffective_factors: []
  applicability: ""
  conflicts_with_course: []
  confidence: 0.0
  reviewer: ""
  date: ""
```

只有经过复核、样本足够并明确适用范围的项目经验，才能进入高权重知识层。

## KB-XIXI-ECD9FD3130B9｜通用执行模板：实施步骤

```yaml
title_path:
- 通用执行模板
- 实施步骤
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 6383
- 6392
platforms:
- platform_agnostic
stages:
- knowledge_governance
- business_strategy
- analytics_review
content_type: risk_control
evidence_labels:
- C1
- E1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 商业
- 知识库
- rag
- 访谈
- 禁止
- 放量
- 指标
- 成交
- 复盘
is_reusable_template: true
```

1. **定义任务边界**：明确“<当前任务>”服务的业务阶段、对象、时间范围和不处理的问题；记录当前假设，避免团队在执行中不断更换目标。
2. **收集事实证据**：至少从课程要求、项目资料、平台数据、用户反馈和团队访谈中收集五类证据；对缺失项标注“未知”，不得用经验自动填补。
3. **建立结构化表单**：把输入拆成字段、选项、证据链接、负责人和更新时间。所有结论必须能追溯到具体字段或样本。
4. **形成第一版判断**：根据核心问题给出“通过、试验、调整、停止”四类结论，并说明关键依据、最大不确定性和需要验证的变量。
5. **设计最小试验**：把大方案缩成一个可在3—14天内完成的小试验，限定素材数量、人员、预算和评价指标。
6. **执行与过程记录**：按日记录动作、异常、用户反馈、内容版本和数据变化，禁止只记录最终播放量或成交额。
7. **复盘与迭代**：比较预期与实际，分别判断策略、表达、执行、流量、承接和产品问题；只修改最可能影响结果的1—2个变量。
8. **沉淀为模板**：将有效动作写成SOP，将失败样本写成反例，将不确定规则加上日期和核验要求，回写RAG知识库。

## KB-XIXI-CC5126906631｜目标

```yaml
title_path:
- 深度模块：Agent与RAG工程深拆
- Agent与RAG工程深拆-01｜知识切片与元数据
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 13541
- 13543
platforms:
- platform_agnostic
stages:
- knowledge_governance
- automation_workflow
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
- 检索
- 切片
is_reusable_template: false
```

把长文档切成可检索、可溯源、可组合的知识单元。

## KB-XIXI-EBADD2313CF3｜目标

```yaml
title_path:
- 深度模块：Agent与RAG工程深拆
- Agent与RAG工程深拆-04｜检索问句与召回策略
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 13769
- 13771
platforms:
- platform_agnostic
stages:
- knowledge_governance
- automation_workflow
- risk_compliance
content_type: template
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- rag
- 风险
- 检索
is_reusable_template: false
```

根据问题类型同时召回方法、模板、案例、风险和时效性规则。

## KB-XIXI-35E536D13C68｜目标

```yaml
title_path:
- 深度模块：Agent与RAG工程深拆
- Agent与RAG工程深拆-05｜事实核验与时效性门控
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 13845
- 13847
platforms:
- platform_agnostic
stages:
- knowledge_governance
- automation_workflow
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
- rag
- 事实核验
- 审核
is_reusable_template: false
```

对平台规则、价格、功能、审核和阈值强制二次核验。

## KB-XIXI-439C8B828128｜目标

```yaml
title_path:
- 深度模块：Agent与RAG工程深拆
- Agent与RAG工程深拆-06｜知识回写与复盘沉淀
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 13921
- 13923
platforms:
- platform_agnostic
stages:
- knowledge_governance
- automation_workflow
- analytics_review
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- rag
- 知识库
- 复盘
is_reusable_template: false
```

把实际项目数据、成功失败样本和新规则回写知识库。

## KB-XIXI-B80989F456A1｜Agent与RAG工程深拆-08｜敏感信息与权限隔离

```yaml
title_path:
- 深度模块：Agent与RAG工程深拆
- Agent与RAG工程深拆-08｜敏感信息与权限隔离
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 14069
- 14072
platforms:
- platform_agnostic
stages:
- knowledge_governance
- automation_workflow
- risk_compliance
content_type: platform_rule
evidence_labels:
- E1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- rag
- RAG
- E1
- 风险
is_reusable_template: false
```

**知识来源与属性：** 第5、6课风险＋RAG；[E1]

## KB-XIXI-21F5EB986A5C｜目标

```yaml
title_path:
- 深度模块：Agent与RAG工程深拆
- Agent与RAG工程深拆-08｜敏感信息与权限隔离
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 14073
- 14075
platforms:
- platform_agnostic
stages:
- knowledge_governance
- automation_workflow
- risk_compliance
content_type: platform_rule
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- agent
- rag
- 隐私
- 合同
is_reusable_template: false
```

控制客户数据、账号密码、合同、个人隐私和内部策略的访问。
