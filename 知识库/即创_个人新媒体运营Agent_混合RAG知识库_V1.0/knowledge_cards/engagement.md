---
title: 即创混合RAG知识卡｜engagement
schema_version: 1.0.0
build_date: 2026-07-29
chunk_count: 112
---

# engagement 知识卡

> 每个二级标题对应一个可独立检索的知识块。JSONL与SQLite中的chunk_id与此处一致。

## KB-DIST-214C1B97F22C｜一、CES（Community Engagement Score，社区互动分）

```yaml
title_path:
- 新媒体运营关键点
- 小红书：第五代"星云 5.0"
- 一、CES（Community Engagement Score，社区互动分）
source_id: distribution_rules_unverified
source_file: 推流规则(1).md
source_lines:
- 10
- 13
platforms:
- xhs
stages:
- engagement
- publishing_distribution
content_type: platform_rule
evidence_labels:
- M1
status: verification_required
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 评论
- 流量池
- 笔记
- 发布
- 互动
- 小红书
- LTV
- CES
is_reusable_template: false
```

- CES = 点赞×1 + 收藏×1 + 评论×4 + 转发×4 + 关注×8
- 权重序列：关注 > 评论 = 转发 > 点赞 = 收藏。关注的权重是点赞的 8 倍，意味着单篇笔记若能促使用户点进主页并关注，对流量池晋级的拉动远高于堆赞。关注权重高的底层逻辑是它反映用户 LTV（Life Time Value，生命周期总价值），而非单次消费。
- 黄金 2 小时窗口：笔记发布后的前2小时，平台会重点观察初始互动数据，并据此决定是否进入更高一级流量池。运营重心从"求赞"转向"求评论、求关注"。例如，一篇笔记发布后2小时内获得30条评论、20个新增关注，即使点赞数量不高，也可能因CES得分较高进入下一层流量池；而另一篇仅获得大量点赞但评论、关注较少的笔记，则可能停止推荐。

## KB-DIST-6647251932BB｜二、 内容评估体系：四维加权模型

```yaml
title_path:
- 新媒体运营关键点
- 微信视频号：“私域撬动公域”
- 二、 内容评估体系：四维加权模型
source_id: distribution_rules_unverified
source_file: 推流规则(1).md
source_lines:
- 93
- 107
platforms:
- wechat_channels
- wechat_private
stages:
- engagement
- private_domain_crm
- title_hook
content_type: principle
evidence_labels:
- M1
status: verification_required
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 互动
- 微信视频号
- 视频号
- 朋友圈
- 微信群
- OCR
- ASR
- AI
- 钩子
- 评论
- 私域
- 合规
is_reusable_template: false
```

系统对单条作品的评估采用综合加权计算：
作品总分 = 内容质量分 × 40% + 用户行为分 × 35% + 账号权重分 × 15% + 社交传播分 × 10%
1. 内容质量分（40%，基础门槛）
  - 识别技术：依赖 ASR（语音识别）、OCR（字符识别）及关键帧提取技术，对画面、音频进行深度语义分析，打上数百个细分标签。
  - 原创性：真人出镜及深度二次创作权重较高；纯 AI 生成内容在无人工干预情况下，权重下调约 15%。
  - 信息密度：强调前 3 秒的“钩子”设计，以及每 15-30 秒设置一个内容亮点，以维持用户注意力。
2. 用户行为分（35%，动态反馈）
  - 有效互动定义：评论需达到 8 字以上且具备原创性；点赞需伴随大于 5 秒的停留；收藏需在 7 日内产生回看行为，否则权重衰减。
3. 账号权重分（15%，长期资产）
  - 取决于账号的垂直度（领域专注）、活跃度（更新频率）及合规性。
  - 生态信用分：达到 800 分以上的账号，可获得最高 50%的日常流量加权，这是平台对优质创作者的激励措施。
4. 社交传播分（10%，破圈关键）
  - 衡量内容在熟人社交圈的渗透率。单次转发若能引发二级用户的深度互动，将触发指数级的加权推荐。
  - 例如：一条视频被多位好友点赞、转发至微信群或朋友圈，并吸引新的用户继续互动，平台会认为其具有较强的社交传播价值，从而提高推荐权重，促进内容进一步破圈。

## KB-DIST-75FB3443045D｜三、 核心指标权重体系

```yaml
title_path:
- 新媒体运营关键点
- 抖音：“深度价值挖掘”
- 三、 核心指标权重体系
source_id: distribution_rules_unverified
source_file: 推流规则(1).md
source_lines:
- 137
- 141
platforms:
- douyin
stages:
- engagement
- analytics_review
content_type: platform_rule
evidence_labels:
- M1
status: verification_required
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 完播率
- 指标
- 收藏率
- 复访率
- 评论
- 抖音
- 互动
is_reusable_template: false
```

- 算法考核重心已由单一的数据维度转向综合价值评估，权重排序如下：
收藏率 > 复访率 > 铁粉互动率 > 5 秒完播率 > 整体完播率 > 评论质量 > 点赞率 > 转发率
- 关键指标量化参考：

## KB-FULL-419C631F9AFA｜9.4 评论区运营

```yaml
title_path:
- 9. 发布、冷启动与账号运营
- 9.4 评论区运营
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 418
- 421
platforms:
- platform_agnostic
stages:
- engagement
- risk_compliance
- publishing_distribution
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 评论
- 自动化
- 冷启动
- 风险
- 直播
- 发布
- 危机
is_reusable_template: false
```

评论分为：认可、补充、提问、异议、购买意向、售后、风险投诉、攻击、垃圾。自动化可分类和草拟，但价格承诺、退款、法律、医疗、危机和情绪冲突必须人工。优质评论可以转成下一条视频、直播问题、FAQ和产品改进。删除评论不是默认策略；对合理质疑应公开说明、补证据或纠错。

## KB-FULL-C612D48FF98D｜10.1 指标树

```yaml
title_path:
- 10. 数据体系、AB实验与复盘
- 10.1 指标树
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 428
- 443
platforms:
- wechat_private
stages:
- engagement
- conversion
- analytics_review
content_type: template
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 评论
- 互动
- 关键词
- GMV
- 线索
- 私信
- 直播
- 版权
- 指标
- 报价
- 成交
- 实验
- 复盘
- 咨询
- 企微
is_reusable_template: false
```

**触达层**：曝光、播放、搜索曝光、主页访问、流量来源。

**消费层**：有效播放、平均观看、关键节点留存、完播、重复观看、长文展开。

**互动层**：点赞、评论、收藏、分享、关注、有效互动率、负面反馈。

**意向层**：主页点击、私信、关键词评论、直播进入、商品点击、表单、企微添加。

**交易层**：咨询、有效线索、报价、成交、GMV、毛利、退款、获客成本、回收周期。

**用户层**：激活、交付完成、满意度、复购、留存、推荐、流失。

**护栏层**：投诉、违规、版权、退款率、客服超时、库存、虚假承诺、团队工时。

## KB-FULL-9B7C28A4F08B｜17.3 KPI升级

```yaml
title_path:
- 17. 组织、岗位、KPI、OKR与项目管理
- 17.3 KPI升级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 672
- 684
platforms:
- platform_agnostic
stages:
- engagement
- conversion
- analytics_review
content_type: template
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- KPI
- 线索
- 私信
- 版权
- 成交
- 实验
- 复盘
- 发布
- 互动
is_reusable_template: false
```

旧模板偏重数量、播放、点赞、增粉和私信。现代绩效应平衡：

- 产出：按时、合格、复用率、一次通过率。
- 质量：留存、有效互动、证据、品牌与用户满意。
- 业务：有效线索、成交、毛利、复购和成本。
- 学习：实验、复盘、知识回写和流程改进。
- 系统：数据完整、账号安全、客服响应、发布成功率。
- 护栏：违规、投诉、版权、虚假承诺和退款。

不要把单条爆款完全归功于个人，也不要只用平台波动惩罚员工。绩效应评价可控行为、系统贡献和长期结果。

## KB-FULL-EE368829F468｜DIAG-003｜互动高但线索差

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-003｜互动高但线索差
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2288
- 2294
platforms:
- platform_agnostic
stages:
- engagement
- user_research
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- 用户画像
- DIAG-003
- 评论
- 线索
- 禁止
- 互动
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：可能吸引错误人群或争议流量；核对评论主题、用户画像、业务相关性与CTA；减少泛话题，增加场景和资格边界。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-7FC1D7142B53｜DIAG-005｜私信多但回复率低

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-005｜私信多但回复率低
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2302
- 2308
platforms:
- platform_agnostic
stages:
- engagement
- user_research
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- 回复
- DIAG-005
- 需求
- 私信
- 禁止
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：首条回复过长、像机器人、未回应具体问题或发送过快；改为复述需求+一个问题，敏感内容人工。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-8CA05AFE1C30｜4.17 互动表 interaction

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 4.17 互动表 interaction
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3375
- 3393
platforms:
- platform_agnostic
stages:
- engagement
- automation_workflow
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
- 评论
- 私信
- 自动化
- 工作流
- 隐私
- 标题
- 回复
- 互动
is_reusable_template: false
```

**用途：**统一评论、私信、提及和客服问题

| 字段 | 类型 | 说明 |
|---|---|---|
| `interaction_id` | `string` | 主键 |
| `platform` | `enum` | 平台 |
| `post_id` | `string` | 内容ID |
| `user_ref` | `string` | 脱敏用户标识 |
| `type` | `enum` | 评论/私信/提及/客服 |
| `raw_text` | `text` | 原文 |
| `intent` | `enum` | 赞同/提问/异议/投诉/购买/垃圾 |
| `sentiment` | `enum` | 正/中/负 |
| `risk` | `enum` | 低/中/高 |
| `reply_status` | `enum` | 无需/待草拟/待人工/已回复 |

**设计规则：**所有关联对象使用稳定ID，不以标题或昵称作为主键；删除采用软删除；关键状态变化写入审计日志；隐私字段单独加密并限制访问。

## KB-FULL-D1B4910C04C0｜7. WF-002｜用户声音VOC聚类

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 7. WF-002｜用户声音VOC聚类
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3601
- 3608
platforms:
- platform_agnostic
stages:
- engagement
- automation_workflow
- user_research
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 互动
- 业务目标
- 自动化
- 工作流
- WF-002
- 需求
- 销售
- 选题
- 评论
- 私信
- 社群
- 痛点
is_reusable_template: false
```

**业务目标：**把评论、私信、客服、社群和销售记录中的真实语言转成痛点、需求、异议与选题。

**触发器：**每日夜间或新增互动达到阈值。

**输入对象：**脱敏互动文本；用户阶段；来源平台；关联内容。

## KB-FULL-8701E710564B｜20. WF-015｜评论分类与回复草拟

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 20. WF-015｜评论分类与回复草拟
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4456
- 4463
platforms:
- platform_agnostic
stages:
- engagement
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
- webhook
- 评论
- agent
- 业务目标
- 自动化
- 工作流
- WF-015
- FAQ
- 风险
- 回复
- 互动
is_reusable_template: false
```

**业务目标：**提高响应速度，同时保留真实互动和高风险人工处置。

**触发器：**新评论Webhook或定时拉取。

**输入对象：**评论；关联内容；FAQ；产品资料；品牌语气；用户历史。

## KB-FULL-D3B887787F52｜22. WF-017｜线索识别、评分与CRM分配

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 22. WF-017｜线索识别、评分与CRM分配
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4589
- 4596
platforms:
- platform_agnostic
stages:
- engagement
- automation_workflow
- conversion
content_type: template
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 线索
- 互动
- 业务目标
- 自动化
- 工作流
- crm
- WF-017
- 需求
- 评论
- 私信
- 直播
- 归因
is_reusable_template: false
```

**业务目标：**把内容互动转成可跟进线索，并保持来源归因。

**触发器：**评论或私信识别购买意图；表单提交；直播留资。

**输入对象：**互动；用户需求；内容来源；产品匹配；预算与时效信号。

## KB-FULL-6D6222A795F1｜37.10 A-09｜互动Agent

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 37.10 A-09｜互动Agent
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6099
- 6108
platforms:
- platform_agnostic
stages:
- engagement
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
- 风险
- 线索
- 回复
- 互动
- 自动化
- 工作流
- FAQ
- A-09
- 评论
- 私信
is_reusable_template: false
```

**使命：**分类评论和私信，草拟低风险回复并识别线索。

**输入：**互动；FAQ；内容；产品。

**输出：**意图；回复草稿；线索；风险。

**边界：**默认不自动发送；投诉人工。

## KB-FULL-E3C06707C2BF｜41.3 第31—60天：互动、线索与复盘

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 41.3 第31—60天：互动、线索与复盘
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6525
- 6535
platforms:
- platform_agnostic
stages:
- engagement
- automation_workflow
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
- 风险
- 线索
- 复盘
- 回复
- 自动化
- 工作流
- crm
- 评论
- 归因
- 互动
is_reusable_template: false
```

1. 接入评论和客服分流；
2. 默认草拟回复，逐步开放低风险自动回复；
3. 建CRM来源归因；
4. 建1小时、24小时、7天数据快照；
5. 上线日/周/月复盘；
6. 建立异常检测和自动降级。

验收：从内容到线索可追溯，投诉和风险有明确人工接管。

## KB-FULL-4A2EFEDF9397｜16:00 互动与线索

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 16:00 互动与线索
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7741
- 7746
platforms:
- platform_agnostic
stages:
- engagement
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
- agent
- 线索
- 自动化
- 工作流
- 评论
- 私信
- 审核
- 互动
is_reusable_template: false
```

- 评论和私信批量审核；
- 高意向线索分配；
- 产品问题回写。

## KB-FULL-B2D4590ACC98｜56.104 `互动表 interaction.type`

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 56.104 `互动表 interaction.type`
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 10024
- 10031
platforms:
- platform_agnostic
stages:
- engagement
- automation_workflow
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
- 评论
- 私信
- 检索
- 互动
is_reusable_template: false
```

**类型：**`enum`。**业务含义：**评论/私信/提及/客服。

**校验规则：**字段写入前验证类型、长度、枚举和权限；空值不得用模型猜测填充；来自外部平台的值保留原始快照；字段更新必须记录时间和来源。

**RAG使用：**检索结果中出现该字段时，同时返回所属对象ID、数据时间和置信度；涉及时效、隐私或平台口径时提示二次核验。

## KB-FULL-B74ED767A5C8｜第2阶段：小样发布

```yaml
title_path:
- 32. 小红书0—1、内容生产与新品上市系统
- 32.2 28/30天冷启动的四阶段
- 第2阶段：小样发布
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20686
- 20693
platforms:
- xhs
stages:
- engagement
- topic_planning
- publishing_distribution
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 小红书
- 冷启动
- 评论
- 私信
- 母题
- 投放
- 发布
- 互动
is_reusable_template: false
```

- 用不同母题和形式测试用户反应。
- 保持核心受众一致，避免同时测试完全不同赛道。
- 记录自然曝光、点击、停留、互动质量、主页访问、关注、私信和搜索来源。
- 评论区收集用户原话，回写问题库。
- 发现明显事实、视觉或承接问题时优先修系统，不急于加大投放。

## KB-FULL-222B50AEECF8｜T-14至T-7：内容准备

```yaml
title_path:
- 32. 小红书0—1、内容生产与新品上市系统
- 32.4 新品上市四周SOP
- T-14至T-7：内容准备
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20753
- 20763
platforms:
- xhs
stages:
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
- 小红书
- T-
- KOC
- 评论
- 痛点
- 回复
is_reusable_template: false
```

- 痛点和场景预热
- 品类教育
- 研发和品牌背书
- 卖点拆分
- FAQ和异议
- KOC/KOL协作
- 预告、倒计时、预约和种子用户体验
- 客服和评论回复库

## KB-FULL-DE3DEEFBB937｜T-7至T0：预热

```yaml
title_path:
- 32. 小红书0—1、内容生产与新品上市系统
- 32.4 新品上市四周SOP
- T-7至T0：预热
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20764
- 20771
platforms:
- xhs
stages:
- engagement
- publishing_distribution
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 小红书
- T-
- 评论
- 私信
- 发布
is_reusable_template: false
```

- 按节奏发布，不一次性堆满全部卖点。
- 每篇内容只承担一个核心任务。
- 根据评论和搜索反馈调整FAQ。
- 对库存、价格、活动规则进行最终确认。
- 联调私信、店铺、落地页和客服。

## KB-FULL-B560CABA59A6｜第11—13天：自然测试

```yaml
title_path:
- 33. 抖音短视频、直播与千川经营系统
- 33.1 15天启动框架
- 第11—13天：自然测试
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20852
- 20859
platforms:
- douyin
stages:
- engagement
- title_hook
- publishing_distribution
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 评论
- 线索
- 直播
- 抖音
- 开头
- 定位
- 发布
- 互动
is_reusable_template: false
```

- 按计划发布不同机制内容。
- 记录内容事件和时间窗。
- 分析开头流失、平均观看、完播、互动质量、主页和线索。
- 评论区收集问题。
- 不根据一两条数据立即改变全部定位。

## KB-FULL-BFE3BF763756｜3. 七夕美妆/商场

```yaml
title_path:
- 37. 营销活动工厂：从节日模板到可复用活动架构
- 37.4 十五类案例模型
- 3. 七夕美妆/商场
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21403
- 21407
platforms:
- platform_agnostic
stages:
- engagement
content_type: template
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- UGC
- 互动
is_reusable_template: false
```

路径：情感场景→内容互动/打卡→产品或到店权益→UGC→复购。
重点：避免刻板性别表达和虚假功效。

## KB-FULL-A61C17CA844E｜SUP-014｜小红书新品T-30排期

```yaml
title_path:
- 42. 增补材料衍生的50套高颗粒度SOP卡
- SUP-014｜小红书新品T-30排期
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 22063
- 22084
platforms:
- xhs
stages:
- engagement
- publishing_distribution
- conversion
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 小红书
- agent
- 发布
- 内容排期
- T-
- SWOT
- SUP-014
- KOC
- FAQ
- 风险
- 评论
- 线索
- 私信
- 直播
- 指标
- 成交
is_reusable_template: false
```

- **知识域**：小红书
- **触发条件**：新品上市。
- **必要输入**：产品资料、上市日期、库存、价格、预算、渠道和团队。
- **执行步骤**：

1. T-30完成市场、用户、SWOT、卖点和禁用承诺。
2. T-21完成产品照、场景照、展示/原理视频和实测。
3. T-14完成预热、品类教育、FAQ、KOC/KOL和客服。
4. T-7开始按问题、场景、证据和品牌分层预热。
5. T0集中发布主内容并联动直播/店铺/私信。
6. T+1至T+10发布测评、反馈、幕后和搜索长尾。
7. 把评论、退货和客服问题回写产品与内容。

- **交付物**：上市甘特图、素材库、内容排期、客服库。
- **指标**：里程碑、素材通过、搜索、互动、线索、成交、退货。
- **关键风险**：上市才开始做内容；卖点无证据；库存价格变化未同步。
- **来源**：2024小红书运营SOP…小红书新品上新SOP
- **Agent执行要求**：输出时必须附项目、平台、用户阶段、负责人、截止时间、数据口径、人工闸门和回写位置；未取得必要输入时不得自行补造。

## KB-FULL-60E5F6609B59｜SUP-034｜KOC候选识别与透明合作

```yaml
title_path:
- 42. 增补材料衍生的50套高颗粒度SOP卡
- SUP-034｜KOC候选识别与透明合作
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 22503
- 22524
platforms:
- platform_agnostic
stages:
- engagement
- conversion
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- 互动
- agent
- 线索
- SUP-034
- 风险
- 销售
- 社群
- 指标
- 商业
- 合规
is_reusable_template: false
```

- **知识域**：用户共创
- **触发条件**：需要用户内容、口碑或社群共创。
- **必要输入**：真实使用、内容质量、互动、影响和价值观。
- **执行步骤**：

1. 从真实用户行为中筛选候选，不买虚假账号。
2. 评估使用深度、表达、信任、合规和受众匹配。
3. 明确合作关系、权益、报酬和披露要求。
4. 提供产品、知识、素材和禁用承诺培训。
5. 先做小任务测试。
6. 记录内容、互动、线索、销售和服务反馈。
7. 根据质量升级、继续或停止。

- **交付物**：候选库、合作说明、任务和评估。
- **指标**：内容合格、真实互动、线索质量、投诉。
- **关键风险**：隐瞒商业关系；伪造普通用户口碑；强制好评。
- **来源**：品牌会员体系AARRR运营策略.xlsx；有棵树超级用户运营SOP.xlsx
- **Agent执行要求**：输出时必须附项目、平台、用户阶段、负责人、截止时间、数据口径、人工闸门和回写位置；未取得必要输入时不得自行补造。

## KB-FULL-07D808BA9FA4｜SRC｜【新媒体运营】小红书账号运营表格：对标+复盘+选题库.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.2 小红书（22份）
- SRC｜【新媒体运营】小红书账号运营表格：对标+复盘+选题库.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23157
- 23182
platforms:
- xhs
stages:
- engagement
- topic_planning
- script_copy
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 小红书
- 发布时间
- 选题
- 评论
- 笔记
- 文案
- 账号定位
- 标题
- 定位
- 复盘
- 发布
- 互动
- 关键词
- SRC
- SHEET
- 风险
is_reusable_template: false
```

- **分类**：小红书、内容/文案/脚本
- **结构**：工作表：Sheet1；Sheet3；Sheet4
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 小红书对标账号
- 筛选方向 | 账号1 | 账号2 | 账号3 | 账号4 | 账号5
- 账号定位 | 名称
- 简介
- 人设定位
- 选题内容 | 选题方向
- 内容类型
- 发布时间
- 内容结构
- 笔记数据 | 点赞数
- [SHEET]Sheet3
- 小红书账号——运营数据复盘表
- 第一周数据
- 单篇笔记数据 | 发布时间 | 主题 | 创作类型 | 观看 | 点赞 | 收藏 | 评论 | 涨粉 | 分享 | 主要粉丝来源
- 单周数据汇总 | 新增粉丝 | 主页访客 | 观看数 | 观看总时长 | 互动数 | 点赞 | 收藏 | 评论 | 弹幕 | 分享
- [SHEET]Sheet4
- 序号 | 案例笔记链接 | 标题 | 文案 | 关键词 | 点赞数 | 收藏数 | 评论数 | 采用与否 | 标题 | 文案 | 产品 | 内容 | 目的（种草/互动/吸粉/引流） | 数据

## KB-FULL-9143125468AA｜SRC｜小红书运营培训流程2025版本(1).xlsx（3/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.2 小红书（22份）
- SRC｜小红书运营培训流程2025版本(1).xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23594
- 23619
platforms:
- xhs
stages:
- engagement
- analytics_review
- business_strategy
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 笔记
- 评论
- 小红书
- 复盘
- SRC
- 合同
is_reusable_template: false
```

- 第四天 | 9点-9点30 | 作日笔记数据复盘 | 查看前一天发文笔记的阅读是否正常，完成日经营汇报 | ①提高新人的归属感，接纳新人拉进与新人的距离；
②提高新人的责任心，以结果为导向，多引导，言传身教；
③提高新人的荣誉感，多鼓励多认可，树立自信心，激发工作潜能
- 9:30-10:00 | 浅层干预 | 多看爆文评论区内容，先模仿再创新，告知评论标准
- 10:30-17:40 | 定每日笔记任务数量+按质量数量完成任务 | 自己复盘+定计划+找/拍笔记素材+笔记编辑+发文情况+评论布局
- 签合同，拉大群，欢迎新人加入 | 下午5:30前组长带领找人事办理 ①口述讲解+截图保存，让新人理解并遵守执行实习期的工作量标准，节假日笔记安排，上班打卡等 ②凡事假提前3天申请，不接受临时请假(特殊情况除外)，请假半天需完成半天的工作量 ③详见:人事部通知实习期须知+离职流程 ④进群组长烘托一下气氛，给新人受欢迎的感觉，提高新人归属感
- 告知转正标准 | 告知新人转正标准，并举例现有优秀员工转正时间，刺激新人工作激情，提问新人预计转正时间，定个小目标

## KB-FULL-D8358EBF99DB｜SRC｜xxx护肤公司抖音运营策略表.pdf

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜xxx护肤公司抖音运营策略表.pdf
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23648
- 23673
platforms:
- douyin
stages:
- engagement
- topic_planning
- publishing_distribution
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 抖音
- 评论
- 选题
- 评论率
- 推荐机制
- 指标
- 定位
- 互动
- W3104565491
- SRC
- 风险
- 检索
- 标题
- 放量
- 封面
- 分发
is_reusable_template: false
```

- **分类**：抖音短视频
- **结构**：PDF页数：2；可抽取文本字符：3212
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- 要美信息科技有限公司短视频平台运营策略表
- 作者：付伟鑫 学习短视频加微信：W3104565491
- 公司产品定位 产品特色分析
- 1，无添加配方的研究开发产品通过安全性和敏感皮肤多重测试
- 2，无添加产品双重保质期保质期和开封保鲜期的测定
- 用户年龄： <19占18.6% 20-29占60.69% 30-39占17.25% 40-49占2.63% >50占0.83%
- 各香水内容播放量占比：男士香水占26.26% 女士香水占73.6% 中性香水占0.1%
- 内容定位-常规选题规划
- 在进行内容输出，积攒一定用户之后，产品在抖音有一定知名度，通过在抖音中注册的多个账号，进行剧情剧或者生活仪式感的视
- 频内容进行输出，输出之后，利用用第一批种子用户，让公司的人先进行点赞，得到抖音首次基础推荐的多推荐量，之后用Dou+进行改好内容的推送上热门推荐一段时间之后，用其它账号进行跟风拍，再利用
- 在不同的短视频平台进行内容分发，了解各个平台的推荐机制，以及用户涉及范围和用户群体特征，进行用户特征进行分析，该平台用户对我们的公司产品是
- 否感兴趣，感兴趣的人群占比大概是多少，感兴趣的内容是哪一方面，用什么样的形式进行输出，哪个时间段我们的用户群体会进行该平台的使用。了解这些
- 之后，进行平台优先级的划分，合理的在平台进行内容输出。全面覆盖目标用户群体
- 固有数据 在规定时间内进行平台内容输出，以及内容输出的时长
- 互动数据 关注评论留言区，用户的兴趣点，以及用户们讨论的点记录入选题库，后期进行分析整合，进行内容选题，以及在粉丝群发起投票或者话题，与用户进行互动讨论，增加用户粘性，提升用户活跃度。
- 进行数据收集之后，分析数据，如本周或者本月的粉丝增长量，作品平均点赞率，平均评论率，当本周粉丝增长率与上周相增长率比较而言，如果说增长率增加了，那后期只需要继续现状输出内容，进行用户维
- 护，如果相比较上周而言降低了，那就要找到原因，是输出的内容中哪一方面出现问题了，找到相关指标低的文章进行分析，看评论，了解一些评论作品相关的，看是哪一方面没有做好，是封面，标题，还是哪
- 关联指标 进行数据收集之后，对数据进行分析，计算出点赞率，评论率，转发率，与自谦数据进行对比，时刻观测数据，非常规点要进行分析，内容及时优化，输出

## KB-FULL-898878887889｜SRC｜各行各业短视频运营表格.xlsx（3/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜各行各业短视频运营表格.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23830
- 23849
platforms:
- douyin
stages:
- engagement
- analytics_review
- title_hook
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 评论
- 指标
- 评论率
- SRC
- 标题
- 放量
- 抖音
- 封面
is_reusable_template: false
```

- 播放量相关指标 | 进行数据收集之后，分析数据，如本周或者本月的粉丝增长量，作品平均点赞率，平均评论率，当本周粉丝增长率与上周相增长率比较而言，如果说增长率增加了，那后期只需要继续现状输出内容，进行用户维 护，如果相比较上周而言降低了，那就要找到原因，是输出的内容中哪一方面出现问题了，找到相关指标低的文章进行分析，看评论，了解一些评论作品相关的，看是哪一方面没有做好，是封面，标题，还是哪 一方面的改变导致指标下降，进行分析整合之后，在将内容优化，进行输出。

## KB-FULL-DCE84A35B16B｜SRC｜各行各业短视频运营表格.xlsx（1/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜各行各业短视频运营表格.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23830
- 23849
platforms:
- douyin
- kuaishou
stages:
- engagement
- user_research
- publishing_distribution
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 抖音
- 快手
- 评论
- 流量池
- 需求
- 定位
- 选题
- 转化
- SRC
- SHEET
- 风险
- 检索
- 放量
- 指标
is_reusable_template: false
```

- **分类**：抖音短视频
- **结构**：工作表：Table 1
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]Table 1
- 各行各业短视频平台运营策略表 初级版本
- 短视频平台推算机制 | 抖音/快手区别 | 抖音： 好玩的人都在抖音短视频；
记录美好生活 抖音的用户多分布在北上广等沿海发达城市，用户年龄分布也多为18~23岁高中生、本科生，是年轻人的聚居地，追求时尚的大军 抖音的男女比例较快手来说无两级分化情况，男性占比相对女性较高，抖音的年轻化定位满足了时尚前沿的年轻人碎片化娱乐需求，张扬个性，追求新潮甚至满足了不同学习需求以及社交需求。
快手： 如果感到快乐你就拍快手 据腾讯浏览指数获得的数据可知，快手的用户分布区域较为广泛，沿海区域分布较高，年龄分布阶段也比较丰富，12岁~45岁都是快手的主要用户，包含各行各业， 且男性占据了较高的比例，学历方面：初中学历以及本科学历居多，文化程度分化差异较大。
- 抖音/快手推算机制 | 新账号前期不发作品先养号3-5天，养号的目地为了提高权重，给账号打标签，怎么养号呢？
每天必须刷2-3个小时的抖音，并且在刷的同时要关注，点赞，评论， 转发同领域账号（也就是说自己想做的账号类型）每天关注5个，评论，点赞，转发15个。
为什么要关注他们呢？
因为你关注，点赞，评论，转发它们，官方就会给你 打标签，等你发作品的时候，官方就会根据标签推送给你的目标用户， 抖音推算机制：你发一个作品，官方就会把你这个作品给扔到一个300人的流量池里面，如果说在这300个人流量池里面1个小时内你这个作品播放了没有达到5000 点赞没有达到100，评论/转发没有达到20以上，那么你这个作品就凉了，官方就不会给你推了，如果说上面3个指标都达到了，那么官方就在会给你扔到一个更高的流量池 里面，以次累推，你的视频就会越来越红，如果说要想越来越红，那么就想办法在1个小时内提高你的播放量，评论量，点赞量，转发量
- 短视频运营5大技巧 | 背景音乐 | 1.和视频内容完美配合，这是最好的，知识类的基本都是原声 2.选择用户认知度比较高的音乐，尤其是能够联想的音乐
- 短视频各大行 业输出内容 | 教育培训行业 例如一家线上卖情感课程的公司 | 内容输出的方式：以真人出镜+语音的形式 内容定位-常规选题规划：主要输出男女情感之间的干货小知识 例如：夫妻关系为何越来越冷淡？
老公出轨了我该怎么办？
头婚和二婚有什么区别？
女人提离婚无非这些原因？
所有的教育培训行业都可以按照这个输出干货来做抖音，第一制作视频的成本低，第二涨粉快，第三好转化，
- 健康医疗行业 例如一家卖减肥药的公司 | 内容输出的方式：以真人出镜+ 语音形式 内容定位-常规选题规划：主要输出一些健康跟减肥的干货小知识 例如：教你如何逆袭从130斤减到90斤，5天瘦10斤绝招，为什么你的肚子会越来越大？
胖子可以减肥跑步吗？
三招教你瘦手臂？
所有的健康医疗行业都可以按照这个输出干货来做抖音，第一制作视频的成本低，第二涨粉快，第三好转化，

## KB-FULL-7EA69A172EC9｜SRC｜巨量千川投放计划表(七天).xlsx（1/2）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜巨量千川投放计划表(七天).xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23876
- 23901
platforms:
- douyin
stages:
- engagement
- conversion
- paid_growth
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 互动
- 转化
- 自然流
- 成交
- 投放
- 抖音
- SRC
- SHEET
- 风险
- 直播
- 检索
is_reusable_template: false
```

- **分类**：抖音短视频
- **结构**：工作表：Sheet1；Sheet2；Sheet3；Sheet4
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 巨量千川投放计划表(七天)
- 第一天 | 3000 | 400 | 小店随心推 | 1小时对标达人(200人气、200互动),根据实时数据反馈是否进行递增投放 | 通过“相对低价”引流品，进行憋单聚人气快速打上帐号看播标签并为之后灌入的自然流量做出方向性的指导 | 通过“相对低价”配合千川计划，转化5单，场观破1000,转粉率3%,互动率15%
- 2600 | 千川 | 以专业版莱卡人气、互动为主，下单/成交计划为辅 | 根据我们的货盘方向锁定目标人群，快速跑出千川模型并在帐号初期快速打上看播标签，根据实时数据反馈是否跟上下单/成交计划进行转化
- 第二天 | 3000 | 400 | 小店随心推 | 1小时对标达人(200人气、200互动)根据实时数据反馈是否进行递增投放 | 重复第一天动作并加强引导性话术进行停留、互动、加粉、加灯牌动作，更深度打上精准看播标签 | 通过“相对低价”配合千川计划，转化10单，场观破3000,转粉率3%,互动率20%
- 2600 | 千川 | 以专业版莱卡人气、互动为主，下单/成交计划为辅 | 重复第一天动作并降低千川转化成本，更深度打上账户看播标签，根据实时直播数据反馈跟上下单/成交计划进行转化
- 第三天 | 3000 | 400 | 小店随心推 | 1小时对标达人(200人气、200互动),根据实时数据反馈是否进补充人气、互动以及下单计划 | 重复第一天动作并加强引导性话术进行停留、互动、加粉、加灯牌动作，更深度打上精准看播标签并相对减少憋单时间进行转品 | 通过“相对低价”配合千川计划，转化15单，保证第三日打出帐号口碑分，场观破5000,自然流量占比35%,转粉率3%,互动率20%
- 第四天 | 5000 | 400 | 小店随心推 | 1小时对标达人(200人气、200互动),根据实时数据反馈是否进补充人气、互动以及下单计划 | 重复之前动作并加强引导性话术进行停留、互动、加粉、加灯牌动作，更深度打上精准看播标签并相对减少憋单时间进行转品 | 通过“相对低价”配合千川计划，转化30单，通过千川户为帐号打上精准标签，场观破6000,自然流量占比40%,停留时间1分钟，转粉率3%,加团率1%
- 第五天 | 5000 | 400 | 小店随心推 | 1小时对标达人(200人气、200互动),根据实时数据反馈是否进补充人气、互动以及下单计划 | 重复之前动作并加强引导性话术进行停留、互动、加粉、加灯牌动作，更深度打上精准看播标签并相对减少憋单时间进行转品 | 通过“相对低价”配合千川计划，转化40单，并跑出一条成交渡过学习期的计划，通过千川户为帐号打上精准标签，场观破7000,自然流量占比50%,停留时间1分钟，转粉率3%,加团率1%

## KB-FULL-38D261262CE2｜SRC｜某科技公司抖音运营表.pdf

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜某科技公司抖音运营表.pdf
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 24030
- 24055
platforms:
- douyin
stages:
- engagement
- account_positioning
- topic_planning
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 抖音
- 评论
- 定位
- 选题
- 评论率
- 推荐机制
- 指标
- 互动
- W3104565491
- SRC
- 风险
- 检索
- 标题
- 拍摄
- 封面
- 分发
is_reusable_template: false
```

- **分类**：抖音短视频
- **结构**：PDF页数：2；可抽取文本字符：2353
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- 小水怪智能科技公司短视频平台运营策略表
- 作者：付伟鑫 学习短视频加微信：W3104565491
- 产品定位
- 公司产品分析总结 是一家中国智能创新设计的第一品牌，同时也是一家专业利用互联网感知科技开发先进数字化个人健康产品的高科技企业
- 为人们提供高科技的生活产品于最用心的服务，解决不同年龄阶段关于关注喝水、健康生活的问题
- 内容定位-常规选题规划
- 内容定位：主要以ip跟老板在公司里面发生的一些日常每个人都会遇到的事情,ip就直接开怂吐槽老板，抓住了很多人在职场中一些不敢跟老板说的一些话，可以引起很多人的心里共鸣和争议
- 1，前期没有养号 2，内容定位不清楚 3，人设没有做好 4，视频内容不垂直，没有明确的方向 5，没有引导用户关注点赞 6，发作品的频率
- 在进行内容输出，积攒一定用户之后，产品在抖音有一定知名度，通过在抖音中注册的多个账号，进行剧情剧或者生活仪式感的视
- 频内容进行输出，输出之后，利用用第一批种子用户，让公司的人先进行点赞，得到抖音首次基础推荐的多推荐量，之后，用Dou+进行改好内容的推送上热门推荐一段时间之后，用其它账号进行跟风拍摄，进行
- 在不同的短视频平台进行内容分发，了解各个平台的推荐机制，以及用户涉及范围和用户群体特征，进行用户特征进行分析，该平台用户对我们的公司产品是
- 否感兴趣，感兴趣的人群占比大概是多少，感兴趣的内容是哪一方面，用什么样的形式进行输出，哪个时间段我们的用户群体会进行该平台的使用。了解这些
- 之后，进行平台优先级的划分，合理的在平台进行内容输出。全面覆盖目标用户群体
- 固有数据 在规定时间内进行平台内容输出，以及内容输出的时长
- 互动数据 关注评论留言区，用户的兴趣点，以及用户们讨论的点记录入选题库，后期进行分析整合，进行内容选题，以及在粉丝群发起投票或者话题，与用户进行互动讨论，增加用户粘性，提升用户活跃度。
- 进行数据收集之后，分析数据，如本周或者本月的粉丝增长量，作品平均点赞率，平均评论率，当本周粉丝增长率与上周相增长率比较而言，如果说增长率增加了，那后期只需要继续现状输出内容，进行用户维
- 护，如果相比较上周而言降低了，那就要找到原因，是输出的内容中哪一方面出现问题了，找到相关指标低的文章进行分析，看评论，了解一些评论作品相关的，看是哪一方面没有做好，是封面，标题，还是哪
- 关联指标 进行数据收集之后，对数据进行分析，计算出点赞率，评论率，转发率，与自谦数据进行对比，时刻观测数据，非常规点要进行分析，内容及时优化，输出。

## KB-FULL-3C252DF65B6A｜SRC｜短视频规划发布全流程SOP.xlsx（3/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜短视频规划发布全流程SOP.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 24248
- 24273
platforms:
- douyin
- wechat_private
stages:
- engagement
- paid_growth
- publishing_distribution
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 评论
- 投放
- 发布
- 互动
- 选题
- 私域
- 报价
- 合同
- roi
- SRC
- SHEET
- KPI
- 文案
- 放量
- 抖音
- 复盘
is_reusable_template: false
```

| 建议各组运营专项培训
- 投放 | 运营2~3周 | 运营、分账号阶段，选择不同方式；
| a、 运营根据2~3周的表现，选表现最好的前三名视频，申请“投放”(投x50~100~x+100~200定向或同类型投放，选择目标为 "粉丝数") b、投后管理：投放24小时后，计算ROI;
查看新增粉丝是否垂直或趋向垂直；
是，继续制作；
如不是，调整内容，更加垂直 | 建议各组运营专项培训
- 投放 | 外包投放 | 运营1个月后 | 可选择合作外包商(报价、合同、周期、KPI) | 本阶段内容运营已走上正轨，需要挑选外包商合作投放，注意报价、合同、合作周期、KPI、注意数据的回收!
- [SHEET]日常维护执行
- 发布12小时 | a、记录关键数据 b、评论使用(发评论，利用置 顶);
| a、浏览、点赞、评论、转发、增粉(单条) b、互动，增强粘性；
利用置顶评论，话题引导、营销和引流；
私域获取 ；
| a、只有记录数据才能指导内容的 不断优化;
b、评论区的作用，引导互动，内容里平台不支持引流；
但可利用置顶功能；
获取私域和营销行为;
- 发布后24小时 | a、记录关键数据 b、评论区互动延续 | a、浏览、点赞、评论、转发、增粉(单条) b、评论互动，“采集”用户内容反馈及兴趣点
- 发布24小时 | 运营对于数据的反馈：1、浏览量(播放量)2、完摇率；
3、用户分析；
给到内容组，并给到调整方向(选题、内容、文案)
- 每周一10:00后 | 复盘会议 ：平台周报自动生成、用户、内容分析；
指导本次选题；

## KB-FULL-988168DDCFE0｜SRC｜品牌会员体系AARRR运营策略.xlsx（2/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.7 CRM/会员/用户运营（10份）
- SRC｜品牌会员体系AARRR运营策略.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 26761
- 26783
platforms:
- xhs
stages:
- engagement
- conversion
- user_research
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 互动
- 销售
- crm
- SRC
- SHEET
- CRM
- 需求
- 转化
- 评论
- 笔记
- 放量
- 指标
- 审核
- 商业
is_reusable_template: false
```

**关键字段/流程摘录：**
- [SHEET]01-用户洞察-参考
- 用户洞察
- 洞察-项 | 洞察-维度
- 宏观洞察 | 政策
- 用户消费心态
- [SHEET]02-会员权益体系设计推演流程-参考
- [SHEET]03-会员积分与成长值设计逻辑-参考
- 拉新-A | 注册奖励 绑定微信/微博 用户评价 优质内容 | 推荐好友完成首次试驾 车主志愿者 车企空间合伙人 | 积分形式:消费积分+行为积分+成长值 (成长体系);
积分与奖励挂钩，则成长值作为用户的成长体系，通过成长值的大小来区分用户的忠诚度。
积分针对的是非车主用户以及车主用户的个人行为，而成长值仅车主用户可得 积分体系是外部激励，平台通过一定规则促使用户达成任务获取积分，兑换一定权益，积分是平台给予的，有积分会促使用户后续产生更多的用户行为;
成长体系是内部激励，用户通过他人的正向互动(赞、收藏、评论、关注) 获得他人的认可与欣赏，这些互动给予用户心理上的满足感与愉悦感促使用户不断创作，潜意识需要更多的关注与认可。
积分体系抓住的是用户的痒点，痒点是感性的、趣味的、柔性的可供用户选择且可以增加用户黏性的需求点;
成长体系抓住的是用户的爽点。
用户在一个成长阶段中发展的时候，感受到这个过程带来的快乐，在进入了下一个成长阶段的时候拥有了超于现实实践的自我价值体现。
产品的爽点带来的愉悦程度要比痒点的愉悦程度更深刻。
核心任务的差异:积分体系主要考虑基于产品的核心指标有直接影响的操作行为如留…
- [SHEET]04-品牌与用户关键触点设计-参考
- [SHEET]05-KOC与KOX区别
- [SHEET]06-KOC用户到KOX用户运营流程
- 零：明 | 品牌使用型KOX（内KOL） | 他们是真实的用户，亲身体验过产品，在运营的过程中愿意参与活动及输出内容分享;
在运营的过程中通过差异性、个性化的赋能，成为品牌的超级传播者，是能够拥有商业IP的品牌大使。
| 注意一 建立品牌型KOC审核维度 1传播声量 参加线上或者线下一定数量的话题活动并输出传播内容:有爆款笔记最佳 2粉丝体量 在某一个社媒平台有一定数量的粉丝基础 3销售转化 整车/周边产品售卖，且到达一定销售额 4流量变现 有一定的流量变现收益 5组织协调 组织过线下车友会等活动，且参与人数到达一定数量 6技能展示 有优质技能并在社媒平台上有视频展示 注意二 建立车主型KOC资料库，整合用户数据加深用户了解，为后续运营有迹可循。
基础信息：所在区域、职业、年龄、婚育情况、联系方式 社媒信息：使用APP、内容风格、粉丝量、内容输出能力 行为记录：活跃度、活动参与度、获得福利情况、包括内容、产品体验反馈 产品信息：购买型号、购买偏好 注意三 建立多维度的置换KOC评价模型和激励机制 1从CPM 2从内容质量 3从合作配合度 4 品牌提及率 5 播放量
- 孕育动作2-互动 （在该运营动作中，品牌的主要目标是以互动培养用户信任以兴趣激发其潜力，向超级用户KOC进阶。

## KB-FULL-B8EFC2FC6CEC｜SRC｜品牌会员体系AARRR运营策略.xlsx（3/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.7 CRM/会员/用户运营（10份）
- SRC｜品牌会员体系AARRR运营策略.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 26761
- 26783
platforms:
- wechat_private
stages:
- engagement
- private_domain_crm
- conversion
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 互动
- 销售
- 朋友圈
- crm
- SRC
- CRM
- 转化
- 社群
- 直播
- 投放
- 广告
- 审核
- 商业
- 发布
- 人设
is_reusable_template: false
```

） | 子动作： 品牌型种子用户的分层运营，建立资料库加深了解，为后续运营有迹可循 | 动作落地方式： 1针对种子用户发起初期活动邀请参与： 通过低门槛活动，真实的福利激发用户参与热情让用户保持与品牌的高频繁交流 种子用户按照要求完成活动，即获得礼物奖赏 2品牌朋友圈运维,扩散活动信息增加互动会：品牌IP人设“出镜”互动，抛出用户感兴趣的容和话题，与用户互动 3品牌客服活动后继续运营维持用户参与活动积极性： 乘胜追击鼓励多参与活动 低参与度用户需要多调动其参与积极性 4针对种子用户发起初期活动邀请参与： 引导种子用户完善个人资料问卷 为不同的用户匹配对应不同的福利活动
- 子动作： 与资源置换型KOC沟通合作，深度共创内容，并建立激励机制加强其品牌合作信任感 | 动作落地方式 定期沟通内容输出方向，培养加深达人对品牌价值的理解，建立结合不同置换型KOC特点，达人对品牌相互合作的信任度。
具体的沟通合作可分为以下步骤： 1 达人账号内容解析，总结往期爆款内容中的重要元素 2 对达人同类型账号进行类比分析，找到可借鉴、可优化的内容 3 匹配达人与车型契合的特质，规划内容方向 4 依据前期内容策划，达人完成内容并审核后按约定时间发布 5 对内容数据、互动效果等数据信息进行汇总及分析，找到优点及可优化的部分，为下一期内容合作做策划改进
- 孕育动作4-赋能 在该运营动作中，车企的主要目标是从流量扶持、产品服务商业变现等多个层面，多维度对入选达人进行价值共创，促使该达人向拥有专属IP的超级用户进阶 | 子动作： 设立不同的车企KOC价值标签，对其进行针对性、差异化培养 多维度对车企KOC赋能扶持，激励KOC形成自有IP价值，向品牌大使KOX进阶与品牌共成长 | 动作落地方式： 1设立多维度对比并设置标签 传播声量维度：传播达人→积极参与官方线上话题活动发帖，在垂直或新媒体领域拥有一定影响力 流量变现维度：技能达人→可与官方合作，带来直播打赏，广告投放，带货分成等多形式的变现收益。
销售转化维度：销售达人→拥有丰富渠道/带货资源，可帮助产品。
品牌实现快速变现。
组织能力维度：组织达人→拥有丰富的所在地资源，能协助/承办商家活动，担任/加入车友会/线上社群并长期活跃实现变现。
产品测评维度：产品达人→能参与车辆测评，提出关键意见，并在相关媒体发出见解且受到广泛认可。
2 设立品牌大使KOX用户的晋升阶梯 种子用户→关键意见消费者KOC→品牌大使KOX 注意： 种子用户阶段：培养品牌认知力&建立品牌信任度& 与学习品牌价值 关键…

## KB-FULL-339B3FDF28D2｜SRC｜SOP-大暑-家居家纺小暑群裂变SOP.xlsx（2/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜SOP-大暑-家居家纺小暑群裂变SOP.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 27348
- 27370
platforms:
- wechat_private
stages:
- engagement
- script_copy
- private_domain_crm
content_type: source_index
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- 互动
- 文案
- 朋友圈
- 社群
- 包装
- XXX
- SRC
- SOP-
- SHEET
- 禁止
- 广告
- 回复
is_reusable_template: false
```

**关键字段/流程摘录：**
- [SHEET]工作表1
- 活动阶段 | 时间 | 渠道 | 具体工作 | 文案/话术参考 | 执行人 | 功能配置 | 备注
- 准备阶段 | 7.2-7.4 | —— | 1.裂变海报设计 | #小暑送福利 进群领消暑补贴XX元！
还有超多夏凉好物享粉丝特价！
进群你才知道有多棒！
活动时间：2021.7.5-.2021.7.7 | 平面设计+文案
- —— | 2.预热话术设计 | 叮~小暑到，粉丝福利也来到！
下午17：00关注群消息 消暑福利想知道是什么吗？
敬请关注群消息！
小暑福利大派送，倒计时X小时！
就是这条夏凉被，我要免费送给你！
轻质、丝滑、亲肤！
[奖品图] | 文案
- —— | 3.朋友圈内容准备 | 活动内容：叮~宠粉从来不停歇！
小暑到，消暑福利就来到！
下午17：00关注群消息，又来免费送！
[表情包，请叫我红领巾] 产品种草： 夏天，你离睡个个好觉，就差这个冰丝凉席了！
[产品图] 群内互动： 我的粉丝们，我不仅要她哪福利，还得要她快乐~嗯~看到群里大家这么嗨，我就放心了~ [群互动截图] | 文案+福利官 | 客户朋友圈+历史朋友圈
- —— | 4.新群基本搭建 | 群公告 这里是XX家居粉丝群！
群内不仅有定期家居小知识，还有超多粉丝福利不定期派送！
但——我们有些小共识一定得达成：拒广告、拒拉票、拒游戏、拒一切不相干内容，否则机器人就把你请出去了哟！
新群欢迎语： #客户昵称#哇~ 又是一个爱生活的人儿！
我是爱生活更爱你们的福利官小可爱！
在群内我将和粉丝团好物推荐官，@XXX（群主/店长）一起为粉丝门提供有趣有料有惊喜更有超多福利的粉丝服务哦~ 话不多说，先来送上福利官我满满的宠粉诚意！
点击下方小程序 领取粉丝专属的入群见面礼啦——XX元通用优惠券 [小程序] 开启自动回复、防骚扰、禁止改群名等 | 群主 | 群管理工具
- —— | 5.奖品图包装 | —— | 平面设计 | —— | 从材质、触感等维度进行包装，凸显产品价值，设计产品图片
- —— | 5.功能配置和测试 | 引导参与文案： #小暑送福利 夏凉被免费送，让你睡个凉快觉！
快点击链接，生成专属海报，邀请5个好友进群，价值XX元的真丝夏凉被带回家！
| 管理员 | 群裂变
- 预热阶段 | 7.5日 | 原有社群 | 原有社群预热，吸引老客注意 | 10：00 叮~小暑到，粉丝福利也来到！
下午17：00关注群消息 消暑福利想知道是什么吗？
敬请关注群消息！
12：00/13:00/15:00/16:00 小暑福利大派送，倒计时X小时！
就是这条夏凉被，我要免费送给你！
轻质、丝滑、亲肤！
[奖品图] 16:30/16：50/ 小暑福利大派送，倒计时30分钟！
这条夏凉被是不是你想要的那种凉爽？
[红包互动：17：00揭晓活动规则] 16：55 小暑福利大派送，倒计时5分钟！
[红包互动：激动吗？
] [红包互动：期待吗？
] [红包互动：想要夏凉被吗？
] 水军互动 | 管理员配置 福利官发送 | 聊天侧边栏 素材中心 | 水军每个预热阶段都要做好配合，以达到带节奏吸引老客户注意力的效果

## KB-FULL-EEF6A32F0DD8｜SRC｜-2020武汉龙湖江宸天街-微信公众号筹备期传播计划（购物中心）.xlsx（2/2）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.10 公众号/微信广告（5份）
- SRC｜-2020武汉龙湖江宸天街-微信公众号筹备期传播计划（购物中心）.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 27945
- 27970
platforms:
- wechat_mp
- wechat_channels
stages:
- engagement
- publishing_distribution
- private_domain_crm
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 互动
- 公众号
- 微信公众号
- 微信视频号
- 发布
- 视频号
- SRC
- SHEET
- FIND
- 社群
- 直播
- 广告
- 商业
is_reusable_template: false
```

**关键字段/流程摘录：**
- [SHEET]公众号-文档干货库
- 阶段 | 开业倒计时 | 武汉龙湖江宸天街-微信公众号 | 链接 | 微信视频号
- 时间 | 宣传重点 | 主题 | 内容 | 主题
- 招商启动 | 倒计时840天 | 43532 | 1.项目推介会； 2.项目招商中心开放； 3.项目解读； | 江湖相逢 只为不同，江宸天街，为潮尚而生 | 事件活动宣传 | 项目发布会：项目基础信息介绍+项目区位优势+项目亮点 | 同步城市公益活动和品牌话题营销，发布相关视频。
- 倒计时810天 | 43564 | 测测你骨子里藏着哪种萌宠型人格？ | 【谁是代言猫】活动官宣
- 43595 | 龙湖两年内再开逾20个商场，武汉江宸天街蓄势待发 | 晚会内容传播+项目推广介绍
- 招商前期 | 倒计时750天 | 43612 | 1.项目深度解读； 2.城市公益活动； 3.线上互动活动 4.项目品牌曝光； 5.品牌话题营销； | 几何艺术 重彩撞色 蒙德里安 X 天街 | 项目建筑 | 联动艺术家全方位解读项目外立面
- 43893 | Meet a better tomorrow I 江宸天街招商Online | 招商品类对接人宣传+项目社群招募 | [链接已省略]
- 43984 | 66天街欢抢节丨天街X詹记 福利龙卷风来袭 | 活动内容 | [链接已省略]
- 44057 | FIND EXPLORE丨随心所欲花花券 | 品宣 | 直播活动介绍 | [链接已省略]
- 招商后期 | 44207 | 品牌活动上线 开业蓄客 | 从青年路开始，重新定义摩登 | 品牌活动前宣 | 城市商业角度介绍项目、茶颜野兽派互动送、储值卡戴森会员砍价
- 倒计时150天 | 44215 | Modern Next—和你一起闯入摩登2021 | 涂鸦公交车城市活动、香薰礼盒互动送、现金券购物卡会员砍价 | 公交车涂鸦行驶快剪视频*2
- 44225 | 藏不住了！ | 内外景部分商户装修进度、星巴克野兽派互动送、0元抽戴森会员活动 | 装修进度视频
- 44232 | 年货爱豆2021你会PICK谁 | 年货介绍结合餐饮品牌、10张200火锅券活动送、动物园门票会员送
- 倒计时120天 | 44247 | Hey！醒醒，在上班呢~ | 开工日/奶茶专题介绍、10杯茶颜互动送、会员万元开工礼(拉新裂变模式) | 龙湖武汉布局战略视频
- 44279 | 带你开启一场“心花漫颜”情绪体验之旅 | “心花漫颜”会员线下活动、茶颜礼盒互动送、3000份会员礼(拉新裂变模式) | [链接已省略] | 摩登青年招募/心花漫颜活动快剪*3
- 44288 | Modern Maker ｜ 寻找摩登创意青年 | “摩登青年招募”会员活动、500张奈雪30元券会员领、3000份会员礼(拉新裂变模式) | [链接已省略]
- 44295 | “摩登青年招募计划”会员系列活动正式启航 | “摩登青年招募”会员活动、3000份特价小龙虾小程序、3只欧舒丹护手霜互动送

## KB-FULL-4817DFEECA1C｜SRC｜教科书式——微信运营运营月度报告模板-24页(1).pdf

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.10 公众号/微信广告（5份）
- SRC｜教科书式——微信运营运营月度报告模板-24页(1).pdf
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28023
- 28048
platforms:
- wechat_mp
stages:
- engagement
- publishing_distribution
- title_hook
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 互动
- 发布时间
- 标题
- 发布
- 公众号
- 评论
- 广告
- 回复
- XXX
- TECHNOLOGY
- SRC
- SINOBASE
- MARKETING
- 风险
- 热点
- 检索
is_reusable_template: false
```

- **分类**：公众号/微信广告
- **结构**：PDF页数：24；可抽取文本字符：4664
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- SINOBASE MARKETING TECHNOLOGY
- 北京 · 上海 · 南京 · 深圳 · 武汉 · 石家庄 · 长沙
- 微信运营分析报告——示例
- 2 0 2 2 年 2 月运维分析
- 运营账号数据洞悉01
- 用户数据-用户增长
- 用户数据-增长分析
- 用户数据-用户属性
- 发布条数 总送达人数 总阅读次数 总互动量 转发 点赞 评论 在看 头条平均阅读率 所有文章
- 发布时间 文章标题 位置 送达人数 阅读人数 阅读次数 总互动量 转发 点赞 评论 再看 阅读率 互动率
- 发布时间 文章标题 位置 送达人数 阅读人数 阅读率
- 图文数据-头条文章留存
- 1、内容层面：企业新闻最受关注，荣誉获奖类新闻分享率最高，招聘类推文阅读量较高，节日热点类文章完读率较高。
- 3、推文形式：本年度传播形式包括原创文章、长图、手绘、节日海报、游戏H5，形式丰富，但是数量较少，创意较少，分享裂变引
- 4、官方回复：以官方小编的身份针对用户留言进行回复、管理，官微人性化表现较以往有明显提升
- 投放时间 视频标题 浏览 点赞 留言 分享 收藏 总互动 互动率
- • 从分享人数来看，浏览和点赞排名重合，顺序稍有变化，可以得出点赞用户和分享呈正相关的关系；用户对于XXXX类视频更愿意去主动分享。
- • 收藏数据可以得出，《XXX：因爱而来，载爱回家》，可以看出，与XXX相关性大的视频，收藏数量也会相应增加

## KB-FULL-539645443F4B｜SRC｜引流KPI拆解及引流统计表.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.12 项目管理/绩效/排期（17份）
- SRC｜引流KPI拆解及引流统计表.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28408
- 28433
platforms:
- wechat_private
stages:
- engagement
- risk_compliance
- private_domain_crm
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 回复
- SRC
- SHEET
- 风险
- 检索
- 企微
is_reusable_template: false
```

- **分类**：项目管理/绩效/排期
- **结构**：工作表：导客kpi拆解；统计说明；新增客户数；周新增客户；员工参与度、客户集中度；沟通客户数据；客户流失数据；服务质量数据
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]导客kpi拆解
- [SHEET]统计说明
- 统计说明
- 序号 | 事项 | 说明 | 呈现方式 | 备注
- 1 | 统计周期 | 表格统计以周为周期（周一至周日），开始时间为2021年6月28日
- 2 | 数据来源 | 企微后台
- 4 | 周新增客户数 | 统计每周的新增客户数量以及去重后实际数量及其占比 | 柱状图
- 6 | 客户流失数据 | 统计当日新增客户数量以及客户单删数量，算出流失率 | 折线图
- 7 | 周沟通客户数据 | 统计后台中关于导购的周聊天总数、周发送消息数 | 柱状图 | 可看出导购的服务表现
- 8 | 0628-0704 新增客户数 | 后面类似这种表格都是每周导购详细新增导客数据以及计算过程 | 本文档由稻壳儿奋斗的小青年设计制作，盗版必究。
- 11 | 已回复单聊占比 | 一个自然日内，客户首先发消息的会话中，成员回复了的会话的占比。若数据展示为“-”代表没有给成员发送消息的客户，该项无法计算。
- 12 | 平均首次回复时长 | 一个自然日内，客户首先发消息至成员回复之间的时长，为首次回复时长。所有的首次回复总时长/已回复单聊总数，即为平均首次回复时长。若数据展示为“-”代表没有给成员发送消息的客户，该项无法计算。
- [SHEET]新增客户数
- [SHEET]周新增客户
- [SHEET]员工参与度、客户集中度
- [SHEET]沟通客户数据
- [SHEET]客户流失数据
- [SHEET]服务质量数据

## KB-FULL-A19DEEA915F0｜SRC｜新粉成交逻辑8.0.xlsx（2/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.13 其他行业案例（8份）
- SRC｜新粉成交逻辑8.0.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28710
- 28727
platforms:
- douyin
- wechat_private
stages:
- engagement
- conversion
- user_research
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 回复
- 互动
- 成交
- 需求
- 私域
- SRC
- SHEET
- 脚本
- 抖音
- 人设
is_reusable_template: false
```

**关键字段/流程摘录：**
- [SHEET]新粉成交逻辑8.0
- 提取信息 | 提取信息 一 问行业 你在做什么行业，我备注一下 如果没有回复行业，就问： 1.是没空不，还是不方便讲行业啊+调皮的表情，不方便就不多问你了，是想多找点资料给你，每个加过来的波波老师的粉丝各个行业都不一样，遇到的卡点也不太一样，所以大家一般都跟我聊的都挺多的 2.不方便讲行业，可以说说你想学习的资料类型，或者遇到的卡点，我帮你匹配一些来 二 询问产品： 你也做XX呀（代入行业），这边xx（代入行业）朋友还挺多的，咱们主要什么产品变现啊 三 询问模式： 挺好的，xx（带入产品）利润挺高得，而且有复购。
目前这个项目是什么模式在做？
四 询问体量 确认模式后互动（问体量） 了解，那咱们还是以线上/线下为主了，（线下）这几年线下大环境还是很受影响的，咱现在一年能做多大的体量/（线上）做线上很智慧了，这几年线下大环境不好，线上的机会很大，咱们目前做的咋样，以你那能有多大的体量 五 询问需求 确认体量后互动（问需求） （5000w之上）那还挺好的，应该项目运营很稳定哈，领取资料 也是想在流量/私域这块优化么？
（5000w之下）了解，向上空间挺大的，咱们领取资料 是想在解决流量/私域这…
- [SHEET]新人版成交逻辑
- 创始人IP模式新粉逻辑8.0
- 步骤 | 目的 | 关键话术
- 第一步：给资料塑造人设（A粉丝) | 打开信任 | 自我介绍： 你好，我是江洋
- 给出资料： １.你是来领取波波老师的XX资料吗？
-等待对方回复后，发送资料 如果对方回复是，继续沟通： ２.好嘞，见面礼先送上（吐舌表情）发资料 （如果不回复，当天再次追问）： 1.哈喽？
是来领取波波老师的资料吧？
是的话跟我说下哪份哈，发给你 2.直接发送见面礼，问：你要的是不是这份呀，我们资料有点多，不是的话你跟我说 回复后，进入上述沟通 未回复，进入第一周期回访
- 给出干法，要认同 【确定要走这套模式后，拉出来核心关键点】 -其实也没有很难哈，重点还是我们是不是有整套能把这个事做起来的方法 -无非就是三大关键点，第一个就是解决你的流量获取问题，而这个时代，流量的核心一定是优质的内容，所以我们要解决如何生产优质的短视频内容的问题，这个其实是有一套标准的内容公式，你直接套就行 (第一关键点：短视频做内容） -你看，这几个账号，他们除了展示的行业不一样，从整个账号的展示到短视频脚本结构都是一样的，就是因为他们再套成熟的模板用 +几个账号 （进入互动里，边互动边提信息，边解决异议） 如果对方适合做IP -你们打算谁出境啊 （对方没确定谁出境/或者想让员工出境/或者自己不想出境） -出境做IP这件事情，基本没得商量，要不创始人自己做，要不创始人老婆做，反正一定一定是，最稳的人，要不后面有变动很麻烦 （对方自己做） -x总明智，出境做IP这件事情，基本没得商量，要不创始人自己做，要不创始人老婆做，反正一定一定是，最稳的人，要不后面有变动很麻烦，你看，我们就是因为波波老师站在了台前，现在300人的公司就是架在了这几个抖音大号上 -你们现在有没有懂这块的人啊，就…

## KB-XIXI-33057D6090F9｜4.5.5 运营层

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.5 IP编导的能力地图
- 4.5.5 运营层
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4375
- 4383
platforms:
- wechat_private
stages:
- engagement
- publishing_distribution
- private_domain_crm
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 评论
- 私域
- 私信
- 矩阵
- 直播
- 投流
- 复盘
- 发布
is_reusable_template: false
```

- 多平台发布；
- 数据复盘；
- 评论与私信；
- 直播协同；
- 私域承接；
- 投流和矩阵协同。

## KB-XIXI-0E333DAF8DE3｜4.8.3 效果与用户反馈区别

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.8 抖音、视频号与小红书的做号区别
- 4.8.3 效果与用户反馈区别
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4530
- 4538
platforms:
- xhs
- douyin
- wechat_channels
stages:
- engagement
- automation_workflow
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 视频号
- 小红书
- agent
- 评论
- 抖音
is_reusable_template: false
```

课件用评论心理作示例：

- 抖音／视频号用户更容易先质疑账号权威和表达真实性；
- 小红书用户在内容确实有用时，即使账号粉丝不多，也可能主动评论、收藏和交流。

这是一种课程经验概括，不能被Agent绝对化。具体反馈仍受行业、内容类型和用户群体影响。

## KB-XIXI-287BAFB2A86C｜7.4.1 IP提出的核心观点

```yaml
title_path:
- 七、第4课：采访实战教学
- 7.4 实拍案例：直播间无效互动
- 7.4.1 IP提出的核心观点
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5350
- 5358
platforms:
- platform_agnostic
stages:
- engagement
- risk_compliance
- live_streaming
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 互动
- 风险
- 采访
- 直播
- 成交
is_reusable_template: false
```

- 平台需要平衡平台端、商家端和用户端；
- 强制用户扣“1”、扣颜色、打“666”、等待数分钟后才能购买，会损害用户体验；
- 有意义的互动应与课程内容、商品属性和用户真实问题相关；
- 为互动而互动，可能形成无效数据；
- 平台可能通过互动时间节点、互动词频和成交数据判断互动质量；
- 互动词与产品内容越不相关，风险越高。

## KB-XIXI-950CEB80AC7C｜前置输入

```yaml
title_path:
- 深度模块：定位与策略深拆
- 定位与策略深拆-02｜用户分层与核心痛点建模
- 前置输入
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 6914
- 6916
platforms:
- platform_agnostic
stages:
- engagement
- user_research
- account_positioning
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 评论
- 用户分层
- 定位
- 销售
- 竞品
- 私信
- 痛点
is_reusable_template: false
```

历史客户、搜索词、评论私信、销售录音、竞品评论。

## KB-XIXI-BE2D6EB4C273｜排查顺序

```yaml
title_path:
- 异常诊断与纠偏库
- 异常 01｜播放量低
- 排查顺序
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 17047
- 17054
platforms:
- platform_agnostic
stages:
- engagement
- conversion
- topic_planning
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- CTA
- 销售
- 选题
- 转化
- 评论
- 私信
- 放量
- 开头
- 互动
is_reusable_template: false
```

- 先查看连续周期而非单条结果，确认是否为随机波动。
- 对比同一账号相似主题，找出差异发生在进入、留存、互动还是转化。
- 阅读评论、私信和销售记录，确认用户实际理解与团队预期是否一致。
- 抽取三个表现最好和三个最差样本，逐项对比选题、开头、证据、时长、画面、CTA。
- 一次只修改最可能的关键变量，保留对照组。

## KB-FULL-DFC423201C4A｜11. 直播运营系统

```yaml
title_path:
- 11. 直播运营系统
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 468
- 471
platforms:
- platform_agnostic
stages:
- live_streaming
- user_research
- engagement
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 直播
- UV
- 销售
- 评论
- 竞品
is_reusable_template: false
```

原资料中的直播安排表把内容拆为热场、知识、产品、福利、预告和销售时段；直播数据表记录PV、UV、最高在线、评论、关注、商品点击、上架数和平均停留；商品明细表记录价格、库存、竞品、卖点和支持。新版将直播视为一场“内容、交易、客服、数据和素材生产”的战役。

## KB-FULL-1EF218B105D0｜11.1 直播前四张表

```yaml
title_path:
- 11. 直播运营系统
- 11.1 直播前四张表
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 472
- 478
platforms:
- platform_agnostic
stages:
- live_streaming
- risk_compliance
- paid_growth
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 直播
- CTA
- 指标
- 投流
- 场控
- 合规
- 互动
- 主播
is_reusable_template: false
```

1. **直播战役卡**：目标、受众、主题、时长、场次、平台、预算、主指标、护栏。
2. **内容流程表**：分钟段、主持人、内容、互动、商品、证据、CTA、转场和备用模块。
3. **商品与权益表**：商品ID、规格、成本、毛利、价格、库存、赠品、限制、售后、链接测试。
4. **岗位与应急表**：主播、场控、投流、客服、商品、技术、数据、合规、负责人和升级路径。

## KB-FULL-CCAA333B123C｜11.2 直播结构

```yaml
title_path:
- 11. 直播运营系统
- 11.2 直播结构
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 479
- 486
platforms:
- platform_agnostic
stages:
- live_streaming
- title_hook
- risk_compliance
content_type: case
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- 直播
- 风险
- 开场
- 咨询
- 互动
is_reusable_template: false
```

- 开场30—90秒：明确主题、对象、价值与本场结构，不做虚假在线人数承诺。
- 内容循环：问题/知识→案例/演示→商品/方案→异议→互动→下一节点预告。
- 高峰模块：核心商品或高价值内容前必须完成用户教育、证据和风险说明。
- 低谷恢复：快速问答、演示、用户案例、主题切换，不依赖虚假水军。
- 结尾：总结、适合人群、购买/咨询步骤、售后、下一场预告。

## KB-FULL-8098BF0EE999｜11.3 实时数据台

```yaml
title_path:
- 11. 直播运营系统
- 11.3 实时数据台
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 487
- 490
platforms:
- platform_agnostic
stages:
- live_streaming
- engagement
- conversion
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 评论
- 成交
- 复盘
is_reusable_template: false
```

每5—10分钟观察在线趋势、进入、离开、平均停留、评论主题、商品点击、成交、退款预警和技术异常。数据员只汇报变化和建议，不在直播间制造虚假订单。每次调整要记录时间、动作和后续变化，便于因果复盘。

## KB-FULL-BEEBE8DF07E5｜11.4 主播话术原则

```yaml
title_path:
- 11. 直播运营系统
- 11.4 主播话术原则
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 491
- 499
platforms:
- platform_agnostic
stages:
- live_streaming
- risk_compliance
- conversion
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 风险
- 直播
- 成交
- 主播
is_reusable_template: false
```

- 先说明用户问题和选择标准，再讲产品。
- 使用真实演示、真实案例和明确来源。
- 价格、赠品、库存、时间与售后必须与后台一致。
- 不使用“全网最低、绝对有效、最后一次”等无法证明的绝对承诺。
- 对不适用人群、效果差异和专业风险主动说明。
- 不通过辱骂、焦虑、虚构稀缺或虚假成交逼单。

## KB-FULL-586C133DECA6｜11.5 直播后

```yaml
title_path:
- 11. 直播运营系统
- 11.5 直播后
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 500
- 503
platforms:
- platform_agnostic
stages:
- live_streaming
- script_copy
- conversion
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 资产复用
- FAQ
- 转化
- 脚本
- 投放
- 成交
- 复盘
- 图文
- 合规
- 切片
- 互动
- 主播
is_reusable_template: false
```

导出数据，整理高停留片段、流失节点、成交问题、FAQ、客户异议、商品反馈和技术问题；生成切片、图文、客服知识、下次脚本和产品改进。直播复盘至少包含：目标、流量、内容、商品、主播、互动、转化、客服、投放、技术、合规和资产复用。

## KB-FULL-E6FA81F985CC｜16.3 一源多用

```yaml
title_path:
- 16. 矩阵号与内容资产复用
- 16.3 一源多用
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 646
- 649
platforms:
- wechat_private
stages:
- live_streaming
- asset_management
- script_copy
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 资产复用
- 直播
- 内容资产
- FAQ
- 销售
- 采访
- 私域
- 矩阵
- 图文
is_reusable_template: false
```

一次采访或直播可拆为：核心长稿、短视频观点、案例片段、FAQ、图文、直播预告、私域资料、销售异议卡、课程素材和内部培训。复用时必须重新适配平台语境和用户阶段，不是机械裁切。

## KB-FULL-0394DAA80DEF｜17.1 典型岗位

```yaml
title_path:
- 17. 组织、岗位、KPI、OKR与项目管理
- 17.1 典型岗位
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 660
- 663
platforms:
- wechat_private
stages:
- live_streaming
- private_domain_crm
- risk_compliance
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- KPI
- 销售
- 私域
- 社群
- 直播
- 投放
- 场控
- 合规
- 剪辑
- 主播
is_reusable_template: false
```

负责人/策略、内容策划、编导、摄像、剪辑、设计、主播、场控、直播运营、社群/私域、客服、销售、投放、数据、合规与技术。小团队可以一人多岗，但职责和审批不能模糊。

## KB-FULL-E457242C8EDF｜直播战役卡

```yaml
title_path:
- 22. 核心表单、字段与数据字典
- 直播战役卡
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2604
- 2609
platforms:
- platform_agnostic
stages:
- live_streaming
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 直播
is_reusable_template: false
```

字段：`live_id`, `theme`, `audience`, `goal`, `start_end`, `hosts`, `products`, `content_flow`, `traffic_plan`, `budget`, `metrics`, `guardrails`, `roles`, `emergency`, `recording`。

填写规则：每个字段有定义和数据类型；不得用“其他”“差不多”“看情况”替代关键信息；涉及用户、事实、价格、授权和平台ID时保留原始证据；状态和负责人不能为空；过期字段设置复核日期。

## KB-FULL-AE3FD35BDED2｜直播商品表

```yaml
title_path:
- 22. 核心表单、字段与数据字典
- 直播商品表
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2610
- 2615
platforms:
- platform_agnostic
stages:
- live_streaming
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 直播
is_reusable_template: false
```

字段：`sku`, `product`, `spec`, `cost`, `list_price`, `live_price`, `margin`, `stock`, `gift`, `limit`, `proof`, `selling_points`, `objections`, `after_sales`, `link_status`。

填写规则：每个字段有定义和数据类型；不得用“其他”“差不多”“看情况”替代关键信息；涉及用户、事实、价格、授权和平台ID时保留原始证据；状态和负责人不能为空；过期字段设置复核日期。

## KB-FULL-0A547ED4A588｜25. 上传文件全量目录与建议检索标签（8/20）

```yaml
title_path:
- 25. 上传文件全量目录与建议检索标签
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2714
- 3011
platforms:
- douyin
- wechat_private
stages:
- live_streaming
- private_domain_crm
- user_research
content_type: template
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 抖音
- 直播
- 社群
- 朋友圈
- 工作流
- 竞品
- 私域
- 检索
- 文案
- 复盘
- 企微
is_reusable_template: false
```

- `运营管理表格大全/运营管理表格合集/【运营管理表格】新媒体运营主管岗KPI考核表.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、活动/营销、管理/绩效
- `运营管理表格大全/运营管理表格合集/【运营管理表格】新媒体运营工作计划.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、活动/营销、管理/绩效
- `运营管理表格大全/运营管理表格合集/【运营管理表格】新媒体运营文章转载计划表（可选）.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、活动/营销、管理/绩效
- `运营管理表格大全/运营管理表格合集/【运营管理表格】活动策划推进-动作细节版.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、活动/营销、管理/绩效
- `运营管理表格大全/运营管理表格合集/【运营管理表格】直播商品明细表.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、直播、活动/营销、管理/绩效
- `运营管理表格大全/运营管理表格合集/【运营管理表格】直播工作计划表.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、直播、活动/营销、管理/绩效
- `运营管理表格大全/运营管理表格合集/【运营管理表格】直播排期表.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、直播、活动/营销、管理/绩效
- `运营管理表格大全/运营管理表格合集/【运营管理表格】直播数据模板.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、直播、活动/营销、数据/复盘、管理/绩效
- `运营管理表格大全/运营管理表格合集/【运营管理表格】直播营销计划表.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、直播、活动/营销、管理/绩效
- `运营管理表格大全/运营管理表格合集/【运营管理表格】直播设备列表.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、直播、活动/营销、管理/绩效、工具/设备/技术
- `运营管理表格大全/运营管理表格合集/【运营管理表格】直播运营表.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、直播、活动/营销、管理/绩效
- `运营管理表格大全/运营管理表格合集/【运营管理表格】社群&朋友圈内容SOP方向.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、私域/企微、社群、活动/营销、管理/绩效、内容/文案/视觉
- `运营管理表格大全/运营管理表格合集/【运营管理表格】社群售后用户旅程.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、社群、活动/营销、管理/绩效、用户/竞品/产品研究
- `运营管理表格大全/运营管理表格合集/【运营管理表格】社群活动排期解决方案.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、社群、活动/营销、管理/绩效
- `运营管理表格大全/运营管理表格合集/【运营管理表格】社群组长工作流程表.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、社群、活动/营销、管理/绩效

## KB-FULL-B96E415BF70D｜25. 上传文件全量目录与建议检索标签（6/20）

```yaml
title_path:
- 25. 上传文件全量目录与建议检索标签
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2714
- 3011
platforms:
- xhs
- douyin
- wechat_mp
stages:
- live_streaming
- analytics_review
- script_copy
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 抖音
- 公众号
- 直播
- 文案
- 复盘
- 社群
- 主播
- 小红书
- 销售
- 选题
- 转化
- 检索
- 指标
- 投放
- 成交
- 商业
is_reusable_template: false
```

- `运营管理表格大全/运营管理表格合集/【运营管理表格】主播培训安排20200107.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、直播、活动/营销、管理/绩效
- `运营管理表格大全/运营管理表格合集/【运营管理表格】主播考核机制20200109.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、直播、活动/营销、管理/绩效
- `运营管理表格大全/运营管理表格合集/【运营管理表格】企业运营全套表格.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、活动/营销、管理/绩效
- `运营管理表格大全/运营管理表格合集/【运营管理表格】公众号 社群推广渠道计划（可选）.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、社群、活动/营销、管理/绩效
- `运营管理表格大全/运营管理表格合集/【运营管理表格】公众号排期表及2020年营销日历.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、活动/营销、管理/绩效
- `运营管理表格大全/运营管理表格合集/【运营管理表格】公众号推文选题计划.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、活动/营销、管理/绩效、内容/文案/视觉
- `运营管理表格大全/运营管理表格合集/【运营管理表格】各大平台公会待遇表.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、活动/营销、管理/绩效
- `运营管理表格大全/运营管理表格合集/【运营管理表格】各类免责文案模板.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、活动/营销、管理/绩效、内容/文案/视觉
- `运营管理表格大全/运营管理表格合集/【运营管理表格】各类短视频&小红书工具版本权限统计大全.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、活动/营销、数据/复盘、管理/绩效、工具/设备/技术
- `运营管理表格大全/运营管理表格合集/【运营管理表格】各部门预算制及各部门KPI考核指标.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、活动/营销、数据/复盘、管理/绩效
- `运营管理表格大全/运营管理表格合集/【运营管理表格】四小时直播安排.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、直播、活动/营销、管理/绩效
- `运营管理表格大全/运营管理表格合集/【运营管理表格】大促活动-流量转化策划表.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、活动/营销、管理/绩效、销售/成交/商业化
- `运营管理表格大全/运营管理表格合集/【运营管理表格】奖品发放.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、活动/营销、管理/绩效
- `运营管理表格大全/运营管理表格合集/【运营管理表格】媒体投放统计表.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、活动/营销、数据/复盘、管理/绩效
- `运营管理表格大全/运营管理表格合集/【运营管理表格】宝妈群互动及裂变全套.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、裂变/增长、活动/营销、管理/绩效

## KB-FULL-962CC41F57EC｜23. WF-018｜直播前策划与素材准备

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 23. WF-018｜直播前策划与素材准备
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4656
- 4663
platforms:
- platform_agnostic
stages:
- live_streaming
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
- 直播
- agent
- 业务目标
- 自动化
- 工作流
- WF-018
- FAQ
- 风险
- 脚本
- 热点
is_reusable_template: false
```

**业务目标：**自动准备直播主题、脚本、FAQ、商品/产品卡、演示素材和风险清单。

**触发器：**直播日程创建前3—7天。

**输入对象：**直播目标；受众；产品；历史直播数据；热点；讲师时间。

## KB-FULL-5C566B688A01｜24. WF-019｜直播实时助手与人工提示

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 24. WF-019｜直播实时助手与人工提示
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4722
- 4729
platforms:
- platform_agnostic
stages:
- live_streaming
- automation_workflow
- script_copy
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- agent
- 业务目标
- 自动化
- 工作流
- WF-019
- FAQ
- 评论
- 脚本
- 定位
- 字幕
- 主播
is_reusable_template: false
```

**业务目标：**实时提供问题聚类、节奏提醒和资料定位，不让AI直接替代主播。

**触发器：**直播开始。

**输入对象：**实时字幕；评论流；直播脚本；FAQ；产品资料；时间轴。

## KB-FULL-B53B15AC6E16｜25. WF-020｜直播后切片与复盘

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 25. WF-020｜直播后切片与复盘
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4787
- 4794
platforms:
- platform_agnostic
stages:
- live_streaming
- automation_workflow
- engagement
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- agent
- 内容资产
- 业务目标
- 自动化
- 工作流
- WF-020
- 转化
- 评论
- 线索
- 定位
- 字幕
- 复盘
- 切片
- 互动
is_reusable_template: false
```

**业务目标：**把直播转成内容资产，并用数据定位留人、互动和转化问题。

**触发器：**直播结束并获取录像。

**输入对象：**录像；实时字幕；评论；商品/线索数据；直播时间轴。

## KB-FULL-C45659617E7F｜25.1 逐步实施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 25.1 逐步实施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4795
- 4807
platforms:
- platform_agnostic
stages:
- live_streaming
- conversion
- automation_workflow
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- agent
- 自动化
- 工作流
- 选题
- 转化
- 线索
- 标题
- 成交
- 开头
- 实验
- 字幕
- 复盘
- 切片
- 互动
is_reusable_template: false
```

1. 备份录像并转写。
2. 按话题、情绪峰值、问答和转化节点切分。
3. 筛选有完整上下文的片段。
4. 生成切片标题、开头和字幕初稿。
5. 检查是否含直播特定优惠或过期信息。
6. 生成长文摘要、FAQ和下期选题。
7. 汇总进入率、停留、互动、点击、线索和成交。
8. 对比历史直播与目标。
9. 识别一个主要问题和下期一个实验。
10. 写入直播复盘库。

## KB-FULL-BB2A6913170B｜42.5 直播知识付费

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 42.5 直播知识付费
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6720
- 6727
platforms:
- platform_agnostic
stages:
- live_streaming
- automation_workflow
- conversion
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 工作流
- agent
- 线索
- 复盘
- 切片
- 自动化
- WF-
- 转化
- 社群
is_reusable_template: false
```

**背景：**通过直播教学、答疑和产品介绍完成社群或课程转化。

**系统架构：**直播前策划、实时助手、客服分流、切片、线索和复盘形成闭环。

**核心工作流：**WF-018直播前、WF-019实时助手、WF-020切片、WF-016客服、WF-017线索、WF-022复盘。

## KB-FULL-F326B116E791｜33.1 15天启动框架

```yaml
title_path:
- 33. 抖音短视频、直播与千川经营系统
- 33.1 15天启动框架
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20822
- 20825
platforms:
- douyin
stages:
- live_streaming
- script_copy
- topic_planning
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 选题
- 脚本
- 文案
- 拍摄
- 抖音
- 投放
- 发布
- 剪辑
is_reusable_template: false
```

补充材料将短视频和直播拆成选题、文案、场景、形式、拍摄、剪辑、发布、运营、投放、直播脚本、直播场景和设备。新的15天计划按“准备、生产、测试、校准”执行：

## KB-FULL-8622935123BD｜第1—3天：业务与对标

```yaml
title_path:
- 33. 抖音短视频、直播与千川经营系统
- 33.1 15天启动框架
- 第1—3天：业务与对标
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20826
- 20833
platforms:
- douyin
stages:
- live_streaming
- title_hook
- engagement
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 直播
- GPM
- 销售
- 抖音
- 开场
- 互动
is_reusable_template: false
```

- 明确账号的业务任务。
- 选择3—5类对标，而不是只选粉丝量最大的账号。
- 记录直播时长、停留、观看、转粉、销售、GPM、价格和流量来源。
- 录屏拆解直播间的开场、留人、商品、互动和节奏。
- 阅读真实评价和退款原因，理解产品问题。

## KB-FULL-57927EBA7B59｜第一层：底线

```yaml
title_path:
- 33. 抖音短视频、直播与千川经营系统
- 33.2 短视频质量五层
- 第一层：底线
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20869
- 20874
platforms:
- douyin
stages:
- live_streaming
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 直播
- 抖音
is_reusable_template: false
```

- 无违法违规、虚假宣传、违规营销和侵权。
- 产品、价格、效果和案例有证据。
- 个人信息、肖像、音乐、字体和素材有授权。

## KB-FULL-CD788CC17904｜第四层：表达

```yaml
title_path:
- 33. 抖音短视频、直播与千川经营系统
- 33.2 短视频质量五层
- 第四层：表达
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20891
- 20897
platforms:
- douyin
stages:
- live_streaming
- interview_shooting
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 镜头
- 直播
- 抖音
is_reusable_template: false
```

- 口语化但不低俗。
- 情绪服务信息，不靠持续叫喊。
- 人物语气、肢体和镜头自然。
- 形成稳定但不僵化的品牌表达。

## KB-FULL-F0CEEF828F64｜33.3 直播短视频项目甘特图

```yaml
title_path:
- 33. 抖音短视频、直播与千川经营系统
- 33.3 直播短视频项目甘特图
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20906
- 20915
platforms:
- douyin
stages:
- live_streaming
- conversion
- script_copy
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 转化
- 主播
- 脚本
- 抖音
- 投流
- 咨询
- 发布
- 剪辑
is_reusable_template: false
```

从图形资料可识别的关键依赖关系：

1. 主推品、引流福利、转化承接和招聘先于内容批量生产。
2. 编导、直播运营、内容方向、直播玩法、主播话术、设备和供销渠道需要在开播前完成。
3. 脚本、设备测试、账号搭建、供应链、养号类历史动作、主播和剪辑人员到位后，才能进入播前培训、试播和素材积累。
4. 正式发布与开播后，才能进行投流转化测试、视频小店车测试、直播间风车/小黄车测试、咨询优化和场观目标验证。
5. 项目管理中必须把招聘、供应链和设备作为关键路径，不能只排内容日历。

## KB-FULL-07B519868C87｜33.4 直播分时报数

```yaml
title_path:
- 33. 抖音短视频、直播与千川经营系统
- 33.4 直播分时报数
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20916
- 20935
platforms:
- douyin
stages:
- live_streaming
- conversion
- paid_growth
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 直播
- 成交
- 点击率
- roi
- GPM
- GMV
- 抖音
- 广告
- 主播
is_reusable_template: false
```

直播数据不只看整场总数。建议每15或30分钟记录：

- 消耗
- GMV
- 广告ROI
- 展示、点击、购物车、商品点击
- 成交订单
- 曝光点击率
- 商品点击成交率
- 观看成交率
- 看播成本
- 订单成本
- GPM
- 客单价
- 新增粉丝和转粉率
- 观看超过1分钟人数及占比
- 主播、商品、话术、福利和流量动作

## KB-FULL-77A584B8574E｜分时判断

```yaml
title_path:
- 33. 抖音短视频、直播与千川经营系统
- 33.4 直播分时报数
- 分时判断
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20936
- 20944
platforms:
- douyin
stages:
- live_streaming
- title_hook
- conversion
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 直播
- 成交
- 标题
- 指标
- 抖音
- 投放
- 开场
- 封面
is_reusable_template: false
```

- 展示增加但点击不增加：检查素材、封面、标题或流量匹配。
- 点击增加但停留下降：检查开场、直播画面和用户预期。
- 停留良好但商品点击低：检查商品讲解、利益和上车时机。
- 商品点击高但成交低：检查价格、信任、库存、页面和支付。
- 成交增长但利润恶化：检查退款、扣点、提成、投放和物流。
- 某个动作后指标改变：记录时间和动作，避免把相关误当因果。

## KB-FULL-A5654C4BCCC7｜33.6 直播利润而非表面GMV

```yaml
title_path:
- 33. 抖音短视频、直播与千川经营系统
- 33.6 直播利润而非表面GMV
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20967
- 20985
platforms:
- douyin
stages:
- live_streaming
- paid_growth
- editing_packaging
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- GMV
- 放量
- 抖音
- 归因
- 广告
- 包装
- 主播
is_reusable_template: false
```

直播经营要从GMV转为“退款调整后贡献利润”：

`有效收入 = GMV × 签收到账率 × (1 - 平台扣点率)`

`贡献利润 = 有效收入 - 货品成本 - 包装物流 - 运费险 - 主播提成 - 运营提成 - 广告费 - 其他可变成本`

项目不得在以下情况下盲目放量：

- 有效收入无法计算
- 退款率波动异常
- 供应链或客服无法承接
- 贡献利润为负且没有明确的用户资产价值
- 数据归因不完整
- 素材依赖单一爆款且衰减明显

---

## KB-FULL-8F35F2434D25｜SUP-019｜抖音对标直播拆解

```yaml
title_path:
- 42. 增补材料衍生的50套高颗粒度SOP卡
- SUP-019｜抖音对标直播拆解
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 22173
- 22194
platforms:
- douyin
stages:
- live_streaming
- analytics_review
- paid_growth
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 直播
- 实验
- agent
- 抖音
- 投放
- SUP-019
- 风险
- 销售
- 指标
- 开场
- 互动
- 主播
is_reusable_template: false
```

- **知识域**：抖音直播
- **触发条件**：直播间启动或改版前。
- **必要输入**：竞争直播清单、录屏、产品和第三方/后台数据。
- **执行步骤**：

1. 记录直播时长、观看、停留、转粉、销售、GPM和价格。
2. 拆分粉丝、短视频、推荐、投放等流量来源。
3. 录屏标记开场、留人、互动、商品、福利和转场。
4. 阅读产品评价、退款和客服问题。
5. 区分主播能力、货盘、账号基础、投放和时点。
6. 提炼可测试机制，不复制话术和画面。
7. 形成自己的直播实验计划。

- **交付物**：直播拆解表、机制时间轴、实验列表。
- **指标**：样本完整、可测试机制、实验结果。
- **关键风险**：第三方数据当绝对事实；只看GMV；复制话术。
- **来源**：15天短视频起号打造个人IP全攻略.xlsx
- **Agent执行要求**：输出时必须附项目、平台、用户阶段、负责人、截止时间、数据口径、人工闸门和回写位置；未取得必要输入时不得自行补造。

## KB-FULL-151A542CCC99｜SUP-021｜直播项目关键路径排程

```yaml
title_path:
- 42. 增补材料衍生的50套高颗粒度SOP卡
- SUP-021｜直播项目关键路径排程
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 22217
- 22238
platforms:
- platform_agnostic
stages:
- live_streaming
- analytics_review
- script_copy
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 直播
- agent
- 主播
- SUP-021
- 风险
- 脚本
- 指标
- 投流
- 复盘
- 发布
- 剪辑
is_reusable_template: false
```

- **知识域**：直播
- **触发条件**：直播短视频项目启动。
- **必要输入**：主推品、引流品、主播、编导、运营、设备、账号、供应链和上线日。
- **执行步骤**：

1. 先确定商品、福利、价格、供应链和承接。
2. 招聘或确认编导、主播、剪辑、运营和客服。
3. 完成内容方向、玩法、话术、设备和场景。
4. 完成脚本、设备测试、账号、供应链和人员训练。
5. 进行试播、复盘和素材积累。
6. 正式发布/开播后再进行投流和组件测试。
7. 按关键路径更新延误和备选方案。

- **交付物**：直播甘特图、人员表、设备表、试播报告。
- **指标**：关键里程碑、试播问题关闭、开播故障。
- **关键风险**：商品未定先拍；人员未到位硬开；没有备机备网。
- **来源**：直播短视频项目推进计划（图）.pdf
- **Agent执行要求**：输出时必须附项目、平台、用户阶段、负责人、截止时间、数据口径、人工闸门和回写位置；未取得必要输入时不得自行补造。

## KB-FULL-FD2E1B7813D3｜SUP-022｜直播分时报数与动作日志

```yaml
title_path:
- 42. 增补材料衍生的50套高颗粒度SOP卡
- SUP-022｜直播分时报数与动作日志
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 22239
- 22260
platforms:
- platform_agnostic
stages:
- live_streaming
- paid_growth
- conversion
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 直播
- agent
- 投放
- 成交
- SUP-022
- 风险
- 舆情
- 指标
- 定位
- 复盘
- 主播
is_reusable_template: false
```

- **知识域**：直播数据
- **触发条件**：正式直播。
- **必要输入**：后台数据、投放数据、商品数据和动作时间轴。
- **执行步骤**：

1. 每15/30分钟记录流量、停留、商品、成交和成本。
2. 同步记录主播、商品、福利、投放、画面和技术动作。
3. 对异常先检查数据延迟和口径。
4. 按曝光→点击→停留→商品→成交定位瓶颈。
5. 只在证据充分时做小幅单变量调整。
6. 重大价格、库存、技术或舆情异常立即升级。
7. 直播后把分时变化与动作形成假设。

- **交付物**：分时报数表、动作日志、异常记录。
- **指标**：数据完整、异常发现时长、动作可追溯。
- **关键风险**：边播边频繁大改；把同期变化当因果；只报GMV。
- **来源**：千川数据记录及素材复盘.xlsx
- **Agent执行要求**：输出时必须附项目、平台、用户阶段、负责人、截止时间、数据口径、人工闸门和回写位置；未取得必要输入时不得自行补造。

## KB-FULL-37EA8E586515｜SRC｜15天短视频起号打造个人IP全攻略.xlsx（1/2）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.1 创始人IP/个人品牌（7份）
- SRC｜15天短视频起号打造个人IP全攻略.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 22883
- 22908
platforms:
- douyin
stages:
- live_streaming
- analytics_review
- topic_planning
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 数据分析
- SRC
- 风险
- 选题
- 正文
- 检索
- 抖音
- 开头
- 复盘
is_reusable_template: false
```

- **分类**：抖音短视频、创始人IP/个人品牌
- **结构**：工作表：细分模块；时间安排；起号前数据分析；短视频选题；15天视频起号流程图；15天直播起号流程图；直播框架与结构；数据复盘思路与模板；9大开头话术结构；3大正文结构
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-2904531AFA6C｜SRC｜完美日记企业微信群发售话术及人设搭建（方案）.xlsx（3/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.1 创始人IP/个人品牌（7份）
- SRC｜完美日记企业微信群发售话术及人设搭建（方案）.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23037
- 23062
platforms:
- wechat_private
stages:
- live_streaming
- publishing_distribution
- private_domain_crm
content_type: source_index
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- 直播
- 企业微信
- 发布
- 微信群
- SRC
- SHEET
- 社群
- 企微
- 人设
is_reusable_template: false
```

- 下午6:15 | 产品细节图+小程序+话术 | 预热、制造稀缺感 | 因为太优惠😭品牌方每次都是给一点点库存‼️抢到就是赚到~宝贝们要做好加购蹲点的准备哈￼ 需要买两条的宝贝今晚7点30分蹲直播间领10元优惠券哦~🈵2⃣1⃣8⃣➖1⃣0⃣只有直播间有哦，限量‼️
- 下午6:53 | 产品细节图+小程序+话术 | 种草 | 🌟星月款项链限量送耳钉😭😭赠品先到先🉐️只有3⃣️0⃣️0⃣️‼️ 今晚宝们一定一定蹲点直播间 ➖➖➖➖➖➖➖➖➖ ✅咱们今晚上的周大生饰品都是S925纯银材质~每款都有证签保证~ ㊙金属过敏的宝贝也可以放心佩戴~￼库存不多要拼手速啦～ 🏆【周大生官方授权正品】 每一款镶宝石款式项链都有配套鉴定证书～宝们放心加购哦
- 下午7:06 | 产品细节图+小程序+话术 同时修改了群公告 | 活动提醒 | @所有人 🚨风车/铜钱手链加购超库存 😭今晚8⃣点❗锁定本群直播 快点开上方链接🔗提前加购👆🏻 限量【🈵2⃣1⃣8⃣➖1⃣0⃣】 今晚7⃣点半👆🏻直播间抢满减券 ➖➖➖➖➖➖➖ 🔥万众瞩目👀周大生来啦‼ 🈶星月项链 💰119 🎁送锆石耳钉（限300） 🈶可旋转动风车项链💰129 🈶旋转萌动风车耳饰 💰149 🈶旋转萌动风车手链💰139 🈶小蛮腰锁骨链 💰119 🈶繁星叠戴锁骨链 💰129 🈶双环手链 💰149 🈶珍珠手链 💰139 🈶铜钱手链 💰179 ➖➖➖➖➖➖➖➖➖ 链接已上❗❗🉑提前加购￼
- 下午7:36 | 话术+小程序 | 引导进直播间 | 👆🏼7⃣️点3⃣️0⃣️直播间抢券 👆🏼7⃣️点3⃣️0⃣️直播间抢券 ❌第一波优惠券已经抢完❗去直播间抢第二波
- 下午7:54 | 产品细节图+小程序+话术 同时修改了群公告 | 活动提醒、从众效应 | @所有人 ❌所有款加购❗已超8⃣️倍❌ ❌所有款加购❗已超8⃣️倍❌ ⏰今晚7:30👆🏻直播抢券 ⏰8⃣️点开抢‼️55分刷新抢 【🈵②①⑧➖1⃣️0⃣️】 😭锁定本群直播提前加购🔥 ➖➖➖➖➖➖➖ 🔥万众瞩目👀《周大生》‼️ 🈶星月项链 💰1⃣️1⃣️9⃣️ 🎁送锆石耳钉（限300） 🈶风车 项链 💰129 🈶风车 耳饰 💰149 🈶风车 手链 💰139 🈶珍珠 手链 💰139 🈶铜钱 手链 💰179 🈶繁星叠带项链💰129 🈶锁骨链等低至💰119 ➖➖➖➖➖➖➖➖➖ 😭😭😭开抢就秒没的，上次 没抢到的宝都懂，所以这次一 定要蹲好了呀‼️送人都合适
- 下午8:45 | 产品细节图+小程序+话术 | 库存播报、促进围观用户下单 | 👿风车/星月/铜钱/已售🈳 ⚠️直降100-160元✔️超值 👿双环手链最后5⃣️ 0⃣️ 👿珍珠手链最后6⃣️ 4⃣️ ❌有货‼️抓紧时间去拍‼️没有了🤧 不要跟完子哭啦！
- [SHEET]小完子企业微信号具体设置
- [SHEET]企微群基础设置
- 小完子 | 种草+发布活动信息、维护社群 | 小完子助理 | 协助种草+发布活动信息 | 水军5个以上 | 小完子每次发出活动、产品信息后，水军会从各个角度讨论产品、问答式引出产品卖点

## KB-FULL-A4F718257B1E｜SRC｜完美日记企业微信群发售话术及人设搭建（方案）.xlsx（2/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.1 创始人IP/个人品牌（7份）
- SRC｜完美日记企业微信群发售话术及人设搭建（方案）.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23037
- 23062
platforms:
- wechat_private
stages:
- live_streaming
- private_domain_crm
- publishing_distribution
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 企业微信
- 社群
- 发布
- 互动
- 微信群
- SRC
- SHEET
- 企微
- 人设
is_reusable_template: false
```

**关键字段/流程摘录：**
- [SHEET]企微社群时间线及话术SOP
- 完美日记企业微信社群发售时间线及引导下单话术SOP
- 时间 | 动作 | 目的 | 话术 | 备注
- 前一天晚上11:00 | 发布第二天的活动预告 | 预热 | 心机饰品💖只要百元⁉️ 不输大牌的秘诀来了📚 戳👆👆瞧它们长啥样 ~晚安💤咯 🌙宝们
- 早上8:45 | 主推产品图片+小程序+话术 | 活动预告 | 🎊周大生饰品专场来袭🎊 ‼️蹲好今晚8⃣️点直播间‼️ 【🈵2️⃣1️⃣8️⃣➖1️⃣0️⃣】 🈶星月项链 💰119 🎁送锆石耳钉（限300） 🈶可旋转动风车项链💰129 🈶旋转萌动风车耳饰 💰149 🈶旋转萌动风车手链💰139 🈶小蛮腰锁骨链 💰119 🈶繁星叠戴锁骨链 💰129 🈶铜钱手链 💰179 🈶双环手链 💰149 🈶珍珠手链 💰139 ➖➖➖➖➖➖➖➖➖ 【8⃣月好物自助下单🔍】 ☑️芝麻丸/红豆薏米丸/养生茶 ☑️Cosbeauty脱毛仪 ☑️SKG筋膜枪/颈部按摩仪
- 上午10:30 | 主推产品图片+小程序+话术 | 发布信息、种草 | 🎊周大生饰品专场来袭🎊 ‼️蹲好今晚8⃣️点直播间‼️ 【🈵2️⃣1️⃣8️⃣➖1️⃣0️⃣】 🈶星月项链 💰119 🎁送锆石耳钉（限300） 🈶可旋转动风车项链💰129 🈶旋转萌动风车耳饰 💰149 🈶旋转萌动风车手链💰139 🈶小蛮腰锁骨链 💰119 🈶繁星叠戴锁骨链 💰129 🈶铜钱手链 💰179 🈶双环手链 💰149 🈶珍珠手链 💰139 ➖➖➖➖➖➖➖➖➖ 【8⃣月好物自助下单🔍】 ☑️芝麻丸/红豆薏米丸/养生茶 ☑️Cosbeauty脱毛仪 ☑️SKG筋膜枪/颈部按摩仪
- 中午12:27 | 主推产品图片+小程序+话术 | 种草 | 🎊周大生百元饰品专场来袭🎊 ‼＃蹲好今晚8⃣点群直播间💢 抢🈵2⃣1⃣8⃣➖1⃣0⃣大额券 这次有超多百搭新款☝ ⚠先加购⚠先加购⚠ 🔥星月项链【热门款】🔥 💰119🉐限前300名送耳钉 ▪繁星叠带锁骨链💰129🉐 ▪风车项链 💰129🉐 ▪风车耳钉 💰149🉐 ▪风车项链 💰139🉐 ▪小蛮腰锁骨链 💰119🉐 ▪双环经典手链 💰149🉐 ▪珍珠叠带手链 💰139🉐 ▪转运金铜钱手链💰179🉐 ➖➖➖自助🔍下单➖➖➖ 🈶网易严选芝麻丸 💰35.9🉐 🈶SKG颈部按摩仪 💰299🉐 周大生链接已上快抢先加购🔗 ⚠今晚8⃣点⏰今晚8⃣点抢‼ | 群友互动
- 下午3:18 | 产品细节图+小程序+话术 | ＃蹲好今晚8⃣点群直播间💢 【🈵2⃣1⃣8⃣➖1⃣0⃣】 ✨时来运转的小风车当然会转拉😉项链，耳钉，手链都可以转的哟~
- 下午3:14 | 话术 | ♋嘻嘻风车代表时来运转！
走好运🙆这次有风车手链项链跟耳环哦！
♨最近疫情和河南的灾情让大家很难受，希望我们的猪猪们可以好好保护自己，撑过这段时间，大家一定要做好疫情防护￼ | 群友互动

## KB-FULL-FE001B005546｜SRC｜【内容运营】抖音电商优质内容评价标准（短视频+直播）.xlsx（2/2）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜【内容运营】抖音电商优质内容评价标准（短视频+直播）.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23726
- 23751
platforms:
- douyin
stages:
- live_streaming
- interview_shooting
- script_copy
content_type: source_index
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- 直播
- 抖音
- SRC
- 镜头
- 拍摄
- 口播
is_reusable_template: false
```

- a. 语言表达：展示的案例，和介绍的信息是否通俗易懂，在用户理解层面是否具有高门槛 | a. 语言通俗，普通观众可以听懂，涉及专业词汇或案例需加以解释 | a. 大量词汇/语句/案例，普通用户无法理解或理解成本较高容易造成错误解读。
返回运营方案模板合集：[链接已省略]
- a. 反例：单张/多张图片轮播 | a.满足短视频构成要素（如：有镜头/景别变化、叙事逻辑清晰） | a. 搬运或简单改造已有内容（如：单张或多张图片轮播、短视频/直播素材堆砌拼接/叙事逻辑差）
- b. 制作/拍摄怎么样，信息是否完整（反例：视频/直播/图片拼接，低成本制作） | b. 介绍完整丰富（口播介绍/画面展示均可），通过横纵评测、知识科普、技能教学等全方位呈现商品 | b. 内容和商品关联度低，商品信息少，内容不完整

## KB-FULL-F6A2C6428710｜SRC｜【电商运营】快速看懂抖音店铺的数据-全（含注释）.xlsx（2/2）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜【电商运营】快速看懂抖音店铺的数据-全（含注释）.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23778
- 23803
platforms:
- douyin
stages:
- live_streaming
- engagement
- conversion
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 直播
- 指标
- 抖音
- 互动
- SRC
- SHEET
- L4
- 风险
- 销售
- 成交
- 主播
is_reusable_template: false
```

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 抖店带货体验分 | 说明 | 平台将根据最近90天店铺的商品质量、物流履约能力、服务情况对店铺进行综合评分(有效支付订单不足30单；已永久停业商家和超市商家不展示分数，实付金额<=2元的订单不参与体验分计算。
- 关注点 | 有效支付订单≥30单，实付金额<=2元的订单不参与体验分计算
- 权益 | 【流量倾斜】体验分越低，流量加权越小； ​
- 【结算账期】体验分越低，结算账期越长，详见《商家货款结算日期》实施细则；​
- 信誉分 | 说明 | 在商品评价中，买家若给予“描述相符”项好评，则商家信誉积分加1分；若给予“描述相符”项差评，则减1分；若给予“描述相符”项中评，则信誉积分不变，若买家在订单确认收货后15天内未评价，则信誉积分加0.7分。
- 权益 | 【C端显示】平台将对用户展示所在店铺的信誉等级，提升消费者购物决策力；当店铺不满足以下任一要求时，平台有权取消信誉等级的C端展示。
- 消费者负反馈（卖家） | 说明 | 消费者负反馈是衡量商品品质、商家服务和物流水平综合指标，覆盖了订单评价、售后、进线投诉等多渠道的消费者反馈原声，通过识别消费者反馈负向内容进行综合评估
- 【口碑分】口碑分订单内容负反馈率选取部分消费者负反馈的数据作为体验评估维度之一，详见《创作者口碑分实施规则》。
- 【权益服务标识管控】正品保障、过敏包退、坏损包退、假一赔十服务标识选取部分消费者负反馈数据综合评估商家违规风险，详见《正品保障服务规范》、《过敏包退服务规范》、《坏损包退服务规范》、《假一赔十服务规范》。
- 达人带货口碑分 | 说明 | 创作者口碑分为5分制，最低为3分，如果创作者分享的商品产生的有效支付订单量中最大的一个行业都不足30笔，则暂不展示得分
- 达人/作者等级 | 说明 | 电商达人等级是一套反映达人在平台上综合电商能力的数字指标体系，根据达人所分享商品的成交、评价等多维度数据综合计算得出。等级共8级，等级越高，综合电商能力越高
- 1级解锁 | 福利任务，设置任务周期吸引用户持续参与互动，加强直播间互动氛围，商达自主定制专属任务条件，看播/分享/下单等任务按需搭配
- 4级解锁 | 【直播预告权限】作者等级 ≥ L4，多场景展现搜索、店铺页、直播动态多渠道曝光预告，激活更多对于主播和商品感兴趣的潜在粉丝
- 订单品质 | 关注点 | 近30天商品品退率门槛；近30天订单差评率门槛；近30天商品投诉率门槛；抖店后台-电商罗盘-商品-商品概览
- 关注点 | 现货订单&【近30天有销售天数>5】&【近30天日均单量>1000】&【近一天订单量>10000】&【近1天订单量/近90天90分位订单量≥1.2】
- 爆单后一周内未能及时发出的应发货订单，豁免发货超时物流积分考核（被平台疫情规则豁免的订单除外）。
- 商品分层 | 说明 | 商品层级G2-G4的商品为好货，表明商品综合表现优异。好货将有机会参与平台各类活动、享受政策性激励补贴等权益加持。层级越高，权益越多～

## KB-FULL-D685C82F6B89｜SRC｜抖音对标账号.xls（1/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜抖音对标账号.xls
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23914
- 23938
platforms:
- douyin
stages:
- live_streaming
- script_copy
- risk_compliance
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- 直播
- 抖音
- 口播
- SRC
- SHEET
- 风险
- 检索
- 剪辑
is_reusable_template: false
```

- **分类**：抖音短视频
- **结构**：工作表：Sheet1；工作表
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 1 | 刘媛媛 | 1503W | 1244 | 职业照 | 北大法律硕士，超级演说家冠军 | 促销信息 | 30s-4m | 横屏 | 无 | 知识工作者 | 读书/童书 | 专业/坚定/拼 | 日常/休闲/职业 | 书房/沙发/户外等 | 近景 | 真人出镜（口播） | 有文化/有激情 | 真实自然 有趣 | 读书/孩子学习 | 提问+故事（案例） | 卖书/带货 | 偏学习类的全能IP
- 3 | 樊登 | 1500W | 7000 | 职业照 | 樊登图书创始人，有5000万用户 | 个人照 | 30s-2m | 横屏 | 无 | 读书人/说书人 | 读书/学习 | 专业/自信 | 日常/休闲/职业 | 书房/活动会场 | 近景/中景 | 真人出镜（口播） | 有文化/自信 | 自信 | 各种书籍解读 | 对话/或解读 | 卖书/会员
- 7 | 洪帮主 | 27W | 317 | 个人签书照 | 出版社实地直播 出版社及绘本馆创业者 | 儿童书架 | 10s-1.5m | 横屏 | 无 | 出版人/绘本推荐 | 儿童绘本/出版人 | 认真/坚持 | 休闲/普通 | 书架/出版社 | 近景/中景 | 真人出镜（口播） | 儿童绘本/ 对接各种出版社 | 朴实 | 记录走进各个出版社的过程 | 。
。
。
| 卖书 | 视频质量差，主要靠直播变现
- 11 | 新华书屋 dyruljbpd358 | 17W | 6 | 读书（文字排版） | 正版图书，仓库发货 | 新华书店夜景店招 | 15s以内 | 竖屏 | 书 | 无 | 新华书店/仓播卖书/便宜 | 随和 | 日常 | 书仓发货背景 | 近景 | 书仓背景+真人拿书介绍 | 便宜 | 1.5倍速 | 书仓/清仓 | 无 | 卖书 | 主要靠直播
- 15 | 心动书苑 | 6.7W | 392 | 读书（文字排版） | 书店正版图书，全场好书一折起 | 女子在书架前看书+账号提示 | 15s以内 | 竖屏 | 无 | 无 | 图书清仓 | 无 | 无 | 图书仓库 | 远景 | 干不下去，清仓甩卖，同一个视频发了上百遍 | 清仓处理 | 无 | 仓库干不下去的场景/卖惨 | 卖惨 | 卖书 | 直播画面暂未看到
- 16 | 小阿玉 yutaodushu1 | 1.9W | 9494 | 看书照 | 谢谢你的关注 | 水果摆拍 | 10s-1.5m | 都有 | 书 | 无 | 卖书 | / | 日常 | 杂乱 | 都有 | 无固定形式 | 无 | 朴实 | 扎乱：影视剪辑/金句/书堆等 | 无 | 卖书 | 视频质量很差，主要靠直播卖货，直播主要在书架前简单的坐播，估计拼的是时长

## KB-FULL-FB6ADA464A97｜SRC｜抖音对标账号.xls（2/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜抖音对标账号.xls
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23914
- 23938
platforms:
- douyin
stages:
- live_streaming
- editing_packaging
- script_copy
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 剪辑
- 抖音
- 图文
- 商业
- XD031777
- SRC
- SHEET
- 销售
- 选题
- 定位
- 口播
- 人设
is_reusable_template: false
```

- 17 | 蘴記書屋 41242063950 | 3.7W | 7 | 蘴記（字体logo ) | 从事图书13年 正版图书，工厂直发 图书清仓 | 图书清仓 | 15s以内 | 竖屏 | 书 | 无 | 图书清仓 | / | / | / | / | / | 无 | / | / | / | 卖书 | 视频无人物处境， 直播暂未看过， 但总销量有3.2万件
- 18 | 意林优选好书 | 13.6W | 112 | 意林（logo ) | 我就是那个跟你一起长大的《意林》，18年意林陪你正青春 | 文海无涯， 意林作舟 | 10s-1.5m | 竖屏 | 书 | 无 | 书刊/杂志 | / | 日常 | 书架 | 近景 | 图文+口播金句 | 无 | 普通 | 金句 | 无 | 卖书 | 从21年10月22号开始直播120多场，总销售数量破10万+
- 19 | 有书有弦 607964456 | 117W | 289 | 有书有弦 | 有书有弦，一本书，一个故事 | 愿你出走半生，归来认识少年；
愿你红尘入土，归来认识少女 | 1.5m-3.5m | 横屏 | 无 | 无 | 影视剪辑带货 | / | / | / | / | / | / | / | 影视剪辑 | 通过影视内容带书 | 卖书 | 从18年开始起号，开始用图文火了很多视频，最近一年没有直播记录，应该是从没有直播过，目前总带货数2.4万件
- 20 | 历史五千年 978924433 | 273W | 991 | 历史五千年 | 以史为镜，可以知兴替；
以人为镜，可以明得失 | 读书点燃智慧，智慧照亮人生 | 10s-3.5m | 横屏 | 无 | 无 | 影视剪辑带货 | / | / | / | / | / | / | / | 影视剪辑 | 通过影视内容带书 | 卖书 | 18年开始起号，近一年没有直播过，目前总带货数10万+件
- 21 | 深度思维 XD031777 | 252 | 70 | 深度思维 | 读书是世界上门槛最低的高贵，多读书，改变气质，提升格局 | 灯泡+大脑 读书提升思维，思维改变人生 | 10s-1.5m | 横屏 | 无 | 无 | 影视剪辑带货 | / | / | / | / | / | / | / | 影视剪辑 | 通过影视内容带书 | 卖书 | 21年6月25号开始起号，近一年没有直播过，目前总带货数10万+件
- [SHEET]工作表
- 对标账号表
- 对标账号 | 热度维度 | 账号维度 | 作品维度 | 各项细节 | 商业维度 | 其他
- 名称 | 粉丝 | 作品数 | 头像风格 | 简介风格 | 背图内容 | 时长 | 横竖 | 道具 | 人设 | 标签 | 态度 | 造型穿搭 | 场景 | 景别 | 形式 | 记忆点 | 语言 | 选题方向 | 内容结构 | 商业定位 | 其他备注

## KB-FULL-52A066E733DF｜SRC｜直播短视频项目推进计划（图）.pdf

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜直播短视频项目推进计划（图）.pdf
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 24082
- 24089
platforms:
- douyin
stages:
- live_streaming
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
- 直播
- 抖音
- 知识库
- SRC
- 风险
- 检索
is_reusable_template: false
```

- **分类**：抖音短视频、直播、项目管理/绩效/排期
- **结构**：PDF页数：1；可抽取文本字符：0
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**读取说明**：该文件为加密、图片型或文本层极少的资料。本知识库仅保留文件级索引；相关知识由视觉检查或同类模板交叉归纳，不推测未读取文本。

## KB-FULL-940EF31BA9C7｜SRC｜双安企业社群运营工作表.xlsx（2/2）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.6 社群/训练营（24份）
- SRC｜双安企业社群运营工作表.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 26241
- 26266
platforms:
- wechat_private
stages:
- live_streaming
- publishing_distribution
- private_domain_crm
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 直播
- 社群
- 发布
- 文案
- 互动
- 销售
- 企业微信
- SRC
- SHEET
- 需求
- 转化
- 推流
is_reusable_template: false
```

**关键字段/流程摘录：**
- [SHEET]运营工作表
- 1、初期用户动作：扫码（个人码、群码）--入群注册转化（小程序）--日常内容触达--定制活动促购/促活--裂变活动拓客 2、直播代货锁定执行时间，培养客户观看与消费习惯 3、工作日下午时段与周末全天时段推送需围绕【客户到店】这一目标制定 | hgjmdc53B0
- 社群运营SOP框架
- 序号 | 项目类 | 项目 | 负责人 | 前置完成 | 周一 | 周二 | 周三 | 周四 | 周五 | 周六 | 周日
- 10:00:00 | 12:00:00 | 16:00:00 | 17:00:00 | 19:00:00 | 10:00:00 | 12:00:00 | 16:00:00 | 17:00:00 | 19:00:00 | 10:00:00 | 12:00:00 | 16:00:00 | 17:00:00 | 19:00:00 | 10:00:00 | 12:00:00 | 16:00:00 | 17:00:00 | 19:00:00 | 10:00:00 | 12:00:00 | 16:00:00 | 17:00:00 | 19:00:00 | 10:00:00 | 15:00:00 | 10:00:00 | 15:00:00
- 1 | 入群前期 | 创建企业微信社群 | 1、发布内容已引流到店为主 2、发布内容需与社群主题匹配 | 1、发布内容已引流到店为主 2、发布内容需与社群主题匹配
- 12 | 当期主推品牌种草内容【群内活跃】 | 1、每周根据直播计划收集/制作种草文案 2、每周中午及晚间发布种草内容+购买二维码 3、直播期间群内互动增强，直播产品与种草文案同步发送（同直播分工表）
- 19 | 直播互动 | 直播预告 | 1、固定直播带货时间 2、固定预告通知模板 3、执行同直播分工表
- [SHEET]直播分工表
- [SHEET]单次活动剧本
- 前期 | 活动制定 | 1、直播活动：品牌--选品--折扣--直播人--预热--海报--推流--直播--抽奖--引流--销售--抽奖--引流--销售--预告 | [链接已省略]
- 3、裂变活动：品牌--选品--定价--工具--预热--执行--引流--互动--开奖--预告
- 执行策略 | 1、群内活动不能过于单一，丰富的形式提升群活跃才能更好的了解用户需求与喜好
- 2、多个活动必须做好排期，从开始到结束再到预告环环相扣。确保客户对活动的关注唯一性，并更好的将当期活动品牌与产品对用户进行传达渗透
- 3、初期建群尽量分类汇总，后期运营中可以建立临时群（直播中奖群、活动中奖群），对客户进行临时建群既方便企业员工添加客户，更方便对其备注标签
- [SHEET]运营内容样式
- 每日推送 图+文案 | 1、10：00早安问候+主推活动，吸引用户关注当周活动 2、下午推送优惠券，刺激用户到店消费 3、定期推送直播预告（1、整合海报 2、单品海报：将产品与优惠力度单张制作，多次推荐）
- 定制推送 | 1、制定计划（选品、促销方式） 2、固定执行周期，培养用户习惯 3、到店活动邀请

## KB-FULL-C71A0B439747｜SRC｜品牌商场社群运营sop框架.xls

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.6 社群/训练营（24份）
- SRC｜品牌商场社群运营sop框架.xls
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 26267
- 26292
platforms:
- wechat_mp
- wechat_private
stages:
- live_streaming
- private_domain_crm
- publishing_distribution
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 直播
- 社群
- 发布
- 企业微信
- 公众号
- 销售
- 转化
- 微信群
- SRC
- SHEET
- 风险
- 需求
- 检索
- 文案
- 推流
- 互动
is_reusable_template: false
```

- **分类**：社群/训练营、项目管理/绩效/排期
- **结构**：工作表：运营工作表（公众号-文档干货库）；单次活动剧本；直播分工表；运营内容样式
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]运营工作表（公众号-文档干货库）
- 1、初期用户动作：扫码（个人码、群码）--入群注册转化（小程序）--日常内容触达--定制活动促购/促活--裂变活动拓客
- 2、直播代货锁定执行时间，培养客户观看与消费习惯
- 3、工作日下午时段与周末全天时段推送需围绕【客户到店】这一目标制定
- 品牌商场社群运营SOP框架
- 1 | 入群前期 | 创建企业微信社群 | 1、发布内容已引流到店为主 | 1、发布内容已引流到店为主
- 2 | 设定企业微信群规 | 2、发布内容需与社群主题匹配 | 2、发布内容需与社群主题匹配
- 5 | 当期主推产品内容话术【产品功能亮点/价格优势/数量剩余/购买方式/领取方式/售后服务】
- 12 | 当期主推品牌种草内容【群内活跃】 | 1、每周根据直播计划收集/制作种草文案
- [SHEET]单次活动剧本
- 前期 | 活动制定 | 1、直播活动：品牌--选品--折扣--直播人--预热--海报--推流--直播--抽奖--引流--销售--抽奖--引流--销售--预告
- 3、裂变活动：品牌--选品--定价--工具--预热--执行--引流--互动--开奖--预告
- 福利确认 | 1、会员注册：大力的的优惠券刺激用户线上会员注册转化
- 执行策略 | 1、群内活动不能过于单一，丰富的形式提升群活跃才能更好的了解用户需求与喜好
- 2、多个活动必须做好排期，从开始到结束再到预告环环相扣。确保客户对活动的关注唯一性，并更好的将当期活动品牌与产品对用户进行传达渗透
- 3、初期建群尽量分类汇总，后期运营中可以建立临时群（直播中奖群、活动中奖群），对客户进行临时建群既方便企业员工添加客户，更方便对其备注标签
- [SHEET]直播分工表
- [SHEET]运营内容样式

## KB-FULL-97DED05F6E67｜SRC｜群响浪潮式预告社群SOP.xlsx（2/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.6 社群/训练营（24份）
- SRC｜群响浪潮式预告社群SOP.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 26558
- 26579
platforms:
- douyin
- wechat_channels
- wechat_private
stages:
- live_streaming
- private_domain_crm
- interview_shooting
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 视频号
- 直播
- 销售
- 访谈
- 社群
- 抖音
- 企业微信
- SRC
- SHEET
- 私域
- 私信
- 标题
- 主播
is_reusable_template: false
```

**关键字段/流程摘录：**
- [SHEET]预约群
- 阶段 | 时间 | 标题 | 内容 | 海报
- 预约群设置 | 5月29日 9:30 | 后台设置 | 企业微信自动建群：群名、群公告、群设置
- 群名 | 6.6 群响四周年预约群
- 群公告 | 感谢铁子们关注，我是群响创始人刘思毅！
1，本群是群响四周年活动预约群，主要用于活动预约、开放提醒，活动时间：6月6日10点-6月9日24点！
2，群响会员权益和四周年活动规则、价格介绍如下👇，本次活动的价格优惠非常大，各位可以提前了解～ ht 3，6月6日当天会有四周年线上直播，邀请 15 位行业代表人物，10 小时无保留分享，和年轻创业者一起向前！
4，本群暂时禁言中，6月6日前开启。
群内私加好友会被抱出群聊，现阶段有问题可以直接私信我！
欢迎各位置顶本群，获取活动信息提醒！
6.6日不见不散！
| 推文链接
- 6月6日 销售销售 | 提前预告✅ | 群公告 9:00 | 还有 1 个小时，群响四周年活动开始咯！
10 点活动正式开启，最低可以 999 元的价格加入会员！
1⃣️ 老会员（6-7日）：999 元续一年，1599 续 2 年（超超超级划算）；
2⃣️ 新会员：从 999 元开始，每报满 100 人，就涨价 100 元，直到涨回原价 1999 元！
（越早抢越优惠） 3⃣️ 活动期间续费 or 加入的会员，可获得四周年专属刊物：2023 视频号搞钱特刊！
就在 10 点准时开放报名，注意收藏链接抢购： 蹲守 10 点！
越早报名，价格越划算哦！
一会见嘿嘿～
- 直播+价格策略 全天实时在群里同步已经报名xx人，现在xx元，欢迎立马扫码加入 搭配全天实时发直播嘉宾分享内容的信息 | 10:10 1099 元 | 哈哈哈哈哈 5 分钟，999 的抢没咯！
现在价格是 1099，非常非常划算的价格，这辈子的群响会员最低价！
请入手：
- 12:00 直播开启 | 群响四周年，马拉松直播正式开启！
12个小时，刘思毅访谈15位最具代表性的群响会员，一起讲讲他们今年关注的业务重点与搞钱方向！
顶级投资人、知识IP、消费品牌创始人、90后厂长、抖音主播、视频号IP、KOC团长、私域升单手、抖音IP操盘 戳👇进直播间，刘思毅正在分享他2023的流量观察！
➡ #视频号：群响刘思毅 ⚠️⚠️⚠️群响四周年感恩活动正在进行中 老会员续费 999/年，新会员现在报名价格为 1299 元一年 点击链接加入会员，现在依旧是全年最低价呀～仅限今天么么 | 直播链接
- 12:45 直播 | 群响四周年直播，第一位访谈嘉宾，就是视频号本号！
2023绕不开的仅存的流量红利。
润宇作为群响的老朋友，作为视频号头部大V，今天他不光会讲视频号道和术，还会跟我们分享他的创业故事！
为什么要重注视频号，听听局内人的观点和看法！
请关注视频号的朋友，进来，听！
请爱群响爱刘思毅的，进来听！
➡ #视频号：群响刘思毅 ⚠️⚠️⚠️群响四周年感恩活动正在进行中 新会员 1299 名额不多咯！
立马涨价 1399！
手慢无哦请抢么么 | 直播链接
- 13:40 1399 元 | 我宣布！

## KB-FULL-C7C0B0814E36｜SRC｜群响浪潮式预告社群SOP.xlsx（3/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.6 社群/训练营（24份）
- SRC｜群响浪潮式预告社群SOP.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 26558
- 26579
platforms:
- douyin
- wechat_channels
stages:
- live_streaming
- private_domain_crm
- business_strategy
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 直播
- 视频号
- 抖音
- 社群
- 商业
- 主播
- SRC
- IP
is_reusable_template: false
```

百见铁子是我的亲妹儿哈哈哈哈哈，我太喜欢这个人了。
一个从大厂跑路，从北京到杭州的南方妹子，口条犀利，说遍整个知识付费圈。
能得罪的人都得罪了一遍哈哈哈哈，人称知识付费第一质检员。
想跟百见唠打工、创业，大厂，跑路，IP。
好多好多话。
大厂铁子，IP铁子，知识付费铁子，群响铁子，请来！
➡ #视频号：群响刘思毅 ⚠️⚠️⚠️群响四周年感恩活动正在进行中 现在价格为 1399 元！
点击链接加入群响会员，现在依旧是最佳优惠！
仅限今天，价格越涨越高咯！
各位抓紧上车！
点击链接加入会员，现在依旧是全年最低价呀么么 | 直播链接
- 16:25 1499 元 | 网传刘思毅的亲表哥，来了。
网红校长跟我相识于微时，那时候他还是新东方的英语老师，五六年过去，他突然成了我的表哥了哈哈哈。
抖音红透半边天的头部知识博主，然后在巅峰时期，突然从北京跑到大理。
表哥是个神人。
俺们的四周年，必然不远万里要给他从大理请过来，聊聊知识付费，聊聊培训，聊聊IP，聊聊创业与生活。
➡ #视频号：群响刘思毅 ⚠️⚠️⚠️群响四周年感恩活动正在进行中 现在价格为 1499 元！
仅限今天，价格越涨越高咯！
各位抓紧上车！
点击链接加入会员，现在依旧是全年最低价呀么么 | 直播链接
- 17:00 直播 | 此时此刻正在直播的是前交个朋友主播大力铁子，现个体创业者。
从交个朋友的台前到幕后，从打工到创业，大力感受到的抖音流量变迁，抖音直播操盘。
今天没有比交个朋友更懂直播，更懂卖货的主播了吧。
➡ #视频号：群响刘思毅 ⚠️⚠️⚠️群响四周年感恩活动正在进行中 现在价格为 1599 元！
仅限今天，价格越涨越高咯！
各位抓紧上车！
点击链接加入会员，现在依旧是全年最低价呀么么 | 直播链接
- 19:00 1599 元 | 据说出去分享要好多好多钱的沈帅波，让他来跟我唠嗑直播。
他是知名财经博主，我想通过他的视角，更加纵深的帮我们解剖下，中国商业的新增量，到底在何方。
以及这几年经济的变化下，不同产业的业态，更宏观的角度来说，都发生了什么。
总之千里万里都来贺俺们四周年的感觉，请来听！
➡ #视频号：群响刘思毅 ⚠️⚠️⚠️群响四周年感恩活动正在进行中 现在价格为 1599 元！
仅限今天，价格越涨越高咯！
各位抓紧上车！
点击链接加入会员，现在依旧是全年最低价呀么么 [链接已省略] | 直播链接
- 20:00 直播 | 喜欢燕爷，我的另一个世界的灵魂化身。
富二代创业做本地生活，跟着王兴打过大仗的女人，然后摇身一变来杭州城了情感赛道的操盘手。
来听听燕爷如何做一个万人在线的抖音情感直播间！
非常强的业务操盘能力，和商业认知。
见过大钱，见过大风大浪，非常非常值得各位宝宝学习。
➡ #视频号：群响刘思毅 ⚠️⚠️⚠️群响四周年感恩活动正在进行中 新会员现在价格为 xxx 元！
马上涨回原价 1999 元！
快戳链接上车：htt | 直播链接

## KB-FULL-28553AEFF123｜SRC｜02-运营项目落地模板-大事件.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.12 项目管理/绩效/排期（17份）
- SRC｜02-运营项目落地模板-大事件.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28194
- 28217
platforms:
- wechat_private
stages:
- live_streaming
- private_domain_crm
- risk_compliance
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- SRC
- SHEET
- G2-
- 风险
- 销售
- 社群
- 检索
- 企微
is_reusable_template: false
```

- **分类**：项目管理/绩效/排期
- **结构**：工作表：G2-大事件
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]G2-大事件
- 事件 | 内容 | 工作项 | 时间安排
- 企微群里裂变 | 建立交流群
- 持续加人
- 社群运营
- 新人裂变
- 全天直播 | 直播时间
- 直播内容确定
- 直播议程
- 直播宣传
- 直播流程测试
- 直播赠送课件、资料
- 直播回放
- 分销发售 | 分销开始时间
- 用户承接
- 直播销售

## KB-FULL-0AC0CEAE51EE｜SRC｜新媒体月度工作计划进度表.xlsx（2/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.12 项目管理/绩效/排期（17份）
- SRC｜新媒体月度工作计划进度表.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28510
- 28531
platforms:
- douyin
- wechat_mp
stages:
- live_streaming
- editing_packaging
- conversion
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 抖音
- 公众号
- SRC
- SHEET
- 销售
- 定位
- 剪辑
- 主播
is_reusable_template: false
```

**关键字段/流程摘录：**
- [SHEET]新媒体月度工作进度表（公众号-文档干货库）
- 新媒体运营月度工作进度表
- 2022-05-10 00:00:00 | 2022-06-10 00:00:00 | 6 | 今天是 | 2022-05-16 00:00:00
- 平台 | 工作事项 | 工作内容 | 计划开始时间 | 计划结束时间 | 部门配合 | 进度 | 备注1 | 备注2 | 2022-05-10 00:00:00 | 2022-05-11 00:00:00 | 2022-05-12 00:00:00 | 2022-05-13 00:00:00 | 2022-05-14 00:00:00 | 2022-05-15 00:00:00 | 2022-05-16 00:00:00 | 2022-05-17 00:00:00 | 2022-05-18 00:00:00 | 2022-05-19 00:00:00 | 2022-05-20 00:00:00 | 2022-05-21 00:00:00 | 2022-05-22 00:00:00 | 2022-05-23 00:00:00 | 2022-05-24 00:00:00 | 2022-05-25 00:00:00 | 2022-05-26 00:00:00 | 2022-05-27 00:00:00 | 2022-05-28 00:00:00 | 2022-05-29 00:00:00 |…
- 部门 | 相关内容 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 | 29 | 30 | 31 | 32 | 33 | 34 | 35 | 36 | 37
- 抖音 | 抖音账号基础搭建 | 账号注册与认证 | 2022-05-10 00:00:00 | 2022-05-11 00:00:00 | 1 | 平台已注册，未实名 （手机号：15224045596） 暂未认证 | 未认证原因：营业执照包含“茶文化”涉及茶叶销售，有一定概率认证无法通过 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 | 29 | 30 | 31 | 32 | 33 | 34 | 35 | 36 | 37
- 抖音运营内容搭建 | 输出内容收集整理与制作 | 2022-05-10 00:00:00 | 2022-05-13 00:00:00 | 品牌部 | 尽量提供未剪辑的原始素材 内容包括但不限于产品介绍、工厂制作工艺、活动会场等 | 0.1 | 讨论确定输出的内容定位 | 计划推送 1、产品介绍短视频 2、工厂制作短视频 3、主播出镜短视频

## KB-XIXI-9B323C2D634C｜4.4 内容资产分类 [E1]

```yaml
title_path:
- 4. 阶段2：IP资产盘点
- 4.4 内容资产分类 [E1]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 284
- 295
platforms:
- platform_agnostic
stages:
- live_streaming
- conversion
- topic_planning
content_type: checklist
evidence_labels:
- E1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 内容资产
- E1
- 转化
- 热点
- 复盘
- 商业
- 咨询
- 人设
is_reusable_template: false
```

| 资产类型 | 示例 | 适合内容 | 主要价值 |
|---|---|---|---|
| 结果资产 | 做出过的项目、客户效果 | 案例、复盘、方法 | 信任与转化 |
| 经历资产 | 转行、创业、失败、逆转 | 故事、观点、人设 | 人格连接 |
| 认知资产 | 对行业的判断 | 反认知、热点点评 | 流量与专业度 |
| 方法资产 | 可复制的步骤和工具 | 教程、清单、拆解 | 收藏与关注 |
| 关系资产 | 客户、同行、大咖 | 对谈、联合内容 | 背书与扩散 |
| 场景资产 | 工作地、工厂、直播间 | Vlog、观察、实拍 | 真实性与差异化 |
| 产品资产 | 课程、咨询、服务、商品 | 问题解决、案例、直播 | 商业承接 |

## KB-XIXI-E9CDE3C5B455｜策划

```yaml
title_path:
- 17. 阶段13—14并行：直播运营
- 17.1 直播前
- 策划
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1331
- 1341
platforms:
- platform_agnostic
stages:
- live_streaming
- title_hook
- risk_compliance
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 风险
- 标题
- 封面
- 场控
is_reusable_template: false
```

- 封面；
- 标题；
- 主题；
- 产品；
- 话术结构；
- 权益和上架顺序；
- 风险词；
- 场控与客服分工。

## KB-XIXI-B97D06926E87｜知识循环

```yaml
title_path:
- 17. 阶段13—14并行：直播运营
- 17.2 直播中 [C1]
- 知识循环
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1353
- 1362
platforms:
- platform_agnostic
stages:
- live_streaming
- conversion
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- C1
- 销售
is_reusable_template: false
```

课程示例：

```text
20分钟干货 + 10分钟销售讲解
```

实际应根据直播类型和用户停留调整。

## KB-XIXI-9BF0F9CA5B87｜销售四步

```yaml
title_path:
- 17. 阶段13—14并行：直播运营
- 17.2 直播中 [C1]
- 销售四步
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1363
- 1371
platforms:
- platform_agnostic
stages:
- live_streaming
- conversion
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- C1
- 销售
is_reusable_template: false
```

课程表达“你有病—我有药—药有效—现在要”，工程化为：

1. 描述问题；
2. 提出解决方案；
3. 提供证据；
4. 给出行动。

## KB-XIXI-39A0FC734827｜17.4 直播问题诊断

```yaml
title_path:
- 17. 阶段13—14并行：直播运营
- 17.4 直播问题诊断
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1389
- 1399
platforms:
- platform_agnostic
stages:
- live_streaming
- editing_packaging
- conversion
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 直播
- 自然流
- 销售
- 标题
- 投流
- 成交
- 封面
- 包装
- 人设
is_reusable_template: false
```

| 症状 | 可能原因 | 优先动作 |
|---|---|---|
| 进入少 | 封面、标题、投流或人群弱 | 改入口包装和引流素材 |
| 进入后迅速离开 | 自我介绍慢、价值不清 | 前3分钟重写 |
| 停留高但不点商品 | 产品关联弱、展示不足 | 加场景、权益和卖点 |
| 点击高但不成交 | 价格、证据、异议处理弱 | 强化案例和决策理由 |
| GMV高但粉丝低 | 强销售、弱人设 | 增加长期价值和关注理由 |
| 在线低但GMV高 | 可能是付费/平播模型 | 不套用自然流标准 |

## KB-XIXI-8D454F77D537｜33.4 引擎四：直播与社交扩散

```yaml
title_path:
- 33. 专题强化三：流量推广的五引擎系统
- 33.4 引擎四：直播与社交扩散
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2987
- 2990
platforms:
- platform_agnostic
stages:
- live_streaming
- conversion
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 销售
- 转化
is_reusable_template: false
```

直播既是流量入口，也是信任和转化场。第5课提出直播前设备、工具、主题和产品准备，直播中包含三分钟自我介绍、知识循环和销售四步。

## KB-XIXI-E70997D1D70B｜社交扩散

```yaml
title_path:
- 33. 专题强化三：流量推广的五引擎系统
- 33.4 引擎四：直播与社交扩散
- 社交扩散
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 3013
- 3024
platforms:
- platform_agnostic
stages:
- live_streaming
- automation_workflow
content_type: checklist
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 直播
is_reusable_template: false
```

社交转发通常来自：

- 内容替用户表达态度；
- 能帮助他人解决问题；
- 适合作为群体内部谈资；
- 提供清单、模板和提醒；
- 涉及共同经历和身份认同。

Agent在设计转发目标时，应明确“用户为什么愿意把这条内容发给另一个人”。

## KB-XIXI-1B352BF8453B｜矩阵周排期示例

```yaml
title_path:
- 34. 专题强化四：矩阵号从规划到放量的完整实施手册
- 34.9 第八步：发布编排与账号协同
- 矩阵周排期示例
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 3354
- 3366
platforms:
- xhs
stages:
- live_streaming
- topic_planning
- knowledge_governance
content_type: checklist
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 热点
- 切片
- 矩阵
- 图文
- 小红书
- FAQ
- 编排
- 放量
- 成交
- 复盘
- 发布
- 人设
is_reusable_template: false
```

| 星期 | 主号 | 知识号 | 案例号 | 直播切片号 | 小红书 |
|---|---|---|---|---|---|
| 周一 | 行业观点 | 方法步骤 |  | 上周问答 | 清单图文 |
| 周二 |  | 常见误区 | 客户案例 |  | 案例长文 |
| 周三 | 人设故事 |  |  | 高光切片 |  |
| 周四 | 热点判断 | 热点解释 |  | 直播预告 | 热点图文 |
| 周五 | 代表作 | 工具模板 | 结果证据 | 成交异议 | 经验总结 |
| 周末 | 直播/复盘 | FAQ |  | 直播切片 | 搜索长尾 |

该表为示例，不是固定频次。

## KB-XIXI-2A102C191F07｜4.6.1 四级职业阶梯

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.6 职业发展地图
- 4.6.1 四级职业阶梯
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4395
- 4407
platforms:
- wechat_private
stages:
- live_streaming
- editing_packaging
- topic_planning
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 剪辑
- 多账号
- 选题
- 转化
- 私域
- 投放
- 定位
is_reusable_template: false
```

课件给出的职业阶梯为：

| 阶段 | 课程定义 | 主要工作 |
|---|---|---|
| 初阶IP编导 | 爆款IP剪辑师 | 从剪辑切入，建立内容敏感度和交付能力 |
| 资深IP编导 | 负责策划定位、选题、拍剪、运营、直播和变现 | 独立承担单个IP的主要内容链路 |
| 项目流量负责人 | 负责项目流量端的全部，不限于某一个IP账号，而是整个流量端口 | 统筹多账号、多平台、直播、投放和转化 |
| 老板／公司合伙人 | 除流量外，还要懂产品设计、私域搭建和团队管理 | 对项目经营和组织结果负责 |

课件中的收入区间属于讲师经验示例：初阶页面标注“月入1万—5万”，资深页面标注“月入2万—10万”。这些数值不代表统一市场标准。

## KB-XIXI-B0B7B69A06F5｜4.8.4 带时间戳的平台结论

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.8 抖音、视频号与小红书的做号区别
- 4.8.4 带时间戳的平台结论
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4539
- 4546
platforms:
- xhs
- douyin
- wechat_channels
stages:
- live_streaming
- automation_workflow
content_type: principle
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 视频号
- 小红书
- agent
- 抖音
- 直播
is_reusable_template: false
```

课件中的2024年判断是：

> 抖音和视频号要会，小红书要打通，直播要快速行动；流量红利褪去后，剩下的是专业红利和信任红利。

Agent引用时必须标注这是课程当时的判断，并在执行前核验当前平台生态。

## KB-XIXI-6DE934D52BA3｜6.6 案例：直播操盘手账号策划

```yaml
title_path:
- 六、第3课：账号定位策划篇
- 6.6 案例：直播操盘手账号策划
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5147
- 5156
platforms:
- platform_agnostic
stages:
- live_streaming
- account_positioning
- paid_growth
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 账号定位
- 投流
- 定位
is_reusable_template: false
```

课程案例中的IP具备以下条件：

- 直播操盘手；
- 自营盘营收过亿；
- 会短视频、直播和投流；
- 希望通过IP账号链接老板、筛选项目；
- 目标客户为年收入100万元以上的老板。

## KB-XIXI-F61A96141A80｜7.3 现场知识点引导

```yaml
title_path:
- 七、第4课：采访实战教学
- 7.3 现场知识点引导
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5335
- 5345
platforms:
- platform_agnostic
stages:
- live_streaming
- interview_shooting
- engagement
content_type: platform_rule
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 采访
- 转化
- 直播
- 互动
is_reusable_template: false
```

实拍内容中，IP围绕直播间互动和平台算法展开解释。编导的做法包括：

1. 预先确认“共有几个知识点”；
2. 让IP按知识点逐层讲；
3. 在关键处追问原因；
4. 要求IP解释平台、用户和商家之间的关系；
5. 将抽象算法转化为具体购买体验；
6. 引导IP给出可执行建议。

## KB-XIXI-008E6146B4D3｜8.1 课程模块

```yaml
title_path:
- 八、第5课：账号运营与直播
- 8.1 课程模块
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5426
- 5435
platforms:
- wechat_private
stages:
- live_streaming
- script_copy
- risk_compliance
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 私域
- 文案
- 投流
- 定位
- 复盘
- 合规
- 发布
is_reusable_template: false
```

- 平台播放与推荐逻辑；
- 发布文案、话题和定位；
- 起号期投流；
- 私域承接；
- 内容合规与违规处理；
- 直播前、中、后；
- 直播数据复盘。

## KB-XIXI-637BECDB5BD0｜8.11.3 直播主题与产品

```yaml
title_path:
- 八、第5课：账号运营与直播
- 8.11 直播前准备
- 8.11.3 直播主题与产品
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5580
- 5591
platforms:
- platform_agnostic
stages:
- live_streaming
- title_hook
- editing_packaging
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 标题
- 封面
is_reusable_template: false
```

需要提前确定：

- 直播封面；
- 直播标题；
- 直播内容；
- 整体话术结构；
- 直播产品。

课程示例产品包括99元课程、39元引流课等，并提前上架店铺。

## KB-XIXI-ECB4A8ABC051｜8.12.3 销售表达四步

```yaml
title_path:
- 八、第5课：账号运营与直播
- 8.12 直播中的结构
- 8.12.3 销售表达四步
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5613
- 5625
platforms:
- platform_agnostic
stages:
- live_streaming
- conversion
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 销售
is_reusable_template: false
```

```text
你有病 → 我有药 → 药有效 → 现在要
```

可转换为更专业的表达：

1. 描述用户问题；
2. 提出解决方案；
3. 提供案例和效果证据；
4. 给出明确行动。

## KB-XIXI-2077DDD10A01｜8.13 直播间拆解

```yaml
title_path:
- 八、第5课：账号运营与直播
- 8.13 直播间拆解
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5626
- 5638
platforms:
- platform_agnostic
stages:
- live_streaming
- conversion
- engagement
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- agent
- 成交
- 销售
- 封面
- 互动
- 主播
is_reusable_template: false
```

课程通过多个直播间案例比较：

- 直播主题是否明确；
- 主播是否持续提供知识；
- 如何穿插销售；
- 商品如何上架；
- 题目和互动如何留人；
- 免费更新、限时权益等表达如何影响成交。

Agent在拆解直播间时应分开评估内容能力、成交能力、拉新能力和封面能力。

## KB-XIXI-FB131BDB235E｜8.15 课程中的数据阈值示例

```yaml
title_path:
- 八、第5课：账号运营与直播
- 8.15 课程中的数据阈值示例
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5656
- 5667
platforms:
- platform_agnostic
stages:
- live_streaming
- editing_packaging
- conversion
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 直播
- agent
- 点击率
- 转化
- 封面
is_reusable_template: false
```

以下仅为课程口径：

- 人均看播时长尽量达到1分钟以上；
- 转粉率示例目标为3%；
- 转粉丝团率示例目标为2%；
- 商品曝光—点击转化率15%以上值得关注，30%以上被课程称为爆款；
- 直播封面点击率3%被课程作为及格参考。

Agent应结合平台、赛道、客单价、直播类型和最新数据重新设定基准。

## KB-XIXI-B88E13CC9023｜8.16 不同直播玩法的数据逻辑

```yaml
title_path:
- 八、第5课：账号运营与直播
- 8.16 不同直播玩法的数据逻辑
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5668
- 5675
platforms:
- platform_agnostic
stages:
- live_streaming
- business_strategy
- analytics_review
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 自然流
- 业务目标
- 复盘
is_reusable_template: false
```

课程指出，自然流直播间、付费直播间和平播直播间不能使用同一套数据标准：

- 自然流直播间更依赖广场在线人数；
- 付费或平播直播间即使在线人数不高，也可能获得高GMV；
- 复盘核心取决于玩法、流量来源和业务目标。

## KB-XIXI-D21C6DD00A34｜15.5 直播检查

```yaml
title_path:
- 十五、快速检查清单
- 15.5 直播检查
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 6320
- 6329
platforms:
- platform_agnostic
stages:
- live_streaming
- conversion
content_type: checklist
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 销售
is_reusable_template: false
```

- [ ] 设备齐全；
- [ ] 直播主题和产品明确；
- [ ] 有黄金自我介绍；
- [ ] 干货与销售节奏已设计；
- [ ] 问题、解决方案、证据、行动完整；
- [ ] 直播后记录核心数据；
- [ ] 根据直播玩法选择基准。

## KB-XIXI-858C4EB9CD25｜目标

```yaml
title_path:
- 深度模块：直播运营深拆
- 直播运营深拆-01｜直播定位与目标设计
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 10645
- 10647
platforms:
- platform_agnostic
stages:
- live_streaming
- conversion
- account_positioning
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 成交
- 定位
- 咨询
is_reusable_template: false
```

明确每场直播是拉新、教育、咨询、成交还是交付，避免目标混杂。

## KB-XIXI-3FA017DE75D7｜目标

```yaml
title_path:
- 深度模块：直播运营深拆
- 直播运营深拆-02｜直播脚本与节奏单元
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 10721
- 10723
platforms:
- platform_agnostic
stages:
- live_streaming
- title_hook
- script_copy
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 转化
- 脚本
- 开场
- 互动
is_reusable_template: false
```

把长直播拆成可循环的开场、价值、互动、证明、转化单元。

## KB-XIXI-01BA5C24EF5F｜目标

```yaml
title_path:
- 深度模块：直播运营深拆
- 直播运营深拆-03｜直播间场景与设备
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 10797
- 10799
platforms:
- platform_agnostic
stages:
- live_streaming
- interview_shooting
- account_positioning
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 灯光
- 定位
is_reusable_template: false
```

保障画面、收音、灯光、网络和背景符合内容定位。

## KB-XIXI-7942A7C2CFFB｜目标

```yaml
title_path:
- 深度模块：直播运营深拆
- 直播运营深拆-06｜直播转化与CTA
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 11025
- 11027
platforms:
- wechat_private
stages:
- live_streaming
- private_domain_crm
- conversion
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 转化
- 私域
is_reusable_template: false
```

在价值交付后自然引导私域、预约、购买或下一步行动。

## KB-XIXI-F6FEF03C0976｜目标

```yaml
title_path:
- 深度模块：直播运营深拆
- 直播运营深拆-07｜直播复盘与切片
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 11101
- 11103
platforms:
- platform_agnostic
stages:
- live_streaming
- knowledge_governance
- conversion
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 销售
- 复盘
- 切片
is_reusable_template: false
```

把直播数据和内容素材反哺短视频、FAQ和销售。

## KB-XIXI-89C3CB2CD33A｜目标

```yaml
title_path:
- 深度模块：直播运营深拆
- 直播运营深拆-08｜直播异常与危机处理
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 11177
- 11179
platforms:
- platform_agnostic
stages:
- live_streaming
- risk_compliance
- engagement
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 评论
- 危机
is_reusable_template: false
```

处理断网、违规提示、负面评论、嘉宾失控等突发情况。

## KB-XIXI-C7D33F104D84｜第31天｜转化与直播验证

```yaml
title_path:
- 90天垂直账号实施路线图
- 第31天｜转化与直播验证
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 14387
- 14394
platforms:
- platform_agnostic
stages:
- live_streaming
- interview_shooting
- conversion
content_type: risk_control
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 复盘
- 业务目标
- 采访
- 转化
- 线索
- 私信
- 禁止
- 热点
- 拍摄
- 定位
- 发布
is_reusable_template: false
```

- **当天目标**：围绕建立私信与直播承接、分析线索质量、补信任内容、优化产品表达完成一个可验收动作，不以“开会、讨论、继续优化”作为交付。
- **必做动作**：检查前一日数据与问题；选择一个最高优先级变量；完成内容、采访、拍摄、发布、承接或复盘中的一个闭环；把证据链接与结论写入项目日志。
- **当天产出**：至少包含一项可交付文件、一条可验证内容或一份数据结论。
- **判断标准**：动作是否直接减少一个关键未知；是否能在下一轮复用；是否与业务目标一致。
- **禁止事项**：临时更换定位；无证据复制热点；因单条数据波动否定整个模型；不记录素材和版本。
- **复盘问题**：今天新增了什么事实？哪个假设被支持或否定？明天只改哪个变量？

## KB-XIXI-79369363528F｜W1-02 抖音电商学习中心

```yaml
title_path:
- 外部官方资料补充与时效性说明
- W1-02 抖音电商学习中心
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 17010
- 17013
platforms:
- douyin
stages:
- live_streaming
- knowledge_governance
- analytics_review
content_type: metric
evidence_labels:
- W1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 抖音
- 知识库
- W1-02
- 定位
- 复盘
is_reusable_template: false
```

抖音电商学习中心定位为官方兴趣电商学习平台，覆盖直播间运营、内容营销、流量获取和店铺运营。知识库据此把短视频、直播、商品、店铺和数据复盘视为一体化经营链路。
