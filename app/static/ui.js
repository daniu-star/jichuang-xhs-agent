/* 即创 · 通用 UI 组件（无依赖、渐进增强）
   提供：格式化、图标、SVG 图表、命令面板、抽屉、确认框、标签页。
   约定：所有浮层可 Esc 关闭并把焦点还给触发元素；不读写业务数据。 */
(function () {
  "use strict";

  var UI = {};

  function el(tag, className, text) {
    var node = document.createElement(tag);
    if (className) node.className = className;
    if (text != null) node.textContent = text;
    return node;
  }

  function isNum(value) {
    return typeof value === "number" && isFinite(value);
  }

  UI.fmt = {
    num: function (value) {
      if (value === null || value === undefined || value === "") return "—";
      var n = Number(value);
      if (!isFinite(n)) return String(value);
      return n.toLocaleString("zh-CN");
    },
    dateCN: function (value) {
      var d = value instanceof Date ? value : new Date(value);
      if (isNaN(d.getTime())) return "—";
      var week = ["周日", "周一", "周二", "周三", "周四", "周五", "周六"][d.getDay()];
      return d.getMonth() + 1 + " 月 " + d.getDate() + " 日 · " + week;
    },
    timeHM: function (value) {
      var d = value instanceof Date ? value : new Date(value);
      if (isNaN(d.getTime())) return "—";
      return String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0");
    },
    rel: function (value) {
      var d = value instanceof Date ? value : new Date(value);
      if (isNaN(d.getTime())) return "—";
      var diff = Date.now() - d.getTime();
      var min = Math.floor(diff / 60000);
      if (min < 1) return "刚刚";
      if (min < 60) return min + " 分钟前";
      var hour = Math.floor(min / 60);
      if (hour < 24) return hour + " 小时前";
      if (hour < 48) return "昨天";
      return (d.getMonth() + 1) + "-" + String(d.getDate()).padStart(2, "0");
    }
  };

  var ICONS = {
    home: 1, radar: 1, flame: 1, users: 1, book: 1, layers: 1, pen: 1, send: 1,
    chart: 1, shield: 1, sliders: 1, search: 1, command: 1, refresh: 1, plus: 1,
    check: 1, alert: 1, clock: 1, "chevron-right": 1, "chevron-down": 1,
    copy: 1, upload: 1, external: 1, close: 1, lock: 1, spark: 1
  };

  UI.icon = function (name, size) {
    if (!ICONS[name]) return "";
    var px = size || 18;
    return '<svg class="ui-icon" width="' + px + '" height="' + px + '" aria-hidden="true"><use href="#i-' + name + '"></use></svg>';
  };

  UI.once = function (fn) {
    var done = false;
    return function () {
      if (done) return undefined;
      done = true;
      return fn.apply(this, arguments);
    };
  };

  UI.debounce = function (fn, ms) {
    var timer = null;
    return function () {
      var args = arguments;
      var self = this;
      clearTimeout(timer);
      timer = setTimeout(function () { fn.apply(self, args); }, ms || 200);
    };
  };

  function numList(values) {
    return (values || []).map(Number).filter(function (v) { return isFinite(v); });
  }

  UI.chart = {
    sparkline: function (values, options) {
      var opts = options || {};
      var data = numList(values);
      var width = opts.width || 120;
      var height = opts.height || 32;
      if (data.length < 2) {
        return '<svg class="ui-chart" viewBox="0 0 ' + width + " " + height + '" width="' + width + '" height="' + height + '" role="img" aria-label="暂无足够数据绘制趋势"><line x1="0" y1="' + (height - 1) + '" x2="' + width + '" y2="' + (height - 1) + '" stroke="rgba(233,225,207,.18)" stroke-width="1"/></svg>';
      }
      var min = Math.min.apply(null, data);
      var max = Math.max.apply(null, data);
      var span = max - min || 1;
      var step = width / (data.length - 1);
      var points = data.map(function (v, i) {
        var x = (i * step).toFixed(1);
        var y = (height - 2 - ((v - min) / span) * (height - 4)).toFixed(1);
        return x + "," + y;
      }).join(" ");
      var color = opts.color || "var(--sage)";
      return '<svg class="ui-chart" viewBox="0 0 ' + width + " " + height + '" width="' + width + '" height="' + height + '" role="img" aria-label="趋势：' + data.join("、") + '"><polyline points="' + points + '" fill="none" stroke="' + color + '" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>';
    },

    bars: function (items, options) {
      var opts = options || {};
      var rows = (items || []).filter(function (item) { return item && isNum(Number(item.value)); });
      if (!rows.length) return '<div class="ui-empty"><strong>暂无真实样本</strong><span>有数据后这里会显示按分母计算的比率。</span></div>';
      var max = opts.max || Math.max.apply(null, rows.map(function (item) { return Number(item.value); })) || 1;
      var unit = opts.unit || "";
      return '<div class="ui-bars">' + rows.map(function (item) {
        var value = Number(item.value);
        var width = Math.max(2, Math.min(100, (value / max) * 100));
        return '<div class="ui-bar-row"><span title="' + (item.note || "") + '">' + item.label + '</span><div class="ui-bar-track"><div class="ui-bar-fill" style="width:' + width.toFixed(1) + '%"></div></div><b>' + UI.fmt.num(value) + unit + '</b></div>';
      }).join("") + "</div>";
    },

    donut: function (items, options) {
      var opts = options || {};
      var rows = (items || []).filter(function (item) { return item && Number(item.value) > 0; });
      var size = opts.size || 96;
      var total = rows.reduce(function (sum, item) { return sum + Number(item.value); }, 0);
      if (!total) return '<div class="ui-empty"><strong>暂无真实样本</strong><span>窗口内没有候选，不显示 0 值占比。</span></div>';
      var radius = size / 2 - 6;
      var circumference = 2 * Math.PI * radius;
      var offset = 0;
      var colors = ["var(--stamp)", "var(--sage)", "var(--amber)", "var(--paper-faint)"];
      var arcs = rows.map(function (item, i) {
        var ratio = Number(item.value) / total;
        var dash = ratio * circumference;
        var seg = '<circle cx="' + (size / 2) + '" cy="' + (size / 2) + '" r="' + radius + '" fill="none" stroke="' + (item.color || colors[i % colors.length]) + '" stroke-width="10" stroke-dasharray="' + dash.toFixed(1) + " " + (circumference - dash).toFixed(1) + '" stroke-dashoffset="' + (-offset).toFixed(1) + '"/>';
        offset += dash;
        return seg;
      }).join("");
      var legend = rows.map(function (item, i) {
        return '<span><i style="background:' + (item.color || colors[i % colors.length]) + '"></i>' + item.label + " " + UI.fmt.num(item.value) + "</span>";
      }).join("");
      return '<div class="ui-chart" role="img" aria-label="占比：' + rows.map(function (item) { return item.label + " " + item.value; }).join("，") + '"><svg viewBox="0 0 ' + size + " " + size + '" width="' + size + '" height="' + size + '">' + arcs + "</svg><div class=\"ui-chart-legend\">" + legend + "</div></div>";
    }
  };

  /* ---- 焦点与滚动 ---- */
  var scrollLock = 0;
  function lockScroll() {
    if (scrollLock === 0) {
      document.body.dataset.scrollY = String(window.scrollY);
      document.body.style.overflow = "hidden";
    }
    scrollLock += 1;
  }
  function unlockScroll() {
    scrollLock = Math.max(0, scrollLock - 1);
    if (scrollLock === 0) {
      document.body.style.overflow = "";
      var y = Number(document.body.dataset.scrollY || 0);
      delete document.body.dataset.scrollY;
      if (y) window.scrollTo(0, y);
    }
  }

  var FOCUSABLE = 'a[href],button:not([disabled]),input:not([disabled]),select:not([disabled]),textarea:not([disabled]),[tabindex]:not([tabindex="-1"])';
  function trapFocus(container) {
    function onKey(event) {
      if (event.key !== "Tab") return;
      var nodes = Array.prototype.slice.call(container.querySelectorAll(FOCUSABLE)).filter(function (node) {
        return node.offsetParent !== null;
      });
      if (!nodes.length) return;
      var first = nodes[0];
      var last = nodes[nodes.length - 1];
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    }
    container.addEventListener("keydown", onKey);
    return function () { container.removeEventListener("keydown", onKey); };
  }

  /* ---- 命令面板 ---- */
  var palette = { commands: [], node: null, lastFocus: null, selected: 0, filtered: [] };

  function paletteMatches(query) {
    var q = String(query || "").trim().toLowerCase();
    if (!q) return palette.commands.slice();
    return palette.commands.filter(function (cmd) {
      return (cmd.title + " " + (cmd.group || "") + " " + (cmd.hint || "")).toLowerCase().indexOf(q) !== -1;
    });
  }

  function paletteRender() {
    if (!palette.node) return;
    var list = palette.node.querySelector(".ui-palette-list");
    var groups = {};
    palette.filtered.forEach(function (cmd) {
      var key = cmd.group || "命令";
      (groups[key] = groups[key] || []).push(cmd);
    });
    var html = "";
    Object.keys(groups).forEach(function (group) {
      html += '<div class="ui-palette-group">' + group + "</div>";
      groups[group].forEach(function (cmd) {
        var index = palette.filtered.indexOf(cmd);
        html += '<div class="ui-palette-item" role="option" data-index="' + index + '" aria-selected="' + (index === palette.selected) + '">' + (cmd.icon ? UI.icon(cmd.icon, 16) : "") + "<span>" + cmd.title + "</span><small>" + (cmd.hint || "") + "</small></div>";
      });
    });
    if (!palette.filtered.length) html = '<div class="ui-palette-empty">没有匹配的命令。试试「发布」「选题」或视图名。</div>';
    list.innerHTML = html;
    var current = list.querySelector('[aria-selected="true"]');
    if (current && current.scrollIntoView) current.scrollIntoView({ block: "nearest" });
  }

  function paletteMove(delta) {
    if (!palette.filtered.length) return;
    palette.selected = (palette.selected + delta + palette.filtered.length) % palette.filtered.length;
    paletteRender();
  }

  function paletteRun(index) {
    var cmd = palette.filtered[index];
    if (!cmd) return;
    UI.palette.close();
    if (typeof cmd.run === "function") cmd.run(cmd);
  }

  function paletteOpen() {
    if (palette.node) {
      palette.lastFocus = document.activeElement;
      palette.node.hidden = false;
      var existingInput = palette.node.querySelector("input");
      existingInput.value = "";
      palette.filtered = palette.commands.slice();
      palette.selected = 0;
      paletteRender();
      lockScroll();
      palette.trap = trapFocus(palette.node.querySelector(".ui-palette"));
      existingInput.focus();
      return;
    }
    palette.lastFocus = document.activeElement;
    var backdrop = el("div", "ui-palette-backdrop");
    backdrop.setAttribute("role", "dialog");
    backdrop.setAttribute("aria-modal", "true");
    backdrop.setAttribute("aria-label", "命令面板");
    var panel = el("div", "ui-palette");
    var input = el("input");
    input.type = "search";
    input.placeholder = "搜索视图、动作或任务…";
    input.setAttribute("aria-label", "搜索命令");
    var list = el("div", "ui-palette-list");
    list.setAttribute("role", "listbox");
    panel.appendChild(input);
    panel.appendChild(list);
    backdrop.appendChild(panel);
    backdrop.addEventListener("mousedown", function (event) {
      if (event.target === backdrop) UI.palette.close();
    });
    input.addEventListener("input", function () {
      palette.filtered = paletteMatches(input.value);
      palette.selected = 0;
      paletteRender();
    });
    list.addEventListener("click", function (event) {
      var item = event.target.closest("[data-index]");
      if (item) paletteRun(Number(item.dataset.index));
    });
    panel.addEventListener("keydown", function (event) {
      if (event.key === "ArrowDown") { event.preventDefault(); paletteMove(1); }
      else if (event.key === "ArrowUp") { event.preventDefault(); paletteMove(-1); }
      else if (event.key === "Enter") { event.preventDefault(); paletteRun(palette.selected); }
      else if (event.key === "Escape") { event.preventDefault(); UI.palette.close(); }
      else if (event.key === "Tab") { event.preventDefault(); }
    });
    palette.node = backdrop;
    palette.input = input;
    palette.trap = trapFocus(panel);
    lockScroll();
    document.body.appendChild(backdrop);
    palette.filtered = palette.commands.slice();
    paletteRender();
    input.focus();
  }

  UI.palette = {
    register: function (commands) {
      (commands || []).forEach(function (cmd) {
        if (!cmd || !cmd.id) return;
        var existing = palette.commands.findIndex(function (item) { return item.id === cmd.id; });
        if (existing >= 0) palette.commands[existing] = cmd;
        else palette.commands.push(cmd);
      });
    },
    open: paletteOpen,
    close: function () {
      if (!palette.node) return;
      palette.node.hidden = true;
      if (palette.trap) palette.trap();
      unlockScroll();
      if (palette.lastFocus && palette.lastFocus.focus) palette.lastFocus.focus();
    },
    toggle: function () {
      if (palette.node && !palette.node.hidden) UI.palette.close();
      else UI.palette.open();
    },
    isOpen: function () { return !!(palette.node && !palette.node.hidden); }
  };

  /* ---- 抽屉 ---- */
  var drawer = { node: null, lastFocus: null, onClose: null };

  UI.drawer = {
    open: function (options) {
      var opts = options || {};
      UI.drawer.close();
      drawer.lastFocus = document.activeElement;
      drawer.onClose = opts.onClose || null;
      var backdrop = el("div", "ui-drawer-backdrop");
      var panel = el("aside", "ui-drawer");
      panel.setAttribute("role", "dialog");
      panel.setAttribute("aria-modal", "true");
      panel.setAttribute("aria-label", opts.title || "详情");
      if (opts.width) panel.style.width = opts.width + "px";
      var head = el("header");
      var titleBox = el("div");
      titleBox.appendChild(el("h2", null, opts.title || "详情"));
      if (opts.subtitle) titleBox.appendChild(el("p", null, opts.subtitle));
      var close = el("button", "ghost-button ui-drawer-close", "关闭");
      close.type = "button";
      close.setAttribute("aria-label", "关闭抽屉");
      close.addEventListener("click", function () { UI.drawer.close(); });
      head.appendChild(titleBox);
      head.appendChild(close);
      var body = el("div", "ui-drawer-body");
      if (typeof opts.content === "string") body.innerHTML = opts.content;
      else if (opts.content) body.appendChild(opts.content);
      panel.appendChild(head);
      panel.appendChild(body);
      if (opts.footer) {
        var foot = el("footer");
        if (typeof opts.footer === "string") foot.innerHTML = opts.footer;
        else foot.appendChild(opts.footer);
        panel.appendChild(foot);
      }
      backdrop.appendChild(panel);
      backdrop.addEventListener("mousedown", function (event) {
        if (event.target === backdrop) UI.drawer.close();
      });
      backdrop.addEventListener("keydown", function (event) {
        if (event.key === "Escape") { event.preventDefault(); UI.drawer.close(); }
      });
      drawer.node = backdrop;
      drawer.panel = panel;
      drawer.trap = trapFocus(panel);
      lockScroll();
      document.body.appendChild(backdrop);
      close.focus();
      return panel;
    },
    close: function () {
      if (!drawer.node) return;
      var node = drawer.node;
      drawer.node = null;
      if (drawer.trap) drawer.trap();
      unlockScroll();
      if (node.parentNode) node.parentNode.removeChild(node);
      if (drawer.lastFocus && drawer.lastFocus.focus) drawer.lastFocus.focus();
      if (drawer.onClose) {
        var fn = drawer.onClose;
        drawer.onClose = null;
        fn();
      }
    }
  };

  /* ---- 确认框 ---- */
  UI.confirm = function (options) {
    var opts = options || {};
    return new Promise(function (resolve) {
      var lastFocus = document.activeElement;
      var backdrop = el("div", "ui-confirm-backdrop");
      var box = el("div", "ui-confirm");
      box.setAttribute("role", "alertdialog");
      box.setAttribute("aria-modal", "true");
      box.setAttribute("aria-label", opts.title || "确认操作");
      box.appendChild(el("h2", null, opts.title || "确认操作"));
      box.appendChild(el("p", null, opts.message || "这个操作需要你确认。"));
      var foot = el("footer");
      var cancel = el("button", "secondary-button", opts.cancelText || "取消");
      var ok = el("button", opts.danger ? "danger-button" : "primary-button", opts.confirmText || "确认");
      cancel.type = "button";
      ok.type = "button";
      function finish(value) {
        if (backdrop.parentNode) document.body.removeChild(backdrop);
        unlockScroll();
        if (lastFocus && lastFocus.focus) lastFocus.focus();
        resolve(value);
      }
      cancel.addEventListener("click", function () { finish(false); });
      ok.addEventListener("click", function () { finish(true); });
      backdrop.addEventListener("mousedown", function (event) {
        if (event.target === backdrop) finish(false);
      });
      box.addEventListener("keydown", function (event) {
        if (event.key === "Escape") { event.preventDefault(); finish(false); }
      });
      foot.appendChild(cancel);
      foot.appendChild(ok);
      box.appendChild(foot);
      backdrop.appendChild(box);
      trapFocus(box);
      lockScroll();
      document.body.appendChild(backdrop);
      ok.focus();
    });
  };

  /* ---- 标签页（隐藏式，仅用于不丢失表单的区块） ---- */
  UI.tabs = function (root) {
    if (!root) return;
    var buttons = Array.prototype.slice.call(root.querySelectorAll("[data-tab]"));
    var panels = Array.prototype.slice.call(root.querySelectorAll("[data-tab-panel]"));
    function activate(name) {
      buttons.forEach(function (btn) {
        var active = btn.dataset.tab === name;
        btn.classList.toggle("is-active", active);
        btn.setAttribute("aria-selected", active ? "true" : "false");
        btn.setAttribute("tabindex", active ? "0" : "-1");
      });
      panels.forEach(function (panel) {
        panel.hidden = panel.dataset.tabPanel !== name;
      });
      root.dispatchEvent(new CustomEvent("ui:tab", { detail: { name: name }, bubbles: true }));
    }
    buttons.forEach(function (btn, index) {
      btn.addEventListener("click", function () { activate(btn.dataset.tab); });
      btn.addEventListener("keydown", function (event) {
        if (event.key !== "ArrowRight" && event.key !== "ArrowLeft") return;
        event.preventDefault();
        var next = (index + (event.key === "ArrowRight" ? 1 : -1) + buttons.length) % buttons.length;
        buttons[next].focus();
        activate(buttons[next].dataset.tab);
      });
    });
    var initial = root.querySelector("[data-tab].is-active") || buttons[0];
    if (initial) activate(initial.dataset.tab);
  };

  /* ---- 全局快捷键 ---- */
  document.addEventListener("keydown", function (event) {
    if ((event.ctrlKey || event.metaKey) && String(event.key).toLowerCase() === "k") {
      event.preventDefault();
      UI.palette.toggle();
    }
  });

  window.UI = UI;
})();

