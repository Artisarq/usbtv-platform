/* NotBrowser · validación de direcciones y búsqueda web (RF108, RF109).
 * Sin dependencias: se carga en el escritorio y se prueba con Node (tests/notbrowser/test_url.mjs). */
(function (root) {
  "use strict";

  var ENGINES = {
    duckduckgo: { label: "DuckDuckGo", template: "https://duckduckgo.com/?q={q}" },
    google: { label: "Google", template: "https://www.google.com/search?q={q}" },
    bing: { label: "Bing", template: "https://www.bing.com/search?q={q}" },
    startpage: { label: "Startpage", template: "https://www.startpage.com/do/search?query={q}" }
  };

  // Esquemas que NotBrowser abre en su superficie de navegación. Todo lo demás se rechaza:
  // file:, content:, javascript:, data:, intent:, chrome:, about: (salvo about:blank) y similares.
  var ALLOWED = { "https:": true, "http:": true };

  function looksLikeHost(s) {
    if (/\s/.test(s)) return false;
    if (/^localhost(:\d+)?(\/|$)/i.test(s)) return true;
    if (/^\d{1,3}(\.\d{1,3}){3}(:\d+)?(\/|$)/.test(s)) return true;
    if (/^\[[0-9a-f:]+\](:\d+)?(\/|$)/i.test(s)) return true;
    // dominio con al menos un punto y un TLD de 2+ letras
    return /^([a-z0-9-]+\.)+[a-z]{2,}(:\d+)?(\/.*)?$/i.test(s.split(/[?#]/)[0]);
  }

  function searchUrl(text, engine) {
    var e = ENGINES[engine] || ENGINES.duckduckgo;
    return e.template.replace("{q}", encodeURIComponent(text.trim()).replace(/%20/g, "+"));
  }

  /** Clasifica lo escrito en la barra.
   * Devuelve {kind:"url", url, secure} | {kind:"search", url, query} | {kind:"blocked", reason} | {kind:"empty"} */
  function classify(input, engine) {
    var s = String(input == null ? "" : input).trim();
    if (!s) return { kind: "empty" };
    var m = /^([a-z][a-z0-9+.-]*):/i.exec(s);
    if (m) {
      var scheme = m[1].toLowerCase() + ":";
      if (scheme === "http:" || scheme === "https:") {
        var u;
        try { u = new URL(s); } catch (err) { return { kind: "blocked", reason: "Dirección no válida" }; }
        if (!u.hostname) return { kind: "blocked", reason: "La dirección no tiene servidor" };
        if (u.username || u.password) return { kind: "blocked", reason: "No se aceptan usuario ni contraseña dentro de la dirección" };
        return { kind: "url", url: u.href, secure: u.protocol === "https:" };
      }
      // "ejemplo.cl:8080/x" parece esquema pero es host:puerto
      if (!/^\d+/.test(s.slice(m[0].length)) || !looksLikeHost(s)) {
        if (!ALLOWED[scheme]) return { kind: "blocked", reason: "NotBrowser no abre direcciones " + scheme + " por seguridad" };
      }
    }
    if (looksLikeHost(s)) {
      var local = /^(localhost|127\.|10\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.)/i.test(s);
      // sin esquema se usa HTTPS; solo las direcciones de red local se prueban por HTTP
      var url = (local ? "http://" : "https://") + s;
      try { url = new URL(url).href; } catch (err) { return { kind: "blocked", reason: "Dirección no válida" }; }
      return { kind: "url", url: url, secure: !local };
    }
    return { kind: "search", url: searchUrl(s, engine), query: s };
  }

  function displayHost(url) {
    try { return new URL(url).host; } catch (e) { return url; }
  }

  var api = { classify: classify, searchUrl: searchUrl, ENGINES: ENGINES, displayHost: displayHost };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.NBUrl = api;
})(typeof window !== "undefined" ? window : globalThis);
