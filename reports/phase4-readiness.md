# 阶段四实施准备方案

日期：2026-11-17
基线：`e80bd7e`（阶段三三角色迭代后）
性质：**准备方案，不包含阶段四代码**。确认后再进入实施。

> **口径更新（2026-11-24, R13）**：本项目已按用户决策移除 AI 生成内容标识（R6 删代码、R13 删 `content_assets.has_ai_label` 列，schema 29）。本文以下涉及“AI 标识 / has_ai_label / 标识检查单”的表述均为历史快照，不代表当前口径；当前口径见 `README.md` 与 `交付包说明.md`。


## 1. 当前基线

- 阶段三已提交：`a58cfaf`（视觉学习/分镜/质量评估）、`20602c5`（验收）、`796f089` + `e80bd7e`（cover/detail2/process 三角色迭代）。
- job 16 选中 9 张，均分 **89.56**，role_fit≥80 **7/9**；剩余弱项 detail 71、detail3 70。
- 全量 **578 passed / 2 skipped**；三角色提示回写后定向 39 passed。
- schema **26**；真实自动发布仍关闭，发布前仍以人工确认为准。

## 2. 阶段四 PRD 范围

目标：从“一篇篇生成”变成“有节奏地运营”，知道本周发什么、发后效果如何、每篇成本多少。

- P4-FR1 内容日历：周/月视图、状态流转、拖拽改期、到点提醒。
- P4-FR2 笔记级指标：每篇关联封面/标题/钩子，24h/72h/7d 快照。
- P4-FR3 复盘建议：按封面/标题/钩子/结构比较，输出“可复用/需调整”，带样本量与置信度。
- P4-FR4 成本观测：token、图片张数、耗时、重试成本，日/周/单篇。
- P4-FR5 发布前检查单：AI 标识、图片顺序、标题长度、违禁词、账号确认，复用阶段一/二。（历史快照，已失效：见文件头口径更新）

不包含：自动发布、跨平台日历、评论/私信收件箱。

## 3. 现有能力与差距

可复用：

- `publish_outcomes_v2`：已有 24/72/168 窗口、`content_job_id`、`account_id`、views/likes/collects/comments/shares、来源等级。
- `publish_sessions.platform_url`：可关联已发布笔记 URL。
- `creator_insights.py`：按账号读取创作者真实数据，带缓存与手动兜底思路。
- `ops.py`：已有日报/周报、checkpoint、gate、scheduler；`scheduler` 已有每日任务框架。
- 阶段一/二：AI 标识、素材顺序、账号确认、发布安全检查。（历史快照，已失效：见文件头口径更新）

主要差距：

- 没有 `content_calendar`、`note_metrics`、`usage_events` 三张表。
- 没有周/月日历 UI、拖拽改期、到点提醒。
- 复盘只有运营日报级，没有“单篇 job 关联封面/标题/钩子 + 24h/72h/7d”视图。
- 生成/分析调用没有统一 usage 记录，无法算单篇/单图成本。
- 发布前检查分散在 content_gate、publish_issues、UI，未形成单篇检查单 API。

## 4. 建议实现方案

### 4.1 schema 27（一次迁移）

```sql
content_calendar(
  id TEXT PRIMARY KEY,
  job_id INTEGER NOT NULL REFERENCES content_jobs(id),
  account_id TEXT NOT NULL DEFAULT 'default',
  planned_at TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'idea',
  channel TEXT NOT NULL DEFAULT 'xhs',
  note TEXT NOT NULL DEFAULT '',
  reminded_at TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
note_metrics(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  job_id INTEGER NOT NULL,
  publish_session_id TEXT NOT NULL DEFAULT '',
  note_url TEXT NOT NULL DEFAULT '',
  captured_at TEXT NOT NULL,
  window_hours INTEGER NOT NULL,
  views INTEGER, likes INTEGER, collects INTEGER, comments INTEGER, shares INTEGER,
  cover_asset_id INTEGER,
  title TEXT NOT NULL DEFAULT '',
  hook TEXT NOT NULL DEFAULT '',
  source TEXT NOT NULL DEFAULT 'creator',
  raw_json TEXT NOT NULL DEFAULT '{}',
  UNIQUE(publish_session_id, window_hours)
);
usage_events(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  job_id INTEGER,
  account_id TEXT NOT NULL DEFAULT 'default',
  provider TEXT NOT NULL DEFAULT '',
  model TEXT NOT NULL DEFAULT '',
  operation TEXT NOT NULL,
  images INTEGER NOT NULL DEFAULT 0,
  tokens_in INTEGER NOT NULL DEFAULT 0,
  tokens_out INTEGER NOT NULL DEFAULT 0,
  latency_ms INTEGER NOT NULL DEFAULT 0,
  retry INTEGER NOT NULL DEFAULT 0,
  cost_micros INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL
);
```

说明：

- 日历状态用代码值 `idea/draft/review/ready/published`，UI 映射“想法/初稿/待审/待发布/已发布”。
- `note_metrics` 以 `publish_session_id + window_hours` 去重；先回填 `publish_outcomes_v2` 历史数据，后续采集双写到新表，旧表保留兼容。
- `cost_micros` 允许为空/0；没有配置价格时显示“未定价”，不编造金额。
- 索引：`(account_id, planned_at)`、`(job_id)`、`(account_id, captured_at)`、`(job_id, created_at)`。

### 4.2 后端服务

- 新增 `app/services/content_calendar.py`：CRUD、按周/月查询、状态流转校验、拖拽改期、到期提醒查询；不允许自动发布。
- 新增 `app/services/note_metrics.py`：从 `publish_outcomes_v2`/`creator_insights`/手动录入归一化，按窗口 upsert，关联 job 的当前封面、标题、钩子。
- 新增 `app/services/usage_events.py`：`record()` + `summary()`；在 `job_images_generate`、`visual_direction`、`image_quality`、`topic_tasks`、`job_drafts`、`publish/confirm` 等边界记录耗时、图片数、重试；无法归属 job 的记录 account 级。
- 新增 `app/services/note_review.py`：同账号内按封面/标题/钩子/结构分组比较；样本 <10 返回“观察中”，附样本量与置信度，不做因果承诺。
- 新增 `app/services/preflight.py`：聚合现有 `content_gate`、AI 标识、图片顺序/封面、标题长度、违禁词、账号确认，输出单篇检查单；不改现有发布安全门。（历史快照，已失效：见文件头口径更新）

### 4.3 API

- `GET/POST/PATCH/DELETE /api/calendar`；`GET /api/calendar?from=&to=`；`PATCH /api/calendar/{id}` 支持改期/状态；`GET /api/calendar/reminders`。
- `GET /api/jobs/{id}/metrics`；`POST /api/jobs/{id}/metrics/capture`；`POST /api/jobs/{id}/metrics/manual`。
- `GET /api/jobs/{id}/review`；`GET /api/ops/cost?from=&to=&job_id=`。
- `GET /api/jobs/{id}/preflight`。
- 所有 job 级路由继续走 `_owned_job()`，账号隔离不回退。

### 4.4 前端

- 在“运营日报”页新增三个标签：**日历 / 笔记复盘 / 成本**。
- 日历：周/月切换，卡片状态色，拖拽改期，点击打开 job；到点提醒用页面内 toast + 可选浏览器 Notification，不自动发布。
- 笔记复盘：每篇显示封面缩略图、标题、钩子、24h/72h/7d 指标、来源与置信度；手动录入入口。
- 成本：本日/本周/单篇/单图；显示 token、图片数、耗时、重试；无价格显示“未定价”。
- 检查单：在发布中心第三步显示同源 checklist，不新增第二套规则。

### 4.5 测试策略

- 迁移：schema 27、FK、索引、历史回填、`PRAGMA foreign_key_check`。
- 服务：日历 CRUD/状态非法流转/改期；指标 upsert 去重/窗口；样本 <10 观察中；usage 汇总；preflight 与现有 gate 一致。
- API：账号 A/B 隔离、跨账号 404、参数校验、时间范围。
- UI：Playwright 日历拖拽、状态切换、提醒 toast、复盘面板、成本面板、检查单。
- 回归：现有 578 tests + 阶段四新增；全量后再提交。

## 5. 实施顺序（建议 4 个迭代）

1. **M1 数据与服务（约 3—4 天）**：schema 27、三个服务、回填、单测；不碰 UI。
2. **M2 日历 UI（约 3—4 天）**：周/月视图、拖拽、状态、提醒；Playwright。
3. **M3 指标与复盘（约 3—4 天）**：采集/手动录入、单篇指标、样本量与置信度、复盘面板。
4. **M4 成本与检查单（约 2—3 天）**：usage 接入、成本面板、preflight 聚合、文档、全量、提交。

## 6. 验收对照

- 7 天日历可创建、状态流转正确、到点提醒可见。
- 已发布笔记 100% 关联 job/封面/标题；24h/72h/7d 各至少 1 次快照。
- 成本面板本日/本周/单篇/单图可查，与 usage 记录一致；无价格明确标注。
- 复盘建议标注样本量/置信度；<10 篇显示“观察中”，不出现“保证爆款”。
- 发布前检查单覆盖 AI 标识、图片顺序、标题长度、违禁词、账号确认。（历史快照，已失效：见文件头口径更新）
- 真实自动发布仍关闭；日历只提醒，不自动点发布。

## 7. 风险与处理

- 创作者接口不稳定 → 手动录入兜底，记录 `source`，不静默补数。
- 样本量小 → <10 篇只观察，不给结论；置信度明示。
- 日历增加负担 → 从“已生成内容”一键加入；默认只要求 planned_at。
- 多 worker 重复提醒 → 提醒状态写 `reminded_at`，按账号+日期幂等。
- 成本价格缺失 → 只记 usage；价格配置化，缺失显示“未定价”。

## 8. 需要确认的 4 个决策

1. **提醒方式**：默认页面内 toast + 可选浏览器通知；是否还需要桌面/邮件提醒？
2. **日历粒度**：默认“一篇 job 一个计划位”，同一 job 不重复排期；是否允许同一 job 多平台/多时段？
3. **指标来源**：默认创作者数据优先 + 手动录入兜底；是否允许只手动录入？
4. **成本口径**：默认记录 usage，只有配置单价才显示金额；是否接受“未定价”而不是估算？

## 9. 建议的下一步

先确认上述 4 个决策，再按 M1 开始。M1 只加 schema/服务/测试，不改 UI；M1 通过后再进入日历 UI，避免一次性大改。
