/* NotBrowser · adaptador del anfitrión.
 * En USBTV OS el escritorio corre dentro de la app Android win.usbtv.notbrowser, que expone el puente
 * window.NotBrowserNative SOLO a esta página local (las páginas externas nunca lo reciben).
 * Fuera de Android (vista previa en un navegador de escritorio) se usa WebHost: abre los sitios en una pestaña
 * aparte y declara que MI PC no tiene integración API. Las pruebas automáticas inyectan window.NB_TEST_HOST.
 *
 * Contrato (todas las llamadas son asíncronas; las respuestas llegan como eventos a NB.onNative):
 *   info() -> {platform, engine, android, total_mib, low_ram, profile_hint}
 *   surfaceOpen(id, url, rect, private) · surfaceBounds(id, rect) · surfaceVisible(id, bool) · surfaceClose(id)
 *   surfaceBack(id) · surfaceForward(id) · surfaceReload(id) · surfaceFocus(id) · surfaceSuspend(id)
 *   driveStatus() · driveConnect() · driveCancel() · driveDisconnect() · driveList(query, pageToken) · driveOpen(fileId)
 *   openExternal(url) · pickLocalFile() · openLocal(ref) · downloadAccept(id) · downloadReject(id) · downloadCancel(id)
 *   importOAuthConfig() · memory() · log(msg)
 * Eventos nativos: {type:"nav"|"title"|"progress"|"error"|"download-request"|"download"|"drive"|"local-file"|"memory"|"network"|"remote-key"|"surface-focus"|"external"} */
(function (root) {
  "use strict";

  function AndroidHost(n) {
    var call = function (name) {
      var args = Array.prototype.slice.call(arguments, 1).map(function (a) { return typeof a === "object" && a !== null ? JSON.stringify(a) : a; });
      try { var r = n[name].apply(n, args); return r == null ? null : (typeof r === "string" && /^[\[{]/.test(r) ? JSON.parse(r) : r); }
      catch (e) { if (root.console) console.warn("NotBrowserNative." + name, e); return null; }
    };
    return {
      kind: "android",
      info: function () { return call("info"); },
      surfaceOpen: function (id, url, rect, priv) { return call("surfaceOpen", id, url, rect, !!priv); },
      surfaceBounds: function (id, rect) { return call("surfaceBounds", id, rect); },
      surfaceVisible: function (id, v) { return call("surfaceVisible", id, !!v); },
      surfaceClose: function (id) { return call("surfaceClose", id); },
      surfaceBack: function (id) { return call("surfaceBack", id); },
      surfaceForward: function (id) { return call("surfaceForward", id); },
      surfaceReload: function (id) { return call("surfaceReload", id); },
      surfaceFocus: function (id) { return call("surfaceFocus", id); },
      surfaceSuspend: function (id) { return call("surfaceSuspend", id); },
      driveStatus: function () { return call("driveStatus"); },
      driveConnect: function () { return call("driveConnect"); },
      driveCancel: function () { return call("driveCancel"); },
      driveDisconnect: function () { return call("driveDisconnect"); },
      driveList: function (q, page) { return call("driveList", q || "", page || ""); },
      driveOpen: function (fileId) { return call("driveOpen", fileId); },
      openExternal: function (url) { return call("openExternal", url); },
      pickLocalFile: function () { return call("pickLocalFile"); },
      openLocal: function (ref) { return call("openLocal", ref); },
      downloadAccept: function (id, maxMib) { return call("downloadAccept2", id, maxMib || 512); },
      downloadReject: function (id) { return call("downloadReject", id); },
      downloadCancel: function (id) { return call("downloadCancel", id); },
      importOAuthConfig: function () { return call("importOAuthConfig"); },
      memory: function () { return call("memory"); },
      clearBrowsingData: function () { return call("clearBrowsingData"); },
      exit: function () { return call("exit"); },
      log: function (m) { return call("log", String(m)); }
    };
  }

  /** Vista previa fuera de Android: no hay superficie nativa. No se usan iframes para navegar (sección 138). */
  function WebHost() {
    var tabs = {};
    function emit(e) { setTimeout(function () { root.NB && root.NB.onNative(e); }, 0); }
    return {
      kind: "web",
      info: function () {
        var mem = (root.navigator && root.navigator.deviceMemory) ? root.navigator.deviceMemory * 1024 : 4096;
        return { platform: "web", engine: root.navigator ? root.navigator.userAgent : "?", android: null, total_mib: mem, low_ram: false, profile_hint: null };
      },
      surfaceOpen: function (id, url) {
        var w = root.open(url, "_blank", "noopener,noreferrer");
        tabs[id] = url;
        emit({ type: "external", id: id, url: url, opened: !!w || true });
        emit({ type: "nav", id: id, url: url, title: url, canBack: false, canForward: false, loading: false });
      },
      surfaceBounds: function () {}, surfaceVisible: function () {}, surfaceFocus: function () {}, surfaceSuspend: function () {},
      surfaceClose: function (id) { delete tabs[id]; },
      surfaceBack: function () {}, surfaceForward: function () {},
      surfaceReload: function (id) { if (tabs[id]) root.open(tabs[id], "_blank", "noopener,noreferrer"); },
      driveStatus: function () { emit({ type: "drive", state: "no-config", mode: "enlace", reason: "Vista previa web: sin integración API con Google." }); },
      driveConnect: function () { emit({ type: "drive", state: "no-config", mode: "enlace", reason: "Vista previa web: sin integración API con Google." }); },
      driveCancel: function () { emit({ type: "drive", state: "disconnected", mode: "enlace" }); },
      driveDisconnect: function () { emit({ type: "drive", state: "disconnected", mode: "enlace" }); },
      driveList: function () { emit({ type: "drive", state: "no-config", mode: "enlace" }); },
      driveOpen: function () {},
      openExternal: function (url) { root.open(url, "_blank", "noopener,noreferrer"); emit({ type: "external", url: url, opened: true }); },
      pickLocalFile: function () { emit({ type: "local-file", error: "El selector de archivos de Android solo existe en USBTV OS." }); },
      openLocal: function () {},
      downloadAccept: function () {}, downloadReject: function () {}, downloadCancel: function () {},
      importOAuthConfig: function () { emit({ type: "drive", state: "no-config", mode: "enlace" }); },
      memory: function () { return null; },
      clearBrowsingData: function () { return true; },
      exit: function () {},
      log: function (m) { if (root.console) console.log("[NotBrowser]", m); }
    };
  }

  root.NBHostFactory = function () {
    if (root.NB_TEST_HOST) return root.NB_TEST_HOST;
    if (root.NotBrowserNative) return AndroidHost(root.NotBrowserNative);
    return WebHost();
  };
})(window);
