---
title: 即创混合RAG知识卡｜general
schema_version: 1.0.0
build_date: 2026-07-29
chunk_count: 37
---

# general 知识卡

> 每个二级标题对应一个可独立检索的知识块。JSONL与SQLite中的chunk_id与此处一致。

## KB-DIST-4DED8D2FB1ED｜二、CQS（Content Quality Score，内容质量分）

```yaml
title_path:
- 新媒体运营关键点
- 小红书：第五代"星云 5.0"
- 二、CQS（Content Quality Score，内容质量分）
source_id: distribution_rules_unverified
source_file: 推流规则(1).md
source_lines:
- 14
- 17
platforms:
- xhs
stages:
- general
content_type: guidance
evidence_labels:
- M1
status: verification_required
time_sensitive: false
requires_verification: true
risk_level: low
keywords:
- 小红书
- CQS
- CES
- 笔记
is_reusable_template: false
```

- CQS 从四个维度对笔记本体打分：
- CQS 与 CES 的比例大致为 4:6

## KB-FULL-4C0CCE14D9D4｜项目一页纸

```yaml
title_path:
- 22. 核心表单、字段与数据字典
- 项目一页纸
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2556
- 2561
platforms:
- platform_agnostic
stages:
- general
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords: []
is_reusable_template: false
```

字段：`project_id`, `business_goal`, `north_star_metric`, `target_segment`, `product`, `value_proposition`, `primary_platform`, `secondary_platform`, `conversion_path`, `timeline`, `budget`, `owner`, `approver`, `risks`, `stop_condition`。

填写规则：每个字段有定义和数据类型；不得用“其他”“差不多”“看情况”替代关键信息；涉及用户、事实、价格、授权和平台ID时保留原始证据；状态和负责人不能为空；过期字段设置复核日期。

## KB-FULL-8216ACB5326D｜用户洞察卡

```yaml
title_path:
- 22. 核心表单、字段与数据字典
- 用户洞察卡
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2562
- 2567
platforms:
- platform_agnostic
stages:
- general
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords: []
is_reusable_template: false
```

字段：`insight_id`, `segment`, `trigger_event`, `job`, `pain`, `current_solution`, `desired_outcome`, `decision_criteria`, `objection`, `proof_needed`, `quote`, `source`, `confidence`, `date`。

填写规则：每个字段有定义和数据类型；不得用“其他”“差不多”“看情况”替代关键信息；涉及用户、事实、价格、授权和平台ID时保留原始证据；状态和负责人不能为空；过期字段设置复核日期。

## KB-FULL-49A5001B14B2｜素材卡

```yaml
title_path:
- 22. 核心表单、字段与数据字典
- 素材卡
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2586
- 2591
platforms:
- platform_agnostic
stages:
- general
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords: []
is_reusable_template: false
```

字段：`asset_id`, `project`, `type`, `file_path`, `speaker`, `scene`, `semantic_tags`, `start_end`, `quality`, `copyright`, `consent`, `expiry`, `sensitive`, `related_content`。

填写规则：每个字段有定义和数据类型；不得用“其他”“差不多”“看情况”替代关键信息；涉及用户、事实、价格、授权和平台ID时保留原始证据；状态和负责人不能为空；过期字段设置复核日期。

## KB-FULL-60B0E3702B88｜活动卡

```yaml
title_path:
- 22. 核心表单、字段与数据字典
- 活动卡
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2628
- 2633
platforms:
- platform_agnostic
stages:
- general
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords: []
is_reusable_template: false
```

字段：`campaign_id`, `objective`, `audience`, `core_value`, `mechanic`, `path`, `channels`, `offer`, `rules_version`, `budget`, `forecast`, `anti_fraud`, `support`, `metrics`, `status`。

填写规则：每个字段有定义和数据类型；不得用“其他”“差不多”“看情况”替代关键信息；涉及用户、事实、价格、授权和平台ID时保留原始证据；状态和负责人不能为空；过期字段设置复核日期。

## KB-FULL-1A450C782769｜知识条目

```yaml
title_path:
- 22. 核心表单、字段与数据字典
- 知识条目
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2652
- 2657
platforms:
- platform_agnostic
stages:
- general
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords: []
is_reusable_template: false
```

字段：`knowledge_id`, `title`, `chunk_type`, `domain`, `platform`, `stage`, `source_layer`, `source_file`, `source_date`, `effective_date`, `expiry`, `confidence`, `risk`, `content`, `owner`, `reviewer`, `version`, `related_ids`。

填写规则：每个字段有定义和数据类型；不得用“其他”“差不多”“看情况”替代关键信息；涉及用户、事实、价格、授权和平台ID时保留原始证据；状态和负责人不能为空；过期字段设置复核日期。

## KB-FULL-92CE4FCCC88D｜30. 运营项目PMO：把活动表格升级为可控制的项目系统

```yaml
title_path:
- 30. 运营项目PMO：把活动表格升级为可控制的项目系统
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20375
- 20380
platforms:
- platform_agnostic
stages:
- general
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords: []
is_reusable_template: false
```

补充材料中的项目总表、大事件、物料表、排期表、费用预算、人员分工、规则、渠道安排、项目跟踪器、检查清单和活动总结，说明高质量运营不是“想到一条发一条”，而是一个跨角色项目。新的PMO系统统一采用十二个对象：

`project_brief → milestone → task → deliverable → material → channel → budget → risk → approval → metric → incident → retrospective`

## KB-FULL-B4D50F6FF7CA｜第三层：任务

```yaml
title_path:
- 30. 运营项目PMO：把活动表格升级为可控制的项目系统
- 30.2 四层排期
- 第三层：任务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20431
- 20436
platforms:
- platform_agnostic
stages:
- general
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords: []
is_reusable_template: false
```

每个任务必须有：

`task_id, owner, reviewer, start_at, due_at, dependency, input, output, status, risk, evidence_url`

## KB-FULL-79ACF31C0AA2｜31.5 十年个人故事

```yaml
title_path:
- 31. 创始人IP全域操盘系统
- 31.5 十年个人故事
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20615
- 20631
platforms:
- platform_agnostic
stages:
- general
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords: []
is_reusable_template: false
```

个人故事用于建立信任，不用于制造传奇。推荐结构：

1. 当前身份和核心矛盾
2. 最初环境
3. 第一次重要选择
4. 失败或失去
5. 形成方法的关键事件
6. 从个人经验到帮助他人
7. 当前仍未解决的矛盾
8. 用户为什么可以相信你
9. 产品和使命如何连接
10. 下一阶段邀请

每一段必须有具体时间、地点、人物、行动或感受；删除空泛成功学语言。

## KB-FULL-F07614A061DE｜37. 营销活动工厂：从节日模板到可复用活动架构

```yaml
title_path:
- 37. 营销活动工厂：从节日模板到可复用活动架构
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21345
- 21348
platforms:
- platform_agnostic
stages:
- general
content_type: template
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords: []
is_reusable_template: false
```

补充资料提供了大量节日、行业和线下活动案例。其价值不在于复制活动名称，而在于抽取稳定结构。

## KB-FULL-D66DDC3FD7E3｜5. 大暑茶饮

```yaml
title_path:
- 37. 营销活动工厂：从节日模板到可复用活动架构
- 37.4 十五类案例模型
- 5. 大暑茶饮
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21413
- 21417
platforms:
- platform_agnostic
stages:
- general
content_type: template
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords: []
is_reusable_template: false
```

路径：季节场景→新品体验→社交裂变→门店核销→会员沉淀。
重点：奖品成本、门店承载和羊毛党。

## KB-FULL-0D9FB187FF2B｜6. 万圣节零售/游乐

```yaml
title_path:
- 37. 营销活动工厂：从节日模板到可复用活动架构
- 37.4 十五类案例模型
- 6. 万圣节零售/游乐
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21418
- 21422
platforms:
- platform_agnostic
stages:
- general
content_type: template
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords: []
is_reusable_template: false
```

路径：主题内容→装扮/寻宝/打卡→到店→商品/项目→二次传播。
重点：现场安全、未成年人、活动规则和人员配置。

## KB-FULL-17A4F0AD322D｜7. 重阳节

```yaml
title_path:
- 37. 营销活动工厂：从节日模板到可复用活动架构
- 37.4 十五类案例模型
- 7. 重阳节
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21423
- 21427
platforms:
- platform_agnostic
stages:
- general
content_type: template
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords: []
is_reusable_template: false
```

路径：家庭情感→故事征集/服务→线下活动→产品/会员。
重点：老年用户可理解性、健康宣传和个人信息。

## KB-FULL-7165F0C9117C｜11. 门店换新/补贴

```yaml
title_path:
- 37. 营销活动工厂：从节日模板到可复用活动架构
- 37.4 十五类案例模型
- 11. 门店换新/补贴
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21443
- 21447
platforms:
- platform_agnostic
stages:
- general
content_type: template
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords: []
is_reusable_template: false
```

路径：旧客盘点→预约→到店评估→换购→售后。
重点：补贴真实性、价格基线和回收处理。

## KB-FULL-BE4FE85D0B65｜15. 知识付费训练营

```yaml
title_path:
- 37. 营销活动工厂：从节日模板到可复用活动架构
- 37.4 十五类案例模型
- 15. 知识付费训练营
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21463
- 21467
platforms:
- platform_agnostic
stages:
- general
content_type: template
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords: []
is_reusable_template: false
```

路径：公开内容→体验任务→训练营→作业反馈→产品/服务。
重点：学习结果边界、讲师资质、退费和交付。

## KB-FULL-D4D078C02549｜39.3 双轨绩效

```yaml
title_path:
- 39. 团队、绩效与双轨管理
- 39.3 双轨绩效
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21626
- 21632
platforms:
- platform_agnostic
stages:
- general
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords: []
is_reusable_template: false
```

- **个人轨**：个人可控制的质量、效率、专业和学习。
- **团队轨**：共同业务结果、协作、系统和用户体验。

这样避免一条爆款只奖励单一角色，也避免平台波动全部压给执行人员。

## KB-FULL-F9842FA04B76｜39.4 红线

```yaml
title_path:
- 39. 团队、绩效与双轨管理
- 39.4 红线
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21633
- 21645
platforms:
- platform_agnostic
stages:
- general
content_type: guidance
evidence_labels:
- F1
status: blocked_reference
time_sensitive: true
requires_verification: true
risk_level: critical
keywords: []
is_reusable_template: false
```

- 伪造数据
- 虚假订单或反馈
- 擅自使用用户信息
- 未经审批修改价格/承诺
- 侵权和违规
- 隐瞒重大错误
- 账号资产私有化
- 破坏数据和版本记录

---

## KB-FULL-69F03CA430CC｜SRC｜2024年【龙年】电商全类目营销日历.xlsx（2/2）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜2024年【龙年】电商全类目营销日历.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 26893
- 26911
platforms:
- platform_agnostic
stages:
- general
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- SRC
is_reusable_template: false
```

- 日 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 | 29 | 30 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 | 29 | 30 | 31 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 | 29 | 30
- 星期 | 一 | 二 | 三 | 四 | 五 | 六 | 日 | 一 | 二 | 三 | 四 | 五 | 六 | 日 | 一 | 二 | 三 | 四 | 五 | 六 | 日 | 一 | 二 | 三 | 四 | 五 | 六 | 日 | 一 | 二 | 三 | 四 | 五 | 六 | 日 | 一 | 二 | 三 | 四 | 五 | 六 | 日 | 一 | 二 | 三 | 四 | 五 | 六 | 日 | 一 | 二 | 三 | 四 | 五 | 六 | 日 | 一 | 二 | 三 | 四 | 五 | 六 | 日 | 一 | 二 | 三 | 四 | 五 | 六 | 日 | 一 | 二 | 三 | 四 | 五 | 六 | 日 | 一 | 二 | 三 | 四 | 五 | 六 | 日 | 一 | 二 | 三 | 四 | 五 | 六 | 日
- 主题 | 清明节（祭祀祖先、踏青为主题） | 乐活春日漫游/寻春踏青 | 绿色环保主题 | 劳动节（出游主题） | 立夏 | 乐活欢度五一 /520，521 | 儿童节 | 乐活六一 | 父亲节
- 营销 活动 | 城市百味咖啡节（上海杭州） | 献礼母亲节 | 心动表白。
浪漫约会 | 端午节 | 夏日郊游，好友相伴
- 重点商品 | 1、寒食节：售卖糕点、青团等冷食物 2、踏青出游：护肤防晒、一次性餐具、休闲食品等适合出游商品 | 品类营销：乐活龙虾节 | 重点商品：清洁洗护用户、床上用品等 | 出游商品合集 | 女性用品、鲜花、做饭食材、护肤美妆品 | 重点商品：浪漫西餐。
520礼物 | 儿童玩具、娃哈哈、棒棒糖、可以举办一些儿童绘画、游乐等活动 | 重点商品粽子、雄黄酒、 五黄宴 | 男性用品、酒、剃须刀、滋补品等 | 1、食品：苹果、葡萄、木瓜、枇杷这类平和的水果。
多吃苦菜类蔬菜，如苦瓜、香菜等 2、清洁护肤洗浴商品 3、冰淇淋等冷冻商品，水饮料大促

## KB-FULL-E042401C271A｜SRC｜轻医美闪购群营销方案（详细版）.xlsx（2/2）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.13 其他行业案例（8份）
- SRC｜轻医美闪购群营销方案（详细版）.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28754
- 28780
platforms:
- platform_agnostic
stages:
- general
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- SRC
- PS
- M22
is_reusable_template: false
```

- 1 | 10.25 15:00/20:00 | 群公告 | 哈喽 亲们， 这里是德茉轻医美双十一提前购福利群，为了确保你们的权益，请认真阅读规则： 1.闪购时间：2021.10.26 20:00-24:00 2.闪购产品： ①美国科医人AOPT超光子第7代 M22+1次离子维C焕白管理/4D水循环深层保湿管理（2选1） 原价1980元，单人闪购价799元，闺蜜同行（两人各1次AOPT）1380元 ②韩国进口乐提葆瘦脸针1次+1次皮脂膜修复管理/4D水循环深层保湿管理（2选1） 原价2980元，单人闪购价1380元，闺蜜同行（两人各1次）2380元 3.套餐数量：各50套，抢完即止 4.参与方式：扫付款码直接购买（备注姓名电话） 5.群内福利：活动开始前30分钟买单有赢免单抽奖机会，两个项目各一位，共2位 PS:请不要发和本群无关内容/乱加人，否则被抱走哦~ | 哈喽 亲们， 这是德茉轻医美双11提前购群，为了确保权益，请认真阅读规则： 1.闪购时间：2021.10.26 20:00-24:00 2.闪购产品： ①第7代M22光子嫩肤+1次离子维C焕白/4D水循环深层保湿（2选1） 原价…
- 2 | 10.26 11:30 | 群公告 | 哈喽亲们， 这里是德茉轻医美双十一提前购福利群，为了确保你们的权益，请认真阅读规则： 1.闪购时间：2021.10.26 20:00-24:00 2.闪购产品： ①美国科医人AOPT超光子第7代 M22+1次离子维C焕白管理/4D水循环深层保湿管理（2选1） 原价1980元，单人闪购价799元，闺蜜同行（两人各1次AOPT）1380元 ②韩国进口乐提葆瘦脸针1次+1次皮脂膜修复管理/4D水循环深层保湿管理（2选1） 原价2980元，单人闪购价1380元，闺蜜同行（两人各1次）2380元 3.套餐数量：各50套，抢完即止 4.参与方式：扫付款码直接购买（备注姓名电话） 5.群内福利：活动开始前30分钟买单有赢免单抽奖机会，共3位 PS:请不要发和本群无关内容/乱加人，否则被抱走哦~ | 群主 | 准备好产品食用方法，避免用户问
- 7 | 10.26 19:53 | 活动介绍 | 小可爱们， 活动即将在8点开始，开始前我再说下活动规则。
1.闪购时间：今晚 8点-12点 2.闪购产品： ①美国科医人AOPT超光子第7代 M22+1次离子维C焕白管理/4D水循环深层保湿管理（2选1） 原价1980元，单人闪购价799元，闺蜜同行（两人各1次AOPT）1380元 ②韩国进口乐提葆瘦脸针1次+1次皮脂膜修复管理/4D水循环深层保湿管理（2选1） 原价2980元，单人闪购价1380元，闺蜜同行（两人各1次）2380元 3.套餐数量：各50套，抢完即止 4.参与方式：扫付款码直接购买（备注姓名电话） 5.群内福利：活动开始前30分钟买单有赢免单抽奖机会，共3位 | 群主
- 22 | 10.26 21:00 | 安抚 | 虽然赢免单活动已结束，但是M22光子、韩国瘦脸针套餐优惠活动还没结束 其他宝宝依然可以在今晚12点前购买哦 买了要把订单号发群，因为是双十一专属活动，我们需要备注另外登记哦~ | 群主

- 27 | 10.27 09:30 | 解散群 | 亲们， 本群已完成使命，将在半小时后解散。
以下事宜请知悉： 1.以后每月16-18日有专属会员日活动，请留意信息 2.昨晚下单的将安排在11月内到诊所操作 3.有疑问可私聊我们 | 群主 | 10点后解散群

## KB-XIXI-F7CD8CC1CBDC｜4.2 人—事—观点顺序 [C1]

```yaml
title_path:
- 4. 阶段2：IP资产盘点
- 4.2 人—事—观点顺序 [C1]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 223
- 234
platforms:
- platform_agnostic
stages:
- general
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- C1
is_reusable_template: false
```

第2课强调：

```text
先了解这个人
→ 再了解他经历过哪些事
→ 最后讨论他对这些事的观点
```

原因在于：观点如果脱离人物和事件，容易空洞；先建立安全感，IP更容易表达真实细节。

## KB-XIXI-BE46AE9574FB｜15. 阶段13：流量推广系统

```yaml
title_path:
- 15. 阶段13：流量推广系统
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1040
- 1043
platforms:
- platform_agnostic
stages:
- general
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords: []
is_reusable_template: false
```

**来源：第1、5、7课。此章重点补足上一版缺失的流量路径。**

## KB-XIXI-FEFFA0E6BDD7｜20.1 为什么做 [C1]

```yaml
title_path:
- 20. 阶段16：编导个人IP
- 20.1 为什么做 [C1]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1524
- 1531
platforms:
- platform_agnostic
stages:
- general
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- C1
is_reusable_template: false
```

- 独立接单；
- 建立公开店面；
- 形成自己的强案例；
- 吸引更优质客户；
- 发展培训、课程、圈子和自营业务。

## KB-XIXI-35A5F8896F63｜20.2 什么时候开始 [C1]

```yaml
title_path:
- 20. 阶段16：编导个人IP
- 20.2 什么时候开始 [C1]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1532
- 1537
platforms:
- platform_agnostic
stages:
- general
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- C1
is_reusable_template: false
```

- 初期：从编导日记、学习过程和工作记录开始；
- 做出结果后：公开展示方法和案例；
- 成立公司/工作室后：把个人IP作为主要获客渠道。

## KB-XIXI-908B8178E700｜搜索内容来源

```yaml
title_path:
- 33. 专题强化三：流量推广的五引擎系统
- 33.2 引擎二：搜索与长尾流量
- 搜索内容来源
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2918
- 2928
platforms:
- platform_agnostic
stages:
- general
content_type: sop
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords: []
is_reusable_template: false
```

- 用户直接问题；
- 行业术语；
- 产品比较；
- 解决步骤；
- 错误与避坑；
- 人群＋场景；
- 地域＋服务；
- 品牌、岗位或工具相关问题。

## KB-XIXI-03EBCAC62765｜3.5 起号

```yaml
title_path:
- 三、核心术语表
- 3.5 起号
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4181
- 4184
platforms:
- platform_agnostic
stages:
- general
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords: []
is_reusable_template: false
```

账号从零开始建立标签、测试内容、积累目标用户和寻找稳定内容模型的阶段。

## KB-XIXI-CF7F4DED87C4｜阶段三：独立负责单个IP

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.6 职业发展地图
- 4.6.2 五阶段晋升参考
- 阶段三：独立负责单个IP
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4426
- 4433
platforms:
- platform_agnostic
stages:
- general
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords: []
is_reusable_template: false
```

- 服务过一至两个IP；
- 具备行业经验，或有较强资源与团队支持；
- 课程薪资示例：1万元以上；
- 能够独立负责一个IP；
- 同时承担顶层设计和具体落地。

## KB-XIXI-A341B13B4987｜4.8 抖音、视频号与小红书的做号区别

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.8 抖音、视频号与小红书的做号区别
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4497
- 4500
platforms:
- xhs
- douyin
- wechat_channels
stages:
- general
content_type: principle
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 小红书
- 抖音
- 视频号
is_reusable_template: false
```

课件从心态、实操和效果三个维度进行比较，并明确提示：“懂抖音”不等于能够直接做好小红书。

## KB-XIXI-FDD217ECA646｜4.8.1 心态区别

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.8 抖音、视频号与小红书的做号区别
- 4.8.1 心态区别
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4501
- 4514
platforms:
- xhs
- douyin
- wechat_channels
stages:
- general
content_type: principle
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 小红书
- 视频号
- 抖音
is_reusable_template: false
```

课件用两种典型心态作对比：

**抖音／视频号心态：**

> 我要做爆款、做流量、积累粉丝。

**小红书心态：**

> 这个内容真的有用，所以要分享；什么是干货就分享什么；什么能帮助用户赚钱或解决问题就分享什么。

课程强调，小红书内容更适合从“真实分享价值”出发，而不是只把用户视为流量数字。

## KB-XIXI-51017FB9A219｜目标

```yaml
title_path:
- 深度模块：内容策划深拆
- 内容策划深拆-01｜年度主题与季度战役规划
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 7445
- 7447
platforms:
- platform_agnostic
stages:
- general
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords: []
is_reusable_template: false
```

把长期品牌建设与阶段性增长目标结合，形成年度到周的内容节奏。

## KB-XIXI-EF1A69E3238C｜内容策划深拆-06｜搜索型内容生产

```yaml
title_path:
- 深度模块：内容策划深拆
- 内容策划深拆-06｜搜索型内容生产
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 7821
- 7824
platforms:
- platform_agnostic
stages:
- general
content_type: guidance
evidence_labels:
- C2
- E1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- E1
- C2
is_reusable_template: false
```

**知识来源与属性：** 第1、3、5课；[C2+E1+外部补充]

## KB-XIXI-920FAF0D296C｜目标

```yaml
title_path:
- 深度模块：内容策划深拆
- 内容策划深拆-06｜搜索型内容生产
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 7825
- 7827
platforms:
- platform_agnostic
stages:
- general
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords: []
is_reusable_template: false
```

围绕明确搜索意图制作可长期获取流量的内容。

## KB-XIXI-ED961F3FC000｜内容策划深拆-07｜观点型内容生产

```yaml
title_path:
- 深度模块：内容策划深拆
- 内容策划深拆-07｜观点型内容生产
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 7897
- 7900
platforms:
- platform_agnostic
stages:
- general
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
- E1
- C2
- C1
is_reusable_template: false
```

**知识来源与属性：** 第1、2、3课；[C1+C2+E1]

## KB-XIXI-ECA5A311D7DD｜目标

```yaml
title_path:
- 深度模块：内容策划深拆
- 内容策划深拆-07｜观点型内容生产
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 7901
- 7903
platforms:
- platform_agnostic
stages:
- general
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords: []
is_reusable_template: false
```

建立IP判断力和行业立场，同时提供证据与边界。

## KB-XIXI-B7B81BF56D9A｜内容策划深拆-08｜案例型内容生产

```yaml
title_path:
- 深度模块：内容策划深拆
- 内容策划深拆-08｜案例型内容生产
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 7973
- 7976
platforms:
- platform_agnostic
stages:
- general
content_type: case
evidence_labels:
- C1
- C2
- E1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- E1
- C2
- C1
is_reusable_template: false
```

**知识来源与属性：** 第2、3、6课；[C1+C2+E1]

## KB-XIXI-5001AF6A944D｜内容策划深拆-09｜故事型内容生产

```yaml
title_path:
- 深度模块：内容策划深拆
- 内容策划深拆-09｜故事型内容生产
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 8049
- 8052
platforms:
- platform_agnostic
stages:
- general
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
- E1
- C2
- C1
is_reusable_template: false
```

**知识来源与属性：** 第2、4课；[C1+C2+E1]

## KB-XIXI-F5DD02D21FC9｜目标

```yaml
title_path:
- 深度模块：内容策划深拆
- 内容策划深拆-12｜系列内容与追更机制
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 8281
- 8283
platforms:
- platform_agnostic
stages:
- general
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords: []
is_reusable_template: false
```

通过连续主题、悬念和阶段成果提高复访和关注。

## KB-XIXI-DA25BC6D5974｜外部官方资料补充与时效性说明

```yaml
title_path:
- 外部官方资料补充与时效性说明
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 17002
- 17005
platforms:
- platform_agnostic
stages:
- general
content_type: guidance
evidence_labels:
- W1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- W1
is_reusable_template: false
```

本节用于补足课程录制后可能变化的平台工具与经营体系。外部资料与课程原生知识严格分层，统一标记为`[W1｜外部官方资料]`。执行时应以当日平台后台和官方规则为准。
