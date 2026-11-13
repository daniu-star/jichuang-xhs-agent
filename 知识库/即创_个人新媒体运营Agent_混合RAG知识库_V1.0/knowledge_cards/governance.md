---
title: 即创混合RAG知识卡｜governance
schema_version: 1.0.0
build_date: 2026-07-29
chunk_count: 252
---

# governance 知识卡

> 每个二级标题对应一个可独立检索的知识块。JSONL与SQLite中的chunk_id与此处一致。

## KB-AUTO-73A99CBA3A3A｜C类：保留人类最终决策

```yaml
title_path:
- 1. 来源知识的自动化重构
- 1.2 AI虚拟团队的自动化边界
- C类：保留人类最终决策
source_id: automation_ops
source_file: 自动化新媒体运营_RAG知识库_25万字_完整版(3).md
source_lines:
- 98
- 103
platforms:
- platform_agnostic
stages:
- risk_compliance
- business_strategy
- automation_workflow
content_type: guidance
evidence_labels:
- E1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 自动化
- 账号定位
- 隐私
- 定位
- 商业
- 合同
- 危机
is_reusable_template: false
```

- 账号定位、商业承诺、价格、合同、危机回应、敏感内容。
- 直接影响用户权益的退款、封禁、隐私、法律和财务决定。
- 品牌价值观、重大合作、公开立场、涉及真人声誉的内容。

## KB-DIST-DDBCE1920339｜五、账号质量分

```yaml
title_path:
- 新媒体运营关键点
- 小红书：第五代"星云 5.0"
- 五、账号质量分
source_id: distribution_rules_unverified
source_file: 推流规则(1).md
source_lines:
- 42
- 44
platforms:
- xhs
stages:
- risk_compliance
content_type: guidance
evidence_labels:
- M1
status: verification_required
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 小红书
- 合规
is_reusable_template: false
```

- 账号质量分是平台基于账号长期内容表现、垂直度、活跃度及合规情况形成的综合评价，影响内容初始曝光和推荐机会。

## KB-DIST-EFB2F3DD1643｜四、 关键影响因子

```yaml
title_path:
- 新媒体运营关键点
- 抖音：“深度价值挖掘”
- 四、 关键影响因子
source_id: distribution_rules_unverified
source_file: 推流规则(1).md
source_lines:
- 142
- 145
platforms:
- douyin
stages:
- risk_compliance
- title_hook
content_type: platform_rule
evidence_labels:
- M1
status: verification_required
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 内容标签
- AI
- 风险
- 标题
- 抖音
- 合规
is_reusable_template: false
```

1. 账号权重：历史数据的稳定性、垂直领域的专业度（专家标签）决定了初始流量的加权系数及系统的容错阈值。
2. 内容标签精准度：标题、话题标签与画面内容的语义一致性，决定了算法能否将内容推送给准确的受众。
3. 合规与原创：原创内容是获取流量的前提；AI 生成内容必须进行显著标识，否则面临限流风险。

## KB-FULL-FF39E21BA170｜0. 来源分层、时效性与风险标签

```yaml
title_path:
- 0. 来源分层、时效性与风险标签
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 30
- 41
platforms:
- platform_agnostic
stages:
- risk_compliance
- automation_workflow
- editing_packaging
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
- 风险
- 禁止
- 状态机
- O1
- M1
- H1
- F2
- F1
- E1
- D1
- 实验
- 合规
- 包装
- d1
is_reusable_template: false
```

| 标签 | 定义 | Agent使用规则 |
| --- | --- | --- |
| F1 | 上传文件中的明确字段、步骤或案例 | 可作为来源事实引用，但须同时读取年份与风险标签 |
| F2 | 根据多个上传文件交叉归纳的共性方法 | 可用于生成方案，需说明属于归纳结论 |
| H1 | 历史平台经验或旧版工具玩法 | 仅用于理解方法演变，不得直接视为当前平台规则 |
| O1 | 当前官方平台、开放平台、监管部门资料 | 优先级最高；涉及规则、接口、权限、格式时以此为准 |
| E1 | 为落地而新增的工程化SOP、字段、状态机和决策树 | 可执行，但应结合业务场景配置阈值 |
| D1 | 禁止或高风险做法 | Agent必须拒绝生成执行方案，并给出合规替代路径 |
| M1 | 实验性假设、经验阈值、样本结论 | 必须通过账户自身数据验证，禁止包装为普遍规律 |

## KB-FULL-DE889F12F412｜0.1 D1高风险清单

```yaml
title_path:
- 0. 来源分层、时效性与风险标签
- 0.1 D1高风险清单
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 42
- 58
platforms:
- platform_agnostic
stages:
- risk_compliance
- engagement
- publishing_distribution
content_type: risk_control
evidence_labels:
- D1
status: blocked_reference
time_sensitive: true
requires_verification: true
risk_level: critical
keywords:
- 风险
- 版权
- 自动化
- 评论
- 线索
- 私信
- 社群
- 直播
- 审核
- 回复
- 合规
- 发布
- d1
is_reusable_template: false
```

以下内容虽然在部分旧模板中出现，但不得进入现行执行SOP：

- 购买粉丝、点赞、评论、播放、收藏或虚假线索；
- 使用“水军”制造从众、虚构直播热度、虚拟下单、刷单、伪造晒单和评价；
- 未经授权搬运、去除他人水印后再发布、拼接伪原创；
- 通过群控、外挂、非官方自动化工具批量操作个人微信或平台账号；
- 诱导、胁迫或欺骗用户分享、拉人、授权个人信息；
- 未经同意抓取、购买、交换手机号、微信号、消费记录等个人信息；
- 使用AI生成虚构人物、虚构案例、虚构数据而不标识；
- 对医疗、金融、教育、法律等专业领域作无资质承诺或绝对化效果保证；
- 使用未经确认的版权素材、肖像、字体、音乐、商标和影视片段；
- 自动发送高风险私信、退款承诺、价格承诺、法律判断或情绪冲突回复。

合规替代方式包括：真实主持人和社群志愿者、真实订单与授权案例、平台官方接口、用户明确同意、最小必要数据、人工审批、版权资产台账、AI内容标识、敏感行业专家审核。

## KB-FULL-926B33D2ECEE｜7.3 脚本必须附带的生产信息

```yaml
title_path:
- 7. 短视频脚本系统：从钩子到证据和行动
- 7.3 脚本必须附带的生产信息
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 335
- 338
platforms:
- platform_agnostic
stages:
- risk_compliance
- script_copy
- topic_planning
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- 脚本
- CTA
- 风险
- 镜头
- 钩子
- 选题
- 版权
- 审核
- 字幕
is_reusable_template: false
```

`目标用户、用户阶段、选题ID、目标、核心结论、证据ID、镜头、画面文字、字幕、道具、场景、时长、音乐版权、CTA、平台版本、审核人、风险标签、复用计划`。

## KB-FULL-2A0731637003｜9.5 账号健康

```yaml
title_path:
- 9. 发布、冷启动与账号运营
- 9.5 账号健康
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 422
- 425
platforms:
- platform_agnostic
stages:
- risk_compliance
- publishing_distribution
- engagement
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 发布
- 冷启动
- 版权
- 审核
- 互动
is_reusable_template: false
```

监控发布成功率、审核异常、违规提醒、内容删除、互动异常、登录设备、权限变化、接口错误、粉丝质量和流量来源。发现连续多条异常时先停止批量操作，检查内容、版权、账号安全和承接，不用“再发更多”掩盖问题。

## KB-FULL-4E1CDE16BB8A｜12.3 新用户七日路径

```yaml
title_path:
- 12. 私域与企业微信运营系统
- 12.3 新用户七日路径
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 514
- 523
platforms:
- wechat_private
stages:
- risk_compliance
- private_domain_crm
- live_streaming
content_type: risk_control
evidence_labels:
- D1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- 企业微信
- D6
- D5
- D4
- D3
- D2
- D1
- D0
- 隐私
- 私域
- 直播
- 咨询
- d1
is_reusable_template: false
```

- D0：欢迎、身份说明、价值说明、隐私与退订、单一轻问题。
- D1：基于来源提供相关资源，不发送全套产品目录。
- D2：诊断用户阶段、目标和阻碍，记录标签。
- D3：提供一个可执行小结果或案例。
- D4：邀请回答问题、参加直播/群/体验，不强制。
- D5：根据行为分层，提供适配内容或咨询。
- D6—7：总结已获得价值、明确下一步、允许不继续。

## KB-FULL-4B597BC5DE16｜12.7 留存与复购

```yaml
title_path:
- 12. 私域与企业微信运营系统
- 12.7 留存与复购
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 536
- 539
platforms:
- wechat_private
stages:
- risk_compliance
- private_domain_crm
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 企业微信
- 风险
- 私域
is_reusable_template: false
```

以使用里程碑而非时间群发触发服务：未激活、使用中断、达成小结果、交付完成、复购窗口、风险预警。复购依据新任务和实际价值，不通过制造焦虑。高价值客户运营包括专属响应、共创、案例授权、产品反馈和转介绍，但不得区别对待基本权益。

## KB-FULL-13FEBA1ED53A｜13.3 欢迎与规则

```yaml
title_path:
- 13. 社群运营系统
- 13.3 欢迎与规则
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 555
- 558
platforms:
- platform_agnostic
stages:
- risk_compliance
- private_domain_crm
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- 隐私
- 禁止
- 社群
is_reusable_template: false
```

欢迎内容包括群目的、日程、管理员、提问方式、隐私和禁止事项。不要要求用户发大量个人信息。管理员应说明可服务时间，紧急问题渠道和退群方式。

## KB-FULL-A0BE4922E9EB｜13.4 日常节奏

```yaml
title_path:
- 13. 社群运营系统
- 13.4 日常节奏
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 559
- 562
platforms:
- platform_agnostic
stages:
- risk_compliance
- publishing_distribution
- private_domain_crm
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- 禁止
- 社群
- 发布
- 互动
is_reusable_template: false
```

采用“内容—任务—反馈—互动—总结”循环：发布少量结构化内容；给出可完成任务；收集反馈；组织针对性答疑；沉淀总结。禁止水军刷屏、假晒单和制造虚假从众。冷群应先调查原因，减少频次、重设价值或关闭，不靠红包无限续命。

## KB-FULL-C228BB7EE36F｜14.2 增长模式

```yaml
title_path:
- 14. 裂变、活动与增长系统
- 14.2 增长模式
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 588
- 596
platforms:
- platform_agnostic
stages:
- risk_compliance
- live_streaming
- conversion
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- H5
- 风险
- 转化
- 直播
is_reusable_template: false
```

- 好友推荐：真实用户推荐，奖励透明、可兑现、不过度诱导。
- 群裂变：以共同主题和价值入群，不强迫拉人。
- 任务型增长：完成学习、体验或反馈任务，避免只为分享而分享。
- 分销：规则、佣金、结算、税务、宣传口径和售后清晰；严禁层级返利违法风险。
- 联合活动：资源互换、联合内容、直播、课程或礼包，明确数据和用户归属。
- H5/小程序：用于报名、测评、内容和转化，遵循平台与个人信息规则。

## KB-FULL-FBE7C17D92CB｜14.4 作弊和投诉

```yaml
title_path:
- 14. 裂变、活动与增长系统
- 14.4 作弊和投诉
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 601
- 604
platforms:
- platform_agnostic
stages:
- risk_compliance
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- 隐私
is_reusable_template: false
```

建立重复设备、异常速度、同地址、批量账号、异常分享等检测；对误伤提供申诉；奖品库存、发放时间、退款和隐私清晰。发现异常时可暂停奖励而非删除所有用户。客服保留规则版本和用户同意记录。

## KB-FULL-FC2DF120C254｜17.2 RACI示例

```yaml
title_path:
- 17. 组织、岗位、KPI、OKR与项目管理
- 17.2 RACI示例
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 664
- 671
platforms:
- platform_agnostic
stages:
- risk_compliance
- live_streaming
- conversion
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 销售
- KPI
- 脚本
- 直播
- 拍摄
- 定位
- 回复
- 合规
- 发布
- 危机
- 剪辑
- 主播
is_reusable_template: false
```

- 定位：负责人A，策略R，销售/产品C，全员I。
- 脚本：编导R，内容负责人A，专家/法务C，拍摄剪辑I。
- 发布：运营R，账号负责人A，合规C，客服/销售I。
- 直播价格：商品运营R，业务负责人A，财务/法务/客服C，主播I。
- 危机回复：公关/负责人R，最高负责人A，法务/客服C，执行团队I。

## KB-FULL-C7EE563AC385｜18.1 平台与接口

```yaml
title_path:
- 18. 合规、版权、隐私、AI标识与风险治理
- 18.1 平台与接口
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 701
- 704
platforms:
- xhs
- douyin
stages:
- risk_compliance
- publishing_distribution
- engagement
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 审核
- 发布
- 小红书
- 风险
- 隐私
- 版权
- 抖音
- 商业
- 合规
- 互动
is_reusable_template: false
```

抖音创作者中心提供内容、互动和数据管理；经审核的开放平台应用可在用户授权和明确感知下发布内容、读取官方视频数据。第三方系统必须尊重权限、审核和用户操作感知。小红书创作服务平台提供上传、数据、粉丝和创作指导能力。不同平台的自动发布、数据接口和商业权限不等同，必须以当前官方后台和文档为准。

## KB-FULL-30E67214393C｜18.2 AI生成内容

```yaml
title_path:
- 18. 合规、版权、隐私、AI标识与风险治理
- 18.2 AI生成内容
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 705
- 708
platforms:
- platform_agnostic
stages:
- risk_compliance
- publishing_distribution
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 隐私
- 版权
- 合规
- 发布
is_reusable_template: false
```

自2025年9月1日起，《人工智能生成合成内容标识办法》施行，文本、图片、音频、视频和虚拟场景等生成合成内容涉及显式和隐式标识要求。运营系统应保存AI使用记录、模型/工具、生成时间、人工修改、授权和最终标识。不得恶意删除、篡改或隐藏标识。平台可能有更具体的标识方式，以当前发布界面为准。

## KB-FULL-1111A04FFFE3｜18.3 个人信息

```yaml
title_path:
- 18. 合规、版权、隐私、AI标识与风险治理
- 18.3 个人信息
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 709
- 712
platforms:
- wechat_private
stages:
- risk_compliance
- private_domain_crm
- engagement
content_type: template
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- crm
- 风险
- 隐私
- 评论
- 私信
- 版权
- 合规
- 企微
is_reusable_template: false
```

遵循合法、正当、必要、诚信和最小范围原则。明确目的、方式、范围和保存期限；取得适当同意；提供查询、更正、删除和撤回渠道；限制内部访问；对敏感信息、未成年人和跨境处理采取额外措施。评论、私信、企微、表单、CRM和群活动的数据不能无限期保存或随意导出。

## KB-FULL-71E41467E953｜18.4 广告和直播营销

```yaml
title_path:
- 18. 合规、版权、隐私、AI标识与风险治理
- 18.4 广告和直播营销
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 713
- 716
platforms:
- platform_agnostic
stages:
- risk_compliance
- paid_growth
- live_streaming
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 广告
- 直播
- 风险
- 隐私
- 版权
- 审核
- 合规
- 合同
- 发布
is_reusable_template: false
```

涉及商品、服务、价格、效果、代言、抽奖、促销和专业领域时，需按广告、消费者权益、电子商务和直播营销规则审核。区分个人经验、科普、广告和交易信息。保留广告主资质、证明材料、发布版本、审批与合同。不得虚假或引人误解，不使用无法验证的效果和绝对化表述。

## KB-FULL-DA12199943C8｜18.5 版权与肖像

```yaml
title_path:
- 18. 合规、版权、隐私、AI标识与风险治理
- 18.5 版权与肖像
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 717
- 720
platforms:
- platform_agnostic
stages:
- risk_compliance
- paid_growth
- interview_shooting
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- 版权
- 风险
- 隐私
- 拍摄
- 投放
- 合规
is_reusable_template: false
```

建立资产授权台账：来源、作者、授权范围、平台、期限、地域、是否可商用、是否可改编、是否可投放。拍摄客户、员工、未成年人和场所要有相应授权。音乐、字体、影视、截图、论文、数据和品牌商标都需要核对。

## KB-FULL-DDFE2E294B58｜18.6 高风险内容审批

```yaml
title_path:
- 18. 合规、版权、隐私、AI标识与风险治理
- 18.6 高风险内容审批
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 721
- 724
platforms:
- platform_agnostic
stages:
- risk_compliance
- topic_planning
- publishing_distribution
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- 风险
- 合规
- 隐私
- 舆情
- 版权
- 热点
- 发布
is_reusable_template: false
```

医疗健康、金融投资、法律、教育考试、食品药品、未成年人、公共事件、政治军事、灾害事故和重大负面舆情至少需要专业与合规双审。对事实不确定的信息推迟发布，不以“抢热点”替代核实。

## KB-FULL-2BA269E6F7A5｜18.7 危机处理

```yaml
title_path:
- 18. 合规、版权、隐私、AI标识与风险治理
- 18.7 危机处理
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 725
- 728
platforms:
- platform_agnostic
stages:
- risk_compliance
- script_copy
- publishing_distribution
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 隐私
- 风险
- 禁止
- 版权
- 文案
- 投放
- 复盘
- 合规
- 发布
- 危机
is_reusable_template: false
```

发现事实错误、侵权、隐私泄露、价格错误、虚假承诺或用户安全问题时：立即暂停相关发布/投放→保存证据→评估影响→通知负责人和法务→公开更正/下架/联系受影响用户→补救→复盘。禁止偷偷改文案后假装没有发生。

## KB-FULL-BED7970B69C9｜19.1 核心数据对象

```yaml
title_path:
- 19. 数据库与RAG知识工程
- 19.1 核心数据对象
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 731
- 736
platforms:
- platform_agnostic
stages:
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
- rag
- 风险
is_reusable_template: false
```

`project, account, persona, product, evidence, source, topic, content, script, shot, asset, publish_job, metric_snapshot, interaction, lead, customer, live_session, community, campaign, experiment, incident, knowledge_item, workflow_run`。

每个对象必须有唯一ID、项目、来源、创建/更新时间、负责人、状态、版本、平台、有效期、权限、风险和关联对象。

## KB-FULL-0BFD79ACF43A｜19.2 知识切片类型

```yaml
title_path:
- 19. 数据库与RAG知识工程
- 19.2 知识切片类型
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 737
- 749
platforms:
- platform_agnostic
stages:
- risk_compliance
- knowledge_governance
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
- rag
- SOP
- FAQ
- 禁止
- 审核
- 切片
is_reusable_template: false
```

- 定义：概念与边界。
- 原则：稳定判断规则。
- SOP：有顺序的执行流程。
- 决策树：条件—动作—停止/升级。
- 表单：字段与填写标准。
- 案例：背景—动作—结果—限制。
- 反例：失败或禁止做法。
- 平台规则：来源、日期、适用范围和更新提醒。
- Prompt：Agent任务、输入、输出和验收。
- FAQ：用户问题与审核过的回答。

## KB-FULL-595E0697B83F｜19.5 Agent回答协议

```yaml
title_path:
- 19. 数据库与RAG知识工程
- 19.5 Agent回答协议
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 758
- 767
platforms:
- platform_agnostic
stages:
- risk_compliance
- knowledge_governance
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
- 风险
- 业务目标
- rag
- 检索
- 指标
is_reusable_template: false
```

1. 识别任务、平台、阶段和业务目标。
2. 检索对应SOP、规则、案例和反例。
3. 检查时效、冲突、风险和缺失输入。
4. 输出步骤、负责人、交付物、指标、异常和人工闸门。
5. 区分来源事实、归纳、建议和假设。
6. 不足时提出最少必要问题；高风险时拒绝或升级。
7. 执行后回写结果、版本、反馈和新知识。

## KB-FULL-C9A94F561314｜SOP-001｜项目机会初筛

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-001｜项目机会初筛
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 772
- 786
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-001
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 合规
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 新客户、内部新业务或账号重启 |
| 必要输入 | 项目brief、产品、预算、资源、目标 |
| 执行步骤 | 评估业务价值、内容可持续性、证据、承接、团队与合规；打分后决定立项/补充/拒绝 |
| 交付物 | 项目初筛表、缺口清单、立项建议 |
| 主要指标 | 立项通过率、后续目标偏差 |
| 关键风险 | 产品无法交付、内容无证据、目标只要爆款 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“产品无法交付、内容无证据、目标只要爆款”发生，立即暂停自动推进并升级。

## KB-FULL-E698FB17C0EF｜SOP-002｜项目启动会

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-002｜项目启动会
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 787
- 801
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-002
- RACI
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 合同
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 立项通过 |
| 必要输入 | 初筛、合同、相关人员 |
| 执行步骤 | 确认范围、目标、角色、时间、审批、数据、风险；会后24小时冻结纪要 |
| 交付物 | 项目一页纸、RACI、路线图 |
| 主要指标 | 关键人确认率、变更数量 |
| 关键风险 | 决策人缺席、目标冲突 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“决策人缺席、目标冲突”发生，立即暂停自动推进并升级。

## KB-FULL-47AAAF288DF8｜SOP-003｜资源盘点

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-003｜资源盘点
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 802
- 816
platforms:
- wechat_private
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: platform_rule
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-003
- H1
- E1
- 隐私
- 私域
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 启动会后 |
| 必要输入 | 账号、素材、人员、设备、私域、案例 |
| 执行步骤 | 逐项核对所有权、可用性、权限、质量和有效期；标记缺口和负责人 |
| 交付物 | 资源台账、补齐计划 |
| 主要指标 | 可用资源率、缺口关闭率 |
| 关键风险 | 账号不归企业、授权缺失 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“账号不归企业、授权缺失”发生，立即暂停自动推进并升级。

## KB-FULL-C85AA8EA3C56｜SOP-004｜事实与承诺白名单

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-004｜事实与承诺白名单
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 817
- 831
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-004
- H1
- E1
- 隐私
- 版权
- 检索
- 审核
- 定位
- 合同
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 内容生产前 |
| 必要输入 | 产品资料、合同、案例、专家确认 |
| 执行步骤 | 将事实拆为可说/需限定/不可说，关联证据和审核人 |
| 交付物 | 事实库、禁用承诺表 |
| 主要指标 | 事实引用准确率 |
| 关键风险 | 过期数据、口头案例 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“过期数据、口头案例”发生，立即暂停自动推进并升级。

## KB-FULL-EDA2610BBBC0｜SOP-005｜用户访谈招募

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-005｜用户访谈招募
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 832
- 846
platforms:
- platform_agnostic
stages:
- risk_compliance
- interview_shooting
- analytics_review
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 访谈
- 风险
- 隐私
- 用户分层
- 指标
- SOP-005
- H1
- E1
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 研究开始 |
| 必要输入 | 用户分层、样本目标 |
| 执行步骤 | 覆盖潜客、新客、复购、流失、拒绝者；说明用途与隐私；安排访谈 |
| 交付物 | 样本表、同意记录 |
| 主要指标 | 样本覆盖率 |
| 关键风险 | 只访谈忠诚客户 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“只访谈忠诚客户”发生，立即暂停自动推进并升级。

## KB-FULL-B8ECF2514643｜SOP-006｜用户深访

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-006｜用户深访
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 847
- 861
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-006
- H1
- E1
- 隐私
- 访谈
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 样本确认 |
| 必要输入 | 访谈提纲、录音授权 |
| 执行步骤 | 围绕最近行为追问触发、选择、代价、证据、异议；记录原话 |
| 交付物 | 转写、洞察卡、用户任务链 |
| 主要指标 | 有效故事数、原话可用率 |
| 关键风险 | 诱导问题、只问态度 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“诱导问题、只问态度”发生，立即暂停自动推进并升级。

## KB-FULL-68BD1FF4F1A1｜SOP-007｜问卷调查

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-007｜问卷调查
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 862
- 876
platforms:
- platform_agnostic
stages:
- risk_compliance
- user_research
- analytics_review
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 需求
- 指标
- SOP-007
- H1
- E1
- 隐私
- 访谈
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 需量化验证 |
| 必要输入 | 访谈洞察、假设 |
| 执行步骤 | 用问卷验证频率与分布；先小样测试；避免双重、诱导和过长问题 |
| 交付物 | 问卷数据、假设结果 |
| 主要指标 | 完成率、有效率 |
| 关键风险 | 把问卷当需求发现唯一手段 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“把问卷当需求发现唯一手段”发生，立即暂停自动推进并升级。

## KB-FULL-369CA4A01A16｜SOP-008｜用户画像建立

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-008｜用户画像建立
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 877
- 891
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- user_research
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 用户画像
- 指标
- SOP-008
- H1
- E1
- 隐私
- 访谈
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 研究完成 |
| 必要输入 | 访谈、问卷、行为数据 |
| 执行步骤 | 按任务、场景、决策和生命周期形成画像；附证据与置信度 |
| 交付物 | 画像卡、内容建议 |
| 主要指标 | 画像覆盖、更新率 |
| 关键风险 | 只有年龄性别，无任务 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“只有年龄性别，无任务”发生，立即暂停自动推进并升级。

## KB-FULL-FEB6AA6BA0EE｜SOP-009｜竞品账号审计

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-009｜竞品账号审计
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 892
- 906
platforms:
- platform_agnostic
stages:
- risk_compliance
- user_research
- title_hook
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 竞品
- 标题
- 指标
- 定位
- SOP-009
- H1
- E1
- 隐私
- 矩阵
- 版权
- 检索
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 定位前/月度 |
| 必要输入 | 竞品清单、内容样本 |
| 执行步骤 | 抽取业务、账号、内容、系统四层；分析机制与不可复制资源 |
| 交付物 | 竞品矩阵、差异机会 |
| 主要指标 | 有效机会数 |
| 关键风险 | 只抄标题和粉丝量 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“只抄标题和粉丝量”发生，立即暂停自动推进并升级。

## KB-FULL-5534950D8ED7｜SOP-010｜产品与承接审计

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-010｜产品与承接审计
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 907
- 921
platforms:
- platform_agnostic
stages:
- risk_compliance
- conversion
- analytics_review
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- 定位
- SOP-010
- H1
- E1
- 隐私
- 销售
- 线索
- 版权
- 检索
- 成交
- 咨询
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 定位前 |
| 必要输入 | 产品、价格、交付、销售数据 |
| 执行步骤 | 检查产品匹配、承诺、产能、咨询路径、价格和售后 |
| 交付物 | 产品内容地图 |
| 主要指标 | 线索到成交可追踪率 |
| 关键风险 | 流量到来后无人承接 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“流量到来后无人承接”发生，立即暂停自动推进并升级。

## KB-FULL-1980FE00277C｜SOP-012｜IP访谈与人设提取

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-012｜IP访谈与人设提取
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 937
- 951
platforms:
- platform_agnostic
stages:
- risk_compliance
- account_positioning
- interview_shooting
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 人设
- 访谈
- 指标
- SOP-012
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 专家/IP项目 |
| 必要输入 | 经历、工作、观点 |
| 执行步骤 | 访谈关键经历、失败、方法、立场、语言与边界；提取证据行为 |
| 交付物 | IP资产卡、故事库 |
| 主要指标 | 可用故事和观点数 |
| 关键风险 | 制造虚假人设 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“制造虚假人设”发生，立即暂停自动推进并升级。

## KB-FULL-119276B8F1C2｜SOP-013｜账号包装

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-013｜账号包装
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 952
- 966
platforms:
- platform_agnostic
stages:
- risk_compliance
- editing_packaging
- analytics_review
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- 定位
- 包装
- SOP-013
- H1
- E1
- 隐私
- 版权
- 检索
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 定位批准 |
| 必要输入 | 品牌规范、平台字段 |
| 执行步骤 | 设计名称、头像、头图、简介、置顶、联系方式；跨平台适配 |
| 交付物 | 包装资产包 |
| 主要指标 | 主页到关注/动作率 |
| 关键风险 | 简介堆词、承诺不一致 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“简介堆词、承诺不一致”发生，立即暂停自动推进并升级。

## KB-FULL-BB46FCCD737D｜SOP-014｜内容母题建设

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-014｜内容母题建设
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 967
- 981
platforms:
- platform_agnostic
stages:
- risk_compliance
- topic_planning
- paid_growth
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 母题
- 指标
- 广告
- 定位
- SOP-014
- H1
- E1
- 隐私
- 选题
- 版权
- 检索
- 商业
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 定位后 |
| 必要输入 | 用户任务、产品、IP资产 |
| 执行步骤 | 建立8类母题，定义边界、证据、商业联系与更新方式 |
| 交付物 | 母题地图 |
| 主要指标 | 选题覆盖和重复率 |
| 关键风险 | 全是产品广告 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“全是产品广告”发生，立即暂停自动推进并升级。

## KB-FULL-C2A863DC5D5A｜SOP-016｜关键词地图

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-016｜关键词地图
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 997
- 1011
platforms:
- platform_agnostic
stages:
- risk_compliance
- topic_planning
- analytics_review
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 关键词
- 风险
- 指标
- SOP-016
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 搜索运营 |
| 必要输入 | 用户原话、平台联想 |
| 执行步骤 | 按生命周期整理查询词与意图；匹配现有/待做内容 |
| 交付物 | 关键词库、内容缺口 |
| 主要指标 | 搜索曝光、长尾流量 |
| 关键风险 | 堆砌关键词 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“堆砌关键词”发生，立即暂停自动推进并升级。

## KB-FULL-8F2ABC16FB1D｜SOP-017｜市场信号周采集

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-017｜市场信号周采集
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1012
- 1026
platforms:
- platform_agnostic
stages:
- risk_compliance
- topic_planning
- engagement
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 热点
- 指标
- SOP-017
- H1
- E1
- 隐私
- 选题
- 评论
- 竞品
- 私信
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 每周 |
| 必要输入 | 评论、私信、客服、搜索、竞品、政策 |
| 执行步骤 | 采集去重，标来源和日期；聚类成问题、机会、风险 |
| 交付物 | 信号周报 |
| 主要指标 | 高价值信号转选题率 |
| 关键风险 | 无来源的二手热点 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“无来源的二手热点”发生，立即暂停自动推进并升级。

## KB-FULL-8605EB42140C｜SOP-018｜选题入库

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-018｜选题入库
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1027
- 1041
platforms:
- platform_agnostic
stages:
- risk_compliance
- topic_planning
- title_hook
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 选题
- 标题
- 指标
- SOP-018
- H1
- E1
- CTA
- 隐私
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 发现新信号 |
| 必要输入 | 信号、用户任务、证据 |
| 执行步骤 | 形成选题卡，写目标人群、问题、结论、证据、格式、CTA |
| 交付物 | 选题记录 |
| 主要指标 | 完整字段率 |
| 关键风险 | 标题先行无结论 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“标题先行无结论”发生，立即暂停自动推进并升级。

## KB-FULL-7CB1A1EE02BF｜SOP-019｜选题评分会

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-019｜选题评分会
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1042
- 1056
platforms:
- platform_agnostic
stages:
- risk_compliance
- topic_planning
- analytics_review
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 选题
- 指标
- SOP-019
- H1
- E1
- 需求
- 隐私
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 周度 |
| 必要输入 | 选题池、资源、目标 |
| 执行步骤 | 按需求、业务、证据、差异、成本和风险评分；确定排期与淘汰 |
| 交付物 | 周选题清单 |
| 主要指标 | 按期完成、选题命中 |
| 关键风险 | 只凭领导喜好 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“只凭领导喜好”发生，立即暂停自动推进并升级。

## KB-FULL-022E90C07C4F｜SOP-020｜事实研究与证据包

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-020｜事实研究与证据包
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1057
- 1071
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- topic_planning
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-020
- H1
- E1
- 隐私
- 选题
- 脚本
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 脚本前 |
| 必要输入 | 选题、主张 |
| 执行步骤 | 收集一手数据、官方资料、案例和演示；记录出处、日期和限制 |
| 交付物 | 证据包 |
| 主要指标 | 引用可追溯率 |
| 关键风险 | AI生成虚构数据 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“AI生成虚构数据”发生，立即暂停自动推进并升级。

## KB-FULL-5AD9B0119237｜SOP-021｜观点短视频脚本

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-021｜观点短视频脚本
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1072
- 1086
platforms:
- platform_agnostic
stages:
- risk_compliance
- script_copy
- analytics_review
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
- V1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 脚本
- 指标
- SOP-021
- H1
- E1
- CTA
- 隐私
- 镜头
- 选题
- 评论
- 版权
- 检索
- 开头
- 定位
- 发布
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 选题批准 |
| 必要输入 | 观点、证据、用户异议 |
| 执行步骤 | 常见观点→反例→机制→新判断→边界→CTA；写镜头 |
| 交付物 | 脚本V1 |
| 主要指标 | 开头留存、有效评论 |
| 关键风险 | 只有态度无证据 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“只有态度无证据”发生，立即暂停自动推进并升级。

## KB-FULL-3D6B70ACDEDA｜SOP-022｜教程短视频脚本

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-022｜教程短视频脚本
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1087
- 1101
platforms:
- platform_agnostic
stages:
- risk_compliance
- script_copy
- analytics_review
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 脚本
- 指标
- SOP-022
- H1
- E1
- 隐私
- 选题
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 教程选题 |
| 必要输入 | 前置条件、步骤、错误 |
| 执行步骤 | 前置→操作→检查→错误处理→结果→边界；同步屏录 |
| 交付物 | 教程脚本 |
| 主要指标 | 完成/收藏、售后问题下降 |
| 关键风险 | 跳过前置条件 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“跳过前置条件”发生，立即暂停自动推进并升级。

## KB-FULL-2C8EBEE9DF12｜SOP-023｜案例短视频脚本

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-023｜案例短视频脚本
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1102
- 1116
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- script_copy
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: blocked_reference
time_sensitive: true
requires_verification: true
risk_level: critical
keywords:
- 风险
- 隐私
- 脚本
- 指标
- SOP-023
- H1
- E1
- 版权
- 检索
- 定位
- 复盘
- 咨询
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 有授权案例 |
| 必要输入 | 背景、动作、结果、证据 |
| 执行步骤 | 背景→目标→动作→阻碍→结果→复盘；隐藏隐私并说明样本限制 |
| 交付物 | 案例脚本 |
| 主要指标 | 咨询质量、可信度 |
| 关键风险 | 只秀结果、伪造案例 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“只秀结果、伪造案例”发生，立即暂停自动推进并升级。

## KB-FULL-7497D5F66086｜SOP-024｜故事短视频脚本

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-024｜故事短视频脚本
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1117
- 1131
platforms:
- platform_agnostic
stages:
- risk_compliance
- script_copy
- analytics_review
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 脚本
- 指标
- SOP-024
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 品牌/IP内容 |
| 必要输入 | 人物经历、冲突 |
| 执行步骤 | 人物→欲望→冲突→选择→代价→变化→意义；保留具体细节 |
| 交付物 | 故事脚本 |
| 主要指标 | 完整观看、关注 |
| 关键风险 | 强行鸡汤 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“强行鸡汤”发生，立即暂停自动推进并升级。

## KB-FULL-08AA2D5EC516｜SOP-025｜采访提纲

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-025｜采访提纲
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1132
- 1146
platforms:
- platform_agnostic
stages:
- risk_compliance
- interview_shooting
- analytics_review
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 采访
- 指标
- SOP-025
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 拍采访前 |
| 必要输入 | 人物、主题、已知材料 |
| 执行步骤 | 主问题、事实追问、数字、冲突、决定、反思、边界；预设补采 |
| 交付物 | 采访提纲 |
| 主要指标 | 可用回答率 |
| 关键风险 | 问题宽泛、主持人抢答 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“问题宽泛、主持人抢答”发生，立即暂停自动推进并升级。

## KB-FULL-25DEE356DDCC｜SOP-026｜拍摄通告与镜头单

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-026｜拍摄通告与镜头单
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1147
- 1161
platforms:
- platform_agnostic
stages:
- risk_compliance
- interview_shooting
- analytics_review
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 镜头
- 指标
- 拍摄
- SOP-026
- H1
- E1
- 隐私
- 脚本
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 拍摄前24h |
| 必要输入 | 冻结脚本、场地、人员 |
| 执行步骤 | 列场次、时间、设备、镜头、道具、服化、授权和应急 |
| 交付物 | 通告单、镜头单 |
| 主要指标 | 准时率、补拍率 |
| 关键风险 | 临场无准备 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“临场无准备”发生，立即暂停自动推进并升级。

## KB-FULL-D4D516CEDF82｜SOP-027｜拍摄现场执行

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-027｜拍摄现场执行
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1162
- 1176
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 隐私
- 指标
- SOP-027
- H1
- E1
- B-
- 版权
- 检索
- 拍摄
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 开机 |
| 必要输入 | 通告、设备、授权 |
| 执行步骤 | 技术测试→标准/短/情绪版本→B-roll→现场备份→记录最佳条 |
| 交付物 | 原始素材、场记 |
| 主要指标 | 可用素材率 |
| 关键风险 | 单录音、隐私入镜 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“单录音、隐私入镜”发生，立即暂停自动推进并升级。

## KB-FULL-C7FF27E5B02E｜SOP-028｜素材入库

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-028｜素材入库
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1177
- 1191
platforms:
- platform_agnostic
stages:
- risk_compliance
- account_positioning
- analytics_review
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- 人设
- SOP-028
- H1
- E1
- 隐私
- 版权
- 检索
- 拍摄
- 定位
- 命名
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 拍摄结束 |
| 必要输入 | 卡、音频、图片、授权 |
| 执行步骤 | 双备份、命名、生成代理、登记语义/授权/可用区间 |
| 交付物 | 素材库 |
| 主要指标 | 24h入库率、丢失率 |
| 关键风险 | 素材散落个人设备 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“素材散落个人设备”发生，立即暂停自动推进并升级。

## KB-FULL-D8091A8DA6A0｜SOP-029｜粗剪

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-029｜粗剪
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1192
- 1206
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- script_copy
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
- V1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-029
- H1
- E1
- 隐私
- 脚本
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 素材就绪 |
| 必要输入 | 脚本、场记、转写 |
| 执行步骤 | 按信息逻辑剪，保留证据，标记缺口；不做装饰 |
| 交付物 | 粗剪V1 |
| 主要指标 | 结构通过率 |
| 关键风险 | 先做特效后改逻辑 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“先做特效后改逻辑”发生，立即暂停自动推进并升级。

## KB-FULL-5530E110EA23｜SOP-031｜标题与封面生成

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-031｜标题与封面生成
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1222
- 1236
platforms:
- platform_agnostic
stages:
- risk_compliance
- title_hook
- editing_packaging
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 标题
- 风险
- 指标
- 封面
- SOP-031
- H1
- E1
- 隐私
- 脚本
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 成片/脚本完成 |
| 必要输入 | 用户问题、结论、画面 |
| 执行步骤 | 生成多版本；保证承诺一致；小屏检查；避免夸张虚假 |
| 交付物 | 标题封面组 |
| 主要指标 | 点击后留存、投诉 |
| 关键风险 | 标题党 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“标题党”发生，立即暂停自动推进并升级。

## KB-FULL-A39141B76EF3｜SOP-032｜内容合规审核

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-032｜内容合规审核
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1237
- 1251
platforms:
- platform_agnostic
stages:
- risk_compliance
- publishing_distribution
- analytics_review
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 审核
- 风险
- 隐私
- 版权
- 指标
- 发布
- SOP-032
- H1
- E1
- 脚本
- 检索
- 广告
- 定位
- 合规
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 发布前 |
| 必要输入 | 成片、脚本、证据、授权 |
| 执行步骤 | 事实、资质、广告、版权、隐私、AI标识、平台规范逐项审 |
| 交付物 | 审核记录 |
| 主要指标 | 违规/返工率 |
| 关键风险 | 审核只看敏感词 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“审核只看敏感词”发生，立即暂停自动推进并升级。

## KB-FULL-14CC8E5B7105｜SOP-033｜发布任务

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-033｜发布任务
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1252
- 1266
platforms:
- platform_agnostic
stages:
- risk_compliance
- publishing_distribution
- analytics_review
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 发布
- 风险
- 指标
- SOP-033
- H1
- E1
- 隐私
- 版权
- 检索
- 审核
- 定位
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 审核通过 |
| 必要输入 | 成片、元数据、排期 |
| 执行步骤 | 选择平台版本、时间、话题、位置、承接；测试链接；人工确认 |
| 交付物 | 发布记录 |
| 主要指标 | 成功率、准时率 |
| 关键风险 | 非官方批量模拟发布 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“非官方批量模拟发布”发生，立即暂停自动推进并升级。

## KB-FULL-98D0124C91CC｜SOP-034｜发布后首轮互动

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-034｜发布后首轮互动
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1267
- 1281
platforms:
- platform_agnostic
stages:
- risk_compliance
- engagement
- publishing_distribution
content_type: risk_control
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 发布
- 指标
- 互动
- SOP-034
- H1
- FAQ
- E1
- 隐私
- 评论
- 版权
- 检索
- 定位
- 回复
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 发布后 |
| 必要输入 | 评论、FAQ |
| 执行步骤 | 优先真实问题和异议；分类；补充证据；高风险人工接管 |
| 交付物 | 互动记录、FAQ |
| 主要指标 | 有效回复率 |
| 关键风险 | 机械秒回、争吵 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“机械秒回、争吵”发生，立即暂停自动推进并升级。

## KB-FULL-C6CD19447E0D｜SOP-035｜内容数据回收

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-035｜内容数据回收
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1282
- 1296
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-035
- H1
- E1
- 隐私
- 线索
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 1h/24h/72h/7d |
| 必要输入 | 平台数据、内容元数据 |
| 执行步骤 | 按时间窗采集，绑定结构变量、线索和成本；检查缺失 |
| 交付物 | 指标快照 |
| 主要指标 | 数据完整率 |
| 关键风险 | 只截图不入库 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“只截图不入库”发生，立即暂停自动推进并升级。

## KB-FULL-CF66C107CC87｜SOP-036｜内容复盘

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-036｜内容复盘
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1297
- 1311
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- paid_growth
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 放量
- 指标
- 复盘
- SOP-036
- H1
- E1
- 隐私
- 转化
- 评论
- 线索
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 周度/样本成熟 |
| 必要输入 | 内容、数据、评论、线索 |
| 执行步骤 | 比较假设、流量来源、留存、互动、转化、成本；形成动作 |
| 交付物 | 复盘卡 |
| 主要指标 | 结论可执行率 |
| 关键风险 | 只解释播放量 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“只解释播放量”发生，立即暂停自动推进并升级。

## KB-FULL-2920453CF370｜SOP-037｜旧内容更新

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-037｜旧内容更新
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1312
- 1326
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-037
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 规则/数据变化或周期到期 |
| 必要输入 | 旧内容、最新资料 |
| 执行步骤 | 核验事实、补案例、重录或更正；保留版本关系 |
| 交付物 | 更新内容 |
| 主要指标 | 更新后长尾、错误减少 |
| 关键风险 | 旧内容长期误导 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“旧内容长期误导”发生，立即暂停自动推进并升级。

## KB-FULL-4B199161069B｜SOP-038｜一源多用

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-038｜一源多用
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1327
- 1341
platforms:
- platform_agnostic
stages:
- risk_compliance
- publishing_distribution
- analytics_review
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 发布
- 资产复用
- 指标
- SOP-038
- H1
- FAQ
- E1
- 隐私
- 版权
- 检索
- 开头
- 定位
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 长内容完成 |
| 必要输入 | 转写、母稿、平台策略 |
| 执行步骤 | 提取观点、案例、FAQ、步骤；为每平台重写开头、结构和CTA |
| 交付物 | 内容变体包 |
| 主要指标 | 资产复用率 |
| 关键风险 | 机械裁切重复发布 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“机械裁切重复发布”发生，立即暂停自动推进并升级。

## KB-FULL-272F14B8967A｜SOP-039｜矩阵账号立项

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-039｜矩阵账号立项
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1342
- 1356
platforms:
- platform_agnostic
stages:
- risk_compliance
- matrix_scaling
- analytics_review
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 矩阵
- 指标
- SOP-039
- H1
- E1
- 隐私
- 版权
- 检索
- 栏目
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 主号验证后 |
| 必要输入 | 栏目数据、资源、承接 |
| 执行步骤 | 验证启动门槛；定义角色、差异和成本；审批账号资产 |
| 交付物 | 矩阵立项卡 |
| 主要指标 | 矩阵增量价值 |
| 关键风险 | 主号未跑通就扩张 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“主号未跑通就扩张”发生，立即暂停自动推进并升级。

## KB-FULL-A3B6D54BCF06｜SOP-040｜矩阵内容编排

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-040｜矩阵内容编排
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1357
- 1371
platforms:
- platform_agnostic
stages:
- risk_compliance
- topic_planning
- matrix_scaling
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 矩阵
- 指标
- 封面
- SOP-040
- H1
- E1
- 隐私
- 选题
- 编排
- 线索
- 版权
- 母题
- 检索
- 审核
- 定位
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 周度 |
| 必要输入 | 母题、账号角色、素材 |
| 执行步骤 | 分配选题；检查重复；错峰；关联母素材；统一审核 |
| 交付物 | 矩阵排期 |
| 主要指标 | 重复率、跨号线索 |
| 关键风险 | 同片换封面 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“同片换封面”发生，立即暂停自动推进并升级。

## KB-FULL-E9A00FFB1B99｜SOP-041｜直播战役立项

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-041｜直播战役立项
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1372
- 1386
platforms:
- platform_agnostic
stages:
- risk_compliance
- live_streaming
- analytics_review
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 直播
- 指标
- SOP-041
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 直播前7—14天 |
| 必要输入 | 目标、用户、商品、资源 |
| 执行步骤 | 确定主题、主指标、场次、预算、角色和护栏 |
| 交付物 | 直播战役卡 |
| 主要指标 | 准备完成率 |
| 关键风险 | 临时开播 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“临时开播”发生，立即暂停自动推进并升级。

## KB-FULL-AC3EFA81ADA0｜SOP-042｜直播选品与权益

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-042｜直播选品与权益
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1387
- 1401
platforms:
- platform_agnostic
stages:
- risk_compliance
- live_streaming
- analytics_review
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 直播
- 指标
- SOP-042
- H1
- E1
- 需求
- 隐私
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 直播前 |
| 必要输入 | 商品、库存、毛利、用户需求 |
| 执行步骤 | 核实规格、成本、价格、库存、赠品、售后、证据和禁语 |
| 交付物 | 商品权益表 |
| 主要指标 | 错误率、毛利 |
| 关键风险 | 价格库存不一致 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“价格库存不一致”发生，立即暂停自动推进并升级。

## KB-FULL-7FCDE37711E7｜SOP-043｜直播流程脚本

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-043｜直播流程脚本
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1402
- 1416
platforms:
- platform_agnostic
stages:
- risk_compliance
- live_streaming
- conversion
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 直播
- 销售
- 指标
- SOP-043
- H1
- FAQ
- E1
- CTA
- 隐私
- 脚本
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 直播前 |
| 必要输入 | 主题、商品、FAQ |
| 执行步骤 | 按分钟设计内容循环、互动、商品、证据、CTA、备用模块 |
| 交付物 | 直播流程表 |
| 主要指标 | 按流程完成、停留 |
| 关键风险 | 只写销售话术 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“只写销售话术”发生，立即暂停自动推进并升级。

## KB-FULL-8413A2BEF13D｜SOP-044｜直播预热

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-044｜直播预热
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1417
- 1431
platforms:
- wechat_private
stages:
- risk_compliance
- analytics_review
- private_domain_crm
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 直播
- 指标
- SOP-044
- H1
- E1
- 隐私
- 私域
- 社群
- 版权
- 检索
- 归因
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 直播前3—7天 |
| 必要输入 | 预告内容、渠道 |
| 执行步骤 | 用短视频、私域、社群、预约等说明价值与时间；分渠道归因 |
| 交付物 | 预热计划 |
| 主要指标 | 预约到场率 |
| 关键风险 | 虚假福利诱导 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“虚假福利诱导”发生，立即暂停自动推进并升级。

## KB-FULL-F6EDABF7226F｜SOP-045｜直播彩排

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-045｜直播彩排
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1432
- 1446
platforms:
- platform_agnostic
stages:
- risk_compliance
- live_streaming
- analytics_review
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-045
- H1
- E1
- 隐私
- 直播
- 版权
- 检索
- 定位
- 场控
- 合规
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 前1天 |
| 必要输入 | 全套流程与设备 |
| 执行步骤 | 技术、商品、链接、场控、客服、突发、合规全流程演练 |
| 交付物 | 彩排问题单 |
| 主要指标 | 问题关闭率 |
| 关键风险 | 只测画面不测交易 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“只测画面不测交易”发生，立即暂停自动推进并升级。

## KB-FULL-C85E3A64FFED｜SOP-046｜直播实时运营

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-046｜直播实时运营
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1447
- 1461
platforms:
- platform_agnostic
stages:
- risk_compliance
- live_streaming
- conversion
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 直播
- 指标
- SOP-046
- H1
- E1
- 隐私
- 转化
- 版权
- 检索
- 成交
- 定位
- 发布
- 危机
- 互动
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 开播 |
| 必要输入 | 数据台、流程、应急 |
| 执行步骤 | 监控进入、停留、互动、点击、成交、异常；记录调整 |
| 交付物 | 直播日志 |
| 主要指标 | 停留/转化/故障 |
| 关键风险 | 假订单带节奏 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“假订单带节奏”发生，立即暂停自动推进并升级。

## KB-FULL-3FF59D656A57｜SOP-047｜直播客服

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-047｜直播客服
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1462
- 1476
platforms:
- platform_agnostic
stages:
- risk_compliance
- live_streaming
- analytics_review
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 直播
- 指标
- 主播
- SOP-047
- H1
- FAQ
- E1
- 隐私
- 版权
- 检索
- 定位
- 回复
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 直播中后 |
| 必要输入 | FAQ、订单、售后 |
| 执行步骤 | 问题分类、及时回复、升级退款/投诉/专业问题；记录用户声音 |
| 交付物 | 客服记录 |
| 主要指标 | 响应时长、解决率 |
| 关键风险 | 主播随口承诺 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“主播随口承诺”发生，立即暂停自动推进并升级。

## KB-FULL-E24DBF8F4F4F｜SOP-048｜直播复盘与切片

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-048｜直播复盘与切片
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1477
- 1491
platforms:
- platform_agnostic
stages:
- risk_compliance
- knowledge_governance
- analytics_review
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 切片
- 指标
- 复盘
- SOP-048
- H1
- E1
- 隐私
- 直播
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 24—72h |
| 必要输入 | 录像、数据、日志 |
| 执行步骤 | 分析节点；提取高价值片段和异议；生成下次修改和切片 |
| 交付物 | 复盘、切片包 |
| 主要指标 | 复用率、改进关闭 |
| 关键风险 | 只看GMV |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“只看GMV”发生，立即暂停自动推进并升级。

## KB-FULL-4EB1745E3282｜SOP-049｜私域引流设计

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-049｜私域引流设计
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1492
- 1506
platforms:
- wechat_private
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 隐私
- 指标
- SOP-049
- H1
- E1
- 私域
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 内容/活动前 |
| 必要输入 | 用户价值、渠道、隐私 |
| 执行步骤 | 明确为什么加、得到什么、数据用途、退订；设置渠道参数 |
| 交付物 | 引流路径 |
| 主要指标 | 添加质量、投诉 |
| 关键风险 | 资料诱饵与实际不符 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“资料诱饵与实际不符”发生，立即暂停自动推进并升级。

## KB-FULL-5F6FA830955D｜SOP-050｜企微欢迎

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-050｜企微欢迎
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1507
- 1521
platforms:
- wechat_private
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 隐私
- 指标
- SOP-050
- H1
- E1
- 版权
- 检索
- 定位
- 回复
- 发布
- 危机
- 企微
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 新添加 |
| 必要输入 | 来源、用户阶段 |
| 执行步骤 | 身份、价值、服务时间、隐私、单一问题；记录触达 |
| 交付物 | 欢迎记录 |
| 主要指标 | 回复/激活率 |
| 关键风险 | 长篇群发产品 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“长篇群发产品”发生，立即暂停自动推进并升级。

## KB-FULL-B2EF975E1D5D｜SOP-051｜用户标签更新

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-051｜用户标签更新
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1522
- 1536
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 用户标签
- 指标
- SOP-051
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 发生有效事件 |
| 必要输入 | 来源、行为、对话 |
| 执行步骤 | 按定义自动/人工更新；记录证据、时间、过期；敏感标签禁用 |
| 交付物 | 标签记录 |
| 主要指标 | 准确率、陈旧率 |
| 关键风险 | 主观贴标签 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“主观贴标签”发生，立即暂停自动推进并升级。

## KB-FULL-1964A61FA34B｜SOP-052｜朋友圈周剧本

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-052｜朋友圈周剧本
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1537
- 1551
platforms:
- wechat_private
stages:
- risk_compliance
- engagement
- analytics_review
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: blocked_reference
time_sensitive: true
requires_verification: true
risk_level: critical
keywords:
- 风险
- 指标
- 互动
- 朋友圈
- SOP-052
- H1
- E1
- 隐私
- 版权
- 母题
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 每周 |
| 必要输入 | 内容母题、活动、用户阶段 |
| 执行步骤 | 安排专业、案例、幕后、生活、产品、互动；审授权和频次 |
| 交付物 | 周剧本 |
| 主要指标 | 互动质量、屏蔽率 |
| 关键风险 | 伪造晒单、刷屏 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“伪造晒单、刷屏”发生，立即暂停自动推进并升级。

## KB-FULL-8297FD04BF7B｜SOP-053｜一对一诊断

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-053｜一对一诊断
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1552
- 1566
platforms:
- platform_agnostic
stages:
- risk_compliance
- script_copy
- analytics_review
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 脚本
- 指标
- SOP-053
- H1
- E1
- 需求
- 隐私
- 版权
- 检索
- 定位
- 咨询
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 用户表达需求 |
| 必要输入 | 用户资料、问题 |
| 执行步骤 | 理解→诊断→确认→建议→选择；不急推产品 |
| 交付物 | 诊断记录 |
| 主要指标 | 有效咨询、满意 |
| 关键风险 | 脚本压迫 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“脚本压迫”发生，立即暂停自动推进并升级。

## KB-FULL-4094E4733DA1｜SOP-054｜新客户激活

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-054｜新客户激活
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1567
- 1581
platforms:
- platform_agnostic
stages:
- risk_compliance
- conversion
- analytics_review
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 销售
- 指标
- SOP-054
- H1
- E1
- 隐私
- 版权
- 检索
- 成交
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 成交后 |
| 必要输入 | 订单、交付 |
| 执行步骤 | 欢迎、目标、资料、第一任务、里程碑、联系人和风险 |
| 交付物 | 激活单 |
| 主要指标 | 首周激活率 |
| 关键风险 | 销售与交付断裂 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“销售与交付断裂”发生，立即暂停自动推进并升级。

## KB-FULL-3FE81AE467A8｜SOP-055｜客户留存预警

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-055｜客户留存预警
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1582
- 1596
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-055
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 行为中断/投诉 |
| 必要输入 | 使用行为、客服 |
| 执行步骤 | 识别原因；提供帮助或调整；必要时退款/退出；回写产品 |
| 交付物 | 预警处理 |
| 主要指标 | 留存、投诉解决 |
| 关键风险 | 频繁催促 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“频繁催促”发生，立即暂停自动推进并升级。

## KB-FULL-D58EB28BDAF7｜SOP-056｜复购与推荐

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-056｜复购与推荐
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1597
- 1611
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- user_research
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-056
- H1
- E1
- 需求
- 隐私
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 完成阶段目标 |
| 必要输入 | 结果、满意、下一任务 |
| 执行步骤 | 确认价值与新需求；提出适配升级或自愿推荐；授权案例 |
| 交付物 | 复购/推荐记录 |
| 主要指标 | 复购、推荐质量 |
| 关键风险 | 奖励驱动虚假推荐 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“奖励驱动虚假推荐”发生，立即暂停自动推进并升级。

## KB-FULL-70CA8FF3877A｜SOP-057｜社群开群

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-057｜社群开群
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1612
- 1626
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-057
- H1
- E1
- 隐私
- 社群
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 新群项目 |
| 必要输入 | 群目标、人群、内容 |
| 执行步骤 | 定义周期、规则、日程、管理员、退出和数据；邀请合适用户 |
| 交付物 | 群一页纸 |
| 主要指标 | 有效参与率 |
| 关键风险 | 为了人数开群 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“为了人数开群”发生，立即暂停自动推进并升级。

## KB-FULL-30C4C4891481｜SOP-058｜社群欢迎与分层

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-058｜社群欢迎与分层
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1627
- 1641
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-058
- H1
- E1
- 隐私
- 社群
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 入群 |
| 必要输入 | 来源、用户信息 |
| 执行步骤 | 说明规则；轻量自我介绍；按任务分层；避免收集过多个人信息 |
| 交付物 | 成员记录 |
| 主要指标 | 首日参与、退群 |
| 关键风险 | 公开敏感信息 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“公开敏感信息”发生，立即暂停自动推进并升级。

## KB-FULL-074D32E18A02｜SOP-059｜内容社群周运营

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-059｜内容社群周运营
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1642
- 1656
platforms:
- platform_agnostic
stages:
- risk_compliance
- paid_growth
- analytics_review
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- 广告
- SOP-059
- H1
- E1
- 隐私
- 社群
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 周度 |
| 必要输入 | 内容计划、用户问题 |
| 执行步骤 | 内容→任务→反馈→答疑→总结；沉淀FAQ和案例 |
| 交付物 | 周运营记录 |
| 主要指标 | 任务完成、价值反馈 |
| 关键风险 | 连续灌输广告 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“连续灌输广告”发生，立即暂停自动推进并升级。

## KB-FULL-7799A78C9CF8｜SOP-060｜快闪群战役

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-060｜快闪群战役
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1657
- 1671
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- conversion
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 转化
- 指标
- SOP-060
- H1
- E1
- 隐私
- 版权
- 检索
- 开场
- 定位
- 复盘
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 短期活动 |
| 必要输入 | 目标、主题、物料 |
| 执行步骤 | 预热→开场→核心→任务→转化→总结→分流→关群 |
| 交付物 | 快闪群复盘 |
| 主要指标 | 完成/转化/投诉 |
| 关键风险 | 不关群长期耗损 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“不关群长期耗损”发生，立即暂停自动推进并升级。

## KB-FULL-31EC524E9600｜SOP-061｜打卡群运营

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-061｜打卡群运营
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1672
- 1686
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-061
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 行为改变项目 |
| 必要输入 | 目标、任务、反馈标准 |
| 执行步骤 | 设置可完成任务、提醒、反馈、补救和阶段庆祝；不公开羞辱 |
| 交付物 | 打卡数据 |
| 主要指标 | 完成、改善 |
| 关键风险 | 只追打卡数量 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“只追打卡数量”发生，立即暂停自动推进并升级。

## KB-FULL-5FD671A9CEE0｜SOP-062｜社群冷却与关闭

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-062｜社群冷却与关闭
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1687
- 1701
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-062
- H1
- E1
- 隐私
- 社群
- 版权
- 检索
- 归档
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 价值下降 |
| 必要输入 | 群数据、反馈 |
| 执行步骤 | 调查原因；调整频率/主题；分流；公告归档；保留资料和退出 |
| 交付物 | 关闭记录 |
| 主要指标 | 投诉、迁移率 |
| 关键风险 | 红包续命 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“红包续命”发生，立即暂停自动推进并升级。

## KB-FULL-4780F618B8D1｜SOP-063｜好友推荐活动

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-063｜好友推荐活动
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1702
- 1716
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-063
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 需增长 |
| 必要输入 | 核心价值、奖励、规则 |
| 执行步骤 | 设计真实推荐理由、透明奖励、路径、反作弊和客服；内测 |
| 交付物 | 活动包 |
| 主要指标 | 有效新用户、留存 |
| 关键风险 | 强迫拉人 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“强迫拉人”发生，立即暂停自动推进并升级。

## KB-FULL-4355CD19B5A3｜SOP-064｜群裂变活动

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-064｜群裂变活动
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1717
- 1731
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: blocked_reference
time_sensitive: true
requires_verification: true
risk_level: critical
keywords:
- 风险
- 指标
- SOP-064
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 主题可群化 |
| 必要输入 | 内容、种子、渠道 |
| 执行步骤 | 准备种子与价值；规则；物料；内测；分渠道上线；监控质量 |
| 交付物 | 群裂变报告 |
| 主要指标 | 有效群员、留存 |
| 关键风险 | 水军刷屏 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“水军刷屏”发生，立即暂停自动推进并升级。

## KB-FULL-979D188B5DB1｜SOP-065｜任务型增长

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-065｜任务型增长
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1732
- 1746
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-065
- H1
- E1
- 隐私
- 转化
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 用户愿做任务 |
| 必要输入 | 任务、奖励、产品 |
| 执行步骤 | 任务与产品价值一致；控制步骤；即时反馈；反作弊 |
| 交付物 | 任务活动 |
| 主要指标 | 完成质量、转化 |
| 关键风险 | 纯分享任务 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“纯分享任务”发生，立即暂停自动推进并升级。

## KB-FULL-83A4E3F4946B｜SOP-066｜分销项目

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-066｜分销项目
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1747
- 1761
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-066
- H1
- E1
- 隐私
- 销售
- 版权
- 检索
- 审核
- 定位
- 合规
- 合同
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 产品可分销 |
| 必要输入 | 佣金、合同、规则 |
| 执行步骤 | 审核合规；招募；培训宣传口径；追踪；结算；售后 |
| 交付物 | 分销台账 |
| 主要指标 | 有效销售、退款 |
| 关键风险 | 多层返利/夸大 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“多层返利/夸大”发生，立即暂停自动推进并升级。

## KB-FULL-567B4E681AA6｜SOP-067｜联合营销

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-067｜联合营销
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1762
- 1776
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-067
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 找到合作方 |
| 必要输入 | 受众、资源、目标 |
| 执行步骤 | 核对受众互补、权益、数据、内容、归属和退出；共同审批 |
| 交付物 | 合作方案 |
| 主要指标 | 增量用户、双方满意 |
| 关键风险 | 只换量无价值 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“只换量无价值”发生，立即暂停自动推进并升级。

## KB-FULL-3AA06DC84D44｜SOP-068｜活动内测

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-068｜活动内测
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1777
- 1791
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-068
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 正式活动前 |
| 必要输入 | 完整路径 |
| 执行步骤 | 不同设备/人群走全程；记录耗时、错误、理解、客服和数据 |
| 交付物 | 问题清单 |
| 主要指标 | 关键问题关闭 |
| 关键风险 | 团队自测不找用户 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“团队自测不找用户”发生，立即暂停自动推进并升级。

## KB-FULL-CB44CE76F1E5｜SOP-069｜活动实时监控

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-069｜活动实时监控
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1792
- 1806
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-069
- H1
- E1
- 隐私
- 转化
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 活动上线 |
| 必要输入 | 数据台、规则 |
| 执行步骤 | 监控渠道、步骤转化、成本、作弊、库存、投诉；按预案调整 |
| 交付物 | 运行日志 |
| 主要指标 | 异常响应 |
| 关键风险 | 只盯总人数 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“只盯总人数”发生，立即暂停自动推进并升级。

## KB-FULL-D4A6251DC6D1｜SOP-070｜活动奖品履约

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-070｜活动奖品履约
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1807
- 1821
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-070
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 达到条件 |
| 必要输入 | 名单、规则、库存 |
| 执行步骤 | 验证资格；通知；发放；签收；异常和申诉；数据删除 |
| 交付物 | 履约记录 |
| 主要指标 | 及时率、投诉 |
| 关键风险 | 拖延/规则变更 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“拖延/规则变更”发生，立即暂停自动推进并升级。

## KB-FULL-5D7E78CDC6BC｜SOP-071｜活动复盘

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-071｜活动复盘
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1822
- 1836
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 复盘
- 指标
- SOP-071
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 活动结束 |
| 必要输入 | 目标、数据、反馈 |
| 执行步骤 | 目标—路径—渠道—内容—技术—客服—成本—留存—风险复盘 |
| 交付物 | 复盘、知识卡 |
| 主要指标 | 结论应用 |
| 关键风险 | 只报战果 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“只报战果”发生，立即暂停自动推进并升级。

## KB-FULL-505A0328213D｜SOP-072｜评论线索识别

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-072｜评论线索识别
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1837
- 1851
platforms:
- platform_agnostic
stages:
- risk_compliance
- engagement
- conversion
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 评论
- 线索
- 私信
- 指标
- SOP-072
- H1
- E1
- 需求
- 隐私
- 版权
- 检索
- 定位
- 回复
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 出现意向 |
| 必要输入 | 评论内容、上下文 |
| 执行步骤 | 识别明确需求；公开回复提供价值；邀请自愿进一步沟通；记录来源 |
| 交付物 | 线索记录 |
| 主要指标 | 有效率 |
| 关键风险 | 诱导私信所有人 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“诱导私信所有人”发生，立即暂停自动推进并升级。

## KB-FULL-E23908217A82｜SOP-073｜私信分流

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-073｜私信分流
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1852
- 1866
platforms:
- platform_agnostic
stages:
- risk_compliance
- engagement
- analytics_review
content_type: risk_control
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 私信
- 指标
- SOP-073
- H1
- FAQ
- E1
- 隐私
- 销售
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 收到私信 |
| 必要输入 | 消息、FAQ、用户历史 |
| 执行步骤 | FAQ自动建议；销售、售后、风险分类；高风险人工；保留同意 |
| 交付物 | 分流任务 |
| 主要指标 | 响应和解决 |
| 关键风险 | 机器人误承诺 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“机器人误承诺”发生，立即暂停自动推进并升级。

## KB-FULL-66260646F339｜SOP-074｜线索评分与分配

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-074｜线索评分与分配
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1867
- 1881
platforms:
- platform_agnostic
stages:
- risk_compliance
- conversion
- analytics_review
content_type: platform_rule
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 线索
- 指标
- SOP-074
- H1
- E1
- 隐私
- 版权
- 检索
- 成交
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 线索入库 |
| 必要输入 | 画像、行为、问题 |
| 执行步骤 | 按匹配、强度、时效、预算、权限、风险评分；分配或培育 |
| 交付物 | 线索评分 |
| 主要指标 | 接受率、成交周期 |
| 关键风险 | 歧视性推断 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“歧视性推断”发生，立即暂停自动推进并升级。

## KB-FULL-A465CB734789｜SOP-075｜咨询与报价

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-075｜咨询与报价
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1882
- 1896
platforms:
- platform_agnostic
stages:
- risk_compliance
- conversion
- business_strategy
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- 报价
- SOP-075
- H1
- E1
- 需求
- 隐私
- 线索
- 版权
- 检索
- 定位
- 咨询
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 合格线索 |
| 必要输入 | 诊断、方案、成本 |
| 执行步骤 | 确认需求和范围；书面方案、交付、价格、假设、边界；审批 |
| 交付物 | 报价/方案 |
| 主要指标 | 赢单、毛利 |
| 关键风险 | 低价抢单/模糊范围 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“低价抢单/模糊范围”发生，立即暂停自动推进并升级。

## KB-FULL-3CD77F084CB5｜SOP-076｜销售跟进

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-076｜销售跟进
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1897
- 1911
platforms:
- platform_agnostic
stages:
- risk_compliance
- conversion
- analytics_review
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-076
- H1
- E1
- 隐私
- 销售
- 线索
- 版权
- 检索
- 定位
- 回复
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 未决线索 |
| 必要输入 | 上次沟通、下一步 |
| 执行步骤 | 按约定时间提供相关价值；询问变化；允许明确关闭 |
| 交付物 | 跟进记录 |
| 主要指标 | 回复、关闭质量 |
| 关键风险 | 高频骚扰 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“高频骚扰”发生，立即暂停自动推进并升级。

## KB-FULL-8FE7487B6E50｜SOP-077｜售后与投诉

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-077｜售后与投诉
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1912
- 1926
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-077
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 用户问题 |
| 必要输入 | 订单、承诺、证据 |
| 执行步骤 | 倾听、确认、分级、解决/退款/升级、告知、记录和回写 |
| 交付物 | 工单 |
| 主要指标 | 解决时长、复发 |
| 关键风险 | 删评推责 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“删评推责”发生，立即暂停自动推进并升级。

## KB-FULL-93C86CFFEB46｜SOP-078｜渠道归因

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-078｜渠道归因
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1927
- 1941
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 归因
- 风险
- 指标
- SOP-078
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 多渠道运营 |
| 必要输入 | 渠道码、事件 |
| 执行步骤 | 统一UTM/渠道参数；去重；定义首次/末次/辅助归因；质检 |
| 交付物 | 归因表 |
| 主要指标 | 可归因率 |
| 关键风险 | 用口头来源 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“用口头来源”发生，立即暂停自动推进并升级。

## KB-FULL-EB6C43DE8234｜SOP-079｜周数据复盘

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-079｜周数据复盘
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1942
- 1956
platforms:
- wechat_private
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-079
- H1
- E1
- 隐私
- 销售
- 私域
- 直播
- 版权
- 漏斗
- 检索
- 实验
- 定位
- 复盘
- 发布
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 每周 |
| 必要输入 | 内容、直播、私域、销售 |
| 执行步骤 | 看目标、漏斗、异常、实验和风险；只做3个关键决策 |
| 交付物 | 周报 |
| 主要指标 | 决策关闭率 |
| 关键风险 | 指标堆砌 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“指标堆砌”发生，立即暂停自动推进并升级。

## KB-FULL-E3CDDAE6F49D｜SOP-080｜月度经营复盘

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-080｜月度经营复盘
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1957
- 1971
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-080
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 复盘
- 合规
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 每月 |
| 必要输入 | 收入、内容、客户、成本 |
| 执行步骤 | 业务结果、用户、产品、渠道、资产、组织、合规；调整资源 |
| 交付物 | 月报 |
| 主要指标 | 目标达成、资源效率 |
| 关键风险 | 只看粉丝 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“只看粉丝”发生，立即暂停自动推进并升级。

## KB-FULL-574D5B6B55F1｜SOP-081｜季度战略复盘

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-081｜季度战略复盘
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1972
- 1986
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- account_positioning
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- 定位
- SOP-081
- H1
- E1
- 隐私
- 版权
- 检索
- 复盘
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 每季度 |
| 必要输入 | 三个月数据、市场 |
| 执行步骤 | 重新审视目标、定位、产品、平台、团队；明确开始/停止/继续 |
| 交付物 | 季度决策 |
| 主要指标 | 战略执行 |
| 关键风险 | 惯性延续 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“惯性延续”发生，立即暂停自动推进并升级。

## KB-FULL-9F2A6E2C56C4｜SOP-082｜指标定义治理

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-082｜指标定义治理
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1987
- 2001
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 指标
- 风险
- 业务目标
- SOP-082
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 新指标/口径冲突 |
| 必要输入 | 业务目标、数据源 |
| 执行步骤 | 定义公式、事件、去重、时间窗、责任人；版本管理 |
| 交付物 | 指标字典 |
| 主要指标 | 口径一致率 |
| 关键风险 | 同名不同义 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“同名不同义”发生，立即暂停自动推进并升级。

## KB-FULL-36C7A76FFCB1｜SOP-083｜数据异常处理

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-083｜数据异常处理
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2002
- 2016
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- 发布
- SOP-083
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 指标突变/缺失 |
| 必要输入 | 数据、发布、接口日志 |
| 执行步骤 | 先查采集和口径，再查平台、内容、渠道和业务；记录根因 |
| 交付物 | 异常单 |
| 主要指标 | 恢复时长 |
| 关键风险 | 把采集错误当业务变化 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“把采集错误当业务变化”发生，立即暂停自动推进并升级。

## KB-FULL-69B0B0E901F3｜SOP-084｜内容实验

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-084｜内容实验
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2017
- 2031
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- 实验
- SOP-084
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 需要优化 |
| 必要输入 | 假设、变量、样本 |
| 执行步骤 | 预注册假设；控制变量；跑足周期；分析主指标和护栏；决策 |
| 交付物 | 实验卡 |
| 主要指标 | 有效实验率 |
| 关键风险 | 事后挑数据 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“事后挑数据”发生，立即暂停自动推进并升级。

## KB-FULL-3E734116F81E｜SOP-085｜KPI设计

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-085｜KPI设计
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2032
- 2046
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-085
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 岗位/周期 |
| 必要输入 | 战略、可控事项 |
| 执行步骤 | 平衡产出、质量、业务、学习、系统、护栏；设数据源和权重 |
| 交付物 | 绩效表 |
| 主要指标 | 行为与目标一致 |
| 关键风险 | 只压数量 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“只压数量”发生，立即暂停自动推进并升级。

## KB-FULL-D2CA0B15C417｜SOP-086｜OKR制定

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-086｜OKR制定
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2047
- 2061
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-086
- OKR
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 季度 |
| 必要输入 | 战略重点 |
| 执行步骤 | 一个目标、3—5个可验证KR；明确基线、负责人和检查节奏 |
| 交付物 | OKR |
| 主要指标 | 完成质量 |
| 关键风险 | KR写成任务清单 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“KR写成任务清单”发生，立即暂停自动推进并升级。

## KB-FULL-E8EB483B5D9E｜SOP-087｜内容评审会

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-087｜内容评审会
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2062
- 2076
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- script_copy
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-087
- H1
- E1
- 隐私
- 镜头
- 脚本
- 版权
- 检索
- 定位
- 合规
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 重大/常规内容 |
| 必要输入 | 脚本/成片、证据 |
| 执行步骤 | 按用户、逻辑、证据、品牌、合规、生产评审；反馈具体到句/镜头 |
| 交付物 | 评审记录 |
| 主要指标 | 一次通过、返工 |
| 关键风险 | 审美拍脑袋 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“审美拍脑袋”发生，立即暂停自动推进并升级。

## KB-FULL-FDD372BEECA1｜SOP-088｜版权资产管理

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-088｜版权资产管理
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2077
- 2091
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 版权
- 指标
- SOP-088
- H1
- E1
- 隐私
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 引入素材 |
| 必要输入 | 文件、授权 |
| 执行步骤 | 登记权利人、范围、期限、平台、商用/改编；到期提醒 |
| 交付物 | 版权台账 |
| 主要指标 | 授权完整率 |
| 关键风险 | 网络图片直接用 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“网络图片直接用”发生，立即暂停自动推进并升级。

## KB-FULL-E00CCC86333C｜SOP-089｜账号权限与安全

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-089｜账号权限与安全
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2092
- 2106
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: platform_rule
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-089
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 账号创建/变更 |
| 必要输入 | 账号、人员、设备 |
| 执行步骤 | 企业归属、最小权限、双重验证、设备清单、离职交接、日志 |
| 交付物 | 权限台账 |
| 主要指标 | 异常登录、交接 |
| 关键风险 | 私人手机号独占 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“私人手机号独占”发生，立即暂停自动推进并升级。

## KB-FULL-ED8E6F2FD6AA｜SOP-090｜AI内容标识

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-090｜AI内容标识
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2107
- 2121
platforms:
- platform_agnostic
stages:
- risk_compliance
- publishing_distribution
- analytics_review
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- 发布
- SOP-090
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 合规
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 使用生成式AI |
| 必要输入 | 生成内容、工具记录 |
| 执行步骤 | 识别是否需显式/隐式标识；保留生成和编辑记录；发布前检查 |
| 交付物 | AI使用记录 |
| 主要指标 | 标识合规率 |
| 关键风险 | 删除平台/工具标识 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“删除平台/工具标识”发生，立即暂停自动推进并升级。

## KB-FULL-80D6FF7272A3｜SOP-091｜个人信息合规

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-091｜个人信息合规
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2122
- 2136
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: platform_rule
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-091
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 合规
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 采集用户数据 |
| 必要输入 | 目的、字段、渠道 |
| 执行步骤 | 最小必要、告知同意、权限、保留、删除、导出和事件响应 |
| 交付物 | 数据处理记录 |
| 主要指标 | 超范围字段、请求处理 |
| 关键风险 | 买卖名单 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“买卖名单”发生，立即暂停自动推进并升级。

## KB-FULL-604BF089E2D3｜SOP-092｜敏感行业双审

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-092｜敏感行业双审
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2137
- 2151
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: risk_control
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-092
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 合规
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 高风险领域 |
| 必要输入 | 内容、资质、证据 |
| 执行步骤 | 专业专家审事实，合规审表达和资质；记录签字；必要时不上线 |
| 交付物 | 双审记录 |
| 主要指标 | 错误/违规 |
| 关键风险 | 运营人员独立定稿 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“运营人员独立定稿”发生，立即暂停自动推进并升级。

## KB-FULL-622A96B46AD4｜SOP-093｜舆情与危机响应

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-093｜舆情与危机响应
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2152
- 2166
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- 危机
- SOP-093
- H1
- E1
- 隐私
- 舆情
- 版权
- 检索
- 定位
- 复盘
- 发布
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 负面事件 |
| 必要输入 | 事实、影响、平台 |
| 执行步骤 | 分级、暂停、核实、统一口径、回应、补救、监控、复盘 |
| 交付物 | 事件报告 |
| 主要指标 | 响应时长、恢复 |
| 关键风险 | 删帖掩盖 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“删帖掩盖”发生，立即暂停自动推进并升级。

## KB-FULL-455BDCA87D7E｜SOP-094｜RAG知识入库

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-094｜RAG知识入库
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2167
- 2181
platforms:
- platform_agnostic
stages:
- risk_compliance
- knowledge_governance
- publishing_distribution
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 检索
- 指标
- 发布
- rag
- SOP-094
- H1
- E1
- 隐私
- 版权
- 定位
- 危机
- 切片
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 新SOP/案例/规则 |
| 必要输入 | 文档、来源、批准 |
| 执行步骤 | 去重、切片、元数据、时效、风险、审阅、发布 |
| 交付物 | 知识条目 |
| 主要指标 | 检索命中、过期率 |
| 关键风险 | 无来源入库 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“无来源入库”发生，立即暂停自动推进并升级。

## KB-FULL-8796651D3EE4｜SOP-095｜平台规则更新

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-095｜平台规则更新
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2182
- 2196
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- publishing_distribution
content_type: platform_rule
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- SOP-095
- H1
- E1
- 隐私
- 版权
- 检索
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 月度/规则变化 |
| 必要输入 | 官方来源 |
| 执行步骤 | 抓取/人工核验；比对旧知识；评估影响；更新SOP和提醒 |
| 交付物 | 变更记录 |
| 主要指标 | 更新时效 |
| 关键风险 | 引用自媒体二手规则 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“引用自媒体二手规则”发生，立即暂停自动推进并升级。

## KB-FULL-21A135C3CE89｜SOP-096｜Agent提示词变更

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-096｜Agent提示词变更
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2197
- 2211
platforms:
- platform_agnostic
stages:
- risk_compliance
- knowledge_governance
- analytics_review
content_type: agent_protocol
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- agent
- 检索
- 指标
- 定位
- SOP-096
- H1
- E1
- 隐私
- 版权
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 质量问题 |
| 必要输入 | 运行日志、失败样本 |
| 执行步骤 | 定位是检索/指令/模型/数据问题；版本化修改；回归测试 |
| 交付物 | Prompt版本 |
| 主要指标 | 质量提升、回归 |
| 关键风险 | 直接覆盖无记录 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“直接覆盖无记录”发生，立即暂停自动推进并升级。

## KB-FULL-85C79183C1A5｜SOP-097｜自动化工作流上线

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-097｜自动化工作流上线
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2212
- 2226
platforms:
- platform_agnostic
stages:
- risk_compliance
- automation_workflow
- publishing_distribution
content_type: platform_rule
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 自动化
- 发布
- 指标
- 工作流
- SOP-097
- H1
- E1
- 隐私
- 重试
- 版权
- 检索
- 幂等
- 定位
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 新自动化 |
| 必要输入 | 流程、权限、接口 |
| 执行步骤 | 沙箱测试、幂等、重试、日志、人工闸门、回滚和告警 |
| 交付物 | 上线清单 |
| 主要指标 | 成功率、误操作 |
| 关键风险 | 无人工闸门自动发布 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“无人工闸门自动发布”发生，立即暂停自动推进并升级。

## KB-FULL-8F76A0A1C02A｜SOP-098｜自动回复审核

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-098｜自动回复审核
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2227
- 2241
platforms:
- platform_agnostic
stages:
- risk_compliance
- engagement
- analytics_review
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- 回复
- 自动化
- SOP-098
- H1
- E1
- 隐私
- 评论
- 私信
- 版权
- 检索
- 审核
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 评论/私信自动化 |
| 必要输入 | 分类、模板 |
| 执行步骤 | 低风险FAQ可自动；不确定、敏感、情绪和交易转人工；抽检 |
| 交付物 | 回复日志 |
| 主要指标 | 误答率、升级率 |
| 关键风险 | 全自动客服 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“全自动客服”发生，立即暂停自动推进并升级。

## KB-FULL-75380BD51EDE｜SOP-099｜90天账号孵化

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-099｜90天账号孵化
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2242
- 2256
platforms:
- platform_agnostic
stages:
- risk_compliance
- paid_growth
- matrix_scaling
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 矩阵
- 指标
- 投流
- 定位
- SOP-099
- H1
- E1
- 隐私
- 版权
- 检索
- 栏目
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 新账号 |
| 必要输入 | 定位、内容、资源 |
| 执行步骤 | 0—14准备；15—30测试；31—60栏目与承接；61—90放大和复用 |
| 交付物 | 90天计划 |
| 主要指标 | 里程碑 |
| 关键风险 | 急于矩阵投流 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“急于矩阵投流”发生，立即暂停自动推进并升级。

## KB-FULL-2DC653BBF0CE｜SOP-100｜180天运营系统成熟化

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-100｜180天运营系统成熟化
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2257
- 2271
platforms:
- wechat_private
stages:
- risk_compliance
- matrix_scaling
- knowledge_governance
content_type: schema
evidence_labels:
- E1
- F1
- H1
- O1
status: historical_reference
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 指标
- 规模化
- 自动化
- rag
- SOP-100
- H1
- E1
- 隐私
- 私域
- 矩阵
- 直播
- 版权
- 检索
- 定位
- 发布
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 完成首90天 |
| 必要输入 | 数据、流程、团队 |
| 执行步骤 | 91—120私域/直播；121—150矩阵/自动化；151—180RAG、治理和规模化 |
| 交付物 | 成熟度报告 |
| 主要指标 | 稳定产出、业务与风险 |
| 关键风险 | 只扩规模不补系统 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“只扩规模不补系统”发生，立即暂停自动推进并升级。

## KB-FULL-5429BE936567｜DIAG-004｜线索多但无效

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-004｜线索多但无效
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2295
- 2301
platforms:
- platform_agnostic
stages:
- risk_compliance
- conversion
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- DIAG-004
- 线索
- 禁止
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：检查诱饵与产品不一致、门槛过低、识别和标签缺失；优化引流说明、资格问题和分流。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-CD7D2086FE17｜DIAG-006｜企微添加多但流失快

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-006｜企微添加多但流失快
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2309
- 2315
platforms:
- wechat_private
stages:
- risk_compliance
- private_domain_crm
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- DIAG-006
- 禁止
- 企微
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：用户预期与欢迎内容不符、频率过高、价值不足；回看来源承诺，重做七日激活和退出机制。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-EC06F11613CD｜DIAG-007｜社群消息多但转化低

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-007｜社群消息多但转化低
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2316
- 2322
platforms:
- platform_agnostic
stages:
- risk_compliance
- private_domain_crm
- conversion
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- DIAG-007
- 转化
- 禁止
- 社群
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：消息量不等于价值；检查内容是否与任务相关、是否缺少行动和反馈、是否过度刷屏。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-7008B334D522｜DIAG-008｜社群持续冷淡

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-008｜社群持续冷淡
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2323
- 2329
platforms:
- platform_agnostic
stages:
- risk_compliance
- private_domain_crm
- interview_shooting
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- DIAG-008
- 访谈
- 禁止
- 社群
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：人群混杂、目标不清、周期过长或主持缺席；访谈成员，重设主题、分层或关闭。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-D6E6386A9711｜DIAG-010｜直播停留高成交低

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-010｜直播停留高成交低
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2337
- 2343
platforms:
- platform_agnostic
stages:
- risk_compliance
- live_streaming
- conversion
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: true
requires_verification: true
risk_level: critical
keywords:
- DIAG-010
- 禁止
- 直播
- 成交
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：可能产品不匹配、证据不足、价格/权益、购买路径或售后不清；分析商品点击和异议。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-B98AA25F4A2A｜DIAG-016｜完播不错但分享收藏低

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-016｜完播不错但分享收藏低
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2379
- 2385
platforms:
- platform_agnostic
stages:
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- DIAG-016
- 禁止
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：内容可能顺畅但无可复用价值；增加清单、模板、机制或强关联案例，不机械索要收藏。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-6764DE175AFF｜DIAG-018｜投放后自然数据变差

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-018｜投放后自然数据变差
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2393
- 2399
platforms:
- platform_agnostic
stages:
- risk_compliance
- paid_growth
- engagement
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- DIAG-018
- 评论
- 禁止
- 投放
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：检查素材受众和目标、频控、评论质量与承接；不把不同流量直接混合比较。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-9C37598B2667｜DIAG-020｜账号违规或推荐异常

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-020｜账号违规或推荐异常
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2407
- 2413
platforms:
- platform_agnostic
stages:
- risk_compliance
- publishing_distribution
- paid_growth
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- DIAG-020
- 风险
- 禁止
- 版权
- 广告
- 发布
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：立即停止批量发布和高风险操作，查官方通知、版权、AI标识、广告、账号安全；不要相信“养号修复”。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-FC39711F5B56｜DIAG-021｜活动人数高留存低

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-021｜活动人数高留存低
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2414
- 2420
platforms:
- platform_agnostic
stages:
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- DIAG-021
- 禁止
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：奖励大于核心价值，用户任务与产品无关；把增长质量纳入目标，优化入场说明和后续激活。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-2FAAF6A89291｜DIAG-022｜裂变成本失控

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-022｜裂变成本失控
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2421
- 2427
platforms:
- platform_agnostic
stages:
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- DIAG-022
- 禁止
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：奖励、渠道或作弊导致边际成本上升；分渠道监控、设置预算和停止条件。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-05B22DD56EF3｜DIAG-023｜用户投诉被骚扰

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-023｜用户投诉被骚扰
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2428
- 2434
platforms:
- platform_agnostic
stages:
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- DIAG-023
- 禁止
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：触达未获同意、频次过高或退订无效；立即停止、处理请求、审计数据来源。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-E27B03101594｜DIAG-024｜内容出现事实错误

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-024｜内容出现事实错误
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2435
- 2441
platforms:
- platform_agnostic
stages:
- risk_compliance
- knowledge_governance
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- 知识库
- DIAG-024
- 禁止
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：暂停传播、保存版本、核实、公开更正、联系受影响者并更新知识库。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-992FE18503CE｜DIAG-025｜AI输出风格同质化

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-025｜AI输出风格同质化
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2442
- 2448
platforms:
- platform_agnostic
stages:
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- DIAG-025
- 禁止
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：缺少真实素材、观点和品牌语料；提高人类输入，建立反例和编辑规则。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-DFC6BFAC6F56｜DIAG-026｜Agent频繁引用旧规则

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-026｜Agent频繁引用旧规则
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2449
- 2455
platforms:
- platform_agnostic
stages:
- risk_compliance
- knowledge_governance
- automation_workflow
content_type: risk_control
evidence_labels:
- O1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- agent
- DIAG-026
- 禁止
- 检索
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：元数据缺有效期、检索优先级错误；提高O1优先，设置过期过滤和核验提示。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-AC20EECF948B｜DIAG-027｜自动发布失败

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-027｜自动发布失败
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2456
- 2462
platforms:
- platform_agnostic
stages:
- risk_compliance
- publishing_distribution
- automation_workflow
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: true
requires_verification: true
risk_level: critical
keywords:
- 发布
- DIAG-027
- 重试
- 禁止
- 幂等
- 审核
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：检查授权、接口权限、文件要求、审核状态、幂等和重试；降级为人工确认发布包。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-A5353069E539｜DIAG-029｜团队只追爆款

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-029｜团队只追爆款
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2470
- 2476
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- DIAG-029
- 禁止
- 指标
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：绩效和会议只奖励播放；加入业务、质量、资产、学习和护栏指标。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-59E5ECE7CCC4｜DIAG-030｜客户频繁临时改稿

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-030｜客户频繁临时改稿
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2477
- 2483
platforms:
- platform_agnostic
stages:
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- DIAG-030
- 禁止
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：启动范围、审批和变更机制缺失；引入变更单和额外成本/延期确认。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-8F426BF5312B｜DIAG-033｜内容素材版权不清

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-033｜内容素材版权不清
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2498
- 2504
platforms:
- platform_agnostic
stages:
- risk_compliance
- publishing_distribution
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- DIAG-033
- 禁止
- 版权
- 发布
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：无法证明授权则不发布；替换自有、正版或明确许可素材并补台账。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-DC776CA12392｜DIAG-034｜评论区出现舆情

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-034｜评论区出现舆情
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2505
- 2511
platforms:
- platform_agnostic
stages:
- risk_compliance
- engagement
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- 风险
- DIAG-034
- 评论
- 舆情
- 禁止
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：分类事实质疑、服务投诉、攻击和公共风险；合理质疑公开回应，高风险统一升级。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-062656D7B7E9｜DIAG-035｜月报很长但无决策

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-035｜月报很长但无决策
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2512
- 2518
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- DIAG-035
- 禁止
- 指标
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：删除装饰指标，每次只输出关键变化、原因假设、3个决策、负责人和期限。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-D9C64E4EA286｜DIAG-037｜账号长期只靠一个IP

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-037｜账号长期只靠一个IP
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2526
- 2532
platforms:
- platform_agnostic
stages:
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- DIAG-037
- 禁止
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：知识和客户关系集中于个人；建立品牌号、案例库、多人出镜和资产授权。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-716E9C72A74B｜DIAG-038｜平台规则变化后SOP未更新

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-038｜平台规则变化后SOP未更新
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2533
- 2539
platforms:
- platform_agnostic
stages:
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- DIAG-038
- 禁止
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：设月度官方规则审计、变更影响分析和版本提醒。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-C1F8656E11BA｜DIAG-039｜员工离职导致账号失控

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-039｜员工离职导致账号失控
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2540
- 2546
platforms:
- platform_agnostic
stages:
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: true
requires_verification: true
risk_level: critical
keywords:
- DIAG-039
- 禁止
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：账号、手机号、邮箱和双重验证归属不清；立即执行权限与资产交接。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-A5A9B732052D｜DIAG-040｜自动客服引发矛盾

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-040｜自动客服引发矛盾
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2547
- 2553
platforms:
- platform_agnostic
stages:
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- DIAG-040
- 禁止
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：模型未识别情绪和责任；暂停自动发送，人工道歉解决并增加升级规则。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-053BEFA5A8AE｜事件/危机单

```yaml
title_path:
- 22. 核心表单、字段与数据字典
- 事件/危机单
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2646
- 2651
platforms:
- platform_agnostic
stages:
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 危机
is_reusable_template: false
```

字段：`incident_id`, `type`, `severity`, `detected_at`, `content_accounts`, `facts`, `impact`, `actions`, `owner`, `legal_review`, `public_response`, `resolution`, `root_cause`, `preventive_action`。

填写规则：每个字段有定义和数据类型；不得用“其他”“差不多”“看情况”替代关键信息；涉及用户、事实、价格、授权和平台ID时保留原始证据；状态和负责人不能为空；过期字段设置复核日期。

## KB-FULL-6F0E94BACDD7｜24.1 抖音

```yaml
title_path:
- 24. 当前官方平台与法规补充（2026-07核验）
- 24.1 抖音
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2676
- 2683
platforms:
- douyin
stages:
- risk_compliance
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
- 审核
- 发布
- 发布时间
- 流量池
- 风险
- 评论
- 抖音
- 合规
- 互动
is_reusable_template: false
```

- 创作者中心：授权管理、内容管理、互动管理和数据管理。
- 开放平台内容发布：经审核的应用、用户授权、明确感知；内容仍走平台审核。
- 官方视频数据：授权后读取点赞、分享、评论、粉丝等统计。
- 文件与水印：具体格式、大小和时长以发布/上传接口文档为准；不合规品牌水印可能触发审核和推荐风险。
- 结论：旧表中的固定文件大小、发布时间、养号和流量池阈值不得硬编码。

## KB-FULL-CF313456869D｜24.6 官方来源登记

```yaml
title_path:
- 24. 当前官方平台与法规补充（2026-07核验）
- 24.6 官方来源登记
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2700
- 2713
platforms:
- douyin
stages:
- risk_compliance
- automation_workflow
content_type: platform_rule
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- douyin
- api
- 审核
is_reusable_template: false
```

- https://creator.douyin.com/
- https://open.douyin.com/platform/resource/docs/ability/content-management/douyin-publish-solution
- https://open.douyin.com/platform/resource/docs/ability/open-data/video-data-solution
- https://open.douyin.com/platform/resource/docs/openapi/video-management/douyin/create/upload/
- https://creator.xiaohongshu.com/
- https://www.cac.gov.cn/2025-03/14/c_1743654684782215.htm
- https://www.cac.gov.cn/2025-03/14/c_1743654685899683.htm
- https://www.cac.gov.cn/2021-08/20/c_1631050028355286.htm
- https://std.samr.gov.cn/

资料管理员每月至少核验一次平台规则；发生平台通知、接口错误、审核变化或监管更新时立即核验。

## KB-FULL-9B78CF21E3CE｜16. WF-011｜事实、引用与合规质检

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 16. WF-011｜事实、引用与合规质检
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4193
- 4200
platforms:
- platform_agnostic
stages:
- risk_compliance
- automation_workflow
- publishing_distribution
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- agent
- 风险
- 业务目标
- 自动化
- 工作流
- WF-011
- 隐私
- 版权
- 合规
- 发布
is_reusable_template: false
```

**业务目标：**在发布前发现事实错误、过时规则、隐私、版权、夸张承诺和平台风险。

**触发器：**内容草稿完成；重大修改后。

**输入对象：**内容版本；证据映射；平台；行业风险表；授权记录。

## KB-FULL-692DF58CE974｜16.1 逐步实施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 16.1 逐步实施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4201
- 4213
platforms:
- platform_agnostic
stages:
- risk_compliance
- automation_workflow
- business_strategy
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- agent
- 自动化
- 工作流
- api
- 隐私
- 版权
- 审核
- 商业
is_reusable_template: false
```

1. 抽取所有事实主张、数字、日期、人物和产品能力。
2. 逐条匹配证据ID与核验日期。
3. 标记只有单一非官方来源的内容。
4. 检查是否把案例经验写成普遍规律。
5. 检查隐私、肖像、客户名、商业秘密和版权。
6. 检查行业禁用表达与平台规则。
7. 识别模型可能虚构的工具功能、价格和API权限。
8. 生成风险分级和具体修改建议。
9. 低风险自动修格式，中高风险人工处理。
10. 通过后锁定证据快照和审核人。

## KB-FULL-F5CB76992071｜19.1 逐步实施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 19.1 逐步实施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4398
- 4410
platforms:
- platform_agnostic
stages:
- risk_compliance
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
- 风险
- 审核
- 发布时间
- 自动化
- 工作流
- 发布
is_reusable_template: false
```

1. 查询异步处理状态和审核状态。
2. 对比计划发布时间和实际公开时间。
3. 检测账号授权剩余有效期。
4. 检测连续失败、数据为零、异常删除或不可见。
5. 按错误类别生成处理建议。
6. 平台风险信号只做提醒，不尝试规避审核。
7. 自动暂停可能导致重复或扩大风险的队列。
8. 通知负责人并附请求快照。
9. 修复后从安全节点恢复。
10. 每日生成账号健康摘要。

## KB-FULL-2FE748DCBD47｜20.1 逐步实施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 20.1 逐步实施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4464
- 4476
platforms:
- platform_agnostic
stages:
- risk_compliance
- engagement
- automation_workflow
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- agent
- 隐私
- 回复
- 自动化
- 工作流
- 风险
- 评论
- 线索
- 检索
is_reusable_template: false
```

1. 对评论做垃圾、赞同、问题、异议、购买、投诉、风险分类。
2. 检索关联内容和FAQ，避免答非所问。
3. 生成不超过2个回复草稿。
4. 优先使用具体、短、有人味的表达。
5. 购买意向创建线索但不公开索取隐私。
6. 负面异议先承认问题再提供事实，不争辩。
7. 投诉、法律、隐私和攻击性内容转人工。
8. 普通问题可由人工批量确认。
9. 记录最终回复与修改差异。
10. 将新问题回写FAQ候选。

## KB-FULL-351056475514｜35. WF-030｜危机、投诉与人工接管

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 35. WF-030｜危机、投诉与人工接管
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5451
- 5458
platforms:
- platform_agnostic
stages:
- risk_compliance
- automation_workflow
- engagement
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- 自动化
- agent
- 风险
- 隐私
- 业务目标
- 工作流
- WF-030
- 评论
- 舆情
- 发布
- 危机
is_reusable_template: false
```

**业务目标：**在出现舆情、错误发布、隐私泄露、账号风险或重大客户投诉时快速停止自动化并建立事实时间线。

**触发器：**高风险评论、媒体关注、隐私事件、错误内容、负责人手动触发。

**输入对象：**事件；相关内容；日志；证据；联系人；预案。

## KB-FULL-D96F9ABDD274｜36.2 抖音

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 36.2 抖音
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5556
- 5569
platforms:
- douyin
stages:
- risk_compliance
- publishing_distribution
- automation_workflow
content_type: platform_rule
evidence_labels:
- W1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 发布
- 自动化
- 审核
- agent
- 抖音
- 工作流
- W1
- P0-P2
- 线索
- 直播
- 热点
- 标题
- 文案
- 图文
- 合规
is_reusable_template: false
```

**适合场景：**短视频、图文、直播与线索。

**推荐自动化等级：**P0-P2。

**官方能力与接入策略：**抖音开放平台提供内容发布方案，但权限与应用场景、审核、授权有关；按官方能力申请，未获授权时使用人工发布包。

**发布输入：**视频/图片、标题、话题、公开范围、锚点、授权用户。

**技术实施：**媒体格式和大小检查；避免不合规品牌水印；保存上传、创建与审核状态；失败不重复创建。

**运营实施：**官方文档指出内容发布需遵守审核逻辑，并对媒体格式、水印等有要求。[W1] 运营上保留人工选择音乐、热点和最终文案的空间。

## KB-FULL-16EC8808FAA6｜37.8 A-07｜质检Agent

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 37.8 A-07｜质检Agent
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 6037
- 6046
platforms:
- platform_agnostic
stages:
- risk_compliance
- automation_workflow
- title_hook
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- agent
- 风险
- 自动化
- 工作流
- A-07
- 隐私
- 版权
- 标题
- 合规
is_reusable_template: false
```

**使命：**检查事实、证据、时效、隐私、版权、合规和标题兑现。

**输入：**内容；证据；平台。

**输出：**风险清单；修改建议；是否阻断。

**边界：**高风险必须阻断；不能自行批准。

## KB-FULL-AEB3E977331A｜14:00 生产与审核

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 14:00 生产与审核
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 7735
- 7740
platforms:
- platform_agnostic
stages:
- risk_compliance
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
- 审核
- 自动化
- 工作流
- 拍摄
- 合规
- 剪辑
is_reusable_template: false
```

- 拍摄、剪辑、平台适配；
- 事实、合规和品牌审核；
- 修订和版本锁定。

## KB-FULL-B2FBAAC50A26｜28. 最终使用协议

```yaml
title_path:
- 28. 最终使用协议
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20284
- 20297
platforms:
- platform_agnostic
stages:
- risk_compliance
- publishing_distribution
- knowledge_governance
content_type: risk_control
evidence_labels:
- D1
status: blocked_reference
time_sensitive: true
requires_verification: true
risk_level: critical
keywords:
- agent
- 发布时间
- 业务目标
- 知识库
- 转化
- 版权
- 检索
- 广告
- 复盘
- 发布
- 危机
- d1
is_reusable_template: false
```

1. 任何运营方案先确定业务目标、用户、平台、阶段和承接，不从模板字段直接开始。
2. 任何具体平台规则、接口、文件规格和限制，优先检索当前官方来源。
3. 任何历史阈值、所谓爆款公式和发布时间均为假设，必须用账号自身数据验证。
4. 任何涉及用户个人信息、价格、退款、专业建议、广告、版权、AI生成内容和危机的动作必须有人在回路。
5. 任何增长活动同时看有效用户、留存、转化、成本、投诉和品牌，不只看人数。
6. 任何内容和活动结束后必须产生结构化复盘、失败原因和知识回写。
7. Agent不得执行D1行为；对来源不足、过期或冲突的知识，应明确不确定并提出核验。
8. 本知识库是运营决策支持系统，不替代平台实时规则、法律意见、专业医疗/金融/法律判断或企业最终审批。

## KB-FULL-13A493845A3F｜31.4 成交主张四问

```yaml
title_path:
- 31. 创始人IP全域操盘系统
- 31.4 成交主张四问
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20604
- 20614
platforms:
- platform_agnostic
stages:
- risk_compliance
- conversion
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 禁止
- 成交
is_reusable_template: false
```

补充材料提出“什么人需要购买、为什么要买、为什么找我、为什么现在买”。标准化为：

| 问题 | 需要的证据 |
| --- | --- |
| 谁需要 | 用户任务、场景、损失、触发条件 |
| 为什么买 | 当前方案不足、产品机制、可验证价值 |
| 为什么找你 | 经历、案例、方法、资质、可信关系 |
| 为什么现在 | 真实时间窗口、容量、成本或任务节点；禁止虚假稀缺 |

## KB-FULL-DA8E8AF9C226｜35.5 生命周期下一最佳动作

```yaml
title_path:
- 35. CRM会员、积分、成长值与AARRR运营
- 35.5 生命周期下一最佳动作
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21233
- 21247
platforms:
- platform_agnostic
stages:
- risk_compliance
- private_domain_crm
- automation_workflow
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- crm
- 风险
is_reusable_template: false
```

Agent根据`segment + recent_behavior + product_cycle + risk + consent`生成下一动作：

- 新用户：帮助完成首次价值行为
- 潜在客户：补充决策证据
- 首购：使用和交付
- 复购窗口：提醒和个性化推荐
- 高价值：专属服务与共创
- 流失风险：诊断原因
- 退款/投诉：问题解决
- 推荐者：感谢、权益和透明合作

---

## KB-FULL-7BB5A9D1EB44｜37.3 活动机制选择

```yaml
title_path:
- 37. 营销活动工厂：从节日模板到可复用活动架构
- 37.3 活动机制选择
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21375
- 21389
platforms:
- platform_agnostic
stages:
- risk_compliance
- user_research
- conversion
content_type: template
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- UGC
- 风险
- 需求
- 转化
- 审核
is_reusable_template: false
```

| 机制 | 适合任务 | 主要风险 |
| --- | --- | --- |
| 预约/报名 | 收集明确兴趣 | 无效报名、信息过度收集 |
| 任务挑战 | 教育、健身、打卡 | 为完成任务而刷行为 |
| 内容共创 | 品牌关系、UGC | 授权、审核和激励 |
| 抽奖 | 扩大参与 | 羊毛党、规则和奖品履约 |
| 拼团/同行 | 社交购买 | 虚假拼团、退款复杂 |
| 换购/优惠 | 促销和客单 | 利润、库存和价格认知 |
| 体验课/试用 | 验证需求 | 交付质量和后续骚扰 |
| 线下打卡 | 到店和场景传播 | 安全、现场承载和肖像 |
| 异业合作 | 新渠道 | 用户匹配、数据和责任 |
| 快闪群 | 集中说明和转化 | 过度营销、服务不足 |

## KB-FULL-BC9000A301EE｜10. 奥运/健身

```yaml
title_path:
- 37. 营销活动工厂：从节日模板到可复用活动架构
- 37.4 十五类案例模型
- 10. 奥运/健身
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21438
- 21442
platforms:
- platform_agnostic
stages:
- risk_compliance
- topic_planning
content_type: template
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- 风险
- 版权
- 热点
is_reusable_template: false
```

路径：热点→挑战→打卡→课程/会员→长期训练。
重点：体育版权、健康风险和效果承诺。

## KB-FULL-E5471AC9AC52｜12. 药店私域

```yaml
title_path:
- 37. 营销活动工厂：从节日模板到可复用活动架构
- 37.4 十五类案例模型
- 12. 药店私域
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21448
- 21452
platforms:
- wechat_private
stages:
- risk_compliance
- private_domain_crm
- paid_growth
content_type: template
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- 隐私
- 私域
- 广告
is_reusable_template: false
```

路径：会员→用药/健康服务→复购提醒→门店→专业人员。
重点：药品广告、隐私、专业资质和不能替代诊疗。

## KB-FULL-91BCE99F2D35｜14. 医美异业合作

```yaml
title_path:
- 37. 营销活动工厂：从节日模板到可复用活动架构
- 37.4 十五类案例模型
- 14. 医美异业合作
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21458
- 21462
platforms:
- platform_agnostic
stages:
- risk_compliance
- paid_growth
- conversion
content_type: template
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- 风险
- 隐私
- 广告
- 咨询
is_reusable_template: false
```

路径：口腔/医美科普→线下筛查→咨询→服务。
重点：医疗广告、资质、风险告知和隐私；需要高等级审批。

## KB-FULL-5AB2B4F362B7｜37.5 活动预算与效果

```yaml
title_path:
- 37. 营销活动工厂：从节日模板到可复用活动架构
- 37.5 活动预算与效果
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21468
- 21488
platforms:
- platform_agnostic
stages:
- risk_compliance
- conversion
- asset_management
content_type: template
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 风险
- 内容资产
- 销售
- 归因
is_reusable_template: false
```

活动预算必须区分：

- 固定成本：策划、设计、开发、场地、设备
- 可变成本：奖品、物流、优惠、佣金、客服
- 媒介成本
- 工具成本
- 人力成本
- 税费
- 风险预留
- 售后和退款

效果评价：

`增量贡献利润 + 新增用户未来价值 + 品牌/内容资产价值 - 全部活动成本 - 风险损失`

不能把自然销售全部归因于活动。

---

## KB-FULL-C01CD9FE9C93｜38.3 渠道质量

```yaml
title_path:
- 38. 经营数据：ROI、LTV、利润与预算决策
- 38.3 渠道质量
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21522
- 21539
platforms:
- platform_agnostic
stages:
- risk_compliance
- paid_growth
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- roi
- ROI
- LTV
- CAC
- 禁止
is_reusable_template: false
```

比较渠道时统一窗口：

- 获客数量
- CAC
- 激活
- 留存
- 首购
- 复购
- 退款
- 毛利
- LTV
- 回本周期
- 用户投诉和服务成本

低CAC渠道可能带来低质量用户；高CAC渠道可能有更高LTV。禁止只按表面获客成本分配预算。

## KB-FULL-1123F22041FD｜39.1 五类指标

```yaml
title_path:
- 39. 团队、绩效与双轨管理
- 39.1 五类指标
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21571
- 21578
platforms:
- platform_agnostic
stages:
- risk_compliance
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
- 自动化
- 风险
- 隐私
- 线索
- 版权
- 指标
- 成交
- 复盘
is_reusable_template: false
```

1. **业务结果**：有效线索、成交、贡献利润、复购和LTV。
2. **用户价值**：响应、解决、满意、交付和留存。
3. **过程质量**：按时、一次通过、数据完整、标签准确和素材质量。
4. **系统贡献**：模板、自动化、复盘、知识回写和跨岗协作。
5. **风险护栏**：违规、投诉、虚假承诺、隐私、版权和严重错误。

## KB-FULL-17E3C44B07BD｜投放

```yaml
title_path:
- 39. 团队、绩效与双轨管理
- 39.2 岗位差异
- 投放
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21617
- 21625
platforms:
- platform_agnostic
stages:
- risk_compliance
- paid_growth
- asset_management
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 风险
- 投放
- 实验
- 命名
is_reusable_template: false
```

- 数据和命名规范
- 实验质量
- 有效成本
- 贡献利润
- 素材洞察
- 风险控制

## KB-FULL-C46F273E230D｜40.2 年度营销日历

```yaml
title_path:
- 40. 公众号、月报与年度内容经营
- 40.2 年度营销日历
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21672
- 21687
platforms:
- wechat_mp
stages:
- risk_compliance
- publishing_distribution
- business_strategy
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- 公众号
- 风险
- 商业
- 发布
is_reusable_template: false
```

营销日历是机会库，不是强制发布表。每个节点通过：

- 用户相关性
- 品牌相关性
- 产品相关性
- 内容新意
- 制作和交付能力
- 风险
- 商业价值

评分后决定做、轻做或不做。跨境日历还需核对国家、文化、时区、语言、当地法律和节日准确性。

---

## KB-FULL-3F975F50D72C｜SUP-003｜大事件Go/No-Go评审

```yaml
title_path:
- 42. 增补材料衍生的50套高颗粒度SOP卡
- SUP-003｜大事件Go/No-Go评审
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21821
- 21842
platforms:
- platform_agnostic
stages:
- risk_compliance
- paid_growth
- live_streaming
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 风险
- agent
- SUP-003
- PMO
- 评论
- 直播
- 放量
- 指标
- 投放
- 合规
- 发布
- 危机
- 主播
is_reusable_template: false
```

- **知识域**：PMO
- **触发条件**：产品发布、价格变化、首播、大促、投放放量、线下活动或高风险内容上线前。
- **必要输入**：项目状态、规则、物料、预算、库存、客服、技术、合规与应急方案。
- **执行步骤**：

1. 逐项确认前置里程碑是否完成并附证据。
2. 验证页面、支付、活码、表单、客服、物流和数据链路。
3. 抽样检查价格、库存、承诺、素材授权和用户信息处理。
4. 执行桌面演练：流量突增、库存不足、支付失败、评论危机、主播缺席。
5. 记录未通过项、负责人和最晚修复时间。
6. 只有最终负责者A可以做Go/No-Go决定。
7. 上线后设置首小时和首日观察点。

- **交付物**：评审表、上线决定、风险台账、应急通讯树。
- **指标**：上线故障率、首日重大异常数、未完成项带病上线率。
- **关键风险**：会议只报喜；未做真实联调；没有回滚方案。
- **来源**：02-运营项目落地模板-大事件.xlsx；直播短视频项目推进计划（图）.pdf
- **Agent执行要求**：输出时必须附项目、平台、用户阶段、负责人、截止时间、数据口径、人工闸门和回写位置；未取得必要输入时不得自行补造。

## KB-FULL-411F0C02B236｜SUP-005｜四层排期与关键路径

```yaml
title_path:
- 42. 增补材料衍生的50套高颗粒度SOP卡
- SUP-005｜四层排期与关键路径
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21865
- 21886
platforms:
- platform_agnostic
stages:
- risk_compliance
- publishing_distribution
- private_domain_crm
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
- 审核
- SUP-005
- PMO
- 社群
- 直播
- 指标
- 发布
is_reusable_template: false
```

- **知识域**：PMO
- **触发条件**：项目立项后。
- **必要输入**：里程碑、任务、依赖、人员、交付物和上线日期。
- **执行步骤**：

1. 先排业务阶段，再排可做决策的里程碑。
2. 把普通任务挂到里程碑，写清输入、输出、审核和依赖。
3. 识别招聘、供应链、设备、页面、支付、审核等关键路径。
4. 为外部依赖和高风险任务设置缓冲。
5. 将发布、直播、社群和数据快照落到执行日历。
6. 每日更新阻塞，周度重新评估关键路径。
7. 变更上线日期时同步修改所有依赖和通知对象。

- **交付物**：总排期、甘特图、阻塞清单、日历。
- **指标**：里程碑按时率、关键路径延误、变更同步完整率。
- **关键风险**：先排发文再补业务；任务没有依赖；把甘特图当静态装饰。
- **来源**：04-运营项目落地模板-排期表.xlsx；整合营销工作推进甘特图.xlsx
- **Agent执行要求**：输出时必须附项目、平台、用户阶段、负责人、截止时间、数据口径、人工闸门和回写位置；未取得必要输入时不得自行补造。

## KB-FULL-124C01D7D363｜SUP-009｜创始人个人故事生产

```yaml
title_path:
- 42. 增补材料衍生的50套高颗粒度SOP卡
- SUP-009｜创始人个人故事生产
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21953
- 21974
platforms:
- platform_agnostic
stages:
- risk_compliance
- conversion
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
- SUP-009
- 风险
- 隐私
- 销售
- 评论
- 脚本
- 线索
- 矩阵
- 版权
- 指标
- 审核
- 定位
is_reusable_template: false
```

- **知识域**：创始人IP
- **触发条件**：定位通过，需要深度内容或品牌资产。
- **必要输入**：事实卡、转折、失败、方法、产品关系、授权边界。
- **执行步骤**：

1. 选择一个真实核心矛盾，不从出生流水账写起。
2. 建立十段结构：现状、起点、选择、失败、转折、方法、帮助他人、仍有矛盾、可信理由、邀请。
3. 为每段补具体人物、场景、动作、数字和感受。
4. 删除无法验证的成功叙事和过度煽情。
5. 将故事拆成长文、短视频、演讲、主页和销售页版本。
6. 完成事实、隐私、版权和品牌审核。
7. 记录用户反馈，迭代而不改变事实。

- **交付物**：长故事、短视频脚本、故事素材卡、版本矩阵。
- **指标**：读完/观看、有效评论、主页访问、品牌记忆和线索质量。
- **关键风险**：虚构；过度暴露家人客户；故事与产品生硬拼接。
- **来源**：2025创始人IP全域操盘地图.xlsx；故事写作模型.xlsx
- **Agent执行要求**：输出时必须附项目、平台、用户阶段、负责人、截止时间、数据口径、人工闸门和回写位置；未取得必要输入时不得自行补造。

## KB-FULL-85B7E85377F1｜SUP-013｜小红书笔记Brief生成

```yaml
title_path:
- 42. 增补材料衍生的50套高颗粒度SOP卡
- SUP-013｜小红书笔记Brief生成
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 22041
- 22062
platforms:
- xhs
stages:
- risk_compliance
- business_strategy
- topic_planning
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
- 风险
- 笔记
- 标题
- 商业
- 业务目标
- 关键词
- SUP-013
- 需求
- 选题
- 禁止
- 指标
- 封面
- 审核
- 复盘
is_reusable_template: false
```

- **知识域**：小红书
- **触发条件**：选题入选生产。
- **必要输入**：用户任务、关键词、核心结论、证据、产品和视觉规范。
- **执行步骤**：

1. 说明笔记服务哪个用户阶段和业务目标。
2. 写出用户搜索或浏览时的具体场景。
3. 冻结一条核心结论，禁止一篇塞入全部卖点。
4. 选择图文、口播、Vlog、测评、清单或案例形式。
5. 定义标题、封面、结构、证据、互动和CTA。
6. 附产品边界、商业关系和风险。
7. 指定发布后数据和复盘时间窗。

- **交付物**：标准Brief、素材需求、审核清单。
- **指标**：Brief完整率、返工率、核心结论一致性。
- **关键风险**：标题与内容不符；无证据测评；过度商业化。
- **来源**：2024小红书运营SOP…Brief模板；小红书营销常用5大表格.xlsx
- **Agent执行要求**：输出时必须附项目、平台、用户阶段、负责人、截止时间、数据口径、人工闸门和回写位置；未取得必要输入时不得自行补造。

## KB-FULL-D613973B032A｜SUP-018｜抖音15天起号项目

```yaml
title_path:
- 42. 增补材料衍生的50套高颗粒度SOP卡
- SUP-018｜抖音15天起号项目
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 22151
- 22172
platforms:
- douyin
stages:
- risk_compliance
- account_positioning
- user_research
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 抖音
- agent
- 定位
- SUP-018
- 风险
- 脚本
- 线索
- 竞品
- 直播
- 栏目
- 指标
- 拍摄
- 投放
- 审核
- 发布
- 剪辑
is_reusable_template: false
```

- **知识域**：抖音
- **触发条件**：新账号或重启。
- **必要输入**：业务任务、用户、产品、对标、团队、设备和承接。
- **执行步骤**：

1. 第1—3天研究竞品账号、直播、产品评价和流量来源。
2. 第4—6天冻结定位、栏目、形式、场景和事实边界。
3. 第7—10天批量脚本、拍摄、剪辑和审核。
4. 第11—13天自然发布，记录内容事件和时间窗。
5. 第14—15天按相关性、信任和业务价值收敛。
6. 区分低播放高价值和高播放低价值。
7. 输出下一周期计划和投放候选。

- **交付物**：15天排期、内容样本、数据基线、决策报告。
- **指标**：生产按时、数据完整、目标互动、主页、线索。
- **关键风险**：把15天当保证成功；养号迷信；定位频繁变化。
- **来源**：15天短视频起号打造个人IP全攻略.xlsx；抖音短视频0-1规划流程表(15天).xlsx
- **Agent执行要求**：输出时必须附项目、平台、用户阶段、负责人、截止时间、数据口径、人工闸门和回写位置；未取得必要输入时不得自行补造。

## KB-FULL-2AE5506D0E27｜SUP-020｜短视频作品五层自检

```yaml
title_path:
- 42. 增补材料衍生的50套高颗粒度SOP卡
- SUP-020｜短视频作品五层自检
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 22195
- 22216
platforms:
- douyin
stages:
- risk_compliance
- publishing_distribution
- editing_packaging
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 发布
- agent
- 账号定位
- 封面
- 关键词
- SUP-020
- 风险
- 选题
- 脚本
- 版权
- 标题
- 指标
- 抖音
- 开头
- 审核
- 定位
is_reusable_template: false
```

- **知识域**：短视频生产
- **触发条件**：成片进入发布审核。
- **必要输入**：成片、脚本、Brief、事实库、授权和平台版本。
- **执行步骤**：

1. 检查选题与目标受众、价值和业务任务。
2. 检查标题、封面和核心关键词是否与内容一致。
3. 检查开头、主体、证据、口语和结论。
4. 检查声音、画面、稳定、曝光、字幕和遮挡。
5. 检查人物、场景和账号定位的一致性。
6. 检查违规、虚假、引流、版权和个人信息。
7. 检查主页、CTA和承接，再决定通过/修改/停止。

- **交付物**：自检表、修改单、发布批准。
- **指标**：一次通过率、发布后错误、声画投诉、用户跳出。
- **关键风险**：自检只看违禁词；封面夸大；内容与产品不符。
- **来源**：短视频作品自检表.xlsx；抖音电商优质内容评价标准.xlsx
- **Agent执行要求**：输出时必须附项目、平台、用户阶段、负责人、截止时间、数据口径、人工闸门和回写位置；未取得必要输入时不得自行补造。

## KB-FULL-B18B5361A3B9｜SUP-033｜积分与成长值账本

```yaml
title_path:
- 42. 增补材料衍生的50套高颗粒度SOP卡
- SUP-033｜积分与成长值账本
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 22481
- 22502
platforms:
- platform_agnostic
stages:
- risk_compliance
- automation_workflow
- analytics_review
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- SUP-033
- 风险
- 指标
is_reusable_template: false
```

- **知识域**：会员
- **触发条件**：会员体系需要行为激励和身份成长。
- **必要输入**：核心行为、权益成本、等级和风控规则。
- **执行步骤**：

1. 把可消费的积分与不可随意消费的成长值分开。
2. 仅奖励对用户和业务有真实价值的行为。
3. 定义发放、冻结、消费、到期、退回和清零。
4. 退款、作弊、删除评价等触发反向调整。
5. 建立积分负债和权益库存监控。
6. 向用户公开规则和明细。
7. 季度审计激励是否产生刷行为。

- **交付物**：积分规则、成长规则、账本和审计表。
- **指标**：使用率、成本、负债、行为增量、异常。
- **关键风险**：奖励刷签到；规则不透明；退款不回退。
- **来源**：品牌会员体系AARRR运营策略.xlsx
- **Agent执行要求**：输出时必须附项目、平台、用户阶段、负责人、截止时间、数据口径、人工闸门和回写位置；未取得必要输入时不得自行补造。

## KB-FULL-DABD38F1DD51｜SUP-039｜节日活动机制选择

```yaml
title_path:
- 42. 增补材料衍生的50套高颗粒度SOP卡
- SUP-039｜节日活动机制选择
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 22613
- 22634
platforms:
- wechat_private
stages:
- risk_compliance
- private_domain_crm
- conversion
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 风险
- SUP-039
- 私域
- 指标
- 成交
is_reusable_template: false
```

- **知识域**：活动
- **触发条件**：年度营销节点进入评估窗口。
- **必要输入**：节点、用户、品牌、产品、预算、渠道和产能。
- **执行步骤**：

1. 评分用户、品牌和产品相关性。
2. 明确节点服务认知、拉新、到店、成交还是复购。
3. 选择预约、挑战、共创、抽奖、拼团、换购或体验。
4. 计算成本、库存、客服、物流和风险。
5. 设计线上传播、私域承接和线下交付。
6. 小样测试规则和技术。
7. 不相关节点直接放弃。

- **交付物**：节点决策、活动简报、预算和排期。
- **指标**：增量参与、有效用户、贡献利润、资产。
- **关键风险**：逢节必做；规则复杂；奖品吸引非目标人群。
- **来源**：2022营销日历 .xlsx；2024年全年工作营销日历.xlsx
- **Agent执行要求**：输出时必须附项目、平台、用户阶段、负责人、截止时间、数据口径、人工闸门和回写位置；未取得必要输入时不得自行补造。

## KB-FULL-36CAE0B4A0BE｜SUP-040｜任务裂变活动风控

```yaml
title_path:
- 42. 增补材料衍生的50套高颗粒度SOP卡
- SUP-040｜任务裂变活动风控
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 22635
- 22656
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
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
- SUP-040
- 风险
- 看板
- 指标
- 合规
is_reusable_template: false
```

- **知识域**：增长活动
- **触发条件**：邀请、转发、组队、抽奖或任务活动。
- **必要输入**：活动规则、奖励、渠道、用户、技术和合规。
- **执行步骤**：

1. 确认任务对用户有价值，不以骚扰和刷屏为前提。
2. 定义参与、完成、奖励、上限、退款和异常。
3. 设置防刷、防重复和异常设备/账户检查。
4. 说明用户信息用途和授权。
5. 测试任务链路、奖励发放和客服。
6. 监控新增质量、留存、投诉和成本。
7. 活动后清理无必要数据。

- **交付物**：规则、风控、客服FAQ和数据看板。
- **指标**：有效新增、任务完成、留存、成本、作弊、投诉。
- **关键风险**：强制转发；购买名单；虚假奖励；数据滥用。
- **来源**：裂变活动SOP ().pdf；【运营管理表格】线上裂变内容工作SOP.xlsx
- **Agent执行要求**：输出时必须附项目、平台、用户阶段、负责人、截止时间、数据口径、人工闸门和回写位置；未取得必要输入时不得自行补造。

## KB-FULL-6F55C6457A91｜SUP-043｜渠道LTV与预算分配

```yaml
title_path:
- 42. 增补材料衍生的50套高颗粒度SOP卡
- SUP-043｜渠道LTV与预算分配
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 22701
- 22722
platforms:
- platform_agnostic
stages:
- risk_compliance
- automation_workflow
- analytics_review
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
- SUP-043
- PBP
- LTV
- CAC
- ARPU
- 指标
is_reusable_template: false
```

- **知识域**：经营
- **触发条件**：多个获客渠道需要比较。
- **必要输入**：CAC、留存、ARPU、退款、毛利、服务成本和观察窗口。
- **执行步骤**：

1. 统一用户、订单和观察窗口。
2. 计算各渠道新增、激活、留存和净收入。
3. 用贡献利润口径计算LTV。
4. 计算LTV/CAC和回本周期。
5. 评估渠道规模、波动、用户质量和风险。
6. 对小样不做过度外推。
7. 按边际回报分配预算并持续复测。

- **交付物**：渠道经济模型、预算建议。
- **指标**：LTV、CAC、PBP、贡献利润、规模和稳定。
- **关键风险**：用收入不扣成本；不同窗口比较；样本太小。
- **来源**：用户获客LTV模型.xlsx
- **Agent执行要求**：输出时必须附项目、平台、用户阶段、负责人、截止时间、数据口径、人工闸门和回写位置；未取得必要输入时不得自行补造。

## KB-FULL-6E84741C6CEA｜SUP-047｜内容人员绩效

```yaml
title_path:
- 42. 增补材料衍生的50套高颗粒度SOP卡
- SUP-047｜内容人员绩效
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 22789
- 22810
platforms:
- wechat_private
stages:
- risk_compliance
- script_copy
- analytics_review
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
- 文案
- SUP-047
- 私域
- 栏目
- 标题
- 指标
- 审核
- 复盘
- 发布
- 剪辑
- 互动
is_reusable_template: false
```

- **知识域**：组织
- **触发条件**：文案、编导、设计、剪辑考核。
- **必要输入**：Brief、交付、审核、发布、数据和业务结果。
- **执行步骤**：

1. 记录按时率和一次通过率。
2. 评价事实、结构、平台适配、声画和品牌。
3. 追踪内容的目标用户互动、搜索和业务贡献。
4. 记录素材复用和知识沉淀。
5. 将违规、侵权、严重错误作为护栏。
6. 按栏目/批次评价，避免单条爆款决定。
7. 结合团队协作和复盘质量。

- **交付物**：内容绩效卡、能力改进计划。
- **指标**：按时、一次通过、质量、业务、复用、风险。
- **关键风险**：只看篇数点赞；鼓励标题党；忽略团队贡献。
- **来源**：短视频作品自检表.xlsx；私域团队绩效方案…文案表
- **Agent执行要求**：输出时必须附项目、平台、用户阶段、负责人、截止时间、数据口径、人工闸门和回写位置；未取得必要输入时不得自行补造。

## KB-FULL-B63381787D25｜SUP-049｜年度营销节点筛选

```yaml
title_path:
- 42. 增补材料衍生的50套高颗粒度SOP卡
- SUP-049｜年度营销节点筛选
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 22833
- 22854
platforms:
- platform_agnostic
stages:
- risk_compliance
- automation_workflow
- analytics_review
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 风险
- SUP-049
- 指标
is_reusable_template: false
```

- **知识域**：内容策略
- **触发条件**：年度/季度规划。
- **必要输入**：营销日历、用户、品牌、产品、行业和资源。
- **执行步骤**：

1. 建立全年节点机会库。
2. 按用户相关、品牌相关、产品相关、创新、产能和风险评分。
3. 确定重做、轻做和不做。
4. 为重点节点提前30—60天进入项目流程。
5. 预留常青内容和突发问题容量。
6. 跨境节点核对国家、文化、语言和时区。
7. 季度滚动更新，不把旧日历当现行事实。

- **交付物**：年度节点地图、重点项目清单。
- **指标**：节点命中、资源利用、增量结果、品牌一致。
- **关键风险**：逢节必蹭；文化错误；过期日期。
- **来源**：2022营销日历 .xlsx；2023全年出海营销日历.pdf；2024年电商营销日历.xlsx
- **Agent执行要求**：输出时必须附项目、平台、用户阶段、负责人、截止时间、数据口径、人工闸门和回写位置；未取得必要输入时不得自行补造。

## KB-FULL-FAE1626FD275｜43. 补充材料来源卡与字段证据索引

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 22877
- 22880
platforms:
- platform_agnostic
stages:
- risk_compliance
- knowledge_governance
- conversion
content_type: source_index
evidence_labels:
- D1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- 知识库
- rag
- 风险
- 线索
- d1
is_reusable_template: false
```

> 本章用于RAG追溯。摘录是经过压缩的原始字段和流程线索，不代表全部内容均可直接执行。涉及旧平台经验、固定阈值、群托、群发、虚假稀缺或其他风险内容时，必须回到主知识库的时效与D1规则。

## KB-FULL-167C6F4989F7｜SRC｜【线下活动社群运营模板】-2024小红书种草训练营.xlsx（2/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.2 小红书（22份）
- SRC｜【线下活动社群运营模板】-2024小红书种草训练营.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23209
- 23234
platforms:
- xhs
- wechat_private
stages:
- risk_compliance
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
- 小红书
- 审核
- 企业微信
- 社群
- SRC
- SHEET
- OK
- 广告
- 回复
- 商业
- 发布
- 企微
is_reusable_template: false
```

**关键字段/流程摘录：**
- [SHEET]活动前
- 流程概要
- 时间 | 场景 | 渠道 | 话术 | 注意事项
- 首次确认 | 电话审核业务情况 （查不到公司业务or公司名称不全的用户） | 电话 | 您好，我是运营研究社的工作人员，请问您是xxx么？
是这样的，之前您有报名过我们这边的《小红书种草训练营》活动，目前活动正在审核流程中，我这边在后台未查到贵公司的业务，请问咱们公司主要是做什么的呢？
好的，我这边登记了，稍后我会添加您的微信，告知您审核结果，您这边注意查收及回复。
（提问：为什么会问这个？
告知情况：传媒业务，服务商等情况X→对方告知具体公司→进行审核修改） | 1.登记业务
- 审核通过用户电话通知 | 电话 | 您好，我是运营研究社的工作人员，之前您报名过我们的《小红书种草训练营》。
请问您是xxx么？
-首先恭喜您已经通过了我们本次审核，来电是想和您确认一下。
-我们的活动时间为XX月XX日周X，上午/下午00:00-00:00；
地点在XXX-本次活动名额有限，您是否能如约参加呢？
OK: -好的，请问您的微信号是否为您的手机号？
那我这边稍后会（用企业微信）添加您的微信，给您发送活动具体信息~感谢您参加本次训练营，那这边就先不打扰您了，我们周日见! 不ok：好的 。
请问是什么原因导致无法按时参加的呢？
好的，我看您对小红书的内容比较感兴趣，如果之后有相关活动我再通知您。
请问您的微信号是否为您的手机号？
我这边添加一下。
（确认后）那这边先不打扰您了，感谢您的接听。
| 1.告知企业微信 2.设定标签
- 二次确认 （开课前四天） | 未添加【 种草体验官 】用户的电话确认 | 电话 | -您好，我是之前联系过您的《小红书种草训练营》的工作人员。
请问您是xxx吗？
-我们的活动时间为XX月XX日本周xx，上午/下午00:00-00:00，我看您未通过种草体验官的微信申请，请问是有什么疑虑吗？
-好的，请问您的微信号是否为您的手机号？
-那我这边稍后会再次添加您的微信，邀请您进入本次培训的活动群~ -感谢您参加本次训练营，那这边就先不打扰您了，我们周 xx 见！
| 1.确定添加企微
- 群公告 | 社群 | 👏欢迎加入「小红书种草训练营」青岛站，本次课程将通过商业认知＋实战方法论＋实战案例的分享，手把手带你了解 ✅ 生意增长现状认知与趋势洞察 ✅ 小红书独有的营销策略拆解 ✅ 小红书种草营销的实战方法 ⏰签到时间：12月09日 下午13:40 ⏰参会时间：12月09日 下午14:00-17:40 📍地点：青岛市市南区东海中路17号 青岛得宝湾维景国际大酒店-1号楼B1 钻石厅 👇在正式开始学习前，以下1件事情你需要去做哦 昵称修改—格式：“昵称-行业类型” 举例： 种草体验官 - 媒体 🈲恶意刷屛🈲拉好友进群🈲带节奏🈲私加好友🈲发布广告与无关链接~
- 答案话术【答案20:00公布】 | 社群 | 种草体验官来公布答案啦，答案是C哦 恭喜@XXX获得小红书精美文创一份哦🎁，活动现场找我们工作人员领取哦~

## KB-FULL-76977D38A644｜SRC｜小红书NTFOX笔记起号流程.xls（1/3）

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
- 小红书
- SRC
- 风险
- 笔记
- 检索
is_reusable_template: false
```

- **分类**：小红书
- **结构**：工作表：Sheet1；Sheet2；Sheet3
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-71C8312F609E｜SRC｜小红书运营培训流程2025版本(1).xlsx（1/3）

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
- risk_compliance
- knowledge_governance
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 小红书
- SRC
- 风险
- 检索
is_reusable_template: false
```

- **分类**：小红书
- **结构**：工作表：Sheet1
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-B52D5EE57559｜SRC｜《2023抖音生意年度复盘数据模板》.xlsx（1/2）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜《2023抖音生意年度复盘数据模板》.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23700
- 23725
platforms:
- douyin
stages:
- risk_compliance
- knowledge_governance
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
- SRC
- 风险
- 销售
- 检索
- 复盘
is_reusable_template: false
```

- **分类**：抖音短视频
- **结构**：工作表：模板使用说明；视角<1>从大盘→细分品类；视角<2>从品类市场格局→竞争格局分析；视角<3>从品类分析→营销效果与销售表现
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-1669CE5DE503｜SRC｜【电商运营】快速看懂抖音店铺的数据-全（含注释）.xlsx（1/2）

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
- SRC
- 风险
- 检索
is_reusable_template: false
```

- **分类**：抖音短视频、电商/店铺/选品
- **结构**：工作表：Sheet1
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-0B0960187D25｜SRC｜千川数据记录及素材复盘.xlsx（1/2）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜千川数据记录及素材复盘.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23804
- 23829
platforms:
- douyin
stages:
- risk_compliance
- live_streaming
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
- SRC
- 风险
- 直播
- 检索
- 复盘
is_reusable_template: false
```

- **分类**：抖音短视频
- **结构**：工作表：直播分时报数表；素材分析模板
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-AB1BD4B78FAB｜SRC｜抖音售后处理登记表.xls

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜抖音售后处理登记表.xls
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23902
- 23913
platforms:
- douyin
stages:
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
- SRC
- SHEET
- 风险
- 检索
is_reusable_template: false
```

- **分类**：抖音短视频
- **结构**：工作表：登记表
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]登记表
- 抖音售后处理登记表
- 日期 | 店铺 | 换/退 | 抖音昵称 （或订单编号） | 联系电话 | 原因 （质量/发错/写错） | 快递单号 | 运费 | 登记人 | 处理情况 | 备注
- 寄回运费 | 是否已退

## KB-FULL-3376A48EA871｜SRC｜2022营销日历 .xlsx（1/3）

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
- 公众号
- SRC
- 风险
- 检索
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历
- **结构**：工作表：营销日历；营销玩法(公众号-文档干货库)
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-CC6E2DC2D6FA｜SRC｜2024年【龙年】电商全类目营销日历.xlsx（1/2）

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
- wechat_mp
stages:
- risk_compliance
- knowledge_governance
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
- 风险
- 检索
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历、电商/店铺/选品
- **结构**：工作表：更多资料公众号-文档干货库
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]更多资料公众号-文档干货库
- 2024年龙年营销日历
- 月 | 1月 | 2月 | 3月
- 日 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 | 29 | 30 | 31 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 | 29 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 | 29 | 30 | 31
- 营销 活动 | 年货大街/乐活high元旦 | 寒假出游 | 新年不打烊 | 元宵节 | 女神节（主打女性用品/西餐厅） | 乐活春日漫游/寻春踏青
- 重点商品 | 重点商品：中餐食材、礼品、礼盒、酒水饮料、休闲零食等 | 重点商品：主要有鳟鱼、辣椒、肉桂、花椒等；
属于温性的食物有糯米、高粱米、刀豆、韭菜、茴香、香菜、荠菜、芦笋、芥菜、南瓜、生姜、葱、大蒜、杏子、桃子、大枣、桂圆、荔枝、木瓜、樱桃、石榴、乌梅、香椽、佛手、栗子、核桃仁、杏仁、羊肉、猪肝、猪肚、火腿、狗肉、鸡肉、羊乳、鹅蛋、鳝鱼、鳙鱼、鲢鱼、虾、海参、淡菜、蚶、酒等。
特别要提出的是，小寒时节正是吃麻辣火锅、红焖羊肉的好时节。
| 重点商品：糖瓜、关东糖、麻糖、打扫卫生用品（洗衣液、扫把等） | 品类营销：乐活自助季 | 重点商品：节日礼盒、酒水、做饭食材、坚果糖果、休闲零食等 | 重点商品：咖啡、水果、礼品礼盒、速食品、方便食品等 | 可举办活动吃汤圆、猜灯谜、放烟花等活动，元宵、汤圆、做饭食材、小花灯、烟花等商品 | 重点商品：春笋、菠菜、芹菜、鸡、蛋、牛奶、冰糖、梨莲子、枇杷、罗汉果等 | 重点商品：女性用品、化妆品礼盒、女性相关礼品 | 重点商品：环保材料的商品、外出植树的用品、速食饮料等 | 品类营销：乐活龙虾节 | 重点商品：韭菜、荠菜、豆芽、香椿、春笋、莴苣…

## KB-FULL-300E4E2A5576｜SRC｜SOP-七夕商场线下引流转化活动SOP-打卡“鹊桥会”，七夕有惊喜.xlsx（1/2）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜SOP-七夕商场线下引流转化活动SOP-打卡“鹊桥会”，七夕有惊喜.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 26986
- 27011
platforms:
- platform_agnostic
stages:
- risk_compliance
- private_domain_crm
- knowledge_governance
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- SRC
- SOP-
- 风险
- 转化
- 社群
- 检索
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历、项目管理/绩效/排期
- **结构**：工作表：营销策略及链路概述；1、商家统筹及物料筹备；2、功能配置；3、人员分工表；4、活动预热sop；5、线下活动sop；6、社群运营sop
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-E686A07A8348｜SRC｜SOP-七夕美妆行业活动SOP-对你的喜欢，全在我脸上——美妆助攻，大胆说爱.xlsx（1/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜SOP-七夕美妆行业活动SOP-对你的喜欢，全在我脸上——美妆助攻，大胆说爱.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 27012
- 27037
platforms:
- wechat_private
stages:
- risk_compliance
- private_domain_crm
- knowledge_governance
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 朋友圈
- SRC
- SOP-
- SOP
- 风险
- 检索
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历、项目管理/绩效/排期
- **结构**：工作表：营销策略及链路概述；活动准备阶段（8.1-8.4）SOP；任务裂变预热阶段（8.5-8.7）SOP；裂变增长及新客引导进群阶段（8.8-8.11）；七夕大促预热+宣传+返场客户朋友圈SOP
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-B9BE61ECFCE1｜SRC｜SOP-万圣夜 - 零售行业裂变引流+到店转化SOP - 万圣狂欢夜，可爱鬼带你去寻宝.xlsx（1/2）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜SOP-万圣夜 - 零售行业裂变引流+到店转化SOP - 万圣狂欢夜，可爱鬼带你去寻宝.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 27038
- 27063
platforms:
- platform_agnostic
stages:
- risk_compliance
- knowledge_governance
- conversion
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- SRC
- SOP-
- 风险
- 转化
- 检索
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历、电商/店铺/选品、项目管理/绩效/排期
- **结构**：工作表：活动策划及链路概述；活动节奏；活动准备&功能配置；活动预热&渠道宣传；场地活动&线上承接
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-BF0F2A9210E2｜SRC｜SOP-万圣节 -零售行业裂变增长+到店转化SOP - 扮鬼不如来捉鬼.xlsx（1/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜SOP-万圣节 -零售行业裂变增长+到店转化SOP - 扮鬼不如来捉鬼.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 27064
- 27089
platforms:
- platform_agnostic
stages:
- risk_compliance
- private_domain_crm
- knowledge_governance
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- SRC
- SOP-
- 风险
- 转化
- 社群
- 检索
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历、电商/店铺/选品、项目管理/绩效/排期
- **结构**：工作表：活动概述；1、活动准备及功能配置；2、宣传预热；3、社群运营；4、门店布置及活动
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-68A8A2621106｜SRC｜SOP-东京奥运会 - 健身行业增长转化sop-助力奥运大比拼，赢免单大礼！.xlsx（1/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜SOP-东京奥运会 - 健身行业增长转化sop-助力奥运大比拼，赢免单大礼！.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 27090
- 27115
platforms:
- platform_agnostic
stages:
- risk_compliance
- private_domain_crm
- knowledge_governance
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- SRC
- SOP-
- 风险
- 转化
- 社群
- 检索
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历、项目管理/绩效/排期
- **结构**：工作表：营销策略及链路概述；1、活动准备sop；2、人员分工表；3、活动预热sop；4、线下门店sop；5、社群+开营结营sop
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-263856EBF179｜SRC｜SOP-中秋节餐饮行业线上线下联动活动运营SOP.xlsx（1/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜SOP-中秋节餐饮行业线上线下联动活动运营SOP.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 27116
- 27139
platforms:
- platform_agnostic
stages:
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
- SRC
- SOP-
- 风险
- 检索
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历、项目管理/绩效/排期
- **结构**：工作表：营销策略及链路概述；活动准备阶段SOP；活动预热阶段SOP；活动进行引导sop；常见问题解答SOP
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-ADE479F4CCF5｜SRC｜SOP-双11 -泛零售行业促转化SOP.xlsx（1/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜SOP-双11 -泛零售行业促转化SOP.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 27218
- 27243
platforms:
- platform_agnostic
stages:
- risk_compliance
- knowledge_governance
- conversion
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- SRC
- SOP-
- 风险
- 转化
- 检索
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历、电商/店铺/选品、项目管理/绩效/排期
- **结构**：工作表：营销策略及链路概述；营销节奏排期；活动链路；活动准备阶段SOP；双11预售抢跑期sop；双11第一波预售sop；双11第一波现货sop；双11第二波预售sop；双11第二波现货sop；双11活动后续sop；常见问题解答SOP
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-567738DC344D｜SRC｜SOP-吃货节-零食电商行业+任务裂变-超级吃货卡，5折吃全场！.xlsx（1/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜SOP-吃货节-零食电商行业+任务裂变-超级吃货卡，5折吃全场！.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 27270
- 27295
platforms:
- platform_agnostic
stages:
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
- SRC
- SOP-
- 风险
- 检索
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历、电商/店铺/选品、项目管理/绩效/排期
- **结构**：工作表：任务裂变sop；老客户标签建群sop
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-D527EBEA54D2｜SRC｜SOP-国庆节 - 嗨购国庆7天乐，心愿市集惠来袭活动SOP.xlsx（1/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜SOP-国庆节 - 嗨购国庆7天乐，心愿市集惠来袭活动SOP.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 27296
- 27321
platforms:
- platform_agnostic
stages:
- risk_compliance
- private_domain_crm
- knowledge_governance
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- SRC
- SOP-
- 风险
- 转化
- 社群
- 检索
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历、项目管理/绩效/排期
- **结构**：工作表：营销策略及链路概述；活动准备阶段SOP；活动预热阶段SOP；新客增长与社群活跃转化阶段SOP；常见问题解答SOP
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-9CAD2F0AD133｜SRC｜SOP-国庆节 - 国庆爱国我有礼，国潮盲盒送给你活动SOP.xlsx（1/2）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜SOP-国庆节 - 国庆爱国我有礼，国潮盲盒送给你活动SOP.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 27322
- 27347
platforms:
- platform_agnostic
stages:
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
- SRC
- SOP-
- 风险
- 检索
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历、项目管理/绩效/排期
- **结构**：工作表：活动策划及链路概述；活动节奏；活动准备&功能配置；活动预热&活动宣传；群运营SOP；线下活动&线上承接
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-31E7F31BB588｜SRC｜SOP-大暑-家居家纺小暑群裂变SOP.xlsx（1/3）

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
- platform_agnostic
stages:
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
- SRC
- SOP-
- 风险
- 检索
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历、项目管理/绩效/排期
- **结构**：工作表：工作表1
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-CA1DF6FA8781｜SRC｜SOP-大暑-群裂变-茶饮行业-夏季新品免费喝，仅限前XXX名！.xlsx（1/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜SOP-大暑-群裂变-茶饮行业-夏季新品免费喝，仅限前XXX名！.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 27371
- 27396
platforms:
- platform_agnostic
stages:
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
- SRC
- SOP-
- 风险
- 检索
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历、项目管理/绩效/排期
- **结构**：工作表：群裂变sop
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-C438E72AB623｜SRC｜SOP-异业合作引流SOP+线下门店增长转化SOP（医美行业全国爱牙日活动）.xlsx（1/2）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜SOP-异业合作引流SOP+线下门店增长转化SOP（医美行业全国爱牙日活动）.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 27397
- 27422
platforms:
- wechat_mp
stages:
- risk_compliance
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
- 禁止
- 社群
- 需求
- 回复
- 发布
- 公众号
- SRC
- SOP-
- SHEET
- 风险
- 销售
- 转化
- 检索
- 投放
- 咨询
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历、项目管理/绩效/排期
- **结构**：工作表：营销策略及链路概述；1、异业合作；2、功能配置；3、物料筹备及设计；4、宣传邀约sop；5、线下活动参考；6、社群运营sop
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]营销策略及链路概述
- 活动主题 | 做人生赢家，为“爱龈”测试
- 活动简介 | 1、与人群匹配度高的企业或品牌开展异业合作 2、通过线下活动，现场开展任务裂变活动，完成任务可免费获得体验卡；
3、现场抽奖，送优惠卡
- 活动对象 | 以女性为主（如妈妈群体），具备品质需求和较高收入的人群
- 活动目的 | 通过异业合作的形式，为门店引流 ，带来新客户
- [SHEET]1、异业合作
- [SHEET]2、功能配置
- 活动前2-3天 | 标签管理 | 客户标签 | 设置渠道标签 | 标签组：客户来源 标签：公众号、销售邀约、XX楼盘 | 1、标签组、标签字数上限均为15字；
2、建议根据实际投放渠道，丰富来源的标签；
3、根据门店实际活动进行设置 4、因为门店的活动很多，建议设置活动标签，同时也能了解客户群体对哪类活动更感兴趣，便于后期优化活动策略
- 活动前2-3天 | 内容中心 | 轨迹素材 | 手机端：营销台-内容与商品【轨迹素材】-点击【+】-选择【网页】 | 提前将一些聊天、群发等所需的素材准备好；
比如抽奖链接、打卡小程序链接
- 群公告 | 文字+表情包 | 欢迎大家加入XX口腔官方福利群💕 福利官先介绍一下群内专属福利哦 ❤【新人专享】进群即送XX元代金券 ❤【限定福利】限量6折秒杀 ❤【签到积分】免费兑换多重好礼 ❤【免费咨询】口腔医护专业人员在线服务 请大家将群昵称改为【昵称+需求】（举个栗子👌：小白 窝沟封闭） 为维护良好的社群氛围，也请大家自觉遵守以下群规： 🙅‍♂️禁止私加群内的其他欧蜜 🙅‍♂️禁止发布外部链接及其他无关的信息 🙅‍♂️禁止不文明用语，侮辱谩骂他人 一旦发现违反群规，直接踢出去哦💪 福利官⏰在线时间9:00-21:00，人工客服24h内回复（节假日推延）~若您有任何疑问欢迎直接留言，客服人员会在看到后尽快回复哦！
| 1、适当使用表情包，使表达更丰富。
此处表格所限，表情包无法使用。
2、社群的欢迎语、公告都需要在手机端设置
- 内容中心 | 轨迹素材 | 网页 | 手机端：营销台-内容与商品【轨迹素材】-点击【+】-选择【网页】 | 提前将一些聊天、群发等所需的素材准备好；
比如发布任务裂变后，复制任务裂变的链接到【轨迹素材】-【网页】，之后可以通过群发、聊天侧边栏等方式发给客户
- [SHEET]3、物料筹备及设计

## KB-FULL-E0B9C300BD38｜SRC｜SOP-感恩节线上增长线下转化SOP - 感恩回馈好礼免费送，便签传情享优惠.xlsx（1/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜SOP-感恩节线上增长线下转化SOP - 感恩回馈好礼免费送，便签传情享优惠.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 27423
- 27448
platforms:
- platform_agnostic
stages:
- risk_compliance
- knowledge_governance
- conversion
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- SRC
- SOP-
- 风险
- 转化
- 检索
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历、项目管理/绩效/排期
- **结构**：工作表：活动策划&链路概述；活动节奏；活动准备&功能配置；活动预热&活动宣传；地面活动&线上承接；群裂变SOP
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-8E3735B00211｜SRC｜SOP-感恩节线上线下增长转化联动营销SOP- 感恩助力换新季，高达888元补贴大派送.xlsx（1/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜SOP-感恩节线上线下增长转化联动营销SOP- 感恩助力换新季，高达888元补贴大派送.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 27449
- 27474
platforms:
- platform_agnostic
stages:
- risk_compliance
- private_domain_crm
- knowledge_governance
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- SRC
- SOP-
- 风险
- 转化
- 社群
- 检索
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历、项目管理/绩效/排期
- **结构**：工作表：活动概述；1、人员分工及执行清单；2、活动准备及功能配置；3、活动宣传预热；4.社群运营sop；5、门店活动
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-6A3F2A17E69E｜SRC｜SOP-游乐场活动策划SOP-限时抽锦鲤，免费嗨玩10大项目一整年！.xlsx（1/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜SOP-游乐场活动策划SOP-限时抽锦鲤，免费嗨玩10大项目一整年！.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 27501
- 27526
platforms:
- platform_agnostic
stages:
- risk_compliance
- private_domain_crm
- knowledge_governance
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- SRC
- SOP-
- 风险
- 转化
- 社群
- 检索
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历、项目管理/绩效/排期
- **结构**：工作表：新客引流sop；社群后续维护转化sop
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-B414492B299E｜SRC｜SOP-甜品蛋糕行业任务裂变SOP.xlsx（1/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜SOP-甜品蛋糕行业任务裂变SOP.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 27527
- 27552
platforms:
- platform_agnostic
stages:
- risk_compliance
- private_domain_crm
- knowledge_governance
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- SRC
- SOP-
- 风险
- 社群
- 检索
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历、项目管理/绩效/排期
- **结构**：工作表：活动节奏与链路；社群搭建SOP；任务裂变SOP
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-65A079B13AF6｜SRC｜SOP-重阳节 - 线上线下联动促活活动SOP-时光博物馆，我父母的那些事儿活动.xlsx（1/2）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜SOP-重阳节 - 线上线下联动促活活动SOP-时光博物馆，我父母的那些事儿活动.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 27579
- 27604
platforms:
- platform_agnostic
stages:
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
- SRC
- SOP-
- 风险
- 检索
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历、项目管理/绩效/排期
- **结构**：工作表：活动策划及链路概述；活动节奏；活动准备&功能配置；活动预热&渠道宣传；场地活动&线上承接
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-03DE82F8591C｜SRC｜SOP-重阳节 - 线上线下联动增长活动SOP-重阳敬老我们行，老年人专属福利活动.xlsx（1/2）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜SOP-重阳节 - 线上线下联动增长活动SOP-重阳敬老我们行，老年人专属福利活动.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 27605
- 27630
platforms:
- platform_agnostic
stages:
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
- SRC
- SOP-
- 风险
- 检索
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历、项目管理/绩效/排期
- **结构**：工作表：活动策略与链路概述；活动节奏；活动准备&功能配置；活动预热&渠道宣传；场地活动&线上承接；粉丝运营建议
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-57B7BA4BFEB8｜SRC｜【营销日历】2023年出海营销日历（地区版）.pdf

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜【营销日历】2023年出海营销日历（地区版）.pdf
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 27683
- 27708
platforms:
- platform_agnostic
stages:
- risk_compliance
- publishing_distribution
- knowledge_governance
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- SRC
- NORTH
- AMERICA
- 风险
- 检索
- 分发
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历
- **结构**：PDF页数：14；可抽取文本字符：5960
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- NORTH AMERICA
- 北美地区北美地区
- 以美国和加拿大为主
- 北美通常指的是美国、 加拿大和格陵兰岛等地区， 是世界上经济最发达的地区之一，北美最主要的两个国家
- 人口6.5亿， 互联网覆盖率超60%， 网购人数超2亿。 作为新兴市场， 拉美地区电商增速惊人，
- 拉丁美洲包含墨西哥、 巴西、 哥伦比亚、 阿根廷、 智利、 古巴、 秘鲁、 委内瑞拉等三十多个国家， 总
- 洲消费者会在网上买跨境商品。 尽管英、 法、 德这样的成熟市场中竞争激烈、 增长速度放缓， 但对想要获取世界级影响
- 欧洲是世界第三大电商市场， 大多数电子商务营业额集中在西欧 （66％） ， 南欧 （12%） 、 北欧 （8%） 、 东欧 （6%） ， 有2亿欧
- 商用5G的国家， 在优越的基础设施和经济发展水平推动下， 韩国的娱乐产业和新兴消费都十分发达。
- 户数量达1.74亿。 极高的互联网普及度和智能手机拥有率， 打造了日本成熟的移动互联网生态。 韩国是全球第一个开启
- 使得印度成为Facebook、 WhatAPP用户数最多的国家， 但与此同时印度的互联网普及率仍处于发展阶段， 而且由于印
- 南亚共7个国家， 尼泊尔、 不丹为内陆国， 印度、 巴基斯坦、 孟加拉为临海国， 斯里兰卡、 马尔代夫为岛国。 庞大的人口基数
- 东南亚区域⼀共有11个国家，考虑到⼈⼝与⽤户购买潜⼒等因素，出海企业⽬前主要关注印尼、菲律
- 宾、越南、泰国、⻢来⻄亚、新加坡这6个国家。东南亚市场整体呈现⼈⼝结构年轻、 经济快速发展
- 作为世界上发展最快的地区之⼀，⻄⾮正在迅速发展且充满机遇。⻄⾮16个国家都拥有多样化的资源，并拥有众多
- 南⾮是南⾮地区国家中的重点出海国家，其位于⾮洲⼤陆最南端，国⼟总⾯积121.9万平⽅公⾥，⼈⼝数为5652万
- 01 02 03 04 05 06
- 07 08 09 10 11 12

## KB-FULL-1D06D40C23D7｜SRC｜合作项目线上裂变活动参考方案（模板）.xlsx（1/2）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜合作项目线上裂变活动参考方案（模板）.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 27813
- 27838
platforms:
- platform_agnostic
stages:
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
- SRC
- 风险
- 检索
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历、项目管理/绩效/排期
- **结构**：工作表：01-项目生命周期 (打印)；02-交付物清单；03-时间排期&人员分工；04-渠道推广&排期；05-数据记录
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-55777DF3C9DF｜SRC｜线上活动策划-项目跟进表-V1.0（完整13个表）.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜线上活动策划-项目跟进表-V1.0（完整13个表）.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 27891
- 27916
platforms:
- wechat_mp
stages:
- risk_compliance
- paid_growth
- knowledge_governance
content_type: source_index
evidence_labels:
- V1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 公众号
- V1
- SRC
- SHEET
- 风险
- 检索
- 投放
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历、项目管理/绩效/排期
- **结构**：工作表：基本信息（公众号-文档干货库）；相关规则；人员分工；物料准备；费用预算；活动数据；渠道安排；项目跟踪器；检查清单；流程及任务分配（备用）；活动总结；附录；设置
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]基本信息（公众号-文档干货库）
- 基本信息
- 项目 | 内容
- 主题 | 此处描述本次活动主题
- 缘由 | 活动的背景及前提
- [SHEET]相关规则
- [SHEET]人员分工
- [SHEET]物料准备
- [SHEET]费用预算
- [SHEET]活动数据
- [SHEET]渠道安排
- 序号 | 渠道 | 负责人 | 物料 | 投放时间 | 数据 | 备注
- [SHEET]项目跟踪器
- [SHEET]检查清单
- [SHEET]流程及任务分配（备用）
- [SHEET]活动总结
- [SHEET]附录
- [SHEET]设置

## KB-FULL-D3B5041F3F1D｜SRC｜01-运营项目落地模板-总表.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.12 项目管理/绩效/排期（17份）
- SRC｜01-运营项目落地模板-总表.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28177
- 28193
platforms:
- platform_agnostic
stages:
- risk_compliance
- private_domain_crm
- live_streaming
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- SRC
- SHEET
- G1-
- 风险
- 社群
- 直播
- 检索
is_reusable_template: false
```

- **分类**：项目管理/绩效/排期
- **结构**：工作表：G1-总表
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]G1-总表
- 类型 | 任务O | 二级任务 | 动作K | 结果R | 负责人 | 状态 | 开始时间 | 完成时间 | 备注
- 一、准备期
- 方案 制定
- 公 域 资 源
- 二、物料准备
- 直播
- 社群 裂变
- 客服

## KB-FULL-2D48427C7FDD｜SRC｜04-运营项目落地模板-排期表.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.12 项目管理/绩效/排期（17份）
- SRC｜04-运营项目落地模板-排期表.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28233
- 28248
platforms:
- platform_agnostic
stages:
- risk_compliance
- knowledge_governance
- conversion
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- SRC
- SHEET
- G4-
- 风险
- 销售
- 检索
is_reusable_template: false
```

- **分类**：项目管理/绩效/排期
- **结构**：工作表：G4-宣传节奏表
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]G4-宣传节奏表
- 传播目标：
- 传播卖点：
- 传播策略： | 1、多渠道、多平台、增加曝光；2、围绕产品卖点+大咖推荐，增加前期种草能力；3、销售期多角度持续宣传
- 阶段 | 增长期 | 十一假期 | 预热期 | 倒计时周 | 发售周 | 长期宣传
- 时间 | 9.26 | 9.27 | 9.28 | 9.29 | 9.3 | 10.1 | 10.2 | 10.3 | 10.4 | 10.5 | 10.6 | 10.7 | 10.8 | 10.9 | 10.1 | 10.11 | 10.12 | 10.13 | 10.14 | 10.17 | 10.18 | 10.19 | 10.2 | 10.21 | 10.24 | 10.25 | 10.26 | 10.27 | 10.28 | 10.31 | 11.1 | 11.2 | 11.3 | 11.4 | 11.5
- 内容策略
- 素材

## KB-FULL-C7C54715E14E｜SRC｜2022年日历日程表.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.12 项目管理/绩效/排期（17份）
- SRC｜2022年日历日程表.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28275
- 28300
platforms:
- platform_agnostic
stages:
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
- SRC
- SHEET
- 风险
- 检索
is_reusable_template: false
```

- **分类**：项目管理/绩效/排期
- **结构**：工作表：1月份；2月份；3月份 ；4月份；5月份；6月份；7月份；8月份；9月份；10月份；11月份；12月份；说明书
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]1月份
- 2022-01-01 00:00:00 | January
- 1 | 2 | 2022-01-01 00:00:00 | xxx | True
- 元旦 | 三十 | 2022-01-02 00:00:00 | xxx
- 3 | 4 | 5 | 6 | 7 | 8 | 9 | 2022-01-03 00:00:00 | xxx
- [SHEET]2月份
- [SHEET]3月份
- [SHEET]4月份
- [SHEET]5月份
- [SHEET]6月份
- [SHEET]7月份
- [SHEET]8月份
- [SHEET]9月份
- [SHEET]10月份
- [SHEET]11月份
- [SHEET]12月份
- 一 | 二 | 三 | 四 | 五 | 六 | 日 | 计划日期 | 待办事项明细 | 状态
- [SHEET]说明书

## KB-FULL-5376184A5FD6｜SRC｜SOP-奶茶行业增长策略输出运营SOP.xlsx（1/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.12 项目管理/绩效/排期（17份）
- SRC｜SOP-奶茶行业增长策略输出运营SOP.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28301
- 28326
platforms:
- platform_agnostic
stages:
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
- SRC
- SOP-
- 风险
- 检索
is_reusable_template: false
```

- **分类**：项目管理/绩效/排期
- **结构**：工作表：营销策略及链路概述；活动准备阶段SOP；活动预热阶段SOP；门店线下活动及线上留存SOP；常见问题解答SOP
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-2689B3E5B5B6｜SRC｜培训项目运营SOP-6大模块，53件小事，20张表单.xls

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.12 项目管理/绩效/排期（17份）
- SRC｜培训项目运营SOP-6大模块，53件小事，20张表单.xls
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28376
- 28407
platforms:
- platform_agnostic
stages:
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
- SRC
- SHEET
- 风险
- 检索
is_reusable_template: false
```

- **分类**：项目管理/绩效/排期
- **结构**：工作表：培训项目运营SOP；《管理层沟通话术》；《学员沟通话术》；《讲师沟通话术》；《讲师磨课框架》；《培训通知》；《学员名单》；《学员签到表》；《培训后续安排》；《学员信息表》；《课前调研》；《课程表》；《课程评估表》；《讲师评价表》；班委职责打印（给班委）；《项目物料清单》；《开营PPT框架》；《结营PPT框架》；等共20个工作表
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]培训项目运营SOP
- 培训项目运营SOP 6大模块，53件小事，20个表单——做好培训项目运营
- 阶段 | 时间点 | 事 | 人
- 课程端 | 场域端 | 物料端 | 讲师端 | 学员端 | 学员管理层端
- 关键任务 | 参考样例 | 关键任务 | 关键任务 | 参考样例 | 关键任务 | 参考样例 | 关键任务 | 参考样例 | 关键任务 | 参考样例
- [SHEET]《管理层沟通话术》
- [SHEET]《学员沟通话术》
- [SHEET]《讲师沟通话术》
- [SHEET]《讲师磨课框架》
- [SHEET]《培训通知》
- [SHEET]《学员名单》
- [SHEET]《学员签到表》
- [SHEET]《培训后续安排》
- [SHEET]《学员信息表》
- [SHEET]《课前调研》
- [SHEET]《课程表》
- [SHEET]《课程评估表》
- [SHEET]《讲师评价表》
- [SHEET]班委职责打印（给班委）
- [SHEET]《项目物料清单》
- [SHEET]《开营PPT框架》
- [SHEET]《结营PPT框架》
- [SHEET]《项目总结框架》
- [SHEET]《项目汇报框架》

## KB-FULL-8FC1AF9DE362｜SRC｜新媒体推广营销执行排期表.xlsx（1/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.12 项目管理/绩效/排期（17份）
- SRC｜新媒体推广营销执行排期表.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28486
- 28509
platforms:
- platform_agnostic
stages:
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
- SRC
- 风险
- 检索
is_reusable_template: false
```

- **分类**：项目管理/绩效/排期
- **结构**：工作表：3月执行排期
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-E026BAFC11C7｜SRC｜新媒体月度工作计划进度表.xlsx（1/3）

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
- wechat_mp
stages:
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
- 公众号
- SRC
- 风险
- 检索
is_reusable_template: false
```

- **分类**：项目管理/绩效/排期
- **结构**：工作表：新媒体月度工作进度表（公众号-文档干货库）
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-13DB3B4FF74E｜SRC｜线上开课SOP框架样例.xlsx（1/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.12 项目管理/绩效/排期（17份）
- SRC｜线上开课SOP框架样例.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28532
- 28557
platforms:
- platform_agnostic
stages:
- risk_compliance
- private_domain_crm
- knowledge_governance
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- SRC
- 风险
- 社群
- 检索
is_reusable_template: false
```

- **分类**：项目管理/绩效/排期
- **结构**：工作表：SOP框架样例1-用户生命周期；SOP框架样例2-时间逻辑；SOP框架样例3-长生命周期社群
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-523CBC5329AA｜SRC｜产品运营计划方案（模板）.xlsx（1/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.13 其他行业案例（8份）
- SRC｜产品运营计划方案（模板）.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28612
- 28637
platforms:
- platform_agnostic
stages:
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
- SRC
- 风险
- 检索
is_reusable_template: false
```

- **分类**：其他行业案例
- **结构**：工作表：整体思路；产品研发期；产品种子期——内测期；产品成长期——爆发期；产品成熟期
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-98B5D6F34D02｜SRC｜引流课设计画布（参考）.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.13 其他行业案例（8份）
- SRC｜引流课设计画布（参考）.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28690
- 28709
platforms:
- wechat_mp
stages:
- risk_compliance
- knowledge_governance
- conversion
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 公众号
- SRC
- SHEET
- 风险
- 检索
- 成交
is_reusable_template: false
```

- **分类**：其他行业案例
- **结构**：工作表：Sheet1
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 引流课设计画布
- 步骤1:寻找认知失衡点
- 用户原来的认知 | 你希望植入的新认知
- 新旧认知有哪些冲突
- 哪些现象/数据/人物可以证明你的新认知
- 步骤2:购买动力
- 为啥现在就买？ | 精品学习资料全部免费！加入运营成长学习联盟（公众号:chinaogu），积累比学习资料更重要的成长资源。
- 步骤3:打消顾虑
- 用户可能的疑虑 | 说服打消疑虑
- 步骤4:成交环节
- 获利心理 | 精品学习资料全部免费！加入运营成长学习联盟（公众号:chinaogu），积累比学习资料更重要的成长资源。

## KB-FULL-379E362DF7C0｜44.2 知识冲突处理

```yaml
title_path:
- 44. 增补融合版最终使用协议
- 44.2 知识冲突处理
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28793
- 28801
platforms:
- platform_agnostic
stages:
- risk_compliance
- business_strategy
- automation_workflow
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 业务目标
- 禁止
- 实验
- 合规
is_reusable_template: false
```

- 当前官方规则优先于历史模板。
- 已批准企业制度优先于通用经验。
- 同一主题多个模板冲突时，以业务目标、用户价值、数据口径和合规为判断基础。
- 固定阈值没有项目基线支持时，降级为实验假设。
- 原始话术涉及夸大、群发、群托、虚假晒单或虚假稀缺时，禁止执行。
- 无法读取、来源不明或事实不足时，Agent必须说明缺口，不能补造。

## KB-FULL-FD6CA7E97914｜44.3 输出质量要求

```yaml
title_path:
- 44. 增补融合版最终使用协议
- 44.3 输出质量要求
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28802
- 28820
platforms:
- platform_agnostic
stages:
- risk_compliance
- analytics_review
- engagement
content_type: schema
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 复盘
- 业务目标
- RACI
- 风险
- 合规
- 人设
- 互动
is_reusable_template: false
```

任何面向团队的方案都应至少包含：

- 背景和问题
- 用户和业务目标
- 策略依据
- 全链路流程
- 分阶段排期
- RACI
- 物料和字段
- 数据与公式
- 风险与合规
- 异常处理
- 预算与单位经济
- 复盘和知识回写

只输出“持续更新、加强互动、打造人设、做好复盘”等抽象建议，视为不合格。

## KB-XIXI-281918FC07C4｜3.4 项目风险评分 [E1]

```yaml
title_path:
- 3. 阶段0—1：项目进入与项目筛选
- 3.4 项目风险评分 [E1]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 186
- 207
platforms:
- platform_agnostic
stages:
- risk_compliance
- user_research
- business_strategy
content_type: risk_control
evidence_labels:
- E1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 风险
- 项目筛选
- E1
- 需求
is_reusable_template: false
```

```text
项目可行性 = 业务真实性 × 产品清晰度 × 市场需求 × IP配合度 × 内容供给 × 团队承接
```

任何一项接近0，整体项目都可能失败。Agent不应用其他强项掩盖致命短板。

建议评分：

```yaml
project_score:
  business_viability: 0-5
  product_clarity: 0-5
  market_demand: 0-5
  ip_cooperation: 0-5
  content_supply: 0-5
  delivery_capacity: 0-5
  compliance_risk: 0-5  # 分数越高风险越高
  recommendation: "accept|pilot|delay|reject"
```

## KB-XIXI-58BACA7EA966｜12.6 划稿质量判断

```yaml
title_path:
- 12. 阶段10：素材管理与划稿
- 12.6 划稿质量判断
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 890
- 901
platforms:
- platform_agnostic
stages:
- risk_compliance
- editing_packaging
- title_hook
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 素材管理
- 划稿
- 风险
- 开头
- 合规
is_reusable_template: false
```

单条成片应回答：

- 主题是否只有一个；
- 开头是否立即进入问题；
- 结论是否足够清晰；
- 是否有原因、例子和结果；
- 是否保留IP真实口吻；
- 是否存在事实和合规风险；
- 结尾是否自然，不强行营销。

## KB-XIXI-30F308DF1C83｜21.12 矩阵停止条件

```yaml
title_path:
- 21. 阶段16：矩阵号搭建系统
- 21.12 矩阵停止条件
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1773
- 1783
platforms:
- platform_agnostic
stages:
- risk_compliance
- matrix_scaling
- engagement
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 矩阵
- 风险
- 评论
- 线索
- 私信
- 合规
is_reusable_template: false
```

- 内容严重同质化；
- 主号供给被拖垮；
- 无法区分账号价值；
- 线索重复且质量下降；
- 生产成本持续高于增量收益；
- 账号安全或合规风险增加；
- 团队无法维护评论、私信和数据；
- 产品和交付承接不住。

## KB-XIXI-AAEB8DC91D59｜23.3 RACI

```yaml
title_path:
- 23. 阶段18：团队协作与运营机制
- 23.3 RACI
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1924
- 1934
platforms:
- wechat_private
stages:
- risk_compliance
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
- 销售
- 矩阵
- 剪辑
- RACI
- IP
- 选题
- 私域
- 拍摄
- 投流
- 投放
- 审核
- 定位
- 合规
- 发布
is_reusable_template: false
```

| 任务 | 负责人R | 最终负责A | 协作C | 知会I |
|---|---|---|---|---|
| 定位 | 主编导 | 项目负责人/IP | 产品、销售 | 剪辑运营 |
| 选题 | 策划编导 | 项目负责人 | IP、私域、数据 | 剪辑 |
| 拍摄 | 编导/摄影 | 主编导 | IP | 运营 |
| 审核 | 主编导 | IP/品牌负责人 | 合规 | 发布运营 |
| 投流 | 投放 | 项目负责人 | 内容、销售 | 财务 |
| 矩阵 | 矩阵负责人 | 业务负责人 | 全团队 | IP |

## KB-XIXI-0AAD6779E018｜24.1 课程明确风险 [C1]

```yaml
title_path:
- 24. 合规与风险
- 24.1 课程明确风险 [C1]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1939
- 1949
platforms:
- platform_agnostic
stages:
- risk_compliance
- paid_growth
- editing_packaging
content_type: risk_control
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 风险
- C1
- 投流
- 字幕
- 合规
is_reusable_template: false
```

- 政治敏感；
- 国家领导人等高风险内容；
- 宗教敏感；
- 违规站外引流；
- 诱导投资；
- 夸张金钱表达；
- 敏感词直接放字幕；
- 内容敏感时继续加大投流。

## KB-XIXI-AC148A34704B｜24.2 违规处理四步 [C1]

```yaml
title_path:
- 24. 合规与风险
- 24.2 违规处理四步 [C1]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1950
- 1956
platforms:
- platform_agnostic
stages:
- risk_compliance
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 合规
- C1
- 风险
is_reusable_template: false
```

1. 找具体原因；
2. 判断能否申诉；
3. 确认受影响的流量形式；
4. 暂停问题动作，继续积累合规素材。

## KB-XIXI-586987E308AE｜24.3 内容事实审核

```yaml
title_path:
- 24. 合规与风险
- 24.3 内容事实审核
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1957
- 1969
platforms:
- platform_agnostic
stages:
- risk_compliance
- script_copy
- publishing_distribution
content_type: risk_control
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- 风险
- 审核
- 脚本
- 版权
- 合规
- 发布
is_reusable_template: false
```

发布前确认：

- 人物经历真实；
- 数字来源清楚；
- 客户案例已授权；
- 医疗、金融、法律等高风险领域由专业人员审核；
- 不承诺不可控结果；
- 不泄露个人信息；
- 不侵犯版权和肖像；
- 不直接复制他人脚本和素材。

## KB-XIXI-44F2967E3911｜产品内容映射表

```yaml
title_path:
- 31. 专题强化一：从零到一的全流程内容策划系统
- 31.4 步骤2：产品与成交路径反推内容
- 产品内容映射表
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2483
- 2493
platforms:
- platform_agnostic
stages:
- risk_compliance
- conversion
- automation_workflow
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 工作流
- 风险
- 成交
- 复盘
- 合规
is_reusable_template: false
```

| 产品信息 | 要转译成的内容 | 例子 |
|---|---|---|
| 功能 | 使用场景和解决步骤 | “遇到X问题，先做哪三步” |
| 效果 | 过程证据和前后变化 | 案例复盘、方法拆解 |
| 专业性 | 判断标准和行业洞察 | 误区、评估框架、趋势判断 |
| 服务过程 | 幕后、交付、协作 | 现场记录、客户沟通、工作流 |
| 价格 | 价值构成和适用人群 | 谁适合、谁不适合、成本比较 |
| 风险 | 边界、条件和不适用场景 | 反向筛选、合规说明 |

## KB-XIXI-26FF6942D1ED｜39.1 真实性边界

```yaml
title_path:
- 39. 七课内容覆盖与证据说明
- 39.1 真实性边界
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4107
- 4115
platforms:
- platform_agnostic
stages:
- risk_compliance
- paid_growth
- knowledge_governance
content_type: metric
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
- SOP
- 报价
- 投放
- 审核
- 字幕
is_reusable_template: false
```

- 本文不是逐字字幕全文；
- C1用于标记课程明确表达；
- C2用于标记课程案例和多个内容片段的结构化归纳；
- E1用于把课程方法变成Agent、SOP、数据库和RAG可执行结构；
- 无法确认的PPT小字、口头数字和不完整句子不补写；
- 平台机制、审核、投放、报价和阈值必须在实际执行时核验最新信息。

## KB-XIXI-00E90913E4CC｜4.12 本课Agent执行规则

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.12 本课Agent执行规则
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4755
- 4765
platforms:
- platform_agnostic
stages:
- risk_compliance
- topic_planning
- paid_growth
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 事实核验
- 热点
- 放量
- 成交
- 审核
- 商业
- 合规
is_reusable_template: false
```

1. 不把“爆款”定义为唯一目标，必须同时判断受众、信任和业务价值。
2. 不把岗位名称直接等同于能力级别，应根据承担链路和可验证结果判断。
3. 不使用课程收入、播放量和成交案例作收益保证。
4. 平台差异是策略参考，不是对所有用户行为的绝对描述。
5. 热点内容必须完成事实核验、价值观审核和平台合规检查。
6. 商业植入必须与真实使用场景、客户问题和IP身份一致。
7. 所有带年份的平台结论都应标注时间，并在执行前更新。
8. 输出职业建议时，应区分“执行能力、操盘能力、获客能力和经营能力”。

## KB-XIXI-624D7C5CD236｜8.9 内容合规

```yaml
title_path:
- 八、第5课：账号运营与直播
- 8.9 内容合规
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5538
- 5548
platforms:
- xhs
stages:
- risk_compliance
- live_streaming
content_type: risk_control
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 小红书
- 风险
- 直播
- 合规
is_reusable_template: false
```

课程明确提示：

- 不碰政治敏感内容；
- 不谈国家领导人等高风险内容；
- 不碰宗教敏感内容；
- 不违规站外引流；
- 不诱导投资；
- 小红书尤其减少夸张金钱表达。

## KB-XIXI-BE7F297EA6D7｜8.10.1 审核技巧

```yaml
title_path:
- 八、第5课：账号运营与直播
- 8.10 审核技巧与违规处理
- 8.10.1 审核技巧
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5551
- 5556
platforms:
- platform_agnostic
stages:
- risk_compliance
- paid_growth
- live_streaming
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 审核
- 投流
- 直播
- 字幕
is_reusable_template: false
```

- 敏感词尽量不要直接打在字幕中；
- 可参与平台官方活动；
- 内容感觉敏感时不要加大投流，投流可能触发更严格审核。

## KB-XIXI-DF84EAB6D1AA｜8.10.2 违规处理四步

```yaml
title_path:
- 八、第5课：账号运营与直播
- 8.10 审核技巧与违规处理
- 8.10.2 违规处理四步
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5557
- 5563
platforms:
- platform_agnostic
stages:
- risk_compliance
- live_streaming
- interview_shooting
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 拍摄
- 审核
- 合规
is_reusable_template: false
```

1. 找到具体违规原因；
2. 判断是否可以申诉；
3. 确认哪类流量受到影响，短视频受限时可评估直播等其他内容形式；
4. 暂停问题动作，继续拍摄并积累合规素材。

## KB-XIXI-ABF7662E7278｜9.1.5 合作＋对赌

```yaml
title_path:
- 九、第6课：谈单演练篇
- 9.1.5 合作＋对赌
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5761
- 5764
platforms:
- platform_agnostic
stages:
- risk_compliance
- business_strategy
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- 风险
- 谈单
is_reusable_template: false
```

高投入、团队整体进入、约定阶段结果的模式。优点是起量快，缺点是资源和能力要求高，法律与财务风险也大。

## KB-XIXI-F2D171C3561A｜判断规则与策略

```yaml
title_path:
- 深度模块：项目与商业前置深拆
- 项目与商业前置深拆-01｜项目可行性六维诊断
- 判断规则与策略
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 6393
- 6400
platforms:
- platform_agnostic
stages:
- risk_compliance
- business_strategy
- paid_growth
content_type: platform_rule
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 商业
- 风险
- 隐私
- 销售
- 选题
- 版权
- 投流
- 归因
- 开头
- 广告
- 审核
- 定位
- 发布
- 剪辑
is_reusable_template: false
```

- **证据优先**：没有案例、数据、录屏、用户原话或明确课程依据时，结论只能标记为假设。
- **单变量迭代**：一轮测试同时大改定位、选题、开头、剪辑和投流，会导致无法归因；每轮只控制少量关键变量。
- **业务一致**：流量动作必须与目标用户、产品、交付和销售能力一致。高曝光但用户错位，应视为无效增长。
- **可持续性**：任何方法都要检查IP是否能持续表达、团队是否能持续生产、成本是否能长期承担。
- **平台时效**：涉及平台规则、广告产品、审核要求和流量阈值时，执行前必须核验当前官方说明。
- **风险边界**：涉及隐私、医疗、金融、教育承诺、未成年人、肖像、版权或客户商业秘密时，先审查再发布。

## KB-XIXI-3A7CC783FC7C｜项目与商业前置深拆-05｜合规与声誉风险前置审计

```yaml
title_path:
- 深度模块：项目与商业前置深拆
- 项目与商业前置深拆-05｜合规与声誉风险前置审计
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 6677
- 6680
platforms:
- platform_agnostic
stages:
- risk_compliance
- business_strategy
- live_streaming
content_type: guidance
evidence_labels:
- C1
- E1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 商业
- E1
- C1
- 风险
- 直播
- 合规
is_reusable_template: false
```

**知识来源与属性：** 第5课账号运营与直播；[C1+E1+外部补充]

## KB-XIXI-D92EDABCFDA7｜目标

```yaml
title_path:
- 深度模块：项目与商业前置深拆
- 项目与商业前置深拆-05｜合规与声誉风险前置审计
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 6681
- 6683
platforms:
- platform_agnostic
stages:
- risk_compliance
- business_strategy
- topic_planning
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- 风险
- 商业
- 隐私
- 选题
- 直播
- 合规
is_reusable_template: false
```

在选题、案例、承诺、素材和直播前识别违法违规、侵权、隐私与品牌声誉风险。

## KB-XIXI-9778DA4BF93D｜前置输入

```yaml
title_path:
- 深度模块：项目与商业前置深拆
- 项目与商业前置深拆-05｜合规与声誉风险前置审计
- 前置输入
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 6684
- 6686
platforms:
- platform_agnostic
stages:
- risk_compliance
- business_strategy
- paid_growth
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- 商业
- 风险
- 版权
- 广告
- 合规
is_reusable_template: false
```

行业资质、广告用语、客户案例授权、音乐图片版权、敏感词、平台规范。

## KB-XIXI-49031E7F86EE｜目标

```yaml
title_path:
- 深度模块：账号运营与分发深拆
- 账号运营与分发深拆-09｜账号健康与内容合规巡检
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 10567
- 10569
platforms:
- platform_agnostic
stages:
- risk_compliance
- publishing_distribution
- engagement
content_type: platform_rule
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 分发
- 风险
- 合规
- 互动
is_reusable_template: false
```

持续检查违规风险、授权、异常互动和账号权限。

## KB-XIXI-C406ED9A8AB6｜外部信息使用规则

```yaml
title_path:
- 外部官方资料补充与时效性说明
- 外部信息使用规则
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 17026
- 17033
platforms:
- platform_agnostic
stages:
- risk_compliance
- publishing_distribution
- paid_growth
content_type: risk_control
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 投放
- 审核
- 发布
is_reusable_template: false
```

1. 只把平台官方、监管机构和产品官方帮助中心作为规则类高优先级来源。
2. 第三方案例只能作为假设和灵感，不得作为平台机制的确定性证据。
3. 所有平台功能、收费、审核、流量、投放和账号规则均记录发布日期与核验日期。
4. Agent回答“现在是否支持、目前门槛、最新政策、当前价格”时必须联网核验。
5. 官方资料与课程经验冲突时，不直接删除课程经验，而是标记适用时期与当前差异。

## KB-XIXI-A9E04318615D｜项目筛选检查清单｜版本1

```yaml
title_path:
- 逐环节执行检查清单库
- 项目筛选检查清单｜版本1
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 17814
- 17829
platforms:
- platform_agnostic
stages:
- risk_compliance
- knowledge_governance
- conversion
content_type: checklist
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- agent
- 项目筛选
- 转化
- 业务目标
- 知识库
- 风险
- 隐私
- 版权
- 检索
- 指标
- 归因
- 广告
is_reusable_template: false
```

- [ ] 已明确本环节唯一业务目标，并能说明它与上游和下游的关系。
- [ ] 已列出必要输入、缺失信息、负责人、截止日期和证据位置。
- [ ] 已区分课程明确知识、案例归纳、工程化建议和外部时效性规则。
- [ ] 已用一个真实项目样本验证表单是否可填写，而非停留在空模板。
- [ ] 已设置通过、试验、调整、停止四类状态及其触发条件。
- [ ] 已明确最小执行动作，能够在一个工作周期内产生可观察结果。
- [ ] 已记录版本号，避免多人协作时使用不同稿件。
- [ ] 已检查是否存在用户错位、产品错位、证据不足或转化承接断裂。
- [ ] 已检查版权、隐私、肖像、广告承诺和平台规范。
- [ ] 已定义过程、内容、业务、效率和风险指标。
- [ ] 已保留成功样本、失败样本和边界样本，供Agent后续检索。
- [ ] 已把结论转化为下一步动作，且每个动作有负责人和验收标准。

**版本1重点：** 本轮不追求同时优化所有问题，只选择一个最关键变量。完成后记录“原始状态—动作—结果—归因—下一步”，防止知识库只积累结论而缺少过程证据。

## KB-XIXI-48A4F9522A04｜项目筛选检查清单｜版本2

```yaml
title_path:
- 逐环节执行检查清单库
- 项目筛选检查清单｜版本2
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 18326
- 18341
platforms:
- platform_agnostic
stages:
- risk_compliance
- knowledge_governance
- conversion
content_type: checklist
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- agent
- 项目筛选
- 转化
- 业务目标
- 知识库
- 风险
- 隐私
- 版权
- 检索
- 指标
- 归因
- 广告
is_reusable_template: false
```

- [ ] 已明确本环节唯一业务目标，并能说明它与上游和下游的关系。
- [ ] 已列出必要输入、缺失信息、负责人、截止日期和证据位置。
- [ ] 已区分课程明确知识、案例归纳、工程化建议和外部时效性规则。
- [ ] 已用一个真实项目样本验证表单是否可填写，而非停留在空模板。
- [ ] 已设置通过、试验、调整、停止四类状态及其触发条件。
- [ ] 已明确最小执行动作，能够在一个工作周期内产生可观察结果。
- [ ] 已记录版本号，避免多人协作时使用不同稿件。
- [ ] 已检查是否存在用户错位、产品错位、证据不足或转化承接断裂。
- [ ] 已检查版权、隐私、肖像、广告承诺和平台规范。
- [ ] 已定义过程、内容、业务、效率和风险指标。
- [ ] 已保留成功样本、失败样本和边界样本，供Agent后续检索。
- [ ] 已把结论转化为下一步动作，且每个动作有负责人和验收标准。

**版本2重点：** 本轮不追求同时优化所有问题，只选择一个最关键变量。完成后记录“原始状态—动作—结果—归因—下一步”，防止知识库只积累结论而缺少过程证据。

## KB-XIXI-DF81C57F522C｜项目筛选检查清单｜版本3

```yaml
title_path:
- 逐环节执行检查清单库
- 项目筛选检查清单｜版本3
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 18838
- 18853
platforms:
- platform_agnostic
stages:
- risk_compliance
- knowledge_governance
- conversion
content_type: checklist
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- agent
- 项目筛选
- 转化
- 业务目标
- 知识库
- 风险
- 隐私
- 版权
- 检索
- 指标
- 归因
- 广告
is_reusable_template: false
```

- [ ] 已明确本环节唯一业务目标，并能说明它与上游和下游的关系。
- [ ] 已列出必要输入、缺失信息、负责人、截止日期和证据位置。
- [ ] 已区分课程明确知识、案例归纳、工程化建议和外部时效性规则。
- [ ] 已用一个真实项目样本验证表单是否可填写，而非停留在空模板。
- [ ] 已设置通过、试验、调整、停止四类状态及其触发条件。
- [ ] 已明确最小执行动作，能够在一个工作周期内产生可观察结果。
- [ ] 已记录版本号，避免多人协作时使用不同稿件。
- [ ] 已检查是否存在用户错位、产品错位、证据不足或转化承接断裂。
- [ ] 已检查版权、隐私、肖像、广告承诺和平台规范。
- [ ] 已定义过程、内容、业务、效率和风险指标。
- [ ] 已保留成功样本、失败样本和边界样本，供Agent后续检索。
- [ ] 已把结论转化为下一步动作，且每个动作有负责人和验收标准。

**版本3重点：** 本轮不追求同时优化所有问题，只选择一个最关键变量。完成后记录“原始状态—动作—结果—归因—下一步”，防止知识库只积累结论而缺少过程证据。

## KB-XIXI-613B16A6650D｜项目筛选检查清单｜版本4

```yaml
title_path:
- 逐环节执行检查清单库
- 项目筛选检查清单｜版本4
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 19350
- 19365
platforms:
- platform_agnostic
stages:
- risk_compliance
- knowledge_governance
- conversion
content_type: checklist
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- agent
- 项目筛选
- 转化
- 业务目标
- 知识库
- 风险
- 隐私
- 版权
- 检索
- 指标
- 归因
- 广告
is_reusable_template: false
```

- [ ] 已明确本环节唯一业务目标，并能说明它与上游和下游的关系。
- [ ] 已列出必要输入、缺失信息、负责人、截止日期和证据位置。
- [ ] 已区分课程明确知识、案例归纳、工程化建议和外部时效性规则。
- [ ] 已用一个真实项目样本验证表单是否可填写，而非停留在空模板。
- [ ] 已设置通过、试验、调整、停止四类状态及其触发条件。
- [ ] 已明确最小执行动作，能够在一个工作周期内产生可观察结果。
- [ ] 已记录版本号，避免多人协作时使用不同稿件。
- [ ] 已检查是否存在用户错位、产品错位、证据不足或转化承接断裂。
- [ ] 已检查版权、隐私、肖像、广告承诺和平台规范。
- [ ] 已定义过程、内容、业务、效率和风险指标。
- [ ] 已保留成功样本、失败样本和边界样本，供Agent后续检索。
- [ ] 已把结论转化为下一步动作，且每个动作有负责人和验收标准。

**版本4重点：** 本轮不追求同时优化所有问题，只选择一个最关键变量。完成后记录“原始状态—动作—结果—归因—下一步”，防止知识库只积累结论而缺少过程证据。

## KB-XIXI-2720589BB816｜项目筛选检查清单｜版本5

```yaml
title_path:
- 逐环节执行检查清单库
- 项目筛选检查清单｜版本5
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 19862
- 19877
platforms:
- platform_agnostic
stages:
- risk_compliance
- knowledge_governance
- conversion
content_type: checklist
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- agent
- 项目筛选
- 转化
- 业务目标
- 知识库
- 风险
- 隐私
- 版权
- 检索
- 指标
- 归因
- 广告
is_reusable_template: false
```

- [ ] 已明确本环节唯一业务目标，并能说明它与上游和下游的关系。
- [ ] 已列出必要输入、缺失信息、负责人、截止日期和证据位置。
- [ ] 已区分课程明确知识、案例归纳、工程化建议和外部时效性规则。
- [ ] 已用一个真实项目样本验证表单是否可填写，而非停留在空模板。
- [ ] 已设置通过、试验、调整、停止四类状态及其触发条件。
- [ ] 已明确最小执行动作，能够在一个工作周期内产生可观察结果。
- [ ] 已记录版本号，避免多人协作时使用不同稿件。
- [ ] 已检查是否存在用户错位、产品错位、证据不足或转化承接断裂。
- [ ] 已检查版权、隐私、肖像、广告承诺和平台规范。
- [ ] 已定义过程、内容、业务、效率和风险指标。
- [ ] 已保留成功样本、失败样本和边界样本，供Agent后续检索。
- [ ] 已把结论转化为下一步动作，且每个动作有负责人和验收标准。

**版本5重点：** 本轮不追求同时优化所有问题，只选择一个最关键变量。完成后记录“原始状态—动作—结果—归因—下一步”，防止知识库只积累结论而缺少过程证据。

## KB-XIXI-54DE9A0C8143｜项目筛选检查清单｜版本6

```yaml
title_path:
- 逐环节执行检查清单库
- 项目筛选检查清单｜版本6
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 20374
- 20389
platforms:
- platform_agnostic
stages:
- risk_compliance
- knowledge_governance
- conversion
content_type: checklist
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- agent
- 项目筛选
- 转化
- 业务目标
- 知识库
- 风险
- 隐私
- 版权
- 检索
- 指标
- 归因
- 广告
is_reusable_template: false
```

- [ ] 已明确本环节唯一业务目标，并能说明它与上游和下游的关系。
- [ ] 已列出必要输入、缺失信息、负责人、截止日期和证据位置。
- [ ] 已区分课程明确知识、案例归纳、工程化建议和外部时效性规则。
- [ ] 已用一个真实项目样本验证表单是否可填写，而非停留在空模板。
- [ ] 已设置通过、试验、调整、停止四类状态及其触发条件。
- [ ] 已明确最小执行动作，能够在一个工作周期内产生可观察结果。
- [ ] 已记录版本号，避免多人协作时使用不同稿件。
- [ ] 已检查是否存在用户错位、产品错位、证据不足或转化承接断裂。
- [ ] 已检查版权、隐私、肖像、广告承诺和平台规范。
- [ ] 已定义过程、内容、业务、效率和风险指标。
- [ ] 已保留成功样本、失败样本和边界样本，供Agent后续检索。
- [ ] 已把结论转化为下一步动作，且每个动作有负责人和验收标准。

**版本6重点：** 本轮不追求同时优化所有问题，只选择一个最关键变量。完成后记录“原始状态—动作—结果—归因—下一步”，防止知识库只积累结论而缺少过程证据。

## KB-XIXI-D14ABB8B46AF｜项目筛选检查清单｜版本7

```yaml
title_path:
- 逐环节执行检查清单库
- 项目筛选检查清单｜版本7
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 20886
- 20901
platforms:
- platform_agnostic
stages:
- risk_compliance
- knowledge_governance
- conversion
content_type: checklist
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- agent
- 项目筛选
- 转化
- 业务目标
- 知识库
- 风险
- 隐私
- 版权
- 检索
- 指标
- 归因
- 广告
is_reusable_template: false
```

- [ ] 已明确本环节唯一业务目标，并能说明它与上游和下游的关系。
- [ ] 已列出必要输入、缺失信息、负责人、截止日期和证据位置。
- [ ] 已区分课程明确知识、案例归纳、工程化建议和外部时效性规则。
- [ ] 已用一个真实项目样本验证表单是否可填写，而非停留在空模板。
- [ ] 已设置通过、试验、调整、停止四类状态及其触发条件。
- [ ] 已明确最小执行动作，能够在一个工作周期内产生可观察结果。
- [ ] 已记录版本号，避免多人协作时使用不同稿件。
- [ ] 已检查是否存在用户错位、产品错位、证据不足或转化承接断裂。
- [ ] 已检查版权、隐私、肖像、广告承诺和平台规范。
- [ ] 已定义过程、内容、业务、效率和风险指标。
- [ ] 已保留成功样本、失败样本和边界样本，供Agent后续检索。
- [ ] 已把结论转化为下一步动作，且每个动作有负责人和验收标准。

**版本7重点：** 本轮不追求同时优化所有问题，只选择一个最关键变量。完成后记录“原始状态—动作—结果—归因—下一步”，防止知识库只积累结论而缺少过程证据。

## KB-XIXI-4EACEC9315CB｜项目筛选检查清单｜版本8

```yaml
title_path:
- 逐环节执行检查清单库
- 项目筛选检查清单｜版本8
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 21398
- 21413
platforms:
- platform_agnostic
stages:
- risk_compliance
- knowledge_governance
- conversion
content_type: checklist
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- agent
- 项目筛选
- 转化
- 业务目标
- 知识库
- 风险
- 隐私
- 版权
- 检索
- 指标
- 归因
- 广告
is_reusable_template: false
```

- [ ] 已明确本环节唯一业务目标，并能说明它与上游和下游的关系。
- [ ] 已列出必要输入、缺失信息、负责人、截止日期和证据位置。
- [ ] 已区分课程明确知识、案例归纳、工程化建议和外部时效性规则。
- [ ] 已用一个真实项目样本验证表单是否可填写，而非停留在空模板。
- [ ] 已设置通过、试验、调整、停止四类状态及其触发条件。
- [ ] 已明确最小执行动作，能够在一个工作周期内产生可观察结果。
- [ ] 已记录版本号，避免多人协作时使用不同稿件。
- [ ] 已检查是否存在用户错位、产品错位、证据不足或转化承接断裂。
- [ ] 已检查版权、隐私、肖像、广告承诺和平台规范。
- [ ] 已定义过程、内容、业务、效率和风险指标。
- [ ] 已保留成功样本、失败样本和边界样本，供Agent后续检索。
- [ ] 已把结论转化为下一步动作，且每个动作有负责人和验收标准。

**版本8重点：** 本轮不追求同时优化所有问题，只选择一个最关键变量。完成后记录“原始状态—动作—结果—归因—下一步”，防止知识库只积累结论而缺少过程证据。
