// Indicadores de app.usbtv.win: lee /api/contadores (D1, avisos anonimos) y llena el panel. Sin datos inventados:
// si la API no responde, las cifras quedan en "—" y se dice por que.
(function () {
  "use strict";
  var raiz = document.getElementById("ind-tablero");
  if (!raiz || !window.fetch) return;
  var $ = function (id) { return document.getElementById(id); };
  var fmt = function (n) { return Number(n || 0).toLocaleString("es-CL"); };
  var NOMBRE_SO = { windows: "Windows", macos: "macOS", linux: "Linux", otro: "Otro" };
  function texto(el, t) { el.textContent = t; }
  function celda(fila, t, num) { var td = document.createElement("td"); td.textContent = t; if (num) td.className = "num"; fila.appendChild(td); }

  fetch("/api/contadores", { headers: { accept: "application/json" } })
    .then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); })
    .then(function (d) {
      var desc = d.arranques_descartados || {};
      var nDesc = (desc.emulacion || 0) + (desc.pc_fisico || 0) + (desc.placa_desarrollo || 0);
      texto($("ind-tv"), fmt(d.tv_recuperados));
      texto($("ind-usb"), fmt(d.usb_preparados));
      texto($("ind-desc"), fmt(nDesc));
      texto($("ind-desc-d"), "Emulación: " + fmt(desc.emulacion) + " · PC: " + fmt(desc.pc_fisico) + " · placa de desarrollo: " + fmt(desc.placa_desarrollo) + ".");
      var svg = $("ind-svg");
      svg.setAttribute("data-tv", String(d.tv_recuperados || 0));
      texto($("ind-casa-txt"), d.tv_recuperados ? fmt(d.tv_recuperados) + (d.tv_recuperados === 1 ? " televisor con segunda vida" : " televisores con segunda vida") : "Esperando el primer televisor");

      var so = d.usb_preparados_por_so || {}, lista = $("ind-so"), max = 0;
      ["windows", "macos", "linux", "otro"].forEach(function (k) { max = Math.max(max, so[k] || 0); });
      lista.textContent = "";
      ["windows", "macos", "linux"].concat(so.otro ? ["otro"] : []).forEach(function (k) {
        var li = document.createElement("li"); li.className = "ind-barra";
        var n = document.createElement("span"); n.textContent = NOMBRE_SO[k];
        var pista = document.createElement("span"); pista.className = "ind-barra-pista";
        var v = document.createElement("span"); v.className = "ind-barra-valor";
        v.style.width = max ? (100 * (so[k] || 0) / max) + "%" : "0";
        if (!so[k]) v.style.minWidth = "0";
        pista.appendChild(v);
        var c = document.createElement("span"); c.className = "num"; c.textContent = fmt(so[k]);
        li.title = NOMBRE_SO[k] + ": " + fmt(so[k]) + " pendrives";
        li.appendChild(n); li.appendChild(pista); li.appendChild(c); lista.appendChild(li);
      });

      var tb = $("ind-mod"); tb.textContent = "";
      (d.modelos || []).forEach(function (m) {
        var tr = document.createElement("tr");
        celda(tr, m.modelo_id === "otro" ? "Otro o no indicado" : m.modelo_id);
        celda(tr, fmt(m.preparados), true); celda(tr, fmt(m.tv_recuperados), true); tb.appendChild(tr);
      });
      if (!tb.children.length) { var tr = document.createElement("tr"); celda(tr, "Todavía no hay avisos."); tr.firstChild.colSpan = 3; tb.appendChild(tr); }
      raiz.setAttribute("data-estado", "listo");
    })
    .catch(function (e) {
      raiz.setAttribute("data-estado", "error");
      var tb = $("ind-mod"); tb.textContent = "";
      var tr = document.createElement("tr"); celda(tr, "No se pudieron leer los indicadores (" + e.message + "). Las cifras no se inventan: quedan en —."); tr.firstChild.colSpan = 3; tb.appendChild(tr);
    });
})();
