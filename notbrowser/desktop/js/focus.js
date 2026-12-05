/* NotBrowser · navegación espacial con el control remoto (D-pad), RF117, RF126-RF128, R082.
 * Un solo foco a la vez. El "ámbito" activo es: el modal superior si existe; si no, la ventana activa
 * más los iconos del escritorio y la barra de tareas. El mouse y el teclado físico funcionan igual,
 * pero nada depende de ellos. */
(function (root) {
  "use strict";
  var SEL = "button:not([disabled]), a[href], input:not([disabled]), select:not([disabled]), [data-nb-focus]";

  function visible(el) {
    if (!el || el.closest("[hidden]") || el.closest(".nb-minimized")) return false;
    var r = el.getBoundingClientRect();
    return r.width > 0 && r.height > 0;
  }

  function scopeRoots() {
    var modals = document.querySelectorAll(".nb-modal:not([hidden])");
    if (modals.length) return [modals[modals.length - 1]];
    var roots = [];
    var active = document.querySelector(".nb-window.nb-active:not(.nb-minimized)");
    if (active) roots.push(active);
    roots.push(document.getElementById("nb-icons"));
    roots.push(document.getElementById("nb-taskbar"));
    return roots.filter(Boolean);
  }

  function candidates() {
    var out = [];
    scopeRoots().forEach(function (r) { Array.prototype.forEach.call(r.querySelectorAll(SEL), function (el) { if (visible(el)) out.push(el); }); });
    return out;
  }

  function center(r) { return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; }

  /** Elige el mejor candidato en una dirección: el más cercano dentro de un cono, penalizando la desviación lateral. */
  function pick(from, dir, list) {
    var a = from.getBoundingClientRect(), ca = center(a), best = null, bestScore = Infinity;
    list.forEach(function (el) {
      if (el === from) return;
      var b = el.getBoundingClientRect(), cb = center(b);
      var dx = cb.x - ca.x, dy = cb.y - ca.y, main, side;
      if (dir === "left") { if (b.right > a.left + 1 && cb.x >= ca.x) return; main = -dx; side = Math.abs(dy); }
      else if (dir === "right") { if (b.left < a.right - 1 && cb.x <= ca.x) return; main = dx; side = Math.abs(dy); }
      else if (dir === "up") { if (b.bottom > a.top + 1 && cb.y >= ca.y) return; main = -dy; side = Math.abs(dx); }
      else { if (b.top < a.bottom - 1 && cb.y <= ca.y) return; main = dy; side = Math.abs(dx); }
      if (main <= 0) return;
      var score = main + side * 2;
      if (score < bestScore) { bestScore = score; best = el; }
    });
    return best;
  }

  var Focus = {
    candidates: candidates,
    move: function (dir) {
      var list = candidates();
      if (!list.length) return false;
      var cur = document.activeElement;
      if (!cur || list.indexOf(cur) < 0) { list[0].focus(); return true; }
      var next = pick(cur, dir, list);
      if (next) { next.focus(); if (next.scrollIntoView) next.scrollIntoView({ block: "nearest", inline: "nearest" }); return true; }
      return false;
    },
    ensure: function () {
      var list = candidates();
      if (list.length && list.indexOf(document.activeElement) < 0) list[0].focus();
    },
    first: function (rootEl) {
      var el = rootEl && rootEl.querySelector(SEL);
      if (el) el.focus();
      return el;
    }
  };
  root.NBFocus = Focus;
})(window);
