/* 内容日历：排期、提醒、指标、复盘与成本。
 *
 * 只做运营节奏与数据查看，不触发发布。接口失败时保留空态并提示原因，
 * 没有样本时显示“暂无真实样本”，不把缺数据渲染成 0。
 */
(function () {
  "use strict";

  const q = (selector) => document.querySelector(selector);
  const STATUS_LABELS = {
    idea: "想法",
    draft: "初稿",
    review: "待审",
    ready: "待发布",
    published: "已发布",
  };
  const state = {
    mode: "week",
    anchor: new Date(),
    jobs: [],
    dueNotified: false,
    metricsJobId: null,
  };

  function text(value) {
    return value == null ? "" : String(value);
  }

  function fmtTime(value) {
    if (!value) return "—";
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return text(value);
    return date.toLocaleString("zh-CN", {
      month: "2-digit",
      day: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
    });
  }

  function empty(el, message) {
    if (el) el.innerHTML = `<div class="calendar-empty">${escapeHtml(message)}</div>`;
  }

  // 失败态复用 ui.js 的四态卡：给失败接口 + 原因 + 重试按钮，别只留一行裸文案。
  function fail(el, path, step, err, retry) {
    if (!el) return;
    if (typeof UI !== "undefined" && UI.state) {
      UI.state(el, { state: "error", path: path, step: step, error: err, retry: retry });
    } else {
      empty(el, `${step}加载失败：${err.message}`);
    }
  }

  // 切页取消：GET 走 app.js 的 viewApi（带当前视图 signal）；被取消时静默返回，
  // 不能把旧视图刷成"加载失败"。
  function isViewCancel(err) {
    return Boolean(
      err && (err.cancelled || (err.name === "AbortError" && String(err.message || "").indexOf("取消") !== -1))
    );
  }
  function viewGet(path) {
    return typeof viewApi === "function" ? viewApi(path) : api(path);
  }

  function jobTitle(job) {
    return text(job && (job.selected_title || job.title || job.topic_title)).trim() || `内容 #${job && job.id}`;
  }

  // 转义统一走 app.js 暴露的全局 escapeHtml（本文件在其后加载），避免两份实现漂移。

  async function loadJobs() {
    const select = q("#calendar-job");
    const metricSelect = q("#metrics-job");
    try {
      state.jobs = await viewGet("/api/jobs");
      const options = state.jobs
        .map((job) => `<option value="${job.id}">${escapeHtml(jobTitle(job))}</option>`)
        .join("");
      if (select) select.innerHTML = options || '<option value="">暂无内容任务</option>';
      if (metricSelect) {
        const keep = state.metricsJobId || (state.jobs[0] && state.jobs[0].id) || "";
        metricSelect.innerHTML = options || '<option value="">暂无内容任务</option>';
        if (keep) metricSelect.value = String(keep);
        state.metricsJobId = metricSelect.value ? Number(metricSelect.value) : null;
      }
    } catch (err) {
      if (isViewCancel(err)) return;
      if (select) select.innerHTML = '<option value="">任务加载失败</option>';
      toast(`内容任务加载失败：${err.message}`, true);
    }
  }

  async function loadCalendar() {
    const list = q("#calendar-list");
    const range = q("#calendar-range");
    if (!list) return;
    list.innerHTML = '<div class="calendar-empty">正在读取计划…</div>';
    try {
      const path = state.mode === "month"
        ? `/api/calendar/month?anchor=${encodeURIComponent(state.anchor.toISOString())}`
        : `/api/calendar/week?anchor=${encodeURIComponent(state.anchor.toISOString())}`;
      const items = await viewGet(path);
      if (!items.length) {
        empty(list, state.mode === "month" ? "本月还没有计划位。从右侧选择内容任务加入。" : "本周还没有计划位。从右侧选择内容任务加入。");
      } else {
        list.innerHTML = items.map((item) => `
          <article class="calendar-item" data-id="${escapeHtml(item.id)}">
            <div class="calendar-item-main">
              <span class="status-chip">${escapeHtml(STATUS_LABELS[item.status] || item.status)}</span>
              <b>${escapeHtml(item.job_title || `内容 #${item.job_id}`)}</b>
              <small>${fmtTime(item.planned_at)} · ${escapeHtml(item.channel || "小红书")}</small>
              ${item.note ? `<p>${escapeHtml(item.note)}</p>` : ""}
            </div>
            <div class="calendar-item-actions">
              <select data-calendar-status="${escapeHtml(item.id)}" aria-label="修改计划状态">
                ${Object.entries(STATUS_LABELS).map(([key, label]) =>
                  `<option value="${key}"${key === item.status ? " selected" : ""}>${label}</option>`
                ).join("")}
              </select>
              ${item.reminded_at ? '<span class="muted">已提醒</span>' : `<button class="text-button" data-calendar-action="remind" data-id="${escapeHtml(item.id)}">标记已提醒</button>`}
              <button class="text-button danger" data-calendar-action="delete" data-id="${escapeHtml(item.id)}">移除</button>
            </div>
          </article>
        `).join("");
      }
      if (range) range.textContent = `${fmtTime((items[0] || {}).planned_at)} — ${fmtTime((items[items.length - 1] || {}).planned_at)}`;
    } catch (err) {
      if (isViewCancel(err)) return;
      fail(list, state.mode === "month" ? "/api/calendar/month" : "/api/calendar/week", "内容日历", err, () => loadCalendar());
      toast(`日历加载失败：${err.message}`, true);
    }
  }

  async function loadDue() {
    const box = q("#calendar-reminders");
    if (!box) return;
    try {
      const items = await viewGet("/api/calendar/due");
      if (!items.length) {
        box.innerHTML = "";
        return;
      }
      box.innerHTML = `<div class="calendar-due">
        <b>${items.length} 个计划已到点</b>
        ${items.map((item) => `<span>${escapeHtml(item.job_title || `内容 #${item.job_id}`)} · ${fmtTime(item.planned_at)}</span>`).join("")}
        <small>去小红书发布后，在计划上标记“已提醒”。</small>
      </div>`;
      if (!state.dueNotified) {
        state.dueNotified = true;
        toast(`有 ${items.length} 个内容计划到点了，去发布中心准备发布。`);
        if (window.Notification && Notification.permission === "granted") {
          new Notification("即创 · 内容日历", { body: `${items.length} 个内容计划到点，去发布中心查看。` });
        }
      }
    } catch (err) {
      if (isViewCancel(err)) return;
      empty(box, `提醒加载失败：${err.message}`);
    }
  }

  async function loadMetrics() {
    const select = q("#metrics-job");
    const list = q("#metrics-list");
    if (!select || !list) return;
    const jobId = Number(select.value || 0);
    state.metricsJobId = jobId || null;
    if (!jobId) {
      empty(list, "暂无内容任务");
      return;
    }
    list.innerHTML = '<div class="calendar-empty">正在读取指标…</div>';
    try {
      const rows = await viewGet(`/api/jobs/${jobId}/metrics`);
      if (!rows.length) {
        empty(list, "还没有指标快照。发布后可用创作者数据采集，或在下方手动补录。");
      } else {
        list.innerHTML = `<table class="calendar-table"><thead><tr><th>窗口</th><th>观看</th><th>赞</th><th>藏</th><th>评</th><th>转</th><th>来源</th></tr></thead><tbody>${rows.map((row) => `
          <tr><td>${row.window_hours}h</td><td>${row.views ?? "—"}</td><td>${row.likes ?? "—"}</td><td>${row.collects ?? "—"}</td><td>${row.comments ?? "—"}</td><td>${row.shares ?? "—"}</td><td>${escapeHtml(row.source || "—")}</td></tr>
        `).join("")}</tbody></table>`;
      }
    } catch (err) {
      if (isViewCancel(err)) return;
      empty(list, `指标加载失败：${err.message}`);
    }
    loadPreflight();
  }

  async function loadPreflight() {
    const box = q("#preflight-list");
    if (!box) return;
    const jobId = state.metricsJobId || Number(q("#metrics-job")?.value || 0);
    if (!jobId) {
      empty(box, "先选择一篇内容。");
      return;
    }
    box.innerHTML = '<div class="calendar-empty">正在检查…</div>';
    try {
      const data = await viewGet(`/api/jobs/${jobId}/preflight`);
      const checks = data.checks || [];
      box.innerHTML = `<div class="preflight-head"><span class="status-chip ${data.ready ? "is-ready" : "is-blocked"}">${data.ready ? "可以发布" : "还有拦截项"}</span><small>已选 ${data.selected_count} 张</small></div>
        ${checks.map((check) => `<div class="check-row ${check.status === "block" ? "is-block" : check.status === "warn" ? "is-warn" : ""}"><b>${escapeHtml(check.label)}</b><span>${escapeHtml(check.detail)}</span></div>`).join("")}`;
    } catch (err) {
      if (isViewCancel(err)) return;
      empty(box, `检查单加载失败：${err.message}`);
    }
  }

  async function loadReview() {
    const box = q("#review-list");
    if (!box) return;
    const windowHours = q("#review-window")?.value || "168";
    box.innerHTML = '<div class="calendar-empty">正在复盘…</div>';
    try {
      const data = await viewGet(`/api/review?window_hours=${windowHours}`);
      if (!data.samples) {
        empty(box, "暂无真实样本。发布后采集 24h/72h/7d 指标，样本不足时只显示观察中。");
        return;
      }
      const groups = data.groups || {};
      const dimensions = [["cover", "按封面"], ["title", "按标题"], ["hook", "按钩子"]];
      const sections = dimensions.map(([key, label]) => {
        const rows = groups[key] || [];
        if (!rows.length) {
          return `<div class="review-block"><h4>${label}</h4><div class="calendar-empty">暂无可用分组。</div></div>`;
        }
        return `<div class="review-block"><h4>${label}</h4>${rows.map((group) => `<div class="review-row"><b>${escapeHtml(group.key)}</b><span>${group.samples} 篇 · 均观看 ${group.avg_views} · 互动率 ${(group.engagement_rate * 100).toFixed(1)}%</span><small>${escapeHtml(group.status)} · 置信度 ${group.confidence}</small></div>`).join("")}</div>`;
      }).join("");
      box.innerHTML = `<p class="form-hint">${escapeHtml(data.disclaimer || "")}</p>
        <div class="review-summary">样本 ${data.samples} 篇 · ${data.samples < data.min_samples ? "观察中" : "可做方向参考"}</div>
        ${sections}
        ${(data.observations || []).map((item) => `<p class="form-hint">${escapeHtml(item)}</p>`).join("")}`;
    } catch (err) {
      if (isViewCancel(err)) return;
      fail(box, "/api/review", "复盘", err, () => loadReview());
    }
  }

  async function loadUsage() {
    const summary = q("#usage-summary");
    const detail = q("#usage-detail");
    if (!summary) return;
    summary.innerHTML = "";
    detail.innerHTML = '<div class="calendar-empty">正在汇总…</div>';
    try {
      const days = q("#usage-days")?.value || "30";
      const data = await viewGet(`/api/usage/summary?days=${days}`);
      const totals = data.totals || {};
      summary.innerHTML = [
        ["事件", totals.events ?? 0],
        ["图片", totals.images ?? 0],
        ["输入 token", totals.tokens_in ?? 0],
        ["输出 token", totals.tokens_out ?? 0],
        ["平均耗时", `${totals.avg_latency_ms ?? 0} ms`],
        ["未定价事件", totals.unpriced_events ?? 0],
      ].map(([label, value]) => `<div class="metric-card"><span>${label}</span><b>${value}</b></div>`).join("");
      const rows = data.by_provider || [];
      detail.innerHTML = rows.length
        ? `<table class="calendar-table"><thead><tr><th>Provider</th><th>模型</th><th>操作</th><th>次数</th><th>图片</th><th>耗时</th></tr></thead><tbody>${rows.map((row) => `<tr><td>${escapeHtml(row.provider)}</td><td>${escapeHtml(row.model)}</td><td>${escapeHtml(row.operation)}</td><td>${row.events}</td><td>${row.images}</td><td>${row.latency_ms} ms</td></tr>`).join("")}</tbody></table>`
        : '<div class="calendar-empty">暂无用量事件。M4 接入生成链路后这里会有真实记录。</div>';
    } catch (err) {
      if (isViewCancel(err)) return;
      detail.innerHTML = "";
      fail(detail, "/api/usage/summary", "成本", err, () => loadUsage());
    }
  }

  async function createPlan() {
    const jobId = Number(q("#calendar-job")?.value || 0);
    const planned = q("#calendar-planned-at")?.value;
    if (!jobId) return toast("先选择要排期的内容任务", true);
    if (!planned) return toast("请选择计划时间", true);
    try {
      await api("/api/calendar", {
        method: "POST",
        body: JSON.stringify({
          job_id: jobId,
          planned_at: new Date(planned).toISOString(),
          note: q("#calendar-note")?.value || "",
        }),
      });
      q("#calendar-note").value = "";
      toast("已加入内容日历");
      await Promise.all([loadCalendar(), loadDue()]);
    } catch (err) {
      toast(`排期失败：${err.message}`, true);
    }
  }

  async function changeStatus(calendarId, status) {
    try {
      await api(`/api/calendar/${calendarId}`, {
        method: "PATCH",
        body: JSON.stringify({ status }),
      });
      await loadCalendar();
    } catch (err) {
      toast(`状态更新失败：${err.message}`, true);
      await loadCalendar();
    }
  }

  async function remind(calendarId) {
    try {
      await api(`/api/calendar/${calendarId}/remind`, { method: "POST" });
      await Promise.all([loadCalendar(), loadDue()]);
    } catch (err) {
      toast(`提醒更新失败：${err.message}`, true);
    }
  }

  async function removePlan(calendarId) {
    if (!window.confirm("移除这个计划位？不会删除内容任务。")) return;
    try {
      await api(`/api/calendar/${calendarId}`, { method: "DELETE" });
      await Promise.all([loadCalendar(), loadDue()]);
    } catch (err) {
      toast(`移除失败：${err.message}`, true);
    }
  }

  async function saveMetrics() {
    const jobId = Number(q("#metrics-job")?.value || 0);
    if (!jobId) return toast("先选择内容任务", true);
    const values = {};
    [["views", "#metrics-views"], ["likes", "#metrics-likes"], ["collects", "#metrics-collects"], ["comments", "#metrics-comments"], ["shares", "#metrics-shares"]]
      .forEach(([key, selector]) => {
        const raw = q(selector)?.value;
        if (raw !== "" && raw != null) values[key] = Number(raw);
      });
    if (!Object.keys(values).length) return toast("至少填写一项指标", true);
    try {
      await api(`/api/jobs/${jobId}/metrics/manual`, {
        method: "POST",
        body: JSON.stringify({ window_hours: Number(q("#metrics-window")?.value || 24), values }),
      });
      toast("人工快照已保存");
      await Promise.all([loadMetrics(), loadReview(), loadUsage()]);
    } catch (err) {
      toast(`保存失败：${err.message}`, true);
    }
  }

  function bind() {
    q("#calendar-view-week")?.addEventListener("click", () => {
      state.mode = "week"; state.anchor = new Date(); loadCalendar();
    });
    q("#calendar-view-month")?.addEventListener("click", () => {
      state.mode = "month"; state.anchor = new Date(); loadCalendar();
    });
    q("#calendar-refresh")?.addEventListener("click", () => {
      loadJobs(); loadCalendar(); loadDue(); loadReview(); loadUsage();
    });
    q("#calendar-create")?.addEventListener("click", createPlan);
    q("#metrics-refresh")?.addEventListener("click", loadMetrics);
    q("#metrics-job")?.addEventListener("change", loadMetrics);
    q("#metrics-save")?.addEventListener("click", saveMetrics);
    q("#preflight-refresh")?.addEventListener("click", loadPreflight);
    q("#review-window")?.addEventListener("change", loadReview);
    q("#usage-days")?.addEventListener("change", loadUsage);
    q("#calendar-enable-notify")?.addEventListener("click", async () => {
      if (!window.Notification) return toast("当前浏览器不支持通知", true);
      const permission = await Notification.requestPermission();
      toast(permission === "granted" ? "浏览器提醒已开启" : "未获得通知权限，仍会显示页面提示", permission !== "granted");
    });
    document.addEventListener("click", (event) => {
      const action = event.target.closest("[data-calendar-action]");
      if (!action) return;
      const id = action.dataset.id;
      if (action.dataset.calendarAction === "remind") remind(id);
      if (action.dataset.calendarAction === "delete") removePlan(id);
    });
    document.addEventListener("change", (event) => {
      const select = event.target.closest("[data-calendar-status]");
      if (select) changeStatus(select.dataset.calendarStatus, select.value);
    });
  }

  async function loadCalendarView() {
    if (!q("#view-calendar")) return;
    const input = q("#calendar-planned-at");
    if (input && !input.value) {
      const next = new Date(Date.now() + 60 * 60 * 1000);
      next.setMinutes(0, 0, 0);
      const pad = (value) => String(value).padStart(2, "0");
      input.value = `${next.getFullYear()}-${pad(next.getMonth() + 1)}-${pad(next.getDate())}T${pad(next.getHours())}:00`;
    }
    try {
      await loadJobs();
      await Promise.all([loadCalendar(), loadDue(), loadReview(), loadUsage()]);
      await loadMetrics();
    } catch (error) {
      // 各面板自己有错误态；这里兜住编排层异常，避免视图停在一半（日历有内容、复盘空白）。
      const list = q("#calendar-list");
      if (list && !list.dataset.state) fail(list, "/api/calendar/week", "内容日历", error, loadCalendarView);
      toast(`内容日历加载失败：${error?.message || error}`, true);
    }
  }

  window.loadCalendarView = loadCalendarView;
  document.addEventListener("DOMContentLoaded", bind);
})();
