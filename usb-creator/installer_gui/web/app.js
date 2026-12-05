/* USBTV Installer: interfaz local. Habla solo con el servidor de este mismo computador (127.0.0.1). */
(function () {
  "use strict";
  var token = new URLSearchParams(location.search).get("t") || "";
  if (token) history.replaceState(null, "", location.pathname); // el codigo no queda en el historial
  var $ = function (id) { return document.getElementById(id); };
  var st = { modelo: null, ficha: null, discos: null, destino: null, nombre: null };

  function api(ruta, cuerpo) {
    var op = { headers: { "X-USBTV-Token": token } };
    if (cuerpo) { op.method = "POST"; op.headers["Content-Type"] = "application/json"; op.body = JSON.stringify(cuerpo); }
    return fetch("/api/" + ruta, op).then(function (r) {
      return r.json().then(function (j) { if (!r.ok) throw new Error(j.error || ("error " + r.status)); return j; });
    });
  }
  function el(tag, attrs, hijos) {
    var e = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) { if (k === "texto") e.textContent = attrs[k]; else e.setAttribute(k, attrs[k]); });
    (hijos || []).forEach(function (h) { if (h) e.appendChild(typeof h === "string" ? document.createTextNode(h) : h); });
    return e;
  }
  function vaciar(e) { while (e.firstChild) e.removeChild(e.firstChild); return e; }
  function error(msg) { var e = $("error-global"); e.textContent = msg; e.hidden = !msg; if (msg) e.scrollIntoView({ block: "nearest" }); }
  function gb(n) { return (n / 1e9).toFixed(1).replace(".", ",") + " GB"; }
  var CLASE = { compatible_verificado: "e-verificado", compatible_parcial: "e-info", compatibilidad_experimental: "e-info",
                pendiente_investigacion: "e-pendiente", incompatible_restricciones: "e-alerta" };
  function estado(clave, texto) { return el("span", { "class": "estado " + (CLASE[clave] || "e-pendiente"), texto: texto }); }
  function mostrar(id, si) { $(id).hidden = !si; }

  // ---------------------------------------------------------------- 0. politica de privacidad (obligatoria)
  function cargarPolitica() {
    api("politica").then(function (p) {
      $("texto-politica").textContent = p.texto;
      $("url-politica").textContent = p.url;
      $("aceptar-politica").disabled = false;
    }).catch(function (e) { error(e.message); });
  }
  $("aceptar-politica").addEventListener("click", function () {
    st.privacidad = true;
    mostrar("politica-rechazada", false);
    mostrar("paso-privacidad", false);
    mostrar("paso-tv", true);
    cargarFabricantes();
    $("fabricante").focus();
  });
  $("rechazar-politica").addEventListener("click", function () {
    st.privacidad = false;
    mostrar("politica-rechazada", true);
  });

  // ---------------------------------------------------------------- 1. fabricante y modelo
  function cargarFabricantes() {
    api("fabricantes").then(function (fs) {
      var s = vaciar($("fabricante"));
      s.appendChild(el("option", { value: "", texto: "Elige un fabricante" }));
      fs.forEach(function (f) { s.appendChild(el("option", { value: f.nombre, texto: f.nombre + " (" + f.modelos + ")" })); });
    }).catch(function (e) { error(e.message); });
  }
  $("fabricante").addEventListener("change", function () {
    reiniciarDesde(2);
    var f = this.value;
    mostrar("lista-modelos", !!f);
    if (!f) return;
    api("modelos?fabricante=" + encodeURIComponent(f)).then(function (ms) {
      var c = vaciar($("modelos"));
      ms.forEach(function (m) {
        var id = "m-" + m.id;
        var det = (m.anios ? m.anios + ", " : "") + (m.tipo === "ninguno" ? "Sin paquete de instalación" : m.tipo === "imagen" ? "Imagen de USBTV OS" : "Archivos de prueba");
        var lab = el("label", { "class": "opcion", "for": id }, [
          el("input", { type: "radio", name: "modelo", id: id, value: m.id }),
          el("span", {}, [el("span", { "class": "titulo", texto: m.modelo }), el("span", { "class": "detalle" }, [estado(m.estado, m.estado_texto), det])])
        ]);
        c.appendChild(lab);
      });
    }).catch(function (e) { error(e.message); });
  });
  $("modelos").addEventListener("change", function (ev) {
    if (ev.target.name !== "modelo") return;
    [].forEach.call(document.querySelectorAll(".opcion"), function (o) { o.classList.toggle("elegida", o.contains(ev.target)); });
    elegirModelo(ev.target.value);
  });

  function reiniciarDesde(n) {
    error("");
    if (n <= 2) { st.modelo = null; mostrar("paso-ficha", false); $("abrir-recuperacion").disabled = true; mostrar("panel-recuperacion", false); }
    if (n <= 3) mostrar("paso-descarga", false);
    if (n <= 4) { mostrar("paso-pendrive", false); st.destino = null; }
    if (n <= 5) mostrar("paso-confirmar", false);
  }

  // ---------------------------------------------------------------- 2. ficha
  function fila(k, v) { return el("tr", {}, [el("th", { scope: "row", texto: k }), el("td", { texto: String(v) })]); }
  function elegirModelo(id) {
    reiniciarDesde(3);
    st.modelo = id;
    $("abrir-recuperacion").disabled = false;
    api("ficha?id=" + encodeURIComponent(id)).then(function (f) {
      st.ficha = f;
      var c = vaciar($("ficha"));
      c.appendChild(el("p", {}, [estado(f.estado, f.estado_texto), f.motivo || ""]));
      var t = el("tbody");
      Object.keys(f.hardware).forEach(function (k) { t.appendChild(fila(k, f.hardware[k])); });
      t.appendChild(fila("Evidencia registrada", f.evidencia.total + (f.evidencia.total === 1 ? " fuente" : " fuentes")));
      if (f.revision) t.appendChild(fila("Última revisión", f.revision));
      c.appendChild(el("div", { "class": "tabla-scroll" }, [el("table", {}, [t])]));
      if (f.desconocido.length) c.appendChild(el("p", { "class": "nota", texto: "Sin dato verificado todavía: " + f.desconocido.join(", ") + "." }));
      var p = f.plan;
      c.appendChild(el("h3", { texto: p.titulo }));
      c.appendChild(el("p", {}, [p.experimental ? estado("compatibilidad_experimental", "Experimental") : estado("compatible_verificado", "Verificado"), p.motivo]));
      if (p.faltantes && p.faltantes.length) {
        var ul = el("ul");
        p.faltantes.forEach(function (x) { ul.appendChild(el("li", {}, [el("code", { texto: x.archivo }), ": " + x.motivo])); });
        c.appendChild(el("p", { "class": "nota", texto: "Falta para poder prepararlo:" })); c.appendChild(ul);
      }
      mostrar("paso-ficha", true);
      if (p.instalable) cargarDescarga(); else mostrar("paso-descarga", false);
    }).catch(function (e) { error(e.message); });
  }

  // ---------------------------------------------------------------- 3. version y firmas
  function cargarDescarga() {
    var p = st.ficha.plan;
    api("firma").then(function (fi) {
      var c = vaciar($("descarga"));
      if (p.tipo === "imagen") c.appendChild(el("p", { texto: "USBTV OS " + p.version + " para " + p.arquitectura + " (" + p.arranque + "), " + gb(p.bytes) + " una vez descomprimida." }));
      else c.appendChild(el("p", { texto: "Se copian los archivos del paquete de prueba y se comprueba cada uno con SHA-256." }));
      var cl = fi.firma === "valida" ? "compatible_verificado" : fi.firma === "invalida" ? "incompatible_restricciones" : "pendiente_investigacion";
      var tx = fi.firma === "valida" ? "Firma válida" : fi.firma === "invalida" ? "Firma inválida" : "Sin firma";
      c.appendChild(el("p", {}, [estado(cl, tx), fi.texto]));
      c.appendChild(el("p", { "class": "nota" }, ["SHA-256 del manifiesto: ", el("span", { "class": "hash", texto: fi.sha256 })]));
      mostrar("paso-descarga", true);
      if (fi.firma === "invalida") { error("El manifiesto de descargas no pasó la verificación de firma. No se puede continuar."); return; }
      cargarDiscos();
    }).catch(function (e) { error(e.message); });
  }

  // ---------------------------------------------------------------- 4. pendrives
  function cargarDiscos() {
    var p = st.ficha.plan;
    $("pendrive-ayuda").textContent = p.tipo === "imagen"
      ? "Solo aparecen pendrives USB extraíbles, de al menos " + gb(p.bytes) + " y de no más de 256 GB, sin particiones del sistema. Los discos internos no se pueden elegir."
      : "Solo aparecen unidades USB montadas en FAT32 o exFAT. Este modo copia archivos y no formatea.";
    api("discos?id=" + encodeURIComponent(st.modelo)).then(function (d) {
      st.discos = d;
      var c = vaciar($("pendrives"));
      if (!d.aptos.length) c.appendChild(el("p", { "class": "error", texto: "No hay ningún pendrive apto conectado. Conecta uno y pulsa Buscar de nuevo." }));
      d.aptos.forEach(function (x, i) {
        var ruta = d.modo === "disco" ? x.ruta : x.mountpoint;
        var nombre = d.modo === "disco" ? x.nombre : (x.label || x.mountpoint);
        var id = "d-" + i;
        c.appendChild(el("label", { "class": "opcion", "for": id }, [
          el("input", { type: "radio", name: "destino", id: id, value: ruta, "data-nombre": nombre }),
          el("span", {}, [el("span", { "class": "titulo", texto: (x.modelo || x.model || "Pendrive USB") + " (" + gb(x.bytes || x.size || 0) + ")" }),
                          el("span", { "class": "detalle", texto: ruta + (x.fstype ? ", " + x.fstype : "") })])
        ]));
      });
      var ul = vaciar($("excluidos"));
      d.excluidos.forEach(function (x) { ul.appendChild(el("li", { texto: (x.ruta || x.mountpoint || x.device) + ": " + x.motivo })); });
      mostrar("excluidos-caja", d.excluidos.length > 0);
      if (d.simulacion) c.appendChild(el("p", {}, [estado("pendiente_investigacion", "Simulación"), "Discos simulados: no se toca ningún disco real."]));
      mostrar("paso-pendrive", true);
    }).catch(function (e) { error(e.message); });
  }
  $("buscar-pendrives").addEventListener("click", function () { reiniciarDesde(5); cargarDiscos(); });
  $("pendrives").addEventListener("change", function (ev) {
    if (ev.target.name !== "destino") return;
    [].forEach.call($("pendrives").querySelectorAll(".opcion"), function (o) { o.classList.toggle("elegida", o.contains(ev.target)); });
    st.destino = ev.target.value; st.nombre = ev.target.getAttribute("data-nombre");
    prepararConfirmacion();
  });

  // ---------------------------------------------------------------- 5. confirmar
  function esperado() { return st.discos.modo === "disco" ? "BORRAR " + st.nombre : "COPIAR"; }
  function prepararConfirmacion() {
    var p = st.ficha.plan, disco = st.discos.modo === "disco";
    $("resumen").textContent = disco
      ? "Se BORRARÁ TODO el contenido de " + st.destino + " y se grabará USBTV OS " + p.version + ". Después se relee el pendrive completo para comprobarlo."
      : "Se copiarán los archivos de prueba a " + st.destino + " (sin formatear) y se comprobará cada uno.";
    mostrar("caja-experimental", p.experimental);
    $("acepto-experimental").checked = false;
    $("texto-experimental").textContent = "Entiendo que es una prueba experimental: " + p.motivo + ".";
    $("etiqueta-confirmacion").textContent = "Para continuar escribe exactamente: " + esperado();
    $("confirmacion").value = "";
    $("preparar").textContent = disco ? "Borrar " + st.nombre + " y preparar" : "Copiar archivos a " + st.nombre;
    validar();
    mostrar("paso-confirmar", true);
  }
  function validar() {
    var p = st.ficha && st.ficha.plan;
    var ok = !!(st.destino && $("confirmacion").value.trim() === esperado() && (!p.experimental || $("acepto-experimental").checked));
    $("preparar").disabled = !ok;
  }
  $("confirmacion").addEventListener("input", validar);
  $("acepto-experimental").addEventListener("change", validar);

  // ---------------------------------------------------------------- 6. preparar y progreso
  $("preparar").addEventListener("click", function () {
    error("");
    $("preparar").disabled = true;
    api("preparar", { id: st.modelo, destino: st.destino, confirmacion: $("confirmacion").value.trim(),
                      acepto_experimental: $("acepto-experimental").checked, acepto_privacidad: st.privacidad === true })
      .then(function () { mostrar("paso-progreso", true); vaciar($("resultado")); seguir(); })
      .catch(function (e) { error(e.message); validar(); });
  });
  function seguir() {
    api("progreso").then(function (t) {
      $("estado-trabajo").textContent = t.estado === "trabajando" ? "Preparando… no desconectes el pendrive." : t.estado === "listo" ? "Terminado." : "Detenido.";
      var r = vaciar($("registro"));
      t.pasos.forEach(function (p) { r.appendChild(el("li", { texto: p.hora + "  " + p.texto })); });
      r.scrollTop = r.scrollHeight;
      if (t.estado === "trabajando") { setTimeout(seguir, 700); return; }
      var c = vaciar($("resultado")), res = t.resultado || {};
      if (res.ok) {
        c.appendChild(el("p", {}, [estado("compatible_verificado", "Verificación " + res.verificacion), res.simulacion ? "Simulación: se escribió en un archivo, no en un pendrive." : "Se releyó y coincide."]));
        c.appendChild(el("h3", { texto: "Tus instrucciones" }));
        c.appendChild(el("pre", { texto: res.instrucciones }));
        if (res.aviso) c.appendChild(el("p", { "class": "nota", texto: res.aviso.enviado ? "Aviso anónimo enviado: este pendrive ya cuenta en usbtv.win." : "Aviso a usbtv.win: " + res.aviso.detalle + "." }));
        if (res.archivo_instrucciones) c.appendChild(el("p", { "class": "nota" }, ["Guardadas en ", el("code", { texto: res.archivo_instrucciones })]));
      } else {
        c.appendChild(el("p", { "class": "error", texto: "No se completó: " + (res.error || "error desconocido") }));
      }
    }).catch(function (e) { error(e.message); });
  }

  // ---------------------------------------------------------------- diagnostico y recuperacion
  $("abrir-diagnostico").addEventListener("click", function () {
    var panel = $("panel-diagnostico");
    if (!panel.hidden) { panel.hidden = true; return; }
    api("diagnostico").then(function (d) {
      var t = el("tbody");
      t.appendChild(fila("Sistema", d.sistema)); t.appendChild(fila("Python", d.python));
      t.appendChild(fila("Modo de grabación", d.modo_grabacion));
      t.appendChild(fila("Administrador", d.administrador === null ? "no aplica" : d.administrador ? "sí" : "no (grabar un pendrive lo requiere)"));
      Object.keys(d.herramientas).forEach(function (h) { t.appendChild(fila(h, d.herramientas[h] ? "disponible" : "no encontrado")); });
      t.appendChild(fila("Manifiesto", d.manifiesto.texto));
      t.appendChild(fila("USBTV Core", d.compat.modelos + " registros (" + d.compat.archivo + ")"));
      t.appendChild(fila("Descargas guardadas", d.cache.archivos.length + " en " + d.cache.carpeta));
      if (d.simulacion) t.appendChild(fila("Simulación", "activa: no se toca ningún disco real"));
      vaciar($("diagnostico")).appendChild(el("div", { "class": "tabla-scroll" }, [el("table", {}, [t])]));
      panel.hidden = false; panel.scrollIntoView({ block: "nearest" });
    }).catch(function (e) { error(e.message); });
  });
  $("comprobar-descarga").addEventListener("click", function () {
    $("resultado-descarga").textContent = "Consultando…";
    api("comprobar-descarga", {}).then(function (r) {
      $("resultado-descarga").textContent = (r.estado === 200 || r.estado === 206) ? "La imagen responde en " + r.url + (r.bytes ? " (" + r.bytes + " bytes)." : ".") : "No responde: " + r.url + " (" + (r.detalle || r.estado) + ").";
    }).catch(function (e) { error(e.message); });
  });
  $("abrir-recuperacion").addEventListener("click", function () {
    var panel = $("panel-recuperacion");
    if (!panel.hidden) { panel.hidden = true; return; }
    api("recuperacion?id=" + encodeURIComponent(st.modelo)).then(function (r) {
      var ol = vaciar($("recuperacion"));
      r.pasos.forEach(function (p) { ol.appendChild(el("li", { texto: p })); });
      panel.hidden = false; panel.scrollIntoView({ block: "nearest" });
    }).catch(function (e) { error(e.message); });
  });

  cargarPolitica();
})();
