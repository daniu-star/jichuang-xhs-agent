# V4.0 阶段三：视觉质量与整篇多图

- 日期：2026-11-17
- 范围：PRD V4.0 阶段三 P3-FR1—P3-FR6
- 原则：不改变阶段一素材合规、阶段二账号隔离与默认人工发布；真实发布仍未开启
- 提交：`a58cfaf feat: 阶段三整篇多图视觉学习与分镜质量评估`

> **口径更新（2026-11-24, R13）**：本项目已按用户决策移除 AI 生成内容标识（R6 删代码、R13 删 `content_assets.has_ai_label` 列，schema 29）。本文以下涉及“AI 标识 / has_ai_label / 标识检查单”的表述均为历史快照，不代表当前口径；当前口径见 `README.md` 与 `交付包说明.md`。


## 1. 交付内容

| 需求 | 实现 |
|---|---|
| 整篇多图 VLM | `visual_summary.py` 每篇最多 6 图、最多 5 篇、总上限 20；跳过单图/视频；新增 `note_summaries` 按篇汇总与全批 `common_patterns` |
| 风格 DNA | 新增 `style_dna`：visual_style/medium/palette/lighting/composition/layout/typography/information_density/sequence_pattern/borrowable/avoid；`prompt_context()` 引用 DNA |
| 3—9 张分镜 | `image_set.py` 的角色序列、每图独立 prompt/negative、统一 style bible；result/detail/compare/cta 防自拍/眼妆/回眸 |
| 模型与容错 | sunburst 主、flare/2.6 兜底；逐图 n=1；单图失败写入 errors 不阻塞其余；返回每图耗时与模型 |
| 质量评估 | 新增 `image_quality.py`：role_fit/realism/text_accuracy/no_repeat_selfie/no_fake_ui，五项均分 0—100；支持人工 1—10 分 |
| 单图重生成 | `POST /api/jobs/{id}/images/regenerate`，按 index/role 重建单张并替换；旧图保留待清理 |
| 素材衔接 | 生成结果写 `content_assets`，自动 selected/第一张封面/按角色 position；全部 AI 标识 |（历史快照，已失效：见文件头口径更新）

## 2. 数据库与接口

- schema **26**：`content_assets.generation_ms/quality_score/quality_json/manual_score`；迁移已应用到真实库（current=target=26）。
- 新增接口：
  - `POST /api/jobs/{job_id}/images/regenerate`
  - `POST /api/jobs/{job_id}/assets/{asset_id}/evaluate`
  - `PATCH /api/jobs/{job_id}/assets/{asset_id}/quality`
- 所有 job 级接口继续走 `_owned_job()` 账号归属校验。

## 3. 真实批次分析

- 批次：`b19075c350ab49909891d4bb855ea76c`
- 结果：`completed`、`analysis_mode=vlm`、`item_count=20`、`analyzed_count=20`、`note_count=4`、`note_summaries=4`、`style_dna` 已生成。
- 分析成功率：**20/20 = 100%**（满足 ≥95%）。
- 跳过 16 条单图/视频笔记（设计行为，不是失败）。
- 图片预处理多次 `HTTP 403`，回退原始 URL 后 VLM 仍成功；属于远程 CDN 防盗链，已在运行限制中记录。
- 本批 style DNA：`visual_style=手账拼贴`、`medium=[拼图, CG]`，内容偏 AIGC/教程，符合当前账号风格；不是实拍账号样本。

## 4. 9 图生成与质量

- 任务：job 16，`build_set(..., count=9, style="实拍质感")`，逐图 `n=1`。
- 结果：**9/9 成功，0 errors**，全部 `openai/gpt-image-2.5-sunburst`，1024×1536。
- 单图耗时：36.0—63.8 秒；首轮总耗时约 **396 秒**；4 张重生成另加 **164.2 秒**；UI/接口均显示单图与总耗时。
- 素材：9 张 selected、position 0—8、封面第一张、全部 AI 标识。（历史快照，已失效：见文件头口径更新）
- 质量评分（五项均分）：

| 角色 | 文件 | 分数 | role_fit | realism | no_repeat_selfie | 主要问题 |
|---|---|---:|---:|---:|---:|---|
| cover | gen-01-6.png | 72 | 72 | 63 | 74 | 手指僵硬、屏幕反光/透视不自然、AI 涂抹；重生成版 67 分，已保留旧版 |
| result | gen-01-8.png | 96 | 95 | 90 | 95 | 手中对比照片差异小、AI 水印 |
| detail | gen-01-12.png | 71 | 72 | 70 | 70 | 非整脸细节，但缺修图互动感、AI 水印 |
| detail2 | gen-01-23.png | 76 | 72 | 76 | 75 | 写实度改善，但偏原生瑕疵，与高 P 主题反差、缺工具关联 |
| detail3 | gen-01-17.png | 70 | 72 | 65 | 74 | UI 滑块/缩略图失真 |
| process | gen-01-24.png | 70 | 72 | 65 | 72 | 屏幕 UI 概念化、反光不足、按压形变生硬 |
| compare | gen-01-25.png | 94 | 92 | 88 | 90 | 左图双下巴纹理略显刻意、托腮手部边缘偏软 |
| checklist | gen-01-20.png | 92 | 95 | 88 | 80 | 屏幕对比动作完全一致、撕纸边缘偏 AI |
| cta | gen-01-21.png | 97 | 95 | 90 | 100 | 手部细节略模糊、AI 水印 |

- 均分 **82.0**；role_fit 均分 81.9；≥90 分 4 张，75—89 分 1 张，<75 分 4 张。
- 首轮 cover/process 评估超时（240s），重试后成功；随后针对 cover/detail2/process/compare 收紧角色提示并重生成 4 张（+164.2s），compare 由 88→94，detail2 由 70→76，process 66→70；cover 新图 67 分，低于旧版 72，已恢复旧封面。

### 4.1 三角色定向迭代（2026-11-17）

针对验收中 role_fit 偏弱的 cover/detail2/process，按实测成功候选回写 `image_set.py` 提示词（`PLAN_VERSION=6`），并用同一 rubric 重新评分：

| 角色 | 新文件 / 资产 | 分数 | role_fit | realism | 说明 |
|---|---|---:|---:|---:|---|
| cover | `gen-01-28.png` / #45 | 96 | 95 | 90 | 真实室内半侧脸举手机，屏内同脸前后对比；仍有屏幕占比偏小、手指边缘略平滑 |
| detail2 | `gen-01-31.png` / #54 | 95 | 90 | 88 | 面颊+下颌局部修后皮肤，边缘虚化手机显示原图；仍有下巴杂边、屏幕透视略生硬 |
| process | `gen-01-33.png` / #55 | 95 | 92 | 88 | 肩后俯拍拇指拖滑杆，屏幕轻微虚化，焦点在手指/边框；仍有 UI 虚焦、拇指略僵 |

- 最终选中 9 张并重排：45 cover 96 / 33 result 96 / 34 detail 71 / 54 detail2 95 / 36 detail3 70 / 55 process 95 / 44 compare 94 / 39 checklist 92 / 40 cta 97。
- 均分 **89.56**，role_fit≥80 为 **7/9**；全部 `has_ai_label=1`。旧图 32/42/43 已 unselected 并清理，未选候选图一并清理。（历史快照，已失效：见文件头口径更新）
- 剩余弱项：detail 71、detail3 70（role_fit 均为 72），未在本轮改动；严格“角色符合 8/9”只差 1 张，但 detail/detail3 仍需继续迭代。
- 本轮候选与评分均为 AI 评估，不代表人工终审；真实发布前仍需人工抽查。

## 5. 验收结论

| 验收项 | 结果 | 说明 |
|---|---|---|
| 新批次 ≥18 张、分析 ≥95% | 通过 | 20/20，100% |
| 9 图一次成功率 ≥90% | 通过 | 9/9，100% |
| 角色符合 ≥8/9 | 部分通过 | 角色齐全 9/9；VLM role_fit≥80 为 7/9（detail 71、detail3 70 未达 80）；cover/detail2/process 经定向迭代已升至 90+ |
| result/detail 不再自拍 | 基本通过 | result 非自拍；detail 为局部特写，但细节与文案关联仍弱 |
| compare 同人物同机位 | 通过（有保留） | 重生成后 94 分、selfie 90；左右同人同场景，左图双下巴纹理略刻意 |
| cta 留白 | 通过 | 远景留白，97 分 |
| 中文叠字无乱码/不遮脸/≤4 行 | 通过 | 本地 Pillow 叠字最多 4 行；首轮 process 的 56 分来自画面内 AI 报纸伪文字，重生成后已消除 |
| 总耗时/单图耗时可见 | 通过 | 396s / 36—64s，UI 展示 |
| 单张失败不影响其余 | 通过 | 逐图异常隔离，测试覆盖 |
| 全部 AI 标识 | 通过 | 9/9 `has_ai_label=1` |（历史快照，已失效：见文件头口径更新）

**结论：阶段三主链路已可用，达到“能生成一组 9 张角色图并评估/重生成”的目标；三角色定向迭代后均分 89.56、role_fit≥80 为 7/9，cover/detail2/process 均已达到 90 分以上。严格“角色符合 8/9”仍差 1 张（detail 71、detail3 70），AI 水印与局部真实感仍需继续迭代。**

## 6. 测试与验证

- 新增 `tests/test_v4_phase3_visual.py` 4 passed。
- `tests/test_v3_static_ui.py` 16 passed（追加 3/5/7/9、分镜/质量徽章/重生成断言）。
- 视觉/分镜/素材/发布/静态定向 **51 passed**；角色提示收紧后复跑 `test_v3_image_set/test_v4_phase3_visual/test_v3_static_ui` **25 passed**；三角色提示回写后复跑 `test_v3_image_set/test_v3_visual_summary/test_v4_phase3_visual/test_v3_static_ui` **39 passed**。
- 全量：**578 passed, 2 skipped in 648.43s**，exit code 0。
- Playwright：素材清理后工厂页 9 张素材、9 张 selected、质量/模型/耗时徽章、9 个评估/重生成按钮、数量 3/5/7/9、无 pageerror；截图 `验收记录/ui-paths/phase3-factory.png`（已刷新）。
- 服务：schema 26/26、43 表、health 200；`readiness=degraded` 仅因 `ENABLE_XHS_PUBLISH=false` 与 ops_gate 数据不足。

## 7. 已知限制与后续

- VLM cover/process 首次评估 240s 超时；已支持重试，后续可加超时预算/异步评估队列。
- 9 图仍有 AI 水印、塑料皮肤/手部问题；本地叠字已绕开中文乱码，但无法消除模型画面内文字。
- compare 已从正面自拍拼图改善为同机位修前/修后对照（94 分），但仍需人工核对人物一致性。
- detail2 已迭代至 95 分（面颊/下颌局部 + 虚化手机），detail3 仍为 70 分、UI 滑块/缩略图失真；detail/detail3 的角色约束仍需继续收紧。
- 本批分析 16 条单图/视频被跳过；如需更高视觉样本覆盖，应优先采集多图图文。
- 真实自动发布仍关闭；阶段四未开始。

## 8. 变更文件

- 修改：`app/db.py`、`app/main.py`、`app/schemas.py`、`app/services/asset_sets.py`、`app/services/image_set.py`、`app/services/integrations.py`、`app/services/visual_summary.py`、`app/static/app.js`、`app/static/styles-v2.css`、`tests/test_v3_background_tasks.py`、`tests/test_v3_static_ui.py`、`tests/ui/paths.py`
- 新增：`app/services/image_quality.py`、`tests/test_v4_phase3_visual.py`、本验收文档
