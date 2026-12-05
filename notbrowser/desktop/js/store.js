/* NotBrowser · almacenamiento local del escritorio (sección 143).
 * Solo datos no sensibles: preferencias, marcadores, historial optativo, estado de ventanas y registro de descargas.
 * Los tokens OAuth NUNCA pasan por aquí: viven cifrados en el lado Android (TokenVault, Android Keystore). */
(function (root) {
  "use strict";
  var PREFIX = "nb.v1.";
  var mem = {}; // respaldo si localStorage no está disponible (WebView sin DOM storage)

  function backend() {
    try { var k = PREFIX + "probe"; root.localStorage.setItem(k, "1"); root.localStorage.removeItem(k); return root.localStorage; }
    catch (e) { return { getItem: function (k) { return k in mem ? mem[k] : null; }, setItem: function (k, v) { mem[k] = String(v); }, removeItem: function (k) { delete mem[k]; } }; }
  }
  var ls = backend();

  function read(name, dflt) {
    try { var v = ls.getItem(PREFIX + name); return v == null ? dflt : JSON.parse(v); } catch (e) { return dflt; }
  }
  function write(name, value) { ls.setItem(PREFIX + name, JSON.stringify(value)); }
  function uid(p) { return p + "-" + Date.now().toString(36) + "-" + Math.random().toString(36).slice(2, 8); }

  var DEFAULT_PREF = { id: "default", profile_id: "auto", scale: 1, theme: "pared", history_enabled: true, engine: "duckduckgo", light_mode: false };

  var Store = {
    // desktop_preference(id, profile_id, scale, theme, history_enabled) + motor de búsqueda y modo liviano
    prefs: function () { var p = read("desktop_preference", null); var out = {}; for (var k in DEFAULT_PREF) out[k] = DEFAULT_PREF[k]; if (p) for (var j in p) out[j] = p[j]; return out; },
    setPref: function (key, value) { var p = Store.prefs(); p[key] = value; write("desktop_preference", p); return p; },

    // bookmark(id, title, url, created_at)
    bookmarks: function () { return read("bookmark", []); },
    addBookmark: function (title, url) {
      var list = Store.bookmarks();
      for (var i = 0; i < list.length; i++) if (list[i].url === url) return list[i];
      var b = { id: uid("bm"), title: String(title || url).slice(0, 200), url: url, created_at: new Date().toISOString() };
      list.push(b); write("bookmark", list); return b;
    },
    removeBookmark: function (id) { var list = Store.bookmarks().filter(function (b) { return b.id !== id; }); write("bookmark", list); return list; },

    // historial optativo: solo si history_enabled y la ventana no es privada
    history: function () { return read("history", []); },
    addVisit: function (url, title, isPrivate) {
      if (isPrivate || !Store.prefs().history_enabled) return false;
      var h = Store.history(); h.unshift({ id: uid("hv"), url: url, title: String(title || "").slice(0, 200), at: new Date().toISOString() });
      if (h.length > 500) h.length = 500;
      write("history", h); return true;
    },
    removeVisits: function (ids) { var set = {}; ids.forEach(function (i) { set[i] = 1; }); var h = Store.history().filter(function (v) { return !set[v.id]; }); write("history", h); return h; },
    clearHistory: function () { ls.removeItem(PREFIX + "history"); return Store.history().length === 0; },

    // window_state(id, session_id, bounds, state)
    windowStates: function () { return read("window_state", []); },
    saveWindowStates: function (list) { write("window_state", list); },

    // download(id, status, bytes, local_ref) + nombre para mostrar
    downloads: function () { return read("download", []); },
    upsertDownload: function (d) {
      var list = Store.downloads(), found = false;
      for (var i = 0; i < list.length; i++) if (list[i].id === d.id) { for (var k in d) list[i][k] = d[k]; found = true; }
      if (!found) list.unshift({ id: d.id, status: d.status, bytes: d.bytes || 0, local_ref: d.local_ref || null, name: d.name || "" });
      write("download", list); return list;
    },

    /** RF136: restablece preferencias y disposición de ventanas. No toca Drive (que vive en Google) ni la cuenta conectada. */
    resetDesktop: function (alsoPersonal) {
      ls.removeItem(PREFIX + "desktop_preference"); ls.removeItem(PREFIX + "window_state");
      if (alsoPersonal) { ls.removeItem(PREFIX + "bookmark"); ls.removeItem(PREFIX + "history"); ls.removeItem(PREFIX + "download"); }
    },

    /** Exportación pública/diagnóstico: nunca incluye cuentas, historial, marcadores ni archivos (sección 143). */
    exportPublic: function () {
      var p = Store.prefs();
      return { profile_id: p.profile_id, scale: p.scale, theme: p.theme, history_enabled: p.history_enabled, light_mode: p.light_mode,
               counts: { bookmarks: Store.bookmarks().length, windows: Store.windowStates().length } };
    },
    _uid: uid
  };
  root.NBStore = Store;
})(window);
