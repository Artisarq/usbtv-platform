/* Anfitrión simulado para probar el escritorio fuera de Android.
 * Imita el contrato de NotBrowserNative (js/host.js) y registra cada llamada en window.__nbCalls.
 * Lo que se prueba con esto es la lógica del escritorio; NO acredita el comportamiento del WebView real. */
(function () {
  var calls = window.__nbCalls = [];
  var surfaces = {};
  var cfg = window.__nbFakeCfg || {};
  function emit(e) { setTimeout(function () { window.NB.onNative(e); }, 5); }
  function rec(name, args) { calls.push({ fn: name, args: Array.prototype.slice.call(args) }); }
  var driveState = cfg.drive || "disconnected";
  window.NB_TEST_HOST = {
    kind: "android",
    info: function () { rec("info", arguments); return { platform: "android", engine_version: "fake", android: "12", total_mib: cfg.total_mib || 4096, low_ram: false, profile_hint: cfg.profile_hint || null }; },
    surfaceOpen: function (id, url, rect, priv) {
      rec("surfaceOpen", arguments);
      var s = surfaces[id] || (surfaces[id] = { hist: [], i: -1 });
      s.hist = s.hist.slice(0, s.i + 1); s.hist.push(url); s.i = s.hist.length - 1;
      var title = "Título de " + url.replace(/^https?:\/\//, "").split("/")[0];
      emit({ type: "nav", id: id, url: url, title: title, canBack: s.i > 0, canForward: false, loading: true });
      if (/fallo\.invalid/.test(url)) emit({ type: "error", id: id, url: url, description: "net::ERR_NAME_NOT_RESOLVED" });
      else emit({ type: "nav", id: id, url: url, title: title, canBack: s.i > 0, canForward: false, loading: false });
      if (/descarga/.test(url)) emit({ type: "download-request", id: "d1", url: url, name: "archivo.zip", mime: "application/zip", bytes: cfg.dlBytes || 2048 });
    },
    surfaceBounds: function () { rec("surfaceBounds", arguments); },
    surfaceVisible: function () { rec("surfaceVisible", arguments); },
    surfaceClose: function (id) { rec("surfaceClose", arguments); delete surfaces[id]; },
    surfaceBack: function (id) { rec("surfaceBack", arguments); var s = surfaces[id]; if (s && s.i > 0) { s.i--; emit({ type: "nav", id: id, url: s.hist[s.i], title: "Atrás", canBack: s.i > 0, canForward: true, loading: false }); } },
    surfaceForward: function (id) { rec("surfaceForward", arguments); var s = surfaces[id]; if (s && s.i < s.hist.length - 1) { s.i++; emit({ type: "nav", id: id, url: s.hist[s.i], title: "Adelante", canBack: true, canForward: s.i < s.hist.length - 1, loading: false }); } },
    surfaceReload: function () { rec("surfaceReload", arguments); },
    surfaceFocus: function () { rec("surfaceFocus", arguments); },
    surfaceSuspend: function () { rec("surfaceSuspend", arguments); },
    driveStatus: function () { rec("driveStatus", arguments); emit(driveState === "connected" ? { type: "drive", state: "connected", account: "prueba@example.com" } : driveState === "no-config" ? { type: "drive", state: "no-config", mode: "enlace", reason: "Falta notbrowser-oauth.json" } : { type: "drive", state: "disconnected" }); },
    driveConnect: function () { rec("driveConnect", arguments); emit({ type: "drive", state: "pending", device: { user_code: "ABCD-EFGH", verification_url: "https://www.google.com/device", expires_in: 1800 } }); },
    driveCancel: function () { rec("driveCancel", arguments); emit({ type: "drive", state: "disconnected", device: null }); },
    driveDisconnect: function () { rec("driveDisconnect", arguments); driveState = "disconnected"; emit({ type: "drive", state: "disconnected", account: null, files: [] }); },
    driveList: function (q) { rec("driveList", arguments); var files = [{ id: "f1", name: "notas.txt", mimeType: "text/plain", modifiedTime: "2026-12-01T10:00:00Z" }, { id: "f2", name: "foto.png", mimeType: "image/png", modifiedTime: "2026-12-02T10:00:00Z" }];
      emit({ type: "drive", state: "connected", account: "prueba@example.com", files: files.filter(function (f) { return !q || f.name.indexOf(q) >= 0; }), query: q, next: null }); },
    driveOpen: function (id) { rec("driveOpen", arguments); emit({ type: "drive", state: "connected", preview: { name: "notas.txt", text: "contenido de prueba" } }); },
    openExternal: function () { rec("openExternal", arguments); },
    pickLocalFile: function () { rec("pickLocalFile", arguments); emit({ type: "local-file", name: "video.mp4", mime: "video/mp4", bytes: 1048576, ref: "content://x/1" }); },
    openLocal: function () { rec("openLocal", arguments); },
    downloadAccept: function (id) { rec("downloadAccept", arguments); emit({ type: "download", id: id, status: "descargando", bytes: 100, name: "archivo.zip" }); },
    downloadReject: function () { rec("downloadReject", arguments); },
    downloadCancel: function (id) { rec("downloadCancel", arguments); emit({ type: "download", id: id, status: "cancelada", bytes: 0, name: "archivo.zip", local_ref: null }); },
    importOAuthConfig: function () { rec("importOAuthConfig", arguments); },
    memory: function () { rec("memory", arguments); return cfg.pss ? { pss_mib: cfg.pss } : null; },
    clearBrowsingData: function () { rec("clearBrowsingData", arguments); return true; },
    log: function (m) { rec("log", arguments); }
  };
})();
