/* NotBrowser · gestor de ventanas (RF113-RF117, R077).
 * Estados: normal, minimizada, maximizada, cerrada. Foco único: una sola ventana activa.
 * Cada cambio de disposición avisa a la ventana (onLayout) para que la superficie nativa siga su rectángulo. */
(function (root) {
  "use strict";
  var area, taskList, wins = [], seq = 0, z = 10, sessionId = "s-" + Date.now().toString(36);
  var hooks = { change: function () {}, limit: function () {} };
  var limits = { max: 4 };

  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }

  function areaRect() { return { w: area.clientWidth, h: area.clientHeight }; }

  function defaultBounds(i) {
    var a = areaRect(), w = Math.round(a.w * 0.72), h = Math.round(a.h * 0.78);
    var off = (i % 5) * 36;
    return { x: Math.min(a.w - w, 40 + off), y: Math.min(a.h - h, 24 + off), w: w, h: h };
  }

  function apply(win) {
    var b = win.state === "maximized" ? { x: 0, y: 0, w: areaRect().w, h: areaRect().h } : win.bounds;
    win.el.style.left = b.x + "px"; win.el.style.top = b.y + "px"; win.el.style.width = b.w + "px"; win.el.style.height = b.h + "px";
    win.el.classList.toggle("nb-minimized", win.state === "minimized");
    win.el.classList.toggle("nb-maximized", win.state === "maximized");
    win.el.setAttribute("data-state", win.state);
    win.btnMax.textContent = win.state === "maximized" ? "Restaurar" : "Maximizar";
    win.btnMax.setAttribute("aria-label", (win.state === "maximized" ? "Restaurar " : "Maximizar ") + win.title);
  }

  function relayout() {
    wins.forEach(function (w) { apply(w); });
    // una superficie nativa se ve solo si su ventana no está minimizada y ninguna ventana encima la tapa
    var ordered = wins.slice().sort(function (a, b) { return a.z - b.z; });
    ordered.forEach(function (w, i) {
      var covered = false, r = w.el.getBoundingClientRect();
      for (var j = i + 1; j < ordered.length; j++) {
        var o = ordered[j]; if (o.state === "minimized") continue;
        var q = o.el.getBoundingClientRect();
        if (q.left < r.right && q.right > r.left && q.top < r.bottom && q.bottom > r.top) { covered = true; break; }
      }
      w.covered = covered;
      if (w.onLayout) w.onLayout(w);
    });
    renderTaskbar(); persist(); hooks.change();
  }

  function renderTaskbar() {
    taskList.textContent = "";
    wins.forEach(function (w) {
      var b = el("button", "nb-task" + (w.active ? " nb-task-active" : "") + (w.state === "minimized" ? " nb-task-min" : ""), w.title);
      b.type = "button"; b.setAttribute("data-win", w.id);
      b.setAttribute("aria-label", w.title + (w.state === "minimized" ? " (minimizada)" : w.active ? " (activa)" : ""));
      b.addEventListener("click", function () {
        if (w.active && w.state !== "minimized") WM.minimize(w.id); else WM.focus(w.id);
      });
      taskList.appendChild(b);
    });
  }

  function persist() {
    root.NBStore && root.NBStore.saveWindowStates(wins.map(function (w) {
      return { id: w.id, session_id: sessionId, bounds: w.bounds, state: w.state, app: w.app, title: w.title, data: w.persistData ? w.persistData() : null };
    }));
  }

  var WM = {
    init: function (areaEl, taskListEl, h) { area = areaEl; taskList = taskListEl; if (h) for (var k in h) hooks[k] = h[k]; root.addEventListener("resize", relayout); },
    setLimit: function (n) { limits.max = n; },
    limit: function () { return limits.max; },
    list: function () { return wins.slice(); },
    get: function (id) { for (var i = 0; i < wins.length; i++) if (wins[i].id === id) return wins[i]; return null; },
    active: function () { for (var i = 0; i < wins.length; i++) if (wins[i].active) return wins[i]; return null; },
    sessionId: function () { return sessionId; },

    open: function (opt) {
      if (wins.length >= limits.max) { hooks.limit(limits.max); return null; }
      var id = opt.id || ("w" + (++seq));
      var win = { id: id, app: opt.app, title: opt.title, state: "normal", z: ++z, active: false, bounds: opt.bounds || defaultBounds(wins.length) };
      var w = el("section", "nb-window"); w.id = "nb-" + id; w.setAttribute("role", "dialog"); w.setAttribute("aria-label", opt.title);
      w.setAttribute("data-app", opt.app);
      var bar = el("header", "nb-titlebar");
      var t = el("h2", "nb-title", opt.title);
      var ctr = el("div", "nb-wctl");
      var bMin = el("button", "nb-wbtn", "Minimizar"); bMin.type = "button"; bMin.setAttribute("data-act", "min");
      var bMax = el("button", "nb-wbtn", "Maximizar"); bMax.type = "button"; bMax.setAttribute("data-act", "max");
      var bClose = el("button", "nb-wbtn nb-wbtn-close", "Cerrar"); bClose.type = "button"; bClose.setAttribute("data-act", "close");
      bMin.setAttribute("aria-label", "Minimizar " + opt.title); bClose.setAttribute("aria-label", "Cerrar " + opt.title);
      bMin.addEventListener("click", function () { WM.minimize(id); });
      bMax.addEventListener("click", function () { WM.toggleMax(id); });
      bClose.addEventListener("click", function () { WM.close(id); });
      ctr.appendChild(bMin); ctr.appendChild(bMax); ctr.appendChild(bClose);
      bar.appendChild(t); bar.appendChild(ctr);
      var body = el("div", "nb-wbody");
      w.appendChild(bar); w.appendChild(body);
      w.addEventListener("focusin", function () { if (!win.active) WM.focus(id, true); });
      w.addEventListener("mousedown", function () { if (!win.active) WM.focus(id, true); });
      area.appendChild(w);
      win.el = w; win.body = body; win.titleEl = t; win.btnMax = bMax;
      win.onLayout = opt.onLayout; win.onClose = opt.onClose; win.onFocus = opt.onFocus; win.confirmClose = opt.confirmClose; win.persistData = opt.persistData;
      wins.push(win);
      if (opt.build) opt.build(body, win);
      WM.focus(id);
      return win;
    },

    setTitle: function (id, title) { var w = WM.get(id); if (!w) return; w.title = title; w.titleEl.textContent = title; w.el.setAttribute("aria-label", title); renderTaskbar(); },

    focus: function (id, keepDomFocus) {
      var w = WM.get(id); if (!w) return;
      wins.forEach(function (o) { o.active = false; o.el.classList.remove("nb-active"); });
      w.active = true; w.z = ++z; w.el.style.zIndex = w.z; w.el.classList.add("nb-active");
      if (w.state === "minimized") w.state = w.prevState || "normal";
      relayout();
      if (!keepDomFocus) { var f = w.body.querySelector("[data-nb-autofocus]") || w.el.querySelector("button, input"); if (f) f.focus(); }
      if (w.onFocus) w.onFocus(w);
    },

    minimize: function (id) {
      var w = WM.get(id); if (!w || w.state === "minimized") return;
      w.prevState = w.state; w.state = "minimized"; w.active = false; w.el.classList.remove("nb-active");
      // el foco pasa a la ventana visible más alta, si existe; si no, a la barra de tareas
      var rest = wins.filter(function (o) { return o.state !== "minimized"; }).sort(function (a, b) { return b.z - a.z; });
      relayout();
      if (rest.length) WM.focus(rest[0].id);
      else { var tb = taskList.querySelector("[data-win='" + id + "']"); if (tb) tb.focus(); }
    },

    toggleMax: function (id) {
      var w = WM.get(id); if (!w) return;
      w.state = w.state === "maximized" ? "normal" : "maximized";
      relayout(); w.btnMax.focus();
    },

    close: function (id, force) {
      var w = WM.get(id); if (!w) return;
      var warn = !force && w.confirmClose ? w.confirmClose(w) : null;
      if (warn) { root.NB.confirm(warn, "Cerrar de todos modos", function (ok) { if (ok) WM.close(id, true); }); return; }
      if (w.onClose) w.onClose(w);
      w.el.remove();
      wins = wins.filter(function (o) { return o !== w; });
      relayout();
      var rest = wins.filter(function (o) { return o.state !== "minimized"; }).sort(function (a, b) { return b.z - a.z; });
      if (rest.length) WM.focus(rest[0].id);
      else root.NBFocus && root.NBFocus.first(document.getElementById("nb-icons"));
    },

    /** RF117: alterna entre ventanas abiertas (tecla Menú o botón azul del control remoto). */
    cycle: function () {
      if (!wins.length) return null;
      var order = wins.slice().sort(function (a, b) { return a.id < b.id ? -1 : 1; });
      var cur = WM.active(), i = cur ? order.indexOf(cur) : -1;
      var next = order[(i + 1) % order.length];
      WM.focus(next.id); return next.id;
    },

    relayout: relayout
  };
  root.NBWM = WM;
})(window);
