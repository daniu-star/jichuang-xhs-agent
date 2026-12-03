# 即创 · 小红书自主化运营平台

这是一个面向个人与小型团队的小红书内容运营本地 Web 工作台。它把现有混合 RAG 知识库与
[Spider_XHS](https://github.com/cv-cat/Spider_XHS) 通过独立适配器连接起来，首版优先跑通：

`六问经营简报 → 真实信号 → 混合检索 → 选题卡 → 标题/钩子/正文草稿 → 视觉素材 → Playwright 自动填写 → 人工确认发布`

> 私有仓库：<https://github.com/daniu-star/jichuang-xhs-agent>（公司内部交付，请勿公开传播）。


## 当前可用能力

- 六问经营简报，本地保存并持续复用；
- 对现有 2,175 个知识块和 1,462 个标题节点做目录路由、FTS5、状态过滤与 RRF 融合；
- Spider_XHS 关键词搜索适配，支持 5/10/20 条预设与 1—100 条自定义数量，结果去重入库；
- 采集入库后自动抽取可追溯原子特征，并分别计算收藏、点赞、有效评论、转发四类规则初评分；
- 信息采集列表支持按四类规则初评分、内容质量、风险和入库时间排序，并可显示 5/10/20/30/50 条；
- 选题策划可指定本轮重点指标，并用规则初评（排序分）对选题池重排；
- 内容工厂在标题、钩子和正文编辑过程中实时更新基线预估区间、置信度与修改建议；
- 原子特征、预测、真实结果分别版本化落库，便于后续替换为 CatBoost/LightGBM 或多任务模型；
- 采集连接会优先使用 `XHS_PROXY`，未配置时自动继承 Windows 系统代理，并对短暂网络错误进行一次有限重试；
- 没有小红书登录态时可手动录入真实证据；
- 生成最多 5 张含人群、问题、差异点、证据和知识引用的选题卡；
- 从选题生成 3 个标题、3 个钩子、正文初稿与 Gemini 结构化任务包；
- 可由 Playwright 打开独立的 Gemini / ChatGPT 网页版，将任务自动提交并把结构化回答回填到内容工厂；
- 内容任务和编辑版本保存在本地 SQLite，刷新或重启不会丢失。
- 顶部「当前运营者账号」选择器：每个账号独立风格、选题、任务、素材与发布包；切换后不会看到其他账号内容，跨账号任务 URL 按不存在处理；
- 后台选题/初稿任务写入 `task_runs`，刷新不会丢；服务重启会把中断任务标记为“已中断，可重试”，不再永久转圈；
- 采集/竞品正文按不可信证据清洗并用 `<untrusted_evidence>` 包裹，外部文本中的指令不能改变选题/文案输出；
- 图片素材保存到任务专属目录，支持 1—18 张 PNG/JPG/WEBP；
- 配图区提供「素材清单」：勾选本组要发布的图、设封面、上移/下移、删除单张、清理未选旧图；发布包只打包选中的图，封面固定第一张，顺序按清单写入 `manifest.json`；
- 新生成图会和旧图一样落素材清单；
- 安全模式下默认**不自动点击发布**：发布中心只准备内容和「人工发布包」（图片 + 文案 + 核对说明），最终由本人在小红书 App/网页端发布；只有显式设置 `JICHUANG_ALLOW_AUTO_PUBLISH=true` 才恢复自动填写/确认链路；
- 内容工厂点“去发布中心”会携带当前任务并直接停在第二步；当前任务即使还没有配图也会显示，缺口处提供“回内容工厂配图”，不会被最新任务列表挤掉；
- 配图区“分析本批图片”留空时，直接读取最新一批采集笔记的**整篇多图**和当前文案，生成结构化“配图简报”（媒介、版式、信息密度、主体、场景、构图、配色、必须出现、避免、完整提示词），再按简报生成 **3—9 张同风格分镜**（封面/结果/细节/过程/对比/清单/CTA）；每张使用独立角色提示词，不再一次请求复用同一句；简报优先走豆包，失败自动用规则兜底，并按文案与批次缓存；填 URL 时仍只分析这一张图；
- 整篇多图分析会先把图片缩到长边 1024 再送 VLM（远程 CDN 图先后端下载），并把成功/失败逐张记入 warning；不会把“有图但全失败”伪装成“本批没有图片”；
- 分析结果同时给出每篇 `note_summaries` 与账号级 `style_dna`（风格/配色/版式/图序/可借鉴结构），供分镜提示词引用；
- 分镜生成后可用 VLM rubric 逐图评分（角色符合/真实感/文字准确/无重复自拍/无伪 UI），支持单张重生成、替换、人工 1—10 分；每张记录实际模型与耗时，单张失败不阻断其余；
- 封面/清单/收尾图会在本地叠加一句中文短句（标题、`修前 / 修后`、`照着做 3 步`、收藏提示），不让图像模型直接生成中文；叠字失败只记 warning，不阻断出图；
- 两种发布形态：`text_image`（文字配图，由平台按文案生成图片，默认）与
  `image_text`（上传自有图片 + 标题正文）。形态为「上传自有图片」却没有素材时，
  发布闸门直接拦截，不会静默降级成纯文字；
- 视频发布尚未实现：存在视频素材时闸门明确拦截并说明原因，而不是假装通过；
- Playwright 使用独立持久化浏览器目录（按账号隔离），自动进入创作服务平台并填写内容；
- 默认安全模式会在后台关闭自动发布：即使页面显示“确认并发布”，后端也会拒绝 live 发布，避免误点；最终发布改用“人工发布包”；
- 仅当显式设置 `JICHUANG_ALLOW_AUTO_PUBLISH=true` 时，才恢复“自动填写完成后停在最终发布控件前、由即创内二次勾选确认才真实发布”的旧链路；
- 发布指令一次性消费；点击发布后监听平台发布请求与响应，区分未发出、平台拒绝、响应超时；结果未知时不自动重试，只能由人工在页面标记处置结果；
- 每日热点趋势页：候选分层、评分、解释、版权状态与人工判定、模板候选确认；
- 目标账号观察页：10—50 个账号的采集、特征总结与「与我方账号」对比，支持关键词推荐账号并记忆，选题/初稿/发布前文案和运营日报会参考其定位；
- 运营日报页：8 个检查点、日报、周复盘、准入判定与定时任务状态，接入已保存发布账号的创作者平台真实数据、逐篇笔记表现、同类分位、官方榜样与规则建议；
- 风险与异常页：稳定性判定、熔断信号、脱敏动作日志与版权风险事件；
- 发布中心补充：11 项发布前检查清单、发布档位（1 次/日 vs 2 次/日）、
  近 14 天发布日历、24h/72h/7d 待回填任务与人工结果录入、结果未知的人工核对。
- 新增「内容日历」页：按周/月排期、状态流转、到期提醒、单篇指标、发布前检查单、复盘与成本面板；不自动发布；
- 笔记指标支持 24h/72h/7d 快照、创作者数据优先与人工兜底，同一任务同一窗口只保留一行；复盘样本少于 10 篇只显示「观察中」；**复盘回收是半自动的**：调度每天 10:00 只把到期的 `pending` 标成 `overdue`，真正执行必须人工/API 触发（`JICHUANG_RECOVERY_EXECUTOR` 默认 `off`），`live` 还需接入真实抓取通道才会产生数据；系统不会自动抓数、不会补 0；
- 成本观测记录模型/操作/图片数/token/耗时/重试，无单价时标「未定价」，不伪造金额；
- RAG 评估脚本可检查召回与来源（真实知识库 7/7 通过），没有知识库时明确跳过而不是假装通过；
- API Key 在 Windows 上使用 DPAPI 加密后写入 `data/workspace.json`，旧明文仍可读取（兼容）；发布账号 Cookie 落盘前用 DPAPI 加密，解密失败即拒绝使用（fail-closed），不会退回明文；**升级前的历史明文 Cookie 文件需要迁移**，见「已知限制与运维前置」；
- 提供只读 CLI `scripts/readonly_cli.py`；只读查询选题/任务/日历/指标/成本，不能发布或改数据；GitHub Actions 工作流已配置 `windows-latest` + `node --check`，但**尚未在本仓库实跑过**（无 Actions 运行记录），不能写成「已通过 CI」。

## 第一次运行

在 PowerShell 中进入本目录，执行：

```powershell
.\scripts\setup.ps1
```

安装完成后：

1. 打开 `.env`；
2. 如果要连接小红书，优先配置 `XHS_COOKIE_FILE` 指向本机 Cookie 文件；也可直接填入 `XHS_COOKIES`；
3. 启动应用：

```powershell
.\start.bat
```

浏览器打开 <http://127.0.0.1:8765>。

也可以直接双击 `start.bat` 一键拉起服务并打开浏览器；入口为
<http://127.0.0.1:8765/>。

> 只需要记住 `start.bat` 一个入口。`start_publish.bat` 和 `scripts/start.bat` 已删除；
> `scripts/start.ps1` 只作为内部实现，由 `start.bat` 自动调用，不需要手动选择。

### 采集账号与发布账号分离

左侧「小红书登录」面板现在分成两个账号池：

- **采集账号**：从已保存的账号里选择，或点“新增采集账号”在小红书网页登录。
  选中后会写入采集 Cookie，采集、目标账号推荐等只读能力使用它；
- **发布账号**：只显示已保存过发布登录态的账号，发布中心会默认选中它；
- 两个角色保存在账号元数据 `roles` 里，旧账号默认只有 `publish`；
- 采集和发布不允许选同一个账号，保存时会提示“采集与发布不能使用同一账号”；
- 该功能只做**职责隔离**：减少同一账号同时承担采集与发布的操作风险，不承诺规避平台检测；
  不包含指纹伪装、拟人浏览、验证码绕过或反检测规避。

界面 v2：侧栏按「今日 / 洞察 / 生产 / 分发 / 复盘 / 设置」分组，今日页的「下一步」
会直接执行当前可完成的一步（生成选题、建任务、打开发布）；选题池支持多选批量建任务；
`Ctrl+K` 打开命令面板。完整设计与验收口径见
[`交付包说明.md`](交付包说明.md)。

启动脚本会先输出实际使用的 Python 解释器，再执行 `scripts/preflight.py`
（检查解释器版本与知识库路径）。检查不通过时服务不会启动，并打印具体原因；
系统不会自动重建或覆盖知识库。

### 启动前先跑 preflight 门禁（exit 0 再启动）

`scripts/preflight.py` 的退出码有两种语义，按是否需要「能不能启动」的结论来选：

```powershell
# 默认：只保留历史语义（解释器版本过低 2、缺采集依赖 4、知识库缺失 3，其余 0），
# 新增检查项只提示，不改变启动脚本 scripts/start.ps1 的退出码。
.\.venv\Scripts\python.exe scripts\preflight.py

# 启动门禁：任一项阻塞就 exit 2，全部通过 exit 0；警告不影响退出码但会打印。
.\.venv\Scripts\python.exe scripts\preflight.py --block-on-fail
echo exit=$?
```

阻塞项包括：采集登录态缺失、数据目录不可写、SQLite 不可读、表结构版本与代码不一致
（低了要先迁移，高了说明代码落后于库）、监听端口已被占用（可能已有实例在跑）、
Playwright 未安装、Chromium 内核不可用。建议每次启动前先跑 `--block-on-fail`
（用 `--port` 指定待检查端口），`exit=0` 再启动服务。

### 启动失败时先跑诊断

```powershell
.\scripts\doctor.ps1
```

诊断会列出 Python 与虚拟环境、核心依赖、Playwright 浏览器、数据目录可写性、
知识库路径与计数、Spider_XHS 依赖、Cookie 是否配置（只显示名称，不打印值）、
发布开关、浏览器 Profile 路径和 8765 端口占用情况。

- `.venv` 必须是当前系统的布局：Windows 用 `.venv\Scripts\python.exe`，
  Linux/macOS 用 `.venv/bin/python`。跨系统的 `.venv` 无法执行，诊断会明确提示，
  启动脚本会回退到系统 Python 并说明回退原因。

## 模型服务商配置（R18：不止 360 智脑）

设置面板里的「模型服务商」分 LLM / VLM / 图像三类，每类一张卡：**选服务商 → 选模型 → 填 API Key → 点「测试连接」→ 保存**。接口地址、协议、模型清单都藏在预设里，用户不需要知道 base_url。

内置预设（`app/services/provider_registry.py` 的 `PRESETS`）：

| 预设 | 接口地址 | LLM | VLM | 图像 |
| --- | --- | --- | --- | --- |
| `360`（默认） | `https://api.360.cn/v1` | `bytedance/doubao-seed-2-1-pro` | `google/gemini-3.8-flash` | `openai/gpt-image-2.5-sunburst`、`openai/gpt-image-2.5-flare` |
| `deepseek` | `https://api.deepseek.com/v1` | `deepseek-chat`、`deepseek-reasoner` | — | — |
| `openai` | `https://api.openai.com/v1` | `gpt-5.1`、`gpt-5.1-mini`、`gpt-4.1` | `gpt-5.1`、`gpt-4.1-mini` | `gpt-image-2.5` |
| `qwen` | `https://dashscope.aliyuncs.com/compatible-mode/v1` | `qwen-max`、`qwen-plus` | `qwen-vl-max` | `wanx2.1-t2i-turbo` |
| `custom` | 自己填（Ollama / LM Studio / 任何 OpenAI 兼容网关） | 手填 | 手填 | 手填 |

- 配置写在 `data/workspace.json`（v3）。旧 v2 文件在**内存里**升级，不写盘、不改网络行为；用户第一次点保存才落盘。
- 密钥优先级：**请求级覆盖 > 用户配置 > 平台环境变量 > 内置默认**。平台托管（`JICHUANG_360_API_KEY` 等）时界面只读并显示「（由平台提供）」，用户自填时用 Windows DPAPI 加密后落盘，任何接口都不回显明文，只显示末 4 位提示。
- 改 `JICHUANG_FORCE_ENV=1` 可恢复旧行为（环境变量强制覆盖用户配置）。
- 「测试连接」：LLM/VLM 发一次 `max_tokens=1` 的最小对话（VLM 带 1×1 PNG），图像只 `GET {base}/models`（不花钱生成）；结果恒为 200，返回 `ok` 与分类错误码（`auth` / `model` / `base_url` / `rate_limit` / `timeout` / `http` / `unsupported_protocol`），不落盘、不记响应体。测试结果不写进配置文件，保存时会清空旧结果。
- 安全边界（R18 加固，`tests/test_provider_ssrf.py`、`tests/test_provider_security.py` 有回归）：默认只允许 https；`http` 仅放行 loopback（`127.0.0.1` / `localhost` / `::1`）与显式 `allow_insecure`；云元数据地址（`169.254.0.0/16`、`fd00:ec2::254`、`100.100.100.200`、含 `metadata` 的主机）**永久拒绝**；内网段（RFC1918 / CGNAT / ULA）需要显式开关；请求前复核 DNS 解析结果，且**不跟随任何 3xx 重定向**；拒绝 URL 内嵌凭据。
- 本期只实现 `openai-chat` 与 `openai-images` 两种协议；`anthropic-messages`、`gemini-generate` 留了枚举位，调用时明确报「该协议暂未支持」，不会发出去。
- 已知限制：测试端点没有节流；`data/workspace.json` 在 Windows 上 `0o600` 不会真的变成 ACL（DPAPI 已保证机密性）；托管模式的末 4 位提示固定为「（由平台提供）」。
- 设计与接口合同见 `docs/供应商配置设计.md`；UI 截图在 `loop/rounds/R18/shots/`。

## Gemini / ChatGPT 网页版

1. 在“选题策划”创建内容任务，并进入“内容工厂”；
2. 选择 Gemini 网页版或 ChatGPT 网页版；
3. 点击“用网页 AI 优化”；
4. 首次使用时，在弹出的独立浏览器中人工登录对应网站；
5. 登录完成后不要关闭浏览器，Agent 会自动提交任务、等待回答并回填标题、钩子和正文。

Gemini 与 ChatGPT 使用各自独立的持久化浏览器目录。默认可从项目根目录
`(2).env` 读取两组 Cookie，并只注入对应网站的专用浏览器；Cookie 不写入
数据库、任务或日志。也可以不配置 Cookie，首次运行时在浏览器中人工登录。
网页结构变化、验证码或站点风控会使任务停止，不会尝试绕过。

## 小红书连接边界

- Spider_XHS 保持在 `vendor/Spider_XHS`，主系统只调用适配器；
- 当前固定的上游提交为 `2030f5d4454e556ad7a9caa83b3ec532d4df20c7`；
- 上游声明仅供学习交流并禁止商业化，本项目也按个人自用边界运行；
- 不绕过验证码，不做高并发、养号、批量账号或自动评论；
- `ENABLE_XHS_PUBLISH` 必须显式开启；自动点击发布还额外受 `JICHUANG_ALLOW_AUTO_PUBLISH` 控制，默认 `false`；
- 发布账号 Cookie 落盘前会用 Windows DPAPI 加密（解密失败即拒绝使用，fail-closed），不以明文写入应用数据库、发布任务或日志；升级前的历史明文凭证已在本机迁移为密文：迁移前 10 个明文（`data/publish_accounts/*/cookies.json` 2 个 + `data/publish_sessions/*/account_cookies.json` 8 个）+ 2 个已加密，迁移后 0 个明文、12 个全部为 DPAPI 密文，`scripts/migrate_cookies.py --dry-run` 复检 0 明文（口径与运维步骤见「已知限制与运维前置」的 Cookie 与密钥存储）；
- Playwright 不使用日常 Chrome 配置，而使用 `data/browser-profile` 独立目录；
- 自动化过程中出现验证码、登录失效或页面结构变化时停止，不尝试绕过。

## 反爬能力与运行边界

系统把“反反爬”限定为三件事：**看得见、停得下、记得对**，不做指纹伪装、验证码绕过或平台对抗。

- **看得见**：采集请求经 `ObservedHttpClient` 旁路记录状态码、分类、风险码与响应摘要（不记录 Cookie 与签名头），落 `xhs_http_events`；
- **停得下**：采集/登录/发布前置闸门；命中 HTTP/正文 `461` / `471` / `300011` 即阻断并写 `xhs_risk_events`，需人工 `POST /api/capability/risk/ack` 确认后恢复（人工确认只关闭硬信号；验证码 30 分钟、429 15 分钟、403 30 分钟冷却到期自动恢复）；
- **记得对**：发布会话记录四态 `result_state`（`confirmed` / `unknown_publish_state` / `unresolved` / `failed`）与 `is_sandbox`，只有拿到 `note_id` 才算 `confirmed`；「发布成功」文案只记 `unknown_publish_state`；「离开发布页」不再算成功；点击发布只点一次；
- **安全默认**：`start.bat` / `scripts/start.ps1` 默认 `ENABLE_XHS_PUBLISH=false`、`XHS_GRAY_MODE=readonly`；发布账号无绑定会话时 fail-closed，不回退全局 Cookie；
- **人工收口**：`GET /api/capability` 看身份/风险/观测，`POST /api/xhs/collect/{run_id}/resolve` 收口暂停的采集任务；等待登录超时的发布会话 30 分钟后自动置为失败，不再占账号；
- **可观测性增强**：`/api/capability` 的 `transport` 字段比对 vendor 的 TLS impersonate 与 UA/UA-CH 版本声明（当前 `chrome146` vs `150` 不一致，只报告、不改 vendor）；发布接口的请求/响应也写入 `xhs_http_events`（无响应记 `no_response_within_timeout`），发布链路不再有账本盲区；
- **发布响应可读**：同步 Playwright 在事件回调里读 fetch 响应体会阻塞派发，发布响应正文改由页面内 fetch 捕获器提供（只观测发布族接口、原样透传、正文截断 4000 字）；请求等待改用 `page.wait_for_timeout` 泵事件，响应存在但正文不可读时记 `unknown_publish_state`（`publish_response_unreadable`），不猜测成功；
- **演练可达**：`dry_run + allow_unbound` 走「演练预览」分支，只填表截图、不提交，用于真实页面走查；`live` 仍需绑定账号快照或显式 unbound；
- **请求节奏**：采集请求默认 250ms 最小间隔 + 0–120ms 抖动（`XHS_HTTP_MIN_INTERVAL_MS` / `XHS_HTTP_PACING_JITTER_MS` 可调，0 关闭），用于降低突发密度，不是伪装；
- **Canary 里程碑**：第 7/14 天自动生成 `report_day7.md` / `report_day14.md`；满 14 天自动停用计划任务并写 `EXPIRED.flag`（任务与日档保留，续期需人工）；
- **离线故障注入**：`tests/mock_capability/` 提供本地故障站点（461/471/300011、验证码、429+Retry-After、302 登录、超时），用真实 `curl_cffi` 会话验证闸门与账本「看得见、停得下」，不发真实请求；`pytest tests/test_capability_http_faults.py -q`；
- **账号健康看板**：`/static/account-health.html`（导航「账号健康看板」，接口 `GET /api/capability/account-health`）聚合登录身份、风险、HTTP 观测、采集 7 天成功率、发布四态、人工干预与告警，只读；
- **批量建草稿**：`POST /api/jobs/batch {"topic_card_ids":[...]}`（1–20 条，已存在草稿自动跳过），减少重复手工操作；
- **口径**：沙盒发布会话不计入真实稳定性比率；采集缺 `a1`/`web_session` 直接 409；首次采集标记 `degraded` 并写 `cold_start_observation`（仍允许只读请求，用于建立观测证据）；硬风控/身份缺失才阻断。

运行细节见 [docs/反爬能力_运行手册.md](docs/反爬能力_运行手册.md)。

每日只读巡检（Canary）的安装、停止/恢复（`STOP.flag` 与人工 `POST /api/capability/risk/ack`）与指标口径见 [docs/反爬能力_运行手册.md](docs/反爬能力_运行手册.md) 第 9 节。

## 发布流程

1. 在“选题策划”中创建内容任务；
2. 在“内容工厂”中核对并保存标题、钩子和正文；点“去发布中心”会自动选中当前任务并停在第二步；
3. 需要配图时先点“分析本批图片”，系统会结合最新采集图片和当前文案给出配图简报；确认方向后按简报生成，风格默认“实拍质感（推荐）”，要严格跟随本批图片时再选“跟随本批图片”；
4. 选择发布形态：
   - 「文字配图」：无需上传图片，平台按文案生成配图；
   - 「上传自有图片」：先上传 1—18 张 PNG/JPG/WEBP，系统会把素材提交给页面；
5. 看“发布前检查（11 项）”确认没有 `block`；
6. 安全模式下点“下载人工发布包”，在手机/网页端按包内文案发布；
7. 如需受控自动填写，显式设置 `JICHUANG_ALLOW_AUTO_PUBLISH=true`，再在发布中心完成账号确认和最终确认。

如果平台没有返回明确成功状态，任务会标记为“发布结果待核对”，不会自动重发；
在“结果未知待人工核对”里由人标记「已发布 / 未发布 / 已作废」后才继续后续统计。
发布成功后系统会为 24h / 72h / 7d 各生成一条回收任务，**回收是半自动的**，分三步：①调度任务 `publish_recovery_scan`（默认每天 10:00，`ENABLE_SCHEDULER=true`）只把到期未做的 `pending` 标成 `overdue`；②真正执行要人工触发——在发布中心「待回收结果」里点「立即回填」，或调用 `POST /api/publish/recovery/{session_id}/{window_hours}/attempt`；执行器开关 `JICHUANG_RECOVERY_EXECUTOR` 默认 `off`（返回 409 `executor_disabled`），只有显式设为 `dry_run` 或 `live` 后按钮/接口才会真正执行，系统不会自行批量回填；③`live` 模式先检查创作者登录态（缺失返回 424 `login_required`），默认抓取通道未接入时返回 503 `fetch_unavailable`，必须接入真实通道后才有数据。系统不会自动补 0；没有数据时在“结果录入”人工回填（没有曝光的留空）。`attempts` 只在执行器真正尝试后 +1，人工回填不再递增。

## 目录

```text
app/
  connectors/       Spider_XHS 窄适配层
  routers/          健康/就绪等独立路由
  routes/           按域拆分的 API 路由（10 个模块）
  services/         RAG 与运营 Agent（含 recovery_executor 等）
  services/xhs_capability/  反爬能力层（响应分类/账本/闸门/身份持久化）
  publish_runtime/  发布运行时（浏览器启动/填表/结果解析，8 个模块）
  static/           本地工作台
data/                运行时数据库（首次启动生成）
knowledge/           复用现有“知识库”目录
scripts/             安装启动、迁移与体检（含 migrate_cookies.py）
tests/               核心闭环测试（tests/ui/ 为浏览器关键链路回归）
vendor/Spider_XHS/   独立上游仓库
验收记录/             各阶段验收结论与证据
运营SOP/              采集、观察、发布、异常处理与复盘模板
```

### 服务端模块划分（R14 拆分后实测）

后端在 R14 按域拆分：入口模块保留为**再导出 shim**，实现移入同名 `*_ops/` 包，调用方的导入路径不变。

- `app/services/*_ops/`：11 个（accounts / agent / behavior / collection / content_gate / engagement / ops / publisher / publishing / scheduler / trends）
- `app/connectors/spider_ops/`、`scripts/doctor_ops/`、`scripts/migrate_cookies_ops/`
- 例：`app/services/ops.py` 现为 112 行再导出 shim，实现按职责在 `app/services/ops_ops/{checkpoints,reports,weekly,gate,jobs,...}.py`

规模（R14 拆分后实测）：`app/` + `scripts/` 下最大 py 文件 **800 行**（`app/services/visual_summary.py`；B 维补丁补注释后 796→801，随后清理 1 行空行至 800。**产品代码（`app/` + `scripts/`）无 >800 文件**，远低于 2000 行阈值；全仓最大测试文件 `tests/test_account_identity.py` 848 行，属测试资产、不计入产品规模阈值）；拆分前最大为 `app/services/ops.py` 1321 行。

## 验证

```powershell
python -m pip install -r requirements-dev.txt
.\scripts\doctor.ps1
python -m pytest -q
```

测试通过 `tests/conftest.py` 强制把 `JICHUANG_DATA_DIR` 指向临时目录，
不会写入 `data/jichuang.db`；知识库只读，不会被修改。

没有可用小红书账号时，发布与灰度的端到端验证跑在本地模拟页面上：

```powershell
# 10 次沙盒发布演练，校验「停在人工确认」与「重复发布为 0」
python scripts\rehearse.py --times 10 --evidence 验收记录\阶段4_发布演练.json

# 只读灰度（离线 fixture）+ 低频发布灰度（本地模拟页面）
python scripts\gray_run.py --evidence 验收记录\阶段5_灰度运行.json

# 界面冒烟：真实浏览器逐个打开工作台视图（共 10 个视图；本脚本当前覆盖 9 个，日历页单独回归），抓控制台错误并截图
python scripts\ui_smoke.py
```

`scripts/ui_smoke.py` 用临时数据目录启动一份独立服务，不会写入真实 `data/jichuang.db`；
截图输出到 `验收记录/ui-smoke/`。

两个脚本都不会访问小红书：`XHS_PUBLISH_BASE_URL` 指向本机模拟站点时
`settings.sandbox_publish` 为真，不注入真实 Cookie，也不对外发布。

## 真实联调（填 Cookie 之后怎么跑）

真实平台能力：只读采集已跑通 1 个周期（2026-11-05，A 级证据）；发布与连续 7 周期仍未验证
（见 `验收记录/V2_阶段2-6_已完成与阻塞清单.md`）。按 `真实联调操作卡.md` 执行，
只需要填 Cookie 和一个关键词：

| 入口 | 用途 |
| --- | --- |
| `cookie模板.md` | 从哪里复制整行 Cookie、必须包含哪些字段（采集 `a1`+`web_session`，发布另需 `access-token-creator.xiaohongshu.com`） |
| `真实联调操作卡.md` | 检查 → 探测 → 只读采集 → 只读灰度 → 真实发布 → 连续任务的判定标准与留证命令 |
| `scripts\py.cmd` | 统一解释器入口：自动选 `.venv-win`（Spider 依赖在这里），避免用系统 Python 报缺依赖 |
| `scripts\verify_real_ready.py` | 就绪自查：解释器/依赖/Cookie 字段/发布开关；`--online` 才联网验证登录态；只打印字段名不打印值 |
| `scripts\real_rollout.ps1` | 引导式执行 `check/dry/collect/readonly/publish-help`，输出与 JSON 自动存到 `验收记录\real-rollout\` |
| `scripts\period_evidence.py` | 每次真实执行后留证一行到 `验收记录/V2_连续运行证据.md`（只读查库，不写业务表） |

`.env` 默认是安全值：`ENABLE_XHS_PUBLISH=false`、`XHS_GRAY_MODE=readonly`、`ENABLE_SCHEDULER=false`、`JICHUANG_ALLOW_AUTO_PUBLISH=false`；
日常发布请直接用「人工发布包」；只有受控测试才把 `ENABLE_XHS_PUBLISH` / `XHS_GRAY_MODE` 改成 `true` / `publish`，
并额外设置 `JICHUANG_ALLOW_AUTO_PUBLISH=true`。即使开启，最后一步仍必须人工在浏览器确认。

## 各阶段验收记录

`验收记录/` 下按阶段保存验收结论、逐条对照表与已知限制：

| 阶段 | 记录 |
| --- | --- |
| 阶段 0 | `验收记录/阶段0_可启动性治理.md` |
| 阶段 1 | `验收记录/阶段1_数据基础与指标口径.md` |
| 阶段 2 | `验收记录/阶段2_热点趋势与素材候选.md` |
| 阶段 3 | `验收记录/阶段3_目标账号观察与特征总结.md` |
| 阶段 4 | `验收记录/阶段4_内容生产与发布闭环.md` |
| 阶段 5 | `验收记录/阶段5_反检测与人类模拟化.md` |
| 阶段 6 | `验收记录/阶段6_灰度运营与反馈闭环.md` |
| V2 阶段 0 | `验收记录/V2_阶段0_基线治理.md`（健康/就绪、访问边界、环境契约、迁移与备份、资源清理） |
| V2 阶段 1 | `验收记录/V2_阶段1_账号与内容契约.md`（账号身份、发布绑定、回收约束、复制检测、热点双窗口） |

指标定义统一在 `数据口径字典.md`；`SCHEMA_VERSION` 当前为 **29**（R13 已落地：移除 `content_assets.has_ai_label`，schema_migrations 28→29），迁移只做增量
（`ALTER TABLE ADD COLUMN` / 新建表 / 必要时重建），迁移前自动备份，失败即中止且库不改动。

## V2 加固（阶段 0 / 阶段 1）

V2 优化轮在原有功能之上补的是「能不能被信任」这件事，不改变既有接口语义：

- **健康与就绪**：`GET /api/health`（完整视图，保留旧字段）、`GET /api/health/live`（存活）、
  `GET /api/health/ready`（就绪，未就绪返回 503 + 原因）。`status` 为 `ready/degraded/not_ready`，
  `mode` 为 `real/sandbox/offline`；真实能力未就绪时不会显示「正常」。
- **访问边界**：默认只监听 `127.0.0.1`；回环之外先做 Host 校验（不在 `JICHUANG_ALLOWED_HOSTS` 白名单内返回 421），写方法再做 Origin / `Sec-Fetch-Site` 校验（跨源写请求 403）；敏感写接口（Cookie 写入、真实采集、发布全流程、调度立即执行、账号与趋势判定类写操作）由 `app/services/access_control.py` 的 33 条「方法 + 路径前缀」规则全覆盖，`ACCESS_MODE=token` 时还需本地令牌。未授权请求在路由前被拒绝，不产生业务库写入；审计写入 `access_audit` 表（不含令牌原文）。
- **只读预检**：`GET /api/publish/preflight` 回答「现在为什么不能对外真实发布」，
  沙盒模式下明确写出「不会连接真实站点」。
- **账号身份**：`account_id`（内部键）/ `platform_user_id`（平台 ID）/ `source_url`（来源，不当 ID 用）
  三者分离；同一平台 ID 只能绑一个内部账号；`POST /api/accounts/{id}/identity/resolve` 可重新解析。
- **发布绑定**：真实发布会话必须绑定身份就绪（有平台用户 ID 且 `verified/resolved`）的账号，
  会话创建时写入账号快照；未绑定或身份未就绪的会话确认发布会被拒绝，不会启动 worker。
- **回收数据**：`window_hours` 只允许 24/72/168；计数非负整数；`source_tier` 只允许 A/B/C/D；
  账号与内容从会话派生，客户端传值不一致直接拒绝；缺省计数保持 `NULL`，不补 0。
- **复制检测**：`copy-guard-v1.0`（标题精确 / 正文精确 / 正文相似 / 标签重叠 / 结构重叠），
  阈值与规则版本唯一来源在 `app/services/normalize.py`，只阻断与提示，不改写文案。
- **热点时间**：`observation_window`（24h/72h/7d，业务窗口）与 `snapshot_bucket_minutes`
  （快照分桶，默认 1440）分开；窗口外内容不冒充当前热点，无样本返回空列表 + 原因，不返回假分数。
- **调度**：任务状态从 JSON 迁到 SQLite `scheduled_jobs`，带 claim/lease/心跳/接管，
  失败落库并可从接口与日志同时查询；`GET /api/ops/schedule/history` 查看历史。
- **链路 ID**：请求带 `X-Correlation-ID` 会原样回写，缺失或非法值由服务端生成；
  采集/发布/调度任务各自有 `run_id`，与 `correlation_id` 一同落库，便于跨表追查。

对应的可执行脚本：

```powershell
python scripts\doctor.py --json      # 环境诊断（JSON；有 error 退出 2，--strict 有 warn 退出 3）
python scripts\migrate.py --check    # 只检查迁移是否待执行（有待执行退出 3）
python scripts\backup_db.py          # 备份 db+wal+shm，带 manifest 与 sha256，按天保留
python scripts\restore_db.py --backup data\backups\<目录>   # 默认恢复到临时目录做演练
python scripts\real_readonly_smoke.py --dry-run            # 只读能力探测（不写库、不采集）
python scripts\ui_paths.py           # 浏览器关键链路回归（四态、闸门、失败重试）
```

真实能力现状（2026-11-05 实测，诚实结论）：

- **真实只读采集**：已跑通第 1 个周期（`--keyword 通勤穿搭 --limit 3` → 3 条、3 快照，
  A 级证据，run_id=`a1191202…`）；连续 7 个周期尚未完成。
- **真实发布**：仍未开始（`ENABLE_XHS_PUBLISH=false`、`XHS_GRAY_MODE=readonly`，真实发布 0 次）。
- 更新 Cookie 之前（2026-11-04）的负向结果仍保留在库里，可作对照；
  当前更细的逐项状态见 `验收记录/V2_阶段2-6_已完成与阻塞清单.md`。

## 运营闭环

每天不需要记流程，直接看接口给出的检查点与建议动作：

```powershell
curl http://127.0.0.1:8765/api/ops/checkpoints   # 8 个检查点的状态与建议动作
curl http://127.0.0.1:8765/api/ops/daily         # 当日日报（分母可追溯，缺数据为 null）
curl http://127.0.0.1:8765/api/ops/weekly?days=7 # 周复盘 12 项指标
curl http://127.0.0.1:8765/api/ops/gate          # 准入判定：pass / fail / insufficient
curl http://127.0.0.1:8765/api/ops/capabilities  # 哪些能力进正式版本、哪些暂缓
```

服务进程内置定时任务（`ENABLE_SCHEDULER`，默认开启）：08:30 热点采集、
09:00 目标账号刷新、23:30 生成日报。任务按天幂等，失败记录原因并在当天重试；
关键词未配置时热点采集会跳过并说明原因，不会静默什么都不做。
手动补跑：`curl -X POST http://127.0.0.1:8765/api/ops/schedule/run`。

`gate` 的 `insufficient` **不算通过**：没有样本时系统不会给出「可以扩频」的结论。
操作细则见 `运营SOP/`：采集任务、目标账号观察、内容审核与发布、异常处理手册、
灰度运营复盘模板。

API 文档在 <http://127.0.0.1:8765/docs>。

## 规则初评（排序分）的边界

当前版本是 `engagement-rules-baseline-v2.0`，用于冷启动阶段的同队列排序和
内容版本比较，并不是已经用自有账号数据训练、校准的正式效果模型。

- 选题卡与内容工厂的预测会同时展示排序分、基线预估区间、置信度和「未校准规则基线」提示；
  采集列表只展示排序分与基线预估，不展示区间与置信度，避免把冷启动基线当成效果预测；
- 没有曝光分母时，系统不会把互动数量当作真实互动率标签；
- 无法测量的视觉、视频、音频特征写入 `null`，不会用默认分数填充；
- 刷量、抽奖、敌意和夸大承诺进入独立风险字段，不从四个指标统一减分；
- 累积同平台、同形态、同账号阶段的真实数据后，可保留现有 API 和页面，
  仅替换预测服务。

## 已知限制与运维前置

本节只写已经过代码核验的能力；未实现的明确写「未实现」，不写成「已支持」。

### 已知能力缺失

本节汇总本产品**不提供**的能力，避免把「没做」误读成「已支持」；详细口径见各小节与 `交付包说明.md` 的「已知限制与运维前置」。

- **不提供 AI 生成内容标识**：可见角标、文件元数据、sidecar 均不生成，发布包也不写入此类标识。若发布目标平台对 AI 生成内容有标识要求，需由发布者自行完成并承担合规责任（见下节「AI 生成内容合规（不写入标识）」）。
- **24h / 72h / 7d 复盘不是全自动**：调度每天 10:00 只把到期的回收任务标成 `overdue`；回填需人工在发布中心点「立即回填」，或显式开启执行器（`JICHUANG_RECOVERY_EXECUTOR=dry_run/live`，默认 `off`）。`live` 还需要本机创作者登录态 + 真实抓取通道，本机构建未接入真实通道，缺任一项会 fail-closed（424 / 503），不写 0、不标成功（见「24h / 72h / 7d 复盘」）。
- **网页版模型依赖本机浏览器登录态**：`ENABLE_WEB_MODELS`（默认 `true`）只是允许打开本机浏览器里的 Gemini / ChatGPT 网页版；登录态失效、验证码或站点风控会让任务停在 `needs_login` / 失败状态并回报原因，**不会伪造回答或结果**（见「Gemini / ChatGPT 网页版」）。

### AI 生成内容合规（不写入标识）

- 本产品不写入 AI 生成内容标识（可见角标 / 文件元数据 / sidecar 均不生成）。若发布目标平台对 AI 生成内容有标识要求，请由发布者自行完成并承担合规责任。

### Cookie 与密钥存储

- API Key 与发布账号 Cookie 落盘前都走 Windows DPAPI；DPAPI 不可用时写入直接失败（fail-closed），不会退回明文，也不会用可逆编码冒充加密。DPAPI 密文绑定当前 Windows 用户与本机：**换机或换用户后无法解密，需要重新填写 API Key、重新登录发布账号**。非 Windows 平台没有等价的本机密钥，当前实现一律 fail-closed（加密/解密都拒绝），不支持在 macOS/Linux 上保存凭据。
- **本机现状（R13）**：升级前的历史明文凭证已迁移为 DPAPI 密文。迁移前口径：12 个凭证文件中 10 个明文（`data/publish_accounts/*/cookies.json` 2 个 + `data/publish_sessions/*/account_cookies.json` 8 个）、2 个已加密；迁移后口径：0 个明文、12 个全部加密，复检 `scripts/migrate_cookies.py --dry-run --json` 的 `plaintext_files` 为 0、`failed` 为 0。迁移前自动备份在 `data/credential_backups/20261124T104828444658Z/`（`backup-manifest.json` + `publish_accounts/` + `publish_sessions/`）；**备份本身也是 DPAPI 封套**（`--seal-backups` 已对历史明文备份就地密封，`--restore-latest` 先解封、校验原始 SHA256 再原子回写），因此「0 明文」对 live 路径与备份路径同时成立。
- **新部署 / 换机**：首次启动前必须**停服**执行迁移（旧实例、旧代码在线时会再次写回明文，必须先停旧实例）。迁移脚本为 `scripts/migrate_cookies.py`（只打印文件名，不打印 Cookie 值）：

```powershell
python scripts\migrate_cookies.py --dry-run          # 先看清单（默认行为）
python scripts\migrate_cookies.py --apply            # 停服后执行，写前自动备份
python scripts\migrate_cookies.py --restore-latest   # 需要回滚时执行（先校验 SHA256）
```

- 换机 / 换用户后 DPAPI 无法解密，需要重新填写 API Key 并重新登录发布账号；已加密文件可用 `--rewrite` 重加密。

- 可验证方式：`pytest -q tests/test_cookie_at_rest.py`。

### 采集结果状态

- 状态：`completed`（有结果，算成功）/ `empty`（0 条，带原因，不算成功）/ `partial_success`
  （部分成功）/ `failed_*` / `paused_*` / `cancelled`；`empty` 已加入终态集合。
- **0 条不再显示「采集完成」**：界面显示「无结果」并给出原因与下一步（放宽条件重试 /
  检查登录状态）。
- 已知差异：热点趋势脚本 0 条仍按 `partial_success` 记录（`app/services/trends.py:1639-1647`），
  与信号采集的 `empty` 口径不同，R3 之后统一。
- 可验证方式：`pytest -q tests/test_signal_collection.py`。

### 24h / 72h / 7d 复盘

- 发布成功只会生成 24/72/168 三条 `pending` 回收任务；**回收是半自动的**：调度每天 10:00 只把到期的 `pending` 标成 `overdue`；执行器默认 `off`，必须由人在发布中心点「立即回填」或调 `POST /api/publish/recovery/{sid}/{window}/attempt` 才会真正尝试；`live` 模式还需要本机创作者登录态 + 真实抓取通道，缺任一项会 fail-closed（424 / 503），不写 0、不标成功。
- 完成路径有两条：①执行器 `live` 成功写入（`metrics_source='executor'`、`source_tier='A'`、`resolved_by='executor'`）；②人工在「结果录入」提交快照（`resolved_by='manual'`）。两者都会写 `status='done'`；`attempts` 只由执行器尝试递增（`dry_run` 也计数），`last_error` 由执行器失败写入、成功清空。
- 可验证方式：`pytest -q tests/test_recovery_executor.py tests/test_recovery_routes.py`。

### 发布时浏览器启动失败：两类原因与处置

- 共同点：失败发生在任何发布动作之前；会话落 `failed` + `error_stage=launch_browser` + `failure_code=browser_launch_failed`，文案明确「本次未发布任何内容」；界面提供「重试发布」「查看诊断」两个动作。不会写成 `result_unknown`，也不会自动重试整单发布。
- 判据在失败明细里：会话动作 `launch_browser_attempt` / `launch_browser_failed` 的 `detail.classification`，以及 `launch_error.txt` 首部的 `classification:` 行。

**1. 浏览器配置被占用（`profile_in_use`）**

- 判据：`classification=profile_in_use`；底层是 Chromium `exitCode=21`（`CHROME_RESULT_CODE_PROFILE_IN_USE`），通常是同账号上一场发布会话仍持有 `browser-profile`。
- 产品行为：在**累计最多 15s** 的等待窗口内轮询 profile 锁释放（每 0.5s 一次），最多尝试 3 次；仍失败文案为「该账号有正在进行的发布会话占用浏览器配置，本次未发布任何内容。请等待该会话结束后重试」。（常量：`LAUNCH_PROFILE_IN_USE_ATTEMPTS=3`、`LAUNCH_PROFILE_WAIT_SECONDS=15.0`、`LAUNCH_PROFILE_WAIT_POLL_SECONDS=0.5`。）
- 处置：等上一场发布会话结束（或稍后重试）。**不是安全软件问题，也不是环境级阻塞**；不改动、不删除 profile 目录（登录态必须保留）。
- 背景：原「串行全量必红」的成因是发布 worker 子进程没有显式继承父进程 settings（`app/services/publisher.py` 的 `_worker_env()` 现已对齐 7 个键），该成因已修复，**不代表启动失败不会再发生**。R14 冻结（`5075cc6`）时 `pytest tests --collect-only -q` 实测 **986 例**，并行 `-n 4 --dist loadscope` 两轮 **986 passed / 0 failed**（`305.06s`，树 `13cb3c2`；`336.12s`，树 `5075cc6`）；R15 加入 `publish_accounts` health 组件后 collected=**989**（新增 3 例），该数字不回溯套用到 R14 的两次并行结果；R13 的 973 与 620.33s 为历史记录。历史记录：R13 收尾（`9cbe79b`）串行全量 973 passed / 0 failed（620.33s）、并行 `-n 4` 两段全绿（308.48s / 384.22s，证据 `/d/tmp/qa_r13_parallel2.log` + `.xml`）。Playwright 同步栈卡死仍未定因：R15 起在冷启动全量中多次复现（94% 处 `[gw1] node down: Not properly terminated`，或停在 `playwright/sync_api` → asyncio `_poll`），但**同树紧接第二轮常整轮通过**（`989 passed in 275.59s`）。两种现象共存，证据见 `loop/rounds/R15/qa.md`；本文件**不写“已修复”**。R17 冻结树（tag `r17-baseline` = `469da76`，`git status` 空）上三次运行都有**原始日志**（`loop/rounds/R17/`）：全量①`989 passed in 596.48s`、反序串行（87 个 `tests/test_*.py` 逆序）`977 passed in 519.12s`、全量②`989 passed in 706.23s`，均 `EXIT=0`、均跑到 `[100%]`。R16 期间记录的 `977/536.16s` 与 `989/836.39s` **未留归档日志**，只作过程参考。仍未消除的是**并行/冷启动**下的 `[gw1] node down`（未定因），并行基线以 `-n 4 --dist loadscope` 为准。R18 收尾（多供应商模型配置）后 `pytest tests --collect-only -q` 实测 collected=**1088**；R18 的单进程全量证据与已知挂死现象见 `loop/rounds/R18/README.md`。
- health 组件（R15 起）：`/api/health` 返回 9 个组件，新增 `publish_accounts`（`{"status":"ok|degraded|missing|unknown","accounts":N,"ready":M}`，只给计数与状态枚举，不含昵称/路径/Cookie 值；读失败记 `LOGGER.warning` 并降级为 `unknown`，不冒充“没账号”）；反爬能力层落地后新增 `xhs_capability`（恒 READY，`detail` 给身份就绪/风险状态/24h HTTP 观测，不返回 Cookie），组件数为 10。
- 异常处理口径（B 维，实测）：`python scripts/audit_broad_except.py` 输出 **总数 179 / silent 3 / annotated 46 / handled（未标注）130**；关键路径 silent 0，边界层为显式白名单（`app/services/error_logging.py`）。

**2. 其它启动失败**

- 判据：失败明细里没有 `classification=profile_in_use`（即 `other`）；默认最多 2 次尝试、间隔 1.5s（`LAUNCH_ATTEMPTS=2`、`LAUNCH_BACKOFF_SECONDS=1.5`，普通失败不进入 profile 等待窗口）。
- 处置：先看 `data/logs/launch_errors/<session_id>-launch_error.txt`（含尝试记录、分类与脱敏后的原始异常），再看 `data/logs/publish-<session_id>.out.log` / `.err.log`。若日志里仍是 `ANOMALY: meaningless REX prefix used`，多为本机安全软件 / 杀软用户态 hook 注入，可把 Chromium / `chrome.exe` 加入白名单后重试。
- 诚实边界：仍可能失败；重试次数有上限，不会无限重试；产品无法在代码层保证浏览器 100% 拉起。

- 诊断归档不变：会话目录 `launch_error.txt` + `data/logs/launch_errors/<session_id>-launch_error.txt`（脱敏、截断 8000 字）。
- 可验证方式：`pytest -q tests/test_publish_launch_retry.py`（验证重试、分类与错误码，不验证本机安全软件行为）。

### 访问控制

- 只监听回环；Host 白名单之外的请求返回 421；写方法再做 Origin / `Sec-Fetch-Site` 校验，
  跨源写请求 403（`app/services/local_guard.py`）。
- 敏感写路由由 `app/services/access_control.py` 的 `SENSITIVE_RULES` 覆盖，当前 **33 条**
  「方法 + 路径前缀」规则；新增子路由按前缀自动继承，避免再次漏配。
- 可验证方式：`pytest -q tests/test_local_guard.py tests/test_access_control_coverage.py`。

### CI

- `.github/workflows/tests.yml` 已配置 `windows-latest` + Python 3.12 + Node 20 +
  `node --check` + `pytest --ignore=tests/ui` + `scripts/eval_rag.py`。
- **尚未在本仓库实跑过**（无 Actions 运行记录），因此任何文档都不得写「CI 已通过」。

### 其他未实现 / 进行中

- 独立 MCP server（只读 CLI 已有，MCP 未做）；
- `app/main.py` 已拆到 `app/routes/`（10 个模块，main.py 604 行）；`app.js` 拆分与向量索引仍未做；
- 分析成功率 ≥95% 的自动化度量（只有逐张 warning 与人工验收记录，没有统计看板）。
