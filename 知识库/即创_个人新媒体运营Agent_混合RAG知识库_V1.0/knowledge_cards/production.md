---
title: 即创混合RAG知识卡｜production
schema_version: 1.0.0
build_date: 2026-07-29
chunk_count: 96
---

# production 知识卡

> 每个二级标题对应一个可独立检索的知识块。JSONL与SQLite中的chunk_id与此处一致。

## KB-FULL-47D09F43B4B7｜8.4 剪辑顺序

```yaml
title_path:
- 8. 拍摄、素材与剪辑生产SOP
- 8.4 剪辑顺序
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 370
- 380
platforms:
- platform_agnostic
stages:
- editing_packaging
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
- 剪辑
- 关键词
- 拍摄
- 封面
- 字幕
is_reusable_template: false
```

1. 先做信息粗剪，保证逻辑和证据。
2. 删除无效重复、口头填充和不必要铺垫。
3. 调整节奏，但不通过误剪改变人物原意。
4. 加入B-roll、屏录、图表、关键词和结构提示。
5. 校准字幕、专业名词、数字和引用。
6. 音频降噪、响度、音乐与人声平衡。
7. 画面调色、封面帧、品牌元素和AI标识。
8. 导出平台版本，完成技术与内容质检。

## KB-FULL-546D11547D93｜8.5 视觉节奏

```yaml
title_path:
- 8. 拍摄、素材与剪辑生产SOP
- 8.5 视觉节奏
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 381
- 384
platforms:
- platform_agnostic
stages:
- editing_packaging
- interview_shooting
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 剪辑
- 拍摄
- 字幕
is_reusable_template: false
```

剪辑不是每两秒强行切镜。信息密度高时要给读者理解时间，情绪叙事要保留停顿，教程要让画面与步骤同步。转场、音效、贴纸和花字只在帮助层级、强调或情绪时使用。字幕不应遮挡人物表情、产品关键区域和平台按钮。

## KB-FULL-64D7B4F97AAC｜8.6 成片验收

```yaml
title_path:
- 8. 拍摄、素材与剪辑生产SOP
- 8.6 成片验收
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 385
- 388
platforms:
- platform_agnostic
stages:
- editing_packaging
- risk_compliance
- interview_shooting
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- CTA
- 版权
- 拍摄
- 封面
- 字幕
- 剪辑
is_reusable_template: false
```

技术：画幅、分辨率、文件、音画同步、字幕、安全区、封面。内容：主张、证据、边界、敏感信息、AI标识、版权、品牌一致性。业务：CTA、链接或承接是否可用，客服是否准备，库存和价格是否一致。

## KB-FULL-C88855C2A14A｜SOP-030｜精剪与包装

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-030｜精剪与包装
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 1207
- 1221
platforms:
- platform_agnostic
stages:
- editing_packaging
- risk_compliance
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
- 字幕
- 包装
- 指标
- SOP-030
- H1
- E1
- B-
- 隐私
- 版权
- 检索
- 封面
- 定位
- 发布
- 危机
is_reusable_template: false
```

| 字段 | 内容 |
| --- | --- |
| 触发条件 | 粗剪通过 |
| 必要输入 | 品牌规范、素材 |
| 执行步骤 | 节奏、B-roll、字幕、音频、调色、图表、AI标识和封面帧 |
| 交付物 | 成片V1 |
| 主要指标 | 一次通过率 |
| 关键风险 | 过度包装、字幕错误 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“过度包装、字幕错误”发生，立即暂停自动推进并升级。

## KB-FULL-2CBB05CAF9F4｜DIAG-014｜剪辑返工高

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-014｜剪辑返工高
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2365
- 2371
platforms:
- platform_agnostic
stages:
- editing_packaging
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- DIAG-014
- 禁止
- 包装
- 剪辑
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：评审标准不一致或粗剪前做包装；先锁逻辑、证据和品牌规范，再精剪。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-EB72FB4BB181｜15. WF-010｜标题与封面变量工厂

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 15. WF-010｜标题与封面变量工厂
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 4127
- 4134
platforms:
- platform_agnostic
stages:
- editing_packaging
- automation_workflow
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
- 标题
- 封面
- 业务目标
- 自动化
- 工作流
- WF-010
- 痛点
- 实验
- 包装
is_reusable_template: false
```

**业务目标：**系统生成可解释的标题和封面变量，用实验替代主观争论。

**触发器：**内容进入包装阶段。

**输入对象：**核心结论；用户痛点；证据；平台限制；品牌视觉。

## KB-FULL-F6FDDD46CB91｜36.4 哔哩哔哩

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 36.4 哔哩哔哩
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5608
- 5621
platforms:
- bilibili
stages:
- editing_packaging
- automation_workflow
- publishing_distribution
content_type: platform_rule
evidence_labels:
- P1
- W1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 自动化
- 字幕
- agent
- 封面
- 哔哩哔哩
- 发布
- 工作流
- W1
- P1-P2
- 评论
- 访谈
- 直播
- 标题
- 审核
- b站
is_reusable_template: false
```

**适合场景：**中长视频、知识内容、专栏。

**推荐自动化等级：**P1-P2。

**官方能力与接入策略：**B站开放平台提供账号授权、视频稿件发布、删除、查询和数据能力，需申请相应权限。[W1]

**发布输入：**视频分片、封面、标题、简介、分区、标签、字幕、转载声明。

**技术实施：**大文件分片上传；保存预处理与合片状态；投稿后查询审核；字幕、章节和封面单独管理。

**运营实施：**适合把访谈、直播和课程内容做结构化长视频。自动化重点是转写、章节、字幕、简介、投稿状态和评论问题整理。

## KB-FULL-07B4CE1B50CE｜第二层：声画

```yaml
title_path:
- 33. 抖音短视频、直播与千川经营系统
- 33.2 短视频质量五层
- 第二层：声画
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20875
- 20882
platforms:
- douyin
stages:
- editing_packaging
- live_streaming
- account_positioning
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 字幕
- 直播
- 抖音
- 定位
is_reusable_template: false
```

- 声音清晰、稳定、音量适中。
- 方言或专业术语需要帮助理解的字幕。
- 画面清晰、稳定、曝光合理。
- 字幕、贴纸和Logo不遮挡主体。
- 画面、人物和场景与账号可信定位一致。

## KB-FULL-5DA6095DFA9E｜SRC｜【新媒体运营】小红书运营28天落地SOP.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.2 小红书（22份）
- SRC｜【新媒体运营】小红书运营28天落地SOP.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23183
- 23208
platforms:
- xhs
- wechat_private
stages:
- editing_packaging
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
- 关键词
- 笔记
- 标题
- 文案
- 拍摄
- 封面
- 账号定位
- 定位
- 包装
- 剪辑
- SRC
- SHEET
- DAY7-DAY10
- DAY4-DAY6
- DAY4
is_reusable_template: false
```

- **分类**：小红书、项目管理/绩效/排期
- **结构**：工作表：小红书运营28天落地SOP
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]小红书运营28天落地SOP
- 小红书运营28天SOP标准化流程
- 项目 | 时间 | 事项 | 内容 | 注意要点
- 竞争调研 | DAY1-DAY3 | 找到同行业头部账号 | 搜索产品关键词、行业大品牌名称，找到5-10个头部账号
- 找到同行业腰部账号 | 搜索产品关键词、行业大品牌名称，找到10个腰部账号
- 账号定位 | DAY4 | 根据用户人群 | 根据自己企业想吸引的客户特点，梳理出人群画像 | 认真思考你想吸引什么人？这些人关心什么？
- 企业产品 | 梳理可以输出的内容列表（穷尽） | 用户可能需要提供什么价值，有什么攻略，干货
- 内容调性 | 根据企业品牌形象和用户特点，梳理自己的内容调性 | 你的这个人群对什么内容会感兴趣？
- 赛道定位 | 和竞争对手的差异化 | 对手号少你就矩阵干他，对手号多你就差异化干他，对手不付费你就付费干死他，对手背书弱你就身份压死他。对手一定有缺点！没有无缺点的对手！！！
- 内容筹备 | DAY4-DAY6 | 内容模板、标题模板 | 根据前面的调研，总结提炼爆款笔记的文案套路、拍摄套路、剪辑套路。标题模板 | 高度提炼，提炼爆款标题特征，对手最喜欢重复的东西一定是爆款元素！！
- DAY7-DAY10 | 内容策划 | 根据3种内容模板，写出内容文案15个 | 模仿替换，洗稿洗聪明点，别他妈的牛头不对马嘴！
- DAY11-DAY14 | 视频拍摄or笔记洗稿 | 输出15个文案的拍摄视频or洗稿15篇笔记 | 要洗超过30%，可以换形式抄！！！
- DAY15-DAY20 | 视频制作or笔记撰写 | 视频剪辑、包装 | 注意封面！！！封面！！！封面！！！
- 诱饵制作 | 制作能够引流到私域流量的诱饵 | 诱饵一定要看上去有价值！狠一点可以拿别人付费的东西送！
- 账号注册 | 注册小红书账号2-3个，申请1个蓝V | 不要一次性全部注册蓝V了！
- 账号包装 | 头像、昵称、简介、头图 | 品牌+品名+口号+产品+关键词+转化理由
- 启动期 | DAY22-DAY28 | 更新内容 | 每天上传内容，建议晚上7点后 | 你能写出多少就给我更多少！
- 加速期 | 在上一个周期后，找到内容的调性后，开始尝试蹭热点，蹭官方活动，打磨增长模型

## KB-FULL-08EBD2D7C5CB｜SRC｜短视频对标账号采集表.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜短视频对标账号采集表.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 24158
- 24169
platforms:
- douyin
stages:
- editing_packaging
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
- 剪辑
- SRC
- SHEET
- 风险
- 检索
- 拍摄
is_reusable_template: false
```

- **分类**：抖音短视频
- **结构**：工作表：Sheet1
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 对标账号采集表
- 对标账号 | 领域特点 | 选择理由 | 与自己有交集的地方 | 匹配打分 | 能不能模仿学习 | 自己参考 需要提升的 地方 | 账号评价
- 账号内容涉及的领域， 如：搞笑、家庭等 | 这个账号你发现他的理由， 吸引你的原因 如：账号变现力强 | 1、达人所在的账号行业与你所在的行业是否有交集 2、内容输出点和你的输出点是否有交集 3、达人的个人简介、履历与你是否有交集 4、这些账号在画面，剪辑，表达力是否有值得 借鉴的？ | 根据交集 进行打分 | 你觉得这个账号 有哪些部分 是你可以模仿学习的 比如：话题、拍摄、剪辑、表达等 | 你与这个账号 差别最大的地方 | 你对这个账号的 主观的评价

## KB-FULL-F13B10883C4C｜SRC｜2022年年度个人日历日程.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.12 项目管理/绩效/排期（17份）
- SRC｜2022年年度个人日历日程.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28249
- 28274
platforms:
- platform_agnostic
stages:
- editing_packaging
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
- 封面
- SRC
- SHEET
- 风险
- 检索
is_reusable_template: false
```

- **分类**：项目管理/绩效/排期
- **结构**：工作表：封面；1月；2月；3月；4月；5月；6月；7月；8月；9月；10月；11月；12月；表格使用说明
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]封面
- 2022
- 一季度 | 1月 | 2月 | 3月
- 1900-01-04 00:00:00 | 00:00:00 | 00:00:00
- 二季度 | 4月 | 5月 | 6月
- [SHEET]1月
- [SHEET]2月
- [SHEET]3月
- [SHEET]4月
- [SHEET]5月
- [SHEET]6月
- [SHEET]7月
- [SHEET]8月
- [SHEET]9月
- [SHEET]10月
- [SHEET]11月
- [SHEET]12月
- [SHEET]表格使用说明

## KB-XIXI-8F7B02C1C07C｜12.1 备份优先 [C1]

```yaml
title_path:
- 12. 阶段10：素材管理与划稿
- 12.1 备份优先 [C1]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 831
- 838
platforms:
- platform_agnostic
stages:
- editing_packaging
- asset_management
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 素材管理
- C1
- 剪辑
- 划稿
is_reusable_template: false
```

所有素材先备份，再开始剪辑。建议至少保留：

- 原始卡/设备；
- 工作硬盘；
- 云端或第二块硬盘。

## KB-XIXI-63D47CE688E0｜12.4 划稿八步 [C1]

```yaml
title_path:
- 12. 阶段10：素材管理与划稿
- 12.4 划稿八步 [C1]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 867
- 877
platforms:
- platform_agnostic
stages:
- editing_packaging
- title_hook
- asset_management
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
- C1
- 标题
- 开头
- 封面
- 字幕
- 人设
is_reusable_template: false
```

1. 识别字幕；
2. 完整看素材；
3. 提炼单条主题；
4. 标记人设、流量、价值、营销片段；
5. 删除重复和无效铺垫；
6. 重排逻辑；
7. 精炼语言；
8. 设计开头、标题、封面和结尾行动。

## KB-XIXI-75676BACD3B0｜13.1 剪辑目标

```yaml
title_path:
- 13. 阶段11：剪辑、标题、封面与包装
- 13.1 剪辑目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 906
- 909
platforms:
- platform_agnostic
stages:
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
- 剪辑
- 标题
- 封面
- 包装
is_reusable_template: false
```

剪辑不是把停顿全部删掉，而是让信息、情绪和人物形成清晰节奏。

## KB-XIXI-0B5B70E4864D｜内容层

```yaml
title_path:
- 13. 阶段11：剪辑、标题、封面与包装
- 13.1 剪辑目标
- 内容层
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 910
- 917
platforms:
- platform_agnostic
stages:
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
- 剪辑
- 标题
- 封面
- 包装
is_reusable_template: false
```

- 单一主题；
- 逻辑完整；
- 证据充分；
- 无无效重复；
- 不扭曲原意。

## KB-XIXI-3CF411501F36｜节奏层

```yaml
title_path:
- 13. 阶段11：剪辑、标题、封面与包装
- 13.1 剪辑目标
- 节奏层
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 918
- 925
platforms:
- platform_agnostic
stages:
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
- 剪辑
- 标题
- 开头
- 封面
- 包装
is_reusable_template: false
```

- 开头快速进入；
- 重点前置；
- 情绪有起伏；
- 画面变化服务理解；
- 留出必要呼吸。

## KB-XIXI-0299A3CB361F｜人设层

```yaml
title_path:
- 13. 阶段11：剪辑、标题、封面与包装
- 13.1 剪辑目标
- 人设层
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 926
- 931
platforms:
- platform_agnostic
stages:
- editing_packaging
- title_hook
- account_positioning
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 剪辑
- 标题
- 封面
- 包装
- 人设
is_reusable_template: false
```

- 保留自然语气；
- 保留能体现性格的反应；
- 不把所有视频剪成同一种机械节奏。

## KB-XIXI-6D6771A09B27｜13.2 开头结构

```yaml
title_path:
- 13. 阶段11：剪辑、标题、封面与包装
- 13.2 开头结构
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 932
- 943
platforms:
- platform_agnostic
stages:
- editing_packaging
- title_hook
- user_research
content_type: principle
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 痛点
- 标题
- 开头
- 封面
- 包装
- 剪辑
is_reusable_template: false
```

可从课程中的冲突、反认知、数字、目标人群和故事机制中组合：

```text
目标人群 + 具体痛点
反常识结论 + 证据预告
冲突现场 + 问题抛出
结果数字 + 达成路径
真实故事最强一幕 + 回溯原因
```

## KB-XIXI-9690166A33AA｜13.4 封面方法 [C1]

```yaml
title_path:
- 13. 阶段11：剪辑、标题、封面与包装
- 13.4 封面方法 [C1]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 959
- 969
platforms:
- xhs
stages:
- editing_packaging
- title_hook
content_type: principle
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 封面
- 小红书
- WHY
- WHERE
- WHEN
- WHAT
- HOW
- C1
- 标题
- 包装
- 剪辑
is_reusable_template: false
```

封面可使用WHO、WHEN、WHERE、WHAT、WHY、HOW、EMOTION结构。原则：

- 单图干净、有情绪；
- 双图用于对比；
- 多图风格统一；
- 同账号形成统一视觉；
- 干货内容可用数字结构体现密度；
- 小红书尤其重视封面点击。

## KB-XIXI-D9FB7249DD8E｜29. 课程来源映射

```yaml
title_path:
- 29. 课程来源映射
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2358
- 2373
platforms:
- wechat_private
stages:
- editing_packaging
- topic_planning
- paid_growth
content_type: principle
evidence_labels:
- E1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 项目筛选
- rag
- 采访
- 选题
- 私域
- 矩阵
- 直播
- 母题
- 标题
- 拍摄
- 投流
- 投放
- 封面
- 定位
- 合规
is_reusable_template: false
```

| 知识模块 | 主要课程 | 补充课程 |
|---|---|---|
| 行业趋势、职业心法 | 第1课 | 第7课 |
| 项目筛选、合作模式 | 第6课 | 第1、7课 |
| IP资产盘点 | 第2课 | 第3课 |
| 定位、母题、选题 | 第3课 | 第1、2、7课 |
| 采访、拍摄 | 第2、4课 | 第3课 |
| 划稿、剪辑、标题封面 | 第2课 | 第5课 |
| 发布、投流、合规 | 第5课 | 第1课 |
| 直播、私域 | 第5课 | 第7课 |
| 编导个人IP | 第7课 | 第1、6课 |
| 矩阵号、投放素材 | 第7课 | 第5课 |
| RAG和Agent工程化 | 七课整合E1 | — |

## KB-XIXI-73ADCB93B4DA｜3.8 划稿

```yaml
title_path:
- 三、核心术语表
- 3.8 划稿
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4193
- 4196
platforms:
- platform_agnostic
stages:
- editing_packaging
- account_positioning
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 字幕
- 剪辑
- 划稿
- 人设
is_reusable_template: false
```

在剪辑前通读字幕与素材，提炼主题、重组表达顺序、删除冗余、标注人设／流量／价值／营销片段的过程。

## KB-XIXI-68C502D0D74E｜4.5.4 生产层

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.5 IP编导的能力地图
- 4.5.4 生产层
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4366
- 4374
platforms:
- platform_agnostic
stages:
- editing_packaging
- interview_shooting
- title_hook
content_type: template
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 素材管理
- 标题
- 机位
- 拍摄
- 封面
- 包装
- 剪辑
is_reusable_template: false
```

- 场景与机位；
- 拍摄状态；
- 素材管理；
- 剪辑节奏；
- 标题、封面和包装；
- 批量生产与模板复用。

## KB-XIXI-D7B96A6B12C9｜阶段一：执行入门

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.6 职业发展地图
- 4.6.2 五阶段晋升参考
- 阶段一：执行入门
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4410
- 4417
platforms:
- platform_agnostic
stages:
- editing_packaging
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 剪辑
is_reusable_template: false
```

- 没有项目参与经验；
- 没有独立操盘案例；
- 课程薪资示例：5000元／月以下；
- 工作以视频剪辑和简单运营为主；
- 往往不会参与核心内容决策。

## KB-XIXI-F6F6B739E71A｜5.8.1 素材备份

```yaml
title_path:
- 五、第2课：拍摄剪辑篇
- 5.8 素材管理与剪辑SOP
- 5.8.1 素材备份
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4944
- 4947
platforms:
- platform_agnostic
stages:
- editing_packaging
- interview_shooting
- asset_management
content_type: sop
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 素材管理
- 剪辑
- 拍摄
is_reusable_template: false
```

必须先备份，防止素材丢失，也便于客户后续调用。

## KB-XIXI-4B45E35C0A4F｜5.8.3 划稿流程

```yaml
title_path:
- 五、第2课：拍摄剪辑篇
- 5.8 素材管理与剪辑SOP
- 5.8.3 划稿流程
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4968
- 4978
platforms:
- platform_agnostic
stages:
- editing_packaging
- title_hook
- interview_shooting
content_type: sop
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 素材管理
- 剪辑
- 标题
- 拍摄
- 开头
- 封面
- 字幕
- 划稿
- 人设
is_reusable_template: false
```

1. 识别字幕；
2. 完整看一遍素材；
3. 提炼单条视频主题；
4. 标记人设、流量、价值、营销片段；
5. 删除口头重复和无效铺垫；
6. 重排逻辑；
7. 精炼语言；
8. 设计开头、标题、封面和结尾行动。

## KB-XIXI-DF3E27B13C6F｜5.10.1 图片原则

```yaml
title_path:
- 五、第2课：拍摄剪辑篇
- 5.10 封面方法
- 5.10.1 图片原则
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5016
- 5022
platforms:
- platform_agnostic
stages:
- editing_packaging
- title_hook
- interview_shooting
content_type: principle
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 封面
- 标题
- 拍摄
- 剪辑
is_reusable_template: false
```

- 单图：干净、好看、符合标题，有情绪更佳；
- 双图：用于前后变化或对比；
- 多图：图片风格保持一致；
- 同一账号的封面系统尽量统一。

## KB-XIXI-2FFCE3740AFB｜5.10.2 封面文案公式

```yaml
title_path:
- 五、第2课：拍摄剪辑篇
- 5.10 封面方法
- 5.10.2 封面文案公式
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5023
- 5034
platforms:
- platform_agnostic
stages:
- editing_packaging
- script_copy
- interview_shooting
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 封面
- WHY
- WHO
- WHERE
- WHEN
- WHAT
- HOW
- EMOTION
- 文案
- 拍摄
- 剪辑
is_reusable_template: false
```

- WHO：明确人群，如小个子、准初三学生；
- WHEN：时间和节点，如月度、节庆、年终；
- WHERE：使用场景，如通勤、旅行、家庭；
- WHAT：明确内容，如3个APP、10部纪录片；
- WHY：提出原因和问题；
- HOW：步骤、方法、从A到B；
- EMOTION：情绪和态度。

如果视频包含大量干货，封面应使用“1、2、3”等结构体现价值密度。

## KB-XIXI-3C13E2268C5D｜5.12 作业

```yaml
title_path:
- 五、第2课：拍摄剪辑篇
- 5.12 作业
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5054
- 5057
platforms:
- platform_agnostic
stages:
- editing_packaging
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
- 剪辑
- 标题
- 文案
- 拍摄
- 封面
- 发布
is_reusable_template: false
```

课程作业为：从已有素材中完成一段短视频剪辑，并为视频设计标题、封面和发布文案。

## KB-XIXI-F684D8A17D7E｜6.10.3 小红书重点

```yaml
title_path:
- 六、第3课：账号定位策划篇
- 6.10 如何借鉴爆款
- 6.10.3 小红书重点
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5252
- 5255
platforms:
- xhs
stages:
- editing_packaging
- account_positioning
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 小红书
- 账号定位
- 封面
- 定位
is_reusable_template: false
```

课程明确提出，小红书借鉴时尤其重视封面。封面决定用户是否进入内容，应优先研究对标内容的视觉信息层级、文字数量和人群表达。

## KB-XIXI-722C10931F5E｜10.3 IP孵化手五个发展阶段

```yaml
title_path:
- 十、第7课：编导IP打造、矩阵号与投放素材
- 10.3 IP孵化手五个发展阶段
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5929
- 5940
platforms:
- wechat_private
stages:
- editing_packaging
- topic_planning
- script_copy
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 剪辑
- 选题
- 私域
- 矩阵
- 直播
- 文案
- 投放
is_reusable_template: false
```

| 阶段 | 能力与经验 | 课程薪资示例 | 工作内容 |
|---|---|---:|---|
| 阶段一 | 没有项目参与经验，没有独立操盘案例 | 5000元／月以下 | 剪辑视频、简单运营，通常不参与内容决策 |
| 阶段二 | 参与过账号，具备网感和相应技能 | 8000元／月以下 | 配合选题、文案、剪辑、运营，通常不是项目负责人 |
| 阶段三 | 服务过1—2个IP，有行业经验或强背书 | 1万元／月以上 | 开始独立做IP，对顶层设计和落地执行负责 |
| 阶段四 | 从0到1操盘过IP并做出结果 | 约2万元／月，视赛道 | 从0到1起号，努力达到客户目标 |
| 阶段五 | 有自有获客渠道、IP账号、圈子和转介绍 | 10万元以上 | 管理流量、直播、私域和团队，通常成为合伙人或老板 |

所有薪资为课程案例口径。

## KB-XIXI-679DF9E70939｜拍摄剪辑与素材工程深拆-12｜封面与标题协同

```yaml
title_path:
- 深度模块：拍摄剪辑与素材工程深拆
- 拍摄剪辑与素材工程深拆-12｜封面与标题协同
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 9877
- 9880
platforms:
- platform_agnostic
stages:
- editing_packaging
- interview_shooting
- title_hook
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
- 拍摄
- 剪辑
- E1
- C2
- C1
- 标题
- 封面
is_reusable_template: false
```

**知识来源与属性：** 第2、3、5课；[C1+C2+E1]

## KB-XIXI-AAAB8356510E｜目标

```yaml
title_path:
- 深度模块：拍摄剪辑与素材工程深拆
- 拍摄剪辑与素材工程深拆-12｜封面与标题协同
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 9881
- 9883
platforms:
- platform_agnostic
stages:
- editing_packaging
- title_hook
- interview_shooting
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 标题
- 拍摄
- 封面
- 剪辑
is_reusable_template: false
```

让封面负责停留、标题负责承诺，避免信息重复和夸张失真。

## KB-FULL-502AC336AAFF｜8.1 拍摄前

```yaml
title_path:
- 8. 拍摄、素材与剪辑生产SOP
- 8.1 拍摄前
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 354
- 361
platforms:
- platform_agnostic
stages:
- interview_shooting
- script_copy
- risk_compliance
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 拍摄
- 关键词
- B-
- 隐私
- 镜头
- 脚本
- 私信
- 版权
- 机位
- 口播
- 剪辑
is_reusable_template: false
```

- 冻结脚本版本与证据，不在现场临时改变核心承诺。
- 生成镜头单：镜号、景别、机位、人物、动作、台词、B-roll、道具、时长、收音、备注。
- 现场检查：电量、存储、画幅、帧率、白平衡、曝光、对焦、收音、背景噪声、版权元素和隐私信息。
- 人物准备：关键词提纲而非死背；敏感问答预演；服装与背景分离；口播节奏和停顿。
- 备份计划：主机、备用机、双录音、素材卡、充电与网络。

## KB-FULL-3E8652EB0EAF｜8.2 拍摄中

```yaml
title_path:
- 8. 拍摄、素材与剪辑生产SOP
- 8.2 拍摄中
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 362
- 365
platforms:
- platform_agnostic
stages:
- interview_shooting
- editing_packaging
- title_hook
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- 拍摄
- 剪辑
- 隐私
- 采访
- 开头
- 商业
- 口播
is_reusable_template: false
```

每个关键段落至少录制：标准版、短版、情绪版；保留前后2—3秒余量。口播错误从完整句开头重来，便于剪辑。采访时主持人不要抢答，先追问“具体发生了什么”“能给一个数字吗”“当时为什么这样决定”“失败在哪里”。拍摄真实客户、员工、门店和屏幕前，核对肖像、隐私、商业秘密和授权。

## KB-FULL-227F2BA872B1｜8.3 素材入库

```yaml
title_path:
- 8. 拍摄、素材与剪辑生产SOP
- 8.3 素材入库
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 366
- 369
platforms:
- platform_agnostic
stages:
- interview_shooting
- script_copy
- risk_compliance
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- 拍摄
- 脚本
- 版权
- 机位
- 剪辑
is_reusable_template: false
```

目录建议：`项目/日期/拍摄批次/机位/原始视频/音频/图片/屏录/授权/脚本/工程/导出`。文件名：`project_topic_scene_take_camera_date`。建立素材表：资产ID、人物、场景、主题、关键语义、授权范围、期限、版权、清晰度、可用区间、敏感信息、关联内容。

## KB-FULL-915D51506F04｜DIAG-013｜拍摄很多可用素材少

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-013｜拍摄很多可用素材少
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2358
- 2364
platforms:
- platform_agnostic
stages:
- interview_shooting
- script_copy
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: true
requires_verification: true
risk_level: critical
keywords:
- DIAG-013
- 镜头
- 脚本
- 禁止
- 拍摄
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：脚本和镜头单弱、现场收音/曝光问题、人物准备不足；提高拍前准备和场记。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-0B7C2A31668C｜T-21至T-14：素材生产

```yaml
title_path:
- 32. 小红书0—1、内容生产与新品上市系统
- 32.4 新品上市四周SOP
- T-21至T-14：素材生产
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20742
- 20752
platforms:
- xhs
stages:
- interview_shooting
- editing_packaging
content_type: template
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 小红书
- T-
- 采访
- 包装
is_reusable_template: false
```

- 产品静物照
- 使用场景照
- 产品展示视频
- 原理/成分解释视频
- 安全性或性能实测
- 生产、包装和发货过程
- 创始人/研发/用户采访
- 设计模板和品牌视觉

## KB-FULL-ADCE26E82421｜第7—10天：集中生产

```yaml
title_path:
- 33. 抖音短视频、直播与千川经营系统
- 33.1 15天启动框架
- 第7—10天：集中生产
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20842
- 20851
platforms:
- douyin
stages:
- interview_shooting
- risk_compliance
- editing_packaging
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 机位
- 脚本
- 直播
- 拍摄
- 抖音
- 封面
- 审核
- 字幕
- 命名
- 合规
- 发布
is_reusable_template: false
```

- 批量脚本
- 拍摄通告
- 单机位/多机位配置
- 素材命名和备份
- 粗剪、精剪、字幕、封面
- 内容和合规审核
- 发布包准备

## KB-FULL-C524ACFE6FFF｜SRC｜【内容运营】抖音电商优质内容评价标准（短视频+直播）.xlsx（1/2）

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
- interview_shooting
- script_copy
- live_streaming
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 拍摄
- 抖音
- 直播
- 字幕
- SRC
- SHEET
- 风险
- 脚本
- 检索
- 文案
is_reusable_template: false
```

- **分类**：抖音短视频、直播、电商/店铺/选品、内容/文案/脚本
- **结构**：工作表：Sheet1
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 判断维度 | 标准解读 | 【优质内容】表现 | 【普通内容】表现 | 【低质内容】表现
- 平台底线 | 内容不涉及违法违规问题，包括但不限于：低俗色情、不良价值观以及其他不符合平台规则或存在违反法律、法规的元素 | 不涉及平台安全、严重内容违规问题，符合内容安全标准 | 不涉及平台安全、严重内容违规问题，符合内容安全标准 | 不涉及平台安全、严重内容违规问题，符合内容安全标准
- 不涉及虚假宣传、站外引流、违规营销、售卖违禁品、假货等底线违规问题，符合电商内容安全标准 | 不涉及虚假宣传、站外引流、违规营销、售卖违禁品、假货等底线违规问题，符合电商内容安全标准 | 不涉及虚假宣传、站外引流、违规营销、售卖违禁品、假货等底线违规问题，符合电商内容安全标准
- 声画质量 | 声音质量 | 清晰流畅度 | 【判断核心】：听觉质量怎么样（是否卡顿/有噪声）是否影响用户进一步了解信息 | 清晰度好： | 清晰度差：
- 可读性 | 【判断核心】：视频的原声/配音等，是否可被用户听清楚/听明白 | 可读性好： | 可读性差：
- 画面质量 | 清晰度 | 【判断核心】：视觉质量怎么样（看起来是否清晰、流畅），是否影响用户观看 | 清晰度好： | 清晰度一般： | 清晰度差：
- a. 画面是否被马赛克、贴纸、logo、花字等元素大面积遮挡，影响画面美观/信息传递的程度 | a. 画面非常整洁，出镜的商品或人物主体清晰可见，无贴纸、字幕、马赛克等大面积遮挡（占比不超过5%） | a. 画面无明显遮挡不影响出镜主体展示 | a. 画面被贴纸、字幕、马赛克、花字等遮挡超过30%，影响出镜主体展示
- 色彩曝光 | 【判断核心】：画面的色彩/曝光，结合内容本身的场景下是否合理且影响信息展示或影响用户观看（如：4K技术还原“清朝末年的百姓生活”，画质很一般，色彩很一般，但属于合理的情况） | 色彩曝光好： | 色彩曝光差：
- 主体形象/背景形象 | 【判断核心】：出镜的商品、（主要）出镜人、背景场地的形象怎么样 | 主体形象好： | 主体形象差：
- a. 商品形象：陈列有序 | a. 商品陈列有序，商品整体/细节信息被较好展示 | a. 商品陈列不整齐/杂乱
- a. 背景整洁：拍摄背景干净整洁，背景、商品可以明确区分 | a. 背景杂乱：背景杂乱（如：商品随意堆砌）
- b. 场地专业：拍摄场景/场地与商品搭配和谐不突兀 | b. 场地较差：拍摄录制场地影响（主要）出镜人或商品展示（如：室外、楼道等）
- 视听结合 | 【判断核心】：声音和口型/画面是否同步，是否影响用户视听观感 | 声画同步好： | 声画同步差：
- 信息含量 | 专业度 | 【判断核心】：是否可持续向用户正向输出，让用户看获得增益（如：加深商品了解、学到知识） | 专业度高 | 专业度一般 | 专业度差

## KB-FULL-3640A9FBC5A2｜SRC｜抖音对标账号.xls（3/3）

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
- wechat_private
stages:
- interview_shooting
- private_domain_crm
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 拍摄
- 抖音
- SRC
- 私域
is_reusable_template: false
```

- 2 | 好摄的鹏哥 | 4.4w | 19 | 个人照片 | 时装摄影师 | 和一群模特合影 | 2m-3m | 竖屏 | 周围可以利用的 | 专业摄影师 | 时装摄影师 | 轻松、有趣有料 | T恤、休闲 | 城市街道，商场 | 近景 | 真人出镜（对话 | 1.有文化 2.有趣 | 生活，情绪开朗， 有趣有料 | 路人拍摄 | 逛街找美女，对话内容有趣 拍摄 | 引流私域

## KB-FULL-2F91A5CDB198｜SRC｜短视频分镜拉片拆解表.xlsx（3/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜短视频分镜拉片拆解表.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 24116
- 24141
platforms:
- douyin
stages:
- interview_shooting
- script_copy
- editing_packaging
content_type: source_index
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- 镜头
- 包装
- SRC
- SHEET
- 脚本
- 直播
- 文案
- 拍摄
- 抖音
- 开头
- 口播
is_reusable_template: false
```

- 翻拍画面升级建议 | 改变出镜人物（女-妈妈-爸爸） 改变场景：客厅沙发-看电视-早餐场景 改变口播：男人-妈妈-爸爸 换角度 | 先改变开头和结尾，拆解同行镜头角度为参考在进行思考 中间卖点：继续切割，更加形象可感知演绎出来，找同行卖点镜头 继续找优质镜头-混剪进去，搬运：重合：原创=3:7
- [SHEET]8.27休闲零食冻干山渣
- 分镜头
- 画面时长 | 7S | 4S | 4S | 3S | 3S | 3S | 3S | 3S | 2S | 4S | 3S
- 画面内容（服化道场景） | 产品展示 近景拍摄-整体摆放-划开-到处 三个动作 细节特写干净利索 | 细节特写 （转-不同角度展示） 场景：绿叶和红枣搭配，更有冲击力（绿色：健康安全） | 场景布置：串起来的-堆起来的 试吃-嘴和吃神态表情 表现出好吃 拟声词：咬-吱嘎声 | 1：倒出展示 2：山楂生长展示 | 生产车间干净卫生 | 吃特写+拟声词 | 展示 | 生长环境和产地 | 工艺 | 生产车间 | 独立包装 | 大人和孩子试吃 | 2包画面
- 文案 | 如果一个每天大鱼大肉的人坚持吃一个月的冻干山楂，会有什么变化？
| 普通人都不知道山楂是碱性食物 | 我建议你每天来点冻干山楂 | 山楂富含丰富的山楂酸、膳食纤维和黄酮类物质 | 一口下去，酸酸甜甜，酥脆爽口，还不粘牙 | 我们家冻干山楂和别人家的不一样，都是采用山楂之乡的山西大金星鲜果 | 一口下去双倍营养 | 去核急速冻干而成，再进行独立包装，干净卫生又健康 | 买回家大人小孩都抢着吃， | 趁着现在直播间活动，赶紧来试试。
- 脚本逻辑 | 圈定人群-引发好奇 吸睛：运用句型，你知道会有什么变化吗？
-暗示可以减肥 | 科普 | 用料十足，看着好吃 | 好处，及成分 | 工艺讲究 | 安全可靠 | 安全可靠 | 颜色视觉冲击 | 继续刺激味蕾 | 生产环境干净卫生 | 使用人群和场景 | 下指令
- 用户角度 | 看着好吃 好奇有什么变化？
| 好看-新鲜 | 想吃感觉 | 好处这么多，自然健康安全 | 安全卫生 | 安全卫生 | 好看，吃着也不错 | 想吃，流口水 | 更健康，更安全 | 看着好处，还错 | 瞅瞅去
- 画面公式 | 试吃+产品特写+整体展示 | 试吃+特写循环展示 | 辅助镜头：材料-工艺
- [SHEET]分镜头拆解

## KB-XIXI-636D8C8D9C08｜10.1 采访的角色关系 [C1]

```yaml
title_path:
- 10. 阶段8：采访与脚本系统
- 10.1 采访的角色关系 [C1]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 673
- 676
platforms:
- platform_agnostic
stages:
- interview_shooting
- script_copy
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
- C1
- 脚本
is_reusable_template: false
```

编导与IP是共同创作者。编导负责用户和平台视角，IP提供经验、观点与表达。

## KB-XIXI-48E16E05AAAB｜步骤4：沟通拍摄方式

```yaml
title_path:
- 10. 阶段8：采访与脚本系统
- 10.2 采访前SOP
- 步骤4：沟通拍摄方式
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 711
- 721
platforms:
- platform_agnostic
stages:
- interview_shooting
- script_copy
content_type: sop
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
- 镜头
- 脚本
- 拍摄
is_reusable_template: false
```

第4课实战强调提前说明：

- 采访方式；
- 是否会打断和追问；
- 是否会多次重说；
- 镜头、收音和现场人员；
- 素材用途；
- 敏感内容的处理。

## KB-XIXI-8FA89C4DE81E｜10.5 采访控制

```yaml
title_path:
- 10. 阶段8：采访与脚本系统
- 10.5 采访控制
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 742
- 752
platforms:
- platform_agnostic
stages:
- interview_shooting
- script_copy
- risk_compliance
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- 采访
- 隐私
- 脚本
is_reusable_template: false
```

避免：

- 一次问多个问题；
- 为了得到预设答案而诱导；
- IP还没讲完就急于切题；
- 只问观点，不要细节；
- 现场过度纠正语言，破坏状态；
- 为流量逼迫IP透露隐私或虚构经历。

## KB-XIXI-0FEA809623B9｜11.1 场景化原则 [C1]

```yaml
title_path:
- 11. 阶段9：拍摄系统
- 11.1 场景化原则 [C1]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 773
- 784
platforms:
- platform_agnostic
stages:
- interview_shooting
content_type: principle
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- C1
- 拍摄
is_reusable_template: false
```

课程提出“端着拍＝死”，强调降低刻意表演感。可采用：

- 轻剧情；
- 观察感/偷拍感（必须获得授权）；
- 冲突设计；
- 前后对比；
- 多人反应；
- 工作现场；
- 环境与动作共同讲故事。

## KB-XIXI-EBE7A7D0CC19｜11.2 场地选择

```yaml
title_path:
- 11. 阶段9：拍摄系统
- 11.2 场地选择
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 785
- 795
platforms:
- platform_agnostic
stages:
- interview_shooting
- engagement
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 拍摄
- 互动
is_reusable_template: false
```

场地需满足：

- 与主题和IP风格一致；
- 安静、安全、让IP放松；
- 光线和收音可控；
- 背景信息不过度干扰；
- 能容纳互动或多人；
- 拍摄动线可执行。

## KB-XIXI-4F3BF1B0606C｜11.4 镜头采集层次 [E1]

```yaml
title_path:
- 11. 阶段9：拍摄系统
- 11.4 镜头采集层次 [E1]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 814
- 826
platforms:
- platform_agnostic
stages:
- interview_shooting
- title_hook
content_type: guidance
evidence_labels:
- E1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 镜头
- E1
- 拍摄
- 开头
is_reusable_template: false
```

同一主题至少采集：

1. 主叙事镜头；
2. 表情特写；
3. 手部或动作；
4. 场景全景；
5. 业务证据和产品细节；
6. 现场其他人的反应；
7. 可用于开头的强动作或强情绪；
8. 可用于转场的环境素材。

## KB-XIXI-E92FD85AD8DD｜周度

```yaml
title_path:
- 23. 阶段18：团队协作与运营机制
- 23.1 周期节奏
- 周度
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1886
- 1895
platforms:
- wechat_private
stages:
- interview_shooting
- analytics_review
- topic_planning
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
- 选题
- 私域
- 拍摄
- 实验
- 复盘
- 发布
- 剪辑
is_reusable_template: false
```

- 选题会；
- 采访/拍摄；
- 剪辑排期；
- 发布排期；
- 数据复盘；
- 私域反馈；
- 下周实验。

## KB-XIXI-EF99D1C238EE｜31.12 步骤10：采访与生产计划

```yaml
title_path:
- 31. 专题强化一：从零到一的全流程内容策划系统
- 31.12 步骤10：采访与生产计划
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2680
- 2702
platforms:
- platform_agnostic
stages:
- interview_shooting
content_type: schema
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
- 拍摄
is_reusable_template: false
```

每次集中拍摄应以“内容包”为单位，而不是逐条临时拍。

```yaml
shooting_package:
  date: ""
  main_theme: ""
  target_outputs: 12
  columns: []
  guaranteed_topics: []
  optional_topics: []
  hotspot_slots: []
  case_materials: []
  scenes: []
  props: []
  wardrobe: []
  interviewer: ""
  camera: ""
  backup_owner: ""
  delivery_deadline: ""
```

## KB-XIXI-5A4F9431B4E4｜一次拍摄的内容结构建议

```yaml
title_path:
- 31. 专题强化一：从零到一的全流程内容策划系统
- 31.12 步骤10：采访与生产计划
- 一次拍摄的内容结构建议
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2703
- 2713
platforms:
- platform_agnostic
stages:
- interview_shooting
- topic_planning
- account_positioning
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
- 热点
- 拍摄
- 人设
is_reusable_template: false
```

- 40%常青专业内容；
- 20%人设与故事；
- 15%案例证据；
- 10%热点预留；
- 10%产品与异议；
- 5%补拍与测试。

比例为工程化排产参考，需根据项目阶段调整。

## KB-XIXI-FA133695AB86｜39. 七课内容覆盖与证据说明

```yaml
title_path:
- 39. 七课内容覆盖与证据说明
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4093
- 4106
platforms:
- wechat_private
stages:
- interview_shooting
- topic_planning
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
- 项目筛选
- 采访
- 直播
- 拍摄
- 矩阵
- 需求
- 选题
- 私域
- 热点
- 母题
- 投放
- 发布
- 剪辑
- 产品阶梯
- 知识库
is_reusable_template: false
```

本知识库采用“课程原始层＋跨课整合层＋工程化执行层”三层结构：

| 课程 | 已纳入的主要内容 | 在主流程中的位置 |
|---|---|---|
| 第1课 心法认知 | IP行业阶段、编导职业边界、能力与晋升、平台差异、热点起号、爆款日拱一卒 | 认知、平台、热点、持续内容 |
| 第2课 拍摄剪辑 | 人物理解、采访准备、现场捕捉、场景拍摄、素材备份分级、划稿、标题、封面 | 采访、拍摄、素材、剪辑 |
| 第3课 定位策划 | 定位要求、需求分层、IP与用户匹配、替换模型、六步定位、流量母题、选题、爆款借鉴 | 定位、母题、栏目、选题 |
| 第4课 采访实战 | 拍摄沟通、场地氛围、知识点引导、直播间互动案例、追问、信息控制、现场状态 | 采访实操与追问 |
| 第5课 账号运营与直播 | 发布文案、话题定位、起号投流、私域、审核违规、直播前中后、数据阈值案例 | 发布、流量、私域、直播、合规 |
| 第6课 谈单演练 | 收入和合作模式、获客、职业路径、项目筛选、需求沟通、报价和保护条款 | 商务、项目筛选、交付边界 |
| 第7课 编导IP／矩阵／投放 | 编导个人IP、优势与细分、信任、产品阶梯、转化、矩阵条件与内容、投放素材 | 个人IP、商业化、矩阵、放量 |

## KB-XIXI-0B71BF52D160｜二、课程总览

```yaml
title_path:
- 二、课程总览
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4151
- 4162
platforms:
- wechat_private
stages:
- interview_shooting
- editing_packaging
- business_strategy
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
- 直播
- 拍摄
- 项目筛选
- 需求
- 账号定位
- 矩阵
- 标题
- 定位
- 复盘
- 剪辑
- 产品阶梯
- 选题
- 谈单
- 私域
- 热点
is_reusable_template: false
```

| 课程 | 主题 | 核心产出 |
|---|---|---|
| 第1课 | 心法认知篇 | IP行业趋势、IP编导职业边界、五阶段晋升、平台差异、热点起号、持续爆款方法 |
| 第2课 | 拍摄剪辑篇，课件标题为《爆款剪辑篇》 | 采访准备、现场提问、场景化拍摄、素材筛选、划稿、标题与封面 |
| 第3课 | 账号定位策划篇 | 定位模型、用户需求、IP能力、流量母题、账号策划、选题方法 |
| 第4课 | 采访实战教学 | 采访氛围、知识点深挖、现场互动、追问逻辑、拍摄后复盘 |
| 第5课 | 账号运营与直播 | 发布文案、话题、投流、私域、合规、直播结构、直播复盘指标 |
| 第6课 | 谈单演练篇 | 合作模式、找工作与接单、项目筛选、需求沟通、报价与谈判 |
| 第7课 | 编导IP打造、矩阵号与投放素材 | 编导个人IP、职业阶段、产品阶梯、商业闭环、矩阵与广告素材 |

## KB-XIXI-08F3EDA0C64C｜3.2 IP编导

```yaml
title_path:
- 三、核心术语表
- 3.2 IP编导
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4169
- 4172
platforms:
- platform_agnostic
stages:
- interview_shooting
- business_strategy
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
- 商业
- 采访
- 选题
- 转化
- 拍摄
- 定位
- 剪辑
is_reusable_template: false
```

负责账号定位、选题、采访、拍摄、剪辑、运营和部分商业转化协同的人。成熟阶段不仅执行内容，还要对项目结果、账号增长和商业闭环负责。

## KB-XIXI-7EFF1360F098｜4.5 IP编导的能力地图

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.5 IP编导的能力地图
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4338
- 4341
platforms:
- platform_agnostic
stages:
- interview_shooting
- editing_packaging
- account_positioning
content_type: principle
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 拍摄
- 定位
- 剪辑
is_reusable_template: false
```

第一课通过“策划定位”“拍摄”“剪辑”等课件页面，建立IP编导的基础能力地图。结合课程定义，可归纳为六层：

## KB-XIXI-B6AF54C2F99B｜5.1 课程目标

```yaml
title_path:
- 五、第2课：拍摄剪辑篇
- 5.1 课程目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4781
- 4789
platforms:
- platform_agnostic
stages:
- interview_shooting
- publishing_distribution
- editing_packaging
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
- 拍摄
- 发布
- 剪辑
is_reusable_template: false
```

本课解决四类问题：

1. 如何在正式采访前理解IP；
2. 如何通过提问和追问获得可用素材；
3. 如何让画面、人物与场景具有内容张力；
4. 如何把长素材加工为可发布的短视频。

## KB-XIXI-D77CE689E41F｜5.2 采访的基本立场：与IP共同创作

```yaml
title_path:
- 五、第2课：拍摄剪辑篇
- 5.2 采访的基本立场：与IP共同创作
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4790
- 4793
platforms:
- platform_agnostic
stages:
- interview_shooting
- editing_packaging
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
- 拍摄
- 剪辑
is_reusable_template: false
```

课程强调，编导在采访中不能只把IP当作“回答问题的人”。更有效的关系是平等协作：编导从用户和平台视角发现内容，IP提供经验、观点和表达，两方共同完成作品。

## KB-XIXI-F81F2B84BBCD｜5.2.1 三个基本判断

```yaml
title_path:
- 五、第2课：拍摄剪辑篇
- 5.2 采访的基本立场：与IP共同创作
- 5.2.1 三个基本判断
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4794
- 4799
platforms:
- platform_agnostic
stages:
- interview_shooting
- editing_packaging
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
- 拍摄
- 剪辑
is_reusable_template: false
```

- 素材是否符合IP真实身份与表达习惯；
- 内容是否能够回应目标用户的问题；
- 表达是否适合短视频传播，而不是只满足IP自我表达。

## KB-XIXI-B0D85F94BE8D｜5.2.2 了解顺序

```yaml
title_path:
- 五、第2课：拍摄剪辑篇
- 5.2 采访的基本立场：与IP共同创作
- 5.2.2 了解顺序
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4800
- 4809
platforms:
- platform_agnostic
stages:
- interview_shooting
- editing_packaging
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
- 访谈
- 拍摄
- 剪辑
is_reusable_template: false
```

课程给出的顺序是：

1. 先了解IP是怎样的人；
2. 再了解IP经历过哪些事；
3. 最后讨论IP对这些事的观点。

这一顺序有助于建立安全感。前期聊天不一定直接出片，但会决定后续访谈的开放程度和内容深度。

## KB-XIXI-F0D72407F07B｜5.3.1 基础信息

```yaml
title_path:
- 五、第2课：拍摄剪辑篇
- 5.3 采访前的信息采集框架
- 5.3.1 基础信息
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4814
- 4822
platforms:
- platform_agnostic
stages:
- interview_shooting
- editing_packaging
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
- 拍摄
- 剪辑
is_reusable_template: false
```

- 出生地、成长地、星座；
- 家庭关系；
- 性格与自我评价；
- 所学专业；
- 小时候的梦想；
- 个人强项与弱项。

## KB-XIXI-9DF8A7619948｜5.3.2 职业经历

```yaml
title_path:
- 五、第2课：拍摄剪辑篇
- 5.3 采访前的信息采集框架
- 5.3.2 职业经历
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4823
- 4832
platforms:
- platform_agnostic
stages:
- interview_shooting
- editing_packaging
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
- 拍摄
- 剪辑
is_reusable_template: false
```

- 第一份工作如何获得；
- 为什么离职；
- 第二份工作发生了什么；
- 什么时候创业；
- 是否经历快速晋升；
- 做出过哪些重要成绩；
- 职业生涯中做对了什么、做错了什么。

## KB-XIXI-758A569D37AC｜5.3.3 关键事件

```yaml
title_path:
- 五、第2课：拍摄剪辑篇
- 5.3 采访前的信息采集框架
- 5.3.3 关键事件
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4833
- 4841
platforms:
- platform_agnostic
stages:
- interview_shooting
- editing_packaging
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
- 拍摄
- 剪辑
is_reusable_template: false
```

- 合伙人背叛；
- 员工离职；
- 艰难时刻；
- 对其影响最大的贵人；
- 过去经历对今天事业的帮助；
- 某些性格特征如何形成。

## KB-XIXI-3DD1F42161FA｜5.4.1 用预设主话题保底

```yaml
title_path:
- 五、第2课：拍摄剪辑篇
- 5.4 采访现场的五项工作
- 5.4.1 用预设主话题保底
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4865
- 4868
platforms:
- platform_agnostic
stages:
- interview_shooting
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
- 采访
- 选题
- 拍摄
- 剪辑
is_reusable_template: false
```

提前准备能够稳定产出内容的选题，避免现场完全依赖临时发挥。

## KB-XIXI-6918F6ECC3D6｜5.4.2 捕捉现场出现的新话题

```yaml
title_path:
- 五、第2课：拍摄剪辑篇
- 5.4 采访现场的五项工作
- 5.4.2 捕捉现场出现的新话题
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4869
- 4872
platforms:
- platform_agnostic
stages:
- interview_shooting
- editing_packaging
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
- 拍摄
- 剪辑
is_reusable_template: false
```

当IP在某一领域明显更兴奋、故事更具体、表达更有张力时，应立即深挖。课程案例中，原计划没有“富人旅游故事”，但现场发现该话题吸引力强，于是继续追问。

## KB-XIXI-FE9D99EA2C9A｜5.4.3 帮助IP补全表达结构

```yaml
title_path:
- 五、第2课：拍摄剪辑篇
- 5.4 采访现场的五项工作
- 5.4.3 帮助IP补全表达结构
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4873
- 4887
platforms:
- platform_agnostic
stages:
- interview_shooting
- editing_packaging
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
- 拍摄
- 剪辑
is_reusable_template: false
```

IP可能只讲结论，编导要补问原因、过程、例子、结果和建议，使内容形成完整闭环。

推荐追问链：

```text
你为什么这样判断？
→ 当时具体发生了什么？
→ 能举一个真实例子吗？
→ 你做了什么决定？
→ 结果怎样？
→ 普通人可以怎么做？
```

## KB-XIXI-BA34268F908D｜5.4.4 记录岔开但有价值的点

```yaml
title_path:
- 五、第2课：拍摄剪辑篇
- 5.4 采访现场的五项工作
- 5.4.4 记录岔开但有价值的点
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4888
- 4891
platforms:
- platform_agnostic
stages:
- interview_shooting
- editing_packaging
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 采访
- 拍摄
- 剪辑
is_reusable_template: false
```

当当前话题尚未讲完，又出现新的好点子时，不要马上打断主线。先记录，再回到新话题。

## KB-XIXI-1232E615DBE6｜5.4.5 提炼金句

```yaml
title_path:
- 五、第2课：拍摄剪辑篇
- 5.4 采访现场的五项工作
- 5.4.5 提炼金句
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4892
- 4895
platforms:
- platform_agnostic
stages:
- interview_shooting
- editing_packaging
- conversion
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
- 转化
- 拍摄
- 剪辑
is_reusable_template: false
```

将抽象表达转化为易记、具象、带态度的语言。课程举例包括俗语、肯定句和生活化表达，如“放下碗骂娘”“屁股决定脑袋”。使用时必须符合内容与IP气质，不能为了刺激而扭曲事实。

## KB-XIXI-6B33EBB1E24B｜5.5 编导需要具备的七种能力

```yaml
title_path:
- 五、第2课：拍摄剪辑篇
- 5.5 编导需要具备的七种能力
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4896
- 4905
platforms:
- platform_agnostic
stages:
- interview_shooting
- account_positioning
- user_research
content_type: principle
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 转化
- 访谈
- 痛点
- 拍摄
- 定位
- 剪辑
- 人设
is_reusable_template: false
```

1. 现场内容创作能力；
2. 对流量点的敏感捕捉能力；
3. 与IP认知同频，具备足够经验和阅历；
4. 学习能力强，能够快速理解行业痛点；
5. 化繁为简、合并同类项，能从访谈中提炼更强定位；
6. 帮IP建立人设，将结果转化为有说服力的提问和表达；
7. 把自我放到一边，以IP、用户和内容结果为中心。

## KB-XIXI-0FFC3860CB67｜5.6 场景化拍摄

```yaml
title_path:
- 五、第2课：拍摄剪辑篇
- 5.6 场景化拍摄
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4906
- 4909
platforms:
- platform_agnostic
stages:
- interview_shooting
- editing_packaging
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 拍摄
- 剪辑
is_reusable_template: false
```

课程提出“端着拍＝死”，重点是降低刻意表演感，让内容发生在真实场景中。

## KB-XIXI-F0E19C4E804C｜5.6.1 可用方法

```yaml
title_path:
- 五、第2课：拍摄剪辑篇
- 5.6 场景化拍摄
- 5.6.1 可用方法
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4910
- 4918
platforms:
- platform_agnostic
stages:
- interview_shooting
- engagement
- editing_packaging
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 拍摄
- 灯光
- 剪辑
- 互动
is_reusable_template: false
```

- 轻剧情化，把知识融入行动和场景；
- 偷拍感或观察感，前提是获得必要授权；
- 设计冲突，利用观众的“吃瓜”心理；
- 做对比，如“花5000元和花5万元招人的区别”；
- 场景中安排多个人，利用不同反应形成信息层次；
- 通过环境、灯光、距离和互动营造氛围。

## KB-XIXI-66A5E476298F｜5.6.2 场地原则

```yaml
title_path:
- 五、第2课：拍摄剪辑篇
- 5.6 场景化拍摄
- 5.6.2 场地原则
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4919
- 4925
platforms:
- platform_agnostic
stages:
- interview_shooting
- engagement
- editing_packaging
content_type: principle
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 拍摄
- 剪辑
- 互动
is_reusable_template: false
```

- 与视频主题和人物风格一致；
- 能让IP感到安全、安静和放松；
- 有利于多人倾听和互动；
- 光线、收音、背景和拍摄动线可控。

## KB-XIXI-15F5C00BE273｜7.1 课程形态

```yaml
title_path:
- 七、第4课：采访实战教学
- 7.1 课程形态
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5310
- 5313
platforms:
- platform_agnostic
stages:
- interview_shooting
- publishing_distribution
- analytics_review
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
- 拍摄
- 复盘
- 发布
is_reusable_template: false
```

本课为真实采访场景与拍摄后复盘，重点展示编导如何在现场保持思考、引导IP展开知识点，并从对话中提炼可发布素材。

## KB-XIXI-AF4C2DD2B4B1｜7.2.1 提前说明拍摄方式

```yaml
title_path:
- 七、第4课：采访实战教学
- 7.2 采访前准备
- 7.2.1 提前说明拍摄方式
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5316
- 5326
platforms:
- platform_agnostic
stages:
- interview_shooting
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
- 拍摄
is_reusable_template: false
```

如果IP从未接受过此类采访，应提前解释：

- 拍摄形式；
- 预计产出数量；
- 拍摄时间；
- 提问方式；
- 是否需要多设备；
- 内容如何使用。

## KB-XIXI-8872A60C92F5｜7.2.2 选择场地

```yaml
title_path:
- 七、第4课：采访实战教学
- 7.2 采访前准备
- 7.2.2 选择场地
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5327
- 5330
platforms:
- platform_agnostic
stages:
- interview_shooting
- editing_packaging
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
- 灯光
- 机位
- 字幕
is_reusable_template: false
```

实拍字幕明确提到：选择灯光充足、相对安静、不嘈杂的环境。场地应让IP能够持续表达，并兼顾收音和多机位。

## KB-XIXI-A7416D111B86｜7.2.3 建立氛围

```yaml
title_path:
- 七、第4课：采访实战教学
- 7.2 采访前准备
- 7.2.3 建立氛围
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5331
- 5334
platforms:
- platform_agnostic
stages:
- interview_shooting
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
is_reusable_template: false
```

课程提出，采访氛围比问题数量更重要。可以先聊最近发生的事、IP熟悉的话题和轻松内容，再进入核心知识点。

## KB-XIXI-026E8F2105A4｜7.4 实拍案例：直播间无效互动

```yaml
title_path:
- 七、第4课：采访实战教学
- 7.4 实拍案例：直播间无效互动
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5346
- 5349
platforms:
- platform_agnostic
stages:
- interview_shooting
- live_streaming
- engagement
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 采访
- 直播
- 互动
is_reusable_template: false
```

本段内容属于课程中的采访素材案例，不代表当前平台官方表述。

## KB-XIXI-8DA97B3703B1｜7.5 采访中的信息控制

```yaml
title_path:
- 七、第4课：采访实战教学
- 7.5 采访中的信息控制
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5370
- 5381
platforms:
- platform_agnostic
stages:
- interview_shooting
- engagement
- editing_packaging
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
- 互动
- 字幕
is_reusable_template: false
```

字幕中出现“不能先讲”“到最后才讲”“我说过要讲五个知识点”等表达，反映出一种内容组织方法：

- 先建立问题；
- 给出知识地图；
- 分段解释；
- 通过互动确认用户兴趣；
- 在后段揭示关键结论。

此方法可制造观看动力，但不能故意拖延或用无意义互动阻碍用户获取信息。

## KB-XIXI-CAC4C98A730C｜7.6 现场状态管理

```yaml
title_path:
- 七、第4课：采访实战教学
- 7.6 现场状态管理
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5382
- 5393
platforms:
- platform_agnostic
stages:
- interview_shooting
- topic_planning
- title_hook
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 采访
- 选题
- 灯光
- 拍摄
- 开头
- 复盘
- 剪辑
is_reusable_template: false
```

拍摄后复盘提到，编导“全程脑子都在动”，采访对IP和编导都有消耗。现场需要同时处理：

- 当前话题是否完整；
- 哪一句可以做开头；
- 哪个点值得追问；
- 是否出现新选题；
- IP状态是否下降；
- 灯光、收音和设备是否正常；
- 哪些素材交给后续剪辑。

## KB-XIXI-A3156095E326｜十三、Agent标准输出

```yaml
title_path:
- 十三、Agent标准输出
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 6245
- 6265
platforms:
- wechat_private
stages:
- interview_shooting
- editing_packaging
- topic_planning
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 账号定位
- 直播
- 用户画像
- 产品阶梯
- 镜头
- 采访
- 选题
- 脚本
- 私域
- 矩阵
- 母题
- 标题
- 文案
- 拍摄
- 报价
is_reusable_template: false
```

Agent应根据任务选择输出以下模块：

1. IP人物档案；
2. 账号定位方案；
3. 目标用户画像；
4. 流量母题；
5. 30条选题库；
6. 单次采访提纲；
7. 拍摄场景和镜头建议；
8. 素材分级与剪辑划稿；
9. 标题、封面、发布文案；
10. 起号与投流测试计划；
11. 私域承接和产品阶梯；
12. 直播脚本；
13. 直播复盘表；
14. 商务合作方案与报价；
15. 编导个人IP规划；
16. 矩阵与投放素材方案。

## KB-XIXI-E9ADB0836C17｜目标

```yaml
title_path:
- 深度模块：内容策划深拆
- 内容策划深拆-13｜内容日历与产能排程
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 8357
- 8359
platforms:
- platform_agnostic
stages:
- interview_shooting
- risk_compliance
- publishing_distribution
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
- 拍摄
- 审核
- 复盘
- 发布
- 剪辑
is_reusable_template: false
```

把策划、采访、拍摄、剪辑、审核、发布和复盘排成稳定流水线。

## KB-XIXI-5345AAAF4A87｜目标

```yaml
title_path:
- 深度模块：采访与信息采集深拆
- 采访与信息采集深拆-02｜采访开场与信任建立
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 8511
- 8513
platforms:
- platform_agnostic
stages:
- interview_shooting
- title_hook
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
- 开场
is_reusable_template: false
```

降低受访者防御，让其进入具体、真实、可表达的状态。

## KB-XIXI-1DC8EC0532C3｜目标

```yaml
title_path:
- 深度模块：采访与信息采集深拆
- 采访与信息采集深拆-03｜五层追问法
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 8587
- 8589
platforms:
- platform_agnostic
stages:
- interview_shooting
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
is_reusable_template: false
```

从结论追到事实、细节、情绪、选择和价值观。

## KB-XIXI-44606AEF8F4F｜目标

```yaml
title_path:
- 深度模块：采访与信息采集深拆
- 采访与信息采集深拆-04｜案例追问与证据补全
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 8663
- 8665
platforms:
- platform_agnostic
stages:
- interview_shooting
- editing_packaging
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
- 剪辑
is_reusable_template: false
```

把泛泛陈述追成可剪辑、可信、可复述的完整案例。

## KB-XIXI-0427A757903A｜采访与信息采集深拆-05｜情绪节点捕捉

```yaml
title_path:
- 深度模块：采访与信息采集深拆
- 采访与信息采集深拆-05｜情绪节点捕捉
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 8735
- 8738
platforms:
- platform_agnostic
stages:
- interview_shooting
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
- 采访
- E1
- C2
- C1
is_reusable_template: false
```

**知识来源与属性：** 第4课采访实战；[C1+C2+E1]

## KB-XIXI-D6B3FCAB18CA｜目标

```yaml
title_path:
- 深度模块：采访与信息采集深拆
- 采访与信息采集深拆-05｜情绪节点捕捉
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 8739
- 8741
platforms:
- platform_agnostic
stages:
- interview_shooting
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
is_reusable_template: false
```

识别停顿、回避、笑、愤怒、遗憾等信号并顺势深入。

## KB-XIXI-FF5B0A7727C0｜目标

```yaml
title_path:
- 深度模块：采访与信息采集深拆
- 采访与信息采集深拆-06｜敏感问题与边界控制
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 8815
- 8817
platforms:
- platform_agnostic
stages:
- interview_shooting
- risk_compliance
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
- 风险
is_reusable_template: false
```

在不伤害关系和不制造风险的情况下获取必要信息。

## KB-XIXI-EEFD2A54986E｜目标

```yaml
title_path:
- 深度模块：采访与信息采集深拆
- 采访与信息采集深拆-07｜多人采访与角色冲突
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 8891
- 8893
platforms:
- platform_agnostic
stages:
- interview_shooting
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
is_reusable_template: false
```

在多人场景中保持主线，利用不同观点形成内容张力。

## KB-XIXI-EAE7B68BB3D3｜目标

```yaml
title_path:
- 深度模块：采访与信息采集深拆
- 采访与信息采集深拆-08｜采访结束后的补采清单
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 8967
- 8969
platforms:
- platform_agnostic
stages:
- interview_shooting
content_type: checklist
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
is_reusable_template: false
```

在离开现场前补齐缺失事实、金句、动作和环境素材。

## KB-XIXI-EDDF72AC6C4E｜目标

```yaml
title_path:
- 深度模块：拍摄剪辑与素材工程深拆
- 拍摄剪辑与素材工程深拆-01｜拍摄方案与镜头脚本
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 9045
- 9047
platforms:
- platform_agnostic
stages:
- interview_shooting
- editing_packaging
- topic_planning
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 拍摄
- 剪辑
- 镜头
- 采访
- 选题
- 脚本
- 机位
is_reusable_template: false
```

把选题和采访目标转成机位、景别、动作、声音和补充素材。

## KB-XIXI-56716748D2B9｜案例化说明

```yaml
title_path:
- 深度模块：拍摄剪辑与素材工程深拆
- 拍摄剪辑与素材工程深拆-01｜拍摄方案与镜头脚本
- 案例化说明
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 9069
- 9071
platforms:
- platform_agnostic
stages:
- interview_shooting
- conversion
- topic_planning
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 拍摄
- 镜头
- 脚本
- 放量
- 咨询
- 剪辑
- 业务目标
- 销售
- 选题
- 转化
- 评论
- 线索
- 私信
- 栏目
- 成交
- 复盘
is_reusable_template: false
```

假设团队正在为一个专业服务型IP执行“拍摄方案与镜头脚本”。错误做法是直接复制同赛道爆款，并把播放量当作唯一目标。正确做法是先明确该IP的业务目标，例如获得高质量咨询；再收集过去20个客户问题、10条成功案例、近30条内容数据和销售反馈；随后生成两个互斥假设：A方案强调低门槛知识，扩大拉新；B方案强调复杂案例，提高线索质量。团队分别制作5条内容，保持人物、时长和发布节奏接近，只改变选题和证据密度。复盘时同时比较点击、停留、评论意图、私信质量和成交推进，而不是只比较播放量。若B方案播放较低但有效咨询更高，应将其保留为转化栏目，而不是因“没有爆”直接淘汰。

## KB-XIXI-6B96013360C4｜案例化说明

```yaml
title_path:
- 深度模块：拍摄剪辑与素材工程深拆
- 拍摄剪辑与素材工程深拆-02｜单机位口播拍摄
- 案例化说明
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 9145
- 9147
platforms:
- platform_agnostic
stages:
- interview_shooting
- conversion
- topic_planning
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 拍摄
- 机位
- 放量
- 咨询
- 口播
- 剪辑
- 业务目标
- 销售
- 选题
- 转化
- 评论
- 线索
- 私信
- 栏目
- 成交
- 复盘
is_reusable_template: false
```

假设团队正在为一个专业服务型IP执行“单机位口播拍摄”。错误做法是直接复制同赛道爆款，并把播放量当作唯一目标。正确做法是先明确该IP的业务目标，例如获得高质量咨询；再收集过去20个客户问题、10条成功案例、近30条内容数据和销售反馈；随后生成两个互斥假设：A方案强调低门槛知识，扩大拉新；B方案强调复杂案例，提高线索质量。团队分别制作5条内容，保持人物、时长和发布节奏接近，只改变选题和证据密度。复盘时同时比较点击、停留、评论意图、私信质量和成交推进，而不是只比较播放量。若B方案播放较低但有效咨询更高，应将其保留为转化栏目，而不是因“没有爆”直接淘汰。

## KB-XIXI-D125249842AC｜案例化说明

```yaml
title_path:
- 深度模块：拍摄剪辑与素材工程深拆
- 拍摄剪辑与素材工程深拆-03｜双机位采访拍摄
- 案例化说明
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 9221
- 9223
platforms:
- platform_agnostic
stages:
- interview_shooting
- conversion
- topic_planning
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 拍摄
- 采访
- 机位
- 放量
- 咨询
- 剪辑
- 业务目标
- 销售
- 选题
- 转化
- 评论
- 线索
- 私信
- 栏目
- 成交
- 复盘
is_reusable_template: false
```

假设团队正在为一个专业服务型IP执行“双机位采访拍摄”。错误做法是直接复制同赛道爆款，并把播放量当作唯一目标。正确做法是先明确该IP的业务目标，例如获得高质量咨询；再收集过去20个客户问题、10条成功案例、近30条内容数据和销售反馈；随后生成两个互斥假设：A方案强调低门槛知识，扩大拉新；B方案强调复杂案例，提高线索质量。团队分别制作5条内容，保持人物、时长和发布节奏接近，只改变选题和证据密度。复盘时同时比较点击、停留、评论意图、私信质量和成交推进，而不是只比较播放量。若B方案播放较低但有效咨询更高，应将其保留为转化栏目，而不是因“没有爆”直接淘汰。

## KB-XIXI-690573B96FCF｜目标

```yaml
title_path:
- 深度模块：拍摄剪辑与素材工程深拆
- 拍摄剪辑与素材工程深拆-04｜场景化跟拍与行动线
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 9273
- 9275
platforms:
- platform_agnostic
stages:
- interview_shooting
- editing_packaging
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 拍摄
- 剪辑
is_reusable_template: false
```

通过人物行动、环境和细节增强真实感与叙事。

## KB-XIXI-AAF62641BAAD｜目标

```yaml
title_path:
- 深度模块：拍摄剪辑与素材工程深拆
- 拍摄剪辑与素材工程深拆-06｜收音与环境噪声处理
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 9425
- 9427
platforms:
- platform_agnostic
stages:
- interview_shooting
- editing_packaging
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 拍摄
- 剪辑
is_reusable_template: false
```

优先保障语言清晰度，降低不可修复的音频问题。

## KB-XIXI-D4EF74087D0A｜目标

```yaml
title_path:
- 深度模块：拍摄剪辑与素材工程深拆
- 拍摄剪辑与素材工程深拆-07｜素材命名与备份
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 9501
- 9503
platforms:
- platform_agnostic
stages:
- interview_shooting
- editing_packaging
- knowledge_governance
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 拍摄
- 剪辑
- 检索
- 命名
is_reusable_template: false
```

确保多人协作时素材可追踪、可检索、可恢复。

## KB-XIXI-F1B788D7CC81｜目标

```yaml
title_path:
- 深度模块：拍摄剪辑与素材工程深拆
- 拍摄剪辑与素材工程深拆-08｜素材分级与可用性标记
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 9577
- 9579
platforms:
- platform_agnostic
stages:
- interview_shooting
- editing_packaging
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 拍摄
- 剪辑
is_reusable_template: false
```

快速区分主素材、补充素材、情绪素材和废片。

## KB-XIXI-BAA3D03EA1E2｜第1天｜定位与资产盘点

```yaml
title_path:
- 90天垂直账号实施路线图
- 第1天｜定位与资产盘点
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 14147
- 14154
platforms:
- platform_agnostic
stages:
- interview_shooting
- topic_planning
- analytics_review
content_type: risk_control
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 拍摄
- 定位
- 复盘
- 业务目标
- 采访
- 选题
- 访谈
- 竞品
- 禁止
- 热点
- 发布
is_reusable_template: false
```

- **当天目标**：围绕访谈、竞品、用户问题、产品路径、首批选题与拍摄准备完成一个可验收动作，不以“开会、讨论、继续优化”作为交付。
- **必做动作**：检查前一日数据与问题；选择一个最高优先级变量；完成内容、采访、拍摄、发布、承接或复盘中的一个闭环；把证据链接与结论写入项目日志。
- **当天产出**：至少包含一项可交付文件、一条可验证内容或一份数据结论。
- **判断标准**：动作是否直接减少一个关键未知；是否能在下一轮复用；是否与业务目标一致。
- **禁止事项**：临时更换定位；无证据复制热点；因单条数据波动否定整个模型；不记录素材和版本。
- **复盘问题**：今天新增了什么事实？哪个假设被支持或否定？明天只改哪个变量？
