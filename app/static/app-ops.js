/* 运营视图：热点趋势、目标账号、运营日报、风险与异常，以及发布中心的检查/回收补充。
 *
 * 约定：
 * - 所有数据来自后端真实接口，字段名与接口一一对应；没有数据就显示空态，不编造示例；
 * - 复用 app.js 的 toast / escapeHtml / percent / pageMeta / currentJob；
 * - 每页一组 load 函数，按钮统一走 data-action 委托，新增页面只需加一段 load；
 * - 四态（loading / empty / error / ok）统一由 renderState + loadSection 渲染：
 *     · error 必须展示后端 detail、失败的接口和「重试」按钮；
 *     · empty 必须写「暂无真实样本」，并说明怎样才能获得样本；
 *     · 没有样本时显示「—」或「暂无真实样本」，绝不把缺数据渲染成 0 或「已完成」。
 * - 本文件新增的可变状态全部挂在 opsUiState 上（见下方注释），不新增全局变量；
 *   window.opsUiState 只是同一个命名空间的只读入口，供 scripts/ui_paths.py 定位失败接口。
 */
(function () {
  "use strict";

  // --- 状态归属 -------------------------------------------------------------
  // 归属：app/static/app-ops.js 运营视图。
  // 趋势筛选条件、当前查看的候选、账号详情选中项、四态重试处理器与最近请求记录都放这里，
  // 页面其余部分只读取本对象，禁止再散落新的全局变量。
  const opsUiState = {
    trend: { tier: "", window: "24h", detailId: "" },
    accounts: { detailId: "" },
    // 容器 id → 重试函数；由 renderState 注册，错误态的「重试」按钮从这里取。
    retry: Object.create(null),
    // 最近 30 次接口请求（路径/方法/状态/后端 detail），排错时能定位到具体接口。
    requests: [],
  };
  window.opsUiState = opsUiState;
  // R10-9：发布结果卡的「去回填」按钮从 app.js 跳过来后，要能立刻刷新回收区。
  // loadRecovery 是函数声明（提升），这里只赋值不调用。
  window.loadPublishRecovery = loadRecovery;

  const OPS_TIMEOUT_MS = 15000;
  const NO_SAMPLE = "暂无真实样本";
  const TREND_WINDOW_MINUTES = { "24h": 1440, "72h": 4320, "7d": 10080 };
  const READINESS_LABELS = { ready: "已就绪", degraded: "降级", not_ready: "未就绪" };
  const MODE_LABELS = { real: "真实运营", sandbox: "沙盒演练", offline: "本机离线" };
  const DECISION_LABELS = {
    observe_only: "仅观察",
    to_topic: "进入选题",
    to_template_research: "进入模板研究",
    ignore: "忽略",
  };

  const STATUS_LABELS = {
    pass: "通过",
    fail: "不通过",
    ok: "正常",
    warn: "提醒",
    block: "拦截",
    insufficient: "样本不足",
    no_data: "无数据",
    pending: "待办",
    attention: "需关注",
    blocked: "受阻",
    error: "异常",
    skipped: "已跳过",
    stable: "稳定",
    degraded: "退化",
    candidate: "候选",
    confirmed: "已确认",
    rejected: "已拒绝",
    active: "观察中",
    paused: "已暂停",
  };
  const OK_STATES = ["pass", "ok", "stable", "confirmed", "active", "done"];
  const BAD_STATES = ["fail", "block", "blocked", "degraded", "error", "rejected"];

  const label = (value) => STATUS_LABELS[value] || value || "—";
  const pill = (value) =>
    `<span class="${OK_STATES.includes(value) ? "tag ok" : BAD_STATES.includes(value) ? "tag warning" : "tag"}">${escapeHtml(label(value))}</span>`;
  const num = (value) => (value === null || value === undefined ? "—" : String(value));
  // 没有样本时不要显示 0：计数为 0 或 null 一律显示「—」，由界面文字说明缺口。
  const countOrDash = (value) => (value === null || value === undefined || value === 0 ? "—" : String(value));
  const rate = (value) => (value === null || value === undefined ? NO_SAMPLE : percent(value));
  // 回收任务：后端 due_at 是 UTC ISO，界面按本机时区显示，避免直出 "2026-11-16T04:46:12Z"。
  const RECOVERY_STATUS = { pending: "待回填", overdue: "逾期待回填", done: "已回填", skipped: "已跳过" };
  const toLocalTime = (value) => {
    if (!value) return "—";
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return String(value);
    const pad = (part) => String(part).padStart(2, "0");
    return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())} ${pad(date.getHours())}:${pad(date.getMinutes())}`;
  };
  // 逾期只是展示层推导（recovery-spec.md §2 允许前端按 due_at 与 now 计算），不改任何状态值；
  // 接口若已返回 is_overdue/overdue_days 则优先采用，避免两边口径打架。
  const recoveryDueAt = (item) => item.due_at || item.planned_at || "";
  const recoveryOverdue = (item) => {
    if (typeof item.is_overdue === "boolean") return item.is_overdue;
    const status = String(item.status || "");
    if (status !== "pending" && status !== "overdue") return false;
    const due = new Date(recoveryDueAt(item));
    return !Number.isNaN(due.getTime()) && due.getTime() <= Date.now();
  };
  const recoveryOverdueDays = (item) => {
    if (item.overdue_days !== null && item.overdue_days !== undefined) {
      const given = Number(item.overdue_days);
      if (Number.isFinite(given)) return given;
    }
    const due = new Date(recoveryDueAt(item));
    if (Number.isNaN(due.getTime())) return 0;
    return Math.max(0, Math.floor((Date.now() - due.getTime()) / 86400000));
  };
  const card = (title, meta, body) =>
    `<article class="result-card"><div class="meta">${meta || ""}</div><h3>${escapeHtml(title)}</h3>${body || ""}</article>`;
  const metric = (title, value, note, color = "blue") =>
    `<article><header><span>${escapeHtml(title)}</span><b>${escapeHtml(color.toUpperCase())}</b></header><strong>${escapeHtml(String(value))}</strong><small>${escapeHtml(note)}</small><div class="metric-line ${color}"></div></article>`;
  const operator = () =>
    ($("#trend-operator")?.value || localStorage.getItem("jicreate-operator") || "").trim();

  function needOperator() {
    const who = operator();
    if (who) localStorage.setItem("jicreate-operator", who);
    else {
      toast("请先填写热点判定人；系统不会自动代替你做确认", true);
      const input = $("#trend-operator");
      if (input) {
        input.focus();
        input.scrollIntoView({ behavior: "smooth", block: "center" });
      }
    }
    return who;
  }

  // --- 切页取消 -------------------------------------------------------------
  // app.js 在 showView 末尾 dispatch jicreate:view；运营台的 GET 跟随当前视图：
  // 切页立刻 abort 在途读请求，旧响应不会再回来把新视图刷成旧数据或"加载失败"。
  let viewAbort = typeof AbortController === "function" ? new AbortController() : null;
  document.addEventListener("jicreate:view", function () {
    if (viewAbort) {
      try { viewAbort.abort(); } catch (_error) {}
    }
    viewAbort = typeof AbortController === "function" ? new AbortController() : null;
  });
  function currentViewSignal() { return viewAbort ? viewAbort.signal : null; }
  function isOpsViewCancel(error) { return Boolean(error && error.cancelled); }

  // 页头能力灯的取消重取：启动流程里 app.js 的 loadHealth().then(showView) 会切一次视图，
  // 把还在飞的 /api/health 取消掉。取消不等于失败，但"恢复上一次判定"在首次加载时
  // 等于恢复初始的「正在读取能力状态」→ 页头永久卡在加载态。所以取消且快照仍是
  // 加载文案时，延迟重取一次；连续切页用预算兜底，绝不把加载态留在页面上。
  let capabilityHealthToken = 0;
  let capabilityHealthRetryTimer = null;
  let capabilityHealthRetryBudget = 3;
  function capabilityTextIsLoading(value) {
    return !value || value.indexOf("正在读取") !== -1;
  }
  function scheduleCapabilityHealthRetry(token) {
    if (capabilityHealthRetryBudget <= 0) return false;
    capabilityHealthRetryBudget -= 1;
    if (capabilityHealthRetryTimer) clearTimeout(capabilityHealthRetryTimer);
    capabilityHealthRetryTimer = setTimeout(function () {
      capabilityHealthRetryTimer = null;
      // 已有更新的请求接管页头时，不再重复发起。
      if (token !== capabilityHealthToken) return;
      loadCapabilityHealth();
    }, 50);
    return true;
  }

  // --- 统一数据层 -----------------------------------------------------------
  // 超时、非 2xx 抛出带 status/detail 的错误；所有运营视图只通过它取数。

  class OpsApiError extends Error {
    constructor(path, status, detail, payload = null) {
      super(`${path} 请求失败（${status || "网络"}）：${detail}`);
      this.name = "OpsApiError";
      this.path = path;
      this.status = status;
      this.detail = detail;
      // 后端错误体（error_type / next_action / retry_after_seconds）原样带上，供按钮给出可执行文案。
      this.payload = payload;
    }
  }

  function rememberRequest(entry) {
    opsUiState.requests.push({ ...entry, at: new Date().toISOString() });
    if (opsUiState.requests.length > 30) opsUiState.requests.shift();
  }

  async function fetchJson(path, options = {}) {
    const method = options.method || "GET";
    const timeoutMs = options.timeoutMs || OPS_TIMEOUT_MS;
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);
    // 只取消 GET：写操作（发布/回填/切换形态）不能因为切页被静默中断。
    const viewSignal = method === "GET" ? currentViewSignal() : null;
    let cancelledByView = false;
    const cancelOnView = () => { cancelledByView = true; controller.abort(); };
    if (viewSignal) {
      if (viewSignal.aborted) cancelOnView();
      else viewSignal.addEventListener("abort", cancelOnView, { once: true });
    }
    const headers = {
      ...(options.body instanceof FormData ? {} : { "Content-Type": "application/json" }),
      ...(options.headers || {}),
    };
    let response;
    try {
      response = await fetch(path, { ...options, method, headers, signal: controller.signal });
    } catch (error) {
      if (cancelledByView) {
        rememberRequest({ path, method, status: 0, detail: "请求已取消（已切换视图）" });
        const cancelled = new OpsApiError(path, 0, "请求已取消（已切换视图）");
        cancelled.name = "OpsViewCancel";
        cancelled.cancelled = true;
        throw cancelled;
      }
      const detail =
        error && error.name === "AbortError"
          ? `请求超时（>${timeoutMs}ms）`
          : (error && error.message) || "网络错误";
      rememberRequest({ path, method, status: 0, detail });
      throw new OpsApiError(path, 0, detail);
    } finally {
      clearTimeout(timer);
      if (viewSignal) viewSignal.removeEventListener("abort", cancelOnView);
    }
    const text = await response.text();
    let body = null;
    try {
      body = text ? JSON.parse(text) : null;
    } catch (error) {
      body = null;
    }
    const detail = (body && (body.detail || body.message)) || (text ? text.slice(0, 300) : "");
    rememberRequest({ path, method, status: response.status, detail });
    if (!response.ok) {
      throw new OpsApiError(
        path,
        response.status,
        String(detail || response.statusText || "后端没有返回错误说明"),
        body
      );
    }
    return body;
  }

  // --- 四态渲染 -------------------------------------------------------------
  // 统一空态/错误态的文案与结构，测试与人工验收都按 data-state 定位。

  const STATE_LABELS = { loading: "加载中", empty: "空态", error: "加载失败" };

  function renderState(target, options) {
    const el = typeof target === "string" ? $(target) : target;
    if (!el) return;
    const { state, path = "", method = "GET", error, hint, retry, step = "" } = options;
    if (retry) opsUiState.retry[el.id] = retry;
    else delete opsUiState.retry[el.id];
    if (state === "ok") {
      el.innerHTML = "";
      el.dataset.state = state;
      return;
    }
    const meta = `<div class="meta"><span class="tag">${STATE_LABELS[state] || state}</span><span>${escapeHtml(step)}</span><span>${escapeHtml(`${method} ${path}`)}</span></div>`;
    if (state === "loading") {
      el.innerHTML = `<article class="result-card" data-state="loading">${meta}<p class="muted">正在请求真实接口，请稍候…</p></article>`;
      el.dataset.state = state;
      return;
    }
    if (state === "empty") {
      el.innerHTML = `<article class="result-card" data-state="empty">${meta}<h3>${NO_SAMPLE}</h3><p class="muted">${escapeHtml(hint || "当前筛选条件下没有任何真实记录。")}</p></article>`;
      el.dataset.state = state;
      return;
    }
    const statusText = error && error.status ? `HTTP ${error.status}` : "网络或超时";
    const detail = (error && (error.detail || error.message)) || "未知错误";
    el.innerHTML = `<article class="result-card" data-state="error">${meta}<h3>加载失败（${escapeHtml(statusText)}）</h3><p class="muted">${escapeHtml(step)} 请求 ${escapeHtml(path)} 失败：${escapeHtml(detail)}</p><div class="gate-actions"><button class="text-button" data-action="ops-retry" data-target="${escapeHtml(el.id)}">重试</button></div></article>`;
    el.dataset.state = state;
  }

  // 一个接口一个容器的通用加载：自行处理 loading → empty/error/ok 与重试。
  async function loadSection(config) {
    const el = typeof config.target === "string" ? $(config.target) : config.target;
    if (!el) return null;
    const { path, method = "GET", step = "", emptyWhen, emptyHint, render } = config;
    const retry = () => loadSection(config);
    renderState(el, { state: "loading", path, method, step });
    try {
      const data = await fetchJson(path, method === "GET" ? {} : { method });
      if (emptyWhen && emptyWhen(data)) {
        renderState(el, { state: "empty", path, method, step, hint: emptyHint });
        opsUiState.retry[el.id] = retry;
        return data;
      }
      renderState(el, { state: "ok", path, method, step, retry });
      render(el, data);
      return data;
    } catch (error) {
      if (isOpsViewCancel(error)) return null;
      renderState(el, { state: "error", path, method, step, error, retry });
      toast(`${step || "数据"}加载失败：${error.detail || error.message}`, true);
      return null;
    }
  }

  // 写操作统一走这里：失败时把后端 detail 原样提示，不让「静默失败」通过。
  async function callAction({ path, method = "POST", body, success, after }) {
    try {
      const data = await fetchJson(path, {
        method,
        body: body === undefined ? undefined : JSON.stringify(body),
      });
      if (success) toast(typeof success === "function" ? success(data) : success);
      if (after) after(data);
      return data;
    } catch (error) {
      toast(`操作失败（${error.status || "网络"}）：${error.detail || error.message}`, true);
      return null;
    }
  }

  // --- 能力与就绪状态（页头 + 运营日报面板）--------------------------------

  async function loadCapabilityHealth() {
    const token = ++capabilityHealthToken;
    const pillEl = $("#capability-pill");
    const textEl = $("#capability-status-text");
    const dotEl = $("#capability-dot");
    const panel = $("#capability-health");
    // 记录上一次的判定，切页取消时原样恢复，避免页头能力灯停在「正在读取」。
    const previous = {
      pill: pillEl ? pillEl.dataset.state || "" : "",
      text: textEl ? textEl.textContent || "" : "",
      dot: dotEl ? dotEl.className || "" : "",
      panel: panel ? panel.innerHTML : null,
    };
    if (pillEl) pillEl.dataset.state = "loading";
    if (textEl) textEl.textContent = "正在读取能力状态";
    if (panel) renderState(panel, { state: "loading", path: "/api/health", step: "能力与就绪" });
    try {
      const health = await fetchJson("/api/health");
      // 只要有一次请求真正回来了，就把自动重取预算复位。
      capabilityHealthRetryBudget = 3;
      const readiness = health.readiness || {};
      const status = readiness.status || health.status || "unknown";
      const ready = readiness.ready === true && status === "ready";
      const mode = readiness.mode || health.mode || "unknown";
      const blocking = readiness.blocking_reasons || health.blocking_reasons || [];
      const modeText = MODE_LABELS[mode] || mode;
      // 未就绪时必须写明「未就绪」，不允许显示绿色的「正常」。
      const summary = ready ? `能力已就绪 · ${modeText}` : `未就绪（${blocking.length ? `${blocking.length} 项阻断` : modeText}）`;
      if (pillEl) {
        pillEl.dataset.state = ready ? "ready" : "not_ready";
        pillEl.title = ready ? `全部能力就绪 · 模式 ${modeText}` : `未就绪原因：\n${(blocking.length ? blocking : ["没有返回阻断原因"]).join("\n")}`;
      }
      if (dotEl) dotEl.className = `capability-dot ${ready ? "ok" : "warn"}`;
      if (textEl) textEl.textContent = summary;
      if (!panel) return;
      renderState(panel, { state: "ok", path: "/api/health", step: "能力与就绪", retry: loadCapabilityHealth });
      const reasons = blocking.length
        ? blocking.map((item) => `<li>${escapeHtml(item)}</li>`).join("")
        : "<li>没有阻断项</li>";
      panel.innerHTML = card(
        `能力状态：${READINESS_LABELS[status] || status}`,
        `${pill(ready ? "pass" : "block")}<span>模式 ${escapeHtml(modeText)}</span><span>检查于 ${escapeHtml(health.checked_at || "—")}</span>`,
        `<p class="muted">${
          ready
            ? "全部能力就绪；真实采集与真实发布仍需要人工确认与真实样本验证。"
            : "存在未就绪能力：真实采集与真实发布仍受限制。这里只陈述能力判定，不把接口存在当成能力已验证。"
        }</p>
         <ul class="muted">${reasons}</ul>
         <p class="muted">${escapeHtml(readiness.limit || "就绪只代表本机能力判定；真实采集与真实发布仍需人工确认。")}</p>`
      );
    } catch (error) {
      // 被更新的请求取代：不要用旧结果覆盖页头。
      if (token !== capabilityHealthToken) return;
      // 切页取消不是故障：恢复上次判定，不把页头能力灯刷成「读取失败」。
      if (isOpsViewCancel(error)) {
        if (!capabilityTextIsLoading(previous.text)) {
          if (pillEl) {
            if (previous.pill) pillEl.dataset.state = previous.pill;
            else delete pillEl.dataset.state;
          }
          if (textEl) textEl.textContent = previous.text;
          if (dotEl) dotEl.className = previous.dot;
          if (panel && previous.panel !== null) panel.innerHTML = previous.panel;
          return;
        }
        // 快照还是初始加载文案（启动阶段的第一次切页）：恢复它会把页头永久钉在
        // 「正在读取」。取消语义上应重新发起，而不是渲染成失败。
        if (scheduleCapabilityHealthRetry(token)) return;
        // 连续切页把重试预算用尽：退化成可重试的失败态，至少不会停在加载中。
        const cancelledDetail = "请求已取消（页面切换过于频繁），请重试";
        if (pillEl) pillEl.dataset.state = "error";
        if (textEl) textEl.textContent = `未就绪（能力状态读取失败：${cancelledDetail}）`;
        if (dotEl) dotEl.className = "capability-dot warn";
        if (panel) {
          renderState(panel, {
            state: "error",
            path: "/api/health",
            step: "能力与就绪",
            error: { detail: cancelledDetail },
            retry: loadCapabilityHealth,
          });
        }
        return;
      }
      const detail = error.detail || error.message;
      if (pillEl) pillEl.dataset.state = "error";
      if (textEl) textEl.textContent = `未就绪（能力状态读取失败：${detail}）`;
      if (dotEl) dotEl.className = "capability-dot warn";
      if (panel) renderState(panel, { state: "error", path: "/api/health", step: "能力与就绪", error, retry: loadCapabilityHealth });
    }
  }

  // --- 热点趋势 -------------------------------------------------------------

  const trendWindowMinutes = () => TREND_WINDOW_MINUTES[opsUiState.trend.window] || 1440;

  async function loadTrendSummary() {
    return loadSection({
      target: "#trend-summary",
      step: "热点趋势摘要",
      path: `/api/trends/summary?window_minutes=${trendWindowMinutes()}`,
      emptyWhen: (data) => !data || !data.total_candidates,
      emptyHint: `业务窗口 ${opsUiState.trend.window} 内还没有真实候选。先执行「执行今日采集任务」（需配置关键词）并评分，或在信号采集里导入真实证据；没有样本时不会显示 0 条热点。`,
      render: (el, summary) => {
        el.innerHTML = [
          metric("候选总数", summary.total_candidates, `评分规则 ${summary.algorithm_version || "—"}`),
          metric("待人工确认", summary.needs_human_review, "确认后才可称为热点", "gold"),
          metric("等待第二次快照", summary.waiting_for_second_snapshot, "不展示增长率", "cyan"),
          metric("音乐字段缺失", summary.missing_music_field, "无法推断，只能留空", "violet"),
        ].join("");
        $("#trend-nav-state").textContent = summary.needs_human_review
          ? `待确认 ${summary.needs_human_review}`
          : "";
      },
    });
  }

  async function loadTrendCandidates() {
    const tier = opsUiState.trend.tier;
    return loadSection({
      target: "#trend-list",
      step: "热点候选列表",
      path: `/api/trends?limit=30&window_minutes=${trendWindowMinutes()}${tier ? `&tier=${encodeURIComponent(tier)}` : ""}`,
      emptyWhen: (data) => !Array.isArray(data) || data.length === 0,
      emptyHint: tier
        ? `当前分层（${label(tier)}）没有真实候选。切换到「全部分层」查看其他窗口的样本；空结果不会补 0。`
        : `业务窗口 ${opsUiState.trend.window} 内还没有候选。执行「执行今日采集任务」并在信号采集导入真实证据后，评分才会生成候选。`,
      render: (el, items) => {
        el.innerHTML = items.map(renderTrendCard).join("");
        $("#trend-list-hint").textContent = `${items.length} 条候选 · ${tier ? `已按「${label(tier)}」筛选` : "按最终优先级排序"}`;
      },
    });
  }

  function renderTrendCard(item) {
    const content = item.content || {};
    const rights = content.rights || {};
    const confidence = (item.explanation || {}).confidence || {};
    const snapshots = confidence.snapshot_count ?? 0;
    const decision = item.decision;
    const decisionText = decision
      ? `${DECISION_LABELS[decision.decision] || decision.decision} / ${decision.decided_by || "—"}`
      : "未判定";
    const displayTitle =
      content.title || (content.topics || [])[0] || "标题未取到，建议先补工作标题";
    return `<article class="result-card" data-content-id="${escapeAttr(item.content_id)}">
        <div class="meta"><span class="tag">${escapeHtml(item.tier_label || label(item.tier))}</span><span>${escapeHtml(item.bucket_start || "")}</span><span>内容 ${escapeHtml(item.content_id)}</span></div>
        <h3>${escapeHtml(displayTitle)}</h3>
        <div class="meta"><span>热度 ${num(item.heat_score)}</span><span>价值 ${num(item.value_score)}</span><span>置信 ${num(item.confidence_factor)}</span><span>快照 ${num(snapshots)} 次</span></div>
        <div class="meta">
          <span>${rights.commercial_use_confirmed ? "版权：已确认可商用" : "版权：仅趋势参考"}</span>
          <span>${escapeHtml(content.content_type || "类型未知")}</span>
          <span>${content.music ? "音乐已记录" : "音乐未获取"}</span>
          <span>人工判定：${escapeHtml(decisionText)}</span>
        </div>
        <div class="gate-actions">
          <button class="text-button" data-action="trend-detail" data-id="${escapeAttr(item.content_id)}">查看详情</button>
          <button class="text-button" data-action="trend-decision" data-id="${escapeAttr(item.content_id)}" data-decision="observe_only">仅观察</button>
          <button class="text-button" data-action="trend-decision" data-id="${escapeAttr(item.content_id)}" data-decision="to_topic">进入选题</button>
          <button class="text-button" data-action="trend-template" data-id="${escapeAttr(item.content_id)}">进模板研究</button>
          <button class="text-button" data-action="trend-decision" data-id="${escapeAttr(item.content_id)}" data-decision="ignore">忽略</button>
        </div>
      </article>`;
  }

  async function loadTrendTemplates() {
    return loadSection({
      target: "#template-list",
      step: "模板候选",
      path: "/api/trends/templates?limit=20",
      emptyWhen: (data) => !(data.items || []).length,
      emptyHint: "暂无真实样本：只有在候选详情里人工确认「版权明确可商用且无需重新创作」后，模板候选才会出现在这里；权利不明的内容只能作为趋势参考。",
      render: (el, data) => {
        el.innerHTML = data.items.map(renderTemplateCard).join("");
      },
    });
  }

  function renderTemplateCard(item) {
    const actions =
      item.status === "confirmed"
        ? `<div class="gate-actions"><button class="text-button" data-action="template-reject" data-id="${item.id}">退回</button></div>`
        : "";
    return `<article class="result-card" data-template-id="${item.id}">
        <div class="meta">${pill(item.status)}<span>内容 ${escapeHtml(item.content_id)}</span><span>确认人 ${escapeHtml(item.confirmed_by || "—")}</span><span>${escapeHtml(item.content_type || "类型未知")}</span></div>
        <h3>${escapeHtml(item.title || item.content_id)}</h3>
        <div class="meta"><span>版权 ${escapeHtml(item.rights_status || "—")}</span><span>素材 ${num((item.media_refs || []).length)} 个</span><span>更新 ${escapeHtml(item.updated_at || "—")}</span></div>
        <p class="muted">${escapeHtml(item.note || "仅用于产品更新与再创作参考，不得直接搬运素材")}</p>
        ${actions}
      </article>`;
  }

  async function loadTrendDetail(contentId) {
    if (!contentId) return null;
    opsUiState.trend.detailId = contentId;
    $("#trend-detail-hint").textContent = `内容 ${contentId}`;
    return loadSection({
      target: "#trend-detail",
      step: "热点候选详情",
      path: `/api/trends/${encodeURIComponent(contentId)}?window_minutes=${trendWindowMinutes()}`,
      emptyWhen: () => false,
      render: (el, detail) => {
        el.innerHTML = renderTrendDetail(detail);
      },
    });
  }

  function renderTrendDetail(detail) {
    const snapshots = detail.snapshots || [];
    const latest = snapshots[0] || {};
    const score = detail.score || {};
    const increments = detail.increments || {};
    const rates = detail.rates || {};
    const decision = detail.decision;
    const inWindow = detail.in_observation_window;
    const windowText =
      inWindow === false
        ? `<span class="tag warning">不在业务窗口</span><p class="muted">${escapeHtml(detail.window_reason || "该内容不在当前业务窗口内，不作为当前热点候选。")}</p>`
        : `<span class="tag">在业务窗口内</span><p class="muted">窗口 ${escapeHtml(detail.observation_window || "—")}（${escapeHtml(detail.window_start || "—")} ~ ${escapeHtml(detail.window_end || "—")}）</p>`;
    const inc = (name) => {
      const value = increments[name];
      if (value === null || value === undefined) return NO_SAMPLE;
      if (typeof value === "object") {
        if (value.value === null || value.value === undefined) {
          return value.status === "waiting_for_second_snapshot"
            ? "等待第二次快照"
            : NO_SAMPLE;
        }
        return formatCount(value.value);
      }
      return formatCount(value);
    };
    const likeRate = rates.like_rate;
    const rateText =
      likeRate === null || likeRate === undefined || !Number.isFinite(Number(likeRate))
        ? "暂无真实样本（缺少曝光分母，不输出互动率）"
        : percent(Number(likeRate));
    const decisionText = decision
      ? `${DECISION_LABELS[decision.decision] || decision.decision} / ${decision.decided_by || "—"}`
      : "未判定";
    const displayTitle =
      latest.title || (latest.topics || [])[0] || "标题未取到，建议先补工作标题";
    return (
      card(
        displayTitle,
        `${escapeHtml(detail.content_id)}<span>快照 ${snapshots.length} 条</span><span>摘要置信 ${num((score.confidence_factor ?? detail.latest_score?.confidence_factor))}</span>`,
        `<div class="meta"><span>${escapeHtml(latest.content_type || "类型未知")}</span><span>作者 ${escapeHtml(latest.author_id || "—")}</span><span>发布时间 ${escapeHtml(detail.published_at || "—")}</span></div>
         <div class="meta"><span>点赞 ${num(latest.likes)}</span><span>收藏 ${num(latest.saves)}</span><span>评论 ${num(latest.comments)}</span><span>转发 ${num(latest.shares)}</span></div>
         ${latest.title ? "" : '<p class="muted">这条候选没有取到标题，已用话题兜底；进入选题前建议先人工补一个工作标题。</p>'}
         ${windowText}`
      ) +
      card(
        "评分与观察计数",
        `${pill(score.tier || "no_data")}<span>${escapeHtml(score.tier_label || "当前窗口没有评分")}</span><span>规则 ${escapeHtml(score.algorithm_version || "—")}</span>`,
        `<div class="meta"><span>热度 ${num(score.heat_score)}</span><span>价值 ${num(score.value_score)}</span><span>置信 ${num(score.confidence_factor)}</span></div>
         <div class="meta"><span>点赞增量 ${inc("likes")}</span><span>收藏增量 ${inc("saves")}</span><span>评论增量 ${inc("comments")}</span><span>转发增量 ${inc("shares")}</span></div>
         <p class="muted">互动率：${rateText}</p>`
      ) +
      card(
        "人工确认",
        `${pill(decision ? "ok" : "insufficient")}<span>当前判定：${escapeHtml(decisionText)}</span>`,
        `<p class="muted">确认动作会写入人工确认人与时间；系统不会代替你做判断。</p>
         <div class="gate-actions">
           <button class="text-button" data-action="trend-decision" data-id="${escapeAttr(detail.content_id)}" data-decision="observe_only">仅观察</button>
           <button class="text-button" data-action="trend-decision" data-id="${escapeAttr(detail.content_id)}" data-decision="to_topic">进入选题</button>
           <button class="text-button" data-action="trend-template" data-id="${escapeAttr(detail.content_id)}">进模板研究</button>
           <button class="text-button" data-action="trend-decision" data-id="${escapeAttr(detail.content_id)}" data-decision="ignore">忽略</button>
         </div>`
      ) +
      card(
        "口径与局限",
        `<span class="tag">不夸大</span>`,
        `<ul class="muted"><li>「真热点候选」需人工确认后才可称为确认热点。</li><li>没有第二次快照的内容不展示增长率。</li><li>没有曝光分母时不输出互动率。</li><li>热点内容默认只能作为趋势与结构参考，不自动进入商用模板库。</li></ul>`
      )
    );
  }

  async function loadTrends() {
    const input = $("#trend-operator");
    if (input && !input.value) input.value = localStorage.getItem("jicreate-operator") || "";
    // 三块内容各自独立请求与四态：一个接口失败不会拖垮其余区域。
    await Promise.all([loadTrendSummary(), loadTrendCandidates(), loadTrendTemplates()]);
  }

  async function decideTrend(contentId, decision) {
    const who = needOperator();
    if (!who) return;
    if (decision === "to_topic") {
      // 先落人工确认记录，再由后端生成选题卡；两个动作都保留审计。
      const confirmed = await callAction({
        path: `/api/trends/${encodeURIComponent(contentId)}/decision`,
        body: { decision, note: "页面进入选题", decided_by: who },
        success: () => "已记录人工确认",
        after: () => {
          loadTrends();
          if (opsUiState.trend.detailId === contentId) loadTrendDetail(contentId);
        },
      });
      if (!confirmed) return;
      // 先给当前卡片一个即时反馈，避免列表刷新前仍显示「未判定」。
      const cardEl = document.querySelector(
        `[data-content-id="${CSS.escape(contentId)}"]`
      );
      if (cardEl) {
        cardEl.querySelectorAll(".meta").forEach((el) => {
          if (el.textContent.includes("人工判定：未判定")) {
            el.textContent = el.textContent.replace(
              "人工判定：未判定",
              `人工判定：进入选题 / ${who}`
            );
          }
        });
      }
      const result = await callAction({
        path: `/api/trends/${encodeURIComponent(contentId)}/topic`,
        body: { confirmed_by: who, note: "页面进入选题" },
        success: (data) => data.note || "已创建选题卡",
        after: () => {},
      });
      if (result) {
        await loadTopics();
        showView("trends");
        setTimeout(() => {
          const card = document.querySelector(
            `.topic-card[data-topic-id="${result.topic_card_id}"]`
          );
          if (card) {
            card.scrollIntoView({ behavior: "smooth", block: "center" });
            card.classList.add("is-selected");
          }
        }, 150);
      }
      return;
    }
    await callAction({
      path: `/api/trends/${encodeURIComponent(contentId)}/decision`,
      body: { decision, note: `页面操作：${decision}`, decided_by: who },
      success: "已记录人工判定",
      after: () => {
        loadTrends();
        if (opsUiState.trend.detailId === contentId) loadTrendDetail(contentId);
      },
    });
  }

  async function confirmTemplate(contentId) {
    const who = needOperator();
    if (!who) return;
    await callAction({
      path: `/api/trends/${encodeURIComponent(contentId)}/template`,
      body: { confirmed_by: who, note: "页面确认进入模板研究" },
      success: (result) => result.note_message || "已确认为模板候选",
      after: () => {
        loadTrends();
        if (opsUiState.trend.detailId === contentId) loadTrendDetail(contentId);
        setTimeout(() => {
          const list = $("#template-list");
          if (list) list.scrollIntoView({ behavior: "smooth", block: "center" });
        }, 150);
      },
    });
  }

  async function rejectTemplate(id) {
    const who = needOperator();
    if (!who) return;
    await callAction({
      path: `/api/trends/templates/${encodeURIComponent(id)}/reject`,
      body: { rejected_by: who, note: "页面退回" },
      success: "已退回模板候选",
      after: () => {
        loadTrends();
        if (opsUiState.trend.detailId) loadTrendDetail(opsUiState.trend.detailId);
      },
    });
  }

  async function runTrendTask() {
    const keywords = ($("#trend-keywords")?.value || "")
      .split(/[,，\s]+/)
      .map((item) => item.trim())
      .filter(Boolean);
    if (!keywords.length) {
      return toast("请填写关键词（留空请在后端配置 TREND_KEYWORDS）", true);
    }
    try {
      const task = await fetchJson("/api/trends/tasks", {
        method: "POST",
        body: JSON.stringify({ keywords, time_window: "24h", limit: 20 }),
      });
      const runId = task.run.id;
      if (!task.created) {
        toast("今日任务已存在，复用已有记录，不重复采集");
        return;
      }
      const result = await fetchJson(`/api/trends/tasks/${runId}/run`, { method: "POST" });
      toast(
        result.new_snapshots === undefined
          ? `任务状态：${label(result.status)}（可能是登录态或网络问题，查看信号采集）`
          : `采集完成：新增快照 ${result.new_snapshots}，评分 ${result.scored}`
      );
      loadTrends();
    } catch (error) {
      toast(`采集任务失败（${error.status || "网络"}）：${error.detail || error.message}`, true);
    }
  }

  // --- 目标账号 -------------------------------------------------------------

  async function loadAccountList() {
    return loadSection({
      target: "#account-list",
      step: "观察列表",
      path: "/api/accounts",
      emptyWhen: (data) => !Array.isArray(data) || data.length === 0,
      emptyHint: "暂无真实样本：填写账号链接或 ID 并「加入观察列表」后，采集到的快照才会形成观察样本；没有账号时不会显示 0 个账号作为结论。",
      render: (el, targets) => {
        $("#account-count-hint").textContent = `共 ${targets.length} 个观察账号`;
        el.innerHTML = targets.map(renderAccountCard).join("");
      },
    });
  }

  function renderAccountCard(item) {
    return `<article class="result-card" data-account-id="${escapeAttr(item.account_id)}">
        <div class="meta">${pill(item.status)}<span>${escapeHtml(item.refresh_policy || "")}</span><span>${escapeHtml(item.freshness?.label || "")}</span></div>
        <h3>${escapeHtml(item.display_name || item.account_id)}</h3>
        <div class="meta"><span>${escapeHtml(item.account_id)}</span><span>${escapeHtml(item.industry || "行业未填")}</span><span>分析权限 ${item.analysis_allowed ? "已开" : "未开"}</span></div>
        <div class="meta"><span>最近成功 ${escapeHtml(item.last_success_at || "—")}</span><span>最近异常 ${escapeHtml(item.last_error_at || "—")}</span></div>
        ${item.last_error ? `<p class="muted">${escapeHtml(item.last_error)}</p>` : ""}
        <div class="gate-actions">
          <button class="text-button" data-action="account-detail" data-id="${escapeAttr(item.account_id)}">查看特征</button>
          <button class="text-button" data-action="account-capture" data-id="${escapeAttr(item.account_id)}">采集一次</button>
          <button class="text-button" data-action="account-toggle" data-id="${escapeAttr(item.account_id)}" data-status="${escapeAttr(item.status)}">${item.status === "paused" ? "恢复" : "暂停"}</button>
          <button class="text-button" data-action="account-delete" data-id="${escapeAttr(item.account_id)}">删除</button>
        </div>
      </article>`;
  }

  async function loadProposals() {
    return loadSection({
      target: "#proposal-list",
      step: "观察提案",
      path: "/api/accounts/topic-proposals?status=pending",
      emptyWhen: (data) => !Array.isArray(data) || data.length === 0,
      emptyHint: "暂无真实样本：目标账号采集后产生的观察提案会出现在这里，且必须人工确认后才进入选题池。",
      render: (el, proposals) => {
        el.innerHTML = proposals
          .map((item) =>
            card(
              item.title,
              `${pill(item.status)}<span>${escapeHtml(item.account_id || "")}</span><span>${escapeHtml(item.content_function || "")}</span>`,
              `<p class="muted">${escapeHtml(item.angle || "无角度说明")}</p>
               ${item.user_problem ? `<p class="muted">用户问题：${escapeHtml(item.user_problem)}</p>` : ""}
               <div class="gate-actions">
                 <button class="text-button" data-action="proposal-confirm" data-id="${item.id}">确认进入选题池</button>
                 <button class="text-button" data-action="proposal-reject" data-id="${item.id}">拒绝</button>
               </div>`
            )
          )
          .join("");
      },
    });
  }

  async function loadAccounts() {
    await Promise.all([loadAccountList(), loadProposals()]);
  }

  async function openAccount(accountId) {
    opsUiState.accounts.detailId = accountId;
    const el = $("#account-detail");
    const retry = () => openAccount(accountId);
    $("#account-detail-hint").textContent = accountId;
    const paths = [
      `/api/accounts/${encodeURIComponent(accountId)}/summary`,
      `/api/accounts/${encodeURIComponent(accountId)}/compare`,
    ];
    renderState(el, { state: "loading", path: paths[0], step: "账号特征" });
    try {
      const [summary, compare] = await Promise.all(
        paths.map((path) => fetchJson(path))
      );
      renderState(el, { state: "ok", path: paths[0], step: "账号特征", retry });
      const sampleSize = summary.sample_size ?? 0;
      const topics = (summary.topic_distribution?.items || [])
        .slice(0, 6)
        .map((item) => `${escapeHtml(item.topic)} ×${num(item.count)}`)
        .join("、");
      const quality = summary.data_quality || {};
      el.innerHTML =
        card(
          summary.display_name || accountId,
          `${pill(sampleSize > 0 ? "ok" : "insufficient")}<span>${sampleSize > 0 ? `样本 ${num(sampleSize)} 条` : "暂无真实样本（还没有采集到快照）"}</span><span>窗口 ${num(summary.window?.days)} 天</span>`,
          `<div class="meta">
             <span>标题均长 ${num(summary.title_profile?.avg_length)} 字</span>
             <span>视频占比 ${num(summary.type_ratio?.video_share)}</span>
             <span>发布频率 ${num(summary.publish_frequency?.notes_per_day)} 条/天</span>
             <span>高频时段 ${escapeHtml((summary.publish_hours?.top_hours || []).join("、") || "—")}</span>
           </div>
           <p class="muted">主要话题：${topics || "暂无真实样本（话题分布需要至少一条真实快照）"}</p>
           <p class="muted">数据质量：${escapeHtml(Object.keys(quality).map((key) => `${key}=${quality[key] === null ? "缺失" : quality[key]}`).join("；") || "—")}</p>
           <p class="muted">局限：${escapeHtml((summary.limitations || []).join("；") || "—")}</p>`
        ) +
        card(
          "与公司账号对比",
          `${pill(compare.differentiation_opportunities?.length ? "ok" : "insufficient")}<span>规则 ${escapeHtml(compare.profile_version || "")}</span>`,
          `<div class="meta"><span>共通点 ${countOrDash((compare.same_points || []).length)}</span><span>可借鉴 ${countOrDash((compare.borrowable || []).length)}</span><span>不可迁移 ${countOrDash((compare.not_transferable || []).length)}</span><span>差异化机会 ${countOrDash((compare.differentiation_opportunities || []).length)}</span></div>
           <p class="muted">${escapeHtml((compare.differentiation_opportunities || []).join("；") || "暂无真实样本，暂不做差异化判断")}</p>
           <p class="muted">${escapeHtml(compare.note || "")}</p>`
        );
    } catch (error) {
      if (isOpsViewCancel(error)) return;
      renderState(el, { state: "error", path: error.path || paths[0], step: "账号特征", error, retry });
      toast(`账号特征加载失败：${error.detail || error.message}`, true);
    }
  }

  async function createAccount() {
    const accountId = $("#account-id").value.trim();
    if (!accountId) return toast("请填写账号链接或 ID", true);
    await callAction({
      path: "/api/accounts",
      body: {
        account_id: accountId,
        display_name: $("#account-name").value.trim(),
        purpose: $("#account-purpose").value.trim(),
        refresh_policy: $("#account-refresh-policy").value,
      },
      success: "已加入观察列表",
      after: () => {
        $("#account-id").value = "";
        $("#account-name").value = "";
        $("#account-purpose").value = "";
        loadAccounts();
      },
    });
  }

  function renderRecommendation(item) {
    const fans = item.fans_value ? `${num(item.fans_value)} 粉丝` : "粉丝数未取到";
    return `<article class="result-card" data-recommend-id="${escapeAttr(item.user_id)}">
        <div class="meta">${pill("candidate")}<span>${escapeHtml(item.match_reason || "同赛道")}</span><span>${escapeHtml(fans)}</span></div>
        <h3>${escapeHtml(item.nickname || item.user_id)}</h3>
        <div class="meta"><span>${escapeHtml(item.red_id || "")}</span><span>${escapeHtml(item.note_count || "笔记数未取到")}</span></div>
        <p class="muted">${escapeHtml(item.description || "简介未取到")}</p>
        <div class="gate-actions">
          <button class="text-button" data-action="account-recommend-add"
            data-user-id="${escapeAttr(item.user_id)}"
            data-name="${escapeAttr(item.nickname || "")}"
            data-home="${escapeAttr(item.home_url || "")}">加入观察</button>
        </div>
      </article>`;
  }

  async function recommendAccounts() {
    const keyword = ($("#account-recommend-keyword")?.value || "").trim();
    if (!keyword) return toast("请先输入关键词，例如「修图AIGC」「拍摄技巧」", true);
    const el = $("#account-recommend-list");
    const hint = $("#account-recommend-hint");
    renderState(el, { state: "loading", path: "/api/accounts/recommend", step: "账号推荐" });
    if (hint) hint.textContent = `正在搜索「${keyword}」相关账号…`;
    try {
      const data = await fetchJson("/api/accounts/recommend", {
        method: "POST",
        body: JSON.stringify({ keyword, limit: 8 }),
      });
      const items = data.items || [];
      if (!items.length) {
        renderState(el, {
          state: "empty",
          path: "/api/accounts/recommend",
          step: "账号推荐",
          hint: `没有找到与「${keyword}」足够相关的账号；可以换一个更具体的赛道词。`,
        });
        if (hint) hint.textContent = "没有找到可推荐账号。";
        return;
      }
      renderState(el, { state: "ok", path: "/api/accounts/recommend", step: "账号推荐" });
      el.innerHTML = items.map(renderRecommendation).join("");
      if (hint) hint.textContent = `找到 ${items.length} 个「${keyword}」相关账号；加入观察后会记住，并在选题与初稿里作为参考。`;
    } catch (error) {
      if (isOpsViewCancel(error)) return;
      renderState(el, {
        state: "error",
        path: "/api/accounts/recommend",
        step: "账号推荐",
        error,
        retry: recommendAccounts,
      });
      if (hint) hint.textContent = "账号推荐失败，请检查采集登录态后重试。";
    }
  }

  async function addRecommendedAccount(target) {
    const keyword = ($("#account-recommend-keyword")?.value || "").trim();
    const userId = target.dataset.userId || "";
    if (!userId) return toast("推荐账号缺少平台 ID，无法加入观察", true);
    await callAction({
      path: "/api/accounts",
      body: {
        account_id: userId,
        platform_user_id: userId,
        identity_source: "url",
        display_name: target.dataset.name || "",
        source_url: target.dataset.home || "",
        purpose: keyword ? `关键词推荐：${keyword}` : "关键词推荐账号",
        industry: keyword,
        refresh_policy: "manual",
        analysis_allowed: false,
      },
      success: "已加入观察列表，后续选题与初稿会参考该账号定位",
      after: () => {
        loadAccounts();
        target.closest("[data-recommend-id]")?.remove();
      },
    });
  }

  async function captureAccount(accountId) {
    await callAction({
      path: `/api/accounts/${encodeURIComponent(accountId)}/capture`,
      body: {},
      success: (result) => result.message || `采集完成：${num(result.saved ?? result.notes?.length)} 条`,
      after: loadAccounts,
    });
  }

  async function accountAction(action, accountId, status) {
    if (action === "account-toggle") {
      const path = status === "paused" ? "resume" : "pause";
      await callAction({
        path: `/api/accounts/${encodeURIComponent(accountId)}/${path}`,
        success: status === "paused" ? "已恢复观察" : "已暂停该账号",
        after: loadAccounts,
      });
    } else if (action === "account-delete") {
      await callAction({
        path: `/api/accounts/${encodeURIComponent(accountId)}`,
        method: "DELETE",
        success: "已移除该账号",
        after: () => {
          if (opsUiState.accounts.detailId === accountId) {
            opsUiState.accounts.detailId = "";
            $("#account-detail-hint").textContent = "选择左侧账号";
            $("#account-detail").innerHTML = '<div class="result-card muted">尚未选择账号。</div>';
          }
          loadAccounts();
        },
      });
    }
  }

  async function proposalAction(id, action) {
    const who = needOperator();
    if (!who) return;
    const path = action === "proposal-confirm" ? "confirm" : "reject";
    await callAction({
      path: `/api/accounts/topic-proposals/${id}/${path}`,
      body: { confirmed_by: who, note: "页面操作" },
      success: action === "proposal-confirm" ? "已进入选题池" : "已拒绝提案",
      after: loadAccounts,
    });
  }

  // --- 运营日报 -------------------------------------------------------------

  async function loadOpsCheckpoints() {
    return loadSection({
      target: "#checkpoint-list",
      step: "今日检查点",
      path: "/api/ops/checkpoints",
      emptyWhen: (data) => !(data.items || []).length,
      emptyHint: "暂无真实样本：今天还没有采集、发布或审核记录。执行一次真实采集或发布演练后，检查点才会带上真实状态。",
      render: (el, data) => {
        el.innerHTML = data.items
          .map((item) =>
            card(
              `${item.time} ${item.name}`,
              `${pill(item.status)}<span>${escapeHtml(item.owner || "")}</span>`,
              `<p class="muted">${escapeHtml(item.detail || "")}</p>${item.action ? `<p class="muted">建议：${escapeHtml(item.action)}</p>` : ""}`
            )
          )
          .join("");
      },
    });
  }

  async function loadOpsGate() {
    return loadSection({
      target: "#gate-list",
      step: "准入判定",
      path: "/api/ops/gate",
      emptyWhen: (data) => !(data.conditions || []).length,
      emptyHint: "暂无真实样本：准入判定需要窗口内的采集、发布与快照记录；空窗口时不会显示通过。",
      render: (el, gate) => {
        $("#gate-verdict").textContent = gate.all_passed
          ? "可扩频"
          : gate.insufficient.length
            ? "样本不足"
            : "暂不扩频";
        el.innerHTML =
          (gate.conditions || [])
            .map((item) =>
              card(
                item.label,
                `${pill(item.state)}<span>${item.passed ? "已通过" : "未通过"}</span>`,
                `<p class="muted">${escapeHtml(item.detail || "")}</p>`
              )
            )
            .join("") +
          card("结论", pill(gate.all_passed ? "pass" : "insufficient"), `<p class="muted">${escapeHtml(gate.decision || "")}</p>`);
      },
    });
  }

  async function loadOpsDaily() {
    const metricsEl = $("#daily-metrics");
    const detailEl = $("#daily-detail");
    const path = "/api/ops/daily";
    const retry = () => loadOpsDaily();
    renderState(metricsEl, { state: "loading", path, step: "今日数据" });
    renderState(detailEl, { state: "loading", path, step: "今日数据" });
    try {
      const daily = await fetchJson(path);
      renderState(metricsEl, { state: "ok", path, step: "今日数据", retry });
      renderState(detailEl, { state: "ok", path, step: "今日数据", retry });
      const publish = daily.publish || {};
      const collection = daily.collection || {};
      const jobs = daily.content?.jobs ?? 0;
      const topics = daily.topics?.candidates ?? 0;
      const sessions = publish.sessions ?? 0;
      const runs = collection.runs ?? 0;
      const hasSamples = runs > 0 || sessions > 0 || jobs > 0 || topics > 0;
      $("#daily-date").textContent = daily.report_date || "—";
      metricsEl.innerHTML = [
        metric(
          "采集任务",
          hasSamples ? countOrDash(runs) : "—",
          runs > 0 ? `成功 ${num(collection.completed)} / 失败 ${num(collection.failed)}` : "今日无采集记录（暂无真实样本）"
        ),
        metric(
          "发布成功率",
          rate(publish.success_rate),
          sessions > 0 ? `会话 ${num(sessions)} 个` : "今日无发布会话（暂无真实样本）",
          "cyan"
        ),
        metric(
          "结果未知",
          sessions > 0 ? num(publish.unknown) : "—",
          sessions > 0 ? "需人工核对，不自动重发" : "今日无发布会话（暂无真实样本）",
          "violet"
        ),
        metric(
          "重复发布",
          sessions > 0 ? num(publish.duplicate_publish_count) : "—",
          sessions > 0 ? "必须为 0" : "今日无发布会话（暂无真实样本）",
          "gold"
        ),
      ].join("");
      const missing = Object.entries(daily.missing_data || {})
        .filter(([, value]) => value)
        .map(([key, value]) => `${key}=${value}`)
        .join("；");
      const sampleCard = hasSamples
        ? card("样本状态", pill("ok"), `<p class="muted">今日有真实记录；以下比率的分母均为当日已知记录数。</p>`)
        : `<article class="result-card" data-state="empty"><div class="meta"><span class="tag">空态</span><span>今日数据</span></div><h3>${NO_SAMPLE}</h3><p class="muted">今天还没有采集、发布、选题或内容任务记录。执行一次真实采集或发布演练后才会出现带分母的比率；空数据不会显示 0，也不把「没有记录」说成「全部完成」。</p></article>`;
      detailEl.innerHTML =
        sampleCard +
        card("口径说明", `<span class="tag">分母透明</span>`, `<p class="muted">${escapeHtml(daily.denominator_note || "")}</p>`) +
        card("数据缺口", `<span class="tag">${missing ? "有缺口" : "无"}</span>`, `<p class="muted">${escapeHtml(missing || "今日未发现数据缺口")}</p>`) +
        card("已知局限", `<span class="tag">${num((daily.limits || []).length)} 条</span>`, `<p class="muted">${escapeHtml((daily.limits || []).join("；") || "—")}</p>`);
    } catch (error) {
      if (isOpsViewCancel(error)) return;
      const detail = error.detail || error.message;
      renderState(metricsEl, { state: "error", path: error.path || path, step: "今日数据", error, retry });
      renderState(detailEl, { state: "error", path: error.path || path, step: "今日数据", error, retry });
      toast(`今日数据加载失败：${detail}`, true);
    }
  }

  async function populateCreatorAccounts() {
    const select = $("#creator-insights-account");
    if (!select) return;
    try {
      const workbench = await fetchJson("/api/publish/workbench");
      const accounts = workbench.saved_accounts || [];
      const current = select.value;
      if (!accounts.length) {
        select.innerHTML = '<option value="">暂无已保存账号</option>';
        return;
      }
      select.innerHTML = accounts
        .map(
          (item) =>
            `<option value="${escapeAttr(item.key)}">${escapeHtml(item.display_name || item.key)} · ${num(item.cookie_count)} 个 Cookie</option>`
        )
        .join("");
      if (current && accounts.some((item) => item.key === current)) select.value = current;
    } catch (error) {
      if (isOpsViewCancel(error)) return;
      select.innerHTML = '<option value="">账号列表读取失败</option>';
    }
  }

  function creatorTargetsCard(targets) {
    if (!Array.isArray(targets) || !targets.length) return "";
    const chips = targets
      .slice(0, 6)
      .map(
        (item) =>
          `<span class="tag">${escapeHtml(item.display_name || item.name || "目标账号")}${item.industry ? ` · ${escapeHtml(item.industry)}` : ""}</span>`
      )
      .join("");
    const purposes = targets
      .slice(0, 6)
      .map((item) => String(item.purpose || "").trim())
      .filter(Boolean)
      .join("；");
    return card(
      "目标参考账号",
      `<span class="tag">已记忆</span><span>${targets.length} 个</span>`,
      `<div class="meta">${chips}</div>${purposes ? `<p class="muted">${escapeHtml(purposes)}</p>` : ""}
       <p class="muted">选题、初稿和发布前文案会参考这些账号的赛道与定位，不照抄具体表达。</p>`
    );
  }

  function renderCreatorInsights(data, targets = []) {
    const statusEl = $("#creator-insights-status");
    const messageEl = $("#creator-insights-message");
    const metricsEl = $("#creator-insights-metrics");
    const detailEl = $("#creator-insights-detail");
    if (!statusEl || !metricsEl || !detailEl) return;
    const status = String(data.status || "");
    const targetCard = creatorTargetsCard(targets);
    if (status !== "ok" && status !== "stale") {
      statusEl.textContent = data.status === "not_configured" ? "未配置账号" : "读取失败";
      statusEl.className = "status-chip warning";
      if (messageEl) messageEl.textContent = data.message || "暂时无法读取创作者平台数据。";
      metricsEl.innerHTML = "";
      metricsEl.dataset.state = "empty";
      detailEl.dataset.state = "empty";
      detailEl.innerHTML =
        card(
          "真实数据不可用",
          pill("insufficient"),
          `<p class="muted">${escapeHtml(data.message || "没有可用的创作者数据。")}</p><p class="muted">${escapeHtml((data.limitations || []).join("；") || "系统不会用本机数据冒充平台数据。")}</p>`
        ) + targetCard;
      return;
    }
    const account = data.account || {};
    // 成功分支同样要复位 data-state：否则上一轮的 loading 虚线框会一直留着，看着像还在读。
    metricsEl.dataset.state = "ok";
    detailEl.dataset.state = "ok";
    const seven = data.window?.seven || {};
    const thirty = data.window?.thirty || {};
    const latest = data.latest_note || {};
    const interactions = ["likes", "comments", "collects", "shares"].reduce(
      (sum, key) => sum + (Number(seven[key]) || 0),
      0
    );
    const stale = status === "stale";
    statusEl.textContent = stale ? "缓存数据" : "已读取";
    statusEl.className = stale ? "status-chip warning" : "status-chip ready";
    if (messageEl) {
      messageEl.textContent = stale
        ? `账号「${account.name || "—"}」｜${data.message || "当前显示最近一次成功快照。"}（快照时间 ${data.fetched_at || "—"}）`
        : `账号「${account.name || "—"}」｜抓取时间 ${data.fetched_at || "—"}；指标来自创作者中心真实返回。`;
    }
    metricsEl.innerHTML = [
      metric("曝光（7日）", num(seven.impressions), `30日 ${num(thirty.impressions)}`, "cyan"),
      metric("观看（7日）", num(seven.views), `封面点击率 ${num(seven.cover_click_rate)}%`, "blue"),
      metric("互动（7日）", num(interactions), "赞藏评转合计", "violet"),
      metric("发布（7日）", num(seven.published_notes), `粉丝 ${num(account.fans)}`, "gold"),
    ].join("");
    const accountCard = card(
      account.name || "当前账号",
      `${pill("ok")}<span>${escapeHtml(account.red_id || "小红书号未取到")}</span>`,
      `<div class="meta"><span>关注 ${num(account.follow_count)}</span><span>粉丝 ${num(account.fans)}</span><span>获赞收藏 ${num(account.likes_collects)}</span></div>
       <p class="muted">${escapeHtml(account.description || "账号简介未取到")}</p>`
    );
    const latestCard = latest.title
      ? card(
          "最新笔记",
          `${pill("candidate")}<span>${escapeHtml(latest.type || "")}</span>`,
          `<p class="muted">${escapeHtml(latest.title)}</p><p class="muted">笔记 ID：${escapeHtml(latest.id || "—")}</p>`
        )
      : "";
    const notes = Array.isArray(data.notes) ? data.notes : [];
    const notesSummary = data.notes_summary || {};
    const noteItems = notes
      .slice(0, 10)
      .map(
        (note) =>
          `<div class="note-row"><div><b>${escapeHtml(note.title || note.note_id || "未命名笔记")}</b><small>${escapeHtml(note.published_at || "发布时间未返回")}</small></div><span>观看 ${num(note.views)}</span><span>赞 ${num(note.likes)}</span><span>藏 ${num(note.collects)}</span><span>评 ${num(note.comments)}</span></div>`
      )
      .join("");
    const notesCard = notes.length
      ? card(
          "已发布笔记表现",
          `${pill("ok")}<span>共 ${num(notesSummary.count)} 篇｜观看 ${num(notesSummary.views)}｜赞藏评 ${num((Number(notesSummary.likes) || 0) + (Number(notesSummary.collects) || 0) + (Number(notesSummary.comments) || 0))}</span>`,
          `<div class="note-performance">${noteItems}</div>`
        )
      : "";
    const insightCards = (data.insights || [])
      .map((item) =>
        card(
          item.title,
          `${pill(item.level === "ok" ? "ok" : "warning")}<span>${escapeHtml(item.key || "")}</span>`,
          `<p class="muted">${escapeHtml(item.detail || "")}</p><p class="muted"><b>建议：</b>${escapeHtml(item.action || "")}</p>`
        )
      )
      .join("");
    const compareItems = (data.comparisons || [])
      .filter((item) => item && (item.summary || item.scale !== null))
      .map((item) => {
        const scale =
          item.scale === null || item.scale === undefined
            ? "同类分位未返回"
            : `超过 ${Math.round(Number(item.scale) * 100)}% 同类`;
        return `${escapeHtml(item.quota || "指标")}：${escapeHtml(item.summary || item.special_display || "—")}（${scale}）`;
      });
    const compareCard = compareItems.length
      ? card(
          "同类分位",
          `<span class="tag">平台口径</span>`,
          `<p class="muted">${compareItems.join("<br>")}</p>`
        )
      : "";
    const peerCards = (data.peers || [])
      .slice(0, 6)
      .map((item) =>
        card(
          item.nickname || item.user_id || "榜样账号",
          `${pill("candidate")}<span>${escapeHtml(item.category || "")}</span><span>${num(item.fans)} 粉丝</span>`,
          `<p class="muted">${escapeHtml(item.label || "")}</p>
           <p class="muted">代表笔记：${escapeHtml(item.top_note?.title || "—")}｜赞 ${num(item.top_note?.likes)}｜涨粉 ${num(item.top_note?.rise_fans)}</p>`
        )
      )
      .join("");
    detailEl.innerHTML =
      accountCard +
      latestCard +
      notesCard +
      insightCards +
      compareCard +
      (peerCards
        ? `<article class="result-card"><div class="meta"><span class="tag">竞品参考</span><span>官方成长榜样</span></div><h3>爆款特征参考</h3>${peerCards}</article>`
        : "") +
      targetCard +
      card(
        "数据局限",
        `<span class="tag">不伪造</span>`,
        `<p class="muted">${escapeHtml((data.limitations || []).join("；") || "—")}</p>`
      );
  }

  async function loadCreatorInsights(refresh = false) {
    const statusEl = $("#creator-insights-status");
    const metricsEl = $("#creator-insights-metrics");
    const detailEl = $("#creator-insights-detail");
    const messageEl = $("#creator-insights-message");
    if (!statusEl || !metricsEl || !detailEl) return;
    await populateCreatorAccounts();
    const accountKey = $("#creator-insights-account")?.value || "";
    statusEl.textContent = "读取中";
    statusEl.className = "status-chip";
    if (messageEl) messageEl.textContent = "正在用已保存的登录态读取创作者平台真实数据，约需 10—30 秒…";
    renderState(metricsEl, { state: "loading", path: "/api/creator/insights", step: "账号真实数据" });
    renderState(detailEl, { state: "loading", path: "/api/creator/insights", step: "账号真实数据" });
    try {
      const path = `/api/creator/insights?account_key=${encodeURIComponent(accountKey)}${refresh ? "&refresh=1" : ""}`;
      const targetsPromise = fetchJson("/api/accounts?status=active").catch(() => []);
      const data = await fetchJson(path);
      const targets = await targetsPromise;
      renderCreatorInsights(data, Array.isArray(targets) ? targets : []);
    } catch (error) {
      if (isOpsViewCancel(error)) return;
      statusEl.textContent = "读取失败";
      statusEl.className = "status-chip warning";
      if (messageEl) messageEl.textContent = `读取创作者数据失败：${error.detail || error.message}`;
      renderState(metricsEl, { state: "error", path: "/api/creator/insights", step: "账号真实数据", error, retry: () => loadCreatorInsights(true) });
      renderState(detailEl, { state: "error", path: "/api/creator/insights", step: "账号真实数据", error, retry: () => loadCreatorInsights(true) });
    }
  }

  async function loadOpsWeekly() {
    return loadSection({
      target: "#weekly-metrics",
      step: "周复盘",
      path: "/api/ops/weekly?days=7",
      emptyWhen: (data) => !data || (!data.collect_runs && !data.account_snapshots && !data.trend_evaluated),
      emptyHint: "暂无真实样本：近 7 天没有采集任务、账号快照或趋势评估记录。比率的分母为 0 时不会显示 0%，一律显示暂无真实样本。",
      render: (el, weekly) => {
        const rows = [
          ["采集成功率", weekly.collect_success_rate, `${num(weekly.collect_runs)} 次任务`, true],
          ["热点确认率", weekly.trend_confirm_rate, `${num(weekly.trend_confirmed)} / ${num(weekly.trend_evaluated)}`, true],
          ["账号快照完整率", weekly.account_snapshot_completeness, `${num(weekly.account_snapshots)} 条快照`, true],
          ["发布成功率", weekly.publish_success_rate, "会话为分母", true],
          ["结果未知率", weekly.publish_unknown_rate, "占比越低越好", true],
          ["异常页面次数", weekly.anomaly_page_count, "熔断次数", false],
          ["重复发布数", weekly.duplicate_publish_count, "必须为 0", false],
          ["人工接管均时", weekly.human_takeover_minutes, "分钟，近似值", false],
        ];
        $("#weekly-range").textContent = `${num(weekly.window_days)} 天`;
        el.innerHTML =
          rows
            .map(
              ([name, value, note, isRate]) =>
                `<article class="result-card"><div class="meta"><span>${name}</span><span>${isRate ? rate(value) : countOrDash(value)}</span></div><p class="muted">${escapeHtml(note)}</p></article>`
            )
            .join("") +
          card(
            "档位对比",
            pill(weekly.frequency_comparison?.comparable ? "pass" : "insufficient"),
            `<p class="muted">${escapeHtml(weekly.frequency_comparison?.verdict || "")}</p><p class="muted">${escapeHtml(weekly.frequency_comparison?.limit || "")}</p>`
          ) +
          card(
            "评分偏差",
            pill(weekly.scoring_deviation?.samples >= 3 ? "pass" : "insufficient"),
            `<p class="muted">${escapeHtml(weekly.scoring_deviation?.verdict || "")}</p><p class="muted">${escapeHtml(weekly.scoring_deviation?.limit || "")}</p>`
          );
      },
    });
  }

  async function loadOpsSchedule() {
    return loadSection({
      target: "#schedule-list",
      step: "定时任务",
      path: "/api/ops/schedule",
      emptyWhen: (data) => !(data.jobs || []).length,
      emptyHint: "暂无真实样本：当前没有登记任何定时任务，检查点与补跑都不会发生。",
      render: (el, schedule) => {
        el.innerHTML =
          (schedule.jobs || [])
            .map((job) =>
              card(
                `${job.at} ${job.label}`,
                `${pill(job.due_now ? "pending" : "ok")}<span>检查点 ${escapeHtml(job.checkpoint || "")}</span>`,
                `<p class="muted">上次：${escapeHtml(job.last?.at || "从未运行")}｜状态 ${label(job.last?.status || "no_data")}</p>`
              )
            )
            .join("") +
          card(
            "调度开关",
            pill(schedule.enabled ? "ok" : "insufficient"),
            `<p class="muted">${schedule.enabled ? `已启用，每 ${num(schedule.tick_seconds)} 秒检查一次到期任务` : "已关闭（ENABLE_SCHEDULER=false），只能手动补跑"}</p>`
          );
      },
    });
  }

  async function loadOpsCapabilities() {
    return loadSection({
      target: "#capability-list",
      step: "能力取舍",
      path: "/api/ops/capabilities",
      emptyWhen: (data) => !(data.production || []).length && !(data.deferred || []).length && !(data.hard_stop || []).length,
      emptyHint: "暂无真实样本：能力取舍清单由后端配置提供。",
      render: (el, capabilities) => {
        el.innerHTML = [
          ["进入正式版本", capabilities.production || []],
          ["继续暂缓", capabilities.deferred || []],
          ["硬性禁止", capabilities.hard_stop || []],
        ]
          .map(([title, rows]) =>
            card(
              title,
              `<span class="tag">${rows.length} 项</span>`,
              `<ul class="muted">${rows
                .map((row) => {
                  const name = typeof row === "string" ? row : row.name;
                  const reason = typeof row === "string" ? "" : row.reason;
                  return `<li>${escapeHtml(name)}${reason ? "：" + escapeHtml(reason) : ""}</li>`;
                })
                .join("")}</ul>`
            )
          )
          .join("");
      },
    });
  }

  async function loadOps() {
    await Promise.all([
      loadOpsCheckpoints(),
      loadOpsGate(),
      loadOpsDaily(),
      loadOpsWeekly(),
      loadOpsSchedule(),
      loadOpsCapabilities(),
    ]);
    loadCreatorInsights(false);
  }

  // --- 风险与异常 -----------------------------------------------------------

  async function loadRiskMetrics() {
    return loadSection({
      target: "#risk-metrics",
      step: "风险指标",
      path: "/api/behavior/overview",
      emptyWhen: () => false,
      render: (el, overview) => {
        const metrics = overview.stability?.metrics || {};
        const expansion = overview.frequency_expansion || {};
        // 窗口内没有任务/动作时显示「—」，不把「没有记录」渲染成 0。
        el.innerHTML = [
          metric("窗口任务", countOrDash(metrics.tasks), `${num(metrics.window_days)} 天观察窗${metrics.tasks ? "" : "（窗口内无记录）"}`),
          metric("窗口动作", countOrDash(metrics.actions), `失败率 ${rate(metrics.failed_action_rate)}`, "cyan"),
          metric(
            "异常页面率",
            metrics.tasks ? rate(metrics.anomaly_page_rate) : NO_SAMPLE,
            `${countOrDash(metrics.anomaly_events)} 次熔断`,
            "violet"
          ),
          metric("扩频资格", expansion.allowed ? "允许" : "不允许", expansion.reason || "需完成观察周期", "gold"),
        ].join("");
      },
    });
  }

  async function loadRiskStability() {
    return loadSection({
      target: "#risk-stability",
      step: "稳定性快照",
      path: "/api/behavior/stability",
      emptyWhen: () => false,
      render: (el, stability) => {
        const report = stability.report || {};
        const stableStatus = report.status || "no_data";
        const snapshots = stability.snapshots || [];
        $("#risk-stability-hint").textContent = `状态 ${label(stableStatus)}`;
        const snapshotCard = snapshots.length
          ? card(
              "观察周期",
              `${pill(stability.expansion?.status || "insufficient")}<span>快照 ${num(stability.expansion?.snapshots)} 次</span>`,
              `<p class="muted">${escapeHtml(stability.expansion?.reason || "")}</p>
               <ul class="muted">${snapshots
                 .slice(0, 5)
                 .map((item) => `<li>${escapeHtml(item.created_at || "")}：${escapeHtml(item.status || "")}</li>`)
                 .join("")}</ul>`
            )
          : `<article class="result-card" data-state="empty"><div class="meta"><span class="tag">空态</span><span>观察周期</span></div><h3>${NO_SAMPLE}</h3><p class="muted">还没有稳定性快照。至少需要同一观察周期内 2 次快照，才能判断是否允许扩频；空窗口不会被解释为稳定。</p></article>`;
        el.innerHTML =
          card(
            "稳定性判定",
            `${pill(stableStatus)}<span>规则 ${escapeHtml(report.behavior_version || "")}</span>`,
            `<ul class="muted">${(report.checks || [])
              .map((check) => `<li>${escapeHtml(check.name)}：${num(check.value)}（阈值 ${num(check.limit)}，${label(check.status)}）</li>`)
              .join("") || "<li>暂无检查项</li>"}</ul>
             <p class="muted">${escapeHtml((report.reasons || []).join("；") || "窗口内无异常记录")}</p>`
          ) + snapshotCard;
      },
    });
  }

  async function loadRiskActions() {
    return loadSection({
      target: "#risk-actions",
      step: "动作日志",
      path: "/api/behavior/actions?limit=20",
      emptyWhen: (data) => !Array.isArray(data) || data.length === 0,
      emptyHint: "暂无真实样本：发布或采集动作发生后才会写入动作日志（已脱敏）；空日志不代表没有风险。",
      render: (el, actions) => {
        el.innerHTML = actions
          .slice()
          .reverse()
          .map((item) =>
            card(
              `${item.action} · ${item.stage || ""}`,
              `${pill(item.ok ? "ok" : "error")}<span>${escapeHtml(item.created_at || "")}</span>`,
              `<p class="muted">${escapeHtml(item.target || "")}</p>`
            )
          )
          .join("");
      },
    });
  }

  async function loadRiskRights() {
    return loadSection({
      target: "#risk-rights",
      step: "版权风险事件",
      path: "/api/ops/weekly?days=30",
      emptyWhen: () => false,
      render: (el, monthly) => {
        const risk = monthly.rights_risk_events || {};
        const snapshots = risk.snapshots ?? 0;
        el.innerHTML = card(
          "版权风险事件（近 30 天）",
          `<span class="tag">${snapshots > 0 ? `${num(snapshots)} 条快照` : `${NO_SAMPLE}（窗口内无快照）`}</span>`,
          `<div class="meta"><span>未确认授权 ${countOrDash(risk.unknown_license)}</span><span>禁止商用 ${countOrDash(risk.blocked_commercial_use)}</span></div>
           <p class="muted">${escapeHtml(risk.note || "未确认授权的素材只能作为趋势参考，不进入商用模板库")}</p>`
        );
      },
    });
  }

  async function loadRisk() {
    await Promise.all([loadRiskMetrics(), loadRiskStability(), loadRiskActions(), loadRiskRights()]);
  }

  // --- 发布中心补充：检查清单 / 能力自检 / 档位 / 回收 ----------------------

  async function loadGate() {
    if (!currentJob) {
      renderState($("#gate-checks"), {
        state: "empty",
        path: "/api/publish/gate/{content_job_id}",
        step: "发布前检查",
        hint: "暂无真实样本：请先在内容工厂创建并选中一个内容任务，才能逐项检查发布闸门。没有任务时不会显示「可发布」。",
      });
      return;
    }
    return loadSection({
      target: "#gate-checks",
      step: `发布前检查（${currentJob.id}）`,
      path: `/api/publish/gate/${currentJob.id}`,
      emptyWhen: () => false,
      render: (el, gate) => {
        const checks = gate.checks || [];
        // 检查项数量由接口返回，标题跟着变，避免写死「11 项」后与后端漂移
        $("#gate-title").textContent = `发布前检查（${checks.length} 项）`;
        const counts = {
          pass: checks.filter((item) => item.status === "pass").length,
          warn: checks.filter((item) => item.status === "warn").length,
          block: checks.filter((item) => item.status === "block").length,
          insufficient: checks.filter((item) => item.status === "insufficient").length,
        };
        el.innerHTML =
          card(
            gate.can_publish ? "可以进入发布" : "暂不可发布",
            `${pill(gate.can_publish ? "pass" : "block")}<span>${escapeHtml(gate.gate_version || "")}</span><span>${escapeHtml(gate.publish_mode || "")}</span>`,
            `<div class="meta"><span>共 ${checks.length} 项检查</span><span>通过 ${counts.pass}</span><span>提醒 ${counts.warn}</span><span>阻断 ${counts.block}</span><span>${label("insufficient")} ${counts.insufficient}</span></div>
             <p class="muted">内容哈希 ${escapeHtml(String(gate.content_hash || "").slice(0, 12))}</p>`
          ) +
          checks
            .map((check) =>
              card(
                check.label,
                `${pill(check.status)}<span>${escapeHtml(check.code)}</span>`,
                `<p class="muted">${escapeHtml(check.detail || "")}</p>`
              )
            )
            .join("");
      },
    });
  }

  async function loadPreflight() {
    return loadSection({
      target: "#preflight-checks",
      step: "发布能力自检",
      path: "/api/publish/preflight",
      emptyWhen: () => false,
      render: (el, preflight) => {
        const blockers = preflight.blocking_reasons || [];
        el.innerHTML = card(
          preflight.can_publish_for_real ? "真实发布自检通过" : `未就绪（${blockers.length} 项阻断）`,
          `${pill(preflight.can_publish_for_real ? "pass" : "block")}<span>模式 ${escapeHtml(MODE_LABELS[preflight.mode] || preflight.mode || "—")}</span><span>状态 ${escapeHtml(READINESS_LABELS[preflight.status] || preflight.status || "—")}</span>`,
          `<ul class="muted">${blockers.length ? blockers.map((item) => `<li>${escapeHtml(item)}</li>`).join("") : "<li>没有阻断原因</li>"}</ul>
           <p class="muted">${escapeHtml(preflight.note || "")}</p>`
        );
      },
    });
  }

  // 接口已从裸数组迁到 {items, summary}；两种形状都接受，避免旧版本缓存导致空态误报。
  function recoveryItems(data) {
    if (Array.isArray(data)) return data;
    if (data && Array.isArray(data.items)) return data.items;
    return [];
  }

  async function loadRecovery() {
    return loadSection({
      target: "#recovery-list",
      step: "待回收结果",
      path: "/api/publish/recovery",
      emptyWhen: (data) => recoveryItems(data).length === 0,
      emptyHint: "暂无真实样本：发布成功后会自动生成 24h / 72h / 7d 回收任务；没有发布会话时这里是空态，不会补 0。",
      render: (el, payload) => {
        el.innerHTML = recoveryItems(payload)
          .map((item) => {
            const status = String(item.status || "");
            const overdue = recoveryOverdue(item);
            const days = overdue ? recoveryOverdueDays(item) : 0;
            // 状态字符串以 recovery-spec.md 为准（pending/overdue/done/skipped），未知值显示原文不猜。
            const statusLabel = RECOVERY_STATUS[status] || `未知状态（${status || "空"}）`;
            const statusHtml = `<span class="${overdue ? "tag overdue" : "tag"}">${escapeHtml(statusLabel)}</span>`;
            const attempts = Number(item.attempts || 0);
            // R5：recovery_executor 现在会真实写入 attempts/last_error，按实际执行情况如实描述，
            // 不再说"当前没有自动写入"（那句已过期）。时间用 updated_at 近似最近一次执行。
            const lastAt = item.last_attempt_at || item.updated_at || item.created_at || "";
            const execLabel = attempts > 0
              ? `已执行 ${attempts} 次（最近：${lastAt ? toLocalTime(lastAt) : "—"}${item.last_error ? `，错误：${item.last_error}` : ""}）`
              : overdue
                ? "逾期未执行"
                : "未执行";
            const canAttempt = status === "pending" || status === "overdue";
            // R10-13：只在"系统不会自动抓取"的语义下给手动入口；done/skipped 不给按钮。
            const attemptHtml = canAttempt
              ? `<div class="gate-actions"><button class="text-button" data-action="recovery-attempt" data-session-id="${escapeAttr(item.session_id)}" data-window-hours="${escapeAttr(item.window_hours)}">立即回填</button></div>`
              : "";
            return card(
              `会话 ${String(item.session_id || "").slice(0, 8)} · ${num(item.window_hours)}h`,
              `${statusHtml}<span>${escapeHtml(execLabel)}</span>${overdue ? `<span class="tag overdue">逾期 ${days} 天</span>` : ""}`,
              `<p class="muted">计划回收：${escapeHtml(toLocalTime(recoveryDueAt(item)))}${overdue ? ` <span class="recovery-overdue">（已逾期 ${days} 天，到点仍未回填）</span>` : ""}</p>${
                attempts > 0
                  ? `<p class="muted">最近一次执行：${escapeHtml(lastAt ? toLocalTime(lastAt) : "—")}${item.last_error ? ` · 错误：${escapeHtml(item.last_error)}` : " · 无错误记录"}</p>`
                  : overdue
                    ? `<p class="muted">执行记录：逾期 ${days} 天仍未执行，可人工回填。</p>`
                    : `<p class="muted">执行记录：尚未执行（到点后仅标记为逾期，需人工触发回填；系统不会自动抓取，也不会补 0）。</p>`
              }${attemptHtml}`
            );
          })
          .join("");
      },
    });
  }

  async function loadPublishSlot() {
    const hint = $("#frequency-hint");
    try {
      const status = await fetchJson("/api/publish/status");
      const slot = status.slot || {};
      hint.textContent = `当前 ${num(slot.posts_per_day)} 次/日，剩余额度 ${num(slot.remaining)}`;
      hint.dataset.state = "ok";
      $("#publish-frequency").value = String(slot.posts_per_day ?? 1);
    } catch (error) {
      if (isOpsViewCancel(error)) return;
      hint.textContent = `档位读取失败（${error.status || "网络"}）：${error.detail || error.message}`;
      hint.dataset.state = "error";
    }
  }

  async function loadPublishSessions() {
    const calendarEl = $("#publish-calendar");
    const unknownEl = $("#unknown-list");
    const selectEl = $("#outcome-session");
    const path = "/api/publish/sessions?limit=50";
    const retry = () => loadPublishSessions();
    renderState(calendarEl, { state: "loading", path, step: "发布日历" });
    renderState(unknownEl, { state: "loading", path, step: "结果未知" });
    try {
      const sessions = await fetchJson(path);
      if (!sessions.length) {
        renderState(calendarEl, {
          state: "empty",
          path,
          step: "发布日历",
          hint: "暂无真实样本：这里按真实发布会话的创建时间统计；没有发布过就不会出现 0 次或补零的日历。",
        });
        renderState(unknownEl, {
          state: "empty",
          path,
          step: "结果未知",
          hint: "暂无真实样本：只有发布结果未知的会话才会出现在这里；空列表不代表发布正常。",
        });
        opsUiState.retry[calendarEl.id] = retry;
        opsUiState.retry[unknownEl.id] = retry;
        selectEl.innerHTML = `<option value="">暂无发布会话</option>`;
        return sessions;
      }
      renderState(calendarEl, { state: "ok", path, step: "发布日历", retry });
      renderState(unknownEl, { state: "ok", path, step: "结果未知", retry });
      renderCalendar(sessions);
      renderUnknown(sessions);
      selectEl.innerHTML = sessions
        .slice(0, 30)
        .map(
          (item) =>
            `<option value="${escapeAttr(item.id)}">${escapeHtml(String(item.id).slice(0, 8))} · ${escapeHtml(label(item.status))}</option>`
        )
        .join("");
      return sessions;
    } catch (error) {
      if (isOpsViewCancel(error)) return;
      renderState(calendarEl, { state: "error", path, step: "发布日历", error, retry });
      renderState(unknownEl, { state: "error", path, step: "结果未知", error, retry });
      selectEl.innerHTML = `<option value="">会话加载失败</option>`;
      toast(`发布记录加载失败：${error.detail || error.message}`, true);
      return null;
    }
  }

  function renderCalendar(sessions) {
    // 按真实创建时间聚合，缺失日期显示为「无发布」而不是补 0 次成功
    const buckets = {};
    sessions.forEach((item) => {
      const day = String(item.created_at || "").slice(0, 10);
      if (!day) return;
      buckets[day] = buckets[day] || { total: 0, published: 0, unknown: 0 };
      buckets[day].total += 1;
      if (item.status === "published") buckets[day].published += 1;
      if (item.status === "result_unknown") buckets[day].unknown += 1;
    });
    const days = [];
    for (let offset = 13; offset >= 0; offset -= 1) {
      const date = new Date(Date.now() - offset * 86400000);
      days.push(date.toISOString().slice(0, 10));
    }
    $("#publish-calendar").innerHTML = days
      .map((day) => {
        const bucket = buckets[day];
        if (!bucket) {
          return `<article class="result-card muted"><div class="meta"><span>${day}</span><span>无发布</span></div></article>`;
        }
        return `<article class="result-card"><div class="meta"><span>${day}</span><span>共 ${bucket.total} 次</span></div><p class="muted">成功 ${bucket.published}｜结果未知 ${bucket.unknown}</p></article>`;
      })
      .join("");
  }

  function renderUnknown(sessions) {
    const pending = sessions.filter((item) => item.status === "result_unknown" && !item.resolution);
    if (!pending.length) {
      $("#unknown-list").innerHTML = `<article class="result-card" data-state="empty"><div class="meta"><span class="tag">空态</span><span>结果未知待核对</span></div><h3>${NO_SAMPLE}</h3><p class="muted">没有待核对会话：发布结果未知的会话才会出现在这里，系统不会自动重发。</p></article>`;
      return;
    }
    $("#unknown-list").innerHTML = pending
      .map((item) =>
        card(
          `会话 ${String(item.id).slice(0, 8)}`,
          `${pill("attention")}<span>${escapeHtml(item.created_at || "")}</span>`,
          `<p class="muted">${escapeHtml(item.message || "结果未知，可能已发出也可能未发出")}</p>
           <div class="gate-actions">
             <button class="text-button" data-action="session-resolve" data-id="${escapeAttr(item.id)}" data-resolution="published">已发布</button>
             <button class="text-button" data-action="session-resolve" data-id="${escapeAttr(item.id)}" data-resolution="not_published">未发布</button>
             <button class="text-button" data-action="session-resolve" data-id="${escapeAttr(item.id)}" data-resolution="cancelled">已作废</button>
           </div>`
        )
      )
      .join("");
  }

  async function loadPublishExtras() {
    await Promise.all([loadPublishSlot(), loadPreflight(), loadRecovery(), loadPublishSessions()]);
  }

  async function resolveSession(sessionId, resolution) {
    const who = needOperator();
    if (!who) return;
    await callAction({
      path: `/api/publish/sessions/${sessionId}/resolve`,
      body: { resolution, resolved_by: who, note: "页面人工核对" },
      success: "已记录人工核对结果",
      after: loadPublishSessions,
    });
  }

  async function saveFrequency() {
    const reason = $("#frequency-reason").value.trim();
    if (!reason) return toast("调整档位必须填写原因", true);
    await callAction({
      path: "/api/publish/experiments",
      body: {
        posts_per_day: Number($("#publish-frequency").value),
        reason,
        activated_by: $("#frequency-operator").value.trim() || operator() || "运营",
      },
      success: "档位已更新",
      after: loadPublishSlot,
    });
  }

  async function saveOutcome() {
    const sessionId = $("#outcome-session").value;
    if (!sessionId) return toast("请选择发布会话", true);
    const counts = {};
    const mapping = {
      "#outcome-likes": "likes",
      "#outcome-saves": "saves",
      "#outcome-comments": "comments",
      "#outcome-shares": "shares",
      "#outcome-impressions": "impressions",
    };
    Object.entries(mapping).forEach(([selector, key]) => {
      const raw = ($(selector).value || "").trim();
      if (raw !== "") counts[key] = Number(raw);
    });
    if (!Object.keys(counts).length) return toast("至少填写一个计数；没有曝光就留空而不是填 0", true);
    await callAction({
      path: `/api/publish/sessions/${sessionId}/outcome`,
      body: {
        window_hours: Number($("#outcome-window").value),
        counts,
        metrics_source: "manual",
        source_tier: "C",
      },
      success: "回收数据已保存",
      after: loadPublishSessions,
    });
  }

  // R10-13：运营台手动触发一次回填。系统不会自动抓取，这里只做"用户主动点"。
  // 后端 (app/routes/publish.py) 用 202/409/404/424/429/503 表达不同阻塞原因，逐条翻成可执行文案。
  function recoveryAttemptMessage(status, payload) {
    const errorType = payload && payload.error_type;
    if (errorType === "executor_disabled")
      return "回填执行器没开启（或正被别的任务占用），请先设置 JICHUANG_RECOVERY_EXECUTOR=dry_run 或 live 再触发。";
    if (errorType === "terminal_state")
      return "这条回收任务已经是终态，不需要再回填；如果数据不对，请核对后手动改状态。";
    if (errorType === "not_found") return "这条回收任务已经不在了，刷新列表看看。";
    if (errorType === "login_required")
      return "需要先登录小红书：在采集登录态里完成登录，再点一次「立即回填」。";
    if (errorType === "rate_limited") {
      const wait = Number(payload && payload.retry_after_seconds) || 60;
      return `请求太频繁，请 ${wait} 秒后再试。`;
    }
    if (errorType === "fetch_unavailable")
      return "抓取通道暂时不可用（平台限流或页面结构变化），稍后再试。";
    if (status === 404) return "这条回收任务不存在，刷新看看。";
    if (status === 409) return "回填执行器没开启或正被占用，稍后再试。";
    if (status === 424) return "需要先登录小红书，登录后再点一次。";
    if (status === 429) return "请求太频繁，请稍后再试。";
    if (status === 503) return "抓取通道暂时不可用，稍后重试。";
    return null;
  }

  async function attemptRecovery(target) {
    if (!target || target.dataset.busy === "1") return;
    const sessionId = target.dataset.sessionId || "";
    const hours = target.dataset.windowHours || "";
    if (!sessionId || !hours) return;
    const original = target.textContent;
    target.dataset.busy = "1";
    target.disabled = true;
    target.textContent = "回填中…";
    try {
      const result = await fetchJson(
        `/api/publish/recovery/${encodeURIComponent(sessionId)}/${encodeURIComponent(hours)}/attempt`,
        { method: "POST" }
      );
      const detail = result && (result.detail || result.message);
      toast(detail ? `已开始回填：${detail}` : "已开始回填，完成后点「刷新」看结果。");
      loadRecovery();
    } catch (error) {
      const status = Number(error.status || 0);
      const payload = (error && error.payload) || {};
      const friendly = recoveryAttemptMessage(status, payload);
      toast(
        friendly || `回填失败（${status || "网络"}）：${error.detail || error.message}`,
        true
      );
      if (payload.error_type === "terminal_state") loadRecovery();
    } finally {
      target.dataset.busy = "";
      target.disabled = false;
      target.textContent = original;
    }
  }

  // --- 事件绑定 -------------------------------------------------------------

  document.addEventListener("click", (event) => {
    const target = event.target.closest("[data-action]");
    if (!target) return;
    const { action, id } = target.dataset;
    if (action === "trend-decision") decideTrend(id, target.dataset.decision);
    else if (action === "trend-detail") loadTrendDetail(id);
    else if (action === "trend-template") confirmTemplate(id);
    else if (action === "template-reject") rejectTemplate(id);
    else if (action === "account-detail") openAccount(id);
    else if (action === "account-capture") captureAccount(id);
    else if (action === "account-recommend-add") addRecommendedAccount(target);
    else if (action === "account-toggle" || action === "account-delete")
      accountAction(action, id, target.dataset.status);
    else if (action === "session-resolve") resolveSession(id, target.dataset.resolution);
    else if (action === "proposal-confirm" || action === "proposal-reject") proposalAction(id, action);
    else if (action === "ops-retry") {
      const handler = opsUiState.retry[target.dataset.target];
      if (typeof handler === "function") handler();
      else toast("没有可用的重试动作，请点击该区域的「刷新」", true);
    }
    else if (action === "recovery-attempt") attemptRecovery(target);
  });

  const bind = (selector, handler) => $(selector)?.addEventListener("click", handler);
  bind("#trend-refresh", loadTrends);
  bind("#trend-run-task", runTrendTask);
  $("#trend-tier-filter")?.addEventListener("change", (event) => {
    opsUiState.trend.tier = event.target.value;
    loadTrendCandidates();
  });
  $("#trend-window-filter")?.addEventListener("change", (event) => {
    opsUiState.trend.window = event.target.value;
    loadTrendSummary();
    loadTrendCandidates();
    if (opsUiState.trend.detailId) loadTrendDetail(opsUiState.trend.detailId);
  });
  bind("#account-refresh", loadAccounts);
  bind("#account-create", createAccount);
  bind("#account-recommend", recommendAccounts);
  bind("#creator-insights-refresh", () => loadCreatorInsights(true));
  $("#creator-insights-account")?.addEventListener("change", () => loadCreatorInsights(false));
  bind("#account-collect-due", async () => {
    try {
      const result = await fetchJson("/api/accounts/collect-due", { method: "POST" });
      toast(`尝试 ${num(result.attempted)} 个账号，成功 ${num(result.succeeded)}，暂停 ${num((result.paused || []).length)}`);
      loadAccounts();
    } catch (error) {
      toast(`到期账号刷新失败（${error.status || "网络"}）：${error.detail || error.message}`, true);
    }
  });
  bind("#ops-refresh", loadOps);
  // 手动点「重新检查」永远重置自动重取预算，避免连续切页后按钮失效。
  bind("#ops-health-refresh", function () {
    capabilityHealthRetryBudget = 3;
    loadCapabilityHealth();
  });
  bind("#ops-run-schedule", async () => {
    try {
      const result = await fetchJson("/api/ops/schedule/run", { method: "POST" });
      toast(`执行 ${num((result.executed || []).length)} 个到期任务`);
      loadOps();
      loadCapabilityHealth();
    } catch (error) {
      toast(`补跑失败（${error.status || "网络"}）：${error.detail || error.message}`, true);
    }
  });
  bind("#risk-refresh", loadRisk);
  bind("#refresh-gate", loadGate);
  bind("#refresh-preflight", loadPreflight);
  bind("#refresh-recovery", async () => {
    await Promise.all([loadRecovery(), loadPublishSessions()]);
  });
  bind("#save-frequency", saveFrequency);
  bind("#save-outcome", saveOutcome);

  $("#trend-operator")?.addEventListener("change", (event) => {
    localStorage.setItem("jicreate-operator", event.target.value.trim());
  });

  $("#publish-mode")?.addEventListener("change", async (event) => {
    if (!currentJob) return toast("请先在内容工厂选中任务", true);
    try {
      await fetchJson(`/api/jobs/${currentJob.id}`, {
        method: "PATCH",
        body: JSON.stringify({ publish_mode: event.target.value }),
      });
      toast("发布形态已切换");
      loadGate();
    } catch (error) {
      toast(`切换发布形态失败（${error.status || "网络"}）：${error.detail || error.message}`, true);
    }
  });

  const previousShowView = showView;
  showView = function (name) {
    previousShowView(name);
    if (name === "trends") loadTrends();
    else if (name === "accounts") loadAccounts();
    else if (name === "ops") {
      loadCapabilityHealth();
      loadOps();
    } else if (name === "risk") loadRisk();
    else if (name === "publish") {
      loadGate();
      loadPublishExtras();
    }
  };

  document.addEventListener("jicreate:publish-job", () => {
    loadGate();
    loadPublishSlot();
    loadPreflight();
  });

  // 页头能力状态在任何视图都可见：启动时先读一次 /api/health。
  loadCapabilityHealth();
})();




