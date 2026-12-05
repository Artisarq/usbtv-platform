/* NotBrowser · escritorio (R076-R083). Componente 21 de USBTV OS.
 * Escritorio web liviano empaquetado dentro de la app Android win.usbtv.notbrowser. No es un sistema operativo
 * invitado: es una interfaz local con gestor de ventanas que abre sitios reales en superficies WebView nativas
 * aisladas (sin puente nativo) y accede a Google Drive solo por OAuth oficial. */
(function (root) {
  "use strict";
  var host, profiles = null, profile = null, info = {}, online = true;
  var browsers = {};          // id de ventana -> estado del navegador
  var pendingDownloads = {};  // id -> solicitud esperando consentimiento
  var drive = { state: "unknown", mode: "enlace", account: null, files: [], query: "", next: null, error: null, device: null };
  var $ = function (s, r) { return (r || document).querySelector(s); };
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function btn(text, cls, onClick, attrs) {
    var b = el("button", "nb-btn" + (cls ? " " + cls : ""), text); b.type = "button";
    if (onClick) b.addEventListener("click", onClick);
    if (attrs) for (var k in attrs) b.setAttribute(k, attrs[k]);
    return b;
  }
  function fmtBytes(n) { if (n == null || n < 0) return "tamaño desconocido"; if (n < 1024) return n + " B"; if (n < 1048576) return (n / 1024).toFixed(1) + " KiB"; return (n / 1048576).toFixed(1) + " MiB"; }
  function log(m) { try { host.log(m); } catch (e) {} }

  // ------------------------------------------------------------------ avisos y diálogos
  function notify(text, kind) {
    var box = $("#nb-notices"), n = el("div", "nb-notice" + (kind ? " nb-notice-" + kind : ""), text);
    n.setAttribute("role", kind === "error" ? "alert" : "status");
    box.appendChild(n);
    while (box.children.length > 3) box.removeChild(box.firstChild);
    setTimeout(function () { if (n.parentNode) n.parentNode.removeChild(n); }, 7000);
    log("aviso: " + text);
  }

  function modal(title, buildBody, opts) {
    opts = opts || {};
    var m = el("div", "nb-modal"); m.setAttribute("role", "dialog"); m.setAttribute("aria-modal", "true"); m.setAttribute("aria-label", title);
    if (opts.id) m.id = opts.id;
    var box = el("div", "nb-modal-box");
    box.appendChild(el("h2", "nb-modal-title", title));
    var body = el("div", "nb-modal-body"); box.appendChild(body);
    m.appendChild(box); document.body.appendChild(m);
    var api = {
      el: m, body: body,
      close: function () { if (!m.parentNode) return; m.parentNode.removeChild(m); syncSurfaces(); if (opts.onClose) opts.onClose(); if (opts.returnFocus && opts.returnFocus.isConnected) opts.returnFocus.focus(); else NBFocus.ensure(); }
    };
    m._nbClose = api.close;
    buildBody(body, api);
    syncSurfaces();
    var f = body.querySelector("[data-nb-autofocus]") || body.querySelector("button, input, select"); if (f) f.focus();
    return api;
  }

  function confirmDialog(text, okLabel, cb) {
    var prev = document.activeElement;
    modal("Confirmar", function (b, api) {
      b.appendChild(el("p", null, text));
      var row = el("div", "nb-row");
      row.appendChild(btn(okLabel || "Aceptar", "nb-primary", function () { api.close(); cb(true); }));
      row.appendChild(btn("Cancelar", null, function () { api.close(); cb(false); }, { "data-nb-autofocus": "" }));
      b.appendChild(row);
    }, { returnFocus: prev });
  }

  // ------------------------------------------------------------------ perfil y recursos (R083)
  function chooseProfile() {
    var prefs = NBStore.prefs(), list = (profiles && profiles.perfiles) || [];
    var forced = prefs.profile_id !== "auto" ? list.filter(function (p) { return p.id === prefs.profile_id; })[0] : null;
    var hint = info.profile_hint ? list.filter(function (p) { return p.id === info.profile_hint; })[0] : null;
    var auto = list.filter(function (p) { return (info.total_mib || 0) >= p.ram_min_mib && p.tipo !== "laboratorio"; })[0];
    profile = forced || hint || auto || list[list.length - 1] || { id: "sin-perfil", nombre: "Sin perfil", max_ventanas: 2, superficies_vivas: 1, presupuesto_mib: 200, wasm: "deshabilitado", modo_liviano_forzado: true };
    applyLimits();
  }
  function lightMode() { return !!(NBStore.prefs().light_mode || (profile && profile.modo_liviano_forzado)); }
  function liveLimit() { return lightMode() ? Math.min(1, profile.superficies_vivas) : profile.superficies_vivas; }
  function applyLimits() {
    var max = lightMode() ? Math.min(2, profile.max_ventanas) : profile.max_ventanas;
    NBWM.setLimit(max);
    $("#nb-profile").textContent = profile.nombre + (lightMode() ? " · liviano" : "");
    enforceLiveSurfaces();
  }

  // ------------------------------------------------------------------ superficies de navegación
  function surfaceRect(b) {
    var r = b.surface.getBoundingClientRect();
    return { x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), dpr: root.devicePixelRatio || 1 };
  }
  function syncSurfaces() {
    var modalOpen = !!document.querySelector(".nb-modal:not([hidden])");
    Object.keys(browsers).forEach(function (id) {
      var b = browsers[id], w = NBWM.get(id); if (!w || !b.opened || b.suspended) return;
      var show = w.state !== "minimized" && !w.covered && !modalOpen;
      if (show) host.surfaceBounds(id, surfaceRect(b));
      if (show !== b.visible) { b.visible = show; host.surfaceVisible(id, show); }
    });
  }
  function enforceLiveSurfaces() {
    var live = Object.keys(browsers).map(function (id) { return browsers[id]; }).filter(function (b) { return b.opened && !b.suspended; });
    var limit = liveLimit();
    if (live.length <= limit) return;
    live.sort(function (a, b) { return a.lastFocus - b.lastFocus; });
    for (var i = 0; i < live.length - limit; i++) suspend(live[i], "Ventana suspendida para respetar el límite del perfil (" + limit + " a la vez).");
  }
  function suspend(b, why) {
    if (!b.opened || b.suspended) return;
    host.surfaceClose(b.id); b.suspended = true; b.visible = false; b.opened = false;
    b.status.textContent = why + " Pulse OK en Reanudar para volver a cargar " + (b.url ? NBUrl.displayHost(b.url) : "la página") + ".";
    b.resume.hidden = false; b.enter.disabled = true;
    log("superficie suspendida " + b.id + ": " + why);
  }

  // ------------------------------------------------------------------ Navegador (RF108-RF118, RF122)
  function openBrowser(url, isPrivate) {
    var w = NBWM.open({
      app: "browser", title: isPrivate ? "Ventana privada" : "Navegador",
      build: function (body, win) {
        var b = { id: win.id, url: null, title: "", private: !!isPrivate, opened: false, suspended: false, visible: false, canBack: false, canForward: false, loading: false, lastFocus: Date.now(), dirty: false };
        browsers[win.id] = b;
        var bar = el("div", "nb-toolbar");
        b.back = btn("Atrás", null, function () { if (b.canBack) host.surfaceBack(win.id); }, { "aria-label": "Página anterior" });
        b.fwd = btn("Adelante", null, function () { if (b.canForward) host.surfaceForward(win.id); }, { "aria-label": "Página siguiente" });
        b.reload = btn("Recargar", null, function () { if (!b.url) return; if (!online) { b.status.textContent = "Sin conexión: no se puede recargar."; notify("Sin conexión: no se puede recargar la página.", "error"); return; } if (b.opened) host.surfaceReload(win.id); else go(b, b.url); });
        b.back.disabled = true; b.fwd.disabled = true;
        b.input = el("input", "nb-url"); b.input.type = "text"; b.input.setAttribute("aria-label", "Dirección o búsqueda"); b.input.setAttribute("autocomplete", "off"); b.input.setAttribute("spellcheck", "false");
        b.input.placeholder = "Escriba una dirección o una búsqueda"; b.input.setAttribute("data-nb-autofocus", "");
        b.input.addEventListener("input", function () { b.dirty = true; });
        b.input.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); go(b, b.input.value); } });
        var kb = btn("Teclado", null, function () { NBKeyboard.open(b.input, function (ok) { if (ok) go(b, b.input.value); }); });
        var goBtn = btn("Ir", "nb-primary", function () { go(b, b.input.value); });
        b.star = btn("Guardar marcador", null, function () {
          if (!b.url) { notify("Primero abra una página."); return; }
          NBStore.addBookmark(b.title || NBUrl.displayHost(b.url), b.url); notify("Marcador guardado: " + (b.title || b.url)); refreshApp("bookmarks");
        });
        [b.back, b.fwd, b.reload, b.input, kb, goBtn, b.star].forEach(function (x) { bar.appendChild(x); });
        body.appendChild(bar);
        var meta = el("div", "nb-pagemeta");
        b.sec = el("span", "nb-sec", isPrivate ? "Privada: no se guarda historial" : "");
        b.enter = btn("Entrar a la página", null, function () { if (b.opened) { host.surfaceFocus(win.id); notify("Control dentro de la página. Menú o Atrás: volver al escritorio."); } });
        b.enter.disabled = true;
        b.resume = btn("Reanudar", "nb-primary", function () { b.suspended = false; b.resume.hidden = true; go(b, b.url); }); b.resume.hidden = true;
        meta.appendChild(b.sec); meta.appendChild(b.enter); meta.appendChild(b.resume);
        body.appendChild(meta);
        b.surface = el("div", "nb-surface"); b.surface.setAttribute("aria-live", "polite");
        b.status = el("p", "nb-surface-status", "Escriba una dirección (por ejemplo usbtv.win) o una búsqueda y pulse Ir.");
        b.surface.appendChild(b.status);
        body.appendChild(b.surface);
        win.onLayout = function () { syncSurfaces(); };
        win.onFocus = function () { b.lastFocus = Date.now(); if (b.suspended && b.url && profile && liveLimit() > 0) { /* el usuario decide reanudar */ } };
        win.onClose = function () { if (b.opened) host.surfaceClose(win.id); delete browsers[win.id]; log("ventana cerrada " + win.id + " (recursos liberados)"); };
        win.confirmClose = function () { return b.dirty && b.input.value && b.input.value !== b.url ? "La dirección escrita no se ha abierto y se perderá." : null; };
        win.persistData = function () { return b.private ? { private: true } : { url: b.url }; };
      }
    });
    if (!w) return null;
    if (url) go(browsers[w.id], url);
    return w;
  }

  function go(b, input) {
    var r = NBUrl.classify(input, NBStore.prefs().engine);
    if (r.kind === "empty") { b.status.textContent = "Escriba una dirección o una búsqueda."; return; }
    if (r.kind === "blocked") { b.status.textContent = r.reason + "."; notify(r.reason, "error"); log("direccion bloqueada: " + r.reason); return; }
    if (!online) { b.status.textContent = "Sin conexión. La página se abrirá cuando vuelva la red."; notify("Sin conexión: no se puede abrir " + NBUrl.displayHost(r.url), "error"); return; }
    b.url = r.url; b.input.value = r.url; b.dirty = false; b.suspended = false; b.resume.hidden = true;
    b.status.textContent = (r.kind === "search" ? "Buscando «" + r.query + "»…" : "Abriendo " + NBUrl.displayHost(r.url) + "…") + (r.secure === false ? " (conexión sin cifrar)" : "");
    b.lastFocus = Date.now();
    b.opened = true; b.visible = false;
    host.surfaceOpen(b.id, r.url, surfaceRect(b), b.private);
    b.enter.disabled = false;
    enforceLiveSurfaces(); syncSurfaces();
    log("navegar " + b.id + " -> " + NBUrl.displayHost(r.url));
  }

  // ------------------------------------------------------------------ eventos nativos
  function onNative(e) {
    if (typeof e === "string") { try { e = JSON.parse(e); } catch (x) { return; } }
    var b = e.id ? browsers[e.id] : null;
    switch (e.type) {
    case "nav":
      if (!b) return;
      b.url = e.url || b.url; b.canBack = !!e.canBack; b.canForward = !!e.canForward; b.loading = !!e.loading;
      if (document.activeElement !== b.input) b.input.value = b.url;
      b.back.disabled = !b.canBack; b.fwd.disabled = !b.canForward;
      if (e.title) { b.title = e.title; NBWM.setTitle(b.id, (b.private ? "Privada · " : "") + e.title); }
      b.sec.textContent = (b.private ? "Privada: no se guarda historial · " : "") + (/^https:/.test(b.url) ? "Conexión cifrada (HTTPS)" : "Conexión sin cifrar (HTTP)");
      if (!e.loading) { b.status.textContent = ""; if (NBStore.addVisit(b.url, b.title, b.private)) refreshApp("history"); }
      break;
    case "error":
      if (!b) return;
      b.status.textContent = "No se pudo cargar " + NBUrl.displayHost(e.url || b.url || "") + ": " + (e.description || "error de red") + ". Use Recargar para intentar de nuevo.";
      notify("Error de carga: " + (e.description || "error de red"), "error");
      break;
    case "surface-focus":
      if (e.focused === false) { var w = NBWM.get(e.id); if (w) NBWM.focus(e.id); notify("De vuelta en el escritorio."); }
      break;
    case "external":
      if (!e.id && e.opened === false) { notify(e.message || "No hay un navegador externo compatible.", "error"); return; }
      if (b) b.status.textContent = "La página se abrió fuera del escritorio (vista previa web: no hay superficie nativa). " + (e.url || "");
      break;
    case "download-request":
      askDownload(e); break;
    case "download":
      NBStore.upsertDownload(e); refreshApp("downloads");
      if (e.status === "completada") notify("Descarga completada: " + e.name);
      else if (e.status === "cancelada") notify("Descarga cancelada: " + e.name + ". Se borró el archivo parcial.");
      else if (e.status === "error") notify("La descarga falló: " + (e.error || e.name), "error");
      break;
    case "drive":
      for (var k in e) if (k !== "type") drive[k] = e[k];
      if (e.state === "connected" && e.files) drive.files = e.files;
      renderMiPC(); refreshApp("drive");
      break;
    case "local-file":
      showLocalFile(e); break;
    case "memory":
      onMemory(e); break;
    case "network":
      setOnline(!!e.online); break;
    case "remote-key":
      remoteKey(e.key); break;
    }
  }

  // ------------------------------------------------------------------ descargas (RF123, RF124)
  function askDownload(e) {
    var maxMib = profile ? profile.descarga_max_mib : 64;
    if (e.bytes > 0 && e.bytes > maxMib * 1048576) {
      host.downloadReject(e.id); notify("Descarga rechazada: " + e.name + " (" + fmtBytes(e.bytes) + ") supera el límite del perfil (" + maxMib + " MiB).", "error"); return;
    }
    pendingDownloads[e.id] = e;
    modal("Descargar archivo", function (body, api) {
      body.appendChild(el("p", null, "El sitio " + NBUrl.displayHost(e.url) + " quiere descargar:"));
      body.appendChild(el("p", "nb-strong", e.name + " · " + (e.mime || "tipo desconocido") + " · " + fmtBytes(e.bytes)));
      body.appendChild(el("p", "nb-dim", "Si acepta, Android le pedirá dónde guardarlo. NotBrowser nunca abre ni ejecuta un archivo descargado por su cuenta. Límite de este perfil: " + maxMib + " MiB."));
      var row = el("div", "nb-row");
      row.appendChild(btn("Guardar…", "nb-primary", function () { api.close(); host.downloadAccept(e.id, maxMib); NBStore.upsertDownload({ id: e.id, status: "eligiendo destino", bytes: 0, name: e.name }); refreshApp("downloads"); }));
      row.appendChild(btn("No descargar", null, function () { api.close(); host.downloadReject(e.id); }, { "data-nb-autofocus": "" }));
      body.appendChild(row);
    });
  }

  // ------------------------------------------------------------------ MI PC y Google Drive (RF099-RF107)
  var mipcModal = null;
  function openMiPC() {
    if (mipcModal) return;
    var prev = document.activeElement;
    mipcModal = modal("MI PC · Google Drive", function (body) { body.id = "nb-mipc-body"; }, { id: "nb-mipc", returnFocus: prev, onClose: function () { mipcModal = null; } });
    renderMiPC();
    host.driveStatus();
  }

  function renderMiPC() {
    log("mi pc estado=" + drive.state + " modo=" + drive.mode);
    if (!mipcModal) return;
    var body = mipcModal.body; body.textContent = "";
    body.appendChild(el("p", null, "MI PC es su acceso a Google Drive. No es un disco de este televisor: los archivos locales están en «Archivos locales»."));
    var st = el("p", "nb-strong"); st.id = "nb-mipc-state"; body.appendChild(st);
    var row = el("div", "nb-row");
    if (drive.state === "connected") {
      st.textContent = "Cuenta conectada: " + (drive.account || "(sin etiqueta)") + ". Permiso: solo los archivos que usted abra o cree con NotBrowser (drive.file).";
      row.appendChild(btn("Ver archivos", "nb-primary", function () { mipcModal.close(); openDrive(); }, { "data-nb-autofocus": "" }));
      row.appendChild(btn("Desconectar Google", null, function () {
        confirmDialog("Se borrarán los tokens guardados en este equipo y se revocará el acceso de NotBrowser en Google. Sus archivos de Drive no se tocan.", "Desconectar", function (ok) { if (ok) host.driveDisconnect(); });
      }));
    } else if (drive.state === "pending") {
      st.textContent = "Esperando autorización en la página oficial de Google.";
      if (drive.device) {
        var d = el("div", "nb-devicecode");
        d.appendChild(el("p", null, "En su teléfono o computador abra:"));
        d.appendChild(el("p", "nb-code-url", drive.device.verification_url));
        d.appendChild(el("p", null, "y escriba este código:"));
        d.appendChild(el("p", "nb-code", drive.device.user_code));
        d.appendChild(el("p", "nb-dim", "Su contraseña se escribe solo en la página de Google, nunca en este televisor. El código vence en " + Math.round((drive.device.expires_in || 0) / 60) + " minutos."));
        body.appendChild(d);
      }
      row.appendChild(btn("Cancelar conexión", null, function () { host.driveCancel(); }, { "data-nb-autofocus": "" }));
    } else if (drive.state === "no-config") {
      st.textContent = "Modo enlace oficial: este equipo no tiene un cliente OAuth de Google autorizado, así que NotBrowser no puede listar archivos por API.";
      if (drive.reason) body.appendChild(el("p", "nb-dim", drive.reason));
      row.appendChild(btn("Abrir drive.google.com", "nb-primary", function () { host.openExternal("https://drive.google.com/"); }, { "data-nb-autofocus": "" }));
      if (host.kind === "android") row.appendChild(btn("Importar configuración OAuth…", null, function () { host.importOAuthConfig(); }));
    } else if (drive.state === "error") {
      st.textContent = "No se pudo completar la conexión: " + (drive.error || "error desconocido") + ".";
      row.appendChild(btn("Conectar con Google", "nb-primary", function () { host.driveConnect(); }, { "data-nb-autofocus": "" }));
    } else if (drive.state === "unknown") {
      st.textContent = "Consultando el estado de la conexión…";
    } else {
      st.textContent = "No hay ninguna cuenta conectada.";
      body.appendChild(el("p", "nb-dim", "Al conectar, Google le mostrará un código para autorizar desde su teléfono o computador. NotBrowser pide solo acceso a los archivos que usted abra o cree con él (drive.file), su correo y su nombre para mostrar la cuenta. Los tokens quedan cifrados con el almacén de claves de Android y nunca en el escritorio, registros ni direcciones."));
      row.appendChild(btn("Conectar con Google", "nb-primary", function () { host.driveConnect(); }, { "data-nb-autofocus": "" }));
    }
    row.appendChild(btn("Cerrar", null, function () { mipcModal.close(); }));
    body.appendChild(row);
    var f = body.querySelector("[data-nb-autofocus]"); if (f && mipcModal.el.contains(document.activeElement) === false) f.focus();
    else if (f && !body.contains(document.activeElement)) f.focus();
  }

  function openDrive() {
    var existing = NBWM.list().filter(function (w) { return w.app === "drive"; })[0];
    if (existing) { NBWM.focus(existing.id); return; }
    NBWM.open({ app: "drive", title: "Google Drive", build: function (body) { body.setAttribute("data-refresh", "drive"); renderDrive(body); } });
    host.driveList("", "");
  }

  function renderDrive(body) {
    body.textContent = "";
    var bar = el("div", "nb-toolbar");
    var q = el("input", "nb-url"); q.type = "text"; q.placeholder = "Buscar por nombre"; q.value = drive.query || ""; q.setAttribute("aria-label", "Buscar en Drive"); q.setAttribute("data-nb-autofocus", "");
    q.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); drive.query = q.value; host.driveList(q.value, ""); } });
    bar.appendChild(q);
    bar.appendChild(btn("Teclado", null, function () { NBKeyboard.open(q, function (ok) { if (ok) { drive.query = q.value; host.driveList(q.value, ""); } }); }));
    bar.appendChild(btn("Buscar", "nb-primary", function () { drive.query = q.value; host.driveList(q.value, ""); }));
    bar.appendChild(btn("Actualizar", null, function () { host.driveList(drive.query || "", ""); }));
    body.appendChild(bar);
    if (drive.state !== "connected") { body.appendChild(el("p", "nb-dim", "No hay una cuenta conectada. Abra MI PC para conectar Google Drive.")); return; }
    body.appendChild(el("p", "nb-dim", "Cuenta: " + (drive.account || "?") + ". Con el permiso drive.file solo aparecen los archivos que usted abrió o creó con NotBrowser; el resto de su Drive no es visible para esta app."));
    if (drive.error) body.appendChild(el("p", "nb-error", drive.error));
    var list = el("ul", "nb-list");
    if (!drive.files || !drive.files.length) list.appendChild(el("li", "nb-dim", drive.query ? "Sin resultados para «" + drive.query + "»." : "No hay archivos accesibles con este permiso."));
    (drive.files || []).forEach(function (f) {
      var li = el("li", "nb-item");
      li.appendChild(el("span", "nb-item-title", f.name));
      li.appendChild(el("span", "nb-dim", (f.mimeType || "") + (f.modifiedTime ? " · " + f.modifiedTime.slice(0, 10) : "")));
      li.appendChild(btn("Abrir", null, function () { host.driveOpen(f.id); }, { "aria-label": "Abrir " + f.name }));
      list.appendChild(li);
    });
    body.appendChild(list);
    if (drive.next) body.appendChild(btn("Más resultados", null, function () { host.driveList(drive.query || "", drive.next); }));
    if (drive.preview) {
      var pv = el("div", "nb-preview");
      pv.appendChild(el("h3", null, drive.preview.name));
      if (drive.preview.text != null) pv.appendChild(el("pre", "nb-pre", drive.preview.text));
      else if (drive.preview.image) { var img = el("img"); img.src = drive.preview.image; img.alt = drive.preview.name; pv.appendChild(img); }
      else pv.appendChild(el("p", null, drive.preview.message || "Este tipo de archivo se abre en la página oficial de Drive: " + (drive.preview.link || "")));
      body.appendChild(pv);
    }
  }

  // ------------------------------------------------------------------ otras aplicaciones del escritorio
  function singleton(app, title, render) {
    var existing = NBWM.list().filter(function (w) { return w.app === app; })[0];
    if (existing) { NBWM.focus(existing.id); return existing; }
    return NBWM.open({ app: app, title: title, build: function (body) { body.setAttribute("data-refresh", app); render(body); } });
  }
  var renderers = {};
  function refreshApp(app) {
    var w = NBWM.list().filter(function (x) { return x.app === app; })[0];
    if (!w) return;
    var had = w.body.contains(document.activeElement);
    if (app === "drive") renderDrive(w.body); else renderers[app](w.body);
    if (had) NBFocus.first(w.body);
  }

  renderers.bookmarks = function (body) {
    body.textContent = "";
    var list = NBStore.bookmarks();
    if (!list.length) { body.appendChild(el("p", "nb-dim", "Todavía no hay marcadores. En el navegador use «Guardar marcador».")); return; }
    var ul = el("ul", "nb-list");
    list.forEach(function (bm) {
      var li = el("li", "nb-item");
      li.appendChild(el("span", "nb-item-title", bm.title));
      li.appendChild(el("span", "nb-dim", NBUrl.displayHost(bm.url)));
      li.appendChild(btn("Abrir", null, function () { openBrowser(bm.url, false); }, { "aria-label": "Abrir " + bm.title }));
      li.appendChild(btn("Eliminar", null, function () { NBStore.removeBookmark(bm.id); notify("Marcador eliminado: " + bm.title); refreshApp("bookmarks"); }, { "aria-label": "Eliminar " + bm.title }));
      ul.appendChild(li);
    });
    body.appendChild(ul);
  };

  renderers.history = function (body) {
    body.textContent = "";
    var prefs = NBStore.prefs(), h = NBStore.history();
    var top = el("div", "nb-row");
    top.appendChild(btn(prefs.history_enabled ? "Historial: activado" : "Historial: desactivado", null, function () {
      NBStore.setPref("history_enabled", !NBStore.prefs().history_enabled); refreshApp("history");
    }, { "aria-pressed": prefs.history_enabled ? "true" : "false" }));
    top.appendChild(btn("Borrar seleccionados", null, function () {
      var ids = Array.prototype.map.call(body.querySelectorAll("input[type=checkbox]:checked"), function (c) { return c.value; });
      if (!ids.length) { notify("No hay visitas seleccionadas."); return; }
      NBStore.removeVisits(ids); notify(ids.length + " visitas borradas."); refreshApp("history");
    }));
    top.appendChild(btn("Borrar todo", null, function () {
      confirmDialog("Se borrará todo el historial local de NotBrowser.", "Borrar todo", function (ok) {
        if (!ok) return; var done = NBStore.clearHistory(); notify(done ? "Historial borrado (0 visitas guardadas)." : "No se pudo borrar el historial.", done ? null : "error"); refreshApp("history");
      });
    }));
    body.appendChild(top);
    if (!prefs.history_enabled) body.appendChild(el("p", "nb-dim", "El historial está desactivado: no se guardan visitas nuevas."));
    if (!h.length) { body.appendChild(el("p", "nb-dim", "No hay visitas guardadas.")); return; }
    var ul = el("ul", "nb-list");
    h.slice(0, 100).forEach(function (v) {
      var li = el("li", "nb-item");
      var lab = el("label", "nb-check"); var c = el("input"); c.type = "checkbox"; c.value = v.id; lab.appendChild(c);
      lab.appendChild(el("span", "nb-item-title", v.title || NBUrl.displayHost(v.url)));
      li.appendChild(lab);
      li.appendChild(el("span", "nb-dim", v.at.replace("T", " ").slice(0, 16) + " · " + NBUrl.displayHost(v.url)));
      li.appendChild(btn("Abrir", null, function () { openBrowser(v.url, false); }));
      ul.appendChild(li);
    });
    body.appendChild(ul);
  };

  renderers.downloads = function (body) {
    body.textContent = "";
    var list = NBStore.downloads();
    if (!list.length) { body.appendChild(el("p", "nb-dim", "No hay descargas. Cuando un sitio ofrezca un archivo, NotBrowser le pedirá permiso y Android le preguntará dónde guardarlo.")); return; }
    var ul = el("ul", "nb-list");
    list.forEach(function (d) {
      var li = el("li", "nb-item");
      li.appendChild(el("span", "nb-item-title", d.name || d.id));
      li.appendChild(el("span", "nb-dim", d.status + " · " + fmtBytes(d.bytes)));
      if (d.status === "descargando" || d.status === "eligiendo destino") li.appendChild(btn("Cancelar", null, function () { host.downloadCancel(d.id); }, { "aria-label": "Cancelar " + (d.name || "") }));
      if (d.status === "completada" && d.local_ref) li.appendChild(btn("Abrir con…", null, function () { host.openLocal(d.local_ref); }));
      ul.appendChild(li);
    });
    body.appendChild(ul);
  };

  var lastLocal = null;
  function showLocalFile(e) { lastLocal = e; refreshApp("files"); if (e.error) notify(e.error, "error"); }
  renderers.files = function (body) {
    body.textContent = "";
    body.appendChild(el("p", null, "Archivos de este equipo y de memorias USB. Es independiente de MI PC (Google Drive)."));
    body.appendChild(btn("Elegir archivo…", "nb-primary", function () { host.pickLocalFile(); }, { "data-nb-autofocus": "" }));
    body.appendChild(el("p", "nb-dim", "Se usa el selector de Android: NotBrowser recibe permiso solo para el archivo que usted elija."));
    if (lastLocal && !lastLocal.error) {
      var box = el("div", "nb-preview");
      box.appendChild(el("h3", null, lastLocal.name));
      box.appendChild(el("p", "nb-dim", (lastLocal.mime || "tipo desconocido") + " · " + fmtBytes(lastLocal.bytes)));
      if (lastLocal.text != null) box.appendChild(el("pre", "nb-pre", lastLocal.text));
      box.appendChild(btn("Abrir con una app de Android", null, function () { host.openLocal(lastLocal.ref); }));
      body.appendChild(box);
    } else if (lastLocal && lastLocal.error) body.appendChild(el("p", "nb-error", lastLocal.error));
  };

  renderers.settings = function (body) {
    body.textContent = "";
    var p = NBStore.prefs();
    function group(label, opts, current, onPick) {
      var g = el("div", "nb-field"); g.appendChild(el("span", "nb-field-label", label));
      var row = el("div", "nb-row");
      opts.forEach(function (o) {
        var b = btn(o[1], current === o[0] ? "nb-selected" : null, function () { onPick(o[0]); refreshApp("settings"); }, { "aria-pressed": current === o[0] ? "true" : "false" });
        row.appendChild(b);
      });
      g.appendChild(row); body.appendChild(g);
    }
    group("Escala de la interfaz", [[1, "100 %"], [1.25, "125 %"], [1.5, "150 %"]], p.scale, function (v) { NBStore.setPref("scale", v); applyPrefs(); });
    group("Tema", [["pared", "Pared"], ["contraste", "Alto contraste"]], p.theme, function (v) { NBStore.setPref("theme", v); applyPrefs(); });
    group("Buscador", Object.keys(NBUrl.ENGINES).map(function (k) { return [k, NBUrl.ENGINES[k].label]; }), p.engine, function (v) { NBStore.setPref("engine", v); });
    group("Modo liviano", [[false, "Desactivado"], [true, "Activado"]], !!p.light_mode, function (v) { NBStore.setPref("light_mode", v); applyLimits(); notify(v ? "Modo liviano: máximo " + NBWM.limit() + " ventanas y 1 página activa." : "Modo liviano desactivado."); });
    var opts = [["auto", "Automático"]].concat(((profiles && profiles.perfiles) || []).map(function (x) { return [x.id, x.nombre]; }));
    group("Perfil de recursos", opts, p.profile_id, function (v) { NBStore.setPref("profile_id", v); chooseProfile(); });
    var row = el("div", "nb-row");
    row.appendChild(btn("Borrar datos de navegación", null, function () {
      confirmDialog("Se borrarán cookies, caché y almacenamiento de los sitios visitados en NotBrowser.", "Borrar", function (ok) { if (ok) { host.clearBrowsingData(); notify("Datos de navegación borrados."); } });
    }));
    row.appendChild(btn("Restablecer escritorio", null, function () {
      confirmDialog("Se restauran la escala, el tema, el buscador, el perfil y la disposición de ventanas. No se borra nada de Google Drive ni se desconecta la cuenta. Marcadores e historial se conservan.", "Restablecer", function (ok) {
        if (!ok) return; NBStore.resetDesktop(false); applyPrefs(); chooseProfile(); refreshApp("settings"); notify("Escritorio restablecido.");
      });
    }));
    body.appendChild(row);
    body.appendChild(el("p", "nb-dim", "Perfil activo: " + profile.nombre + ". Ventanas máximas: " + NBWM.limit() + ". Páginas activas a la vez: " + liveLimit() + ". Presupuesto de memoria: " + profile.presupuesto_mib + " MiB."));
  };

  renderers.privacy = function (body) {
    body.textContent = "";
    [
      ["Qué guarda NotBrowser en este equipo", "Preferencias, marcadores, historial (solo si está activado y nunca de ventanas privadas) y el registro de descargas, en el almacenamiento privado de la app. Nada de eso se envía a USBTV."],
      ["Cuenta de Google", "La contraseña se escribe solo en la página oficial de Google. NotBrowser guarda los tokens cifrados con el almacén de claves de Android, fuera del escritorio web, y nunca en registros ni direcciones. Permisos pedidos: drive.file, correo y perfil básico."],
      ["Sitios web", "Cada página se abre en una vista aislada del motor WebView de Android, sin acceso a las funciones internas de NotBrowser, sin acceso a archivos locales y con verificación TLS normal: un certificado inválido detiene la carga."],
      ["Ventanas privadas", "No guardan historial ni caché. El motor WebView de Android comparte cookies entre todas las ventanas: al cerrar la última ventana privada NotBrowser borra cookies, caché y almacenamiento de sitios de todas las ventanas."],
      ["Descargas", "Solo con su permiso, con límite por perfil y en el lugar que usted elija con el selector de Android. Nunca se abren ni ejecutan solas."],
      ["Servicios externos", "Solo los sitios que usted abre, el buscador que elija (por defecto DuckDuckGo) y, si conecta MI PC, accounts.google.com, oauth2.googleapis.com y www.googleapis.com."],
      ["Diagnóstico", "El registro técnico oculta tokens, códigos y correos. Las exportaciones públicas nunca incluyen cuentas, historial ni archivos."],
      ["Control", "Flechas: moverse · OK: abrir · Atrás: cerrar o volver · Menú o botón azul: cambiar de ventana. Teclado físico: Ctrl+L dirección, Ctrl+T ventana nueva, Ctrl+W cerrar, Ctrl+D marcador, Alt+← y Alt+→ atrás y adelante, F5 recargar, Ctrl+Tab cambiar de ventana."]
    ].forEach(function (s) { body.appendChild(el("h3", null, s[0])); body.appendChild(el("p", null, s[1])); });
  };

  renderers.wasm = function (body) {
    body.textContent = "";
    var allowed = profile && profile.wasm === "evaluacion" && !lightMode();
    body.appendChild(el("p", null, "Laboratorio de emulación WebAssembly (v86). Sistema invitado: «USBTV demo de arranque», un programa propio de 512 bytes en modo real x86. No es Windows ni un sistema de uso general."));
    if (!allowed) {
      body.appendChild(el("p", "nb-strong", "No disponible en el perfil «" + (profile ? profile.nombre : "?") + "»" + (lightMode() ? " con modo liviano" : "") + "."));
      body.appendChild(el("p", "nb-dim", "La emulación se habilita solo en perfiles donde se probó soporte, imagen legal, aislamiento y memoria (sección 142)."));
      return;
    }
    var frameBox = el("div", "nb-wasm-box");
    var run = btn("Iniciar emulación", "nb-primary", function () {
      if (frameBox.firstChild) return;
      var f = el("iframe"); f.src = "wasm/wasm.html?mem=" + (profile.wasm_mem_mib || 32); f.title = "Emulación v86"; f.setAttribute("sandbox", "allow-scripts allow-same-origin");
      frameBox.appendChild(f); stop.disabled = false; run.disabled = true; log("wasm: emulacion iniciada");
    }, { "data-nb-autofocus": "" });
    var stop = btn("Detener emulación", null, function () {
      frameBox.textContent = ""; stop.disabled = true; run.disabled = false; notify("Emulación detenida: memoria liberada."); log("wasm: emulacion detenida");
    });
    stop.disabled = true;
    var row = el("div", "nb-row"); row.appendChild(run); row.appendChild(stop);
    body.appendChild(row); body.appendChild(frameBox);
  };

  // ------------------------------------------------------------------ red y memoria (RF131, RF132)
  function setOnline(v) {
    if (v === online) return;
    online = v;
    var b = $("#nb-offline"); b.hidden = online;
    $("#nb-net").textContent = online ? "En línea" : "Sin conexión";
    if (!online) notify("Sin conexión. Siguen disponibles marcadores, historial, descargas guardadas y configuración.", "error");
    else notify("Conexión recuperada.");
    log("red: " + (online ? "en linea" : "sin conexion"));
  }

  function onMemory(e) {
    // e.level: "normal" | "moderado" | "critico"; e.pss_mib: memoria de la app
    var budget = profile ? profile.presupuesto_mib : 200;
    var level = e.level || (e.pss_mib >= budget ? "critico" : e.pss_mib >= budget * 0.8 ? "moderado" : "normal");
    $("#nb-mem").textContent = e.pss_mib ? "Memoria " + Math.round(e.pss_mib) + "/" + budget + " MiB" : "";
    if (level === "normal") return;
    var act = NBWM.active();
    var victims = Object.keys(browsers).map(function (id) { return browsers[id]; }).filter(function (b) { return b.opened && !b.suspended && (level === "critico" || !act || b.id !== act.id); });
    if (level === "moderado") victims = victims.filter(function (b) { return !act || b.id !== act.id; });
    victims.forEach(function (b) { suspend(b, level === "critico" ? "Memoria agotada: la página se cerró para proteger el sistema." : "Memoria alta: la página en segundo plano se suspendió."); });
    if (victims.length) notify((level === "critico" ? "Memoria crítica: " : "Memoria alta: ") + victims.length + " página(s) suspendida(s). Puede reanudarlas cuando quiera.", "error");
    var wasmWin = NBWM.list().filter(function (w) { return w.app === "wasm"; })[0];
    if (wasmWin && level === "critico") { var fb = wasmWin.body.querySelector(".nb-wasm-box"); if (fb && fb.firstChild) { fb.textContent = ""; notify("Emulación Wasm detenida por memoria."); } }
    log("memoria " + level + " pss=" + e.pss_mib + " presupuesto=" + budget + " suspendidas=" + victims.length);
  }

  // ------------------------------------------------------------------ teclado y control remoto
  function remoteKey(k) {
    if (k === "back") return goBack();
    if (k === "menu" || k === "blue") { if (NBKeyboard.isOpen()) return; var id = NBWM.cycle(); if (!id) notify("No hay ventanas abiertas."); return; }
    if (k === "focus-desktop") { var a = NBWM.active(); if (a) NBWM.focus(a.id); else NBFocus.ensure(); }
  }
  function goBack() {
    if (NBKeyboard.isOpen()) { NBKeyboard.cancel(); return; }
    var modals = document.querySelectorAll(".nb-modal:not([hidden])");
    if (modals.length) { var m = modals[modals.length - 1]; if (m._nbClose) m._nbClose(); return; }
    var a = NBWM.active(), icons = document.getElementById("nb-icons");
    if (icons.contains(document.activeElement) && !NBWM.list().length) { if (host.exit) host.exit(); return; }
    NBFocus.first(icons);
  }

  function onKey(e) {
    var t = e.target, typing = t && (t.tagName === "INPUT" && t.type === "text");
    var a = NBWM.active(), b = a && browsers[a.id];
    if (e.ctrlKey || e.altKey || e.key === "F5") {
      var k = e.key.toLowerCase(), handled = true;
      if (e.ctrlKey && k === "l") { if (b) b.input.focus(); else openBrowser(); }
      else if (e.ctrlKey && k === "t") openBrowser();
      else if (e.ctrlKey && k === "w") { if (a) NBWM.close(a.id); }
      else if (e.ctrlKey && k === "d") { if (b) b.star.click(); }
      else if (e.ctrlKey && k === "h") singleton("history", "Historial", renderers.history);
      else if (e.ctrlKey && k === "m") { if (a) NBWM.minimize(a.id); }
      else if (e.ctrlKey && e.key === "Tab") NBWM.cycle();
      else if (e.altKey && e.key === "ArrowLeft") { if (b) b.back.click(); }
      else if (e.altKey && e.key === "ArrowRight") { if (b) b.fwd.click(); }
      else if (e.key === "F5") { if (b) b.reload.click(); }
      else handled = false;
      if (handled) { e.preventDefault(); return; }
    }
    switch (e.key) {
    case "ArrowLeft": case "ArrowRight":
      if (typing && t.value) return; // mover el cursor dentro del texto
      // falls through
    case "ArrowUp": case "ArrowDown":
      e.preventDefault(); NBFocus.move(e.key.slice(5).toLowerCase()); return;
    case "Escape": case "BrowserBack": case "GoBack":
      e.preventDefault(); goBack(); return;
    case "ContextMenu": case "F2": case "ColorF3Blue":
      e.preventDefault(); remoteKey("menu"); return;
    case "Enter":
      if (typing && !t.value && t.classList.contains("nb-url")) { e.preventDefault(); NBKeyboard.open(t, function (ok) { if (ok) t.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter", bubbles: true })); }); }
      return;
    }
  }

  // ------------------------------------------------------------------ arranque
  function applyPrefs() {
    var p = NBStore.prefs();
    document.documentElement.style.setProperty("--nb-scale", p.scale);
    document.documentElement.setAttribute("data-theme", p.theme);
    setTimeout(NBWM.relayout, 0);
  }

  function clock() {
    var c = $("#nb-clock"), d = new Date();
    c.textContent = d.toLocaleTimeString("es-CL", { hour: "2-digit", minute: "2-digit" });
    c.setAttribute("datetime", d.toISOString());
    c.title = d.toLocaleDateString("es-CL", { weekday: "long", day: "numeric", month: "long" });
  }

  var APPS = {
    mipc: openMiPC,
    browser: function () { openBrowser(); },
    private: function () { openBrowser(null, true); },
    bookmarks: function () { singleton("bookmarks", "Marcadores", renderers.bookmarks); },
    history: function () { singleton("history", "Historial", renderers.history); },
    downloads: function () { singleton("downloads", "Descargas", renderers.downloads); },
    files: function () { singleton("files", "Archivos locales", renderers.files); },
    settings: function () { singleton("settings", "Configuración", renderers.settings); },
    privacy: function () { singleton("privacy", "Privacidad", renderers.privacy); },
    wasm: function () { singleton("wasm", "Laboratorio Wasm", renderers.wasm); }
  };

  function boot(profilesJson) {
    host = NBHostFactory();
    info = host.info() || {};
    profiles = profilesJson;
    NBWM.init($("#nb-area"), $("#nb-tasks"), {
      change: function () {},
      limit: function (n) { notify("Este perfil permite " + n + " ventana(s) a la vez. Cierre una para abrir otra.", "error"); }
    });
    applyPrefs(); chooseProfile();
    Array.prototype.forEach.call(document.querySelectorAll("#nb-icons [data-app]"), function (b) {
      b.addEventListener("click", function () { var f = APPS[b.getAttribute("data-app")]; if (f) f(); });
    });
    document.addEventListener("keydown", onKey);
    root.addEventListener("online", function () { setOnline(true); });
    root.addEventListener("offline", function () { setOnline(false); });
    online = root.navigator.onLine !== false; $("#nb-net").textContent = online ? "En línea" : "Sin conexión"; $("#nb-offline").hidden = online;
    clock(); setInterval(clock, 15000);
    setInterval(function () { var m = host.memory(); if (m && m.pss_mib) onMemory({ pss_mib: m.pss_mib }); }, 10000);
    $("#nb-engine").textContent = host.kind === "android" ? "WebView " + (info.engine_version || "") : "Vista previa web";
    NBFocus.first($("#nb-icons"));
    document.documentElement.setAttribute("data-ready", "1");
    log("escritorio listo perfil=" + profile.id + " host=" + host.kind + " ram_mib=" + (info.total_mib || "?"));
  }

  root.NB = {
    onNative: onNative, confirm: confirmDialog, notify: notify, openBrowser: openBrowser, apps: APPS,
    state: function () { return { profile: profile, drive: { state: drive.state, account: drive.account }, online: online, windows: NBWM.list().map(function (w) { return { id: w.id, app: w.app, state: w.state, active: w.active, title: w.title }; }), browsers: Object.keys(browsers).map(function (id) { var b = browsers[id]; return { id: id, url: b.url, opened: b.opened, suspended: b.suspended, visible: b.visible, private: b.private }; }) }; },
    remoteKey: remoteKey
  };

  document.addEventListener("DOMContentLoaded", function () {
    fetch("profiles.json").then(function (r) { return r.json(); }).catch(function () { return null; }).then(boot);
  });
})(window);
