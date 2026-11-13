---
title: 即创混合RAG知识卡｜content
schema_version: 1.0.0
build_date: 2026-07-29
chunk_count: 202
---

# content 知识卡

> 每个二级标题对应一个可独立检索的知识块。JSONL与SQLite中的chunk_id与此处一致。

## KB-AUTO-A52335304E3F｜B类：必须人机协作

```yaml
title_path:
- 1. 来源知识的自动化重构
- 1.2 AI虚拟团队的自动化边界
- B类：必须人机协作
source_id: automation_ops
source_file: 自动化新媒体运营_RAG知识库_25万字_完整版(3).md
source_lines:
- 92
- 97
platforms:
- platform_agnostic
stages:
- script_copy
- user_research
- topic_planning
content_type: metric
evidence_labels:
- E1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 自动化
- 脚本
- 用户分层
- 需求
- 销售
- 选题
- 评论
- 线索
- 竞品
- 直播
- 热点
- 标题
- 文案
- 封面
- 复盘
- 回复
is_reusable_template: false
```

- 选题排序、脚本、标题、封面、热点追踪、评论回复、销售文案。
- 用户分层、线索评分、客户需求摘要、直播脚本和素材变体。
- 竞品研究、内容复盘和预算调整建议。

## KB-DIST-318B1893C49A｜六、图文差异对比

```yaml
title_path:
- 新媒体运营关键点
- 小红书：第五代"星云 5.0"
- 六、图文差异对比
source_id: distribution_rules_unverified
source_file: 推流规则(1).md
source_lines:
- 45
- 47
platforms:
- xhs
stages:
- script_copy
- publishing_distribution
- engagement
content_type: case
evidence_labels:
- M1
status: verification_required
time_sensitive: false
requires_verification: true
risk_level: low
keywords:
- 小红书
- 搜索流量
- 图文
- 互动
is_reusable_template: false
```

- 运营建议：对于知识分享、求职攻略、简历优化等需要承载大量信息的内容，优先采用图文形式，充分利用小红书搜索流量优势；对于面试演练、产品演示、案例拆解等强调真实感和互动性的内容，可优先采用短视频形式，提高推荐流量获取能力。

## KB-FULL-4736EA7F56A9｜7. 短视频脚本系统：从钩子到证据和行动

```yaml
title_path:
- 7. 短视频脚本系统：从钩子到证据和行动
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 300
- 312
platforms:
- platform_agnostic
stages:
- script_copy
- title_hook
- risk_compliance
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 脚本
- 钩子
- 风险
- 评论
- 直播
- 开场
- 咨询
is_reusable_template: false
```

原“短视频脚本运营计划表”把脚本拆成开场、主体、技巧和结尾。新版将其升级为八段式脚本：

1. **场景钩子**：指出具体人、具体情境、具体后果。
2. **问题重述**：证明你理解用户，而不是制造焦虑。
3. **反常识或结论预告**：给出继续观看的理由。
4. **机制解释**：解释为什么发生，建立专业性。
5. **步骤或方案**：提供能执行的动作。
6. **证据**：真实案例、过程、数据、演示、对比或来源。
7. **边界**：说明适用条件、不适用情况和风险。
8. **下一步动作**：评论问题、收藏清单、查看案例、进入直播、咨询或试用。

## KB-FULL-9B85A878DBFD｜DIAG-012｜内容生产总延期

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-012｜内容生产总延期
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2351
- 2357
platforms:
- platform_agnostic
stages:
- script_copy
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
- DIAG-012
- 脚本
- 禁止
- 看板
- 定位
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：定位和脚本反复、审批人不清、素材缺失、临时插单；冻结版本，设RACI和看板WIP限制。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-E1FE9B0C78A1｜脚本卡

```yaml
title_path:
- 22. 核心表单、字段与数据字典
- 脚本卡
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2580
- 2585
platforms:
- platform_agnostic
stages:
- script_copy
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 脚本
is_reusable_template: false
```

字段：`script_id`, `topic_id`, `version`, `hook`, `problem`, `thesis`, `mechanism`, `steps`, `evidence`, `boundary`, `cta`, `shotlist`, `onscreen_text`, `duration`, `reviewer`。

填写规则：每个字段有定义和数据类型；不得用“其他”“差不多”“看情况”替代关键信息；涉及用户、事实、价格、授权和平台ID时保留原始证据；状态和负责人不能为空；过期字段设置复核日期。

## KB-FULL-0B27690AE9EF｜25. 上传文件全量目录与建议检索标签（18/20）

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
stages:
- script_copy
- user_research
- private_domain_crm
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 文案
- 抖音
- 竞品
- 需求
- 社群
- 检索
- 复盘
is_reusable_template: false
```

- `运营管理表格大全/运营管理表格合集/裂变sop计划更新/活动排期表/分销活动排期表—仅供参考.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、裂变/增长、活动/营销、管理/绩效
- `运营管理表格大全/运营管理表格合集/裂变sop计划更新/活动排期表/群裂变排期表—仅供参考.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、社群、裂变/增长、活动/营销、管理/绩效
- `运营管理表格大全/运营管理表格合集/裂变sop计划更新/海报文案1.0版/分类海报要点参考.pdf`｜类型：`.pdf`｜主题：短视频/抖音、裂变/增长、活动/营销、管理/绩效、内容/文案/视觉
- `运营管理表格大全/运营管理表格合集/裂变sop计划更新/海报文案1.0版/李叫兽-文案挖掘方法.pdf`｜类型：`.pdf`｜主题：短视频/抖音、裂变/增长、活动/营销、管理/绩效、内容/文案/视觉
- `运营管理表格大全/运营管理表格合集/裂变sop计划更新/海报文案1.0版/海报文案提炼参考.pdf`｜类型：`.pdf`｜主题：短视频/抖音、裂变/增长、活动/营销、管理/绩效、内容/文案/视觉
- `运营管理表格大全/运营管理表格合集/裂变sop计划更新/海报文案1.0版/详情页AIDA模型_参考.pdf`｜类型：`.pdf`｜主题：短视频/抖音、裂变/增长、活动/营销、管理/绩效、内容/文案/视觉
- `运营管理表格大全/运营管理表格合集/裂变sop计划更新/玩法设计的X个魔鬼细节.pdf`｜类型：`.pdf`｜主题：短视频/抖音、裂变/增长、活动/营销、管理/绩效、内容/文案/视觉
- `运营管理表格大全/运营管理表格合集/裂变sop计划更新/用户洞察2.0版/内部用户调研Sop2.0版-2019.12.pdf`｜类型：`.pdf`｜主题：短视频/抖音、裂变/增长、活动/营销、管理/绩效、用户/竞品/产品研究
- `运营管理表格大全/运营管理表格合集/裂变sop计划更新/用户洞察2.0版/内部竞品调研分析2.0版-2019.12.pdf`｜类型：`.pdf`｜主题：短视频/抖音、裂变/增长、活动/营销、数据/复盘、管理/绩效、用户/竞品/产品研究
- `运营管理表格大全/运营管理表格合集/裂变sop计划更新/用户洞察2.0版/案例：理财用户调研+竞品调研+排期表.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、裂变/增长、活动/营销、管理/绩效、用户/竞品/产品研究
- `运营管理表格大全/运营管理表格合集/裂变sop计划更新/用户洞察2.0版/案例：设计师需求挖掘.pdf`｜类型：`.pdf`｜主题：短视频/抖音、裂变/增长、活动/营销、管理/绩效、内容/文案/视觉、用户/竞品/产品研究
- `运营管理表格大全/运营管理表格合集/裂变sop计划更新/用户洞察2.0版/用户体验地图参考1.0版.xlsx`｜类型：`.xlsx`｜主题：短视频/抖音、裂变/增长、活动/营销、管理/绩效、用户/竞品/产品研究

## KB-FULL-B8952329F97F｜29.2 资料读取完整性

```yaml
title_path:
- 29. 增补材料资产地图与使用边界
- 29.2 资料读取完整性
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20350
- 20357
platforms:
- douyin
- wechat_mp
stages:
- script_copy
- publishing_distribution
- paid_growth
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 微信公众号
- 公众号
- 直播
- 抖音
- 投流
- 定位
- 图文
- 发布
is_reusable_template: false
```

- 195份`.xlsx`均已读取工作表和非空单元格，共识别872个工作表。
- 20份`.xls`中19份可读取；《抖音短视频平台运营策略表.xls》处于加密状态，仅保留文件级索引，不将其未读取内容写成事实。
- 19份PDF均完成页数和文本检查；其中部分为图片型PDF，通过页面渲染识别其主要结构。
- 《直播短视频项目推进计划（图）》为一页大型甘特图，能够识别准备阶段、内容定位、播前准备、发布开播和投流测试的时间关系。
- PPTX为微信公众号月度运营总结案例，包含用户增长、图文表现、阅读来源和改进建议。

## KB-FULL-1A8B1CB5BB58｜30.4 物料控制

```yaml
title_path:
- 30. 运营项目PMO：把活动表格升级为可控制的项目系统
- 30.4 物料控制
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20460
- 20475
platforms:
- platform_agnostic
stages:
- script_copy
- risk_compliance
- publishing_distribution
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 文案
- 审核
- 发布
- 拍摄
- 剪辑
is_reusable_template: false
```

物料表不能只有“海报/视频/文案”。必须记录：

- 物料类型和用途
- 对应阶段与用户任务
- 尺寸、格式、时长、比例和平台版本
- 文案、设计、拍摄、剪辑、审核负责人
- 来源素材与授权
- 产品、价格、库存和承诺版本
- 初稿、审核稿、发布稿版本号
- 截止、审批、发布和下架时间
- 复用范围
- 数据表现
- 是否进入长期资产库

## KB-FULL-04191B47171A｜33.5 千川素材复盘

```yaml
title_path:
- 33. 抖音短视频、直播与千川经营系统
- 33.5 千川素材复盘
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20945
- 20966
platforms:
- douyin
stages:
- script_copy
- paid_growth
- live_streaming
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- roi
- 直播
- 复盘
- ROI
- 脚本
- 痛点
- 抖音
- 成交
- 开头
- 口播
- 切片
is_reusable_template: false
```

素材复盘按四块进行：

1. **综述**：消耗、成交、ROI、订单、出价和整体变化。
2. **素材**：脚本类型、人物、场景、开头、商品、时长和播放进度。
3. **定向**：人群、场景、计划和流量类型。
4. **创意分类**：测评、痛点、演示、剧情、口播、对比、直播切片等。

每个素材记录：

`creative_id, source_asset, script_angle, hook, person, scene, product, duration, first3s, play25, play50, play75, completion, ctr, cvr, cpa, roi, refund, status, conclusion`

不要只留下“好/差”。结论必须说明：

- 哪个变量可能有效
- 证据是什么
- 还存在哪些混杂变量
- 下一次只测试什么
- 何时停止
- 是否适合自然内容或其他平台

## KB-FULL-E7D20FFB9286｜39. 团队、绩效与双轨管理

```yaml
title_path:
- 39. 团队、绩效与双轨管理
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21567
- 21570
platforms:
- platform_agnostic
stages:
- script_copy
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- KOC
- ARPU
- 文案
is_reusable_template: false
```

补充资料中的绩效表采用过程、结果和素质三层结构，并对响应时长、标签完成、投诉、ARPU、复购、KOC、文案和业绩设权重。新的绩效体系保留结构，取消不可控的一刀切阈值。

## KB-FULL-5EE90FB0439F｜内容/文案

```yaml
title_path:
- 39. 团队、绩效与双轨管理
- 39.2 岗位差异
- 内容/文案
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21608
- 21616
platforms:
- platform_agnostic
stages:
- script_copy
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 文案
is_reusable_template: false
```

- 内容质量
- 事实准确
- 用户任务
- 平台适配
- 业务贡献
- 素材复用

## KB-FULL-CDAC37CB8B8F｜SRC｜小红书内容运营报表.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.2 小红书（22份）
- SRC｜小红书内容运营报表.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23389
- 23413
platforms:
- xhs
stages:
- script_copy
- conversion
- risk_compliance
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
- 转化
- SRC
- SHEET
- 风险
- 脚本
- 检索
- 文案
is_reusable_template: false
```

- **分类**：小红书、内容/文案/脚本
- **结构**：工作表：Sheet1
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 小红书内容运营报表
- 责任人： | 岗位： | 2 0 2 4 年 X 月
- 一 、 官 方 账 号 ：
- 月笔记总数： 推广金额： | 客资总数： | 客资成本： | 邀约数： | 转化数： | 转化金额：
- 素人号总数 总笔记数量 | 总留资数量
- 1号素人号账号名称： | 笔记数量 | 留资数量
- 2号素人号账号名称： | 笔记数量 | 留资数量
- 3号素人号账号名称： | 笔记数量 | 留资数量
- 4号素人号账号名称： | 笔记数量 | 留资数量
- 5号素人号账号名称： | 笔记数量 | 留资数量
- 本月达人安排总数 | 总费用成本金额 | 总留资数量
- 达人账号名称： | 达人费用 | 留资数量
- 1、官号笔记数量： | 留资数量
- 2、素人号笔记数量 | 留资数量
- 3、达人安排数量 | 预算费用
- 1、

## KB-FULL-8314B0F13894｜SRC｜爆款短视频拆解流程表.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜爆款短视频拆解流程表.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 24056
- 24081
platforms:
- douyin
stages:
- script_copy
- publishing_distribution
- topic_planning
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 文案
- 发布
- 选题
- 评论
- 拍摄
- 抖音
- SRC
- SHEET
- 风险
- 钩子
- 脚本
- 检索
- 标题
- 开头
is_reusable_template: false
```

- **分类**：抖音短视频、内容/文案/脚本
- **结构**：工作表：Sheet1
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 爆款短视频拆解流程表
- 序号 | 拆解维度 | 拆解维度明细 | 分析 | 修改优化
- 1 | 视频链接
- 2 | 视频各项数据 | 1、点赞： 2、评论： 3、转发 4、 收藏：
- 3 | 选题 | 什么选题
- 4 | 使用的什么选题方法
- 5 | 文案 | 标题符合什么人性
- 6 | 前5秒开头文案 为什么能让用户看下去
- 7 | 文案使用的结构
- 8 | 文案的结尾
- 9 | 钩子文案有哪些
- 10 | 评论区高点赞前三文案是什么
- 11 | 文案的特色
- 12 | 拍摄 | 拍摄的场景
- 16 | 发布 | 发布的时间
- 17 | 发布的描述
- 18 | 发布添加的话题

## KB-FULL-43D1285035F6｜SRC｜短视频分镜拉片拆解表.xlsx（2/3）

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
- script_copy
- live_streaming
- interview_shooting
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 文案
- 直播
- SRC
- SHEET
- 镜头
- 脚本
- 拍摄
- 抖音
is_reusable_template: false
```

**关键字段/流程摘录：**
- [SHEET]8月27休闲零食-枣仁派
- 账号名称 | 枣仁派
- 画面时长 | 5S | 4S | 5S | 3S | 3S | 3S | 2S | 3S | 2S | 4S | 3S
- 镜号 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20
- 画面内容（服化道场景） | 产品试吃和展示 近景拍摄-咬-爵-在吃一口 三个动作 神态：享受美食 | 细节特写 （转-不同角度展示 | 产品展示-掰开内部细节特写（掰开动作） | 材料展示，好料才能出好枣仁派，才有好的味道 增加可信度和说服力 | 生产车间干净卫生 | 捡动作（手工去皮） | 碾压（软化） | 刀切（突出软） 整齐展示（画面色诱） | 掰开细节展示（外红枣和内核桃） 增加说服力 | 试吃+拟声词-锚定女性人群 | 产品展示，10块一起展示，佐证文案，塑造价值 | 老人试吃 | 掰开证明不含科技与狠活 | 老人试吃（男） | 3包画面 | 2包画面 | 叠放画面展示 刺激味蕾 | 切斜排列展示 移镜头 整体展示继续刺激味蕾，已发食欲 | 限时
- 文案 | 老话说红枣当早饭，给个神仙也不换 | 很多人一辈子都没吃过正宗的新疆枣仁派 | 真的很可惜。
如果有条件，我建议您尝尝我们家的枣仁派。
| 我们选用新疆的和田大枣和阿克苏 185 的纸皮核桃 | 经过低温蒸熟，三蒸三晒 | 去除了红枣坚硬的外皮的同时，软化了核桃本身的硬度 | 红枣的香甜包裹着营养超高的核桃 | 一口下去双倍营养 | 用 10 斤的大枣核桃才能做出一斤的枣仁派 | 味道正宗， | 而且不含任何添加剂，不含糖，不添加香精色素，很适合中老年人。
| 现在我们做活动， | 直播间下单，买 3 包送两包 | 还全国包邮， | 喜欢的朋友快点击头像进入直播间下单， | 错过就再也找不到了。
- 脚本逻辑 | 引发好奇，为什么红枣当早饭，神仙也不换？
| 好吃没出过，你可以尝尝 | 用料十足，看着好吃 | 用料好 | 工艺讲究 | 安全可靠 | 安全可靠 | 颜色视觉冲击 | 继续刺激味蕾 | 引发食欲 | 用料实在，用数量多，进行视觉冲击 | 口味好，适合老人 | 画面与佐证文案，健康与适合老人吃 | 扩大目标人群 | 活动力度 | 发起号召，下指令 | 利用用户怕错过心里
- 用户角度 | 看着挺好吃 | 有诱惑力，诱发味蕾 | 进一步诱发味蕾 | 阿克苏核桃新疆枣好吃，用料真 阿克苏核桃 | 安全卫生 | 安全卫生 | 安全卫生 | 好看，吃着也不错 | 想吃，流口水 | 我也可以吃 | 加强暗示好吃 | 给父母带点尝尝 | 放心吃 | 我爸爸也可以吃 | 好吃，还不贵，可以试试 | 打消顾虑 | 去看看，有这么好吗 | 很想吃，不买感觉对不起自己

## KB-FULL-EBEF2C45A4F6｜SRC｜短视频分镜拉片拆解表.xlsx（1/3）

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
- script_copy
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
- 镜头
- 脚本
- 检索
- 文案
is_reusable_template: false
```

- **分类**：抖音短视频、内容/文案/脚本
- **结构**：工作表：8月27休闲零食-枣仁派；8.27休闲零食冻干山渣；分镜头拆解
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-FB26E9DEC2A3｜SRC｜短视频脚本运营计划表.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜短视频脚本运营计划表.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 24222
- 24247
platforms:
- douyin
stages:
- script_copy
- publishing_distribution
- risk_compliance
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 脚本
- 发布
- 文案
- 抖音
- 评论
- 发布时间
- 剪辑
- SRC
- SHEET
- A1
- 风险
- 选题
- 痛点
- 检索
- 开场
- 合规
is_reusable_template: false
```

- **分类**：抖音短视频、内容/文案/脚本
- **结构**：工作表：视频运营计划；文案脚本；剪辑；发布；评论区维护；数据跟踪
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]视频运营计划
- 视频运营计划
- 序号 | 流程 | 内容
- 1 | 主题IP | #聊聊抖音怎么玩01
- 2 | 题目 | 视频上热门必备的4个条件和方法
- 3 | 脚本 | 文案脚本!A1
- 7 | 发布 | 发布!A1
- 8 | AB测款 | 四核数据
- 10 | 数据跟踪 | 数据跟踪!A1
- [SHEET]文案脚本
- 吸睛开场 （场景化提出痛点和原因） | 选题 | 字数参考：5-20字
- 主体内容 （可落地的解决方案） | 内容1 | 内容2 | 内容3 | 内容4 | 内容5
- [SHEET]剪辑
- [SHEET]发布
- 发布前:内容 | 是否符合规范
- 发布时间 | 晚上9-12点或晚上11点-凌晨1点
- [SHEET]评论区维护
- [SHEET]数据跟踪

## KB-FULL-0BBA8FEABE72｜SRC｜SOP-万圣夜 - 零售行业裂变引流+到店转化SOP - 万圣狂欢夜，可爱鬼带你去寻宝.xlsx（2/2）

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
- wechat_private
stages:
- script_copy
- private_domain_crm
- paid_growth
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 转化
- 用户画像
- 文案
- 投放
- 回复
- 流量池
- SRC
- SOP-
- SHEET
- 私域
- 企微
is_reusable_template: false
```

**关键字段/流程摘录：**
- [SHEET]活动策划及链路概述
- 活动策略概述
- 活动主题 | 万圣狂欢夜，可爱鬼带你去寻宝
- 活动目的 | 1.私域流量池增长 2.增加到店客流量 3.促进店内消费转化
- 活动时间 | 10月27~10月31日
- [SHEET]活动节奏
- 活动阶段 | 时间 | 渠道 | 具体工作内容 | 负责人
- 活动准备 | 10.20 | 1.渠道排期
- [SHEET]活动准备&功能配置
- 预热海报 预热banner 新媒体物料 | 预热期使用 | 海报文案： 万圣狂欢夜 可爱鬼带你去寻宝 活动预告： 1.圣诞大寻宝 2.万圣小恶魔饰品免费赠 3.店内手气抽奖 活动时间：10月31日 活动地点：xxxxxxxxxxxxx （二维码） | 从主KV延展设计
- 宣传海报 | 渠道宣传期使用 | 海报文案： 万圣狂欢夜 可爱鬼带你去寻宝 活动规则： 1.到店即可领取万圣寻宝任务卡，前往任务卡上的地点获得暗语发送给“可爱鬼”即可获得全场折扣凭证 2.当天到店还可以获得一次抽奖机会，有机会拿到【万圣特别礼物】， 3.现在可以先添加“可爱鬼”，免费获取一套万圣小恶魔饰品，来逛街你就是最靓的仔~ 活动时间：10月31日 活动地点：xxxxxxxxxxxxx （二维码） | 从主KV延展设计
- 9.28 | 标签管理 | 标记客户行为，丰富用户画像，便于后续精细化运营 | 【万圣新客】：自动，用于预热海报、宣传海报和线下场景的员工活码，标记被国潮活动吸引来的新客。
【万圣裂变】：自动，用于裂变海报的员工活码，标记通过裂变活动新加进来的好友。
【万圣店内新客】：自动，用于标记店内扫码抽奖的客户。
【其他属性标签】：手动，根据企业标签系统标记客户属性。
| PC端
- 员工活码 | 线上/线下宣传物料 | 2.基本配置细节 ①活码名称：2021万圣 ②活码样式：使用于海报中，选择无样式 ③使用员工：选择活动线上承接人 ④自动标签：对应渠道标签+2021万圣新客 ⑤自动通过好友：自动通过 ⑥欢迎语参考： #客户昵称# hallo~我是大家的好朋友“可爱鬼”，万圣节就要到了，可爱鬼在xx店内准备了好多宝物，万圣夜一起来探索吧~ 还有一件最重要的事情要告诉你哦，万圣夜怎能缺少节日气氛？
现在可以先免费领取一套闪闪的万圣小饰品哦~ 赶快扫码领取吧~ 👇👇👇👇👇👇👇👇 | 工作台-企微管家-营销台-活码-员工活码-多人活码 | 移动端/PC端
- 客服欢迎语（通过部门欢迎语设置） | 恭喜您已完成本次【万圣闪闪小饰品】任务，请携带兑奖码，前往xx门店领取奖励呢～ 兑奖码获取路径：完成任务后，重新打开活动链接， 在页面中点击【去兑奖】，复制兑奖码发给门店客服人员哦 活动现场还有店内寻宝，手气抽奖等活动哦~ 关于活动，您有任何问题都可以找我，我这边看到后会第一时间回复您哒！
（是人工回复哦，请您耐心等一会儿呦～） | 引导客户前往线下兑奖。
- [SHEET]活动预热&渠道宣传
- 工作项目 | 时 间 | 投放渠道 | 分享话术（以游乐场为例） | 重要建议和注意事项 | 执行人

- 工作项目 | 时 间 | 投放渠道 | 分享话术/工作内容 | 重要建议和注意事项 | 执行人
- [SHEET]场地活动&线上承接

## KB-FULL-9B8D9AD68374｜SRC｜SOP-吃货节-零食电商行业+任务裂变-超级吃货卡，5折吃全场！.xlsx（2/3）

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
- wechat_mp
- wechat_private
stages:
- script_copy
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
- 朋友圈
- 企业微信
- 文案
- 发布
- 公众号
- SRC
- SOP-
- SHEET
- 热点
is_reusable_template: false
```

**关键字段/流程摘录：**
- [SHEET]任务裂变sop
- 吃货节任务裂变输出策略SOP参考——以零食类电商行业为例
- 工作阶段 | 执行时间周期 | 渠道 | 具体（重点）工作内容 | 形 式 | 话 术（仅作参考） | 具体时间 | 注意要点
- 准备阶段 | 活动正式开始前2-3天 | 主题确定 | —— | 超级吃货卡，5折吃全场！
| 2021-07-15 00:00:00 | 1.主题确定可以结合当下的热点、产品卖点扩展
- 裂变海报设计 | —— | 海报文案： 超级吃货卡，5折吃全场！
只需在规定时间内成功邀请X位好友即可领取。
赶快叫上家人、朋友行动起来！
活动时间：即日起至7月20日 | 2021-07-15 00:00:00 | 1.尺寸大小符合后台要求 2.利益要点文案主要针对新客户 3.海报设计重点突出，尤其是利益要点 4.其他配图要清晰
- 任务裂变后台设置 | —— | 1、任务裂变邀请文案（用于群发客户）： 粉丝专属福利派发现在开启！
超级吃货卡，5折吃全场！
只需在规定时间内成功邀请X位好友即可领取。
活动有效期：7月17日-7月20日 快快击链接，生成你的专属海报吧！
叫上家人、朋友一起行动起来！
2、海报转发文案（客户分享裂变海报时可以直接粘贴文案发送给好友）： 推荐给你一个活动，超级吃货卡，5折吃全场！
只需在规定时间内成功邀请X位好友即可领取。
你也快来参加吧 | 2021-07-16 00:00:00
- 兑奖规则 | 1、每个新好友添加客服微信后即可助力成功；
2、企业微信老客户不可助力；
3、每个账号只能助力一次，添加好友后删除，则助力失败；
4、主办方可根据活动的实际举办情况对活动进行变动和调整，本次活动解释权归主办方所有。
- 引流预热阶段 | 2021-07-17 00:00:00 | 公众号 | 引流添加企业微信 | 文章 | 文章内容重点： 1、超级吃货卡，5折吃全场！
吃货卡有效期至7月31日 规则比长肉还easy！
只需在规定时间内成功邀请X位好友即可领取。
2、活动时间：即日起至7月20日 3、引导加客服企业微信 | 早上10点发布
- 电商平台/小程序 | 点击首页海报跳转至文章或海报 | 海报 | 超级吃货卡，5折吃全场！
规则比长肉还easy！
只需在规定时间内成功邀请X位好友即可领取。
吃货卡有效期至7月31日 限量XX张 活动时间：即日起至7月20日 想要参与的亲们，即刻扫码添加福利官获得获得参与资格哦~
- 2021-07-17 00:00:00 | 客户朋友圈+历史朋友圈 | 预热 | 文字+带群活码的海报 | 叮~吃货们的快乐星球要来啦！
超级吃货卡，5折吃全场！
吃货卡有效期至7月31日 悄悄告诉你，规则比长肉还easy！
动动手指，分分钟完成 活动今天X点开启！
倒计时X小时！
| 早上8：30 | 客户朋友圈发布的内容在第二天会同步到历史朋友圈，因此内容建议不要重复
- 个微朋友圈 | 引流+预热 | 文字+带群活码的海报 | 叮~吃货们的快乐星球要来啦！
超级吃货卡，5折吃全场！
吃货卡有效期XX 活动即将开启！
悄悄告诉你，规则比长肉还easy！

## KB-FULL-D4252814713E｜SRC｜SOP-游乐场活动策划SOP-限时抽锦鲤，免费嗨玩10大项目一整年！.xlsx（2/3）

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
- wechat_mp
- wechat_private
stages:
- script_copy
- private_domain_crm
- topic_planning
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 朋友圈
- 文案
- 公众号
- SRC
- SOP-
- SHEET
- APP
- 热点
is_reusable_template: false
```

**关键字段/流程摘录：**
- [SHEET]新客引流sop
- 活动输出策略SOP参考——以游乐场为例
- 工作阶段 | 执行时间周期 | 渠道 | 具体（重点）工作内容 | 形 式 | 话 术（仅作参考） | 具体时间 | 注意要点
- 准备阶段 | 活动正式开始前2-3天 | 主题确定 | —— | 限时抽锦鲤，免费嗨玩10大项目一整年！
| 2021-07-09 00:00:00 | 1.主题确定可以结合当下的热点、产品卖点扩展
- 活动海报设计 | 文案+员工活码 | 海报文案： 限时抽锦鲤，免费嗨玩10大项目一整年！
锦鲤游园卡：家庭版（5人）、伴侣版（2人） 单项目免费体验券XX张 参与方式：扫码加福利官进群获取抽奖链接 活动时间：7月11日-7月16日 | 2021-07-09 00:00:00 | 1.尺寸大小符合后台要求 2.利益要点文案主要针对新客户 3.海报设计重点突出，尤其是利益要点 4.其他配图要清晰
- 新客自动拉群时间确定 | —— | 活动时间：7月11日-7月16日 | —— | ——
- 引流阶段 | 2021-07-10 00:00:00 | 公众号 | 引流 | 文章：文字+员工活码 | 文章主要内容： 1、限时抽锦鲤，免费嗨玩10大项目一整年！
送完为止！
（1）锦鲤游园卡分家庭版（5人）1张， （2）锦鲤游园卡伴侣版（2人），3张；
（3）单项目免费体验券XX张 2、参与方式：扫码加福利官，进群获取抽奖链接 3、活动时间：7月11日-7月16日 4、活动规则： （1）每人每天可抽1次；
（2）邀请X名好友助力，可再额外获得1次机会；
（3）每个账号仅可抽取一项奖励 （4）数量有限，送完即止 | 早上
- 客户朋友圈 | 预热 | 文字+带群活码的海报 | 叮~专属宠粉时刻！
限时抽锦鲤，免费嗨玩10大项目一整年！
XXX项目、XXX项目等免费玩一整年！
活动即将开启！
想要参与的亲们，扫码加福利官，进群获取抽奖链接 | 早上10：00 | ——
- 个微朋友圈 | 引流 | 文字+带群活码的海报 | 叮~专属宠粉时刻！
限时抽锦鲤，免费嗨玩10大项目一整年！
XXX项目、XXX项目等免费玩一整年！
活动即将开启！
想要参与的亲们，扫码加福利官，进群获取抽奖链接 | 早8：30/活动正式开始前2小时/1小时/半小时/10分钟/5分钟
- 7月11日-7月16日 | APP/小程序 | 弹窗引导参与活动 | 文字 | 限时抽锦鲤 免费嗨玩10大项目一整年！
点击参与 | 设计、排版工作7月11日前完成；
持续到活动结束撤销
- 点击弹窗或banner跳转至一张海报 | 海报 | 限时抽锦鲤，免费嗨玩10大项目一整年！
锦鲤游园卡：家庭版（5人）、伴侣版（2人） 单项目免费体验券XX张 即可扫码加福利官微信，进群获取抽奖链接 活动时间：7月11日-7月16日
- 线下售票处 | 展架 | 海报：文字+员工活码 | 限时抽锦鲤，免费嗨玩10大项目一整年！
活动奖品： （1）锦鲤游园卡分家庭版（5人）1张， （2）锦鲤游园卡伴侣版（2人），3张；

## KB-FULL-454C3A6F6472｜SRC｜SOP-甜品蛋糕行业任务裂变SOP.xlsx（3/3）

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
- wechat_private
stages:
- script_copy
- private_domain_crm
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 朋友圈
- 文案
- SRC
- SOP-
is_reusable_template: false
```

- 裂变活动宣导至员工（如需） | 员工培训，信息同步 | —— | —— | 话术：（最好店内能提供试吃） 美女您好，咱们店里上了一款新品 我给您拿了一点，您品尝一下好吃吗? 这款甜品我们明天有活动，可以0元购 您在我们的会员群里吗？
明天可以关注我们得群 群里会公布购买方式哦！
| 提醒客户做
- 活动预热 | 7.14日 | 后台配置、素材传达至员工 | 宣传素材转发\群SOP\朋友圈SOP 后台设置 | 活动介绍 | 文案+海报 | —— | ——
- 线门店下 | 物料支持，氛围打造，员工口头宣导 | 到店客户口头宣导，尽量鼓励到店客户都参与进来 | 物料 | 话术：（最好店内能提供试吃） 美女您好，咱们店里上了一款新品 我给您拿了一点，您品尝一下好吃吗? 这款甜品我们明天有活动，可以0元购 您在我们的会员群里吗？
明天可以关注我们得群 群里会公布购买方式哦！
| ——
- 活动中 | 7.15-7.22日 | 后台配置、素材传达至员工 | 宣传素材转发\群SOP\朋友圈SOP 后台设置 | 文案+产品图片+视频 | —— | —— | ——

## KB-FULL-273FE3CA9809｜SRC｜SOP-餐饮行业裂变SOP（以欧洲杯为主题）.xlsx（2/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜SOP-餐饮行业裂变SOP（以欧洲杯为主题）.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 27631
- 27656
platforms:
- wechat_mp
- wechat_channels
- wechat_private
stages:
- script_copy
- private_domain_crm
- engagement
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 朋友圈
- 文案
- 回复
- 视频号
- 公众号
- 社群
- 关键词
- SRC
- SOP-
- SHEET
- 广告
is_reusable_template: false
```

**关键字段/流程摘录：**
- [SHEET]工作表1
- 活动阶段 | 时间 | 具体工作 | 文案/话术参考 | 人员分工 | 配合功能 | 备 注
- 准备阶段 | 6.28-6.30 | 1.物料准备 | 海报文案： 一起嗨啤欧洲杯 扫码进群，免费请你喝啤酒！
（限1瓶） [店长渠道码/福利官渠道码] 进群消费满500，还能送扎啤！
送烤肉/龙虾！
（限1斤） 台卡： 扫码进群，有福利哦~ [店长渠道码] 桌贴文案： 嗨啤欧洲杯，进群畅饮！
[店长渠道码] | 平面设计 | 新客自动拉群
- 2.社群搭建 | 1.群公告： 这里是XX店粉丝福利群，群内会有各种不定期福利哦~千万别走开！
但在此，我们要一起遵循一些小规矩：拒广告、拒游戏、拒投票等一系列无关内容哦~ 2.群欢迎语： #客户昵称#又一个充满激情的吃货加入啦！
欧洲杯，一起嗨啤呀！
回复暗号——“一起欧洲杯 @ 小助理”，即可免费喝啤酒啦~（限1瓶） 3.自动回复设置 关键词：一起欧洲杯 回复：恭喜你获得免费喝啤酒的名额！
（限1瓶）悄悄告诉你，今天到店消费满500，老板还会额外送一扎啤和一斤烤串/龙虾哦~ 4.社群人员配置： 福利官—发送各种福利活动 群主—群规建立与管理 | 管理员/店长 | 群欢迎语 自动回复 群公告 | ——
- 3.渠道内容准备 | 1.公众号内容（以世界杯切入引出活动） 2.视频号内容（同上） 3.客户朋友圈内容（见下文） 4.其他渠道内容 | 文案/内容运营 | ——
- 4.新客自动拉群 | 1.入群引导语文案参考： 呀~你来啦~一起欧洲杯吗？
你猜谁能赢？
长按识别二维码，进群一起烤串，啤酒，欧洲杯~重点，老板请你免费喝啤酒哦~（限1瓶） 2.客户标签选择：如下 | 管理员 | 新客自动拉群 | 1.线上渠道，线下渠道分别建新客自动拉群，便于渠道区分和针对性运营 2.入群引导语相对比较重要，是吸引客户进群的重要触点文案，要突出利益点
- 4.客户标签组 | 活动：嗨啤欧洲杯活动 渠道：线上、线下 消费金额：200-300、300-500、500+ | 管理员 | 客户标签 | 便于后期进一步做精细化运营
- 各渠道内容准备/引流物料放置 | 7.1-7.2 | 门店 | 1.物料摆放 海报—候餐区、就餐区 桌贴——粘贴桌子 易拉宝——门口 2.世界杯观赛电视/屏幕准备 店内中央区，尽量满足所有客户的视觉 | 店长 | ——
- 公众号&视频号等 | 推文撰写和推送/视频内容准备等（以世界杯引入，推带有福利官的文章） | 渠道负责人 | —— | ——
- 客户朋友圈 | 一起嗨啤欧洲杯！
老板请大家喝啤酒啦！
快来扫码进群吧！
[带福利官码的海报] 这个7月，当然是欧洲杯配烧烤，啤酒配比赛！
[世界杯现场观看图+店内就餐图] 来呀~店里大屏幕看世界杯，还有免费啤酒喝呀~快扫码！
[带福利官码的海报] | 管理员设置 | 朋友圈SOP | 提前设置，到点通知员工发送即可
- 历史朋友圈 | 夜宵，还是得烧烤和啤酒 [做餐摆餐] 做餐，不止是味道更在于食材！
精选、细挑，才有这种你们爱的味道~ 关于夏季的回忆，一定是少不了有你们这群朋友的日子！

## KB-FULL-EF86BF829630｜SRC｜【运营管理表格】线上裂变内容工作SOP.xlsx（1/2）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜【运营管理表格】线上裂变内容工作SOP.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 27735
- 27760
platforms:
- platform_agnostic
stages:
- script_copy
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
- 脚本
- 检索
- 文案
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历、项目管理/绩效/排期、内容/文案/脚本
- **结构**：工作表：交付物清单；项目生命周期 (打印)；03-时间排期&人员分工；06-渠道推广&排期；07-数据记录；工作表1
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

## KB-FULL-75AB9CA583E2｜SRC｜好友获客活动执行表.xlsx（1/2）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜好友获客活动执行表.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 27839
- 27864
platforms:
- wechat_private
stages:
- script_copy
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
- 文案
- 企业微信
- 转化
- 社群
- 朋友圈
- SRC
- SHEET
- APP
- 风险
- 需求
- 检索
- 定位
- 回复
- 咨询
- 发布
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历
- **结构**：工作表：裂变活动执行排期表；裂变活动 - 选品（诱饵）；奖品预算测算表；好友裂变活动文案执行表；活动详情页文案；好友裂变活动推广文案执行表；海报设计需求表；裂变活动Q&A问答
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]裂变活动执行排期表
- 裂变活动执行排期表
- 项目 | 月份 | 活动主题 | 活动时间 | 活动阶段 | 事项明细 | 责任人 | 开始时间 | 截止时间 | 交付情况
- 筹备期 | 活动策划（活动目标、活动规则、活动选品、成本测算......） | 完整文档及附表
- 海报设计 | 双方过审
- [SHEET]裂变活动 - 选品（诱饵）
- 总纲 | 裂变活动成功四要素：动机、种子用户、诱饵、逻辑闭环。
第一、动机：用户为什么想要参与这个活动，他想要做什么，这需要一个深刻的定位洞察。
第二、种子用户：你的第一次发布吸引的用户，他们是谁，在哪里，从朋友圈、APP、社群、小程序等。
第三、诱饵：什么样的诱饵可以撬动用户的参与。
第四、逻辑闭环：你需要知道这个裂变是否能形成一个闭环，停止主动推广后，用户能否转化自己，也就是新用户能否变成老用户，重新发起活动。
- 虚拟 | 自制 | 引流效果：⭐⭐⭐ 成本：较低，周期长 转化难度：容易 适合行业：教培、零售、电商、服务...... 举例：线上课、资料包、测评、优惠券、操作手册、第一时间看新款、咨询、服务、享折扣、会员、社群、查快递进度......
- [SHEET]奖品预算测算表
- 备注： 1、奖品发货原则：完成一阶只发一阶奖品；
完成二阶默认发一阶和二阶奖品；
完成三阶默认发一阶、二阶和三阶奖品；
但是仅限表单发货，有赞/兑换码/链接等方式领奖，无法一一核对阶梯数据，发货按照客户实际领奖动作为准 2、会有客户完成任务但未领取奖品，或者完成多阶任务但只领取低阶，所以实际与供货方结算费用时，根据最终的实际发货数量核算，公式=实际发货数量*产品成本+实际发货数量*运费+税费
- [SHEET]好友裂变活动文案执行表
- 活动步骤 | 裂变规则文案 （通过推广海报，用户添加企业成员时，企业微信自动回复此文案） | 成功助力好友推送文案 （通过助力海报，当B用户助力了A用户时，推送此处提醒文案） | 用户重复助力提醒文案 （通过助力海报，当用户多次助力好友时，推送此处提醒文案） | 新添加用户才能给好友助力 （通过助力海报，已是企业微信好友的用户无法给好友助力，但可正常生成推广海报参与活动） | 活动结束文案 （当活动结束，用户继续扫码参加活动，推送此处提醒文案或图片） | 完成一阶活动引导文案 （自动打标签功能配合企云宝自动sop） | 完成二阶活动引导文案 （自动打标签功能配合企云宝自动sop） | 完成三阶活动引导文案 （自动打标签功能配合企云宝自动sop） | 排行榜用户文案 （活动结束后排行榜用户进行群发通知，因为排行榜没有完成任务领奖动作，告知客户中奖，并给客户寄送奖品）

## KB-FULL-746774E0AADA｜SRC｜微信公众号规划运营实施表（来自某代运营公司）.xls

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.10 公众号/微信广告（5份）
- SRC｜微信公众号规划运营实施表（来自某代运营公司）.xls
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 27971
- 27996
platforms:
- wechat_mp
stages:
- script_copy
- conversion
- engagement
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 图文
- 公众号
- 转化
- 互动
- 微信公众号
- 销售
- 广告
- SRC
- SHEET
- 风险
- 检索
- 成交
- 定位
is_reusable_template: false
```

- **分类**：公众号/微信广告
- **结构**：工作表：企业信息登记；运营规划方案；运营方案实施；运营数据报告
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]企业信息登记
- 企业信息
- 企业基础信息 | 企业名称
- 移动建站系统账号
- 微信公众账号
- [SHEET]运营规划方案
- 企业主要诉求 | 平台定位 | 品牌推广，知识推广，活动推广
- 网站功能实现 | 微信支付，在线客服，线上销售
- 目的/方向 | 搭建并完善微网站，使之成为企业的移动端展示平台，通过运营吸引并维护更多的粉丝，调动粉丝的积极性，活跃平台，进而提升中心的社会知晓度和整体形象，塑造企业专业，可信赖的形象，最终实现用户信赖并愿意购买基因检测项目。
- 第2个月 | 运营初期以图文推送和活动策划为主要运营手段，图文主要推送关于品类的科普知识等信息，同时通过活动，吸引更多粉丝关注平台，保证平台粉丝的活跃度
- 第3个月 | 适当调整图文方向，推送用户更满意的图文内容，并且增加互动活动，维系粉丝，对粉丝产生潜移默化的影响，刺激粉丝对中心项目产生兴趣
- 平台规划 | 微信自定义菜单 | 一级菜单 | 二级菜单 | 菜单说明 | 备注：整体建议是重新搭建微网站，增强网站美观度及客户体验感。
- 运营规划/实施步骤 | 第一阶段：企业规划（平台规划，运营规划） 第二阶段：运营预热 （平台建设，图文预热） 第三阶段：内容运营（互动活动，粉丝转化） 第四阶段：粉丝运营（粉丝交互，粉丝盘活） 第五阶段：促进成交（产品活动，销售转化）
- [SHEET]运营方案实施
- 阶段 | 实施项目内容 | 实际实施时间 | 执行时间 | 执行结果
- 第三阶段：内容运营（互动活动，粉丝转化） | 图文-内容选定
- [SHEET]运营数据报告
- 图文推送数 | 图文阅读数 | 活动策划 | 粉丝数 | 内容更新数

## KB-FULL-D9C027238FD9｜SRC｜某微信公众号年度运营总结报告.pptx（2/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.10 公众号/微信广告（5份）
- SRC｜某微信公众号年度运营总结报告.pptx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28049
- 28072
platforms:
- wechat_mp
stages:
- script_copy
- title_hook
- publishing_distribution
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 公众号
- 图文
- 微信公众号
- 标题
- SRC
- SLIDE
- 广告
- 发布
is_reusable_template: false
```

**关键字段/流程摘录：**
- [SLIDE 1] 微信公众号2018年10月总结
- [SLIDE 2] 2018年10月分项总结 | 用户分析 | 图文分析 | 个人总结
- [SLIDE 3] 用户增长情况 | 用户分析 | 用户增长数据 | 性别分布 | 终端数据 | 19256人 | 9月用户总数 | 10月用户总数 | 净增用户总数 | 19977人 | 721人 | 2018-10-01至2018-10-30 | 更多资料公众号-文档干货库 微信szaz01
- [SLIDE 4] 省份分布 | 用户分析
- [SLIDE 5] 2018年10月分项总结 | 用户分析 | 图文分析 | 个人总结
- [SLIDE 6] 单篇图文--阅读量最高 | 图文分析 | 2018-10-01 至 2018-10-30 | 1108篇 | 10月共计发文（不包含31日） | 单篇图文--分享最多 | 首条--平均阅读量 | 22/次 | 头条共计 点击最高 点击最低 平均点击 | 1180/次 职位发布 标题： 宝航内部职位 发送时间： 10月02日 | 113/次 品牌维护 标题： 这是一个动手动脚的季节 发送时间： 10月23日 | 535/次 | 更多资料公众号-文档干货库 微信szaz01
- [SLIDE 7] 图文分析 | 2018-10-01 至 2018-10-30 | 阅读人数最多
- [SLIDE 8] 图文分析 | 2018-10-01 至 2018-10-30 | 分享人数最多
- [SLIDE 9] 图文分析 | 2018-10-01 至 2018-10-30 | 阅读人数最低 | 更多资料公众号-文档干货库 微信szaz01
- [SLIDE 10] 图文分析 | 2018-10-01 至 2018-10-30 | 阅读来源分析 | 更多资料公众号-文档干货库 微信szaz01
- [SLIDE 11] 2018年10月分项总结 | 用户分析 | 图文分析 | 个人总结
- [SLIDE 12] 1.汇总数据 （1）10月新增关注人数 1188 ，取消关注人数 467 ，净增人数 721 ，累积人数 19977 。
（2）总净增人数较上月人数净增 -253 ，总人数较上月总人数增加 721。
2.用户主要来源 （1）地推扫描二维码 （2）外网推广扫描二维码（例如：今日头条、微博） 4.取消关注主因 （1）提供的推送内容对其无价值。
例如：交友、软文、节日推文 （2）推送频率不固定，图文篇数过多。
（推送一次在6-7篇的文章，首版阅读量在100-430之间） 3.新增关注主因 （1）需要找工作或者需要关注工作走势及工资情况。
| 用户情况
- [SLIDE 13] 1、标题 （1）快、准、狠。
快：快速提炼内容，招什么。
准：准确描述工作优势 狠：直击要害，他们要什么样工作 2、推文内容 （1）简单、直接、明了。
推文排版简单，清晰，便于阅读。
阐述要点，标红。
| 内容分析 | 转发次数、阅读次数较多的推文标题清晰明了，没有套路。
| 阅读较多 | 转发较多 | 更多资料公众号-文档干货库 微信szaz01

## KB-FULL-7D7B3F40F692｜SRC｜图文内容创作SOP全流程表格.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.11 内容/文案/脚本（4份）
- SRC｜图文内容创作SOP全流程表格.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28075
- 28100
platforms:
- xhs
stages:
- script_copy
- topic_planning
- user_research
content_type: source_index
evidence_labels:
- F1
status: blocked_reference
time_sensitive: true
requires_verification: true
risk_level: critical
keywords:
- 选题
- 笔记
- 点击率
- 文案
- 脚本
- 素材管理
- 痛点
- 热点
- 标题
- 封面
- 图文
- 发布
- 小红书
- 关键词
- SRC
- SHEET
is_reusable_template: false
```

- **分类**：项目管理/绩效/排期、内容/文案/脚本
- **结构**：工作表：Sheet1
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 图文内容创作SOP全流程表格
- 阶段 | 核心步骤 | 操作细则 | 工具推荐 | 避坑提醒
- 1.选题策划 | 挖掘高潜力选题 | -搜索目标关键词，采集Top20笔记的共性痛点 | 工具： | 避开政策敏感话题(医疗/金融); 避免同质化选题(需加入个人经历 差异化)
- -用“低门槛+高价值"公式(如“新手必学3招”) | · 灰豚数据(热点库)
- 2.素材准备 | 构建内容素材库 | 实拍图： | 工具： | 禁止盗用他人图片；对比图需备注“ 效果因人而异”;数据类内容需标注 统计时间和样本量
- ·对比图标注重点(加箭头/圆圈) | · Eagle(素材管理)
- -数据素材： | 技巧：
- 3.文案撰写 | 打造结构化内容 | -标题公式： | 工具： | 禁用绝对化表述("100%有效”→“亲 测有效");避免专业术语堆砌(需 口语化改写)
- ①痛点场景(引发共鸣) | “作为XX,我用XX天实测了XX种方 法，最终发现这3招最有效→"
- ②解决方案(分步骤+emoji符号)
- 4.视觉设计 | 设计高点击率版面 | -封面规范： | 工具： | 文字不得遮挡产品关键信息；字体 需商用授权(推荐站酷系列);明 星图片需获肖像权授权
- 5.发布优化 | 提升内容曝光率 | -标签策略： | 工具： | 禁用“点击领取”等诱导性话术；不得 添加未合作品牌@;教育类内容禁 用"保过"“速成"等承诺性用语
- 1个核心词(如#油痘肌护肤)+2个长尾词(如# 学生党平价护肤)+1个热点词(如#早八人必 备 ) | · 零克查词(违禁词检测)
- -发布技巧： | · 小红书创作中心(标签推荐)
- ●定位热门商圈(北上广深流量更高) | 技巧：
- 6.数据复盘 | 迭代优化内容策略 | -关键指标： | 工具： | 避免频繁修改笔记(每月≤3次); 删除低流量笔记需间隔48小时以 上；禁用第三方刷量工
- · 点击率>8%(优化封面/标题) | · 新红数据(竞品分析)

## KB-FULL-4E52EC685638｜SRC｜故事写作模型.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.11 内容/文案/脚本（4份）
- SRC｜故事写作模型.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28101
- 28124
platforms:
- xhs
stages:
- script_copy
- user_research
- paid_growth
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 脚本
- 文案
- 广告
- 人设
- SRC
- SHEET
- NAME
- 风险
- 需求
- 笔记
- 痛点
- 检索
is_reusable_template: false
```

- **分类**：内容/文案/脚本
- **结构**：工作表：Sheet1
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 故事写作模型
- 时间线顺序 | 关于客户 | 客户是谁 | 反复发作的阴道炎患者（如：28岁职场女性） | 我们卖给谁？ | 人设型内容
- 客户痛点 | 瘙痒异味反复发作、就医后短期缓解但月经/熬夜后必复发
- #NAME?
- 客户需求 | 调节私处菌群平衡，提升免疫力
- 故事1 | 遇到阻碍 | 试过中药坐浴/网红凝胶→短暂缓解→停药复发更严重 | 如何找到我？
- 化解阻碍 | 妇科医生建议「调节菌群比杀菌更重要」，查文献发现蔓越莓+益生菌的协同作用
- 关于产品 | 产品名称 | 女性蔓越莓益生菌 | 我们卖什么？ | 广告型内容
- 交付周期 | 28天黄金调理周期（匹配阴道菌群更新周期）
- 产品权益 | 无副作用，调节菌群平衡，添加保护私处的配方
- 故事2 | 遇到阻碍 | 服用初期被朋友质疑“交智商税”，家人不理解 | 你会得到怎样的服务？ | 人设型内容
- 化解阻碍 | 用体检报告数据证明菌群恢复正常
- 关于结果 | 消费结果 | 第15天：分泌物减少→第22天：瘙痒缓解→第28天：复查白带常规正常，彻底摆脱反复就医，敢穿紧身裤/健身无负担 | 广告型内容
- 案例结果 | “停药3个月无复发！体检报告显示菌群平衡”
- 建议与避雷 | 1 避雷杂牌益生菌（认准菌株编号 2 搭配低糖饮食+纯棉内裤 3 经期前后加量服用 4 避免用洗液灌洗 | 笔记给你的价值？ | 流量型内容

## KB-FULL-BFE9A7C2AC7F｜SRC｜文案WOW梳理.xlsx（2/2）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.11 内容/文案/脚本（4份）
- SRC｜文案WOW梳理.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28125
- 28150
platforms:
- wechat_private
stages:
- script_copy
- topic_planning
- private_domain_crm
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 文案
- 朋友圈
- 关键词
- 需求
- 脚本
- 直播
- 广告
- 品牌调性
- 包装
- SRC
- PLANNER
- FROM
- COPY
- ACCOUNT
- 定位
is_reusable_template: false
```

- 文笔型 | COPY需要重点在第二阶段把控整体行文的逻辑和叙事性，帮助整个内容含义得到更好的表达 | 10 | 微博日常 | FROM 客户端的信息整理： 1、品牌调性/guideline，有哪些惯用的message，有哪些绝对不能走的方向 2、这次文案创作需求的目的是什么，是引起话题讨论/带动购买/传递品牌价值观等 3、有哪些客户一定要提的东西，例如产品卖点，生意表现，历史意义，关键词等 4、过往类似的案例或者资料参考，例如以前的微博微信/种草文章/朋友圈，可以参考的地方是什么，哪些是无关的信息，搜集以及标注出来 FROM Account端的信息搜集： 1、我们已经提过的/确认的策略方案是什么，例如双微定位/主推的产品concept/直播主题等 2、Account Team内部初步想法建议（如果有），例如文字风格调性/文案呈现形式/切入角度或者SOCIAL梗等 | ACCOUNT+COPY 1、文字定调 例如是正儿八经/第一人称口吻/SOCIAL活泼等 2、确定reference参考，如果需要的话 3、确定数量/框架 例如social日常/种草，需要有calender以及每一条内容明…
- 13 | 朋友圈广告外层文案
- 14 | 朋友圈广告原生页内页文案
- 15 | 直播脚本
- 修缮型 | COPY要考虑最终文案出街的场合/场景，对文字进行修辞修缮/优化细节/清楚表达，文从字顺 | 17 | 媒体资源位文案 | FROM 客户端的信息整理： 1、有哪些客户一定要提的东西，例如产品卖点，生意表现，历史意义，关键词等 2、过往类似的案例或者资料参考，例如以前的战报/详情页/稿件，可以参考的地方是什么，哪些是无关的信息，搜集以及标注出来 FROM Account端的信息搜集： 1、基于对客户需求的理解，进行其他reference搜集和整理，包括「正确的示例」和「错误的示例」，好在哪里/不好在哪里，可以是多个不同的方向 2、Account Team内部初步想法建议（如果有），例如文字风格调性/文案呈现形式/逻辑框架等 | ACCOUNT（+PLANNER 必要时） 1、文字定调 例如是要生活口语/客观评价/自嗨吹牛/卖萌可爱等 2、确定要点/框架 例如案例包装，需要提炼案例亮点（必要时involve策划），梳理清楚案例厉害之处和整体文章逻辑 例如详情页，需要梳理页面框架，分成哪几块，以及每一块要如何介绍产品的什么卖点 例如明星ID，需要梳理必须提及的关键词，字数长度 …
- 18 | PR公关稿/活动新闻稿
- 19 | 案例包装/宣传活动CASE
- 20 | 活动战报

## KB-FULL-DC18586BB446｜SRC｜文案WOW梳理.xlsx（1/2）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.11 内容/文案/脚本（4份）
- SRC｜文案WOW梳理.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28125
- 28150
platforms:
- douyin
stages:
- script_copy
- user_research
- risk_compliance
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 文案
- 脚本
- 需求
- 品牌调性
- TVC
- SRC
- SLOGAN
- SHEET
- PLANNER
- FROM
- FEEDBACK
- FACTS
- DIRECTION-
- COPY
- CONTENT
- ALIGN
is_reusable_template: false
```

- **分类**：内容/文案/脚本
- **结构**：工作表：工作表1
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]工作表1
- 不要跳步骤！
！
！
不要跳步骤！
！
！
不要跳步骤！
！
！
- 第一阶段 | 第一次对齐 | 第二阶段 | 第二次对齐
- COPY在这里做什么 | # | 文案类型 | 第一次BRIEF前需要具备的资料 FACTS | 讨论/脑暴会议的产出 DIRECTION-initial | Pre-ALIGN 内部 or 客户 | 正式开始撰写前需要具备的资料 DIRECTION-aligned | 正式撰写的产出 CONTENT | ALIGN 内部 | FEEDBACK 客户
- 创意型 | COPY需要在第一阶段的讨论/脑暴会议中提供创意上的build on & inputs | 1 | SOCIAL海报文案 | FROM 客户端的信息整理： 1、品牌调性/guideline，这个品牌是什么性格，过往是什么风格，有哪些惯用的message，有哪些绝对不能走的方向 2、这次文案创作需求的目的是什么，是引起话题讨论/带动购买/传递品牌价值观等 3、客户initial的想法/其他agency提供的想法，好在哪里/不好在哪里/为什么不直接采用的理由和考虑是什么 FROM Account端的信息搜集： 1、基于对客户需求的理解，进行reference搜集和整理，包括「正确的示例」和「错误的示例」，好在哪里/不好在哪里，可以是多个不同的方向 2、Account Team内部初步想法建议（如果有），例如文字风格调性/文案呈现形式/切入角度或者SOCIAL梗等 | ACCOUNT+COPY+PLANNER 1、文字定调 例如是要走诙谐风趣/高端大气/浪漫唯美/犀利态度等 2、确定reference参考 一个或者多个options，确定最准确的参考方向 3、确定数量/框架 例如…
- 3 | 活动主题/SLOGAN
- 4 | TVC/Viral Video脚本
- 5 | 抖音视频脚本
- 7 | 微博活动/包括KOL
- 8 | 微信活动/包括KOL

## KB-FULL-720871E5AA54｜SRC｜爆文对标拆解表格模板.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.11 内容/文案/脚本（4份）
- SRC｜爆文对标拆解表格模板.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28151
- 28174
platforms:
- xhs
stages:
- script_copy
- editing_packaging
- topic_planning
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 封面
- 选题
- 笔记
- 脚本
- 标题
- 文案
- 小红书
- SRC
- SHEET
- PART
- DISPIMG
- 风险
- 检索
- 定位
is_reusable_template: false
```

- **分类**：内容/文案/脚本
- **结构**：工作表：爆文选题模板；爆文-对标表；Sheet3
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]爆文选题模板
- 爆文对标 | X月选题策划模板
- X月Y日-Z日 | 小红书_____系列策划
- PART 1.主图版式 | 01）对标封面版式
- 02）自制素材封面版式
- 03）规划
- PART 2.内容方向分配 | =DISPIMG("ID_6BB55C55A842419DAFC3F00967A0433C",1)
- PART 3.对标表 | 笔记方向
- 备注
- PART 4.素材表 | 笔记编号
- 内容方向
- 图片2
- [SHEET]爆文-对标表
- 笔记方向 | 爆款标题+链接 | 对标封面 | 其他图片 | 备注
- 举例 | 试香装 | 19.9｜东方意境 自带清凉的夏日香水[链接已省略] | =DISPIMG("ID_4A7B6FBD6FC949AF9EBA8D9E3FBDF3E6",1) | =DISPIMG("ID_D3A1F3C4B8C4499E98AD95EF63DBCA29",1) | 标题： 价格 | 定位+使用场景 封面：价格、数量、限量、定义香调 其他图片：统一形式：正装拿手里
- [SHEET]Sheet3

## KB-FULL-E422260DBD38｜SRC｜03-运营项目落地模板-物料表.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.12 项目管理/绩效/排期（17份）
- SRC｜03-运营项目落地模板-物料表.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28218
- 28232
platforms:
- platform_agnostic
stages:
- script_copy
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
- 文案
- SRC
- SHEET
- G3-
- 风险
- 销售
- 社群
- 直播
- 检索
is_reusable_template: false
```

- **分类**：项目管理/绩效/排期
- **结构**：工作表：G3-物料清单
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]G3-物料清单
- 事件 | 具体事项 | 文章 | 图片 | 视频 | 文案负责人 | 文案素材完成时间 | 制作负责人 | 物料完成时间 | 备注
- 基本物料
- 批量定制
- 社群裂变
- 直播
- 长期销售

## KB-FULL-FF93BDB1D0BA｜SRC｜SOP-旅游行业营销全案SOP.xlsx（2/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.12 项目管理/绩效/排期（17份）
- SRC｜SOP-旅游行业营销全案SOP.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28353
- 28375
platforms:
- douyin
- wechat_mp
- wechat_private
stages:
- script_copy
- private_domain_crm
- engagement
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 公众号
- 社群
- 文案
- 抖音
- 互动
- 朋友圈
- 投放
- 脚本
- 回复
- SRC
- SOP-
- SHEET
- 钩子
- 转化
- 广告
- 图文
is_reusable_template: false
```

**关键字段/流程摘录：**
- [SHEET]活动概述和链路
- 穿越时空的相逢与“表白”，#如果再遇见他，你最想说
- 活动对象 | 90后和家庭用户；
老兵和军属
- 活动目的 | 1.品牌传播；
2.用户留存与转化
- 活动时间 | 2021.8.1-8.7
- 活动形式 | 1.以建军节创意主题玩法，在全渠道通过员工活码实现种子用户精准引流到社群统一运营管理和活动预热；
2.在线下体验环节，以线下布场和氛围营造激发到场用户的参与互动 3.在线上配合环节，以现场活动照和表白海报获取为钩子，激发用户参与群内互动，形成二次传播
- 筹备期（7.27—7.29） | 7.27-7.29 | 公众号、抖音、微博、朋友圈、社群等 | 物料准备 | 图文/短视频/文字+图片 | 运营
- [SHEET]筹备期SOP
- 物料准备 | 1.线上宣传物料文案及准备 2.线下宣传物料和文案准备 3.现场布场引导物料准备 4.互动海报准备 5.线下体验视频准备 6.预热视频准备 | 线下布场展馆名称：时空穿越局 线下接线电话：时空电话厅 线上宣传物料：以短视频为主，需根据整体素材构思脚本，暂不做输出 互动海报设计模板文案参考： 穿越时空的相逢与“表白” #如果再遇见他，我想说 [周总理的背影] @周总理 我们大都知道你的温文儒雅，却也记得你的铁骨铮铮！
八一南昌起义时，你的决绝!您看到今日之中国了吗？
她，已如你所愿！
——一个小柿子 线下体验视频，用户留言动作引导脚本参考： 现在，请拿起你右手边的电话 拨号“8-1”接通时空电话厅专线电话 请根据引导留言 并告知你姓名/昵称 让他知道，我们爱他！
| 1.线下宣传物料按投放渠道准备 2.不同渠道的宣传物料形式和文案要有所不同 3.线下体验视频结尾要引导用户按正确是的方式留言 | 平面设计&活动策划
- 引流渠道确定 | 确定线上线下宣推引流渠道 | —— | 1.自有渠道：公众号、抖音、微博、社群、官网等（结合企业实际自行选择） 2.线上投放渠道：旅游达人合作（公众号、抖音、微博）、行业APP、抖音、微博、朋友圈社交广告（结合企业实际自行选择） 3.线下投放渠道：旅游广播电台等 | 推广负责人
- 7.28-29 | 功能配置 | 1.员工活码配置（员工名称、欢迎语） | 员工欢迎语： #客户昵称#欢迎来到时空表白局！
我是局长-相逢。
错乱时空的相逢，#如果遇见他，你最想说” 表白时光通道将于【8.1日早10点】正式开启，8.7日晚18点正式关闭，每日限制穿越表白者300名！
您可直接点击下方链接购买合适门票参与活动哦~ 如有其他问题，可留言咨询哦~局长是人工哒，看到后第一时间回复！
[付款小程序] | 1.社群用于各渠道预热期间付费用户的统一管理 2.员工活码用于各渠道预热期间引流初步答疑与引导下单 3.基于不同渠道可以设置不同的活码和欢迎语 4.考虑各渠道流量承接问题，局长可由多为不同小伙伴担任的，但头像、人设和主要职责要一直 | 企微管家管理员+运营策划
- 2.群活码配置（群名称、欢迎语、自动回复） | 群欢迎语： #客户昵称#恭喜你拿到时空穿越局入场券！
我是局长-相逢，我会陪你一起去遇见去相逢！

## KB-FULL-8DBFFFD5D93A｜SRC｜整合营销工作推进甘特图.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.12 项目管理/绩效/排期（17份）
- SRC｜整合营销工作推进甘特图.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28460
- 28485
platforms:
- platform_agnostic
stages:
- script_copy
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
- 脚本
- 检索
is_reusable_template: false
```

- **分类**：项目管理/绩效/排期
- **结构**：工作表：Sheet1；Sheet2；Sheet3
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 项目整合营销传播计划
- 2月9 -16 | 2月17 -24 | 2月25-3月4 | 3月5-12 | 3月13 -20 | 3月21 -28 | 3月29-4月5 | 4月6 -13 | 4月14 -21 | 4月22 -29 | 4月30 -5月7 | 5月8 -15 | 5月16 -23 | 5月24 -31 | 6月1 -8 | 6月9 -16 | 6月17 -24 | 6月25-7月2 | 7月3 -10 | 7月11 -18 | 7月19 -26 | 7月27 -8月3 | 8月4 -11 | 8月12 -19 | 8月20 -27 | 8月28 -9月4 | 9月5 -12 | 9月13 -20 | 9月21 -28 | 9月29-10月2 | 10月3 -10 | 10月11 -18
- 2月 | 3月 | 4月 | 5月 | 6月 | 7月 | 8月 | 9月 | 10月
- Event | 功夫熊猫上市活动活动规划
- 功夫熊猫上市活动预备
- 功夫熊猫上市活动执行
- 母其弥亚/柔韧最有feel事件活动规划
- 母其弥亚/柔韧最有feel事件活动预备
- 母其弥亚/柔韧最有feel事件活动执行
- Final Event活动执行
- 视频脚本确认 | 1
- 视频媒介推广素材制作确认 | 1
- 资讯框架及核心内容提交及确认 | 1
- 传播素材制作确认（与视频执行推进一致）
- 素材上线及监控(根据媒介购买排期执行）
- [SHEET]Sheet2
- [SHEET]Sheet3

## KB-FULL-3FCD7083BD66｜SRC｜新媒体推广营销执行排期表.xlsx（2/3）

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
- wechat_mp
stages:
- script_copy
- interview_shooting
- risk_compliance
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 微信公众号
- 公众号
- 文案
- 拍摄
- SRC
- SHEET
- 广告
- 审核
- 回复
- 剪辑
is_reusable_template: false
```

**关键字段/流程摘录：**
- [SHEET]3月执行排期
- 91恋车&知了 新媒体营销推广执行3-4月份排期表
- 日期 | 3.23-3.25 | 3.26 （周六） | 3.27 （周日） | 3.28 | 3.29 | 3.3O | 3.31 | 4.01 | 4.02-4.04 （清明节） | 4.05-4.08 | 4.09 （周六） | 4.1O （周日） | 4.11 | 4.12 | 4.13 | 4.14 | 4.15 | 4.16 （周六） | 4.17 （周日） | 4.18 | 4.19 | 4.2O | 4.21 | 4.22
- 准备 工作 | 执行方 准备 | 邀约男女主角各一位 | 确定男女主角 | 物料准备 1、花瓣 2、航拍团队 3、服装准备 4、其他道具 | 物料清点及沟通 | 进行拍摄 | 剪辑及上传视频 | 视频推荐到 优酷大首页 | 我要当教练文案确定及海报确定 | 证言拍摄 | 项目汇报
- 91恋车协助 | 1、确定场地 2、20车辆准备 （由91准备） | 1、签约及确定20位女模特（证言拍摄使用） 由91恋车签约及安排
- 微博 | 执行步骤 | 文案准备 | 6个微博大号全面炒作#驾考女神霸气求婚#话题。
视频＋长微博 | 2个微博大号带#驾考女神霸气求婚#话题直发。
保持热度 | 官方带#驾考女神霸气求婚#话题直发品牌海报。
2个大号转发、2个大号直发 | 2个大号直发品牌海报 | 1个大号直发官方品牌海报 | 达人号持续维系话题热度 | 达人号持续维系话题热度 | 2个微博大号带话题#驾考女神霸气求婚#直发证言海报 | 1个微博大号带话题#驾考女神霸气求婚#直发证言海报 | 达人号持续维系话题热度 | 达人号持续维系话题热度
- 内容准备 | 截图＋文案 | 截图＋文案 | 截图＋文案 | 微博内容拟定 | 微博内容拟定 | 微博内容拟定 | 微博内容拟定
- 大V资源 | 深圳大小事、深圳第一、冷笑话精选、happy张江、正常人办不出这种事儿、英国那些事儿 | 当时我就震惊了、热门搞笑排行榜 | 一起神回复（转发）、我hold不住了（转发）、互联网的那点事（直发）、我的前任是极品（直发） | 广告也疯狂、清华南都 | 思想聚焦 | 课代表胖圆圆、洋葱日报社 | 全球热门搜罗
- 其他准备 | 其他账号的转评 | 其他账号的转评 | 其他账号的转评 | 其他账号的转评 | 其他账号的转评 | 其他账号的转评 | 其他账号的转评
- 微信 | 执行步骤 | 文章准备及审核 | 4个微信公众号爆料《驾考女神霸气求婚，网友哀声怨道》 | 1个微信公众号发出《驾考女神霸气求婚，网友哀声怨道》 | 4个微信公众号发出《为了遇个驾考女神，解决父母大事，我决定当教练》 | 3个微信公众号发出《这服务我跪了，难怪女神都跑深圳某地去了》 | 2个微信公众号发出《91你这样玩，这些妹纸愿意么？
》 | 2个微信公众号发出《91项学车保障，难怪女神会如此疯狂》
- 资源准备 | 微信软文一篇 | 微信软文一篇 | 微信软文一篇 | 微信软文一篇 | 微信软文一篇

## KB-FULL-3EA01C2012AC｜SRC｜新媒体月度工作计划进度表.xlsx（3/3）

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
- xhs
- douyin
- wechat_channels
stages:
- script_copy
- live_streaming
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 视频号
- 抖音
- 小红书
- SRC
- 直播
- 文案
is_reusable_template: false
```

- 产品上架与基本店铺装修 | 2022-05-16 00:00:00 | 2022-05-20 00:00:00 | 尽量提供原始素材工程文件 包括但不限于产品白图、电商商城图包、产品文案等 | 0.1 | 讨论确定上架的产品类别 | 计划上架 1、原汉唐产品 2、oem小件产品 3、外部产品 | -5 | -4 | -3 | -2 | -1 | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 | 29 | 30 | 31
- 抖音日常运营 | 依据产品、用户、内容确定日常更新内容与频率 | 2022-05-16 00:00:00 | 2022-06-10 00:00:00 | 0 | 一周3-5个视频更新 形成数据报表与回顾调整
- 申请加入好物联盟，开通分销渠道 | 2022-05-16 00:00:00 | 2022-05-20 00:00:00 | 0 | 等开通店铺后，再开始着手准备
- 视频号 | 视频号账号基础搭建 | 账号注册与认证 | 2022-05-10 00:00:00 | 2022-05-13 00:00:00 | 1 | 视频号已开通 （手机号：15224045596） 暂未认证 | 未认证原因：有同名用户使用“汉唐茶文化”作为名称，正在投诉中 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 | 29 | 30 | 31 | 32 | 33 | 34 | 35 | 36 | 37 | 本文档由稻壳儿奋斗的小青年设计制作，盗版必究。
- 视频号日常运营 | 依据产品、用户、内容确定日常更新内容与频率 | 2022-05-16 00:00:00 | 2022-06-10 00:00:00 | 0 | 输出内容可同步抖音
- 视频号挂上产品链接 | 可选择微信小商店/有赞等任意一个 | 2022-05-16 00:00:00 | 2022-05-20 00:00:00 | 0 | 打通后，即可使用视频号进行直播与变现 | -5 | -4 | -3 | -2 | -1 | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 | 29 | 30 | 31
- 头像与简介填充 | 2022-05-10 00:00:00 | 2022-05-11 00:00:00 | 1 | 2022.5.12 会议沟通，小红书先暂停，日后有运营内容，可以先更新起来。

## KB-XIXI-F32B84306851｜7.1 平台不是简单分发渠道

```yaml
title_path:
- 7. 阶段5：平台选择与账号形态
- 7.1 平台不是简单分发渠道
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 482
- 491
platforms:
- xhs
- douyin
- wechat_channels
stages:
- script_copy
- publishing_distribution
- live_streaming
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 视频号
- 小红书
- 直播
- 抖音
- 图文
- 口播
- 分发
is_reusable_template: false
```

第1课对抖音、视频号、小红书的做号差异进行讲解。工程化使用时，平台选择应看：

- 用户在哪里；
- 用户以何种方式消费内容；
- 账号需要流量、搜索、信任还是关系承接；
- IP擅长口播、图文、直播还是场景化表达；
- 团队能否承担平台适配。

## KB-XIXI-FAB0F615D819｜10.3 现场五项工作 [C1]

```yaml
title_path:
- 10. 阶段8：采访与脚本系统
- 10.3 现场五项工作 [C1]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 722
- 729
platforms:
- platform_agnostic
stages:
- script_copy
- interview_shooting
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- C1
- 采访
- 脚本
is_reusable_template: false
```

1. 用预设主话题保底；
2. 捕捉现场出现的新话题；
3. 帮IP补全表达结构；
4. 记录岔开但有价值的点；
5. 提炼金句。

## KB-XIXI-D0874126C6BB｜抖音方向

```yaml
title_path:
- 34. 专题强化四：矩阵号从规划到放量的完整实施手册
- 34.8 第七步：平台适配
- 抖音方向
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 3318
- 3324
platforms:
- douyin
stages:
- script_copy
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
- 采访
- 线索
- 矩阵
- 直播
- 放量
- 抖音
- 口播
- 互动
is_reusable_template: false
```

- 强首屏和前三秒；
- 短时间内进入冲突或价值；
- 适合快节奏口播、场景、采访高光和直播联动；
- 重点观察有效观看、互动、主页访问、粉丝和线索。

## KB-XIXI-2851F5D9DA5D｜小红书方向

```yaml
title_path:
- 34. 专题强化四：矩阵号从规划到放量的完整实施手册
- 34.8 第七步：平台适配
- 小红书方向
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 3325
- 3331
platforms:
- xhs
stages:
- script_copy
- title_hook
- paid_growth
content_type: checklist
evidence_labels:
- C1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- 小红书
- 矩阵
- 检索
- 标题
- 放量
- 封面
- 图文
- 口播
is_reusable_template: false
```

- 标题、封面和搜索语义更重要；
- 适合清单、经验、教程、避坑、案例和图文；
- 内容需要可收藏、可检索、可复看；
- 注意平台社区语感，避免生硬搬运口播稿。

## KB-XIXI-FA8AB01F0B55｜8.3.2 话题标签

```yaml
title_path:
- 八、第5课：账号运营与直播
- 8.3 发布文案
- 8.3.2 话题标签
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5458
- 5467
platforms:
- platform_agnostic
stages:
- script_copy
- publishing_distribution
- live_streaming
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 文案
- 口播
- 发布
- 剪辑
is_reusable_template: false
```

课程建议使用：

```text
流量话题 + 自创话题
```

例如，通用流量词与“IP口播剪辑”“Xixi”等自有标签组合。

## KB-FULL-D9178C74716D｜7.1 开场钩子类型

```yaml
title_path:
- 7. 短视频脚本系统：从钩子到证据和行动
- 7.1 开场钩子类型
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 313
- 323
platforms:
- platform_agnostic
stages:
- title_hook
- script_copy
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 钩子
- 镜头
- 脚本
- 禁止
- 直播
- 放量
- 开头
- 开场
- 商业
- 咨询
- 口播
is_reusable_template: false
```

- 损失场景：“你每天发三条还没数据，可能不是频率问题。”
- 结果先给：“这条视频只改了一个镜头，咨询率提高了。”
- 具体对象：“做本地门店短视频的人，先别急着拍老板口播。”
- 矛盾冲突：“播放量最高的内容，可能是最差的商业内容。”
- 过程悬念：“我们把一场失败直播拆完，发现问题出在开播前两天。”
- 用户原话：“客户问得最多的一句不是价格，而是……”

禁止使用与内容无关的夸张钩子、虚假悬念或无法兑现的承诺。开头必须和后续证据一致。

## KB-FULL-B0FB6B755BAB｜7.2 主体结构模型

```yaml
title_path:
- 7. 短视频脚本系统：从钩子到证据和行动
- 7.2 主体结构模型
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 324
- 334
platforms:
- platform_agnostic
stages:
- title_hook
- script_copy
- interview_shooting
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 钩子
- 采访
- 脚本
- 复盘
is_reusable_template: false
```

- 清单型：问题→3—5个步骤→适用边界。
- 对比型：旧方案→问题→新方案→结果。
- 案例型：背景→目标→动作→阻碍→结果→复盘。
- 诊断型：症状→原因树→自测→解决路径。
- 观点型：常见观点→反例→机制→新判断。
- 教程型：前置条件→操作→检查→错误处理。
- 故事型：人物→欲望→冲突→选择→代价→变化。
- 采访型：关键问题→追问→证据→主持人总结。

## KB-FULL-9DDDD4E4AC1C｜7.4 脚本质检十问

```yaml
title_path:
- 7. 短视频脚本系统：从钩子到证据和行动
- 7.4 脚本质检十问
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 339
- 351
platforms:
- platform_agnostic
stages:
- title_hook
- script_copy
- risk_compliance
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 脚本
- 前3秒
- 风险
- 镜头
- 钩子
- 标题
- 开头
- 字幕
is_reusable_template: false
```

1. 前3秒是否准确指向目标人群和任务？
2. 标题与开头是否兑现同一承诺？
3. 是否有一个清晰结论而非观点堆叠？
4. 是否解释了原因或机制？
5. 是否提供可执行步骤？
6. 是否有真实证据及来源？
7. 是否主动交代限制和风险？
8. 是否存在AI腔、空词、绝对化或重复？
9. 镜头是否能承载信息，不全靠字幕？
10. CTA是否与用户阶段一致，且不诱导骚扰？

## KB-FULL-E111DBC90F27｜13.5 快闪群

```yaml
title_path:
- 13. 社群运营系统
- 13.5 快闪群
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 563
- 566
platforms:
- platform_agnostic
stages:
- title_hook
- private_domain_crm
- live_streaming
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 社群
- 直播
- 归档
- 开场
- 互动
is_reusable_template: false
```

适合新品、课程体验、直播配套、挑战和限时专题。流程：预热→报名与预期→开场→核心内容→互动/任务→产品或下一步→总结→分层承接→关群/归档。快闪群必须提前准备FAQ、客服、物料、数据和投诉处理。

## KB-FULL-6119944AB2D8｜16.4 去重维度

```yaml
title_path:
- 16. 矩阵号与内容资产复用
- 16.4 去重维度
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 650
- 653
platforms:
- platform_agnostic
stages:
- title_hook
- publishing_distribution
- asset_management
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 资产复用
- 发布时间
- 内容资产
- 镜头
- 矩阵
- 标题
- 开头
- 封面
- 发布
is_reusable_template: false
```

主题角度、人物、开头、证据、结构、镜头、时长、标题、封面、CTA和发布时间至少有多个差异。内容数据库记录母素材与变体关系，避免账号互相抢相同受众。

## KB-FULL-4B08A23891CB｜DIAG-001｜播放低且无搜索曝光

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-001｜播放低且无搜索曝光
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2274
- 2280
platforms:
- platform_agnostic
stages:
- title_hook
- risk_compliance
- user_research
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: true
requires_verification: true
risk_level: critical
keywords:
- DIAG-001
- 需求
- 选题
- 禁止
- 标题
- 开头
- 审核
- 口播
- 发布
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：先检查发布成功、审核和账号异常；再检查选题是否有真实需求、标题与口播是否匹配、开头是否明确；以同一用户问题测试不同表达，不先买量。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-548A24976CFE｜DIAG-009｜直播进入高停留低

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-009｜直播进入高停留低
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2330
- 2336
platforms:
- platform_agnostic
stages:
- title_hook
- risk_compliance
- live_streaming
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- DIAG-009
- 禁止
- 直播
- 开场
- 定位
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：开场价值不清、节奏慢、流量不匹配、画面音质或承诺不一致；定位具体流失时间点。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-B69EC4619CEE｜DIAG-015｜标题点击高但留存差

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-015｜标题点击高但留存差
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2372
- 2378
platforms:
- platform_agnostic
stages:
- title_hook
- risk_compliance
- editing_packaging
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- 标题
- DIAG-015
- 禁止
- 开头
- 开场
- 封面
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：封面/标题过度承诺或开头未兑现；让标题、开场和核心证据同一主张。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-1F9F6C4A4FC6｜第1阶段：准备与样本研究

```yaml
title_path:
- 32. 小红书0—1、内容生产与新品上市系统
- 32.2 28/30天冷启动的四阶段
- 第1阶段：准备与样本研究
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20677
- 20685
platforms:
- xhs
stages:
- title_hook
- topic_planning
- engagement
content_type: principle
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 小红书
- 冷启动
- 转化
- 笔记
- 栏目
- 标题
- 开头
- 封面
- 商业
- 互动
is_reusable_template: false
```

- 完成账号角色和用户任务定义。
- 采集同赛道不同规模账号，不只看头部。
- 选取近期表现突出、长期稳定和商业转化明显的笔记。
- 拆解标题、封面、开头、信息结构、证据、互动和CTA。
- 建立至少三个栏目原型。
- 准备首批内容，避免边发边临时找题。

## KB-FULL-0428D0B178C4｜32.3 小红书笔记Brief

```yaml
title_path:
- 32. 小红书0—1、内容生产与新品上市系统
- 32.3 小红书笔记Brief
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20710
- 20727
platforms:
- xhs
stages:
- title_hook
- script_copy
- risk_compliance
content_type: checklist
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 小红书
- 笔记
- 业务目标
- 关键词
- 风险
- 版权
- 标题
- 指标
- 开头
- 封面
- 图文
- 商业
- 口播
- 发布
- 互动
is_reusable_template: false
```

| 模块 | 必填内容 |
| --- | --- |
| 任务 | 这篇笔记服务哪个用户阶段和业务目标 |
| 目标用户 | 具体场景、问题、顾虑和搜索表达 |
| 核心结论 | 用户读完必须记住的一句话 |
| 内容类型 | 图文、口播、Vlog、测评、清单、案例、教程 |
| 关键词 | 核心词、长尾词、比较词、场景词 |
| 标题方向 | 明确价值、场景、冲突或结果，不做虚假悬念 |
| 封面方向 | 主体、文字层级、视觉焦点和品牌规范 |
| 结构 | 开头、问题、方法、证据、限制、行动 |
| 证据 | 实测、数据、案例、产品资料、用户反馈及授权 |
| 互动设计 | 具体问题或任务，不机械索赞 |
| 商业信息 | 产品关系、适用人群、限制、价格/活动版本 |
| 风险 | 医疗、功效、金融、未成年人、版权、个人信息 |
| 数据回收 | 发布后记录哪些指标和时间窗 |

## KB-FULL-F2E2DC67DAE6｜第三层：信息

```yaml
title_path:
- 33. 抖音短视频、直播与千川经营系统
- 33.2 短视频质量五层
- 第三层：信息
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20883
- 20890
platforms:
- douyin
stages:
- title_hook
- live_streaming
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 开头
- 直播
- 抖音
is_reusable_template: false
```

- 开头明确用户问题和价值。
- 主体有逻辑，不重复空话。
- 有具体步骤、案例、证据或演示。
- 结论与开头一致。
- 删除与用户任务无关的铺垫。

## KB-FULL-0E682763D841｜SRC｜某微信公众号年度运营总结报告.pptx（3/3）

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.10 公众号/微信广告（5份）
- SRC｜某微信公众号年度运营总结报告.pptx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28049
- 28072
platforms:
- wechat_mp
stages:
- title_hook
- user_research
- paid_growth
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 公众号
- 微信公众号
- 标题
- THANKS
- SRC
- SLIDE
- 需求
- 广告
is_reusable_template: false
```

- [SLIDE 14] 1、推文发送时间可以固定下来。
阅读量在每次发文后的1-3小时之间最多，所以不用纠结那个时间点。
常规用户碎片时间： 一般早中晚，7-9点，12-13点，18点左右和20-22：30点，这4个时段。
（1）晚上的私人时间多一些，可以用碎片时间浏览手机。
（2）避开早高峰和下班高峰，虽然这俩都是好时段，但是如果大家都一起发，就不一定是最佳时段了。
（3）尽量保证差不多时间点进行推送，让用户养成阅读习惯。
2、文章的配图和标题 标题简单明了（关注我们就是为了好工作） 我们的男性用户只高出女性用户11.91%。
当这个女儿当自强的时代，不用刻意突出男性审美需求。
毕竟女性用户达到43.95%。
内容排版大方简洁，时代在进步，五颜六色的闪图已经是过去式，专注品牌，要从细节抓起。
| 个人分析 | 更多资料公众号-文档干货库 微信szaz01
- [SLIDE 15] 3、品牌输出--用户养成 XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX 4、品牌总动员 1个人就是1个品牌 初识XXX，有工作电话、工作微信、工作qq，具备很好的外宣条件，也便于管理。
每条推文出来后，xxxxxxxxxxxxxxx，达到最大化曝光率。
（个人建议，在不影响同事工作的情况下） | 个人分析
- [SLIDE 16] THANKS | 期待11月

## KB-FULL-D47075D43AD9｜SRC｜SOP-数字化运营执行SOP.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.12 项目管理/绩效/排期（17份）
- SRC｜SOP-数字化运营执行SOP.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28327
- 28352
platforms:
- wechat_mp
- wechat_private
stages:
- title_hook
- conversion
- script_copy
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 标题
- 公众号
- 销售
- 朋友圈
- SRC
- SOP-
- SHEET
- 风险
- 检索
- 文案
- 图文
- 咨询
- 发布
is_reusable_template: false
```

- **分类**：项目管理/绩效/排期
- **结构**：工作表：Sheet1
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 数字化运营执行SOP
- 活动基础说明
- 活动目的
- 活动主题
- 任务 | 说明 | 详细内容 | 负责人 | 完成日期 | 是否已完成
- 系统设置（活动开始之前完成，准备时间15天左右）
- 1 | 设置商城秒杀活动商品（商品名称+商品详情图文介绍+商品价格+文案设置） | 拓客引流活动
- 2 | 设置商城活动内容（活动时间，商品数量等）
- 1 | 公众号文章（活动主题，活动价值，品牌介绍，福利说明，活动链接，二维码） | 活动开始前3天左右发布，若有多个公众号可多号同步进行推广
- 2 | 朋友圈海报（标题，副标题，风格，内容，二维码） | 活动开始后每天进行分享
- 4 | 门店海报设计（标题，副标题，风格，内容） | 活动开始前门店就位
- 活动启动之前，以上内容需要准备好，活动启动后，线上推广启动，全员进行推广分享
- 1 | 意向会员跟踪话术-门店销售 | 活动启动后，有意向会员的跟踪
- 2 | 会员咨询跟踪话术-门店销售
- 3 | 订单数据 | 活动基础数据
- 4 | 参与活动数据
- 6 | 活动投入成本 | 成本数据

## KB-XIXI-87A7B79A38F8｜7.2 平台适配表

```yaml
title_path:
- 7. 阶段5：平台选择与账号形态
- 7.2 平台适配表
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 492
- 503
platforms:
- xhs
- douyin
- wechat_channels
- wechat_private
stages:
- title_hook
- editing_packaging
- topic_planning
content_type: platform_rule
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 封面
- 标题
- 视频号
- 小红书
- 关键词
- 风险
- 钩子
- 选题
- 转化
- 私域
- 热点
- 正文
- 抖音
- 开头
- 商业
is_reusable_template: false
```

> 以下是课程逻辑的结构化归纳，平台规则需实时核验。

| 维度 | 抖音 | 小红书 | 视频号 |
|---|---|---|---|
| 主要内容入口 | 推荐流、热点、直播 | 推荐＋搜索＋封面点击 | 社交关系、推荐、直播 |
| 首要包装 | 开头、标题、首屏 | 封面、标题、关键词、正文 | 关系信任、选题、转发价值 |
| 常见优势 | 快速测试和放大 | 长尾搜索与人群表达 | 私域、熟人信任与直播承接 |
| 内容改造 | 强节奏、强钩子、短时高信息 | 封面信息层级、清单、经验感 | 更完整表达、可信度、关系传播 |
| 风险 | 只追播放，转化弱 | 过度商业化、夸张金钱表达 | 内容过慢、缺少转发理由 |

## KB-XIXI-30C97A42FD7B｜7.3 一稿多发不等于原样搬运

```yaml
title_path:
- 7. 阶段5：平台选择与账号形态
- 7.3 一稿多发不等于原样搬运
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 504
- 518
platforms:
- platform_agnostic
stages:
- title_hook
- engagement
- editing_packaging
content_type: guidance
evidence_labels:
- C1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- CTA
- 评论
- 标题
- 文案
- 开头
- 封面
- 字幕
- 互动
is_reusable_template: false
```

跨平台复用时，保持核心观点，重做：

- 标题；
- 封面；
- 开头；
- 时长；
- 画幅；
- 字幕密度；
- 文案；
- 话题；
- CTA；
- 评论区互动问题。

## KB-XIXI-AEED39B04573｜13.3 标题方法 [C1]

```yaml
title_path:
- 13. 阶段11：剪辑、标题、封面与包装
- 13.3 标题方法 [C1]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 944
- 958
platforms:
- platform_agnostic
stages:
- title_hook
- editing_packaging
- topic_planning
content_type: risk_control
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 标题
- C1
- 热点
- 封面
- 包装
- 剪辑
is_reusable_template: false
```

常见元素：

- 名人或行业名人；
- 热点；
- 对比；
- 情绪词；
- 具象故事；
- 反认知；
- 数字；
- 目标人群。

标题可放大冲突，但不得脱离内容真实信息。

## KB-XIXI-09DFE585BFCB｜14.2 发布文案 [C1]

```yaml
title_path:
- 14. 阶段12：发布运营与冷启动
- 14.2 发布文案 [C1]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1008
- 1017
platforms:
- platform_agnostic
stages:
- title_hook
- script_copy
- publishing_distribution
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 文案
- 发布
- 冷启动
- C1
- 钩子
- 评论
- 标题
- 人设
is_reusable_template: false
```

文案不应与标题完全重复。它应承担：

- 补充信息；
- 提出第二个钩子；
- 引导评论；
- 强化人设或场景；
- 提供背景。

## KB-XIXI-9057D54A4867｜自然流优化优先级

```yaml
title_path:
- 15. 阶段13：流量推广系统
- 15.2 自然流增长路径
- 自然流优化优先级
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1073
- 1084
platforms:
- platform_agnostic
stages:
- title_hook
- engagement
- user_research
content_type: platform_rule
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 自然流
- 需求
- 选题
- 评论
- 标题
- 文案
- 开头
- 封面
- 互动
is_reusable_template: false
```

1. 选题是否对应强需求；
2. 封面/首屏是否清晰；
3. 开头三秒是否进入核心；
4. 中段是否有证据、转折和信息增量；
5. 标题是否准确放大；
6. 文案和评论是否促进互动；
7. 主页是否有连续内容可承接。

第5课的经验模型把首屏与前三秒置于极高优先级。该比例不是平台官方算法。

## KB-XIXI-2027069EF229｜22.6 素材衰减

```yaml
title_path:
- 22. 阶段17：投放素材系统
- 22.6 素材衰减
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1858
- 1869
platforms:
- platform_agnostic
stages:
- title_hook
- paid_growth
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 投放
- 开头
is_reusable_template: false
```

当成本持续上升、点击下降、重复触达增加时：

- 保留有效卖点；
- 更换开头；
- 更换故事和案例；
- 更换场景；
- 更换人群表达；
- 拆出短版本；
- 停止无效素材。

## KB-XIXI-620E3E413954｜执行步骤

```yaml
title_path:
- 33. 专题强化三：流量推广的五引擎系统
- 33.1 引擎一：自然推荐流
- 执行步骤
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2892
- 2902
platforms:
- platform_agnostic
stages:
- title_hook
- user_research
- topic_planning
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 需求
- 选题
- 评论
- 标题
- 开头
- 发布
is_reusable_template: false
```

1. 先确定目标人群和内容功能；
2. 用用户原话形成标题和开头；
3. 前三秒给出问题、冲突、结果或反常识；
4. 中段每隔一段产生新信息，避免长铺垫；
5. 用案例、数据、动作或细节提高可信度；
6. 结尾给出清晰但不过度强迫的下一步；
7. 发布后处理评论，补充信息并获取新选题；
8. 主页放置同一需求的连续内容。

## KB-XIXI-11969FDA747D｜诊断顺序

```yaml
title_path:
- 33. 专题强化三：流量推广的五引擎系统
- 33.1 引擎一：自然推荐流
- 诊断顺序
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2903
- 2913
platforms:
- platform_agnostic
stages:
- title_hook
- engagement
- topic_planning
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 账号标签
- 互动
- 选题
- 标题
- 开头
- 封面
- 咨询
- 发布
- 人设
is_reusable_template: false
```

| 现象 | 优先检查 | 下一动作 |
|---|---|---|
| 曝光低 | 账号标签、选题、发布稳定性 | 增加同类测试，不急于大改 |
| 有曝光但点击低 | 封面、首帧、标题 | 重写首屏和视觉层级 |
| 点击尚可但快速流失 | 开头、铺垫、表达密度 | 前置核心，删除寒暄 |
| 完播尚可但互动低 | 情绪、争议、行动空间 | 增加观点、提问和可收藏信息 |
| 高播放低关注 | 人设和主页承接弱 | 强化系列化和关注理由 |
| 高互动低咨询 | 人群或产品连接弱 | 增加案例、边界和承接内容 |

## KB-XIXI-BE74F2F3C860｜33.2 引擎二：搜索与长尾流量

```yaml
title_path:
- 33. 专题强化三：流量推广的五引擎系统
- 33.2 引擎二：搜索与长尾流量
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2914
- 2917
platforms:
- platform_agnostic
stages:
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
- 标题
- 定位
is_reusable_template: false
```

课程虽重点讲平台差异、标题、话题和定位，但这些要素可被工程化为搜索运营。

## KB-XIXI-530E4B59B539｜34.7 第六步：一源多用的拆分流水线

```yaml
title_path:
- 34. 专题强化四：矩阵号从规划到放量的完整实施手册
- 34.7 第六步：一源多用的拆分流水线
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 3289
- 3315
platforms:
- xhs
stages:
- title_hook
- paid_growth
- interview_shooting
content_type: checklist
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 访谈
- 小红书
- CTA
- 矩阵
- 直播
- 痛点
- 标题
- 放量
- 投放
- 开头
- 封面
- 图文
- 人设
is_reusable_template: false
```

以一次60分钟访谈为例：

```text
原始访谈
├─ 主号：1—2条核心观点
├─ 专业号：3—5条步骤/清单
├─ 人设号：1—2条经历或冲突
├─ 案例号：2条案例拆解
├─ 问答号：5—10条短问答
├─ 小红书：2—3篇图文/长文
├─ 直播：1个深讲主题
└─ 投放：2—4条强痛点素材
```

拆分时不能只裁剪时长。每个版本需重新确定：

- 目标人群；
- 内容功能；
- 开头；
- 结构；
- 标题和封面；
- CTA；
- 平台表达；
- 是否需要补拍。

## KB-XIXI-29F5EE871232｜35.3 开头变量库

```yaml
title_path:
- 35. 专题强化五：投放素材生产与测试工厂
- 35.3 开头变量库
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 3526
- 3540
platforms:
- platform_agnostic
stages:
- title_hook
- paid_growth
- automation_workflow
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 开头
- 投放
is_reusable_template: false
```

- 直接点名人群；
- 直接点出问题；
- 反常识判断；
- 结果前置；
- 案例冲突；
- 错误示范；
- 时间或成本损失；
- 提问；
- 对比；
- 现场片段。

Agent选择开头时必须与实际内容兑现一致。

## KB-XIXI-E34C4C0AF1B4｜4.8.2 实操区别

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.8 抖音、视频号与小红书的做号区别
- 4.8.2 实操区别
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4515
- 4529
platforms:
- xhs
- douyin
- wechat_channels
stages:
- title_hook
- script_copy
- editing_packaging
content_type: principle
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 视频号
- 小红书
- 抖音
- 开头
- agent
- 标题
- 封面
- 正文
- 文案
is_reusable_template: false
```

课件列出的流量影响因素如下：

| 平台 | 课程强调的主要因素 |
|---|---|
| 抖音／视频号 | 开头第一眼、开头前几秒、内容价值密度、其他传播因素 |
| 小红书 | 封面＋标题、开头前几秒、内容价值密度、文案与话题等 |

Agent应据此调整工作优先级：

- 抖音／视频号优先检查首帧、前三秒和动态表达；
- 小红书必须同时检查封面、标题、搜索表达、正文和话题；
- 两类平台都要求内容密度，但用户进入内容的入口不同。

## KB-XIXI-C69B506A7517｜4.10.3 精品开头

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.10 如何让爆款不过时：爆款日拱一卒
- 4.10.3 精品开头
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4672
- 4682
platforms:
- platform_agnostic
stages:
- title_hook
content_type: principle
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 开头
- 标题
is_reusable_template: false
```

课件将“精品开头”单独列为爆款结构的重要部分。结合平台差异页面，可以确认课程重点包括：

- 第一眼是否有信息；
- 前几秒是否建立冲突、利益或悬念；
- 用户是否马上知道“这条内容与我有什么关系”；
- 开头与后文是否一致，避免标题和内容脱节。

课件中该部分部分小字无法稳定辨识，因此本稿不做逐字复原。

## KB-XIXI-3E43B51BB9D9｜5.9.2 常见标题元素

```yaml
title_path:
- 五、第2课：拍摄剪辑篇
- 5.9 标题方法
- 5.9.2 常见标题元素
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4997
- 5007
platforms:
- platform_agnostic
stages:
- title_hook
- topic_planning
- interview_shooting
content_type: principle
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 标题
- 热点
- 拍摄
- 剪辑
is_reusable_template: false
```

- 名人、行业名人、热点事件；
- 对比，如5K与15K；
- 情绪词，如救命、撒谎、幸福、痛苦、苦难；
- 具象化，使一个标题本身像一个故事；
- 反认知；
- 数字；
- 目标人群；
- 符号和表情包，适用于人物表现力较弱的内容。

## KB-XIXI-FA98CC381354｜5.9.3 课程案例

```yaml
title_path:
- 五、第2课：拍摄剪辑篇
- 5.9 标题方法
- 5.9.3 课程案例
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5008
- 5013
platforms:
- platform_agnostic
stages:
- title_hook
- risk_compliance
- interview_shooting
content_type: platform_rule
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 标题
- 风险
- 拍摄
- 剪辑
- 人设
is_reusable_template: false
```

- 月薪5K和月薪15K简历的差距；
- 通过现场打印、戴眼镜、场景化讲解强化职业培训老师的人设；
- “夫妻不是拿来睡觉的”等反认知标题仅作为标题机制案例，实际使用时应评估价值观、平台规则和品牌风险。

## KB-XIXI-F0128F8285EC｜6.10.2 借鉴内容

```yaml
title_path:
- 六、第3课：账号定位策划篇
- 6.10 如何借鉴爆款
- 6.10.2 借鉴内容
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5240
- 5251
platforms:
- platform_agnostic
stages:
- title_hook
- engagement
- account_positioning
content_type: risk_control
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 账号定位
- 选题
- 评论
- 脚本
- 标题
- 开头
- 封面
- 定位
- 互动
is_reusable_template: false
```

- 选题机制；
- 开头结构；
- 冲突；
- 标题和封面；
- 信息排列；
- 评论互动；
- 目标人群。

不得直接照搬他人的完整脚本和素材。

## KB-XIXI-560202CD2271｜8.2 播放量的课程经验模型

```yaml
title_path:
- 八、第5课：账号运营与直播
- 8.2 播放量的课程经验模型
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5436
- 5445
platforms:
- douyin
stages:
- title_hook
- publishing_distribution
- script_copy
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 发布时间
- 直播
- 标题
- 文案
- 放量
- 抖音
- 开头
- 发布
is_reusable_template: false
```

课件以抖音为例，给出一个经验性分配：

- 约50%取决于用户第一眼看到的信息，如标题、文案；
- 约30%取决于开头前三秒；
- 其余因素包括发布时间等。

这不是平台公开公式，Agent应把它理解为“首屏与前三秒优先级极高”的内容原则。

## KB-XIXI-DEC6508CB55D｜8.3.1 好文案的作用

```yaml
title_path:
- 八、第5课：账号运营与直播
- 8.3 发布文案
- 8.3.1 好文案的作用
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5448
- 5457
platforms:
- platform_agnostic
stages:
- title_hook
- script_copy
- publishing_distribution
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 文案
- 标题
- 发布
- 钩子
- 评论
- 直播
- 人设
- 互动
is_reusable_template: false
```

同样的视频由不同人发布，数据可能有明显差异。文案应：

- 避免与标题完全重复；
- 补充标题没有说明的信息；
- 引发评论和互动；
- 强化人设或场景；
- 为内容提供第二个钩子。

## KB-XIXI-B6BC2B66A1A6｜9.4 用个人成长故事获客

```yaml
title_path:
- 九、第6课：谈单演练篇
- 9.4 用个人成长故事获客
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5793
- 5808
platforms:
- platform_agnostic
stages:
- title_hook
- business_strategy
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 谈单
- 标题
is_reusable_template: false
```

课程建议制作一篇个人成长故事，结构为：

```text
过去状态 → 关键行动 → 成长变化 → 成功案例 → 核心优势 → 可以解决的问题
```

标题可参考：

```text
我的成功做号经历：从XXX到XXX
```

内容包括个人经历、案例、优势和擅长做号的方法。成长变化能够促进信任，但必须真实。

## KB-XIXI-AB499CD015A4｜15.3 剪辑检查

```yaml
title_path:
- 十五、快速检查清单
- 15.3 剪辑检查
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 6300
- 6310
platforms:
- platform_agnostic
stages:
- title_hook
- editing_packaging
- account_positioning
content_type: checklist
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 标题
- 开头
- 封面
- 剪辑
- 人设
is_reusable_template: false
```

- [ ] 素材已备份；
- [ ] 已完成分级；
- [ ] 单条视频主题明确；
- [ ] 开头三秒有信息；
- [ ] 逻辑顺序完整；
- [ ] 标题符合内容；
- [ ] 封面简洁；
- [ ] 人设、价值和营销平衡。

## KB-XIXI-F99939C041E7｜15.4 运营检查

```yaml
title_path:
- 十五、快速检查清单
- 15.4 运营检查
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 6311
- 6319
platforms:
- wechat_private
stages:
- title_hook
- script_copy
- risk_compliance
content_type: checklist
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 私域
- 标题
- 文案
- 合规
is_reusable_template: false
```

- [ ] 文案未重复标题；
- [ ] 话题与内容相关；
- [ ] 起号期测试预算可控；
- [ ] 私域有明确承接物；
- [ ] 内容通过合规检查；
- [ ] 违规后已确认原因和流量影响。

## KB-XIXI-B70D4F022BB5｜内容模型卡 001｜误区纠正

```yaml
title_path:
- 100类可复用内容模型卡
- 内容模型卡 001｜误区纠正
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 14870
- 14881
platforms:
- platform_agnostic
stages:
- title_hook
- topic_planning
- script_copy
content_type: risk_control
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 开头
- 关键词
- 直播
- 口播
- 发布
- CTA
- B-
- 镜头
- 采访
- 选题
- 转化
- 评论
- 私信
- 禁止
- 矩阵
- 痛点
is_reusable_template: false
```

- **适用目标**：用于拉新、建立专业度、增强信任或承接转化；发布前必须指定唯一主目标。
- **选题公式**：具体人群＋具体场景＋高频问题＋错误代价＋可验证结果。
- **开头模板**：先呈现冲突或结果，再说明对象与边界；禁止用空泛自我介绍拖延进入主题。
- **主体结构**：事实背景→常见错误→原因拆解→正确动作→案例或证据→适用边界。
- **证据要求**：至少使用一个真实经历、数据截图、操作演示、前后对比或用户原话；不能证明的结果不得确定性表达。
- **画面设计**：人物主镜头承担表达，B-roll承担场景和证据，字幕只突出关键词，不重复堆叠整段口播。
- **CTA**：根据内容阶段选择评论、收藏、关注、私信关键词、预约或直播，不同时要求多个动作。
- **变体测试**：可分别测试痛点开头、结果开头、反常识开头；保持主体内容和发布条件尽量一致。
- **失败信号**：点击低说明包装或题目弱；前段掉点说明开头兑现慢；互动浅说明观点缺少立场；咨询错位说明内容与产品脱节。
- **复用方法**：同一母题可改为口播、采访切片、图文清单、直播答疑、案例长文和矩阵账号不同视角。

## KB-DIST-433FC540002B｜四、搜索流量：E-A-T 模型与关键词埋点

```yaml
title_path:
- 新媒体运营关键点
- 小红书：第五代"星云 5.0"
- 四、搜索流量：E-A-T 模型与关键词埋点
source_id: distribution_rules_unverified
source_file: 推流规则(1).md
source_lines:
- 27
- 41
platforms:
- xhs
stages:
- topic_planning
- publishing_distribution
- conversion
content_type: platform_rule
evidence_labels:
- M1
status: verification_required
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 关键词
- 搜索流量
- 小红书
- 转化
- E-A-T
- 笔记
- 痛点
- 正文
- 标题
- 商业
- 分发
is_reusable_template: false
```

- 搜索流量在小红书整体分发中占比近 50%，搜索用户的转化率约为推荐流的 4.1 倍，是商业化价值最高的入口。
- 搜索排序采用 E-A-T 框架：
Expertise（专业性）：垂直领域的深度与连贯性，账号是否长期在一个垂直领域持续输出、有没有"身份感"。
Authoritativeness（权威性）：内容有没有被"更可信的信源"佐证或引用。包括品牌方背书、同领域其他达人转评、站内站外被多次提及。
Trust（可信赖性）：真实客观、能解决具体痛点、无过度营销。
- 笔记搜索流量具体执行：关键词 + 关键词埋点
1. 3层关键词模型（埋点前的框架）
核心词（1-2个）：搜索量最大、竞争最激烈的关键词，例如「美白精华」。
长尾词（3-5个）：搜索量相对较低、竞争较小，但搜索意图更明确、转化率更高的关键词，例如「敏感肌美白精华」「学生党美白精华」。
关联词（5-10个）：与核心词强相关的扩展词，例如「美白成分」「烟酰胺」「377」。
搭配规律：核心词高频出现（5+次），长尾词精准出现（每个2-3次），关联词自然散布（每个1-2次）。
2. 关键词埋点位置
关键词埋点是指将目标关键词自然布局到标题、正文、图片说明、话题等位置，帮助算法理解内容主题，提高搜索匹配度。

## KB-FULL-F29B569BC56D｜6.1 三层内容价值

```yaml
title_path:
- 6. 内容战略：母题、栏目、选题与搜索资产
- 6.1 三层内容价值
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 248
- 255
platforms:
- platform_agnostic
stages:
- topic_planning
- user_research
- conversion
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 冷启动
- 需求
- 选题
- 转化
- 母题
- 栏目
is_reusable_template: false
```

- 信息型：回答“是什么、怎么做”，负责搜索和基础流量。
- 洞察型：提供非共识判断、机制解释、比较与取舍，负责专业权威。
- 叙事型：真实经历、失败、转折、人物和矛盾，负责信任和记忆。

建议初始组合不是固定比例，而是按目标配置：冷启动期增加高需求信息和明确案例；建立权威期增加洞察；转化和长期品牌期持续加入叙事与透明经营。

## KB-FULL-46CBA1705F62｜6.2 内容母题八类

```yaml
title_path:
- 6. 内容战略：母题、栏目、选题与搜索资产
- 6.2 内容母题八类
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 256
- 266
platforms:
- platform_agnostic
stages:
- topic_planning
- engagement
- analytics_review
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 母题
- 选题
- 栏目
- 实验
- 互动
is_reusable_template: false
```

1. 用户问题与误区。
2. 方法与工具。
3. 案例与证据。
4. 过程与幕后。
5. 行业判断与趋势。
6. 产品解释与使用。
7. 人物故事与价值观。
8. 互动、挑战、实验和共创。

## KB-FULL-07A9052A785E｜6.3 栏目设计卡

```yaml
title_path:
- 6. 内容战略：母题、栏目、选题与搜索资产
- 6.3 栏目设计卡
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 267
- 270
platforms:
- platform_agnostic
stages:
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
- 栏目
- CTA
- 选题
- 母题
- 指标
is_reusable_template: false
```

每个栏目必须有：服务人群、用户任务、核心承诺、固定结构、主持人、场景、时长、更新频率、证据来源、CTA、复用方式、成功指标、停止条件。

## KB-FULL-88099EE9AA3C｜6.4 选题来源

```yaml
title_path:
- 6. 内容战略：母题、栏目、选题与搜索资产
- 6.4 选题来源
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 271
- 281
platforms:
- platform_agnostic
stages:
- topic_planning
- engagement
- conversion
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 选题
- 评论
- 销售
- 访谈
- 竞品
- 私信
- 直播
- 热点
- 母题
- 栏目
- 成交
- 实验
- 互动
is_reusable_template: false
```

- 用户访谈原话、评论、私信、客服工单、销售录音、退款原因；
- 平台搜索联想、创作者中心热点和官方数据；
- 竞品高互动内容及评论中的未解问题；
- 产品功能、版本、使用错误和成功路径；
- 行业政策、技术变化、市场事件和季节节点；
- 团队经验、失败、实验、争论和幕后过程；
- 直播高频问题、长停留片段和成交异议；
- 旧内容的更新、反驳、扩展和案例化。

## KB-FULL-3CF5DBEB80AC｜6.5 选题评分模型

```yaml
title_path:
- 6. 内容战略：母题、栏目、选题与搜索资产
- 6.5 选题评分模型
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 282
- 287
platforms:
- platform_agnostic
stages:
- topic_planning
- risk_compliance
- user_research
content_type: metric
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 风险
- 需求
- 选题
- 转化
- 关键词
- 隐私
- 版权
- 热点
- 母题
- 栏目
- 发布
is_reusable_template: false
```

每项0—5分：需求强度、业务相关性、证据充足度、差异化、可视化、人物张力、时效性、搜索价值、转化潜力、生产成本。设置护栏：事实风险、专业风险、隐私版权、品牌风险。一旦护栏为红色，不能因为流量潜力高而发布。

总分只是排序工具。热点类内容提高时效权重，搜索类提高长期需求和关键词权重，转化类提高证据与业务相关性，品牌类提高叙事与差异化。

## KB-FULL-4409B0627DFD｜6.6 关键词地图

```yaml
title_path:
- 6. 内容战略：母题、栏目、选题与搜索资产
- 6.6 关键词地图
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 288
- 299
platforms:
- platform_agnostic
stages:
- topic_planning
- title_hook
- script_copy
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 关键词
- 风险
- 选题
- 评论
- 社群
- 母题
- 栏目
- 标题
- 字幕
- 口播
is_reusable_template: false
```

按用户生命周期建立关键词：

- 问题发现：为什么、怎么办、原因、症状、避坑。
- 方案比较：哪个、区别、对比、值不值、价格、适合谁。
- 购买决策：案例、效果、流程、多久、风险、售后。
- 使用交付：教程、步骤、故障、最佳实践、进阶。
- 复购推荐：升级、组合、长期、社群、会员、推荐。

关键词不能机械堆砌，要自然出现在标题、口播、字幕、画面文字、描述与评论答疑中，并保证内容真正满足查询意图。

## KB-FULL-622B48C7F0C1｜9.2 冷启动不是“养号”

```yaml
title_path:
- 9. 发布、冷启动与账号运营
- 9.2 冷启动不是“养号”
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 402
- 413
platforms:
- wechat_private
stages:
- topic_planning
- title_hook
- publishing_distribution
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- 冷启动
- 发布
- 选题
- 线索
- 私域
- 禁止
- 矩阵
- 直播
- 栏目
- 标题
- 开头
- 定位
- 复盘
- 包装
- 互动
is_reusable_template: false
```

冷启动的任务是让平台和真实用户通过连续内容理解账号主题，并让团队验证内容—人群—业务匹配。推荐流程：

- 第0周：完成定位、包装、20个选题、5—10条库存、数据和承接测试。
- 第1—2周：发布多个内容角度和结构，保持主题稳定，测试开头、时长、证据和呈现。
- 第3—4周：围绕高质量互动和有效线索复制“问题机制”，不是照抄标题。
- 第2个月：形成2—3个稳定栏目，建立直播或私域承接，测试矩阵前置条件。
- 第3个月：按内容生命周期复用、更新和扩大，形成周/月复盘。

不以刷同类视频、随机点赞、机械关注等“养号动作”替代内容验证。禁止批量买粉、买量或搬运。

## KB-FULL-3740B39516BE｜13.2 开群前九项

```yaml
title_path:
- 13. 社群运营系统
- 13.2 开群前九项
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 551
- 554
platforms:
- platform_agnostic
stages:
- topic_planning
- private_domain_crm
- asset_management
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 内容排期
- 社群
- 归档
is_reusable_template: false
```

目标、适合人群、不适合人群、周期、价值、规则、管理员、内容排期、退出/归档方式。若无法说明“群结束后用户得到什么”，不应开群。

## KB-FULL-0515AB0CA6E0｜16.2 矩阵分工

```yaml
title_path:
- 16. 矩阵号与内容资产复用
- 16.2 矩阵分工
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 642
- 645
platforms:
- platform_agnostic
stages:
- topic_planning
- matrix_scaling
- asset_management
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- 资产复用
- 矩阵
- 内容资产
- 关键词
- 禁止
- 栏目
- 指标
- 封面
- 发布
is_reusable_template: false
```

按用户、场景、内容功能、人物、地区、产品或渠道分工。每个账号有独立的一页纸、栏目、关键词和成功指标。禁止同一视频简单改封面批量发布，也不使用搬运去水印。

## KB-FULL-FAEB472E5A08｜SOP-015｜栏目孵化

```yaml
title_path:
- 20. 一百套可执行SOP卡
- SOP-015｜栏目孵化
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 982
- 996
platforms:
- platform_agnostic
stages:
- topic_planning
- risk_compliance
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
- 栏目
- 风险
- 指标
- 母题
- SOP-015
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
| 触发条件 | 母题确认 |
| 必要输入 | 母题、生产能力 |
| 执行步骤 | 为每个栏目定义结构、人物、场景、频率、指标；先做3—5条试播 |
| 交付物 | 栏目卡、试播计划 |
| 主要指标 | 栏目稳定性 |
| 关键风险 | 栏目太多、资源不匹配 |
| 人工闸门 | 涉及定位、价格、事实、专业风险、版权、隐私、发布、退款或危机时由对应负责人批准 |
| 知识标签 | E1；若引用旧模板字段则同时标F1/H1；当前规则检索O1 |

**执行验收**：任务必须在项目系统中创建唯一ID；输入附件齐全；步骤完成有证据；交付物进入指定数据库；指标口径可计算；风险项有处理记录；下一负责人和截止时间明确。若“栏目太多、资源不匹配”发生，立即暂停自动推进并升级。

## KB-FULL-025E324C5DF2｜DIAG-019｜矩阵账号互相重复

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-019｜矩阵账号互相重复
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2400
- 2406
platforms:
- platform_agnostic
stages:
- topic_planning
- risk_compliance
- matrix_scaling
content_type: risk_control
evidence_labels:
- F1
status: blocked_reference
time_sensitive: false
requires_verification: false
risk_level: critical
keywords:
- DIAG-019
- 选题
- 禁止
- 矩阵
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：角色和选题分工不清、一源多用变成复制；建立母素材关系和去重检查。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-2A84ACDB91A0｜DIAG-036｜热点内容伤害品牌

```yaml
title_path:
- 21. 四十类异常诊断与纠偏
- DIAG-036｜热点内容伤害品牌
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2519
- 2525
platforms:
- platform_agnostic
stages:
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
- 热点
- DIAG-036
- 禁止
is_reusable_template: false
```

**诊断顺序**：先验证数据与系统是否正常，再检查人群和业务匹配，然后检查内容结构、承接和组织，最后才讨论平台波动。
**处理建议**：热点与用户、价值和证据无关；建立热点资格判断，宁可不追。
**禁止动作**：刷量、删数据、伪造原因、未经验证大规模改动。
**回写要求**：记录症状、时间、影响范围、证据、根因、动作、负责人、结果和是否形成新规则。

## KB-FULL-D8A3C4559372｜选题卡

```yaml
title_path:
- 22. 核心表单、字段与数据字典
- 选题卡
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2574
- 2579
platforms:
- platform_agnostic
stages:
- topic_planning
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 选题
is_reusable_template: false
```

字段：`topic_id`, `source_signal`, `audience`, `lifecycle_stage`, `question`, `thesis`, `evidence_ids`, `format`, `hook`, `cta`, `score`, `risk`, `owner`, `status`。

填写规则：每个字段有定义和数据类型；不得用“其他”“差不多”“看情况”替代关键信息；涉及用户、事实、价格、授权和平台ID时保留原始证据；状态和负责人不能为空；过期字段设置复核日期。

## KB-FULL-C289D975224A｜23. 0—180天实施路线图

```yaml
title_path:
- 23. 0—180天实施路线图
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 2658
- 2671
platforms:
- wechat_private
stages:
- topic_planning
- automation_workflow
- analytics_review
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: high
keywords:
- 矩阵
- 直播
- 自动化
- 定位
- agent
- 选题
- 评论
- 私域
- 私信
- 栏目
- 指标
- 复盘
- 发布
- 切片
- 关键词
- rag
is_reusable_template: false
```

| 阶段 | 重点 | 交付 | 闸门 |
| --- | --- | --- | --- |
| 第0—7天 | 审计与立项 | 盘点账号、产品、用户、素材、数据、权限和风险；完成项目一页纸、指标树、承诺白名单。 | 若产品无法交付或无负责人，暂停内容生产。 |
| 第8—14天 | 研究与定位 | 完成用户访谈、竞品审计、定位工作坊、账号包装、20个选题和内容母题。 | 定位需通过用户理解和选题可持续测试。 |
| 第15—30天 | 内容试播 | 制作5—10条库存，发布多结构样本，建立数据、评论、私信和复盘流程。 | 不追求固定爆款阈值；看人群和机制。 |
| 第31—45天 | 栏目验证 | 集中2—3个栏目，改进开头、证据、镜头、CTA；建设关键词和FAQ。 | 低质量重复不计入稳定产能。 |
| 第46—60天 | 承接闭环 | 打通评论、私信、企微、线索、销售和交付；测试一次直播或小型活动。 | 无同意不导入私域。 |
| 第61—90天 | 放大与资产化 | 一源多用、直播切片、旧内容更新、数据实验、周/月复盘；评估矩阵。 | 主号未验证不扩矩阵。 |
| 第91—120天 | 私域与直播成熟 | 稳定直播节奏、社群与客户生命周期；建立售后、复购和用户共创。 | 退款与投诉进入护栏指标。 |
| 第121—150天 | 矩阵与自动化 | 按角色开矩阵，接官方接口或人工确认发布；自动采集、分类、草拟和告警。 | 所有自动化有日志、幂等、重试、闸门和回滚。 |
| 第151—180天 | RAG与组织治理 | 知识切片、Agent角色、评测集、规则更新、KPI/OKR、权限、版权和危机演练。 | 无法解释来源的知识不得上线。 |

## KB-FULL-3BA47F4A29B3｜9. WF-004｜选题生成与评分

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 9. WF-004｜选题生成与评分
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3730
- 3737
platforms:
- platform_agnostic
stages:
- topic_planning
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
- 选题
- agent
- 用户画像
- 业务目标
- 自动化
- 工作流
- WF-004
- VOC
- 母题
is_reusable_template: false
```

**业务目标：**把信号、VOC、品牌资产、产品目标和历史数据转成可生产的优先选题。

**触发器：**每日选题池更新；周策划会前。

**输入对象：**信号；用户画像；内容母题；产品目标；历史表现；证据库。

## KB-FULL-FCFACB79BAEF｜9.1 逐步实施

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 9.1 逐步实施
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3738
- 3750
platforms:
- platform_agnostic
stages:
- topic_planning
- risk_compliance
- automation_workflow
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 选题
- agent
- 风险
- 自动化
- 工作流
- 销售
- 禁止
- 标题
- 发布
is_reusable_template: false
```

1. 为每个信号匹配目标用户和内容目标。
2. 生成不超过5个不同机制的选题，而非同义标题。
3. 检查是否有真实经历、数据、案例或官方证据。
4. 评估时效性、用户价值、品牌匹配、差异化、生产成本和风险。
5. 与近90天已发布选题做语义去重。
6. 为选题指定内容层次：信息、洞察或叙事。
7. 绑定产品或下一步动作，但禁止强行销售。
8. 计算优先级并解释每项分数。
9. 低证据高风险选题进入待研究队列。
10. 输出策划会候选清单。

## KB-FULL-548A1F3D5207｜12. WF-007｜长内容母稿生成

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 12. WF-007｜长内容母稿生成
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3929
- 3936
platforms:
- platform_agnostic
stages:
- topic_planning
- automation_workflow
- account_positioning
content_type: sop
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 品牌声音
- 选题
- agent
- 业务目标
- 自动化
- 工作流
- WF-007
is_reusable_template: false
```

**业务目标：**基于已批准选题和证据，生成有个人洞察、可追溯事实和品牌声音的母稿。

**触发器：**选题批准且证据齐备。

**输入对象：**选题卡；品牌声音；证据；人物素材；产品连接；禁用表达。

## KB-FULL-DF9FE6EA2F78｜13. WF-008｜短视频脚本与镜头单生成

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 13. WF-008｜短视频脚本与镜头单生成
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 3995
- 4002
platforms:
- platform_agnostic
stages:
- topic_planning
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
- 选题
- agent
- 业务目标
- 自动化
- 工作流
- WF-008
- 镜头
- 脚本
is_reusable_template: false
```

**业务目标：**将选题和素材转成能拍、能剪、能验证的短视频任务单。

**触发器：**短视频选题批准。

**输入对象：**选题；目标时长；平台；人物表达能力；现有素材；场景资源。

## KB-FULL-897BABC0AC8D｜37.4 A-03｜选题Agent

```yaml
title_path:
- 27. 自动化运营与Agent工作流扩展
- 37.4 A-03｜选题Agent
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 5913
- 5922
platforms:
- platform_agnostic
stages:
- topic_planning
- automation_workflow
content_type: metric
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
- A-03
- 母题
is_reusable_template: false
```

**使命：**生成和评分选题，解释证据、目标、差异和成本。

**输入：**信号；画像；母题；产品；历史。

**输出：**选题卡；评分；证据缺口。

**边界：**只能推荐不能批准；避免重复。

## KB-FULL-4A691FB366EE｜第3阶段：栏目收敛

```yaml
title_path:
- 32. 小红书0—1、内容生产与新品上市系统
- 32.2 28/30天冷启动的四阶段
- 第3阶段：栏目收敛
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20694
- 20701
platforms:
- xhs
stages:
- topic_planning
- title_hook
- editing_packaging
content_type: template
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 栏目
- 小红书
- 冷启动
- 选题
- 线索
- 笔记
- 标题
- 封面
is_reusable_template: false
```

- 识别能稳定产生收藏、搜索、关注或线索的内容机制。
- 将高表现内容拆成选题、标题、封面、证据和结构变量。
- 建立栏目模板，但不复制原文。
- 减少低相关泛流量。
- 建立内容系列和跨笔记链接关系。

## KB-FULL-76656682E43A｜32.5 竞品拆解的五层

```yaml
title_path:
- 32. 小红书0—1、内容生产与新品上市系统
- 32.5 竞品拆解的五层
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20791
- 20800
platforms:
- xhs
stages:
- topic_planning
- title_hook
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 商业
- 小红书
- 关键词
- 风险
- 选题
- 评论
- 竞品
- 禁止
- 直播
- 母题
- 标题
- 开头
- 封面
- 定位
- 互动
is_reusable_template: false
```

1. 账号层：定位、角色、受众、主页和商业路径。
2. 选题层：用户问题、母题、关键词、时效和场景。
3. 内容层：标题、封面、开头、信息密度、证据、互动。
4. 运营层：频率、系列、评论、搜索、直播和店铺。
5. 商业层：产品、价格、客单、承接、用户反馈和风险。

禁止只记录点赞和收藏；必须解释“为什么这条内容在该账号、该时点、该用户群中成立”。

## KB-FULL-DB6793CBE22A｜第4—6天：定位与栏目

```yaml
title_path:
- 33. 抖音短视频、直播与千川经营系统
- 33.1 15天启动框架
- 第4—6天：定位与栏目
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 20834
- 20841
platforms:
- douyin
stages:
- topic_planning
- interview_shooting
- script_copy
content_type: guidance
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 栏目
- 镜头
- 选题
- 访谈
- 直播
- 抖音
- 定位
- 口播
is_reusable_template: false
```

- 确定垂直内容、泛相关内容和人格内容的边界。
- 设计口播、访谈、剧情、Vlog或演示形式。
- 确定场景、服装、镜头和声音标准。
- 形成首批栏目和选题池。
- 完成事实白名单和禁用承诺。

## KB-FULL-D7DE732CC658｜40. 公众号、月报与年度内容经营

```yaml
title_path:
- 40. 公众号、月报与年度内容经营
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21646
- 21660
platforms:
- wechat_mp
stages:
- topic_planning
- script_copy
- publishing_distribution
content_type: case
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 公众号
- 转化
- 栏目
- 实验
- 图文
- 商业
- 发布
is_reusable_template: false
```

PPT案例体现了月度总结需要同时看用户增长、图文表现、阅读来源和内容问题。新的月报结构：

1. 经营摘要
2. 用户净增长和来源
3. 内容发布和质量
4. 单篇与栏目表现
5. 阅读、分享、关注和转化
6. 用户流失和取消关注原因
7. 渠道和活动贡献
8. 商业结果
9. 问题和异常
10. 下月实验和资源

## KB-FULL-D3586F2D1A22｜SUP-011｜小红书账号启动前七表

```yaml
title_path:
- 42. 增补材料衍生的50套高颗粒度SOP卡
- SUP-011｜小红书账号启动前七表
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 21997
- 22018
platforms:
- xhs
stages:
- topic_planning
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
- 小红书
- agent
- 风险
- 栏目
- 关键词
- SUP-011
- IP
- 私信
- 母题
- 标题
- 指标
- 归因
- 审核
- 定位
- 商业
is_reusable_template: false
```

- **知识域**：小红书
- **触发条件**：新号、重启或品牌新品账号。
- **必要输入**：业务、用户、产品、账号和现有素材。
- **执行步骤**：

1. 完成账号任务表，明确品牌/IP/产品/搜索/案例角色。
2. 完成用户问题表和关键词地图。
3. 采集头部、中腰部、新号和商业化账号。
4. 建立内容母题与栏目，不把爆款标题当栏目。
5. 定义视觉规范和素材产能。
6. 检查主页、私信、店铺、客服和归因。
7. 准备首批内容并完成风险审核。

- **交付物**：七张启动表、首月排期、首批Brief。
- **指标**：启动输入完整率、首批按时率、定位一致性。
- **关键风险**：资料不齐直接发；同时测试多个赛道；只看点赞。
- **来源**：【新媒体运营】小红书IP账号运营表格.xlsx；个人小红书运营全流程表格.xlsx
- **Agent执行要求**：输出时必须附项目、平台、用户阶段、负责人、截止时间、数据口径、人工闸门和回写位置；未取得必要输入时不得自行补造。

## KB-FULL-00B263CB3C8F｜SUP-012｜小红书对标账号四周采样

```yaml
title_path:
- 42. 增补材料衍生的50套高颗粒度SOP卡
- SUP-012｜小红书对标账号四周采样
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 22019
- 22040
platforms:
- xhs
stages:
- topic_planning
- analytics_review
- risk_compliance
content_type: risk_control
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 小红书
- 实验
- 关键词
- agent
- 风险
- 栏目
- 商业
- 发布时间
- SUP-012
- 评论
- 热点
- 标题
- 指标
- 投放
- 封面
- 定位
is_reusable_template: false
```

- **知识域**：小红书
- **触发条件**：定位、月度策略或栏目优化。
- **必要输入**：对标清单、采样周期、目标关键词。
- **执行步骤**：

1. 按账号角色和规模分层采样。
2. 每个账号至少记录近期、长期稳定和商业内容。
3. 记录标题、封面、关键词、结构、证据、评论和CTA。
4. 标注内容发布时间和搜索/热点环境。
5. 分析栏目稳定性、用户关系和商业路径。
6. 提炼机制与不可复制资源。
7. 形成机会、风险和实验假设。

- **交付物**：对标数据库、机制卡、实验列表。
- **指标**：样本覆盖、可验证机制数、实验命中率。
- **关键风险**：复制原文；只采爆款；忽略账号历史和投放。
- **来源**：2025版本对标账号研究拆解表.xlsx；小红书对标账号拆解模板.xlsx
- **Agent执行要求**：输出时必须附项目、平台、用户阶段、负责人、截止时间、数据口径、人工闸门和回写位置；未取得必要输入时不得自行补造。

## KB-FULL-80E3E41C02EF｜SUP-017｜小红书月度选题排期

```yaml
title_path:
- 42. 增补材料衍生的50套高颗粒度SOP卡
- SUP-017｜小红书月度选题排期
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 22129
- 22150
platforms:
- xhs
stages:
- topic_planning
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
- 小红书
- 选题
- 关键词
- agent
- 栏目
- 发布时间
- 发布
- SUP-017
- 风险
- 热点
- 指标
- 审核
- 复盘
is_reusable_template: false
```

- **知识域**：小红书
- **触发条件**：月度策划。
- **必要输入**：用户问题、关键词、上月数据、产品和营销节点。
- **执行步骤**：

1. 先确定月度业务主题和用户阶段。
2. 从常青搜索、用户问答、案例、行业和节点选题。
3. 按内容层次和栏目分配，不让营销节点占满。
4. 为每条写Brief、负责人、素材、审核和发布时间。
5. 预留20%容量处理新问题和热点。
6. 周度滚动调整，但保留变更原因。
7. 月底按机制而非单条复盘。

- **交付物**：月排期、产能表、周滚动清单。
- **指标**：按时率、栏目平衡、关键词覆盖、复用率、业务贡献。
- **关键风险**：把日历当选题；每天机械发布；无产能评估。
- **来源**：2025小红书选题排期表-.xlsx；2025小红书选题排期表
- **Agent执行要求**：输出时必须附项目、平台、用户阶段、负责人、截止时间、数据口径、人工闸门和回写位置；未取得必要输入时不得自行补造。

## KB-FULL-700D7182E3B2｜SRC｜2025小红书选题排期表-.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.2 小红书（22份）
- SRC｜2025小红书选题排期表-.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23091
- 23116
platforms:
- xhs
stages:
- topic_planning
- script_copy
- engagement
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 小红书
- 笔记
- 关键词
- 选题
- 评论
- 成交
- 图文
- SRC
- SHEET
- 风险
- 脚本
- 检索
- 文案
is_reusable_template: false
```

- **分类**：小红书、项目管理/绩效/排期、内容/文案/脚本
- **结构**：工作表：范例（可删）；1月；2月；3月；4月；5月；6月；7月；8月；9月；10月；11月；12月
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]范例（可删）
- 小红书选题排期表【范例】
- 【商笔每周目标】可根据每周运营目标自行更改 1、基础目标： · 挂不同商品的图文商笔 3篇 · 挂不同商品的视频商笔 3篇 · 新发商笔的累计评论数 ≥ 15 2、挑战目标： 商品笔记成交额达到10000 --- 本月营销关键节点:元旦、小寒、除夕&春节、大寒 营销关键词:跨年、春运、蛇年、团圆、年货市集
- 时间 | 周三（1.1） | 周四（1.2） | 周五（1.3） | 周六（1.4） | 周日（1.5） | 笔记总量 | 22篇
- [SHEET]1月
- 【商笔每周目标】可根据每周运营目标自行更改 1、基础目标： · 挂不同商品的图文商笔 5篇 · 挂不同商品的视频商笔 5篇 · 新发商笔的累计评论数 ≥ 15 2、挑战目标： 商品笔记成交额达到10000 --- 本月营销关键节点:元旦、小寒、除夕&春节、大寒 营销关键词:跨年、春运、蛇年、团圆、年货市集
- 周期 | 1月第1周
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

## KB-FULL-D756C1ACF28E｜SRC｜个人小红书运营全流程表格.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.2 小红书（22份）
- SRC｜个人小红书运营全流程表格.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23235
- 23260
platforms:
- xhs
stages:
- topic_planning
- account_positioning
- publishing_distribution
content_type: source_index
evidence_labels:
- F1
status: blocked_reference
time_sensitive: true
requires_verification: true
risk_level: critical
keywords:
- 小红书
- 选题
- 笔记
- 发布
- 人设
- 账号定位
- 热点
- 广告
- 定位
- 发布时间
- 冷启动
- 关键词
- SRC
- SHEET
- 风险
- 评论
is_reusable_template: false
```

- **分类**：小红书
- **结构**：工作表：Sheet1
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 个人小红书运营全流程表格
- 环节 | 核心目标 | 具体操作步骤 | 工具/技巧 | 避坑指南
- 账号定位 | 找到差异化人设 | 1.用“兴趣+技能+资源”公式定位(如“体制内 | 工具：千瓜数据查赛道竞争度 | 避免盲目追热点赛道 (如美妆),选择可 持续输出的领域
- 2.拆解5个同类博主，记录其内容缺口 | 技巧：用ChatGPT生成人设关键词树
- 内容生产 | 稳定产出爆款选题 | 1.建立选题库： | 工具： | 拒绝搬运!真人出镜 率>60%更易获推荐； 视频时长控制在60秒 内
- 2.每周日批量拍摄3条素材，剪辑备用 | 口播文案用“提词器"APP避免忘词
- 3.用手机制作“三段式 内容”:封面痛点+过
- 发布时间 | 抓住流量高峰 | 1.固定更新时段(每周二/四/六晚8点) | 工具： | 避免深夜发笔记(23 点后流量下降50%)
- 2.热点内容提前1小时发(如“周杰伦演唱会” | -小红书创作中心“定 时发布”
- 3.发布后30分钟内自主评论3条(引导互 | 技巧：
- 节日前3天发相关选题
- 流量撬动 | 低成本获取曝光 | 1.新号冷启动： | 工具： | 严禁刷数据!新号单 日点赞超过300易被限 流
- -带“新手博主”标签 | 技巧：
- 粉丝运营 | 培养高粘性用户 | 1.设置“暗号互动”: | 工具： | 避免私信发链接!导 流到微信需用“ ”等符号替代
- 3.打造个人符号： | 置顶3条不同内容笔记(人设+干货+爆款)
- 变现路径 | 多维度实现收益 | 1.接广报价公式：粉 丝数×0.8~1.2元 | 工具： | 广告比例≤20%(每5 篇笔记1篇广告);禁 用“最低价”“第一”等极 限词
- 3.直播挂“小红书店铺” 带货(需1000粉) | 技巧：

## KB-FULL-5D7DD267EDBA｜SRC｜小红书30天0 - 1起号SOP表格.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.2 小红书（22份）
- SRC｜小红书30天0 - 1起号SOP表格.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23285
- 23310
platforms:
- xhs
stages:
- topic_planning
- account_positioning
- publishing_distribution
content_type: source_index
evidence_labels:
- F1
status: blocked_reference
time_sensitive: true
requires_verification: true
risk_level: critical
keywords:
- 笔记
- 选题
- 小红书
- 互动
- 点击率
- 发布
- 人设
- 账号定位
- 痛点
- 用户画像
- 广告
- 封面
- 发布时间
- 内容排期
- 自然流
- 完播率
is_reusable_template: false
```

- **分类**：小红书、项目管理/绩效/排期
- **结构**：工作表：Sheet1
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 小 红 书 3 0 天 0 - 1 起 号 S O P 表 格
- 阶段 | 时间 | 核心目标 | 具体行动步骤 | 注意事项
- 账号定位 | 第1天 | 明确账号方向和人设 | 1.确定内容领域(美妆、穿搭、知识等) | 避免领域过于宽泛，需垂直细分； 人设需真实、有辨识度
- 2.分析目标用户画像(年龄、性别、痛点)
- 3.设计账号人设(身份、语言风格、记忆点)
- 基础设置 | 第1天 | 完善账号信息，提高可信度 | 1.设置昵称(简单易记+领域关键词) | 昵称避免生僻字，简介需直接说明 “你能提供什么”
- 内容规划 | 第1-3天 | 制定内容方向及选题库 | 1.对标同类优质账号，分析爆款笔记 | 选题需结合用户痛点和热点，封面 风格需统一
- 2.建立选题库(至少20个选题)
- 3.规划内容形式(图文/视频/合集)
- 冷启动期 | 第3-7天 | 发布内容，积累基础流量 | 1.首周发布3-5篇笔记(测试不同选题) | 前5篇笔记决定账号流量权重；避 免直接发广告或搬运内容
- 3.笔记发布时间：早8-10点、午12-14点、晚18-22点
- 4.小范围推广(好友互动/社群分享)
- 数据优化 | 第7-14天 | 分析数据，调整内容策略 | 1.监测笔记数据(点击率、互动率、完播率) | 点击率低→优化封面标题；互动率 低→加强内容干货或情绪共鸣
- 2.筛选高互动选题，重复优化
- 增长期 | 第14-30天 | 快速涨粉，提升账号权重 | 1.保持更新频率(每周3-5篇) | 优先优化自然流量高的笔记再投 流，避免频繁删改笔记
- 长期运营 | 第30天+ | 稳定流量，商业化变现 | 1.建立内容排期表 | 广告比例不超过20%,导流需隐 蔽，避免违规
- 4.定期复盘数据，迭代内容

## KB-FULL-27FD8CC638DC｜SRC｜xxx手机公司抖音运营筹划表格.pdf

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜xxx手机公司抖音运营筹划表格.pdf
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23622
- 23647
platforms:
- douyin
stages:
- topic_planning
- engagement
- account_positioning
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 选题
- 抖音
- 评论率
- 评论
- 用户画像
- 推荐机制
- 定位
- 互动
- 关键词
- W3104565491
- SRC
- 风险
- 需求
- 检索
- 标题
- 指标
is_reusable_template: false
```

- **分类**：抖音短视频
- **结构**：PDF页数：2；可抽取文本字符：3353
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- 鲁科手机短视频平台运营策略表
- 作者：付伟鑫 学习短视频加微信：W3104565491
- 公司业务 产品或服务关键词 公司主要业务服务是：手机专买店，手机维修店
- 用户画像
- 用户年龄地域
- 后期做营销活动的时候可以专门针对年轻人群入群去做，输出内容也可以多针对年轻人群去输出
- 没有必要买那么好的，那么家长不仅要满足孩子的需求，还要满足自己的要求 那么咱们就可以选题创作内容：适合学生党百元机........
- 年轻人(男）：他们用手机的标准就是实用，那么咱们就可以找一个切入点，讲解咱们店里面的各个品牌手机的试用技巧，例如选题创作内容：iphone省电小技巧
- 年轻人(女）：他们选择手机的标准就是拍照美颜，那么咱们就找一个切入点，讲解拍照技巧例如选题创作内容：如何用手机拍好创意夜景， 6个拍照小技巧，
- 内容定位-常规选题规划
- 1，前期没有养号 2，内容定位不清楚 3，人设没有做好 4，标题封面太乱了 5，没有引导用户关注点赞 6，发作品的频率 7，带有其他的logo
- 在进行内容输出，积攒一定用户之后，产品在抖音有一定知名度，通过在抖音中注册的多个账号，进行剧情剧或者生活仪式感的视
- 频内容进行输出，输出之后，利用用第一批种子用户，让公司的人先进行点赞，得到抖音首次基础推荐的多推荐量，之后，用Dou+进行改好内容的推送上热门推荐一段时间之后，用其它账号进行跟风拍，再利用
- 在不同的短视频平台进行内容分发，了解各个平台的推荐机制，以及用户涉及范围和用户群体特征，进行用户特征进行分析，该平台用户对我们的公司产品是
- 否感兴趣，感兴趣的人群占比大概是多少，感兴趣的内容是哪一方面，用什么样的形式进行输出，哪个时间段我们的用户群体会进行该平台的使用。了解这些
- 互动数据 关注评论留言区，用户的兴趣点，以及用户们讨论的点记录入选题库，后期进行分析整合，进行内容选题，以及在粉丝群发起投票或者话题，与用户进行互动讨论，增加用户粘性，提升用户活跃度。
- 进行数据收集之后，分析数据，如本周或者本月的粉丝增长量，作品平均点赞率，平均评论率，当本周粉丝增长率与上周相增长率比较而言，如果说增长率增加了，那后期只需要继续现状输出内容，进行用户维
- 关联指标 进行数据收集之后，对数据进行分析，计算出点赞率，评论率，转发率，与自谦数据进行对比，时刻观测数据，非常规点要进行分析，内容及时优化，输出。

## KB-FULL-0D659B3D2382｜SRC｜xxx珠宝公司抖音运营策略表.xls

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜xxx珠宝公司抖音运营策略表.xls
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23674
- 23699
platforms:
- douyin
- wechat_mp
- wechat_private
stages:
- topic_planning
- account_positioning
- engagement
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
- 热点
- 微信公众号
- 选题
- 账号定位
- 私信
- 数据分析
- 放量
- 回复
- 微信群
- 关键词
- 公众号
- SRC
- SHEET
- DOU
is_reusable_template: false
```

- **分类**：抖音短视频
- **结构**：工作表：Sheet1；Sheet2；Sheet3
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 北京XX珠宝短视频平台运营策略表
- 产品定位 | 公司产品分析总结 | 本公司主要包含戒指，项链，耳饰，手链/手镯等
- 产品特色分析 | 产品特色包括情侣戒，潮流项链，潮人个性耳钉等
- 产品或服务关键词 | 潮流首饰、珠宝，纯天然月光石，纯银，舒适度强等
- 用户分析 | 用户基本属性 | 18-25岁的情侣、适婚年龄段的年轻人，女性占比较大，男性占比较少。用户人群大多分布在一二线城市居多，三四线城市较少
- 用户喜好分析 | 1.喜欢追求自身完美或者对于感情很重视 2.想通过一些潮流珠宝首饰获取另一半的喜爱
- 用户状态分析 | 1.平时是一个有秩序的人 2.对于珠宝首饰有很好的审美观 3.消费能力较强 4.男生（平时喜欢给女朋友一些惊喜，或者当做生日礼物）
- 用户触点分析 | PC端，微信小程序，微信公众号，微信小程序，天猫商城 ，淘宝商城。后期通过运营手段可以在（微信群，抖音商品橱窗，抖音小程序，）
- 账号定位 | 内容输出的方式 | 1.公司可以打造一个个人IP，以情感剧情类的形式输出内容如：男孩看到女孩添加购物车很久的一瓶香水，但是这瓶香水很贵，男孩为了想给女孩买这瓶香水，不惜兼职送了一个月的外卖，女孩无意间从超市出来发现男孩在送外卖，两个人见面吵架，吵架的过程中女孩看到男孩买的正式自己心目已久却舍不得买的香水，女孩被男孩这种方式的爱感动”。试戴公司产品，在下面商品橱窗加上视频中的XX。（产品植入） 2.热门影视截取片段+语音配音或者情感文章中经典语录
- 内容定位-常规选题规划 | 选题方向：情感类（情侣在交往中遇到的问题，或者喜欢很久的女孩子怎么样表白）
- 内容定位-热点内容及固定热点内容输出规划 | 1.各大节日，例如情人节，推荐公司销量较高的产品，可在视频推荐 2.公司周年庆或者新产品系列设计出来，在官方账号以公司总监的名义给大家介绍新产品 3.蹭热点：如卡点视频，个人IP可以在公司拍一些生活照，通过后期剪辑进行制作卡点视频
- 内容定位-系列专题拆分 | 1.公司其他产品如：微汀真爱情侣戒指（其他账号可直接植入产品） 2.每一个作品最后可以加上：下载我们的APP，你更方便
- DOU+ | 前期可投DOU+，选择公司目标用户，目的是为了更精确的引来意向用户，并且快速吸粉（必须是优质的内容）
- 用户管理 | 懂得用户 | 了解目标用户粉丝群体 | 关注私信 | 私信尽量保证全部回复，如果公司有资源可以专门有客服人员回复信息
- 播放量相关指标 | 通过两个作品的对比，，假如这次的播放量低，可以通过评论量，转发量进行数据分析，从而将内容优化，进行输出
- [SHEET]Sheet2
- [SHEET]Sheet3

## KB-FULL-5BCF2B17E6C0｜SRC｜各行各业短视频运营表格.xlsx（2/3）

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
- topic_planning
- account_positioning
- engagement
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 选题
- 抖音
- 定位
- 需求
- 矩阵
- 互动
- SRC
- DOU
- 评论
- 脚本
- 拍摄
is_reusable_template: false
```

- 美妆行业 例如一家卖护肤品的公司 | 第一种： 内容输出的方式：以真人出镜+ 语音形式 内容定位-常规选题规划：主要输出一些护肤跟化妆的干货小知识 例如：1，告诉你痘痘 疯长 的9个恶恶习 2，关于护肤的10条小知识 3，为什么肤色会暗沉不够白4，皮肤为什么缺水？
5，为什么天气一热痘痘就爆发？
6，不防晒对皮肤的危害？
7，教你如何快速敷面膜 8,四个洗脸误区，只会让你越洗越脏，越洗越伤 第二种： 内容输出的方式：以真人出镜+ 语音形式（情景剧情） 内容定位-常规选题规划：也是输出干货，只不过输出的形式不一样了，输出形式就是前10秒是剧情，（剧情内容就是演绎在护肤过程中遇到的困难跟需求） 后面是转场(护肤干货，直接解决用户需求） 例如脚本一： 情景一：小明晚上下班回家，坐在椅子上面看着镜子里面的自己的脸，脸上表情枯燥烦恼说：哎老板最近一直让我熬夜写稿子，皮肤该怎么办呢？
拍摄对象：拍小明坐在椅子上面看着镜子里面的自己的脸 转场情景二：第二天小明死气沉沉来到公司，坐在椅子上面了一口气：“哎”旁边的小花说：“小明，你怎么了”, 小明说：：别提了小花，老板最近一直让我熬夜写稿子，你说我这天…
- 旅游行业 例如一家旅游团公司 | 内容输出的方式：以真人出镜+ 语音形式 内容定位-常规选题规划：主要输出一些旅游攻略，讲一些旅游景点跟旅游需要注意的干货小知识 例如：一生必去的5个地方，适合一个人散心的古镇，闺蜜必去的几个地方，一万块钱就可以出国的旅游地方，最低预算2000，趁着年轻疯狂一次 内容定位-系列专题拆分例如:7天带你玩转北京(一) 7天带你玩转北京(二) 7天带你玩转北京(三)............... 按照城市拆分例如：三亚旅游全攻略，北京旅游全攻略，上海旅游全攻略，天津旅游全攻略 按照季节例如：适合春天去旅游的地方 适合冬天去旅游的地方 适合秋天去旅游的地方 夏天必去的5个地方.........
- 渠道管理-矩阵营销 | 单平台矩阵营销 | 在进行内容输出，积攒一定用户之后，产品在抖音有一定知名度，通过在抖音中注册的多个账号，进行剧情剧或者生活仪式感的视 频内容进行输出，输出之后，利用用第一批种子用户，让公司的人先进行点赞，得到抖音首次基础推荐的多推荐量，之后，用Dou+进行改好内容的推送上热门推荐一段时间之后，用其它账号进行跟风拍，再利用 DOU+推荐上热门引导真实用户下载公司APP之后，进行跟拍的到抖音中的叠加推荐。
- 互动数据 | 关注评论留言区，用户的兴趣点，以及用户们讨论的点记录入选题库，后期进行分析整合，进行内容选题，以及在粉丝群发起投票或者话题， 与用户进行互动讨论，增加用户粘性，提升用户活跃度。

## KB-FULL-F487FEA45394｜SRC｜商家VLOG短视频运营全流程表格.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜商家VLOG短视频运营全流程表格.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23850
- 23875
platforms:
- douyin
stages:
- topic_planning
- title_hook
- interview_shooting
content_type: source_index
evidence_labels:
- F1
status: blocked_reference
time_sensitive: true
requires_verification: true
risk_level: critical
keywords:
- 选题
- 转化
- 拍摄
- 抖音
- 脚本
- 素材采集
- 发布
- 完播率
- 前3秒
- SRC
- SHEET
- 风险
- 钩子
- 竞品
- 热点
- 检索
is_reusable_template: false
```

- **分类**：抖音短视频
- **结构**：工作表：Sheet1
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 商家VLOG短视频运营全流程表格
- 阶段 | 核心目标 | 操作步骤 | 工具/技巧 | 避坑指南
- 选题策划 | 挖掘高转化内容选题 | 1.选题公式： | 工具： | 避免过度美化流程(如虚假摆拍车间)
- -产品诞生故事(原料溯源/制作过程) | · 飞瓜数据行业爆款库 | 禁用“独家"“首创”等无法验证的宣称
- 2.建立选题库：每月8个主线选题+4个热点结合选题 | 《跟着主理人探秘XX生产车间》
- 脚本设计 | 构建有记忆点的叙事结构 | 1.黄金8秒结构： | 工具： | 促销信息占比≤20秒(总时长1分钟内)
- -冲突开场(客户投诉→解决方案) | · 快影Al脚本生成 | 价格标注需与详情页一致
- 2.埋设3个转化钩子：价格锚点/限时福利/专属暗号 | 用“发现问题-解决过程-成果展示”故事线
- 拍摄筹备 | 高效完成场景化素材采集 | 1.设备清单： | 工具： | 避免敏感区域拍摄(后厨需戴手套口罩)
- -基础版：手机+稳定器+领夹麦(预算2000元) | · 鲨鱼记账(成本管控) | 入镜产品需备齐质检报告
- 拍摄执行 | 捕捉真实自然的商业场景 | 1.运镜技巧： | 工具： | 避免员工说背稿式台词
- -专家人设：数据佐证("累计服务1000+客户") | 保留原声(切菜声/机器声增强真实感)
- 后期制作 | 强化品牌认知与转化引导 | 1.剪辑公式： | 工具： | 避免过度滤镜导致产品色差
- 前3秒冲突画面+中间40秒过程记录+最后5秒福利引 旦 | · 剪映(企业版模板) | 促销信息需加"广告"标识(如抖音DOU+投放)
- 发布运营 | 实现品效合一传播 | 1.发布策略： | 工具： | 避免同一视频多平台同步发(易被判定搬运)
- 数据复盘 | 优化内容投产比 | 1.核心指标： | 工具： | 勿盲目追求播放量(精准客群更重要)
- -5秒完播率>45%→优化开头 | · 蝉妈妈(竞品分析) | 及时下架侵权素材

## KB-FULL-4BC1A2728A7C｜SRC｜抖音短视频0-1规划流程表(15天).xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜抖音短视频0-1规划流程表(15天).xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 23965
- 23979
platforms:
- douyin
stages:
- topic_planning
- account_positioning
- interview_shooting
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 选题
- 拍摄
- 抖音
- 定位
- 发布
- 人设
- 流量池
- 完播率
- SRC
- SHEET
- 风险
- 转化
- 脚本
- 直播
- 检索
- 指标
is_reusable_template: false
```

- **分类**：抖音短视频
- **结构**：工作表：Sheet1
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 抖音短视频0-1规划流程表（15天） | 3
- 定位、选题、测试、涨粉、变现
- 1-3天 | 做定位+找对标+定选题 | 1.确定完整定位和盈利变现模式，确定流量-转化盈利的路径; 2.找到适合自己的对标，按照:盈利方式一致，目标人群一致和内容拍摄可实现的方式进行寻找 ; 3.输出契合的定位和对标，并确定3大选题，其中包含:人设选题，泛流量选题和垂直内容选题
- 4-10天 | 数据测试+破流量池+基础粉丝量 建立账号初级标签建立 | 1.第4-7天:进行集中拍摄，针对不同的选题和内容进行数据测试，找到数据比较好的内容方向和拍摄形式。 2.第8天:保持每天2条的更新进度，进行数据测试，观察作品的各个基础数据。 3.第9天:观察完播率指标和数据，完成基础粉丝量建立。 4.第10天:针对涨粉内容进行集中发布，保障内容活跃度，根据内容形式和拍摄风格，进单一场景单一风格不同选题的集中输出。
- 11-15天 | 策划爆款+稳定涨粉+变现 | 1.第11天，要重点优化选题结构和内容方式，形成完全的标准化流程，针对垂直干货和人设经历选题进行密集输出，拉大流量内容和垂直内容。 2.第12天，陆续发布模版视频，引导进入直播间，为成交做准备。 3.第13天，围绕爆款视频进行换场景翻拍，形成标 准化的爆款短视频脚本，进行批量复制。 4.第14天，更新日常视频内容，包装ip，展示生活状态和场景。 5.第15天，进行为期15天的深度复盘，进行薄弱环节逐个击破，再次拉升层级流量。
- 3

## KB-FULL-8A93E4F22F8A｜SRC｜短视频作品自检表.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.3 抖音短视频（31份）
- SRC｜短视频作品自检表.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 24090
- 24115
platforms:
- xhs
- douyin
stages:
- topic_planning
- user_research
- title_hook
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 选题
- 痛点
- 抖音
- 封面
- 小红书
- SRC
- SHEET
- 风险
- 镜头
- 检索
- 标题
- 文案
- 开头
- 口播
- 人设
is_reusable_template: false
```

- **分类**：抖音短视频
- **结构**：工作表：Sheet1
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 看选题 | 1、你的选题是否是在小红书或者其他平台被验证过是爆款的
- 2、想想你的受众群体看完这个视频，能得到什么价值（情绪价值、实用价值）
- 3、看选题是否框定用户，让用户有“与我相关”的感觉
- 4、这个选题是否是你精准受众感兴趣的（吸引精准粉丝）
- 看封面和标题 | 1、看是否有痛点痒点，有没有让用户有点进来的欲望，要摆出价值，引发好奇，让用户不自觉的点进来
- 3、看封面的配色和文字是否清晰，让人看着舒服，这个可以直接参照对标账号的爆款来做，形成自己的一个风格
- 看文案 | 1、先看开头，是否能抓住痛点痒点（是否描绘理想状态，戳中用户所担心害怕的点，引发好奇等等）
- 2、看每一个小的阶段，是否有引发用户重视的话
- 3、是否不断地在挑拨用户的情绪
- 看内容呈现 | 1、是否抖动，镜头是否稳定（如果动态可以用云台，如果用手拍的轻微抖动，可以用剪映里的防抖功能） 返回运营方案模板合集：[链接已省略]
- 4、看表现力，语音语调和内容方向是否适配
- 6、你的内容和你的人设或者背景是否符合（比如，如果你是教人赚钱的，你的背景不能太low，如果你是教人搭配衣服的，自己的穿搭也要美观）
- 7、口播类视频，是否有贴纸和音效来丰满视频（如果一镜到底，没有任何画面，用户看着会很无聊）
- 8、你的语言是否带有情绪或者感染力（不能面无表情或者很僵硬一看就是读稿子，要像正常聊天）
- 9、背景音乐节奏是否符合内容，bgm要和内容风格适配（可以参考对标账号的背景音乐和音量进行调整）
- 注意事项 | 1、是否进行受众分析，这篇内容是给“某一类人”看的
- 3、内容是否紧凑，是否不断引起用户重视，有没有废话

## KB-FULL-4D3E48F7CC43｜SRC｜2022营销日历 .xlsx（2/3）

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
- platform_agnostic
stages:
- topic_planning
- analytics_review
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: false
requires_verification: false
risk_level: high
keywords:
- 关键词
- SRC
- SHEET
- 复盘
is_reusable_template: false
```

**关键字段/流程摘录：**
- [SHEET]营销日历
- 2022年超级营销日历
- 电子版营销日历
- 序号 | 日期 | 节日 | 类型 | 宜忌 | 关键词 | 介绍
- 1 | 2021-12-31 | 跨年夜 | 世界节日 | 宜 | 复盘 | 横跨元旦前日至元旦的庆祝活动称为元旦倒数或跨年，不少地区均有于元旦前日举行迎接新年的活动。
格里历的除夕是在12月31日，农历除夕则在十二月二十九或三十。
- 6 | 2022-01-05 | 哈尔滨国际冰雪节 | 中国特色节日 | 宜 | 嗨翻天 | 哈尔滨国际冰雪节是我国历史上第一个以冰雪活动为内容的国际性节日，持续一个月。
中国·哈尔滨国际冰雪节与日本札幌雪节、加拿大魁北克冬季狂欢节和挪威奥斯陆滑雪节并成世界四大冰雪节。
- 44 | 2022-02-04 | 世界癌症日 | 世界节日 | 忌 | 稀里糊涂 | 世界癌症日是由国际抗癌联盟于2000年发起的，活动时间定于每年的2月4日，旨在倡导新的方法促进各组织间的合作，加快癌症研究、预防及治疗等领域的进展，为人类造福。
- 88 | 2022-03-12 | 中国植树节 | 世界节日 | 忌 | 浮躁 | 植树节是按照法律规定宣传保护树木，并动员群众参加以植树造林为活动内容的节日。
按时间长短可分为植树日、植树周和植树月，共称为国际植树节。
提倡通过这种活动，激发人们爱林造林的热情。
- 105 | 2022-03-23 | 世界气象日 | 世界节日 | 忌 | 傀儡 | “世界气象日又称“国际气象日”是世界气象组织成立的纪念日，时间在每年的3月23日。
每年的“世界气象日”都确定一个主题，要求各国成员在这一天举行庆祝活动，并广泛宣传气象工作的重要作用。
- 169 | 2022-05-03 | 世界防治哮喘日 | 世界节日 | 忌 | 过敏原 | 世界防治哮喘日是由世界卫生组织推出的一个纪念活动，其目的是让人们加强对哮喘病现状的了解，增强患者及公众对该疾病的防治。
该节日由第二届世界哮喘会议在西班牙巴塞罗那确定，时间为每年5月的第一个周二。
- 194 | 2022-05-17 | 世界电信日 | 世界节日 | 宜 | 数字化转型 | 1969年5月17日，国际电信联盟第二十四届行政理事会正式通过决议，决定把国际电信联盟的成立日-5月17日定为“世界电信日”，并要求各会员国从1969年起，每年5月17日都要开展纪念活动。
- 217 | 2022-05-30 | 全国科技工作者日 | 中国特色节日 | 宜 | 创新 | 全国科技工作者日，于2016年11月25日设立，时间为每年5月30日，中国科技界第一次拥有属于科技工作者自己的节日，旨在鼓励广大科技工作者牢记使命责任，切实担负起支撑发展的第一资源作用，紧紧围绕党和国家的中心任务，瞄准建设世界科技强国的宏伟目标，创新报国，引领发展。
- 223 | 2022-06-03 | 端午节 | 中国传统节日 | 宜 | 美食 | 端午节是一个古老的中国传统节日。
源自天象崇拜，由上古时代龙图腾祭祀演变而来，时间为每年农历五月初五，流行于中国及汉字文化圈诸国的传统文化节日。

## KB-FULL-B91D421133F7｜SRC｜2024年全年工作营销日历.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜2024年全年工作营销日历.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 26912
- 26937
platforms:
- platform_agnostic
stages:
- topic_planning
- script_copy
- risk_compliance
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
- 风险
- 热点
- 正文
- 检索
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历
- **结构**：工作表：1月；2月；3月；4月；5月；6月；7月；8月；9月；10月；11月；12月
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]1月
- 1 | 二十 | 2 | 廿一 | 3 | 廿二 | 4 | 廿三 | 5 | 廿四 | 6 | 廿五 | 7 | 廿六 | 本月热点日期
- 元旦 | 小寒 | 1.01 | 元旦节
- 1.06 | 小寒节气（23/24）
- 22 | 十二 | 23 | 十三 | 24 | 十四 | 25 | 十五 | 26 | 十六 | 27 | 十七 | 28 | 十八 | 月度工作完成情况
- 29 | 十九 | 30 | 二十 | 31 | 廿一 | 单击输入正文内容 | £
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
- 周一 | 周二 | 周三 | 周四 | 周五 | 周六 | 周日

## KB-FULL-E710169026BA｜SRC｜【营销日历】2023年热点营销日历（可编辑）.xlsx

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.8 裂变/活动/营销日历（42份）
- SRC｜【营销日历】2023年热点营销日历（可编辑）.xlsx
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 27709
- 27734
platforms:
- platform_agnostic
stages:
- topic_planning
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
- 热点
- SRC
- SHEET
- 风险
- 销售
- 检索
is_reusable_template: false
```

- **分类**：裂变/活动/营销日历
- **结构**：工作表：1月；2月；3月；4月；5月；6月；7月；8月；9月；10月；11月；12月
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]1月
- 阴历 | 十 | 十一 | 十二 | 十三 | 十四 | 十五 | 十六 | 十七 | 十八 | 十九 | 二十 | 廿一 | 廿二 | 廿三 | 廿四 | 廿五 | 廿六 | 廿七 | 廿八 | 廿九 | 除夕 | 春节 | 初二 | 初三 | 初四 | 初五 | 初六 | 初七 | 初八 | 初九 | 初十
- 节气 | 小寒 | 北小年 | 南小年 | 大寒
- 史铁生诞辰 | 中国通信行业首次步入3G时代 | 建筑学家梁思成逝世 | 第一部苹果手机销售 | 国际大屠杀纪念日 | 郑成功打败荷兰侵略者 | 甘地遇刺
- [SHEET]2月
- [SHEET]3月
- 热点 | 比基尼日 | 文成公主入藏 | 国际爱耳日 | 促进可持续发展世界工程日 | 中国青年志愿者服务日 | 世界青光眼日 | 女生节 | 马航MH370失踪纪念日 | 保护母亲河日 | 世界肾脏日 | 兵马俑出土 | 孙中山逝世 | 赖宁逝世 | 白色情人节 | 消费者权益保护日 | 手拉手情系贫困小伙伴全国统一行动日 | 中国国医节 | 全国爱肝日 | 世界气象组织成立 | 世界无肉日 | 世界睡眠日 | 闺蜜日 | 世界气象日 | 世界防治结核病日 | 中国参加奥运第一人刘长春逝世 | 世界戏剧日 | 全国中小学生安全教育日 | 世界双相情感障碍日
- [SHEET]4月
- [SHEET]5月
- [SHEET]6月
- [SHEET]7月
- [SHEET]8月
- [SHEET]9月
- [SHEET]10月
- 星期 | 一 | 二 | 三 | 四 | 五 | 一 | 二 | 三 | 四 | 五 | 一 | 二 | 三 | 四 | 五 | 一 | 二
- [SHEET]11月
- [SHEET]12月
- 阳历 | 1日 | 2日 | 3日 | 4日 | 5日 | 6日 | 7日 | 8日 | 9日 | 10日 | 11日 | 12日 | 13日 | 14日 | 15日 | 16日 | 17日 | 18日 | 19日 | 20日 | 21日 | 22日 | 23日 | 24日 | 25日 | 26日 | 27日 | 28日 | 29日 | 30日 | 31日

## KB-FULL-DB21F66756DA｜SRC｜视频号运营自检清单 .xls

```yaml
title_path:
- 43. 补充材料来源卡与字段证据索引
- 43.13 其他行业案例（8份）
- SRC｜视频号运营自检清单 .xls
source_id: full_domain_sop
source_file: 短视频全域新媒体运营SOP_全链路RAG知识库_补充融合增强版(4).md
source_lines:
- 28728
- 28753
platforms:
- wechat_channels
- wechat_private
stages:
- topic_planning
- publishing_distribution
- script_copy
content_type: source_index
evidence_labels:
- F1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 选题
- 视频号
- 发布
- 脚本
- 发布时间
- 剪辑
- 朋友圈
- SRC
- SHEET
- 风险
- 评论
- 社群
- 检索
- 开头
is_reusable_template: false
```

- **分类**：其他行业案例
- **结构**：工作表：Sheet1；Sheet2；Sheet3
- **用途判断**：用于检索该主题的字段、流程、案例和表单；具体执行需检查年份、平台和风险标签。

**关键字段/流程摘录：**
- [SHEET]Sheet1
- 视频号运营自检清单
- 01 选 题
- 1.这个选题是否是你擅长的，你在这个选题上是否有自己的见解？还是说观点只是从别人那里偷来的，你自己并不这么认为？后者请换选题。
- 2.这个选题讲起来你感兴趣吗？你的眉眼有放光吗？你的知识点是从心里迸发出来的，还是从提词器里传达出来的？
- 3.这个选题是否能够产生用户的共鸣？能够成为用户的社交货币分享出去。
- 5.这个选题是否特别有用，让用户看完就忍不住点收藏，甚至分享给其他人。
- 8.你觉得你选题是否有新的角度、创新的思维，用户看完会不会耳目一新？
- 2.你的脚本是否有设计，开头是否足够吸引大家的眼球？能否保证前三秒用户不划走？不能的话请重新写。
- 9.你的脚本内容是否含有与社会主义核心价值观不符的内容？如果有，请务必换选题重新写，特别重要！
- 7.剪辑结果是否有高潮和低谷，是否能调动用户的情绪？是否有突出内容脚本所要突出的高潮点？
- 2.视频号发布时间是否是最适宜的时间点，通常在饭点的前半个小时发布，假期的前半天发布效果最好。
- 4.视频号是否有打对应的标签，并不是说标签越多越好，而要与内容相关，并且最热的标签。
- 6.发布的时候是否有@自己，并且加一句slogan给用户关注的理由。视频号关注路径比较长，直接利用@的方式可以快速缩短路径，从而提升关注效率。
- 7.发布完成之后是否有进行二次推广？（朋友圈、社群、私发）视频号推荐相当程度基于你的社交推广，通过好友的互相点赞，评论转发，而进行圈层传播。
- 10.是否有建立运营反馈机制，根据数据反馈下个周期的运营选题。事实证明，最火的内容换种剪辑发两次同样能火。或者同样的选题方向，同样的内容导向和形式火的概率也很大！
- [SHEET]Sheet2
- [SHEET]Sheet3

## KB-XIXI-88899D24E23B｜1. 七课知识版图

```yaml
title_path:
- 1. 七课知识版图
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 74
- 85
platforms:
- wechat_private
stages:
- topic_planning
- paid_growth
- matrix_scaling
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 矩阵
- 直播
- 采访
- 报价
- 投放
- 定位
- 复盘
- 发布
- 产品阶梯
- 规模化
- 选题
- 转化
- 谈单
- 访谈
- 脚本
- 私域
is_reusable_template: false
```

| 课程 | 核心问题 | 直接产出 | 在全链路中的位置 |
|---|---|---|---|
| 第1课 心法认知 | 行业怎么变、编导是什么、如何成长、平台有什么差异、如何起号 | 职业地图、平台认知、热点起号、持续爆款方法 | 战略层与认知层 |
| 第2课 拍摄剪辑 | 如何理解IP、如何访谈、如何拍、如何把长素材变成短视频 | 人物档案、追问链、场景方案、素材分级、划稿、标题封面 | 内容生产层 |
| 第3课 定位策划 | 账号为谁做、凭什么做、做什么内容、怎样差异化 | 定位方案、目标用户、流量母题、栏目与选题库 | 顶层策划层 |
| 第4课 采访实战 | 真实现场如何引导、追问、控制信息和氛围 | 采访动作、追问机制、现场状态与复盘 | 内容采集层 |
| 第5课 运营直播 | 发布后如何获得流量、如何投流、如何承接、如何直播 | 发布SOP、起号测试、私域、合规、直播脚本和复盘 | 流量与转化层 |
| 第6课 谈单演练 | 如何找项目、筛项目、报价、签约和保护交付 | 合作模式、客户诊断、报价、合同边界 | 商务经营层 |
| 第7课 编导IP/矩阵/投放 | 如何建立编导IP、何时扩矩阵、怎样放量 | 个人IP、产品阶梯、矩阵条件、投放素材 | 规模化增长层 |

## KB-XIXI-448FD2FE10C4｜2.2 阶段闸门

```yaml
title_path:
- 2. 全链路运营总架构
- 2.2 阶段闸门
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 114
- 127
platforms:
- wechat_private
stages:
- topic_planning
- paid_growth
- conversion
content_type: checklist
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 项目筛选
- 选题
- 矩阵
- 用户画像
- 母题
- 定位
- roi
- ROI
- G6
- G5
- G4
- G3
- G2
- G1
- G0
- 转化
is_reusable_template: false
```

每个阶段必须产生明确交付物。上一阶段没有通过，不直接进入下一阶段。

| 闸门 | 必须回答的问题 | 最低交付物 | 不通过时的动作 |
|---|---|---|---|
| G0 项目是否值得做 | 业务是否真实、产品是否清晰、市场是否存在、IP是否配合 | 项目筛选表 | 放弃、延后或缩小试运行 |
| G1 定位是否成立 | IP有什么、用户要什么、如何变现、是否能持续输出 | 一句话定位＋用户画像＋产品路径 | 重新访谈与竞品研究 |
| G2 内容是否可生产 | 流量母题是否足够、IP是否能说、是否有场景和案例 | 3个母题＋3个栏目＋30条选题 | 补经历、补案例、改形式 |
| G3 内容模型是否有效 | 是否出现稳定的点击、停留、互动或咨询信号 | 10—30条测试数据 | 调整选题、开头、封面、平台 |
| G4 转化是否成立 | 用户是否进入私域、直播或产品，是否产生有效线索 | 承接链路＋首轮成交数据 | 调整产品、信任和CTA |
| G5 是否可以扩矩阵 | 主账号内容模型和商业闭环能否重复 | 可复制内容模板＋产能＋ROI | 暂停矩阵，继续单账号验证 |
| G6 是否可以放量 | 投流素材是否稳定、成本是否可控、交付能否承接 | 素材测试表＋止损线＋承接产能 | 小额重测或停止投放 |

## KB-XIXI-49DDF1257719｜3.1 项目进入信息

```yaml
title_path:
- 3. 阶段0—1：项目进入与项目筛选
- 3.1 项目进入信息
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 132
- 156
platforms:
- platform_agnostic
stages:
- topic_planning
- business_strategy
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
- 项目筛选
- 选题
is_reusable_template: false
```

Agent第一次接收项目时，不应立刻生成选题。先收集：

```yaml
project_intake:
  project_name: ""
  ip_name: ""
  industry: ""
  current_business: ""
  main_product: ""
  product_price: ""
  target_customer: ""
  current_platforms: []
  current_followers: {}
  current_revenue_source: []
  content_history: []
  team_resources: []
  monthly_budget: ""
  desired_result: ""
  deadline: ""
  compliance_constraints: []
  cooperation_preference: "服务费|服务费+分成|纯后端|合资|其他"
```

## KB-XIXI-E4AE02A00DE6｜8.1 流量母题 [C1]

```yaml
title_path:
- 8. 阶段6：流量母题、栏目与内容结构
- 8.1 流量母题 [C1]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 523
- 526
platforms:
- platform_agnostic
stages:
- topic_planning
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 母题
- C1
- 选题
- 栏目
is_reusable_template: false
```

流量母题是与IP长期绑定、能够重复表达、稳定吸引目标用户的上位议题。它不是单条选题。

## KB-XIXI-AFA26F52FFA9｜母题生成公式

```yaml
title_path:
- 8. 阶段6：流量母题、栏目与内容结构
- 8.1 流量母题 [C1]
- 母题生成公式
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 527
- 534
platforms:
- platform_agnostic
stages:
- topic_planning
- user_research
- business_strategy
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 母题
- C1
- 痛点
- 栏目
- 商业
is_reusable_template: false
```

```text
用户长期痛点 × IP长期优势 × 商业长期方向 × 平台可传播性
```

每个账号建议先建立3—5个母题，不宜无限扩张。

## KB-XIXI-3FB36B27AA36｜8.2 栏目与母题的区别

```yaml
title_path:
- 8. 阶段6：流量母题、栏目与内容结构
- 8.2 栏目与母题的区别
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 535
- 550
platforms:
- platform_agnostic
stages:
- topic_planning
- script_copy
- interview_shooting
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 母题
- 栏目
- 选题
- 采访
- 脚本
- 口播
is_reusable_template: false
```

- **母题**回答“长期谈什么”；
- **栏目**回答“以什么固定形式谈”；
- **选题**回答“这一次具体谈什么”；
- **脚本**回答“这条内容怎样讲”。

示例：

```text
母题：普通人如何进入新媒体行业
栏目：编导求职诊断室
选题：没有案例的应届生，怎样拿到第一份编导工作
形式：采访式口播＋案例拆解
```

## KB-XIXI-90A35AAB3110｜9.1 七类选题技巧 [C1]

```yaml
title_path:
- 9. 阶段7：选题系统
- 9.1 七类选题技巧 [C1]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 569
- 580
platforms:
- platform_agnostic
stages:
- topic_planning
- user_research
content_type: principle
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 选题
- C1
- 痛点
- 热点
is_reusable_template: false
```

1. 追热点；
2. 抓痛点；
3. 制造或呈现矛盾；
4. 反认知；
5. 使用数字；
6. 喊话目标人群；
7. 造词。

造词必须可解释、可持续，不能制造空洞概念。

## KB-XIXI-DCC80DBEE55F｜9.2 热点起号 [C1]

```yaml
title_path:
- 9. 阶段7：选题系统
- 9.2 热点起号 [C1]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 581
- 602
platforms:
- platform_agnostic
stages:
- topic_planning
- publishing_distribution
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 热点
- C1
- 选题
- 母题
- 发布
is_reusable_template: false
```

课程把热点分为：

- 节日热点；
- 事件热点；
- 行业热点。

热点使用流程：

```text
发现热点
→ 判断与IP和目标用户的关联
→ 找到IP独特角度
→ 选择快速内容形式
→ 及时发布
→ 根据反馈决定是否追更
→ 沉淀为长期母题或案例
```

高级蹭热点不只是复述事件，而是把热点变成IP的专业判断、故事、方法或用户行动建议。

## KB-XIXI-21E1353718D2｜9.3 精品选题校准 [C1/C2]

```yaml
title_path:
- 9. 阶段7：选题系统
- 9.3 精品选题校准 [C1/C2]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 603
- 610
platforms:
- platform_agnostic
stages:
- topic_planning
- title_hook
content_type: guidance
evidence_labels:
- C1
- C2
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 选题
- C2
- C1
- 标题
- 开头
is_reusable_template: false
```

课程“爆款日拱一卒”的核心可以工程化为三次校准：

1. **用户校准**：目标用户是否真的关心；
2. **IP校准**：IP是否有资格、有故事、有观点；
3. **传播校准**：标题、开头、冲突和结构是否适合平台。

## KB-XIXI-E2DDBC327CC4｜9.6 爆款借鉴边界 [C1]

```yaml
title_path:
- 9. 阶段7：选题系统
- 9.6 爆款借鉴边界 [C1]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 655
- 668
platforms:
- platform_agnostic
stages:
- topic_planning
- title_hook
- script_copy
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 选题
- C1
- 评论
- 脚本
- 标题
- 开头
- 封面
is_reusable_template: false
```

可借鉴：

- 选题机制；
- 开头结构；
- 冲突；
- 标题和封面；
- 信息排列；
- 评论区问题；
- 目标人群。

不可直接照搬完整脚本、素材、独特案例和受保护表达。

## KB-XIXI-61562FAC736D｜步骤1：明确本次目标

```yaml
title_path:
- 10. 阶段8：采访与脚本系统
- 10.2 采访前SOP
- 步骤1：明确本次目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 679
- 687
platforms:
- platform_agnostic
stages:
- topic_planning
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
- 脚本
- 热点
- 母题
- 栏目
is_reusable_template: false
```

- 需要多少条素材；
- 主要母题和栏目；
- 哪些内容用于流量、信任或营销；
- 是否有时效性热点；
- 是否需要产品信息；
- 哪些话题不能问。

## KB-XIXI-3764F05F1222｜步骤2：制作保底选题

```yaml
title_path:
- 10. 阶段8：采访与脚本系统
- 10.2 采访前SOP
- 步骤2：制作保底选题
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 688
- 697
platforms:
- platform_agnostic
stages:
- topic_planning
- interview_shooting
- script_copy
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
- 选题
- 脚本
- 热点
is_reusable_template: false
```

至少准备：

- 3条高确定性选题；
- 3条人物经历题；
- 3条行业观点题；
- 2条产品/案例题；
- 2条热点备用题。

## KB-XIXI-C4787FF7E207｜日常深跟

```yaml
title_path:
- 15. 阶段13：流量推广系统
- 15.3 热点流量路径 [C1]
- 日常深跟
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1087
- 1093
platforms:
- platform_agnostic
stages:
- topic_planning
- engagement
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 热点
- C1
- 评论
is_reusable_template: false
```

- 建立行业热点源；
- 每日筛选与IP相关的事件；
- 优先做IP有资格评论的热点；
- 形成“事件—观点—案例—行动”的结构。

## KB-XIXI-D9FCAF588925｜固定热点预案

```yaml
title_path:
- 15. 阶段13：流量推广系统
- 15.3 热点流量路径 [C1]
- 固定热点预案
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1094
- 1100
platforms:
- platform_agnostic
stages:
- topic_planning
- publishing_distribution
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 热点
- C1
- 发布
is_reusable_template: false
```

- 节日；
- 行业节点；
- 招生、招聘、财报、政策公布等周期事件；
- 提前准备素材和发布窗口。

## KB-XIXI-5FAD02CA97E1｜突发热点

```yaml
title_path:
- 15. 阶段13：流量推广系统
- 15.3 热点流量路径 [C1]
- 突发热点
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1101
- 1107
platforms:
- platform_agnostic
stages:
- topic_planning
- risk_compliance
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 热点
- C1
- 风险
is_reusable_template: false
```

- 快速判断风险；
- 不在事实不清时强行输出；
- IP没有独特角度时不追；
- 热点与产品无关时避免生硬植入。

## KB-XIXI-55AF54B451DA｜阶段A：标签探索

```yaml
title_path:
- 15. 阶段13：流量推广系统
- 15.7 流量放大四阶段
- 阶段A：标签探索
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1149
- 1159
platforms:
- platform_agnostic
stages:
- topic_planning
- title_hook
- paid_growth
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 选题
- 评论
- 投放
- 开头
- 封面
- 咨询
is_reusable_template: false
```

目标：找到最有反应的人群和内容。

动作：

- 多选题小样本；
- 不大额投放；
- 测试不同开头、封面和形式；
- 记录谁在评论和咨询。

## KB-XIXI-F44CD968A4BA｜阶段B：模型验证

```yaml
title_path:
- 15. 阶段13：流量推广系统
- 15.7 流量放大四阶段
- 阶段B：模型验证
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1160
- 1170
platforms:
- platform_agnostic
stages:
- topic_planning
- script_copy
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 母题
- 文案
is_reusable_template: false
```

目标：证明某类内容可以重复。

动作：

- 连续制作同一母题的不同角度；
- 复用成功结构，不复制文案；
- 测试同类人群；
- 建立主页承接。

## KB-XIXI-5C671451382F｜15.8 私域反哺公域

```yaml
title_path:
- 15. 阶段13：流量推广系统
- 15.8 私域反哺公域
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1194
- 1207
platforms:
- wechat_private
stages:
- topic_planning
- private_domain_crm
- conversion
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 选题
- 私域
- 销售
- 直播
- 成交
is_reusable_template: false
```

私域可提供：

- 高频问题；
- 用户原话；
- 成交异议；
- 真实案例；
- 直播选题；
- 产品改进；
- 可匿名化的内容素材。

这些信息应回流选题库，而不是只用于销售。

## KB-XIXI-42353256D3EE｜18.3 周复盘

```yaml
title_path:
- 18. 阶段15：数据复盘与迭代
- 18.3 周复盘
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1450
- 1460
platforms:
- platform_agnostic
stages:
- topic_planning
- analytics_review
- paid_growth
content_type: checklist
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 复盘
- 采访
- 线索
- 矩阵
- 母题
- 栏目
- 投流
is_reusable_template: false
```

- 本周最佳3条与最差3条；
- 母题表现；
- 栏目表现；
- 平台差异；
- 流量与线索差异；
- 下周继续、优化、停止的内容；
- 是否需要补采访或补拍；
- 是否达到矩阵或投流闸门。

## KB-XIXI-77D10CC5AF63｜20.4 个人IP内容结构

```yaml
title_path:
- 20. 阶段16：编导个人IP
- 20.4 个人IP内容结构
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1544
- 1555
platforms:
- platform_agnostic
stages:
- topic_planning
- analytics_review
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 热点
- 复盘
is_reusable_template: false
```

- 学习过程；
- 工作现场；
- 失败和纠错；
- 客户问题；
- 案例复盘；
- 方法与工具；
- 行业热点；
- 个人价值观；
- 服务介绍。

## KB-XIXI-68F3CA4D91FE｜21.6 内容生产机制 [C1＋E1]

```yaml
title_path:
- 21. 阶段16：矩阵号搭建系统
- 21.6 内容生产机制 [C1＋E1]
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1666
- 1686
platforms:
- platform_agnostic
stages:
- topic_planning
- script_copy
- paid_growth
content_type: checklist
evidence_labels:
- C1
- E1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- E1
- C1
- 选题
- 矩阵
- 直播
- 热点
- 投放
- 图文
is_reusable_template: false
```

课程提出：

- 营造IP可稳定输出的场域；
- 提前梳理优质选题；
- 帮助IP举一反三；
- 同一问题从多个维度表达。

例如一个行业热点可拆为：

- 事实发展；
- 未来预判；
- IP个人体感；
- 身边人故事；
- 普通人行动；
- 产品或服务如何解决；
- 直播问答；
- 图文清单；
- 投放版本。

## KB-XIXI-BCF62B41A88E｜月度

```yaml
title_path:
- 23. 阶段18：团队协作与运营机制
- 23.1 周期节奏
- 月度
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1876
- 1885
platforms:
- platform_agnostic
stages:
- topic_planning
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
- 直播
- 热点
- 投流
- 商业
is_reusable_template: false
```

- 商业目标；
- 内容主题；
- 重点热点；
- 直播排期；
- 产品活动；
- 投流预算；
- 矩阵扩张或收缩。

## KB-XIXI-D9A11E1EBFBB｜日度

```yaml
title_path:
- 23. 阶段18：团队协作与运营机制
- 23.1 周期节奏
- 日度
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 1896
- 1904
platforms:
- platform_agnostic
stages:
- topic_planning
- risk_compliance
- publishing_distribution
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 风险
- 线索
- 热点
- 发布
- 互动
is_reusable_template: false
```

- 热点监测；
- 发布和互动；
- 数据记录；
- 线索同步；
- 素材状态更新；
- 风险检查。

## KB-XIXI-0BDB2CA3097D｜26.5 评测集

```yaml
title_path:
- 26. RAG知识库架构
- 26.5 评测集
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2145
- 2164
platforms:
- platform_agnostic
stages:
- topic_planning
- paid_growth
- knowledge_governance
content_type: checklist
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 投流
- 知识库
- rag
- 风险
- 采访
- 选题
- 矩阵
- 母题
- 定位
- 咨询
- 发布
- 剪辑
is_reusable_template: false
```

建议建立至少五类问题：

1. 概念问答：什么是流量母题；
2. 阶段诊断：有播放无咨询怎么办；
3. 方案生成：为某IP生成定位和30条选题；
4. 风险拦截：要求保证10万播放；
5. 跨模块任务：从采访转写生成剪辑、发布和投流计划。

评测维度：

- 是否引用正确课程知识；
- 是否识别项目阶段；
- 是否遗漏关键输入；
- 是否给出可执行步骤；
- 是否处理时效性；
- 是否出现无依据承诺；
- 是否把矩阵和投流放在正确闸门之后。

## KB-XIXI-6DA5D1245EBD｜定位

```yaml
title_path:
- 28. 总体执行检查清单
- 定位
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2316
- 2323
platforms:
- platform_agnostic
stages:
- topic_planning
- account_positioning
content_type: checklist
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 母题
- 定位
is_reusable_template: false
```

- [ ] 目标人群足够具体；
- [ ] IP能力和经历真实；
- [ ] 有可证明结果；
- [ ] 有持续母题；
- [ ] 有产品承接。

## KB-XIXI-F849B25875F3｜内容

```yaml
title_path:
- 28. 总体执行检查清单
- 内容
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2324
- 2332
platforms:
- platform_agnostic
stages:
- topic_planning
- interview_shooting
- editing_packaging
content_type: checklist
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 人设
- 采访
- 选题
- 母题
- 栏目
- 标题
- 文案
- 拍摄
- 封面
- 划稿
is_reusable_template: false
```

- [ ] 已建立母题、栏目、选题库；
- [ ] 采访有保底问题和追问树；
- [ ] 拍摄场景与人设一致；
- [ ] 素材已备份和分级；
- [ ] 划稿区分人设、流量、价值和营销；
- [ ] 标题、封面、文案互相补充。

## KB-XIXI-9CB2D7E5EAC4｜31.1 策划的五层对象

```yaml
title_path:
- 31. 专题强化一：从零到一的全流程内容策划系统
- 31.1 策划的五层对象
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2392
- 2401
platforms:
- platform_agnostic
stages:
- topic_planning
- interview_shooting
- publishing_distribution
content_type: template
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 用户画像
- 拍摄
- 定位
- 复盘
- 发布
- 内容资产
- 产品阶梯
- 采访
- 选题
- 转化
- 热点
- 母题
- 栏目
- 放量
- 商业
- 剪辑
is_reusable_template: false
```

| 层级 | 要解决的问题 | 典型交付物 | 常见错误 |
|---|---|---|---|
| 商业层 | 账号最终为哪项业务负责 | 产品阶梯、转化路径、阶段目标 | 只追播放，不知道流量去哪里 |
| 定位层 | 谁来看、为什么看、为什么相信 | 一句话定位、用户画像、差异化 | 用户过宽，能力无法证明 |
| 内容层 | 长期讲什么、怎样持续讲 | 母题、栏目、选题库、案例库 | 只追零散热点，没有内容资产 |
| 生产层 | 谁来讲、何时拍、怎样剪 | 采访计划、拍摄单、划稿单、剪辑单 | 临时拍摄，素材无法复用 |
| 运营层 | 怎样发布、测试、放大和复盘 | 排期表、发布卡、流量日报、周复盘 | 数据只看播放量，不能指导动作 |

## KB-XIXI-D5401D84EB01｜31.2 策划总流程：十二步闭环

```yaml
title_path:
- 31. 专题强化一：从零到一的全流程内容策划系统
- 31.2 策划总流程：十二步闭环
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2402
- 2420
platforms:
- platform_agnostic
stages:
- topic_planning
- publishing_distribution
- interview_shooting
content_type: risk_control
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- agent
- 选题
- 采访
- 母题
- 栏目
- 成交
- 定位
- 复盘
- 商业
- 发布
is_reusable_template: false
```

```text
步骤1 明确商业任务
→ 步骤2 盘点产品和成交路径
→ 步骤3 盘点IP资产
→ 步骤4 划分目标用户
→ 步骤5 研究对标与平台
→ 步骤6 形成定位假设
→ 步骤7 建立流量母题
→ 步骤8 建立栏目和内容功能
→ 步骤9 形成选题池
→ 步骤10 设计采访与生产计划
→ 步骤11 设计发布与流量测试
→ 步骤12 数据复盘并更新假设
```

每一步均需有输入、动作、输出和验收标准。Agent不得跳过前置条件直接给出一百条选题。

## KB-XIXI-6B63D6568EF5｜31.5 步骤3：IP资产盘点与可说性评估

```yaml
title_path:
- 31. 专题强化一：从零到一的全流程内容策划系统
- 31.5 步骤3：IP资产盘点与可说性评估
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2494
- 2509
platforms:
- platform_agnostic
stages:
- topic_planning
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 选题
is_reusable_template: false
```

资产盘点后，再进行“可说性”评估：

| 资产 | 是否真实 | 是否有细节 | 是否可公开 | 是否能持续延展 | 是否能连接产品 |
|---|---:|---:|---:|---:|---:|
| 人生经历 |  |  |  |  |  |
| 职业经历 |  |  |  |  |  |
| 客户案例 |  |  |  |  |  |
| 行业观点 |  |  |  |  |  |
| 方法论 |  |  |  |  |  |
| 失败与冲突 |  |  |  |  |  |
| 人际关系与场景 |  |  |  |  |  |

资产不等于内容。只有能够被具体描述、被验证、被用户理解，并能在平台上表达的资产，才进入选题系统。

## KB-XIXI-8A41E0FA64E8｜31.7 步骤5：对标研究

```yaml
title_path:
- 31. 专题强化一：从零到一的全流程内容策划系统
- 31.7 步骤5：对标研究
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2536
- 2546
platforms:
- platform_agnostic
stages:
- topic_planning
- script_copy
- live_streaming
content_type: sop
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 直播
- 自然流
- 选题
- 评论
- 访谈
- 矩阵
- 热点
- 母题
- 栏目
- 标题
- 投流
- 成交
- 定位
- 图文
- 口播
is_reusable_template: false
```

对标不能只抄标题。应从六层拆解：

1. **业务对标**：卖什么、如何成交、客单与交付；
2. **人群对标**：吸引了谁，评论区是谁；
3. **定位对标**：IP凭什么被记住；
4. **内容对标**：母题、栏目、选题分布；
5. **形式对标**：口播、访谈、剧情、图文、直播、场景；
6. **流量对标**：自然流、搜索、热点、投流、矩阵、直播如何协同。

## KB-XIXI-F617752D2144｜31.9 步骤7：流量母题生成

```yaml
title_path:
- 31. 专题强化一：从零到一的全流程内容策划系统
- 31.9 步骤7：流量母题生成
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2591
- 2600
platforms:
- platform_agnostic
stages:
- topic_planning
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 母题
- 热点
is_reusable_template: false
```

第3课强调流量母题。母题应具备：

- 与目标用户长期相关；
- IP有持续表达资格；
- 能产生多个角度；
- 能连接案例、热点和产品；
- 能形成用户记忆。

## KB-XIXI-B6E7A2A955A8｜母题生成矩阵

```yaml
title_path:
- 31. 专题强化一：从零到一的全流程内容策划系统
- 31.9 步骤7：流量母题生成
- 母题生成矩阵
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2601
- 2606
platforms:
- platform_agnostic
stages:
- topic_planning
- matrix_scaling
content_type: sop
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 母题
- 矩阵
is_reusable_template: false
```

| 用户问题 | IP经历 | 行业变化 | 争议冲突 | 产品能力 | 可形成母题 |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

## KB-XIXI-38407978DD85｜母题验收

```yaml
title_path:
- 31. 专题强化一：从零到一的全流程内容策划系统
- 31.9 步骤7：流量母题生成
- 母题验收
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2607
- 2619
platforms:
- platform_agnostic
stages:
- topic_planning
- conversion
- account_positioning
content_type: checklist
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 选题
- 母题
- 转化
- 热点
- 人设
is_reusable_template: false
```

每个母题至少能生成：

- 10条问题型选题；
- 5条案例型选题；
- 5条观点型选题；
- 3条热点型选题；
- 3条人设型选题；
- 2条转化型选题。

无法产生足够分支的母题，不宜成为长期支柱。

## KB-XIXI-7AC0392612C9｜31.10 步骤8：栏目与内容功能编排

```yaml
title_path:
- 31. 专题强化一：从零到一的全流程内容策划系统
- 31.10 步骤8：栏目与内容功能编排
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2620
- 2623
platforms:
- platform_agnostic
stages:
- topic_planning
- automation_workflow
content_type: sop
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 栏目
- 编排
is_reusable_template: false
```

栏目解决“用户以什么稳定形式认出内容”。内容功能解决“这条内容承担什么业务任务”。两者不能混淆。

## KB-XIXI-FD81C00B4DB3｜选题生成的四种入口

```yaml
title_path:
- 31. 专题强化一：从零到一的全流程内容策划系统
- 31.11 步骤9：选题池建立
- 选题生成的四种入口
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2664
- 2670
platforms:
- platform_agnostic
stages:
- topic_planning
- engagement
- conversion
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 选题
- 评论
- 私信
- 热点
- 成交
- 咨询
is_reusable_template: false
```

1. **用户入口**：评论、私信、咨询、成交异议；
2. **IP入口**：经历、观点、情绪、关系、日常；
3. **行业入口**：热点、政策、争议、趋势、对标；
4. **产品入口**：功能、场景、案例、错误使用、适用边界。

## KB-XIXI-A3AAB43F4350｜选题进入拍摄前的验收标准

```yaml
title_path:
- 31. 专题强化一：从零到一的全流程内容策划系统
- 31.11 步骤9：选题池建立
- 选题进入拍摄前的验收标准
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2671
- 2679
platforms:
- platform_agnostic
stages:
- topic_planning
- interview_shooting
content_type: checklist
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 选题
- 拍摄
is_reusable_template: false
```

- 能用一句话说明目标用户；
- 能在前三秒说清核心矛盾；
- IP有真实材料或明确观点；
- 内容能提供至少一个信息增量；
- 不依赖虚假冲突和不可证实结论；
- 已确定内容功能与下一步动作。

## KB-XIXI-4D6438B9A144｜必做动作

```yaml
title_path:
- 32. 专题强化二：单账号0—1的30／60／90天执行路线
- 32.1 第0—7天：诊断与建模
- 必做动作
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2777
- 2789
platforms:
- platform_agnostic
stages:
- topic_planning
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
- 项目筛选
- 母题
- 选题
- 访谈
- 栏目
- 拍摄
- 成交
- 定位
- 合规
- 包装
is_reusable_template: false
```

1. 完成项目筛选与合规边界；
2. 完成产品和成交路径盘点；
3. 完成IP深度访谈与资产档案；
4. 选择一个核心平台；
5. 形成一句话定位；
6. 建立3个流量母题；
7. 每个母题生成10条选题；
8. 设计3个栏目；
9. 完成账号主页基础包装；
10. 安排首次集中拍摄。

## KB-XIXI-1366F1ADF434｜验收

```yaml
title_path:
- 32. 专题强化二：单账号0—1的30／60／90天执行路线
- 32.1 第0—7天：诊断与建模
- 验收
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2790
- 2796
platforms:
- platform_agnostic
stages:
- topic_planning
- publishing_distribution
- interview_shooting
content_type: checklist
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 选题
- 拍摄
- 定位
- 发布
- 剪辑
is_reusable_template: false
```

- 定位可被一句话复述；
- 有30条可拍选题；
- 有至少10条高置信度保底内容；
- 拍摄、剪辑和发布责任人明确。

## KB-XIXI-94EA3E644107｜生产策略

```yaml
title_path:
- 32. 专题强化二：单账号0—1的30／60／90天执行路线
- 32.2 第8—30天：内容模型测试
- 生产策略
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2803
- 2810
platforms:
- platform_agnostic
stages:
- topic_planning
- title_hook
- conversion
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 选题
- 开头
- 咨询
- 人设
is_reusable_template: false
```

- 以10—30条内容作为初轮样本；
- 每周至少覆盖拉新、专业、人设、案例四类功能；
- 保持平台、IP和基础形式相对稳定；
- 只对开头、选题、场景、时长等关键变量做有限测试；
- 每条记录内容数据和咨询质量。

## KB-XIXI-22DFEEDDCEEE｜目标

```yaml
title_path:
- 32. 专题强化二：单账号0—1的30／60／90天执行路线
- 32.3 第31—60天：稳定栏目与转化
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2822
- 2825
platforms:
- wechat_private
stages:
- topic_planning
- private_domain_crm
- live_streaming
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 转化
- 私域
- 直播
- 栏目
is_reusable_template: false
```

让有效内容能够重复，并验证私域、直播或产品承接。

## KB-XIXI-19481FE2F211｜必做动作

```yaml
title_path:
- 32. 专题强化二：单账号0—1的30／60／90天执行路线
- 32.3 第31—60天：稳定栏目与转化
- 必做动作
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2826
- 2836
platforms:
- wechat_private
stages:
- topic_planning
- engagement
- conversion
content_type: template
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 转化
- 评论
- 线索
- 私域
- 私信
- 直播
- 母题
- 栏目
- 复盘
is_reusable_template: false
```

1. 保留前30天表现最好的2—3个母题；
2. 将高表现结构固化为模板；
3. 增加案例、信任和产品异议内容；
4. 优化主页置顶内容；
5. 建立评论、私信和私域标签；
6. 试运行直播或集中答疑；
7. 小额放大自然数据和线索质量均较好的内容；
8. 形成周复盘机制。

## KB-XIXI-BE5D49F1520A｜33. 专题强化三：流量推广的五引擎系统

```yaml
title_path:
- 33. 专题强化三：流量推广的五引擎系统
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2862
- 2877
platforms:
- wechat_private
stages:
- topic_planning
- private_domain_crm
- paid_growth
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 选题
- 私域
- 直播
- 热点
- 投放
- 定位
is_reusable_template: false
```

**来源：第1、5、7课为主，第3课的选题与定位作为前置。**

流量推广不能被理解为“发完视频后买流量”。完整系统由五个相互连接的引擎组成：

```text
自然推荐引擎
＋搜索与长尾引擎
＋热点与事件引擎
＋直播与社交引擎
＋付费投放引擎
→ 私域与产品承接
→ 数据回流内容系统
```

## KB-XIXI-2885DE05457D｜搜索内容制作步骤

```yaml
title_path:
- 33. 专题强化三：流量推广的五引擎系统
- 33.2 引擎二：搜索与长尾流量
- 搜索内容制作步骤
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2929
- 2938
platforms:
- platform_agnostic
stages:
- topic_planning
- script_copy
- title_hook
content_type: checklist
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 关键词
- 评论
- 正文
- 标题
- 口播
is_reusable_template: false
```

1. 选择一个明确关键词或问题；
2. 让标题、首屏、口播前段和正文保持语义一致；
3. 直接回答问题，避免为了“悬念”隐藏主题；
4. 提供步骤、清单、判断标准和适用边界；
5. 在评论区补充常见追问；
6. 将同一关键词做成系列，而不是孤立一条；
7. 定期更新过时规则和数据。

## KB-XIXI-BE282D560527｜33.3 引擎三：热点与事件流量

```yaml
title_path:
- 33. 专题强化三：流量推广的五引擎系统
- 33.3 引擎三：热点与事件流量
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2954
- 2957
platforms:
- platform_agnostic
stages:
- topic_planning
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 热点
is_reusable_template: false
```

第1课将热点分为节日、事件和行业热点，并强调日常深跟、提前策划固定热点、及时处理突发热点。

## KB-XIXI-81EB79DE59FA｜热点四级判断

```yaml
title_path:
- 33. 专题强化三：流量推广的五引擎系统
- 33.3 引擎三：热点与事件流量
- 热点四级判断
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2958
- 2966
platforms:
- wechat_private
stages:
- topic_planning
- private_domain_crm
- live_streaming
content_type: guidance
evidence_labels:
- H1
status: historical_reference
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 热点
- H3
- H2
- H1
- H0
- 私域
- 直播
is_reusable_template: false
```

| 级别 | 判断 | 动作 |
|---|---|---|
| H0 无关 | 与IP能力和用户都无关 | 不跟 |
| H1 可解释 | IP能给出基础解释 | 快速知识型内容 |
| H2 有独特观点 | IP有经历、数据或利益相关 | 重点观点内容 |
| H3 可形成系列 | 热点将持续，且连接产品和用户行动 | 系列内容＋直播＋私域承接 |

## KB-XIXI-97C213F9DFF3｜热点风险

```yaml
title_path:
- 33. 专题强化三：流量推广的五引擎系统
- 33.3 引擎三：热点与事件流量
- 热点风险
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 2978
- 2986
platforms:
- platform_agnostic
stages:
- topic_planning
- risk_compliance
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 热点
- 风险
- 合规
is_reusable_template: false
```

- 信息源未经核验；
- 借公共事件过度营销；
- IP没有资格却输出强结论；
- 事实仍在变化却使用绝对措辞；
- 热点吸引的人群与业务完全偏离；
- 为速度牺牲合规和事实准确。

## KB-XIXI-F2B4C03613DD｜34.6 第五步：建立内容母库

```yaml
title_path:
- 34. 专题强化四：矩阵号从规划到放量的完整实施手册
- 34.6 第五步：建立内容母库
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 3257
- 3288
platforms:
- platform_agnostic
stages:
- topic_planning
- interview_shooting
- matrix_scaling
content_type: schema
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
- 矩阵
- 直播
- SRC-YYYYMMDD-
- 选题
- 热点
- 母题
- 放量
- 拍摄
- 切片
is_reusable_template: false
```

矩阵不应让每个账号各自临时想题。先建立统一内容母库：

```text
母题库
→ 选题库
→ 采访原始素材
→ 案例与证据库
→ 金句与观点库
→ 直播切片库
→ 产品异议库
→ 热点响应库
```

每条母素材需要唯一ID，以便追踪所有衍生内容。

```yaml
master_asset:
  source_id: "SRC-YYYYMMDD-001"
  source_type: "采访|直播|拍摄|案例|用户反馈"
  ip: ""
  master_topic: ""
  transcript: ""
  key_claims: []
  evidence: []
  sensitive_segments: []
  reusable_for_accounts: []
  derivative_ids: []
  rights_status: ""
```

## KB-XIXI-98AE896C5E37｜3.4 流量母题

```yaml
title_path:
- 三、核心术语表
- 3.4 流量母题
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4177
- 4180
platforms:
- platform_agnostic
stages:
- topic_planning
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 选题
- 母题
is_reusable_template: false
```

与IP高度绑定、可以长期重复表达、能够稳定吸引目标用户的一组核心议题。它不是单条选题，而是持续生产选题的上位主题。

## KB-XIXI-765BF5701B6F｜4.1 课程结构与学习目标

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.1 课程结构与学习目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4199
- 4221
platforms:
- xhs
- douyin
stages:
- topic_planning
- editing_packaging
- business_strategy
content_type: principle
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 小红书
- 选题
- 热点
- 抖音
- 商业
- 剪辑
is_reusable_template: false
```

第一课承担整套课程的职业认知与方法论导入，课件列出六个主题：

1. 未来IP的发展趋势；
2. IP孵化手的发展地图；
3. IP孵化手的真实晋升参考；
4. 抖音与小红书的平台区别；
5. 最快起号方法；
6. 如何让自己的爆款不过时。

本课的核心不是教授单一剪辑技巧，而是建立一条完整认知链：

```text
行业为什么需要IP
→ IP为什么需要专业内容团队
→ IP编导要负责什么
→ 编导如何升级为孵化手和项目流量负责人
→ 不同平台如何制定内容策略
→ 如何通过热点与持续选题建立增长
→ 如何把流量接入产品和商业闭环
```

## KB-XIXI-3C52AF921FE8｜4.3 什么是IP编导

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.3 什么是IP编导
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4274
- 4289
platforms:
- platform_agnostic
stages:
- topic_planning
- live_streaming
- interview_shooting
content_type: principle
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 选题
- 直播
- 拍摄
- 定位
- 剪辑
is_reusable_template: false
```

课程对IP编导的核心定义是：

> 未来每一个老板都会需要的一种职业，即IP项目流量总负责人。

课件进一步将其描述为能够贯通以下环节的高级流量人才：

- 策划定位；
- 选题；
- 拍摄；
- 剪辑；
- 运营；
- 直播；
- 变现。

## KB-XIXI-E4B44A8BBDAB｜4.3.1 IP编导不等于单一剪辑师

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.3 什么是IP编导
- 4.3.1 IP编导不等于单一剪辑师
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4290
- 4301
platforms:
- wechat_private
stages:
- topic_planning
- editing_packaging
- private_domain_crm
content_type: principle
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 剪辑
- 业务目标
- 选题
- 私域
- 直播
- 栏目
- 拍摄
is_reusable_template: false
```

单一剪辑师主要解决素材加工和成片交付。IP编导需要进一步回答：

- 账号为谁服务；
- IP的核心标签是什么；
- 哪些内容能够形成流量；
- 选择什么拍摄形式；
- 如何建立栏目和选题库；
- 如何通过运营、直播和私域承接；
- 内容结果如何服务业务目标。

## KB-XIXI-78E383F88809｜4.5.2 策划定位层

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.5 IP编导的能力地图
- 4.5.2 策划定位层
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4349
- 4356
platforms:
- platform_agnostic
stages:
- topic_planning
- business_strategy
- account_positioning
content_type: principle
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 栏目
- 定位
- 商业
is_reusable_template: false
```

- 梳理人物经历和专业优势；
- 判断目标用户；
- 确定内容方向与栏目；
- 选择对标账号；
- 规划阶段目标和商业承接。

## KB-XIXI-D57F739122AA｜4.5.3 内容层

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.5 IP编导的能力地图
- 4.5.3 内容层
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4357
- 4365
platforms:
- platform_agnostic
stages:
- topic_planning
- title_hook
- script_copy
content_type: principle
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 采访
- 选题
- 脚本
- 热点
- 开头
- 商业
- 人设
is_reusable_template: false
```

- 选题；
- 采访与追问；
- 脚本与开头设计；
- 人设表达；
- 热点结合；
- 商业信息自然植入。

## KB-XIXI-CA9FF29477C5｜阶段二：账号协作

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.6 职业发展地图
- 4.6.2 五阶段晋升参考
- 阶段二：账号协作
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4418
- 4425
platforms:
- platform_agnostic
stages:
- topic_planning
- script_copy
- editing_packaging
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 选题
- 文案
- 剪辑
is_reusable_template: false
```

- 参与过账号运营；
- 具备基础网感和相应技能；
- 课程薪资示例：8000元／月以下；
- 配合公司完成选题、文案、剪辑和运营；
- 多数情况下仍不是项目负责人。

## KB-XIXI-5B5E55464CF2｜4.7 课程案例：从执行者到商业IP操盘

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.7 课程案例：从执行者到商业IP操盘
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4462
- 4475
platforms:
- xhs
stages:
- topic_planning
- conversion
- business_strategy
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 热点
- 成交
- 定位
- 商业
- 小红书
- 选题
- 转化
- 直播
- 拍摄
- 剪辑
is_reusable_template: false
```

第一课用讲师个人经历和多个项目页面展示了一条能力升级路径。课程页面出现的关键节点包括：

1. 初到杭州时从较低薪资和执行工作起步；
2. 通过拍摄、剪辑、选题和项目实践积累案例；
3. 以“定位是否准确”解释商业IP的起点；
4. 用“3天起号、14天出现万赞内容”的项目说明首条内容和定位的重要性；
5. 用单条视频获得较高播放并带来大额订单的案例说明内容与成交的连接；
6. 用珠宝行业热点内容获得数百万播放并进入热榜，说明热点起号法；
7. 进一步服务企业家IP；
8. 用“单条视频带来50多个客户、14天形成高额成交”的案例说明“视频＋直播、流量＋转化”；
9. 最后以个人小红书账号和知识产品案例说明编导也可以建立自己的IP和产品。

## KB-XIXI-CB3A2C46DF47｜4.7.1 案例的正确学习方式

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.7 课程案例：从执行者到商业IP操盘
- 4.7.1 案例的正确学习方式
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4476
- 4489
platforms:
- platform_agnostic
stages:
- topic_planning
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
- agent
- 直播
- 热点
- 成交
- 定位
- 商业
is_reusable_template: false
```

Agent应提炼案例背后的能力链，而不是照搬数据：

```text
执行能力
→ 定位能力
→ 首条内容设计
→ 爆款与热点能力
→ 获客能力
→ 直播和成交协同
→ 个人IP与产品化
```

## KB-XIXI-04389D5B2E46｜事件热点

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.9 最快起号方法：热点起号
- 4.9.1 什么是热点
- 事件热点
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4562
- 4567
platforms:
- platform_agnostic
stages:
- topic_planning
content_type: principle
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 热点
is_reusable_template: false
```

- 热搜事件；
- 高考等公共事件；
- 影视、娱乐和社会话题。

## KB-XIXI-2ABF2D63DF85｜行业热点

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.9 最快起号方法：热点起号
- 4.9.1 什么是热点
- 行业热点
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4568
- 4574
platforms:
- platform_agnostic
stages:
- topic_planning
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 热点
is_reusable_template: false
```

- 财税行业的政策和新闻；
- 教育行业的社会事件与案例分析；
- 珠宝行业的明星红毯、产品和消费事件；
- 其他与IP专业方向直接相关的行业变化。

## KB-XIXI-ED559667932A｜4.9.2 为什么要蹭热点

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.9 最快起号方法：热点起号
- 4.9.2 为什么要蹭热点
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4575
- 4582
platforms:
- platform_agnostic
stages:
- topic_planning
content_type: principle
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 热点
is_reusable_template: false
```

课程给出三个主要目的：

1. 起号：热点本身已有注意力，能够帮助新账号获得初始曝光；
2. 出圈：让账号进入原有用户圈层之外；
3. 保持活跃：持续参与用户正在讨论的话题。

## KB-XIXI-99D9B9AAFF0B｜日常深跟热点

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.9 最快起号方法：热点起号
- 4.9.3 如何蹭热点
- 日常深跟热点
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4585
- 4591
platforms:
- platform_agnostic
stages:
- topic_planning
- account_positioning
content_type: principle
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 热点
- 人设
is_reusable_template: false
```

- 建立固定的信息源；
- 查看各大平台热点排行榜；
- 记录与自己行业、人设和产品相关的话题；
- 不追求“什么都跟”，优先跟与账号相关的热点。

## KB-XIXI-DFFB4E879A23｜提前策划固定热点

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.9 最快起号方法：热点起号
- 4.9.3 如何蹭热点
- 提前策划固定热点
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4592
- 4597
platforms:
- platform_agnostic
stages:
- topic_planning
content_type: principle
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 热点
- 选题
is_reusable_template: false
```

- 建立年度节日和事件日历；
- 对春节、七夕、国庆等可预判节点提前准备；
- 根据行业方向设计选题、场景和产品结合方式。

## KB-XIXI-6F4C764E4BE3｜及时处理突发热点

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.9 最快起号方法：热点起号
- 4.9.3 如何蹭热点
- 及时处理突发热点
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4598
- 4604
platforms:
- platform_agnostic
stages:
- topic_planning
- risk_compliance
- publishing_distribution
content_type: principle
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 热点
- 发布
- 风险
- 采访
- 脚本
- 拍摄
- 审核
is_reusable_template: false
```

- 判断信息是否可靠；
- 快速收集背景材料；
- 第一时间安排采访、脚本、拍摄和发布；
- 发布前进行事实、价值观和平台风险审核。

## KB-XIXI-098D9011E896｜4.9.4 什么是高级蹭热点

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.9 最快起号方法：热点起号
- 4.9.4 什么是高级蹭热点
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4605
- 4614
platforms:
- platform_agnostic
stages:
- topic_planning
- user_research
- business_strategy
content_type: principle
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 热点
- 需求
- 商业
- 人设
is_reusable_template: false
```

课程强调，高级蹭热点不是重复热点信息，而是完成三种结合：

1. **结合自身内容方向**：热点进入账号原有专业议题；
2. **结合变现产品**：热点能够自然连接产品、服务或客户需求；
3. **结合人设**：表达IP自己的态度、判断、经历和价值观。

课程举例涉及美妆、商业、财税、家庭教育、珠宝和情感等账号，说明同一个热点应被不同赛道重新解释。

## KB-XIXI-5B7AE91A14E6｜4.9.5 错误蹭热点

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.9 最快起号方法：热点起号
- 4.9.5 错误蹭热点
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4615
- 4623
platforms:
- platform_agnostic
stages:
- topic_planning
- risk_compliance
- account_positioning
content_type: risk_control
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 热点
- 风险
- 人设
is_reusable_template: false
```

- 热点与账号方向完全无关；
- 追得太晚，用户已经失去兴趣；
- 只复制别人，缺乏自己的观点；
- 表达与IP人设和价值观冲突；
- 为了流量盲目触碰高风险社会或公共事件；
- 没有核验事实，导致误导、侵权或违规。

## KB-XIXI-EA6958A9A666｜4.10 如何让爆款不过时：爆款日拱一卒

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.10 如何让爆款不过时：爆款日拱一卒
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4641
- 4644
platforms:
- platform_agnostic
stages:
- topic_planning
- title_hook
- analytics_review
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 选题
- 开头
- 复盘
is_reusable_template: false
```

课程使用“爆款日拱一卒”表达持续积累：爆款能力依赖长期建立选题、开头、案例、产品和复盘系统，不依赖偶然命中一条内容。

## KB-XIXI-F51C7755C597｜4.10.1 精品选题公式

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.10 如何让爆款不过时：爆款日拱一卒
- 4.10.1 精品选题公式
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4645
- 4663
platforms:
- platform_agnostic
stages:
- topic_planning
- engagement
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 选题
- 互动
is_reusable_template: false
```

课件思维导图列出的选题方向包括：

- 名人＋对比；
- 反认知；
- 钱＋变化；
- 反差，如“小钱办大事”；
- 猎奇揭秘；
- 场景感＋面子心理；
- 转运类话题；
- 对立角色扮演，如老板假装去面试；
- 亲人感动瞬间记录；
- 生活小技巧和鲜为人知的信息；
- 激起国家情怀的话题；
- 乡情＋比较＋互动；
- 最新消息＋未来预测；
- 通过明确文字命题引导用户进入内容。

## KB-XIXI-6D9E757E9183｜4.11.2 标准输出

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.11 本课Agent输入与输出
- 4.11.2 标准输出
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4741
- 4754
platforms:
- platform_agnostic
stages:
- topic_planning
- automation_workflow
- risk_compliance
content_type: principle
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- agent
- 风险
- 选题
- 转化
- 热点
is_reusable_template: false
```

Agent应输出：

1. IP所处行业阶段与账号阶段；
2. 当前更接近哪一级IP编导／孵化能力；
3. 能力缺口与优先补齐顺序；
4. 平台差异化策略；
5. 热点起号机会与风险；
6. 可用的精品选题方向；
7. 首条或下一条内容建议；
8. 流量、信任和转化的衔接方式；
9. 需要核验的时效性平台信息。

## KB-XIXI-D08F9E19C7C2｜4.13 第一课快速检查清单

```yaml
title_path:
- 四、第1课：心法认知篇
- 4.13 第一课快速检查清单
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4766
- 4778
platforms:
- wechat_private
stages:
- topic_planning
- engagement
- title_hook
content_type: checklist
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 热点
- 选题
- 转化
- 评论
- 私域
- 私信
- 直播
- 正文
- 标题
- 商业
- 剪辑
- 人设
is_reusable_template: false
```

- [ ] 已明确账号处于哪个发展阶段；
- [ ] 已区分剪辑师、IP编导、孵化手和项目流量负责人；
- [ ] 已检查是否有0—1项目和可验证结果；
- [ ] 已根据平台调整首帧、标题、前三秒和正文；
- [ ] 已建立热点日历和行业信息源；
- [ ] 热点与人设、受众、产品方向一致；
- [ ] 选题同时具备流量价值、用户价值和业务价值；
- [ ] 商业植入自然且可证明；
- [ ] 已设计评论、私信、直播或私域承接；
- [ ] 未把课程个案数据转化为普遍承诺。

## KB-XIXI-91D4AC847BD8｜5.8.2 素材分级

```yaml
title_path:
- 五、第2课：拍摄剪辑篇
- 5.8 素材管理与剪辑SOP
- 5.8.2 素材分级
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 4948
- 4967
platforms:
- platform_agnostic
stages:
- topic_planning
- publishing_distribution
- editing_packaging
content_type: sop
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 选题
- 发布
- 剪辑
- 人设
- agent
- 素材管理
- 采访
- 热点
- 拍摄
is_reusable_template: false
```

课程课件将素材划分为不同等级，判断维度包括：

- 选题强弱；
- 内容质量；
- 人设价值；
- 热点价值；
- 营销价值；
- 是否具备发布时效。

建议Agent使用以下分级：

| 等级 | 判断标准 | 处理方式 |
|---|---|---|
| A | 选题强、内容强、人设或营销价值明显 | 优先剪辑和发布 |
| B | 选题或内容有一项较强，可通过结构优化提升 | 修改后发布 |
| C | 流量一般，但有人设、信任或营销价值 | 作为补充内容 |
| D | 信息重复、表达不完整、无明确价值 | 暂不使用或二次采访 |

## KB-XIXI-0E81A8F023DD｜6.7 流量母题

```yaml
title_path:
- 六、第3课：账号定位策划篇
- 6.7 流量母题
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5179
- 5182
platforms:
- platform_agnostic
stages:
- topic_planning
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
- 母题
- 定位
is_reusable_template: false
```

流量母题是IP可以长期反复讲、用户一看到就能识别的核心议题。

## KB-XIXI-6AB9A8EBA67C｜6.7.1 形成方法

```yaml
title_path:
- 六、第3课：账号定位策划篇
- 6.7 流量母题
- 6.7.1 形成方法
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5183
- 5190
platforms:
- platform_agnostic
stages:
- topic_planning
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
- 母题
- 需求
- 定位
- 互动
is_reusable_template: false
```

1. 找到IP最强经历或资源；
2. 找到目标用户最强需求；
3. 观察哪些话题曾引发高互动；
4. 提炼为可持续的上位主题；
5. 在同一母题下持续更换案例、场景、冲突和表达角度。

## KB-XIXI-2A530431CF8E｜6.9 七类选题技巧

```yaml
title_path:
- 六、第3课：账号定位策划篇
- 6.9 七类选题技巧
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5209
- 5230
platforms:
- platform_agnostic
stages:
- topic_planning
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
- 选题
- 痛点
- 热点
- 定位
- 口播
- 剪辑
is_reusable_template: false
```

1. 追热点；
2. 抓痛点；
3. 制造或呈现矛盾；
4. 反认知；
5. 数字；
6. 喊话目标人群；
7. 造词。

课程中的造词示例类似：

```text
IP口播剪辑师
接单IP
向宇宙下订单
遇事不决先执行
玩的就是心跳
```

造词应服务于识别度，不能制造无法解释的空概念。

## KB-XIXI-072485E73549｜7.7 拍摄后复盘

```yaml
title_path:
- 七、第4课：采访实战教学
- 7.7 拍摄后复盘
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5394
- 5402
platforms:
- platform_agnostic
stages:
- topic_planning
- interview_shooting
- paid_growth
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 选题
- 拍摄
- 采访
- 直播
- 投流
- 复盘
- 剪辑
is_reusable_template: false
```

1. 立即记录高价值选题；
2. 按选题拆分素材；
3. 给剪辑人员明确每条视频的主题；
4. 未被选中的选题分析原因；
5. 继续补充直播、投流和产品承接内容；
6. 评估本次拍摄对IP的体力和情绪消耗。

## KB-XIXI-A48F43812BDC｜10.7 新号突围

```yaml
title_path:
- 十、第7课：编导IP打造、矩阵号与投放素材
- 10.7 新号突围
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 5979
- 5982
platforms:
- platform_agnostic
stages:
- topic_planning
- paid_growth
- matrix_scaling
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 热点
- 矩阵
- 投放
is_reusable_template: false
```

课程建议先研究市场内容缺口。案例中发现大多数操盘手IP只讲干货，很少追热点，于是通过热点内容形成差异并获得认可。

## KB-XIXI-E98AA0BFF59F｜15.2 采访检查

```yaml
title_path:
- 十五、快速检查清单
- 15.2 采访检查
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 6290
- 6299
platforms:
- platform_agnostic
stages:
- topic_planning
- interview_shooting
- analytics_review
content_type: checklist
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 选题
- 采访
- 拍摄
- 复盘
is_reusable_template: false
```

- [ ] 已了解人、事、观点；
- [ ] 已准备保底选题；
- [ ] 已准备追问链；
- [ ] 场地安全、安静、光线充足；
- [ ] 设备和收音已测试；
- [ ] 现场出现的新话题已记录；
- [ ] 拍摄后完成选题复盘。

## KB-XIXI-8FF7251878E8｜目标

```yaml
title_path:
- 深度模块：定位与策略深拆
- 定位与策略深拆-06｜内容母题与栏目系统
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 7215
- 7217
platforms:
- platform_agnostic
stages:
- topic_planning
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
- 母题
- 栏目
- 选题
is_reusable_template: false
```

把定位拆成可持续的母题、栏目和选题生成器。

## KB-XIXI-07FABC66613B｜案例化说明

```yaml
title_path:
- 深度模块：定位与策略深拆
- 定位与策略深拆-06｜内容母题与栏目系统
- 案例化说明
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 7239
- 7241
platforms:
- platform_agnostic
stages:
- topic_planning
- conversion
- paid_growth
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 栏目
- 母题
- 放量
- 定位
- 咨询
- 业务目标
- 销售
- 选题
- 转化
- 评论
- 线索
- 私信
- 成交
- 复盘
- 发布
is_reusable_template: false
```

假设团队正在为一个专业服务型IP执行“内容母题与栏目系统”。错误做法是直接复制同赛道爆款，并把播放量当作唯一目标。正确做法是先明确该IP的业务目标，例如获得高质量咨询；再收集过去20个客户问题、10条成功案例、近30条内容数据和销售反馈；随后生成两个互斥假设：A方案强调低门槛知识，扩大拉新；B方案强调复杂案例，提高线索质量。团队分别制作5条内容，保持人物、时长和发布节奏接近，只改变选题和证据密度。复盘时同时比较点击、停留、评论意图、私信质量和成交推进，而不是只比较播放量。若B方案播放较低但有效咨询更高，应将其保留为转化栏目，而不是因“没有爆”直接淘汰。

## KB-XIXI-383885192128｜内容策划深拆-02｜月度选题会SOP

```yaml
title_path:
- 深度模块：内容策划深拆
- 内容策划深拆-02｜月度选题会SOP
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 7517
- 7520
platforms:
- platform_agnostic
stages:
- topic_planning
content_type: sop
evidence_labels:
- C2
- E1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 选题
- E1
- C2
is_reusable_template: false
```

**知识来源与属性：** 第3课选题与第5课运营；[C2+E1]

## KB-XIXI-80533E7DFBB1｜前置输入

```yaml
title_path:
- 深度模块：内容策划深拆
- 内容策划深拆-02｜月度选题会SOP
- 前置输入
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 7524
- 7526
platforms:
- platform_agnostic
stages:
- topic_planning
- user_research
- engagement
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 销售
- 选题
- 评论
- 竞品
- 热点
- 复盘
is_reusable_template: false
```

数据复盘、搜索词、评论、销售问题、热点、竞品。

## KB-XIXI-E9CA711F8740｜目标

```yaml
title_path:
- 深度模块：内容策划深拆
- 内容策划深拆-03｜选题评分与淘汰机制
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 7597
- 7599
platforms:
- platform_agnostic
stages:
- topic_planning
- conversion
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 选题
- 转化
is_reusable_template: false
```

用用户价值、情绪、证据、差异和转化关联度筛选选题。

## KB-XIXI-5AC6F6BA5321｜目标

```yaml
title_path:
- 深度模块：内容策划深拆
- 内容策划深拆-04｜爆款选题的冲突结构
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 7673
- 7675
platforms:
- platform_agnostic
stages:
- topic_planning
- conversion
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 选题
- 转化
is_reusable_template: false
```

把普通观点转化为有矛盾、有代价、有结果的内容命题。

## KB-XIXI-DAB270C7B705｜前置输入

```yaml
title_path:
- 深度模块：内容策划深拆
- 内容策划深拆-04｜爆款选题的冲突结构
- 前置输入
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 7676
- 7678
platforms:
- platform_agnostic
stages:
- topic_planning
content_type: case
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 选题
is_reusable_template: false
```

行业常识、用户误区、案例冲突、反常识观点。

## KB-XIXI-8EFB235D6A6C｜内容策划深拆-05｜热点借势与热点边界

```yaml
title_path:
- 深度模块：内容策划深拆
- 内容策划深拆-05｜热点借势与热点边界
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 7745
- 7748
platforms:
- platform_agnostic
stages:
- topic_planning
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
- 热点
- E1
- C2
- C1
is_reusable_template: false
```

**知识来源与属性：** 第1、5课；[C1+C2+E1+外部补充]

## KB-XIXI-34CAD7C3AC09｜目标

```yaml
title_path:
- 深度模块：内容策划深拆
- 内容策划深拆-05｜热点借势与热点边界
- 目标
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 7749
- 7751
platforms:
- platform_agnostic
stages:
- topic_planning
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 热点
is_reusable_template: false
```

快速判断热点是否值得跟、如何与垂类关联、何时停止。

## KB-XIXI-4CFD834274D7｜案例化说明

```yaml
title_path:
- 深度模块：内容策划深拆
- 内容策划深拆-05｜热点借势与热点边界
- 案例化说明
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 7773
- 7775
platforms:
- platform_agnostic
stages:
- topic_planning
- conversion
- paid_growth
content_type: metric
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 热点
- 放量
- 咨询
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
- 发布
is_reusable_template: false
```

假设团队正在为一个专业服务型IP执行“热点借势与热点边界”。错误做法是直接复制同赛道爆款，并把播放量当作唯一目标。正确做法是先明确该IP的业务目标，例如获得高质量咨询；再收集过去20个客户问题、10条成功案例、近30条内容数据和销售反馈；随后生成两个互斥假设：A方案强调低门槛知识，扩大拉新；B方案强调复杂案例，提高线索质量。团队分别制作5条内容，保持人物、时长和发布节奏接近，只改变选题和证据密度。复盘时同时比较点击、停留、评论意图、私信质量和成交推进，而不是只比较播放量。若B方案播放较低但有效咨询更高，应将其保留为转化栏目，而不是因“没有爆”直接淘汰。

## KB-XIXI-8190BAEF58F4｜第11天｜内容测试与模型收敛

```yaml
title_path:
- 90天垂直账号实施路线图
- 第11天｜内容测试与模型收敛
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 14227
- 14234
platforms:
- platform_agnostic
stages:
- topic_planning
- publishing_distribution
- interview_shooting
content_type: risk_control
evidence_labels:
- C1
status: active
time_sensitive: false
requires_verification: false
risk_level: low
keywords:
- 复盘
- 发布
- 业务目标
- 采访
- 评论
- 禁止
- 热点
- 母题
- 拍摄
- 开头
- 定位
is_reusable_template: false
```

- **当天目标**：围绕按母题发布、控制变量、记录留存与评论、优化开头和证据完成一个可验收动作，不以“开会、讨论、继续优化”作为交付。
- **必做动作**：检查前一日数据与问题；选择一个最高优先级变量；完成内容、采访、拍摄、发布、承接或复盘中的一个闭环；把证据链接与结论写入项目日志。
- **当天产出**：至少包含一项可交付文件、一条可验证内容或一份数据结论。
- **判断标准**：动作是否直接减少一个关键未知；是否能在下一轮复用；是否与业务目标一致。
- **禁止事项**：临时更换定位；无证据复制热点；因单条数据波动否定整个模型；不记录素材和版本。
- **复盘问题**：今天新增了什么事实？哪个假设被支持或否定？明天只改哪个变量？

## KB-XIXI-39D455E3294F｜先判断问题属于哪一层

```yaml
title_path:
- 异常诊断与纠偏库
- 异常 01｜播放量低
- 先判断问题属于哪一层
source_id: xixi_course
source_file: XixiIP编导私教班_第1至7课_50万字符深度RAG知识库(3).md
source_lines:
- 17038
- 17046
platforms:
- platform_agnostic
stages:
- topic_planning
- publishing_distribution
- title_hook
content_type: guidance
evidence_labels:
- C1
status: active
time_sensitive: true
requires_verification: true
risk_level: medium
keywords:
- 账号标签
- 发布时间
- 销售
- 选题
- 私信
- 直播
- 母题
- 栏目
- 标题
- 放量
- 成交
- 开头
- 封面
- 审核
- 定位
- 发布
is_reusable_template: false
```

1. **业务层**：目标用户、产品和成交路径是否成立。
2. **策略层**：定位、母题、栏目和选题是否匹配。
3. **表达层**：开头、结构、证据、人物状态和画面是否清晰。
4. **分发层**：标题、封面、发布时间、账号标签和平台适配是否合理。
5. **承接层**：主页、私信、直播、客服、产品与销售是否连贯。
6. **执行层**：人员、工时、审核、素材和版本管理是否失控。
