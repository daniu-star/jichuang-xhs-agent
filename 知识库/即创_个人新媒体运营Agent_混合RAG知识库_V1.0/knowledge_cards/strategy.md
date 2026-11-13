---
title: 即创混合RAG知识卡｜strategy
schema_version: 1.0.0
build_date: 2026-07-29
chunk_count: 73
---

# strategy 知识卡

> 每个二级标题对应一个可独立检索的知识块。JSONL与SQLite中的chunk_id与此处一致。

## KB-AUTO-AA1354C9527F｜0.2 本知识库不支持的错误做法

```yaml
title_path:
- 0. 文档定位与使用方法
- 0.2 本知识库不支持的错误做法
source_id: automation_ops
source_file: 自动化新媒体运营_RAG知识库_25万字_完整版(3).md
source_lines:
- 52
- 60
platforms:
- platform_agnostic
stages:
- account_positioning
- risk_compliance
- publishing_distribution
content_type: risk_control
evidence_labels:
- E1
status: blocked_reference
time_sensitive: true
requires_verification: true
risk_level: critical
keywords:
- 品牌声音
- 事实核验
- 自动化
- 知识库
- 风险
- 私信
- 定位
- 发布
is_reusable_template: false
```

- 未经平台授权，用模拟浏览器、盗用Cookie或逆向接口批量发帖。
- 自动抓取、购买或滥用个人信息，批量私信、骚扰、刷量、刷评、刷粉。
- 让模型直接发布法律、医疗、金融、政治、公共安全等高风险内容而无人审。
- 通过自动化复制他人作品、洗稿、搬运或去除权利标识。
- 用虚假案例、伪造数据、虚构客户评价制造社会证明。
- 仅追求“产量”，忽略品牌声音、事实核验、平台语境和用户关系。

## KB-FULL-9EBD10955C3C｜5.1 定位不是一句简介，而是一组取舍

```yaml
title_path:
- 5. 账号战略、定位与IP系统
- 5.1 定位不是一句简介，而是一组取舍
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 204
- 211
platforms:
- platform_agnostic
stages:
- account_positioning
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 定位
- 账号战略
- 账号定位
is_reusable_template: false
```

账号定位必须同时确定：服务谁、不服务谁；解决什么问题、不承诺什么；主平台是什么、辅助平台是什么；内容获取什么流量、承接什么产品；IP的可信来源是什么；团队能否连续生产；成功用什么数据衡量。

推荐定位句式：

> 我们帮助【具体情境中的具体人群】，解决【高频且有代价的问题】，通过【独特方法、资源或经历】，提供【可验证结果】，并明确【不适用边界】。

## KB-FULL-18432E66D052｜5.3 IP人格六维

```yaml
title_path:
- 5. 账号战略、定位与IP系统
- 5.3 IP人格六维
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 222
- 232
platforms:
- platform_agnostic
stages:
- account_positioning
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 账号战略
- ip人格
- 定位
is_reusable_template: false
```

- 专业身份：为什么有资格讲。
- 经历资产：走过什么路，承担过什么结果。
- 价值立场：相信什么、反对什么、为什么。
- 表达习惯：语言速度、口头标签、幽默、锋利或温度。
- 可见生活：哪些真实工作与生活片段能增强可信度。
- 边界缺口：坦诚哪些不懂、不做或正在学习。

IP不能只由“标签”组成。每个标签必须有行为证据，例如“严谨”要通过引用、测试、纠错和承认不确定性体现；“真诚”要通过具体失败、数字、代价和限制体现。

## KB-FULL-53D2F7F1AC18｜5.4 超级符号重构

```yaml
title_path:
- 5. 账号战略、定位与IP系统
- 5.4 超级符号重构
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 233
- 241
platforms:
- platform_agnostic
stages:
- account_positioning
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
- 账号战略
- BI
- 栏目
- 开场
- 封面
- 实验
- 定位
is_reusable_template: false
```

原表的MI/BI/VI可升级为：

- MI理念：稳定的价值主张与判断原则。
- BI行为：固定栏目、开场动作、实验、回应用户的方式。
- VI视觉：头像、字体、版式、服装、场景、封面和色彩。
- AI品牌语料：禁用词、常用词、句式、语气、案例偏好和审美反例。

## KB-FULL-F5EECAA7280A｜5.5 定位验收

```yaml
title_path:
- 5. 账号战略、定位与IP系统
- 5.5 定位验收
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 242
- 245
platforms:
- platform_agnostic
stages:
- account_positioning
- topic_planning
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 定位
- 选题
- 账号战略
is_reusable_template: false
```

在正式生产前，用20个真实选题测试定位。若团队无法稳定提出20个不重复且与业务相关的选题，说明定位过窄、过空或缺少素材。邀请5—10名目标用户阅读账号一页纸，记录他们是否能在30秒内回答“这个账号为谁、讲什么、为什么可信、下一步能做什么”。

## KB-FULL-8287AF86CC6D｜SOP-011｜账号定位工作坊

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-011｜账号定位工作坊
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 922
- 936
platforms:
- platform_agnostic
stages:
- account_positioning
- risk_compliance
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
- 定位
- 风险
- 选题
- 账号定位
- 指标
- SOP-011
- H1
- E1
- 隐私
- 竞品
- 版权
- 检索
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 研究完成 |
| 必要输入 | 画像、竞品、产品、资源 |
| 执行步骤 | 生成3套定位；用20个选题、5个用户和承接路径验证；选定一套 |
| 交付物 | 定位一页纸 |
| 主要指标 | 用户理解率、选题可持续 |
| 关键风险 | 定位过宽或口号化 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“定位过宽或口号化”发生，立即暂停自动推进并升级。

## KB-FULL-19CF7B867643｜DIAG-002｜播放高但关注低

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-002｜播放高但关注低
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2281
- 2287
platforms:
- platform_agnostic
stages:
- account_positioning
- topic_planning
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- 账号定位
- DIAG-002
- 禁止
- 栏目
- 定位
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：检查账号定位和主页是否清楚，内容是否一次性娱乐或过宽；在内容中建立连续栏目和可信理由，而非生硬喊关注。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-0F8A91ABC461｜账号战略卡

```yaml
title_path:
- 22. 核心表单、字段与数据字典
- 账号战略卡
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2568
- 2573
platforms:
- platform_agnostic
stages:
- account_positioning
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 账号战略
is_reusable_template: false
```

字段：`account_id`, `role`, `platform`, `audience`, `problem`, `promise`, `method`, `proof`, `persona`, `content_pillars`, `keywords`, `cta`, `monetization`, `boundaries`, `metrics`。

填写规则：每个字段有定义和数据类型；不得用“其他”“差不多”“看情况”替代关键信息；涉及用户、事实、价格、授权和平台ID时保留原始证据；状态和负责人不能为空；过期字段设置复核日期。

## KB-FULL-94FE4D36C347｜31. 创始人IP全域操盘系统

```yaml
title_path:
- 31. 创始人IP全域操盘系统
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20511
- 20514
platforms:
- platform_agnostic
stages:
- account_positioning
- user_research
- knowledge_governance
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 定位
- 知识库
- 需求
- 成交
is_reusable_template: false
```

《2025创始人IP全域操盘地图》将IP工作拆为经历、成就事件、能力圈、定位标签、市场需求、产品、定位金字塔、个人故事、视觉和成交主张。本知识库将其升级为“人格资产—专业资产—证据资产—产品资产—渠道资产—关系资产”六层系统。

## KB-FULL-86771A6197FE｜输入一：经历资产

```yaml
title_path:
- 31. 创始人IP全域操盘系统
- 31.1 IP定位的五类输入
- 输入一：经历资产
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20517
- 20532
platforms:
- platform_agnostic
stages:
- account_positioning
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 定位
is_reusable_template: false
```

按时间整理：

- 行业和岗位
- 经历过的业务阶段
- 做过的项目
- 服务过的客户
- 失败和转折
- 可公开与不可公开内容
- 可以形成观点的真实冲突

经历不是简历罗列。每段经历应转换为：

`场景 → 难题 → 选择 → 行动 → 结果 → 代价 → 反思 → 当前方法`

## KB-FULL-90EA77A0AF49｜输入二：成就事件

```yaml
title_path:
- 31. 创始人IP全域操盘系统
- 31.1 IP定位的五类输入
- 输入二：成就事件
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20533
- 20544
platforms:
- platform_agnostic
stages:
- account_positioning
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 定位
is_reusable_template: false
```

成就事件不只记录“做成了什么”，还要确认：

- 结果是否可验证
- 自己的实际贡献
- 所用方法
- 可重复条件
- 外部环境和运气
- 哪些能力在事件中反复出现
- 是否具有用户付费价值

## KB-FULL-3996DABCB377｜输入四：市场与用户

```yaml
title_path:
- 31. 创始人IP全域操盘系统
- 31.1 IP定位的五类输入
- 输入四：市场与用户
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20555
- 20566
platforms:
- platform_agnostic
stages:
- account_positioning
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 定位
is_reusable_template: false
```

定位要同时回答：

- 谁有高频、高代价、强意愿的问题
- 用户当前如何解决
- 现有方案哪里不满意
- 决策人和使用人是否一致
- 用户为什么现在行动
- 用户相信什么证据
- 他们在哪个平台和场景出现

## KB-FULL-25CD7465C7DC｜31.2 定位标签分析

```yaml
title_path:
- 31. 创始人IP全域操盘系统
- 31.2 定位标签分析
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20578
- 20590
platforms:
- platform_agnostic
stages:
- account_positioning
- topic_planning
- risk_compliance
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 定位
- 选题
- 商业
- 合规
is_reusable_template: false
```

一个定位标签需要通过八项检查：

1. **清晰性**：用户能否在十秒内理解。
2. **具体性**：是否明确受众、问题、场景和方法。
3. **证据性**：是否有经历、案例、数据或资质。
4. **持续性**：能否稳定生产至少100个高质量选题。
5. **商业性**：是否连接有支付能力的产品或服务。
6. **差异性**：差异来自真实资源，而非新造概念。
7. **适配性**：是否符合创始人的表达、时间和性格。
8. **合规性**：是否涉及不能承诺或需要资质的领域。

## KB-FULL-8F5F3C3EF01A｜31.3 定位金字塔

```yaml
title_path:
- 31. 创始人IP全域操盘系统
- 31.3 定位金字塔
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20591
- 20603
platforms:
- platform_agnostic
stages:
- account_positioning
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 内容标签
- 定位
is_reusable_template: false
```

从下到上依次为：

1. **事实底座**：经历、能力、客户、产品、资质和案例。
2. **用户任务**：用户在什么场景要完成什么任务。
3. **价值主张**：帮助谁，以什么方法，取得什么可验证改善。
4. **内容标签**：用户应通过哪些主题记住你。
5. **人格标签**：表达方式、价值观、情绪和关系风格。
6. **愿景**：长期希望推动什么改变。

愿景不能代替产品；人格不能代替专业；标签不能脱离事实。

## KB-FULL-E58F3C4AB13F｜SUP-008｜IP定位标签压力测试

```yaml
title_path:
- 42. 增补材料衍生的50套高颗粒度SOP卡
- SUP-008｜IP定位标签压力测试
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21931
- 21952
platforms:
- platform_agnostic
stages:
- account_positioning
- user_research
- topic_planning
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 定位
- agent
- SUP-008
- 风险
- 需求
- 选题
- 转化
- 访谈
- 指标
- 商业
is_reusable_template: false
```

- **知识域**：创始人IP
- **触发条件**：形成候选定位。
- **必要输入**：定位标签、用户、市场、产品、内容和证据。
- **执行步骤**：

1. 用一句话让非行业用户复述，看是否清晰。
2. 列出该定位的100个潜在问题，检查内容持续性。
3. 访谈目标用户验证需求、表达和购买场景。
4. 检查现有案例、资质、产品和交付能否支撑。
5. 与对标账号比较差异来自什么真实资源。
6. 计算最小商业闭环：内容到产品到交付。
7. 将定位分为通过、需补证据、需缩窄或停止。

- **交付物**：定位评分表、验证记录、最终定位一页纸。
- **指标**：用户理解率、选题可持续数、产品匹配度、验证转化。
- **关键风险**：只追热门标签；差异只是换词；没有产品承接。
- **来源**：2025创始人IP全域操盘地图.xlsx；《个人品牌7P模式分析（个人模板）》.xlsx
- **Agent执行要求**：输出时必须附项目、平台、用户阶段、负责人、截止时间、数据口径、人工闸门和回写位置；未取得必要输入时不得自行补造。

## KB-FULL-134CA3CA9DE2｜SRC｜2025创始人IP全域操盘地图.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.1 创始人IP/个人品牌（7份）
- SRC｜2025创始人IP全域操盘地图.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 22909
- 22934
platforms:
- wechat_private
stages:
- account_positioning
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
- 定位
- 需求
- 访谈
- 朋友圈
- 私域
- 数据分析
- 成交
- SRC
- SHEET
- 风险
- 脚本
- 检索
- 拍摄
- 咨询
is_reusable_template: false
```

- **分类**：创始人IP/个人品牌
- **结构**：工作表：私域带教陪跑
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]私域带教陪跑
- 创始人IP全域操盘地图
- 模块 | 关键目标 | 内容 | 内容说明 | 应用工具
- 定位篇
- 精准定位 | 找到你的高价值定位 | ①梳理过往经历 | 当你将自己的经历与不同的定位方向进行对比，就能直观地看出哪些定位能够最大限度地发挥你的优势 | ①个人过往经历表 ②个人成就事件表 ③能力圈分析表
- ②梳理个人成就事件 | 成就事件的梳理，准确地识别出你的核心竞争力，识别价值取向，帮助你将你的定位与你的内在动力相结合
- ③分析能力圈 | 能力圈的梳理，能让你聚焦核心竞争力，将有限的时间和精力集中在提升和发挥这些核心竞争力上
- ④提炼定位标签 | 提炼定位标签，将你丰富的才能、经验和特质凝聚成简洁而有力的表述
- ⑤精准分析标签 | 精准分析标签，将你的核心价值、目标受众、品牌形象和内在动力结合起来
- 多维度定位分析 | 确保你的定位具有可行性 | ①自己：是否擅长 | 深入剖析自己的技能、天赋和经验 | ①百度指数报表 ②艾媒咨询报表 ③四纬定位分析SOP
- ②客户：是否有需求 | 通过市场调研、客户反馈和数据分析，调整自己的产品，确保你提供的价值与客户的需求高度匹配
- ③市场：是否有前景 | 通过对市场趋势、行业发展和竞争态势的分析，找到那些处于上升期、需求旺盛的领域进行定位
- ④产品：初步梳理能做的产品 | 产品是你实现价值的载体，通过对可能的产品进行梳理，确定自己能够提供什么样的解决方案或服务
- 梳理定位金字塔 | 全面而科学的梳理定位 | ①确定定位 | 为你的人生之舟确定了航向，确保你朝着正确的目标前进 | ①定位金字塔模型
- ⑤个人视觉营销 | 精心设计自己的形象、品牌标识、朋友圈，提升自己的专业形象和品牌价值
- 梳理 成交主张 | ①什么人需要购买？梳理客户画像 | ①完成成交主张SOP ②完成1次30分钟产品路演宣讲
- 梳理个人 品牌故事 | 写一篇十年个人故事 拍摄人故事短视频 | ①写创始人个人故事 | 选定风格（3选1）根据风格，我们电话访谈，填写SOP（个人故事脚本）让客户自己完成初稿 再约一次访谈，提炼怦然心动点，填充细节 （访谈，框架，经历、产品卖点融合一起）
- 规划 朋友圈内容 | ①写创始人个人故事

## KB-FULL-B695F5B50414｜SRC｜个人商业IP拆解框架表(1).xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.1 创始人IP/个人品牌（7份）
- SRC｜个人商业IP拆解框架表(1).xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 22961
- 22986
platforms:
- platform_agnostic
stages:
- account_positioning
- business_strategy
- topic_planning
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 定位
- 商业
- 关键词
- SRC
- SHEET
- 风险
- 选题
- 矩阵
- 检索
- 标题
- 包装
is_reusable_template: false
```

- **分类**：创始人IP/个人品牌
- **结构**：工作表：主表
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]主表
- 商业IP拆解
- 一 | 拆解定位 | 平台
- 账号昵称
- 定位
- 标签
- 他做这个定位有什么优势
- 变现产品是什么？ （从产品定位、产品交付、产品矩阵、产品价格、产品利润等）
- 其他备注
- 三 | 拆解 内容体系 | 账号形象包装、视觉系统 （穿什么：现实衣着打扮穿戴。说什么：言谈三观。做什么）
- 内容运营 （内容标题关键词、IP引流选题库、IP的权威背书内容、IP专业深度内容、IP内容更新的频率）
- 内容创作形式？ 为什么要用这些创作形式
- 内容创作来源
- 四 | 拆解引流体系 | 有哪些引流自有渠道？ （各大线上新媒体平台、线下实体店）
- 有哪些付费圈子渠道？
- 有哪些赢得渠道？
- 五 | 个人IP商业拆解分析报告 （可复用的点和优化的点） | 现阶段你主要发展的平台
- 你的定位、标签

## KB-FULL-212E1FF4AF9C｜SRC｜个人商业IP拆解框架表.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.1 创始人IP/个人品牌（7份）
- SRC｜个人商业IP拆解框架表.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 22987
- 23012
platforms:
- platform_agnostic
stages:
- account_positioning
- business_strategy
- topic_planning
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 定位
- 商业
- 关键词
- SRC
- SHEET
- 风险
- 选题
- 矩阵
- 检索
- 标题
- 包装
is_reusable_template: false
```

- **分类**：创始人IP/个人品牌
- **结构**：工作表：主表
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]主表
- 个人商业IP拆解
- 一 | 拆解定位 | 平台
- 账号昵称
- 定位
- 标签
- 他做这个定位有什么优势
- 变现产品是什么？ （从产品定位、产品交付、产品矩阵、产品价格、产品利润等）
- 其他备注
- 三 | 拆解 内容体系 | 账号形象包装、视觉系统 （穿什么：现实衣着打扮穿戴。说什么：言谈三观。做什么）
- 内容运营 （内容标题关键词、IP引流选题库、IP的权威背书内容、IP专业深度内容、IP内容更新的频率）
- 内容创作形式？ 为什么要用这些创作形式
- 内容创作来源
- 四 | 拆解引流体系 | 有哪些引流自有渠道？ （各大线上新媒体平台、线下实体店）
- 有哪些付费圈子渠道？
- 有哪些赢得渠道？
- 五 | 个人IP商业拆解分析报告 （可复用的点和优化的点） | 现阶段你主要发展的平台
- 你的定位、标签

## KB-FULL-D83393EEB995｜SRC｜2024小红书运营SOP（新品上新SOP、竞品拆解表、复盘分析表、进度分析表、小红书Brief模板）【精英策划圈】.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.2 小红书（22份）
- SRC｜2024小红书运营SOP（新品上新SOP、竞品拆解表、复盘分析表、进度分析表、小红书Brief模板）【精英策划圈】.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23065
- 23090
platforms:
- xhs
stages:
- account_positioning
- live_streaming
- conversion
content_type: source_index
evidence_labels:
- F1
status: blocked_reference
time_sensitive: true
requires_verification: true
risk_level: critical
keywords:
- 小红书
- 账号定位
- 笔记
- 直播
- 定位
- 竞品
- 复盘
- 销售
- 转化
- 标题
- 广告
- 发布
- 工作流
- 关键词
- SRC
- SHEET
is_reusable_template: false
```

- **分类**：小红书、项目管理/绩效/排期
- **结构**：工作表：小红书运营SOP；小红书新品上新SOP；小红书竞品拆解表；小红书复盘分析表；小红书进度分析表格；小红书Brief模板表格
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]小红书运营SOP
- 主项 | 分项 | 细项 | 备注 | 完成时间 | 负责人
- 账号定位 | 基础设置 | 昵称 | 与账号定位相关的名称，行业名称+昵称 | 新品上市前1周内
- 头像 | 符合定位身份的头像，以自拍，写真、形象照为主
- 个人签名 | 一句话体现品牌账号定位
- 内容运营 | 写作流程 | 确定笔记选题 | 1、标题带有emoji表情，与主图相关 2、字数控制在22个字内 3、标题中游和笔记内容相关的关键词 | 持续输出
- 品牌话题 | 1、发布品牌活动，制造品牌影响力 2、推广新品/明星单品，促进种草转化率
- 商城 | 1、让用户通过笔记“被”种草后，可直接点击购买 2、通过商城活动，直接促进销售转化
- 笔记违规 | 1、被判定为广告与销售笔记 2、内容主体中不合规留下联系方式 3、非原创的抄袭内容，笔记图片带有水印、二维码 4、发布色情低俗、暴力恐怖、赌博类内容 5、伪造虚假的粉丝数、阅读数、点赞数等一场数据 6、诱导分享、转发抽奖等其他行为
- 店铺流量 | 1、内容营销 2、广告投放 3、品牌号 4、商城搜索 5、活动资源 6、站外资源
- 推广渠道 | 1、全网自动推广 2、惊喜薯券（需报名平台惊喜活动，再配置优惠券才生效）3、企业号-直播渠道（店铺自播时设置） 4、好物推荐直播渠道(达人直播间商品优惠券） 5、入会礼券（加入店铺会员派发的券） 6、会员专享礼券 7、直播间发券 8、[上心]专享券（上新频道里可领取的活动（内侧活动）9、粉丝专属券（关注店铺可领的券）
- 业务流程 | 按照客户路径梳理工作流程---每一个节点，数据化管理---每个工作岗位的工作内容形成SOP---根据SOP不断复制工作人数
- [SHEET]小红书新品上新SOP
- 项目 | 事宜 | 具体内容 | 数量及完成目标 | 下单/输出时间 筹备期为上市前1个月 | 完成时间 筹备期为上市前1个月 | 推送时间 (上市前7天开始预热) | 责任分工
- [SHEET]小红书竞品拆解表
- [SHEET]小红书复盘分析表
- [SHEET]小红书进度分析表格
- [SHEET]小红书Brief模板表格

## KB-FULL-A5CF9F5024C4｜SRC｜【新媒体运营】小红书IP账号运营表格.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.2 小红书（22份）
- SRC｜【新媒体运营】小红书IP账号运营表格.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23131
- 23156
platforms:
- xhs
stages:
- account_positioning
- analytics_review
- script_copy
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 复盘
- 定位
- 小红书
- 账号定位
- 脚本
- 人设
- 发布
- SRC
- SHEET
- 风险
- 直播
- 检索
- 广告
- 商业
is_reusable_template: false
```

- **分类**：小红书
- **结构**：工作表：账号定位策划；详解SOP；季度运营拆解；内容脚本框架
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]账号定位策划
- IP账号运营策划表
- 账号体系 | 商业定位 | 有产品承接 | 电商
- 广告
- 直播
- 内容定位 | 主题IP | 人物IP
- 人设定位 | MI理念 | BI行为 | VI行为 | （爱看数据，更爱吃。苦逼、宅、潮、爱玩、逗比）
- 内容体系 | 脚本策划 | 讲故事
- [SHEET]详解SOP
- 人设所需物料清单
- [SHEET]季度运营拆解
- 账号调整 | 账号人设定位选择
- 数据复盘 | 内容、阅读数据、赞藏评复盘
- 数据复盘 | 赞藏评数据 复盘
- 数据监控，发布完复盘
- 数据复盘 | 阅读数据、发布数据、点赞评/周复盘
- 月目标、阅读、赞藏评数据复盘
- [SHEET]内容脚本框架

## KB-FULL-D5EA27F2EBF0｜SRC｜小红书sop流程.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.2 小红书（22份）
- SRC｜小红书sop流程.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23363
- 23388
platforms:
- xhs
- douyin
stages:
- account_positioning
- title_hook
- risk_compliance
content_type: source_index
evidence_labels:
- D1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- 小红书
- 定位
- 标题
- 笔记
- 抖音
- 封面
- 发布
- d1
- SRC
- SHEET
- D9-10
- D8
- D5-7
- D20-30
- D2-4
- D10-20
is_reusable_template: false
```

- **分类**：小红书、项目管理/绩效/排期
- **结构**：工作表：Sheet1
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 商家小红书SOP起号流程
- 阶段 | 时间 | 内容 | 标准 | 注意点 | 执行人 | 完成情况
- 账号 定位 | D1 | 明确账号身份 | 知道你是做什么的，并且能够记住你 | 不可以重复
- 梳理核心产品卖点 | 最能够打动用户的点以及和同行的差异化卖点 | 可以通过分析产品详情、评价等获取
- 明确核心客户画像 | 具体到客户的性别、年龄阶段、兴趣爱好等 | 人群画像一定要具体到不能再细
- 明确 对标 | D2-4 | 找同品类对标账号 | 人群定位相同、品类相同，找5-10个 | 要找能模仿的，不能模仿的找了没意义
- 找异业对标账号 | 人群定位相同，品类不同，找5-10个 | 注意一定要人群定位相同，比如大码女装找减肥产品
- 找低粉爆文账号 | 人群定位相同、品类相同，最近3天起爆，找5个 | 账号粉丝量少于1000，最近3天起爆
- 积累 素材 | D5-7 | 抖音找视频素材 | 找同款产品视频素材，找50条 | 一定要注意半透明水印
- D8 | 小红书整理标题 | 整理同类产品爆款标题，100条 | 不要截图， 直接复制文本
- 小红书整理内容 | 整理同类产品爆款内容，100条 | 不要截图，直接复制文本
- 素材 拆解 | D9-10 | 分解抖音视频素材 | 按照爆款内容库形式拆分 | 注意视频拆分细节
- 调整小红书爆款封面 | 外观改变不大的情况下，解决非原创问题 | 注意保持图片高清
- 小红书标题拆解 | 按照词语类型记性拆分，如产品词、场景词、修饰词 | 注意剔除与产品不符合词
- 批量 笔记 | D10-20 | 素材混剪 | 小红书封面+视频片头+卖点1+卖点2+细节1，30条/天 | 注意素材使用次数
- 发布笔记 | 要测试出流量高的时间段，10条/账号 | 一机一卡一号，不要关联
- 持续 发布 | D20-30 | 数据复盘 | 账号数据增长、人群标签符合 | 一定要关注人群画像

## KB-FULL-01EC26C1212B｜SRC｜小红书对标账号拆解模板.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.2 小红书（22份）
- SRC｜小红书对标账号拆解模板.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23414
- 23439
platforms:
- xhs
- wechat_private
stages:
- account_positioning
- topic_planning
- title_hook
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 笔记
- 小红书
- 选题
- 人设
- 账号定位
- 直播
- 用户画像
- 标题
- 定位
- SRC
- SHEET
- 风险
- 私域
- 检索
- 广告
- 图文
is_reusable_template: false
```

- **分类**：小红书
- **结构**：工作表：Sheet1；Sheet2；Sheet3
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 对标账号拆解表
- ①拆解的根本目的是通过观察分析被拆解账号，洞察笔记动作背后的用户运营逻辑巧思，从中找到可借鉴点和可优化点来用在自己小红书账号笔记内容和运营上，所以一定要有思考，不要为了拆而拆。
- ②对自己所选行业在小红书上进行调研，并选定三个对标账号进行拆解，记录这个过程。
- 可拆解项 | 可延申的拆解维度参考 | 对标A | 对标B | 对标C
- 账号基础数据 | 粉丝数
- 账号定位和人设 | 定位分析 | 垂直领域（大健康/教培/文旅等）
- 目标用户 | 用户画像（年龄、性别、城市、偏好等）
- 人设塑造 | 人设标签（如十年旅行策划师/职场妈妈等）
- 商业合作 | 账号最终为了干啥，是接广告还是卖课还是引流到私域等
- 风格演变 | 账号的风格有变化嘛？是一直一个风格坚持到底，还是针对藏赞情况有所改变
- 选题分析 | 选题方向 | 高频选题（top3内容类型）
- 笔记内容呈现形式 | 内容形式组合 | 图文/视频/纯文字笔记占比分布
- 爆款笔记内容分析 高评赞藏选题的笔记 低活跃度转高活跃度的笔记 | 标题设计 | 取【标题】的特点
- 变现方法和路径分析 | 常见的如引导加微在微信端变现、引导进粉丝群、开店铺或直播直接在平台变现、开专栏卖课等 开没开直播和商城
- 账号整体可复用和可优化点总结 | 为5-6-7天的笔记发布作业做经验储备
- [SHEET]Sheet2
- [SHEET]Sheet3

## KB-FULL-63E9597E54B2｜SRC｜小红书账号拆解表.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.2 小红书（22份）
- SRC｜小红书账号拆解表.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23570
- 23593
platforms:
- xhs
stages:
- account_positioning
- topic_planning
- title_hook
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 小红书
- 笔记
- 选题
- 账号定位
- 定位
- SRC
- SHEET
- 风险
- 检索
- 标题
- 封面
- 人设
- 互动
is_reusable_template: false
```

- **分类**：小红书
- **结构**：工作表：Sheet1
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 小红书对标账号拆解表
- 分类 | 类型
- 明细 | 1 | 2 | 3 | 4 | 5
- 基础信息 | 名称
- 账号定位 | 定位
- 人设
- 账号总数据 | 笔记数
- 粉丝画像 | 数量
- 选题拆解 | 选题方向
- 内容类型
- 笔记拆解 | 封面拆解
- 内容结构拆解
- 180天内数据 好的爆款笔记 | 标题
- 互动数据
- 可借鉴的地方 | 可借鉴的地方

## KB-FULL-F6F125175A71｜SRC｜抖音账号运营策划表.pdf

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜抖音账号运营策划表.pdf
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23988
- 24003
platforms:
- douyin
stages:
- account_positioning
- script_copy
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
- 定位
- SRC
- 风险
- 脚本
- 直播
- 检索
- 广告
- 商业
is_reusable_template: false
```

- **分类**：抖音短视频
- **结构**：PDF页数：2；可抽取文本字符：164
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- 抖音账号运营策划表
- 账号体系
- 商业定位有产品承接无产品承接电商广告直播（少即是多）
- 内容定位主题IP人物IP
- 超级符号MI理念BI行为VI视觉
- 内容体系脚本策划
- 运营体系搭建素材体系平台账号
- 内容配比

## KB-FULL-54AA31321D5A｜SRC｜某投资公司抖音运营筹划表.pdf

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜某投资公司抖音运营筹划表.pdf
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 24004
- 24029
platforms:
- douyin
stages:
- account_positioning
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
- 抖音
- 定位
- 选题
- 评论率
- 评论
- 推荐机制
- 互动
- W3104565491
- SRC
- OMO
- 风险
- 痛点
- 检索
- 标题
- 指标
- 封面
is_reusable_template: false
```

- **分类**：抖音短视频
- **结构**：PDF页数：2；可抽取文本字符：2832
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- 投资公司短视频平台运营策略表
- 作者：付伟鑫 学习短视频加微信：W3104565491
- 产品定位
- 公司产品分析总结
- 师董会是一家线上线下融合（OMO）的智联网——大咖引领的智慧共享及企业互助平台，汇聚了众多优秀企业家、科学家、
- 后期做营销活动的时候可以专门针对30以上的入群去做，输出内容也可以多针对30以上的人群去输出
- 内容定位-常规选题规划
- 内容定位：主要就是根据咱们这些课程跟用户的痛点来定位的，主要就是发一些关于创业，创业的一些项目，和一些企业团队管理
- 1，前期没有养号 2，内容定位不清楚 3，人设没有做好 4，标题封面太乱了 5，没有引导用户关注点赞 6，发作品的频率 7，带有其他的logo
- 在进行内容输出，积攒一定用户之后，产品在抖音有一定知名度，通过在抖音中注册的多个账号，进行剧情剧或者生活仪式感的视
- 频内容进行输出，输出之后，利用用第一批种子用户，让公司的人先进行点赞，得到抖音首次基础推荐的多推荐量，之后，用Dou+进行改好内容的推送上热门推荐一段时间之后，用其它账号进行跟风拍，再利用
- 在不同的短视频平台进行内容分发，了解各个平台的推荐机制，以及用户涉及范围和用户群体特征，进行用户特征进行分析，该平台用户对我们的公司产品是
- 否感兴趣，感兴趣的人群占比大概是多少，感兴趣的内容是哪一方面，用什么样的形式进行输出，哪个时间段我们的用户群体会进行该平台的使用。了解这些
- 之后，进行平台优先级的划分，合理的在平台进行内容输出。全面覆盖目标用户群体
- 固有数据 在规定时间内进行平台内容输出，以及内容输出的时长
- 互动数据 关注评论留言区，用户的兴趣点，以及用户们讨论的点记录入选题库，后期进行分析整合，进行内容选题，以及在粉丝群发起投票或者话题，与用户进行互动讨论，增加用户粘性，提升用户活跃度。
- 进行数据收集之后，分析数据，如本周或者本月的粉丝增长量，作品平均点赞率，平均评论率，当本周粉丝增长率与上周相增长率比较而言，如果说增长率增加了，那后期只需要继续现状输出内容，进行用户维
- 关联指标 进行数据收集之后，对数据进行分析，计算出点赞率，评论率，转发率，与自谦数据进行对比，时刻观测数据，非常规点要进行分析，内容及时优化，输出。

## KB-FULL-5E69AD1639E0｜SRC｜短视频账号运营策划表.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜短视频账号运营策划表.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 24300
- 24322
platforms:
- douyin
stages:
- account_positioning
- script_copy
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
- 定位
- VI
- SRC
- SHEET
- PPT
- MI
- BI
- 风险
- 脚本
- 直播
- 检索
- 广告
- 商业
is_reusable_template: false
```

- **分类**：抖音短视频
- **结构**：工作表：Sheet1；Sheet2；Sheet3
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 账号运营策划表
- 账号体系 | 商业定位 | 有产品承接 | 电商
- 广告
- 无产品承接 | 直播
- 内容定位 | 主题IP | 人物IP
- 超级符号 | MI | BI | VI
- 理念 | 行为 | 视觉
- 账号搭建 | 头像 | 头图 | 简介
- 内容体系 | 脚本策划 | 讲故事
- 呈现形式 | 真人口述 | 视频+配音 | PPT | 情景剧 | -
- 运营体系 | 搭建素材体系 | 平台 | 账号
- 内容匹配
- [SHEET]Sheet2
- [SHEET]Sheet3

## KB-FULL-0D8323AFA56E｜SRC｜2025版本对标账号研究拆解表.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.13 其他行业案例（8份）
- SRC｜2025版本对标账号研究拆解表.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28586
- 28611
platforms:
- xhs
stages:
- account_positioning
- user_research
- engagement
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 笔记
- 账号定位
- 痛点
- 定位
- SRC
- SHEET
- 风险
- 销售
- 选题
- 评论
- 矩阵
- 检索
- 标题
- 封面
- 图文
- 人设
is_reusable_template: false
```

- **分类**：其他行业案例
- **结构**：工作表：Sheet1
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 对标帐号拆解（至少选择3-5个对标，低粉爆款一个，最高销量2个，同类目最高一个，同痛点最高一个
- 基础信息 | 帐号名称 | 粉丝数量 | 笔记总数量 | 起号时间 | 链接销量 | 现在日增销量 | 素材形式 | 一个月利润预估 | 每日笔记数量（包含矩阵） | 最高赞：评论数比例 | 销售周期
- 二、可借鉴点：
- 分类 | 素材类型 | 图文/LIVE视频
- 素材类型
- 基础信息 | 名称
- 账号定位 | 定位
- 人设
- 账号总数据 | 笔记数
- 粉丝画像 | 数量
- 选题拆解 | 痛点卖点
- 内容类型
- 笔记拆解 | 封面拆解
- 内容结构拆解
- 180天内数据 好的爆款笔记 | 标题
- 互动数据
- 可借鉴的地方 | 可借鉴的地方

## KB-XIXI-BBFAE3426B10｜6.1 定位的四项最低要求 [C1/C2]

```yaml
title_path:
- 6. 阶段4：账号定位系统
- 6.1 定位的四项最低要求 [C1/C2]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 379
- 387
platforms:
- platform_agnostic
stages:
- account_positioning
- user_research
- business_strategy
content_type: guidance
evidence_labels:
- C1
- C2
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 定位
- 账号定位
- C2
- C1
- 需求
- 商业
is_reusable_template: false
```

定位应同时满足：

- 有目标用户；
- 有明确需求；
- 有IP真实能力或经历支撑；
- 有持续内容和商业承接空间。

## KB-XIXI-CA112DC7089E｜6.3 六步定位法 [C1]

```yaml
title_path:
- 6. 阶段4：账号定位系统
- 6.3 六步定位法 [C1]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 395
- 403
platforms:
- platform_agnostic
stages:
- account_positioning
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 账号定位
- 定位
- C1
is_reusable_template: false
```

1. 了解IP整体经历；
2. 明确真实目标；
3. 记录关键信息；
4. 梳理变现方向和产品；
5. 确定目标用户；
6. 判断内容竞争力。

## KB-XIXI-3ED90B027F15｜6.4 定位层级 [E1]

```yaml
title_path:
- 6. 阶段4：账号定位系统
- 6.4 定位层级 [E1]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 404
- 422
platforms:
- platform_agnostic
stages:
- account_positioning
- business_strategy
content_type: case
evidence_labels:
- E1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 定位
- 账号定位
- E1
- 商业
is_reusable_template: false
```

定位不能停留在“女性成长”“教育”“商业”这种大词。建议逐级收窄：

```text
行业 → 细分赛道 → 目标人群 → 人群阶段 → 高频场景 → 核心问题 → IP解决方式 → 产品承接
```

示例结构：

```text
面向[具体人群]
在[具体阶段/场景]
解决[高频问题]
依靠[IP能力/方法/经历]
提供[内容价值]
最终承接[产品/服务]
```

## KB-XIXI-A8B72AB0B1B7｜6.5 替换模型 [C1]

```yaml
title_path:
- 6. 阶段4：账号定位系统
- 6.5 替换模型 [C1]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 423
- 436
platforms:
- platform_agnostic
stages:
- account_positioning
- script_copy
- risk_compliance
content_type: risk_control
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 账号定位
- C1
- 脚本
- 禁止
- 定位
is_reusable_template: false
```

当市场已有成熟账号时，不必从零发明。可以保留成熟结构，替换一至两个关键变量，例如：

- 替换人群；
- 替换行业；
- 替换表达形式；
- 替换人物身份；
- 替换场景；
- 替换产品；
- 替换价值主张。

禁止直接复制完整脚本、素材或他人独特表达。

## KB-XIXI-1D3611D49675｜6.6 四类策划入口 [C1]

```yaml
title_path:
- 6. 阶段4：账号定位系统
- 6.6 四类策划入口 [C1]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 437
- 443
platforms:
- platform_agnostic
stages:
- account_positioning
- business_strategy
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 账号定位
- 业务目标
- C1
- 定位
is_reusable_template: false
```

1. 根据产品策划；
2. 根据IP本人策划；
3. 根据内容优势策划；
4. 根据业务目标策划。

## KB-XIXI-4A5AF4723F4A｜产品反推

```yaml
title_path:
- 6. 阶段4：账号定位系统
- 6.6 四类策划入口 [C1]
- 产品反推
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 444
- 447
platforms:
- platform_agnostic
stages:
- account_positioning
- conversion
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 账号定位
- C1
- 成交
- 定位
is_reusable_template: false
```

适用于产品已经成熟、成交路径清晰的项目。先确定用户为何购买，再设计内容。

## KB-XIXI-D0877C84708D｜人设反推

```yaml
title_path:
- 6. 阶段4：账号定位系统
- 6.6 四类策划入口 [C1]
- 人设反推
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 448
- 451
platforms:
- platform_agnostic
stages:
- account_positioning
- business_strategy
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 账号定位
- C1
- 定位
- 商业
- 人设
is_reusable_template: false
```

适用于IP经历强、人格鲜明，但产品尚未成熟的项目。先积累信任，再验证商业方向。

## KB-XIXI-04830588B53C｜内容反推

```yaml
title_path:
- 6. 阶段4：账号定位系统
- 6.6 四类策划入口 [C1]
- 内容反推
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 452
- 455
platforms:
- platform_agnostic
stages:
- account_positioning
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 账号定位
- C1
- 定位
is_reusable_template: false
```

适用于IP在某类内容中天然表现强。先找到流量突破口，再与产品匹配。

## KB-XIXI-AC118CD99413｜业务反推

```yaml
title_path:
- 6. 阶段4：账号定位系统
- 6.6 四类策划入口 [C1]
- 业务反推
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 456
- 459
platforms:
- platform_agnostic
stages:
- account_positioning
- conversion
- business_strategy
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 账号定位
- 业务目标
- C1
- 成交
- 定位
is_reusable_template: false
```

要求每条内容服务于业务目标，适合明确获客和成交任务的账号。

## KB-XIXI-6AB1F4A2A66B｜6.7 定位评分表

```yaml
title_path:
- 6. 阶段4：账号定位系统
- 6.7 定位评分表
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 460
- 477
platforms:
- platform_agnostic
stages:
- account_positioning
- user_research
- risk_compliance
content_type: schema
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 账号定位
- 定位
- 风险
- 需求
is_reusable_template: false
```

```yaml
positioning_score:
  audience_specificity: 0-5
  pain_strength: 0-5
  ip_authenticity: 0-5
  proof_strength: 0-5
  content_sustainability: 0-5
  differentiation: 0-5
  monetization_fit: 0-5
  platform_fit: 0-5
  total: 0-40
  fatal_risks: []
```

低于24分不建议直接进入批量生产；任何“IP不真实、需求不存在、产品不可交付”的致命风险都应一票否决。

## KB-XIXI-509F144A1C78｜14.3 话题和定位 [C1]

```yaml
title_path:
- 14. 阶段12：发布运营与冷启动
- 14.3 话题和定位 [C1]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1018
- 1027
platforms:
- platform_agnostic
stages:
- account_positioning
- publishing_distribution
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 定位
- 冷启动
- C1
- 发布
is_reusable_template: false
```

课程建议：

```text
流量话题 + 自创话题
```

定位可用于强化人物场景或借助有辨识度地点，但必须与内容真实相关。

## KB-XIXI-015CE3E7AFB5｜31.8 步骤6：定位假设

```yaml
title_path:
- 31. 专题强化一：从零到一的全流程内容策划系统
- 31.8 步骤6：定位假设
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2567
- 2574
platforms:
- platform_agnostic
stages:
- account_positioning
content_type: sop
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 定位
is_reusable_template: false
```

定位要以“假设”形式进入测试，而不是被当成永久口号。

```text
我们判断：某类用户会因为IP的某项真实能力，持续消费某类内容，并最终进入某项产品。
```

## KB-XIXI-744832466D98｜6.1 定位的四项基本要求

```yaml
title_path:
- 六、第3课：账号定位策划篇
- 6.1 定位的四项基本要求
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5060
- 5068
platforms:
- platform_agnostic
stages:
- account_positioning
- business_strategy
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 账号定位
- 定位
- 商业
is_reusable_template: false
```

一个可执行的账号定位需要同时满足：

1. 具备商业价值；
2. 能够持续输出；
3. 能被团队实际操作；
4. 符合IP本人的意愿和长期选择。

## KB-XIXI-7B707C147649｜6.2 定位模型一：需求分层

```yaml
title_path:
- 六、第3课：账号定位策划篇
- 6.2 定位模型一：需求分层
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5069
- 5078
platforms:
- platform_agnostic
stages:
- account_positioning
- user_research
- risk_compliance
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 需求
- 账号定位
- 定位
- 危机
is_reusable_template: false
```

同一大需求需要继续拆分。例如：

- 买房：首套自住、二套改善、三套投资；
- 学习：小学低段、三年级以上、中学等；
- 健康：产后恢复、中年危机等。

Agent不能停留在“买房”“教育”“健康”等宽泛词，应继续细分到具体人群、阶段和目的。

## KB-XIXI-E5AAE8BB7E02｜6.3.1 课程案例

```yaml
title_path:
- 六、第3课：账号定位策划篇
- 6.3 定位模型二：IP有什么＋用户需要什么
- 6.3.1 课程案例
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5091
- 5098
platforms:
- platform_agnostic
stages:
- account_positioning
- user_research
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 账号定位
- 定位
- 需求
is_reusable_template: false
```

- 国学＋少儿教育；
- 《史记》知识＋少儿教育；
- 《孙子兵法》＋企业战略培训；
- 会训练宠物＋有宠物的人群＝宠物训练师／宠物教练；
- 有网感、会短视频、会打造个人IP＋老板需求＝编导／IP操盘手。

## KB-XIXI-41D416CA904C｜6.4 定位模型三：替换模型

```yaml
title_path:
- 六、第3课：账号定位策划篇
- 6.4 定位模型三：替换模型
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5099
- 5102
platforms:
- platform_agnostic
stages:
- account_positioning
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 定位
- 账号定位
is_reusable_template: false
```

从已有对标账号出发，替换其中一个关键变量，形成差异化定位。

## KB-XIXI-D6E63BAC9765｜6.4.1 可替换维度

```yaml
title_path:
- 六、第3课：账号定位策划篇
- 6.4 定位模型三：替换模型
- 6.4.1 可替换维度
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5103
- 5109
platforms:
- platform_agnostic
stages:
- account_positioning
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 账号定位
- 定位
is_reusable_template: false
```

1. 性别／年龄：男—女，老—中—少；
2. 空间：五环内—五环外，一线—三线，国内—海外，A平台—B平台；
3. 价格：高级版—平替版；
4. 人群或行业：泛人群—窄人群，A人群—B人群，A行业—B行业，B端—C端。

## KB-XIXI-CB154AFB1443｜6.4.2 模型公式

```yaml
title_path:
- 六、第3课：账号定位策划篇
- 6.4 定位模型三：替换模型
- 6.4.2 模型公式
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5110
- 5117
platforms:
- platform_agnostic
stages:
- account_positioning
- business_strategy
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 定位
- 账号定位
- 商业
is_reusable_template: false
```

```text
成熟对标模型 - 原变量 + 新变量 = 新定位
```

替换后仍需验证商业价值、内容供给和IP匹配度。

## KB-XIXI-87DC8DCEBD30｜第一步：了解整体经历

```yaml
title_path:
- 六、第3课：账号定位策划篇
- 6.5 定位梳理六步法
- 第一步：了解整体经历
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5120
- 5123
platforms:
- platform_agnostic
stages:
- account_positioning
- interview_shooting
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 账号定位
- 定位
- 拍摄
is_reusable_template: false
```

让IP讲述职业史、创业史和关键节点，可记录，也可直接拍摄。

## KB-XIXI-FBC62C8BFB9F｜第二步：明确真实目标

```yaml
title_path:
- 六、第3课：账号定位策划篇
- 6.5 定位梳理六步法
- 第二步：明确真实目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5124
- 5127
platforms:
- platform_agnostic
stages:
- account_positioning
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 账号定位
- 定位
is_reusable_template: false
```

需要判断IP做账号是为了名、利、获客、卖产品、建立行业影响力，还是寻找项目。IP口头表达与真实目标可能不完全一致，应结合行为、产品与资源判断。

## KB-XIXI-AD104430E533｜第四步：梳理变现方向和产品

```yaml
title_path:
- 六、第3课：账号定位策划篇
- 6.5 定位梳理六步法
- 第四步：梳理变现方向和产品
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5135
- 5138
platforms:
- platform_agnostic
stages:
- account_positioning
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
- 账号定位
- 定位
- 直播
- 广告
- 咨询
is_reusable_template: false
```

包括咨询、课程、服务、项目合作、直播、电商、广告等。

## KB-XIXI-679C94F2EC79｜第五步：确定目标用户

```yaml
title_path:
- 六、第3课：账号定位策划篇
- 6.5 定位梳理六步法
- 第五步：确定目标用户
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5139
- 5142
platforms:
- platform_agnostic
stages:
- account_positioning
- user_research
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 账号定位
- 定位
- 痛点
is_reusable_template: false
```

明确用户的收入、职业、行业、阶段、痛点、付费能力和内容偏好。

## KB-XIXI-782C6E337902｜第六步：判断内容竞争力

```yaml
title_path:
- 六、第3课：账号定位策划篇
- 6.5 定位梳理六步法
- 第六步：判断内容竞争力
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5143
- 5146
platforms:
- platform_agnostic
stages:
- account_positioning
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 账号定位
- 定位
is_reusable_template: false
```

决定输出什么内容、在哪个赛道最有优势、与同类账号相比强在哪里。

## KB-XIXI-1841D23EDA1C｜6.6.2 内容框架

```yaml
title_path:
- 六、第3课：账号定位策划篇
- 6.6 案例：直播操盘手账号策划
- 6.6.2 内容框架
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5161
- 5168
platforms:
- platform_agnostic
stages:
- account_positioning
- live_streaming
- interview_shooting
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- 账号定位
- 直播
- 定位
- 采访
- 咨询
is_reusable_template: false
```

1. 老板个人信息介绍；
2. IP进行咨询、定位或直播间诊断；
3. 展示指导过程；
4. 呈现最终结果；
5. 采访已经获得结果的学员。

## KB-XIXI-A75E4FE0CD7B｜6.6.3 形式与场景

```yaml
title_path:
- 六、第3课：账号定位策划篇
- 6.6 案例：直播操盘手账号策划
- 6.6.3 形式与场景
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5169
- 5178
platforms:
- platform_agnostic
stages:
- account_positioning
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
- 账号定位
- 直播
- 定位
- 咨询
- 人设
is_reusable_template: false
```

- 咨询；
- 连麦；
- 客户公司；
- 办公室；
- 直播间。

该方案兼顾案例、业务、专业人设和潜在客户筛选。

## KB-XIXI-F2B81CC6DA37｜6.8.1 根据产品策划

```yaml
title_path:
- 六、第3课：账号定位策划篇
- 6.8 四类常见账号策划
- 6.8.1 根据产品策划
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5193
- 5196
platforms:
- platform_agnostic
stages:
- account_positioning
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 账号定位
- 定位
is_reusable_template: false
```

适合已经在行业深耕、产品明确、线下或其他平台已有收入的行业专家。

## KB-XIXI-900A27AE8AA3｜6.8.2 根据IP本人策划

```yaml
title_path:
- 六、第3课：账号定位策划篇
- 6.8 四类常见账号策划
- 6.8.2 根据IP本人策划
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5197
- 5200
platforms:
- platform_agnostic
stages:
- account_positioning
- business_strategy
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 账号定位
- 定位
- 商业
is_reusable_template: false
```

适合个人魅力强、生活和经历本身具有吸引力的IP。此类内容可以跨主题展示多维人格，并拓展更多商业可能。

## KB-XIXI-457BA117FD7F｜6.8.3 根据内容策划

```yaml
title_path:
- 六、第3课：账号定位策划篇
- 6.8 四类常见账号策划
- 6.8.3 根据内容策划
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5201
- 5204
platforms:
- platform_agnostic
stages:
- account_positioning
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 账号定位
- 定位
is_reusable_template: false
```

先观察IP最擅长、最容易出流量的内容，再寻找流量突破口与产品匹配。

## KB-XIXI-D4CA0051B314｜6.8.4 根据业务策划

```yaml
title_path:
- 六、第3课：账号定位策划篇
- 6.8 四类常见账号策划
- 6.8.4 根据业务策划
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5205
- 5208
platforms:
- wechat_private
stages:
- account_positioning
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
- 账号定位
- 朋友圈
- 转化
- 定位
is_reusable_template: false
```

每条内容都服务于业务和转化。课程举例包括程前朋友圈及《带100个老板日入过万》。

## KB-XIXI-B96640749BFE｜6.10.1 参考对象

```yaml
title_path:
- 六、第3课：账号定位策划篇
- 6.10 如何借鉴爆款
- 6.10.1 参考对象
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5233
- 5239
platforms:
- platform_agnostic
stages:
- account_positioning
- title_hook
- engagement
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 账号定位
- 评论
- 标题
- 封面
- 定位
is_reusable_template: false
```

- 同赛道爆款；
- 跨赛道但结构相似的爆款；
- 自己过去做过的爆款；
- 对标账号的封面、标题和评论区高频问题。

## KB-XIXI-B58E76368B58｜15.1 定位检查

```yaml
title_path:
- 十五、快速检查清单
- 15.1 定位检查
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 6281
- 6289
platforms:
- platform_agnostic
stages:
- account_positioning
- business_strategy
content_type: checklist
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 定位
- 商业
is_reusable_template: false
```

- [ ] IP有什么独特能力和经历？
- [ ] 用户真正需要什么？
- [ ] 产品和商业目标是否清晰？
- [ ] 定位能否持续输出？
- [ ] 是否具备差异化？
- [ ] IP本人是否愿意长期做？

## KB-XIXI-E6DD96CFE7C6｜定位与策略深拆-01｜IP资产盘点与证据库

```yaml
title_path:
- 深度模块：定位与策略深拆
- 定位与策略深拆-01｜IP资产盘点与证据库
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 6831
- 6834
platforms:
- platform_agnostic
stages:
- account_positioning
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
- 定位
- E1
- C2
- C1
is_reusable_template: false
```

**知识来源与属性：** 第2、3、7课；[C1+C2+E1]

## KB-XIXI-BC2B48FCA6E8｜目标

```yaml
title_path:
- 深度模块：定位与策略深拆
- 定位与策略深拆-01｜IP资产盘点与证据库
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 6835
- 6837
platforms:
- platform_agnostic
stages:
- account_positioning
- knowledge_governance
- asset_management
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 定位
- 内容资产
- 检索
is_reusable_template: false
```

把经历、能力、观点、案例、资源和性格转成可检索的内容资产。

## KB-XIXI-E157D8803C6B｜前置输入

```yaml
title_path:
- 深度模块：定位与策略深拆
- 定位与策略深拆-01｜IP资产盘点与证据库
- 前置输入
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 6838
- 6840
platforms:
- platform_agnostic
stages:
- account_positioning
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 定位
is_reusable_template: false
```

人物深访、履历、客户评价、聊天记录、照片视频、产品资料。

## KB-XIXI-3DB0C59DEC5C｜定位与策略深拆-02｜用户分层与核心痛点建模

```yaml
title_path:
- 深度模块：定位与策略深拆
- 定位与策略深拆-02｜用户分层与核心痛点建模
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 6907
- 6910
platforms:
- platform_agnostic
stages:
- account_positioning
- user_research
- private_domain_crm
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
- 定位
- 账号定位
- 用户分层
- E1
- C2
- C1
- 痛点
is_reusable_template: false
```

**知识来源与属性：** 第3课账号定位策划；[C1+C2+E1]

## KB-XIXI-7AD80A37EB19｜目标

```yaml
title_path:
- 深度模块：定位与策略深拆
- 定位与策略深拆-02｜用户分层与核心痛点建模
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 6911
- 6913
platforms:
- platform_agnostic
stages:
- account_positioning
- user_research
- private_domain_crm
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 用户分层
- 定位
- 痛点
is_reusable_template: false
```

明确不同用户阶段的任务、焦虑、阻力和付费动机。

## KB-XIXI-1844DEE91965｜目标

```yaml
title_path:
- 深度模块：定位与策略深拆
- 定位与策略深拆-03｜一句话定位与反定位
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 6987
- 6989
platforms:
- platform_agnostic
stages:
- account_positioning
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 定位
is_reusable_template: false
```

用一句话说明为谁、解决什么、凭什么，并明确不做什么。

## KB-XIXI-1626C0981B95｜定位与策略深拆-04｜对标账号拆解与差异化地图

```yaml
title_path:
- 深度模块：定位与策略深拆
- 定位与策略深拆-04｜对标账号拆解与差异化地图
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 7059
- 7062
platforms:
- platform_agnostic
stages:
- account_positioning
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
- 定位
- E1
- C2
- C1
is_reusable_template: false
```

**知识来源与属性：** 第1、3课；[C1+C2+E1]

## KB-XIXI-A1F63B40E86E｜目标

```yaml
title_path:
- 深度模块：定位与策略深拆
- 定位与策略深拆-04｜对标账号拆解与差异化地图
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 7063
- 7065
platforms:
- platform_agnostic
stages:
- account_positioning
- topic_planning
- business_strategy
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 定位
- 选题
- 商业
is_reusable_template: false
```

系统拆解对标的选题、叙事、形式、商业化和空白位，形成可执行差异。

## KB-XIXI-5E26C90F7F8F｜前置输入

```yaml
title_path:
- 深度模块：定位与策略深拆
- 定位与策略深拆-04｜对标账号拆解与差异化地图
- 前置输入
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 7066
- 7068
platforms:
- platform_agnostic
stages:
- account_positioning
- live_streaming
- engagement
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 定位
- 评论
- 直播
is_reusable_template: false
```

20—50个对标账号、爆款列表、评论、直播、产品。

## KB-XIXI-8E011AF2A6E3｜定位与策略深拆-05｜平台选择与内容形态适配

```yaml
title_path:
- 深度模块：定位与策略深拆
- 定位与策略深拆-05｜平台选择与内容形态适配
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 7135
- 7138
platforms:
- platform_agnostic
stages:
- account_positioning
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
- 定位
- E1
- C2
- C1
is_reusable_template: false
```

**知识来源与属性：** 第1、3、5课；[C1+C2+E1+外部补充]

## KB-XIXI-C5B125DF5FA3｜目标

```yaml
title_path:
- 深度模块：定位与策略深拆
- 定位与策略深拆-05｜平台选择与内容形态适配
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 7139
- 7141
platforms:
- platform_agnostic
stages:
- account_positioning
- publishing_distribution
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 推荐机制
- 定位
is_reusable_template: false
```

根据平台用户意图、内容消费方式、搜索与推荐机制选择主阵地和内容形态。

## KB-XIXI-BEB488E056D9｜前置输入

```yaml
title_path:
- 深度模块：定位与策略深拆
- 定位与策略深拆-05｜平台选择与内容形态适配
- 前置输入
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 7142
- 7144
platforms:
- platform_agnostic
stages:
- account_positioning
- conversion
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 定位
- 转化
is_reusable_template: false
```

目标用户平台使用习惯、团队能力、内容形式、转化路径。

## KB-XIXI-A46B1A3D3AE0｜定位与策略深拆-07｜人设标签与反差机制

```yaml
title_path:
- 深度模块：定位与策略深拆
- 定位与策略深拆-07｜人设标签与反差机制
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 7287
- 7290
platforms:
- platform_agnostic
stages:
- account_positioning
content_type: guidance
evidence_labels:
- C2
- E1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 定位
- E1
- C2
- 人设
is_reusable_template: false
```

**知识来源与属性：** 第1、2、3、7课；[C2+E1]

## KB-XIXI-5274AF9BCE21｜目标

```yaml
title_path:
- 深度模块：定位与策略深拆
- 定位与策略深拆-07｜人设标签与反差机制
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 7291
- 7293
platforms:
- platform_agnostic
stages:
- account_positioning
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 定位
- 人设
is_reusable_template: false
```

建立稳定可识别的人设，同时避免标签化过度导致内容僵化。

## KB-XIXI-094DB5697448｜目标

```yaml
title_path:
- 深度模块：定位与策略深拆
- 定位与策略深拆-08｜商业路径倒推内容规划
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 7367
- 7369
platforms:
- platform_agnostic
stages:
- account_positioning
- conversion
- business_strategy
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 定位
- 成交
- 商业
is_reusable_template: false
```

从成交产品和决策链倒推内容主题、信任证据和CTA。
