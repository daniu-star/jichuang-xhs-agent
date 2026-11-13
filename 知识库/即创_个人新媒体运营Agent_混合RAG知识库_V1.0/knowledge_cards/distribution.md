---
title: 即创混合RAG知识卡｜distribution
schema_version: 1.0.0
build_date: 2026-07-29
chunk_count: 63
---

# distribution 知识卡

> 每个二级标题对应一个可独立检索的知识块。JSONL与SQLite中的chunk_id与此处一致。

## KB-DIST-89E54EBF4CD7｜新媒体运营关键点

```yaml
title_path:
- 新媒体运营关键点
source_id: distribution_rules_unverified
source_file: 推流规则(1).md
source_lines:
- 1
- 6
platforms:
- xhs
- douyin
- wechat_mp
- wechat_channels
stages:
- publishing_distribution
- account_positioning
- engagement
content_type: platform_rule
evidence_labels:
- M1
status: verification_required
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 推荐机制
- 定位
- 微信视频号
- 微信公众号
- 账号标签
- 账号定位
- 用户画像
- 品牌调性
- 互动
- 视频号
- 流量池
- 小红书
- 完播率
- 公众号
- 评论
- 抖音
is_reusable_template: false
```

尽管小红书、微信公众号、微信视频号和抖音在内容形态、推荐机制和算法模型上存在差异，但其运营逻辑具有较强的一致性。综合各平台算法特点，新媒体运营主要围绕以下四个关键点展开：
- 精准匹配平台标签与目标用户。 平台会根据账号定位、内容特征及用户画像建立标签体系，并据此完成内容分发。因此，在内容策划阶段需要深入研究目标用户和平台标签体系，使内容能够与目标受众精准匹配，提高初始推荐效率和流量获取能力。
- 持续输出高质量且调性稳定的内容。 内容质量是各平台推荐算法的重要评价依据，包括原创性、专业性、信息价值、内容完整度以及用户消费体验等。同时，账号需要长期保持稳定的内容定位和风格，持续强化账号标签，提升平台对账号专业性的识别与信任。
- 坚持统一品牌调性，并进行平台化适配。 同一账号在不同平台应保持统一的品牌定位和核心内容方向，以增强用户认知和品牌一致性；同时，应结合各平台内容生态、用户偏好和推荐机制，对内容形式、表达方式和运营策略进行针对性调整，实现内容的最佳传播效果。
- 提升用户互动，促进流量持续放大。 点赞、评论、收藏、转发、关注、完读率、完播率等用户行为均是平台衡量内容价值的重要信号。高质量的互动反馈能够提升内容权重，帮助作品突破初始流量池，获得更多推荐曝光，形成持续增长的流量循环。

## KB-DIST-F86A5D8E6877｜小红书：第五代"星云 5.0"

```yaml
title_path:
- 新媒体运营关键点
- 小红书：第五代"星云 5.0"
source_id: distribution_rules_unverified
source_file: 推流规则(1).md
source_lines:
- 7
- 9
platforms:
- xhs
stages:
- publishing_distribution
- engagement
content_type: platform_rule
evidence_labels:
- M1
status: verification_required
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 流量池
- 小红书
- CQS
- CES
- 互动
is_reusable_template: false
```

核心：从早期的"爆款模板驱动"切换为 "价值内容匹配"——平台优先把流量分配给真实、稀缺、有深度的内容，而非堆叠套路化的爆款结构。流量由 CES（互动分）+ CQS（内容质量分）双重审判，走阶梯流量池筛选，再叠加搜推互通放大。
平台流量来源构成：发现页（推荐页，70%-80%）+ 搜索页（~50%，持续增长中）+ 关注页（ 10%-20%）

## KB-DIST-74AD2EB36C4D｜三、阶梯式流量池与分发链路

```yaml
title_path:
- 新媒体运营关键点
- 小红书：第五代"星云 5.0"
- 三、阶梯式流量池与分发链路
source_id: distribution_rules_unverified
source_file: 推流规则(1).md
source_lines:
- 18
- 26
platforms:
- xhs
stages:
- publishing_distribution
- risk_compliance
- engagement
content_type: platform_rule
evidence_labels:
- M1
status: verification_required
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 流量池
- 笔记
- 审核
- 搜索流量
- 内容标签
- 互动
- 点击率
- 小红书
- 合规
- 分发
is_reusable_template: false
```

- 笔记的标准路径：审核收录 → 打标签与预打分 → 阶梯式流量池测试 → CES评分决定生死 → 搜推互通放大效应。
1. 审核收录：机器审核为主，检查内容是否合规。通过审核是进入流量池的前提。
2. 打标签与预打分：AI语义理解模型对笔记进行多模态分析，打上精准的内容标签，并预估其表现。
3. 阶梯式流量池测试：笔记首先进入小范围的初始流量池进行测试，根据CES评分和互动数据决定是否晋级。
4. CES评分决定生死：在每个流量池阶段，算法都会根据实时互动数据计算CES评分。评分持续高于同领域平均水平的笔记，才能获得更多推荐，进入下一个流量池。
5. 搜推互通放大效应：推荐流量与搜索流量相互促进，推荐表现优秀的内容更容易获得搜索排名，而搜索表现良好的内容也可能再次进入推荐流。例如，一篇《国企面试自我介绍模板》因推荐流量获得大量收藏后，其在用户搜索"国企面试"时也更容易出现在靠前位置；反之，高搜索点击率的内容也可能再次进入推荐流。
- 6 个流量阶段：

## KB-DIST-7D687709AB2B｜七、基于算法的运营策略

```yaml
title_path:
- 新媒体运营关键点
- 小红书：第五代"星云 5.0"
- 七、基于算法的运营策略
source_id: distribution_rules_unverified
source_file: 推流规则(1).md
source_lines:
- 48
- 53
platforms:
- xhs
stages:
- publishing_distribution
- engagement
- topic_planning
content_type: platform_rule
evidence_labels:
- M1
status: verification_required
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 搜索流量
- 流量池
- 发布
- 关键词
- 互动
- 账号标签
- 账号定位
- 评论
- 矩阵
- 内容标签
- 评论率
- 小红书
- 关注率
- A-
- 需求
- 笔记
is_reusable_template: false
```

- 坚持垂直运营，强化账号标签。围绕固定领域持续输出内容，保持账号定位稳定，避免频繁跨领域发布。通过持续积累垂直内容，提高平台对账号和内容标签的识别准确性，增强账号质量分，为后续内容获得更高的初始曝光和推荐机会奠定基础。
- 打造高质量内容，提升CQS评分。重点提升内容原创性、信息密度、视觉呈现和合规性，优先输出能够解决用户实际问题的干货教程、案例分析和经验分享，减少低价值、同质化内容，提高内容质量评分，为进入更高层级流量池提供基础。
- 优化发布初期互动，提高CES表现。重点关注笔记发布后的黄金2小时，通过评论互动、收藏引导、关注引导等方式，提高评论率、关注率等高价值互动指标，增强CES综合得分，提升内容进入下一层流量池的概率。
- 优化关键词布局，兼顾推荐与搜索流量。结合E-A-T原则和关键词埋点机制，在标题、正文、图片说明及话题标签中合理布局核心词、长尾词和关联词，提高算法对内容主题的识别能力，增强搜索匹配效率，实现推荐流量与搜索流量的协同增长。
- 建立长期内容矩阵，实现持续获客。围绕用户高频搜索需求持续输出系列化内容，形成具有长期搜索价值的内容矩阵。同时结合搜推互通机制，利用推荐流量带动搜索曝光，再通过搜索流量持续获取长尾用户，实现内容的长期传播和稳定增长。

## KB-DIST-EC6593012F41｜一、算法核心：三维标签 + 流量池赛马

```yaml
title_path:
- 新媒体运营关键点
- 微信公众号： "双引擎驱动"
- 一、算法核心：三维标签 + 流量池赛马
source_id: distribution_rules_unverified
source_file: 推流规则(1).md
source_lines:
- 56
- 63
platforms:
- wechat_mp
stages:
- publishing_distribution
- analytics_review
content_type: platform_rule
evidence_labels:
- M1
status: verification_required
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 流量池
- 公众号
- 微信公众号
- 用户标签
- 指标
- 分发
- 发布
is_reusable_template: false
```

- 三维标签匹配
算法本质是给"人、号、文"三方同时打标，再做匹配：
匹配逻辑：文章标签 ↔ 用户标签实时比对，优先推给标签重合度最高的那批人。
- 流量池赛马（分层分发）
公众号流量分发采用"赛马机制"，文章发布后会根据实时数据表现逐层晋级，不同阶段关注的核心指标存在差异。每一层流量池都会重新评估文章表现，只有核心指标持续达到推荐阈值，文章才会进入下一层级；若表现不足，则停止进一步推荐。

## KB-DIST-0F36A640CA8F｜二、权重指标（量化打分逻辑）

```yaml
title_path:
- 新媒体运营关键点
- 微信公众号： "双引擎驱动"
- 二、权重指标（量化打分逻辑）
source_id: distribution_rules_unverified
source_file: 推流规则(1).md
source_lines:
- 64
- 68
platforms:
- wechat_mp
stages:
- publishing_distribution
- analytics_review
content_type: platform_rule
evidence_labels:
- M1
status: verification_required
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 流量池
- 微信公众号
- 指标
- 点击率
- 冷启动
- 公众号
is_reusable_template: false
```

- 算法对每篇文综合打分，权重分布如下：
优化目标：指算法判定内容质量的推荐阈值。只有指标数据达到对应数值，系统才会判定内容具备传播价值，进而将其从当前流量池（如冷启动池）放行至下一层级（如推荐池）；若低于该标准，内容将止步于现有流量池，无法获得进一步公域曝光。
- 关键预警：如果文章点击率过低，或用户点开后立即关闭，算法会迅速判定其为低质内容，并立即停止推荐。

## KB-DIST-CE3695E25180｜三、影响流量分发的三个关键因素

```yaml
title_path:
- 新媒体运营关键点
- 微信公众号： "双引擎驱动"
- 三、影响流量分发的三个关键因素
source_id: distribution_rules_unverified
source_file: 推流规则(1).md
source_lines:
- 69
- 79
platforms:
- wechat_mp
stages:
- publishing_distribution
- private_domain_crm
- conversion
content_type: platform_rule
evidence_labels:
- M1
status: verification_required
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 微信公众号
- 社群
- 内容标签
- 点击率
- 流量池
- 冷启动
- 公众号
- 转化
- 发布
- 分发
is_reusable_template: false
```

- 内容质量
原创性与稀缺性：平台大力扶持原创，对抄袭、洗稿行为实施严格的降权或封禁惩罚。
信息密度与价值：内容若具备较高的信息密度与价值，能带来“高认知增量”，从而更易获得用户的高完读率及主动分享。
逻辑结构与可读性：清晰的逻辑结构与易于理解的段落划分，以及突出显示的重点内容，都能有效降低阅读难度，提升阅读体验。
- 社交推荐
“朋友在看”：基于社交信任链的推荐，天然具有极高的点击率和转化率，是“冷启动”的关键。
社群裂变：利用微信生态的社交关系网，通过社群快速激活首批流量池，实现指数级传播。
- 账号健康度与垂直度
账号权重：长期、稳定、高频发布优质内容的账号会积累平台信任分，获得更多流量倾斜。
内容垂直度：专注特定领域，能帮助算法更精准地识别内容标签，匹配给兴趣高度一致的潜在用户。

## KB-DIST-3A929DC147D4｜三、 流量分发机制：六级递进与阶段权重

```yaml
title_path:
- 新媒体运营关键点
- 微信视频号：“私域撬动公域”
- 三、 流量分发机制：六级递进与阶段权重
source_id: distribution_rules_unverified
source_file: 推流规则(1).md
source_lines:
- 108
- 113
platforms:
- wechat_channels
- wechat_private
stages:
- publishing_distribution
- analytics_review
- engagement
content_type: platform_rule
evidence_labels:
- M1
status: verification_required
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 视频号
- 流量池
- 指标
- 微信视频号
- 互动
- 留存率
- 收藏率
- 完播率
- 复访率
- 私域
- 分发
is_reusable_template: false
```

- 采用严格的六级流量池递进机制，从初始的200-500曝光，到百万级的爆款池，每一层级都有明确的考核指标，只有持续达标才能进入更大的流量池。
- 视频号的权重机制并非一成不变，而是根据内容所处的生命周期动态调整，不同阶段的核心指标各有侧重。
指标权重排序：收藏率 > 复访率 > 铁粉互动率 > 互动率 > 留存率 > 完播率。这一排序表明，视频号更倾向于推荐具有高留存价值和社交货币属性的“干货型”内容，而非单纯追求瞬时完播的“爽感型”内容。

## KB-DIST-A91F50A0F926｜四、基于算法的运营策略

```yaml
title_path:
- 新媒体运营关键点
- 微信视频号：“私域撬动公域”
- 四、基于算法的运营策略
source_id: distribution_rules_unverified
source_file: 推流规则(1).md
source_lines:
- 114
- 120
platforms:
- wechat_mp
- wechat_channels
- wechat_private
stages:
- publishing_distribution
- private_domain_crm
- engagement
content_type: platform_rule
evidence_labels:
- M1
status: verification_required
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 视频号
- 完播率
- 私域
- 流量池
- 朋友圈
- 微信群
- 前3秒
- 互动
- 微信视频号
- 评论
- 标题
- 数据分析
- 推荐机制
- 封面
- 发布时间
- 发布
is_reusable_template: false
```

- 充分利用私域流量完成冷启动。视频发布后，应充分利用朋友圈、微信群、公众号等微信生态资源获取首批观看、点赞、评论和转发，提升初始完播率和互动率，为内容进入更高等级流量池创造条件，实现私域流量向公域流量的有效转化。
- 打造高质量内容，提升内容质量评分。围绕用户需求持续输出原创、专业且具有价值的内容，优化封面、标题及视频前3秒设计，提高内容吸引力、信息密度和完播率，增强内容质量分，为平台推荐提供基础支撑。
- 强化社交互动，提升社交传播能力。结合视频号社交推荐机制，主动引导用户点赞、评论、收藏和转发至朋友圈、微信群等社交场景，提高社交传播分和社交裂变能力，促进内容突破初始流量池，实现持续放量。
- 持续优化数据表现，提升推荐效率。持续关注前3秒跳出率、完播率、互动率、收藏率及复访率等核心指标，结合后台数据分析定位流失节点，并通过A/B测试持续优化封面、标题、内容结构和发布时间，不断提升算法推荐效率。
- 顺应平台生态变化，持续优化运营策略。关注视频号算法及平台生态变化，合理利用AI辅助内容创作，提高内容生产效率；结合视频号电商、直播等生态能力，探索内容与服务协同运营模式，不断提升账号长期竞争力。

## KB-DIST-1CA036655BB7｜二、 分发流程：四级流量池与长周期赛马

```yaml
title_path:
- 新媒体运营关键点
- 抖音：“深度价值挖掘”
- 二、 分发流程：四级流量池与长周期赛马
source_id: distribution_rules_unverified
source_file: 推流规则(1).md
source_lines:
- 127
- 136
platforms:
- douyin
stages:
- publishing_distribution
- engagement
- risk_compliance
content_type: platform_rule
evidence_labels:
- M1
status: verification_required
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 推流
- 流量池
- 发布
- 冷启动
- 审核
- 分发
- 人工审核
- 互动
- 留存率
- 收藏率
- AI
- 舆情
- 放量
- 抖音
is_reusable_template: false
```

- 流量分发流程：内容发布 → AI审核与智能打标 → 双塔召回（Two-Tower Model）→ 精排模型（Ranking）→ 冷启动流量池 → 赛马机制逐级放量 → 7天长效评估与二次推流。
1. 机器初审：发布后 5 秒内完成消重、违规检测及 AI 生成内容标识核查（未标识内容将被限流）。
2. 冷启动池（300-1000 曝光）：核心考核 5 秒留存率。系统将内容推送给“铁粉”及少量标签匹配用户，数据达标方可进入下一层级。
3. 阶梯晋级机制：
  - 初级池（1k-5k）：考核基础完播与互动。
  - 中级池（5k-30k）：考核收藏率与复看率。
  - 高级池（30k-500k）：考核深度互动与社交分享。
  - 爆款池（500k+）：叠加人工审核与舆情监控。
4. 7 天长尾推流：这是 2026 年的核心变化。推流周期由 24 小时延长至 7-15 天。发布数日后，若内容仍能保持高收藏、高复看，系统将触发二次推流，打破“唯爆发论”。

## KB-DIST-FA6DD37CE9D0｜五、基于算法的运营策略

```yaml
title_path:
- 新媒体运营关键点
- 抖音：“深度价值挖掘”
- 五、基于算法的运营策略
source_id: distribution_rules_unverified
source_file: 推流规则(1).md
source_lines:
- 146
- 152
platforms:
- douyin
stages:
- publishing_distribution
- engagement
- analytics_review
content_type: platform_rule
evidence_labels:
- M1
status: blocked_reference
time_sensitive: true
requires_verification: true
risk_level: critical
keywords:
- 内容标签
- 完播率
- 冷启动
- 账号标签
- 账号定位
- 评论
- 标题
- 数据分析
- 封面
- 发布时间
- 互动
- 流量池
- 收藏率
- 复访率
- a/b
- 需求
is_reusable_template: false
```

- 聚焦垂直领域，强化内容标签与账号标签。围绕固定领域持续输出高质量内容，保持账号定位一致，帮助算法准确识别内容标签和创作者标签，提高用户兴趣匹配精度，增强推荐效率。
- 优化冷启动表现，提高初始推荐能力。重点优化视频封面、标题及前3—5秒内容设计，提升用户停留率、完播率和互动率，顺利通过冷启动阶段，为进入更高等级流量池奠定基础。
- 打造高价值内容，提升长期推荐能力。围绕用户真实需求创作具有实用性、专业性和可收藏价值的内容，引导用户收藏、复访、深度评论等高价值互动，提高内容长期价值，获得持续推荐和二次推流机会。
- 持续开展数据复盘，优化内容策略。重点关注完播率、收藏率、复访率、评论质量等核心指标，结合后台数据分析用户流失环节，通过A/B测试持续优化封面、标题、内容结构及发布时间，不断提升内容表现。
- 坚持原创与合规创作，提升账号权重。严格遵守平台规范，避免搬运、低质及违规内容，持续保持稳定更新和专业创作，提升账号权重和平台信任度，为内容获取持续推荐提供保障。

## KB-FULL-1C8D033AE17F｜1.2 原资料中需要校正的内容

```yaml
title_path:
- 1. 上传文件夹资产地图与知识覆盖
- 1.2 原资料中需要校正的内容
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 98
- 101
platforms:
- platform_agnostic
stages:
- publishing_distribution
- risk_compliance
- engagement
content_type: risk_control
evidence_labels:
- D1
status: blocked_reference
time_sensitive: true
requires_verification: true
risk_level: critical
keywords:
- 发布时间
- 流量池
- 转化
- 实验
- 发布
- 互动
- d1
is_reusable_template: false
```

旧资料中的“固定黄金发布时间”“必须先养号”“前五条决定账号权重”“点赞率达到某个值必然进入下一流量池”等说法，最多只能作为旧时代经验假设。当前运营应读取账号创作者后台、平台官方数据和自身样本，以内容类型、受众活跃时间、流量来源、完播结构、互动质量与转化结果进行实验。旧资料中涉及个人微信外挂、WeTool、群控、搬运伪原创、刷量、水军和虚假下单的部分全部列入D1。

## KB-FULL-3286D0220E03｜3.3 需求变更规则

```yaml
title_path:
- 3. 项目启动与业务诊断SOP
- 3.3 需求变更规则
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 159
- 162
platforms:
- platform_agnostic
stages:
- publishing_distribution
- user_research
- account_positioning
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 需求
- 账号定位
- 发布时间
- 发布
- 拍摄
- 定位
- 合规
is_reusable_template: false
```

需求必须进入变更单，记录提出人、原因、影响范围、额外工时、数据影响、发布时间影响和批准人。影响账号定位、产品承诺、价格、合规或重大预算的变更，必须重新审批。临时口头插单不得直接进入拍摄和发布。

## KB-FULL-C60EAEF4F1A9｜9.1 发布前清单

```yaml
title_path:
- 9. 发布、冷启动与账号运营
- 9.1 发布前清单
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 391
- 401
platforms:
- douyin
- wechat_private
stages:
- publishing_distribution
- risk_compliance
- engagement
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 发布
- 审核
- 发布时间
- 知识库
- 冷启动
- 隐私
- 评论
- 私信
- 直播
- 版权
- 热点
- 标题
- 抖音
- 广告
- 封面
- 字幕
is_reusable_template: false
```

- 内容规范、事实、版权、肖像、隐私、广告和专业资质审核通过；
- 标题、封面、口播、字幕、描述承诺一致；
- 话题、位置、账号@和热点真正相关；
- 商品、门店、直播、私信、表单或企微承接已测试；
- 评论FAQ、客服、库存、退款政策和异常响应准备完成；
- 发布任务记录内容ID、版本、平台、时间、操作者和审批人。

当前抖音官方创作服务平台提供内容、互动和数据管理能力；开放平台支持经审核、授权的第三方应用发布内容并读取官方视频数据。自动发布必须遵守用户授权、应用审核和用户明确感知，不得用模拟点击或未经感知代发。视频技术要求和接口限制随官方文档更新，知识库不把旧表中的固定25MB、固定发布时间当现行标准。

## KB-FULL-07FA19BE32BD｜9.3 发布时间

```yaml
title_path:
- 9. 发布、冷启动与账号运营
- 9.3 发布时间
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 414
- 417
platforms:
- platform_agnostic
stages:
- publishing_distribution
- topic_planning
- live_streaming
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 发布
- 发布时间
- 冷启动
- 转化
- 直播
- 热点
- 分发
is_reusable_template: false
```

旧资料给出的固定晚上时段仅可作为历史参考。现行方法：读取账号受众活跃时间；按内容场景和业务节点分组；至少连续测试4周；控制其他变量；比较首小时质量、24/72小时分发、搜索长尾和转化。热点内容以时效优先，直播引流按开播节奏安排，搜索内容不应只看发布首小时。

## KB-FULL-99A590BFDDF9｜发布任务

```yaml
title_path:
- 22. 核心表单、字段与数据字典
- 发布任务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2592
- 2597
platforms:
- platform_agnostic
stages:
- publishing_distribution
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 发布
is_reusable_template: false
```

字段：`publish_id`, `content_id`, `variant_id`, `account`, `platform`, `schedule`, `title`, `description`, `hashtags`, `location`, `anchor`, `approver`, `status`, `platform_id`, `error`。

填写规则：每个字段有定义和数据类型；不得用“其他”“差不多”“看情况”替代关键信息；涉及用户、事实、价格、授权和平台ID时保留原始证据；状态和负责人不能为空；过期字段设置复核日期。

## KB-FULL-93FDB48D11CF｜24.3 AI标识

```yaml
title_path:
- 24. 当前官方平台与法规补充（2026-07核验）
- 24.3 AI标识
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2688
- 2691
platforms:
- platform_agnostic
stages:
- publishing_distribution
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: true
requires_verification: true
risk_level: critical
keywords:
- 发布
is_reusable_template: false
```

《人工智能生成合成内容标识办法》自2025年9月1日起施行，涵盖文本、图片、音频、视频、虚拟场景，区分显式与隐式标识。运营团队需在内容生产、文件元数据、发布、素材复用和存档环节管理标识，不得恶意删除或伪造。

## KB-FULL-0D04E06E5A45｜18. WF-013｜多平台排期与发布

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 18. WF-013｜多平台排期与发布
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4324
- 4331
platforms:
- platform_agnostic
stages:
- publishing_distribution
- automation_workflow
- business_strategy
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 发布
- agent
- 发布时间
- 业务目标
- 自动化
- 工作流
- WF-013
is_reusable_template: false
```

**业务目标：**在官方授权和平台规则范围内，把批准内容发送到对应账号并回写状态。

**触发器：**到达计划时间；人工点击发布。

**输入对象：**已批准平台版本；账号授权；发布时间；媒体文件；平台参数。

## KB-FULL-E0E2EEF119C7｜19. WF-014｜发布状态与账号健康监控

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 19. WF-014｜发布状态与账号健康监控
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4390
- 4397
platforms:
- platform_agnostic
stages:
- publishing_distribution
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
- 发布
- webhook
- agent
- 业务目标
- 自动化
- 工作流
- WF-014
- 风险
- 审核
is_reusable_template: false
```

**业务目标：**发现发布失败、审核异常、授权到期、数据断流和账号风险。

**触发器：**发布后；每15分钟/每小时；Webhook。

**输入对象：**发布任务；平台状态；账号授权；历史基线。

## KB-FULL-41D35F6802DD｜36.1 自动化等级

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 36.1 自动化等级
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5521
- 5529
platforms:
- platform_agnostic
stages:
- publishing_distribution
- automation_workflow
- analytics_review
content_type: metric
evidence_labels:
- P1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 发布
- 自动化
- api
- agent
- 工作流
- P3
- P2
- P1
- P0
- 正文
- 标题
- 指标
- 归因
- 审核
- 互动
is_reusable_template: false
```

- **P0 手工发布**：系统只生成标题、正文、素材、话题、时间和检查单。
- **P1 草稿/通知式发布**：系统上传草稿，创作者在平台内检查并发布。
- **P2 官方API发布**：获得授权后由API创建内容，系统监控状态。
- **P3 自动发布+数据闭环**：发布、状态、互动、指标、归因全链路接通。

国内平台的能力通常与主体、应用类型、审核和业务场景强相关，默认按P0或P1设计，确认官方能力后再升级。

## KB-FULL-CBAE866CF2F9｜36.3 小红书

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 36.3 小红书
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5582
- 5595
platforms:
- xhs
stages:
- publishing_distribution
- automation_workflow
- script_copy
content_type: risk_control
evidence_labels:
- P1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 发布
- 自动化
- 小红书
- agent
- 图文
- 工作流
- 关键词
- P0-P1
- 选题
- 评论
- 编排
- 私信
- 禁止
- 正文
- 标题
- 封面
is_reusable_template: false
```

**适合场景：**图文、短视频、搜索与生活化种草。

**推荐自动化等级：**P0-P1。

**官方能力与接入策略：**公开开放平台更偏电商、服务和小程序能力；内容发布能力应按当前官方权限核验。默认生成发布包，由运营在创作平台发布。

**发布输入：**标题、正文、图片顺序、封面、标签、地点、声明。

**技术实施：**强调原生图片顺序、关键词和真实体验；禁止未经授权的爬取和自动私信；发布后通过合规数据导出或授权工具回写。

**运营实施：**小红书自动化重点放在选题、搜索词、图文结构、素材编排、评论问题回写和手工发布清单，而非强行直发。

## KB-FULL-546694F15BE5｜36.5 YouTube

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 36.5 YouTube
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5634
- 5647
platforms:
- youtube
stages:
- publishing_distribution
- automation_workflow
- editing_packaging
content_type: schema
evidence_labels:
- W1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- youtube
- 自动化
- 字幕
- 发布
- agent
- 标题
- 发布时间
- 工作流
- api
- W1
- P2-P3
- 隐私
- 指标
- 分发
is_reusable_template: false
```

**适合场景：**长视频、Shorts、搜索与国际分发。

**推荐自动化等级：**P2-P3。

**官方能力与接入策略：**YouTube Data API支持视频上传、元数据、缩略图、字幕、播放列表和统计查询。[W1]

**发布输入：**视频、标题、描述、标签、隐私、发布时间、缩略图、字幕。

**技术实施：**使用OAuth；大文件采用可恢复上传；先以private上传可设置定时；单独上传缩略图和字幕；记录合成媒体披露字段。

**运营实施：**可建立完整自动发布链，但标题、缩略图和公开时间仍建议人审。Shorts指标定义变化需版本化保存。

## KB-FULL-6925E145E42F｜47.2 内容发布前

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 47.2 内容发布前
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7244
- 7256
platforms:
- platform_agnostic
stages:
- publishing_distribution
- automation_workflow
- risk_compliance
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 发布
- agent
- 自动化
- 工作流
- 隐私
- 版权
- 正文
- 标题
is_reusable_template: false
```

- [ ] 目标用户和内容目标明确；
- [ ] 核心主张有证据；
- [ ] 个人故事和案例已授权；
- [ ] 标题与正文兑现一致；
- [ ] 平台格式正确；
- [ ] 价格、功能、活动和链接有效；
- [ ] 隐私、版权和敏感内容已审；
- [ ] CTA已批准；
- [ ] 发布账号和时间确认；
- [ ] 出错时有人工发布包。

## KB-FULL-CDB314AFD99E｜29.3 不应直接复制的内容

```yaml
title_path:
- 29. 增补材料资产地图与使用边界
- 29.3 不应直接复制的内容
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20358
- 20374
platforms:
- wechat_private
stages:
- publishing_distribution
- paid_growth
- conversion
content_type: schema
evidence_labels:
- F1
status: blocked_reference
time_sensitive: true
requires_verification: true
risk_level: critical
keywords:
- agent
- 发布时间
- 留存率
- 朋友圈
- 镜头
- 销售
- 竞品
- 检索
- 标题
- 投放
- 成交
- 归因
- 广告
- 合规
- 发布
- 互动
is_reusable_template: false
```

补充材料中有大量“可作为案例，但不可照搬”的内容：

1. **历史固定阈值**：如某一时期的互动率、留存率、加粉率、固定发布时间或投放测试天数。
2. **平台旧功能**：部分工具、后台字段、广告产品和数据口径可能已经变化。
3. **虚假社会证明**：以“群托”、虚拟晒单或人为制造抢购氛围影响用户判断。
4. **过度群发**：未经同意向个人微信、群或短信进行高频触达。
5. **绝对化成交话术**：夸大收益、效果、名额、价格或结果。
6. **一刀切绩效**：将平台波动、销售结果或客户投诉全部归因于单一执行者。
7. **只看表面活跃**：把群发言率、点赞量或朋友圈数量当作业务价值。
8. **复制竞品内容**：对标用于拆解机制，不用于搬运标题、素材、镜头或他人表达。

Agent检索到这些内容时，应输出“可借鉴机制＋不可复制部分＋合规替代方案”，而不是原样生成。

---

## KB-FULL-EA53893FCA04｜第一层：业务阶段

```yaml
title_path:
- 30. 运营项目PMO：把活动表格升级为可控制的项目系统
- 30.2 四层排期
- 第一层：业务阶段
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20404
- 20414
platforms:
- platform_agnostic
stages:
- publishing_distribution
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
- 转化
- 复盘
- 发布
is_reusable_template: false
```

- 研究与立项
- 方案与验证
- 生产与配置
- 预热与蓄水
- 正式发布/开播/活动
- 转化与交付
- 追单、售后和复购
- 复盘与资产化

## KB-FULL-0DAAB63426B2｜第四层：日历执行

```yaml
title_path:
- 30. 运营项目PMO：把活动表格升级为可控制的项目系统
- 30.2 四层排期
- 第四层：日历执行
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20437
- 20440
platforms:
- platform_agnostic
stages:
- publishing_distribution
- private_domain_crm
- live_streaming
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 社群
- 直播
- 发布
is_reusable_template: false
```

把任务落到具体日期和时段，但不把日期表误当成战略。执行日历记录发布、直播、社群动作、触达、会议、素材截止和数据快照。

## KB-FULL-F84B8F98B9F0｜物料冻结规则

```yaml
title_path:
- 30. 运营项目PMO：把活动表格升级为可控制的项目系统
- 30.4 物料控制
- 物料冻结规则
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20476
- 20483
platforms:
- platform_agnostic
stages:
- publishing_distribution
- paid_growth
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 投放
- 发布
is_reusable_template: false
```

1. 产品、价格、库存、活动规则未冻结，不得进入批量设计。
2. 事实证据未绑定，不得输出效果类承诺。
3. 未完成平台适配，不得用一份物料直接覆盖所有平台。
4. 临时修改必须记录变更原因、批准人和影响范围。
5. 已发布物料发现错误时，优先暂停投放和传播，再评估修改、下架或更正。

## KB-FULL-FF6DDDE32A61｜30.6 运营项目验收

```yaml
title_path:
- 30. 运营项目PMO：把活动表格升级为可控制的项目系统
- 30.6 运营项目验收
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20494
- 20510
platforms:
- platform_agnostic
stages:
- publishing_distribution
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 发布
is_reusable_template: false
```

项目不能只以“按时发布”验收。至少评价：

- 范围完成度
- 关键里程碑按时率
- 物料一次通过率
- 数据链路完整率
- 预算偏差
- 业务结果
- 用户体验
- 投诉/退款/违规
- 可复用资产数量
- 新增知识和流程改进

---

## KB-FULL-059FBF5E7594｜T0至T+10：集中上市

```yaml
title_path:
- 32. 小红书0—1、内容生产与新品上市系统
- 32.4 新品上市四周SOP
- T0至T+10：集中上市
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20772
- 20783
platforms:
- xhs
stages:
- publishing_distribution
- live_streaming
- conversion
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 小红书
- 转化
- 直播
- 发布
is_reusable_template: false
```

- 主发布内容
- 场景内容
- 卖点内容
- 测评和比较内容
- 用户反馈
- 研发与生产幕后
- 直播/答疑
- 搜索长尾内容
- 转化和售后内容

## KB-FULL-7666EF469E0D｜40.1 不用固定“黄金时间”

```yaml
title_path:
- 40. 公众号、月报与年度内容经营
- 40.1 不用固定“黄金时间”
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21661
- 21671
platforms:
- wechat_mp
stages:
- publishing_distribution
- conversion
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 发布时间
- 公众号
- 转化
- 发布
is_reusable_template: false
```

发布时间需要根据用户时区、内容类型、账号历史和团队响应能力测试。月报记录：

- 发送时间
- 首小时/3小时/24小时
- 用户在线和阅读来源
- 内容类型
- 是否有外部传播
- 转化和取消关注

## KB-FULL-845F17F8F06B｜SRC｜《个人品牌7P模式分析（个人模板）》.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.1 创始人IP/个人品牌（7份）
- SRC｜《个人品牌7P模式分析（个人模板）》.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 22935
- 22960
platforms:
- xhs
- douyin
- wechat_mp
- wechat_channels
- wechat_private
stages:
- publishing_distribution
- account_positioning
- conversion
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 发布
- 视频号
- 定位
- 流量池
- 小红书
- 咨询
- 矩阵
- 直播
- 企微
- 公众号
- SRC
- SHEET
- 风险
- 转化
- 社群
- 检索
is_reusable_template: false
```

- **分类**：创始人IP/个人品牌
- **结构**：工作表：第一次作业模板；第二次作业模板；马力在知群；圈圈；黄雅莉
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]第一次作业模板
- 《个人品牌7P模式分析（拆解模板）》
- 基本信息 | 对标个人品牌姓名
- 一句话介绍TA
- TA让别人记住3个的标签
- [SHEET]第二次作业模板
- [SHEET]马力在知群
- 定位 （选择方向） | TA的个人主标签（身份标签/故事标签） | 知群CEO、最美应用创始人、北邮大学产品课程讲师
- 平台 （抓住平台红利） | 账号矩阵（TA在哪些平台发布内容） | 微博+知乎+抖音+公众号+视频号
- [SHEET]圈圈
- 定位 （选择方向） | TA的个人主标签（身份标签/故事标签） | 创始人、咨询顾问
- 平台 （抓住平台红利） | 账号矩阵（TA在哪些平台发布内容） | 微信公号、视频号、小红书
- 渠道 （可持续的流量池） | TA的导流方式（如：线上分享➡️免费资料领取、群分享➡️体验训练营） | 视频号直播--引流到企微--企微免费领取资料--转化
- 通过TA个人品牌的拆解，你对自己想要发展的个人品牌有哪些初步的设想 | 我不知道定位要怎么切入，定位后的链路无非就是直播讲课、卖课、书、接咨询
- [SHEET]黄雅莉
- TA的专业技能（用户为什么要为ta付费） | 内容会让人产生向往感，能感受到生活的温度 | 1. 有阅历可以帮助找到方向，鼓励人 2.生活方式好玩 3.推荐好书和好片子 4.未来想写女性创业方向
- 选择她的其中一个平台账号拆解，并配一张账号名称截图（平台、名称、签名、人设记忆点、呈现方式、发布频次、粉丝数量、对标原因） | 小红书，黄雅莉（歌手本名），发布频次，一个月2-3次，粉丝数量，30万 | 我目前发布频次至少一周一次，粉丝大部分是女性。
- 渠道 （可持续的流量池） | TA的导流方式（如：线上分享➡️免费资料领取、群分享➡️体验训练营） | 没有做这些导流 | 接品牌方内容->个人咨询服务->出书->高端社群->自己的产品

## KB-FULL-6AD84FAD39F4｜SRC｜从0到1，小红书涨粉SOP-.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.2 小红书（22份）
- SRC｜从0到1，小红书涨粉SOP-.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23261
- 23284
platforms:
- xhs
stages:
- publishing_distribution
- engagement
- topic_planning
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 笔记
- 小红书
- 发布
- 关键词
- 评论
- 标题
- 选题
- 互动
- 流量池
- 冷启动
- SRC
- SHEET
- 风险
- 痛点
- 正文
- 检索
is_reusable_template: false
```

- **分类**：小红书、项目管理/绩效/排期
- **结构**：工作表：Sheet1
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 时间节点 | 项 目 | 从0到1,小红书涨粉SOP
- 创作前 | 确定方向 | 1.模块专业：自己有知识储备、能做出差异化、能把复杂事情讲简单 2.内容转一：选择一个垂直话题/用户人群，前期只分享专一内容
- 制造人设 | 核心：明确个人特色，提高区分度，达到“一提到这个领域就能想到你”
- 名字：具有清晰关键词+昵称/名字 头像：温柔拟人化/文字标题化/品牌商标化 100字简介：个人标签+账号内容+获得成就/背书 自我介绍：每篇笔记开头进行简单的“打招呼”式自我介绍，突出成就+分享内 容
- 建立选题 库 | 1.分享用户群体弱点/痛点/关注点 2.对标爆款笔记内容 3.梳理短期的分享内容之间的逻辑，确定前后分享顺序
- 创作中 | 模仿爆款 笔记 | 核心：对标+创新(提高区分度)
- 1.对标爆款笔记：题目、内容、内页风格、正文内容及排版 2.添加自己的创新点，可以从5个角度： ①能不能再讲具体/细致一些? ②能不能精确到实操步骤：第一步/第二步/第三步? ③有没有其他补充? ④可不可以结合实际案例/经验进行分析? ⑤从逆向思维的角度，有没有什么误区/需要避免的坑?
- 创作笔记 | 第一步：进行选题+文字内容创作(见上) 第二步：创作标题“疑问句+关键词+数量词>陈述句” 第三步：制作封面“场景化+关键词+文字模块清晰” 第四步：制作图片内页“软件+分点排版+借助符号/标注突出重点” 第五步：书写文案“自我介绍+内容简介+划重点+鼓励语句+话题/艾特官方号 +穿插表情符号” 第六步：检查错别字/图片顺序排版 第七步：发布
- 发布后 | 确认收录 | 1.发布后约5分钟看笔记下方小眼睛数量是否有增长，若大于1则发布成功 2.直接在搜索框搜索自己的文章标题，若能搜到则发布成功 3.如果发布未成功，可在“帮助与客服”中，进行笔记申诉
- 引导评论 | 1.留下问题，引导读者进行评论回答互动 2.询问后续主题，引导读者留下想看的内容(可置顶) 有人评论后需要及时回复进行互动
- 冷启动 | 1.转发给亲友，阅读一定时间后再评论收藏点赞分享 2.微信小程序“小红书App”,搜索笔记并分享，可直接在微信端点赞收藏
- 及时复盘 | 分析数据：阅读量、阅读时长、转粉率等，优化后续笔记
- 注意事项 | 修改笔记 | 如果目前浏览量客观，不要随意修改笔记，会导致笔记进入新的流量池，不 可控
- 更新频率 | 保持更新状态， 一周至少2-3篇，并且要前后呼应，在笔记中呈现逻辑衔接
- 放平心态 | 相信长尾效应，进行持续更新

## KB-FULL-8945D641C34E｜SRC｜小红书NTFOX笔记起号流程.xls（3/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.2 小红书（22份）
- SRC｜小红书NTFOX笔记起号流程.xls
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23337
- 23362
platforms:
- xhs
stages:
- publishing_distribution
- title_hook
- script_copy
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 发布时间
- 笔记
- 发布
- 脚本
- 标题
- 小红书
- 封面
- SRC
- SHEET
is_reusable_template: false
```

B号做完僚机后注销 | 第六天 | 第七天 | 堆量的前提（去同质化）
- 测封面，测标题，测脚本 | 测封面，测标题，测脚本 | 爆款素材堆量，让第一篇笔记爆起来 | 爆款素材堆量，让第一篇笔记爆起来 | 堆量可以第二周翻倍一天30-40篇
- 测发布时间，测号，浅层数据，微付费 | 稳定时间，测号，浅层数据，微付费 | 稳定发布时间+浅层数据+微付费 | 稳定发布时间+浅层数据+微付费 | 第三周可以再翻倍到一天50篇
- 测到爆款素材爆第一篇笔记 | 一篇笔记爆＝对的品+优质的素材（封面/标题/脚本）+堆量测试+对的发布时间+垂直人群的帐号+浅层数据
- [SHEET]Sheet2
- [SHEET]Sheet3

## KB-FULL-AE43FC7DF721｜SRC｜小红书NTFOX笔记起号流程.xls（2/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.2 小红书（22份）
- SRC｜小红书NTFOX笔记起号流程.xls
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23337
- 23362
platforms:
- xhs
stages:
- publishing_distribution
- title_hook
- account_positioning
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 笔记
- 发布
- 小红书
- 标题
- 痛点
- 封面
- 定位
- 发布时间
- 脚本
- 人设
- 选题
- 互动
- SRC
- SHEET
- 需求
- 销售
is_reusable_template: false
```

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 小红书起号流程规划
- 选题定位 | 了解产品的痛点，卖点，需求量，使用场景，销售周期（买回来用+和2-3家供应链细聊）
- 定品 | 确定选题 | 定打法（二选一） | 找对标（同品，相似品） | 定价 | 商品名称 | 商品详情页首图 | 引流SKU
- 性价比 | 低分爆款对标帐号1-2个 | 毛利率底线（40%)+末尾6/8/9 | 前缀·差异化+商品名称+痛点+人群/季节 | 符合小红书的调性，带生活场景或者符合IP定位的首图 | 低价引流SKU也需要有利润
- 素材库 | 封面库（同品，相似品，同痛点，同类目） | 标题库 | 脚本库 | 互动库 | 发布时间 | 发布频率
- 找（先站内再站外） | 低粉爆款/高赞高收藏/对标反复用/笔记榜单/聚光优质内容推荐 | 低粉爆款/高赞高收藏/对标反复用 | 低粉爆款/出单最高/收藏最高/对标反复用 | 同行引发高互动的文案 | 对标帐号稳定发布的时间
- 超 | 看同行找差异化：色差，痛点卖点放大到极致 | 增加表情符号带情绪，让标题也符合小红书调性 | 前5秒停留高+和封面标题强相关 | 蹲蹲/引发争议/陈述痛点问题等 | 测出来稳定时间后固定时间发布，在流速好的时间段可以密集发布
- 起号测号（养号笔记3-5篇，最多10篇发完就开始挂车笔记）；
从活动中心和周任务入口发布笔记，做周任务领取曝光奖励，及时报名活动领取活动奖励，高赞笔记出现实用生日流量翻倍卡 | 注册（避坑流程助教领） | 养号（贯穿始终） | 养号方法 | 第一天 | 前3-5条测号养号笔记内容 | 第二天 | 第三天
- 注册好的新号放置5-7天再发布笔记 | 养号动作和不挂车笔记需要一直持续去做，要做成分享生活种草好物的帐号，不是纯纯发卖货笔记的帐号（性价比帐号除外） | 每天模拟正常用户行为刷15-30分钟 | 放置5-7天后的第一天 | 符合IP人设定位的素材 | 5-8篇笔记 | 7-10篇笔记
- 公司自营上20人后，爆款帐号带在身边，换不同位置发笔记（在家里，或者回家路上发一部分），不要只留在公司发笔记 | 3条测号养号笔记（不确定帐号流量前不挂车），如果着急打就2篇不挂车+1篇挂车，搭配去打 | 符合垂直人群爱看的内容，关心的内容。
例如教程，对比，必坑，解压，娱乐，妙招等内容 | 判断帐号是否天残号，正常帐号就实名+绑定主店铺号。
A号升级蓝V | 测封面，测标题，测脚本
- 老号每发布15-20篇笔记就可以发一个符合人设定位的生活日常不挂车笔记 | 目的：拉高帐号热度/帐号人群垂直/优质创作者标签 | 热度和垂直人群：封面标题话题要和产品有关，可以找相关的热门话题词，社区热搜词，高收藏词，人群词放在标题和话题 | 帐号正常就改符合人设的：名称，头像，背景，简介 | 测发布时间，测号，浅层数据，微付费
- 第四天 | 第五天 | 前5天测出来单篇笔记能出10单以上的素材（最好测出来2-3套爆款素材），服装5单以上的笔记（封面+标题+脚本），测出来爆款后解决实拍，解决同质化开始堆量 | 筛选出来转化率，点赞收藏最好的帐号开始打品，其他A号备用。

## KB-FULL-657C8038F5D0｜SRC｜小红书新号冷启动规划表.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.2 小红书（22份）
- SRC｜小红书新号冷启动规划表.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23466
- 23491
platforms:
- xhs
stages:
- publishing_distribution
- script_copy
- topic_planning
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 发布
- 小红书
- 笔记
- 文案
- 选题
- 标题
- 广告
- 复盘
- 发布时间
- 冷启动
- SRC
- SHEET
- 风险
- 评论
- 正文
- 检索
is_reusable_template: false
```

- **分类**：小红书
- **结构**：工作表：第一步_对标账号拆解表；第二步_账号运营策略表；第三步_内容更新排期表；第四步_阶段性复盘模板
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]第一步_对标账号拆解表
- 对标账号1：
- 主页截图 | 项目分类 | 子项目 | 内容 | 项目分类 | 子项目 | 内容
- 账号 包装 | 昵称 | 内容 特点 | 标题风格和语气
- 头像 | 正文文案套路
- 背景图 | 账号 数据 | 粉丝数
- 内容 规划 | 发布频率 | 近一个月涨粉数
- 选题方向 | 近一个月爆款笔记数
- 发布形式 | 变现 情况 | 变现形式
- 发布时间 | 广告发布情况（若有）
- 内容风格 | 广告收入情况（若有）
- [SHEET]第二步_账号运营策略表
- 素材储备 | 精准粉丝定位 | 提升账号权重
- [SHEET]第三步_内容更新排期表
- 选题方向 | 参考链接1 | 参考链接2 | 说明 | 状态 | 预计发布日期 | 发布日期 | 主题分类 | 内容形式 | 封面文案 | 视频文案 | 拍摄地点 | 摄影部分无法完成
- 待发布 | 2023-05-07 00:00:00 | 2023-05-17 00:00:00 | 故事型 | 视频
- [SHEET]第四步_阶段性复盘模板
- 笔记标题 | 笔记链接 | 发布7天阅读量 | 点赞 | 评论 | 分享 | 互动总数 | 涨粉数 | 分类主题

## KB-FULL-E261A645A584｜SRC｜小红书运营培训流程2025版本(1).xlsx（2/3）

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
- publishing_distribution
- script_copy
- title_hook
content_type: source_index
evidence_labels:
- F1
status: blocked_reference
time_sensitive: true
requires_verification: true
risk_level: critical
keywords:
- 笔记
- 发布
- 小红书
- 发布时间
- 标题
- 文案
- 工作流
- 复盘
- 封面
- SRC
- SKU
- SHEET
- 需求
- 评论
- 脚本
- 痛点
is_reusable_template: false
```

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 小红书运营7天培训流程
- 强筛选的前提是完整的培训体系，组长讲+做给新人看，新人实操+汇总问题，组长优化动作，鼓励大胆实操
- 日期 | 时间 | 培训安排 | 具体内容 | 其他
- 第一天 | 9点-9点30 | 说明入职流程（签署确认书）、企业介绍、参观公司，安排工位 | 组长或者后端伙伴负责，告知附近吃饭交通，公司安全通道，宿舍规范 | 观察新人第一天表现，重点考核新人的工作积极性、执行力、认真程度、网感、工作效率等，17:30分前反馈给经理，(如果试岗期不通过需要淘汰，说出具体原因)
- 10:30-11:30 | 分组，了解工作流程，领取设备 | 组长加新人微信，告知所在位置WiFi密码，下载飞书，告知需要使用的软件完成下载 ①日经营工作流程表+2台设备+运营设备不能链接WIFI ②了解产品（痛点卖点需求场景人群季节对标），对标拆解 ③组长拿产品带一遍找拆抄超封面，标题，脚本流程 ④发布笔记的流程，定发布时间（避开密集地点密集时间发布），笔记编辑存草稿流程，发布入口演示，定时发布说明
- 16:00-17:40 | 写两篇笔记存草稿 | ①给到爆款案例，强调热度时效，1：1抄的概念，演示去水印去重封面剪辑素材流程 ②讲解基础发布要求：图片比例、清晰度、禁用词(最高级、功效词)，零克查词使用，文案排版格式、表情符号、话题标签(讲明添加哪类话题标签)等 ③素材需要自己处理去重混剪或者实拍素材库挑选，不可以直接搬运 ⑤组长定好具体笔记篇数，下班前一定要写好，否则直接淘汰 ⑥把图片、标题、内容、话题标签、审核标准，语言形式同步
- 点评+修改笔记 | ①组长根据爆文标准点评新人的笔记(包含不限于图片、标题、文案内容、话题)给新人详细、清晰的指导意见，并对修改后的笔记再次点评 ②多个新人存在的共性问题以开会的形式进行分析指导 ③沟通讨程中多认可新人，夸赞新人，给其自信心，激发工作热情
- 第二天 | 9：00-10:00 | 小红书编辑推广基础 | ①了解打品全流程，培训评论点赞干预和补单流程 ②拆解抄超爆款文案的思路，小红书调性 ④给新人发小红书运营工作标准 ⑤带新人搭建飞书素材库，筛选优质素材模板，寻找站外素材 ⑥定品细节（定价，定活动，商品名称，SKU，商品详情首图） | 观察新人表现，重点考核新人的工作积极性、执行力、认真程度、网感、工作效率和成长速度等，17:30分前反馈给经理，(如果试岗期不通过需要淘汰，说出具体原因)不合适的新人要在前3天筛选出来，不要拖延
- 第三天 | 9：00-10：00 | 结合前两天学习的内容，完成实拍并编辑发布一条笔记 | 发布完成后组长点评
- 10:00-10:30 | 学习复盘数据，和投手沟通笔记素材情况，补单流程 | 组长带后端+前端数据复盘流程+对接投手补单流程/投流流程
- 10:30-11:30 | 起号养号测号流程，复盘后定计划，发布时间，发布数量 | 告知日经营每日必做并同步飞书
- 14:00-17:40 | 写5篇推广笔记，并完成发布 | 继续提高新人的工作效率，开发找图渠道，提高笔记质量

## KB-FULL-307FA794DCF4｜SRC｜短视频对标表（模板）.xls

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜短视频对标表（模板）.xls
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 24142
- 24157
platforms:
- douyin
stages:
- publishing_distribution
- title_hook
- script_copy
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 抖音
- 发布时间
- SRC
- SHEET
- 风险
- 评论
- 检索
- 标题
- 机位
- 文案
- 发布
- 剪辑
is_reusable_template: false
```

- **分类**：抖音短视频
- **结构**：工作表：Sheet1
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 短视频对标表
- 对标账号ID： | 拉片视频标题：返回运营方案模板集[链接已省略]
- 最大亮点： | 最大可优化点：
- 发布时间： | 点赞： | 评论： | 转发：
- 如何分析：1.结构 2.文案 3.音乐 4.剪辑 5.服化道 6.表演 7.机位
- 镜号 | 画面 | 台词\旁白 | 时长 | 场景 | 景别 | 运镜 | 服化道 | 音乐 | 视频效果
- （秒） | 家里|公司|车里 等等 | 远|全|中|近|特 | 推|拉|摇|移|跟 | 服装|化妆|道具 | 音效 | 加速|减速|特效

## KB-FULL-C966717D3879｜SRC｜短视频标准起号流程.xlsx（1/2）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜短视频标准起号流程.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 24196
- 24221
platforms:
- douyin
stages:
- publishing_distribution
- account_positioning
- user_research
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 发布
- 标题
- 痛点
- 封面
- 定位
- 发布时间
- 人设
- 选题
- 脚本
- 抖音
- 互动
- SRC
- SHEET
- 风险
- 需求
- 销售
is_reusable_template: false
```

- **分类**：抖音短视频
- **结构**：工作表：Sheet1；Sheet2；Sheet3
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 短视频起号流程max
- 选题定位 | 了解产品的痛点，卖点，需求量，使用场景，销售周期（买回来用+和2-3家供应链细聊）
- 定品 | 确定选题 | 定打法（二选一） | 找对标（同品，相似品） | 定价 | 商品名称 | 商品详情页首图 | 引流SKU
- 性价比 | 低分爆款对标帐号1-2个 | 毛利率底线（40%)+末尾6/8/9 | 前缀·差异化+商品名称+痛点+人群/季节 | 符合短视频的调性，带生活场景或者符合IP定位的首图 | 低价引流SKU也需要有利润
- 素材库 | 封面库（同品，相似品，同痛点，同类目） | 标题库 | 脚本库 | 互动库 | 发布时间 | 发布频率
- 找（先站内再站外） | 低粉爆款/高赞高收藏/对标反复用/作品榜单/聚光优质内容推荐 | 低粉爆款/高赞高收藏/对标反复用 | 低粉爆款/出单最高/收藏最高/对标反复用 | 同行引发高互动的文案 | 对标帐号稳定发布的时间
- 超 | 看同行找差异化：色差，痛点卖点放大到极致 | 增加表情符号带情绪，让标题也符合短视频调性 | 前5秒停留高+和封面标题强相关 | 蹲蹲/引发争议/陈述痛点问题等 | 测出来稳定时间后固定时间发布，在流速好的时间段可以密集发布
- 起号测号（养号作品3-5篇，最多10篇发完就开始挂车作品）；
从活动中心和周任务入口发布作品，做周任务领取曝光奖励，及时报名活动领取活动奖励，高赞作品出现实用生日流量翻倍卡 | 注册（避坑流程助教领） | 养号（贯穿始终） | 养号方法 | 第一天 | 前3-5条测号养号作品内容 | 第二天 | 第三天
- 注册好的新号放置5-7天再发布作品 | 养号动作和不挂车作品需要一直持续去做，要做成分享生活种草好物的帐号，不是纯纯发卖货作品的帐号（性价比帐号除外） | 每天模拟正常用户行为刷15-30分钟 | 放置5-7天后的第一天 | 符合IP人设定位的素材 | 5-8篇作品 | 7-10篇作品
- 公司自营上20人后，爆款帐号带在身边，换不同位置发作品（在家里，或者回家路上发一部分），不要只留在公司发作品 | 3条测号养号作品（不确定帐号流量前不挂车），如果着急打就2篇不挂车+1篇挂车，搭配去打 | 符合垂直人群爱看的内容，关心的内容。
例如教程，对比，必坑，解压，娱乐，妙招等内容 | 判断帐号是否天残号，正常帐号就实名+绑定主店铺号。
A号升级蓝V | 测封面，测标题，测脚本
- 老号每发布15-20篇作品就可以发一个符合人设定位的生活日常不挂车作品 | 目的：拉高帐号热度/帐号人群垂直/优质创作者标签 | 热度和垂直人群：封面标题话题要和产品有关，可以找相关的热门话题词，社区热搜词，高收藏词，人群词放在标题和话题 | 帐号正常就改符合人设的：名称，头像，背景，简介 | 测发布时间，测号，浅层数据，微付费

## KB-FULL-FCCAFB34F455｜SRC｜短视频标准起号流程.xlsx（2/2）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜短视频标准起号流程.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 24196
- 24221
platforms:
- douyin
stages:
- publishing_distribution
- title_hook
- script_copy
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 发布时间
- 脚本
- 标题
- 封面
- 发布
- SRC
- SHEET
- 转化
- 抖音
is_reusable_template: false
```

- 第四天 | 第五天 | 前5天测出来单篇作品能出10单以上的素材（最好测出来2-3套爆款素材），服装5单以上的作品（封面+标题+脚本），测出来爆款后解决实拍，解决同质化开始堆量 | 筛选出来转化率，点赞收藏最好的帐号开始打品，其他A号备用。
B号做完僚机后注销 | 第六天 | 第七天 | 堆量的前提（去同质化）
- 测封面，测标题，测脚本 | 测封面，测标题，测脚本 | 爆款素材堆量，让第一篇作品爆起来 | 爆款素材堆量，让第一篇作品爆起来 | 堆量可以第二周翻倍一天30-40篇
- 测发布时间，测号，浅层数据，微付费 | 稳定时间，测号，浅层数据，微付费 | 稳定发布时间+浅层数据+微付费 | 稳定发布时间+浅层数据+微付费 | 第三周可以再翻倍到一天50篇
- 测到爆款素材爆第一篇作品 | 一篇作品爆＝对的品+优质的素材（封面/标题/脚本）+堆量测试+对的发布时间+垂直人群的帐号+浅层数据
- [SHEET]Sheet2
- [SHEET]Sheet3

## KB-FULL-036AA03D3933｜SRC｜短视频规划发布全流程SOP.xlsx（2/3）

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
stages:
- publishing_distribution
- topic_planning
- script_copy
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 发布
- 文案
- 选题
- 热点
- 评论
- 标题
- 需求
- 竞品
- 数据分析
- 封面
- 互动
- 完播率
- SRC
- SHEET
- 配乐
- 拍摄
is_reusable_template: false
```

**关键字段/流程摘录：**
- [SHEET]发布全流程
- 短视频规划发布全流程SOP
- 流程 | 项目 | 动作时间 | 具体人员及说明 | 具体分工内容 | 注意
- 孵化 | 规划期 | 面谈分析+对标规划 | 提前一周 | 运营总监对账号主理人面谈 | 提炼账号主理人个性与方向定位与效果预期：对标分析；
制定具体运营计划
- 第一步 | 发布前 | 人员分工 | 前一周 | 小组人员角色分工 A 内容 B 文 案 C 运 营 | A 内容 ：制作、审核和提供内容源、原素材储备 B 文案 ：根据确定的选题，制作视频封面标题、视频“标题”、视频内字幕，发布时文字、标题内容 C 运营 ：根据竞品和平台热点分析，结合内容提供索材，敲定选题；
跟进发布节奏，回收数据，反馈给内容和文案，持续优化账号；
| 内容要以“引流” 变现反推， 不能无规划，无节奏的单向输出内容
- 第二步 | 发布 | 选题会 | 提前一周(周一) | a、 内容提供目前内容列表 ；
b、 运营列出一周选题List;
C、 文案制作一周文案对应表；
d、 运 营对接 ,制作沟通 | a、内容给到目前现有视频(现有内客及数量)制作成内客列表；
C、运营根据竞品和目前平台热点，给出选题方向；
d、组员确定一周选题 ： e、 运营对照选题，查看内容，已有内容、 f、 文案，提供一周文案对应表；
| 现有内容存是必须大于需求呈；
以防内容日更需求不足!
- 制作及沟通 | 选题会当天到次日 | a、 文案次日提供一周文案；
b、运营了解拍摄剪辑制作周期；
C、准备发布 | a、运营与文案确认次日发布内容；
b、运营和制作团队确定制作周期，留出富余时间；
- 发布 | 定时(12:00\17:00) | a、运营根据数据分析选择定时发布(平台PC端可操作): b、发布成功，转发群内点赞；
C、发布不成功，查看平台问题反馈!记录!调整后重发(看反馈，修改后仍然不成功，舍弃! | 发布作品成功后的日常维护请见sheet2日常维护执行表 | 互相点赞，一定看完点赞!增加完播率!
- 运营动作 | 发布时&成功后 | a、运营发布时踏热点 b.发布成功，转发群内点赞(看完点赞)评论；
C、成功后，评论区置顶“营销或引流互动内容” | 蹭热点： a、@"大号"或相关大V;
b、( 抖 x ) 选择相关热门内容，点击“拍同款”,上传视频，选择音量，原声增大到100,配乐设置为0 — — 发布；
C、选择“关联” 当日话题申请(发布时有“关联热点”选项)或参加当月热门活动 | 建议各组运营专项培训
- 数据监测 | 发布后30分钟~1小时 | 运营对数据监测，记录，反馈给内容组 | a、发布成功后30分钟，监测流量；
b、流量未到200账号问题；
未到500,或增长缓慢，内容问题 C、运营做好记录，并反馈给内容；
- 发布后 | 数据复盘 | 24小时 1周,每周—10:00 | a、24小时，运营对作品关键数据反馈 b、1周，全组人员每周一 10:00后(平台周报生成) | a、运营对关健数据记录(浏览、点赞、评论、转发、增粉(单条和总览) b、内容优化包括(封面、文案、音乐、时长、互动点);

## KB-FULL-1DCCE0336FB9｜SRC｜短视频规划发布全流程SOP.xlsx（1/3）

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
stages:
- publishing_distribution
- risk_compliance
- knowledge_governance
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 抖音
- 发布
- SRC
- 风险
- 检索
is_reusable_template: false
```

- **分类**：抖音短视频、项目管理/绩效/排期
- **结构**：工作表：发布全流程；日常维护执行
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-A253C93A0859｜SRC｜社群营销组长日常工作安排表.xlsx（3/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.6 社群/训练营（24份）
- SRC｜社群营销组长日常工作安排表.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 26370
- 26390
platforms:
- platform_agnostic
stages:
- publishing_distribution
- private_domain_crm
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 发布
- 社群
- SRC
is_reusable_template: false
```

- 1、每天抽查50%组员的倒计时活动发圈 2、安排推广人私发未购买课程并且反馈给家族长 3、发布推广人TOP10排名、见习精英TOP3排名、新人王排名 4、分析数据，分享并采取措施 | 1、每天抽查50%组员的倒计时活动发圈 2、安排推广人私发未购买课程并且反馈给家族长 3、发布推广人TOP10排名、见习精英TOP3排名、新人王排名 4、分析数据，分享并采取措施 | 1、每天抽查50%组员的倒计时活动发圈 2、安排推广人私发未购买课程并且反馈给家族长 3、发布推广人TOP10排名、见习精英TOP3排名、新人王排名 4、分析数据，分享并采取措施 | 1、每天抽查50%组员的倒计时活动发圈 2、安排推广人私发未购买课程并且反馈给家族长 3、发布推广人TOP10排名、见习精英TOP3排名、新人王排名 4、分析数据，分享并采取措施 | 1、每天抽查50%组员的倒计时活动发圈 2、安排推广人私发未购买课程并且反馈给家族长 3、发布推广人TOP10排名、见习精英TOP3排名、新人王排名 4、分析数据，分享并采取措施 | 1、每天抽查50%组员的倒计时活动发圈 2、安排推广人私发未购买课程并且反馈给家…
- 1

## KB-FULL-1518C5ACD5E3｜SRC｜2022营销日历 .xlsx（3/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜2022营销日历 .xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 26867
- 26892
platforms:
- wechat_mp
stages:
- publishing_distribution
- account_positioning
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 公众号
- SRC
- SHEET
- 发布
- 人设
is_reusable_template: false
```

端午节风俗以祈福纳祥、压邪攘灾等形式展开，内容丰富多彩，热闹喜庆。
- 267 | 2022-07-02 | 国际体育记者日 | 世界节日 | 宜 | 敬业 | 1995年在加拿大举行的第58届国际体育记者协会（简称AIPS）代表大会上，并将7月2日定为“国际体育记者日”，号召所有会员国协会在7月2日这天举行各种形式的庆祝活动。
- 293 | 2022-07-20 | 全国特奥日 | 中国特色节日 | 忌 | 冷眼 | 全国特奥日是中国残疾人联合会、教育部、民政部、国家体育总局联合发文设立的节日，时间定为每年的7月20日。
特奥运动是专为智力残疾人设立的体育运动。
- 328 | 2022-08-13 | 国际左撇子日 | 世界节日 | 宜 | 报团取暖 | 1975年的8月13日，美国的一群左撇子建立了左撇子国际的组织，设想把全世界的左撇子联合起来，共同争取左撇子的权益。
1976年，该组织举行庆祝活动，并将8月13日确定为国际左撇子日。
- [SHEET]营销玩法(公众号-文档干货库)
- 3月 | 女神、女王、权益、环境、睡眠、闺蜜 | 女生节、妇女节：可以送点女生抽奖福利，开设“女生节高校横幅”、“女生节送礼”等话题；
妇女节则以“祝福”或“半天假”等为切入点。
惊蛰、春分：当天，以“节气话题+海报”的形式发布在社交媒体。
315消费者日：出消费者维权攻略顺带一波自己品牌的决心；
非品牌、企业，可以适当回顾以往的黑名单；
第一时间盘点被曝光的黑名单。

## KB-FULL-7077FF2B2F91｜SRC｜【营销日历】2023全年出海营销日历.pdf

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜【营销日历】2023全年出海营销日历.pdf
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 27657
- 27682
platforms:
- wechat_mp
- linkedin
stages:
- publishing_distribution
- paid_growth
- risk_compliance
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 发布
- linkedin
- 公众号
- WED
- TUE
- THUSUN
- SRC
- MON
- 风险
- 检索
- 投放
- 广告
- 互动
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历
- **结构**：PDF页数：14；可抽取文本字符：9478
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- 0101新年伊始， 万象更新。 1月宜总结上一年的数据及经验、
- 落地新一年的计划和策略。
- OneSight营销云的 “数据报告” 功能支持导出各阶段
- 数据以供分析， “发布日历” 功能支持定时发布以便提
- 促、 44大促、 55大促……一直到年底的双12大促， 电商品牌
- 的是按照时间发布的正常顺序来展示平台上的内容，
- 快速洞察目标市场用户的喜好、 活跃时间等关键数据，
- 帮助你把握好目标受众在平台上活跃的时间， 以更多
- 05 05 从上一年第二季度开始， LinkedIn逐渐显现出 “破纪录” 的用户活
- 的6大海外社交媒体平台的主页、 数据和互动的管理及监控， 可以
- 的热闹狂欢之外， 各社交媒体平台都会在6月推出庆祝活动，
- OneSigh公众号也每日发布海外社交媒体平台的更新、 政策及活动
- 据Empliﬁ数据， 在2022年第二季度， Instagram上近一
- 半的品牌发布过Reels。 去年9月， Instagram将Reels访
- 营销云快速发布、 查看和分析自己的Reels数据， 用这
- 的促销季， 也是广告和投放最密集的时间。 建议电商品
- MON TUE WED THUSUN
- 了一个个成功的营销活动、 完成了一次次超预期的成绩。

## KB-XIXI-55DD72DB07DA｜12.3 素材分级 [C1/C2]

```yaml
title_path:
- 12. 阶段10：素材管理与划稿
- 12.3 素材分级 [C1/C2]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 858
- 866
platforms:
- platform_agnostic
stages:
- publishing_distribution
- topic_planning
- editing_packaging
content_type: guidance
evidence_labels:
- C1
- C2
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 选题
- 素材管理
- 发布时间
- 发布
- 人设
- C2
- C1
- 风险
- 采访
- 归档
- 开头
- 剪辑
- 划稿
is_reusable_template: false
```

| 等级 | 标准 | 动作 |
|---|---|---|
| A | 选题强、表达强、有人设/价值/营销 | 优先剪辑，匹配最佳发布时间 |
| B | 选题或内容较强，结构可修复 | 重组、补开头或补拍后发布 |
| C | 流量一般，但有人设或信任价值 | 作为账号节奏补充 |
| D | 重复、不完整、无价值或风险高 | 暂停、归档或二次采访 |

## KB-XIXI-8DECE0189C60｜14.1 发布不是上传文件

```yaml
title_path:
- 14. 阶段12：发布运营与冷启动
- 14.1 发布不是上传文件
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 993
- 1007
platforms:
- platform_agnostic
stages:
- publishing_distribution
- engagement
- title_hook
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 发布
- 发布时间
- 冷启动
- 评论
- 标题
- 文案
- 封面
- 定位
- 互动
is_reusable_template: false
```

发布动作包括：

- 选择平台版本；
- 标题；
- 封面；
- 发布文案；
- 话题；
- 定位；
- 发布时间；
- 评论区首轮互动；
- 是否进行小额测试；
- 数据记录。

## KB-XIXI-0338A2B0D607｜14.4 冷启动内容组合 [E1]

```yaml
title_path:
- 14. 阶段12：发布运营与冷启动
- 14.4 冷启动内容组合 [E1]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1028
- 1039
platforms:
- platform_agnostic
stages:
- publishing_distribution
- conversion
content_type: case
evidence_labels:
- E1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 冷启动
- E1
- 咨询
- 发布
is_reusable_template: false
```

前期不宜只发同一功能内容。建议至少测试：

- 3条流量题；
- 3条专业价值题；
- 2条人物故事；
- 1条案例证据；
- 1条轻营销或承接题。

测试目标是识别“什么人会看、什么内容会停留、什么内容会咨询”，不只是追求单条高播放。

## KB-XIXI-7ACBC25F0ADF｜21.8 差异化规则

```yaml
title_path:
- 21. 阶段16：矩阵号搭建系统
- 21.8 差异化规则
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1704
- 1718
platforms:
- platform_agnostic
stages:
- publishing_distribution
- matrix_scaling
- risk_compliance
content_type: risk_control
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 矩阵
- 禁止
- 发布
- 分发
is_reusable_template: false
```

矩阵账号之间至少有一个清晰差异：

- 人群；
- 内容功能；
- 表达视角；
- 形式；
- 平台；
- 产品阶段；
- 人物；
- 更新频次。

禁止所有账号同时发布完全相同内容。平台查重和分发规则会变化，必须实时核验。

## KB-XIXI-02B8880A979C｜31.13 步骤11：发布与测试设计

```yaml
title_path:
- 31. 专题强化一：从零到一的全流程内容策划系统
- 31.13 步骤11：发布与测试设计
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2714
- 2739
platforms:
- platform_agnostic
stages:
- publishing_distribution
- topic_planning
- title_hook
content_type: schema
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 发布
- 选题
- 开头
- 封面
is_reusable_template: false
```

每条内容在发布前必须确定：

```yaml
publishing_test:
  content_id: ""
  hypothesis: ""
  primary_metric: ""
  audience: ""
  platform: ""
  release_window: ""
  title: ""
  cover_or_first_frame: ""
  caption: ""
  hashtags: []
  location: ""
  comment_seed: []
  paid_test: false
  paid_goal: ""
  stop_loss: ""
  review_time: ""
```

测试应尽量一次只改变一个关键变量，以便判断是选题、开头、形式、封面还是人群造成差异。

## KB-XIXI-5B4626180432｜第一阶段不应急于做的事

```yaml
title_path:
- 32. 专题强化二：单账号0—1的30／60／90天执行路线
- 32.2 第8—30天：内容模型测试
- 第一阶段不应急于做的事
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2811
- 2819
platforms:
- platform_agnostic
stages:
- publishing_distribution
- paid_growth
- matrix_scaling
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 矩阵
- 投流
- 定位
- 发布
is_reusable_template: false
```

- 同时开很多平台；
- 大额投流；
- 搭建大量矩阵号；
- 频繁改变定位；
- 看到一条爆款就完全改赛道；
- 为追求播放发布与产品毫无关系的内容。

## KB-XIXI-EA779FAE11C9｜直播前72小时内容编排 [E1]

```yaml
title_path:
- 33. 专题强化三：流量推广的五引擎系统
- 33.4 引擎四：直播与社交扩散
- 直播前72小时内容编排 [E1]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 3005
- 3012
platforms:
- wechat_private
stages:
- publishing_distribution
- live_streaming
- user_research
content_type: case
evidence_labels:
- E1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 发布
- E1
- 评论
- 编排
- 私域
- 矩阵
- 痛点
is_reusable_template: false
```

- 72—48小时：发布主题问题和用户痛点；
- 48—24小时：发布案例、结果或错误示范；
- 24—3小时：发布直播预告和可获得内容；
- 开播前：评论区、私域和矩阵号提醒；
- 开播后：剪出高光、争议、问答和产品片段。

## KB-XIXI-8DEF08494B0F｜34.9 第八步：发布编排与账号协同

```yaml
title_path:
- 34. 专题强化四：矩阵号从规划到放量的完整实施手册
- 34.9 第八步：发布编排与账号协同
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 3340
- 3343
platforms:
- platform_agnostic
stages:
- publishing_distribution
- matrix_scaling
- title_hook
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 矩阵
- 发布
- 编排
- 标题
- 放量
- 封面
is_reusable_template: false
```

矩阵发布应避免同一时刻、同一封面、同一标题、同一视频机械铺开。

## KB-XIXI-917C3CEC8834｜编排原则

```yaml
title_path:
- 34. 专题强化四：矩阵号从规划到放量的完整实施手册
- 34.9 第八步：发布编排与账号协同
- 编排原则
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 3344
- 3353
platforms:
- platform_agnostic
stages:
- publishing_distribution
- paid_growth
- live_streaming
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 编排
- 直播
- 发布
- 矩阵
- 热点
- 放量
- 投放
- 切片
is_reusable_template: false
```

- 主号优先发布核心资产；
- 辅助号从不同角度承接；
- 热点号追速度，知识号追完整；
- 直播切片应围绕下次直播继续导流；
- 案例号在用户决策期提供证据；
- 投放号可快速测试强营销表达；
- 跨平台根据各平台语法重构。

## KB-XIXI-871C6FC910E7｜8.3.3 定位标签

```yaml
title_path:
- 八、第5课：账号运营与直播
- 8.3 发布文案
- 8.3.3 定位标签
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5468
- 5473
platforms:
- platform_agnostic
stages:
- publishing_distribution
- account_positioning
- topic_planning
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 发布
- 直播
- 热点
- 文案
- 定位
- 人设
is_reusable_template: false
```

- 有辨识度或知名度的地点可用于强化人设；
- 发布时可结合热点；
- 标签必须与内容相关，避免堆砌。

## KB-XIXI-7DC4F7689502｜目标

```yaml
title_path:
- 深度模块：账号运营与分发深拆
- 账号运营与分发深拆-01｜发布前质量检查
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 9959
- 9961
platforms:
- platform_agnostic
stages:
- publishing_distribution
- risk_compliance
- conversion
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- 发布
- 分发
- 转化
- 版权
is_reusable_template: false
```

在发布前消除内容、版权、格式、转化和品牌一致性问题。

## KB-XIXI-569E32A0CEDB｜账号运营与分发深拆-02｜首发测试与冷启动观察

```yaml
title_path:
- 深度模块：账号运营与分发深拆
- 账号运营与分发深拆-02｜首发测试与冷启动观察
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 10031
- 10034
platforms:
- platform_agnostic
stages:
- publishing_distribution
content_type: guidance
evidence_labels:
- C1
- C2
- E1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 分发
- 冷启动
- E1
- C2
- C1
is_reusable_template: false
```

**知识来源与属性：** 第1、5课；[C1+C2+E1]

## KB-XIXI-B8B7583B3E6C｜目标

```yaml
title_path:
- 深度模块：账号运营与分发深拆
- 账号运营与分发深拆-02｜首发测试与冷启动观察
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 10035
- 10037
platforms:
- platform_agnostic
stages:
- publishing_distribution
- topic_planning
- editing_packaging
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 分发
- 冷启动
- 选题
- 发布
- 包装
is_reusable_template: false
```

在发布后观察初始反馈并判断问题位于选题、包装还是内容。

## KB-XIXI-A6826C14F920｜目标

```yaml
title_path:
- 深度模块：账号运营与分发深拆
- 账号运营与分发深拆-03｜评论区运营与二次选题
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 10111
- 10113
platforms:
- platform_agnostic
stages:
- publishing_distribution
- engagement
- user_research
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 评论
- 用户研究
- 分发
- 选题
is_reusable_template: false
```

把评论区变成信任场、用户研究场和内容题库。

## KB-XIXI-187D8083CA38｜目标

```yaml
title_path:
- 深度模块：账号运营与分发深拆
- 账号运营与分发深拆-05｜账号周复盘
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 10263
- 10265
platforms:
- platform_agnostic
stages:
- publishing_distribution
- conversion
- analytics_review
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 分发
- 转化
- 复盘
is_reusable_template: false
```

从内容、流量、用户、转化和产能五个层面形成下一周动作。

## KB-XIXI-FA6B95FAC693｜目标

```yaml
title_path:
- 深度模块：账号运营与分发深拆
- 账号运营与分发深拆-06｜异常流量诊断
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 10339
- 10341
platforms:
- platform_agnostic
stages:
- publishing_distribution
- risk_compliance
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 分发
- 审核
is_reusable_template: false
```

区分正常波动、内容衰减、账号问题、平台审核和受众偏移。

## KB-XIXI-8996FEB2FB50｜账号运营与分发深拆-08｜跨平台分发改造

```yaml
title_path:
- 深度模块：账号运营与分发深拆
- 账号运营与分发深拆-08｜跨平台分发改造
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 10487
- 10490
platforms:
- platform_agnostic
stages:
- publishing_distribution
content_type: guidance
evidence_labels:
- C1
- C2
- E1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 分发
- E1
- C2
- C1
is_reusable_template: false
```

**知识来源与属性：** 第1、3、5、7课；[C1+C2+E1]

## KB-XIXI-5499D611F82E｜目标

```yaml
title_path:
- 深度模块：账号运营与分发深拆
- 账号运营与分发深拆-08｜跨平台分发改造
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 10491
- 10493
platforms:
- xhs
- douyin
- wechat_channels
stages:
- publishing_distribution
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 分发
- 视频号
- 小红书
- 抖音
is_reusable_template: false
```

在保持核心观点的同时适配抖音、小红书、视频号等平台。

## KB-XIXI-1CFA875AE3E7｜账号运营与分发深拆-09｜账号健康与内容合规巡检

```yaml
title_path:
- 深度模块：账号运营与分发深拆
- 账号运营与分发深拆-09｜账号健康与内容合规巡检
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 10563
- 10566
platforms:
- platform_agnostic
stages:
- publishing_distribution
- risk_compliance
content_type: guidance
evidence_labels:
- C1
- E1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 分发
- E1
- C1
- 合规
is_reusable_template: false
```

**知识来源与属性：** 第5课；[C1+E1+外部补充]
