/* ReSmart TV - aplicacion web para Samsung Tizen (ES5, sin dependencias).
   Navegacion solo con el control remoto: flechas, OK, Volver, numeros, CH+/CH-.
   El volumen lo maneja el propio TV (no se registran las teclas de volumen). */
(function () {
  'use strict';
  var VERSION = '0.5.0'; /* se reemplaza por app_version de config.json */
  var K = { LEFT: 37, UP: 38, RIGHT: 39, DOWN: 40, OK: 13, BACK: 10009, BACK_LAB: 27, BACKSPACE: 8, BACK_LG: 461,
            CH_UP: 427, CH_DOWN: 428, RED: 403 };
  var COLS = 4;
  var CATS = [
    { id: 'todos', name: 'Todos' }, { id: 'favoritos', name: 'Favoritos' },
    { id: 'nacional', name: 'Nacionales' }, { id: 'regional', name: 'Regionales' },
    { id: 'educativo', name: 'Educativos y culturales' }, { id: 'institucional', name: 'Institucionales' },
    { id: 'noticias', name: 'Noticias' }, { id: 'internacional', name: 'Internacionales' },
    { id: 'radio', name: 'Radio' }, { id: 'otros', name: 'Otros' }, { id: 'diag', name: 'Diagnóstico' }
  ];
  // Mismas reglas que iptv/resmart_iptv/classify.py
  var KNOWN = { tvn: 'nacional', tvnchile: 'nacional', mega: 'nacional', megatv: 'nacional', chilevision: 'nacional',
    chv: 'nacional', canal13: 'nacional', t13: 'nacional', lared: 'nacional', tvplus: 'nacional',
    tvsenado: 'institucional', senadotv: 'institucional', camaratv: 'institucional', canaldelacamara: 'institucional',
    cdtv: 'institucional', ntv: 'educativo', uctv: 'educativo', ucvtv: 'educativo', ucv: 'educativo',
    ntvchile: 'educativo', tvneducativa: 'educativo', uchiletv: 'educativo',
    '24horas': 'noticias', canal24horas: 'noticias', cnnchile: 'noticias' };
  var GROUP_RULES = [['radio', ['radio', 'fm', 'am ']], ['regional', ['regional', 'region', 'local']],
    ['educativo', ['educa', 'cultur', 'universit', 'infantil']], ['institucional', ['institucional', 'gobierno', 'senado', 'camara']],
    ['noticias', ['noticia', 'news']], ['nacional', ['nacional', 'abierta', 'chile']],
    ['internacional', ['internacional', 'international', 'mundo', 'world']]];

  var S = { channels: [], view: [], cat: 0, focus: 'menu', idx: 0, screen: 'home', playing: -1,
            retries: 0, altTried: {}, numBuf: '', numTimer: null, overlayTimer: null, overlayBtn: 0,
            stallTimer: null, lastPos: 0, log: [], sources: [], favorites: [], config: {} };

  function $(id) { return document.getElementById(id); }
  function store(k, v) { try { if (v === undefined) return JSON.parse(localStorage.getItem(k)); localStorage.setItem(k, JSON.stringify(v)); } catch (e) { return null; } }
  function log(msg) {
    var t = new Date(); S.log.unshift(('0' + t.getHours()).slice(-2) + ':' + ('0' + t.getMinutes()).slice(-2) + ':' + ('0' + t.getSeconds()).slice(-2) + ' ' + msg);
    if (S.log.length > 50) S.log.length = 50;
  }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }

  function classify(ch) {
    var k = RSM3U.normName(ch.name), g = (ch.group || '').toLowerCase(), i, j;
    if (KNOWN[k]) return KNOWN[k];
    for (i = 0; i < GROUP_RULES.length; i++)
      for (j = 0; j < GROUP_RULES[i][1].length; j++)
        if (g.indexOf(GROUP_RULES[i][1][j]) >= 0) return GROUP_RULES[i][0];
    return /radio/i.test(ch.name) ? 'radio' : 'otros';
  }

  /* Une listas: elimina URL repetidas y agrupa como fuentes alternativas los canales con el mismo nombre. */
  function merge(lists) {
    var byUrl = {}, byName = {}, out = [], i, j, c, key, nk;
    for (i = 0; i < lists.length; i++) for (j = 0; j < lists[i].length; j++) {
      c = lists[i][j];
      if (!c || !c.url || !RSM3U.validUrl(c.url)) continue;
      key = c.url.replace(/^(https?:\/\/)([^\/]+)/i, function (m, a, b) { return a.toLowerCase() + b.toLowerCase(); });
      if (byUrl[key]) continue;
      byUrl[key] = 1;
      nk = RSM3U.normName(c.name);
      if (nk && byName[nk]) { byName[nk].alts.push(c.url); continue; }
      c = { name: c.name, url: c.url, group: c.group || '', logo: c.logo || '', calidad: c.calidad || '', alts: [] };
      c.category = classify(c);
      if (nk) byName[nk] = c;
      out.push(c);
    }
    var order = ['nacional', 'regional', 'educativo', 'institucional', 'noticias', 'internacional', 'radio', 'otros'];
    out.sort(function (a, b) { return (order.indexOf(a.category) - order.indexOf(b.category)) || (a.name.toLowerCase() < b.name.toLowerCase() ? -1 : 1); });
    return out;
  }

  function xhr(url, cb, timeoutMs) {
    var r = new XMLHttpRequest(), done = false;
    r.open('GET', url, true); r.timeout = timeoutMs || 15000;
    r.onreadystatechange = function () {
      if (r.readyState === 4 && !done) { done = true; cb((r.status === 200 || (r.status === 0 && r.responseText)) ? null : ('http_' + r.status), r.responseText); }
    };
    r.ontimeout = function () { if (!done) { done = true; cb('timeout'); } };
    try { r.send(); } catch (e) { done = true; cb('excepcion_' + e); }
  }

  /* Carga: lista empaquetada -> cache local -> fuentes remotas (en segundo plano). */
  function loadData(done) {
    xhr('config.json', function (err, txt) {
      try { S.config = err ? {} : JSON.parse(txt); } catch (e) { S.config = {}; }
      if (S.config.app_version) VERSION = S.config.app_version;
      xhr('channels.json', function (err2, txt2) {
        var bundled = [];
        try { bundled = err2 ? [] : JSON.parse(txt2); } catch (e) { bundled = []; }
        if (!(bundled instanceof Array)) bundled = [];
        var cache = store('rs_cache') || {};
        S.bundled = bundled;
        S.channels = merge([cache.channels || [], bundled]);
        log('lista empaquetada: ' + bundled.length + ' canales; cache: ' + ((cache.channels || []).length));
        done();
        refreshRemote();
        refreshUpdate();
      });
    });
  }

  /* Listas remotas: SOLO las oficiales de usbtv.win (o el servidor indicado en config.json para pruebas),
     con firma Ed25519 del indice, SHA-256 por lista y respaldo de la ultima lista valida (js/usbtv-lists.js). */
  function refreshRemote() {
    var c = S.config, base = c.lists_base;
    if (!base || typeof USBTVLists === 'undefined') return;
    USBTVLists.refresh({ base: base, lists: c.lists || ['chile', 'internacional', 'noticias', 'cultura'], pubkeys: c.pubkeys || [] },
      xhr, store, function (r) {
        var flat = [];
        S.sources = [{ url: base + 'index.json', estado: r.indexState, canales: 0 }];
        for (var n in r.lists) {
          var p = r.lists[n].texto ? RSM3U.parse(r.lists[n].texto) : { channels: [], rejected: 0 };
          S.sources.push({ url: base + n + '.m3u', estado: r.lists[n].estado, canales: p.channels.length });
          flat = flat.concat(p.channels);
          log('lista ' + n + ': ' + r.lists[n].estado + ' (' + p.channels.length + ')');
        }
        log('indice usbtv: ' + r.indexState);
        store('rs_cache', { time: Date.now(), channels: flat.slice(0, 5000), sources: S.sources });
        S.channels = merge([flat, S.bundled || []]);
        if (S.screen === 'home') { buildView(); render(); }
      });
    if (!S.refreshTimer) S.refreshTimer = setInterval(refreshRemote, (c.refresh_hours || 6) * 3600 * 1000);
  }

  /* USBTV Update + Core (js/usbtv-update.js): solo informa en Diagnostico; nunca instala nada por su cuenta. */
  function refreshUpdate() {
    var c = S.config;
    if (typeof USBTVUpdate === 'undefined') return;
    S.platform = USBTVUpdate.detectarPlataforma(window);
    if (!c.update_url) { S.update = { estado: 'sin update_url en config.json', resultado: { accion: 'sin_datos' } }; return; }
    USBTVUpdate.comprobar({ base: c.update_url, pubkeys: c.pubkeys || [], version: VERSION, plataforma: S.platform, componente: 'usbtv-app-web' },
      xhr, store, function (r) {
        S.update = r;
        log('actualizaciones: ' + r.estado + ' -> ' + r.resultado.accion);
        if (S.screen === 'home' && CATS[S.cat].id === 'diag') render();
      });
  }

  function buildView() {
    var id = CATS[S.cat].id;
    if (id === 'todos') S.view = S.channels.slice();
    else if (id === 'favoritos') S.view = S.channels.filter(function (c) { return S.favorites.indexOf(c.url) >= 0; });
    else if (id === 'diag') S.view = [];
    else S.view = S.channels.filter(function (c) { return c.category === id; });
    if (S.idx >= S.view.length) S.idx = Math.max(0, S.view.length - 1);
  }

  function render() {
    var m = '', i;
    for (i = 0; i < CATS.length; i++)
      m += '<li class="' + (i === S.cat ? 'sel ' : '') + (S.focus === 'menu' && i === S.cat ? 'focus' : '') + '">' + esc(CATS[i].name) + '</li>';
    $('menu').innerHTML = m;
    $('help').style.display = CATS[S.cat].id === 'diag' ? 'none' : '';  /* el diagnostico usa toda la altura */
    if (CATS[S.cat].id === 'diag') { $('grid').innerHTML = diagHtml(); $('title').textContent = 'Diagnóstico'; return; }
    $('title').textContent = CATS[S.cat].name + ' (' + S.view.length + ')';
    if (!S.view.length) { $('grid').innerHTML = '<p class="empty">' + (CATS[S.cat].id === 'favoritos' ? 'Sin favoritos. En un canal, pulse OK y elija Favorito.' : 'No hay canales en esta categoría.') + '</p>'; return; }
    var start = Math.max(0, Math.floor(S.idx / COLS) * COLS - COLS), end = Math.min(S.view.length, start + COLS * 4), g = '';
    for (i = start; i < end; i++) {
      var c = S.view[i], fav = S.favorites.indexOf(c.url) >= 0;
      g += '<div class="card' + (S.focus === 'grid' && i === S.idx ? ' focus' : '') + '" data-i="' + i + '">' +
           '<span class="num">' + (i + 1) + '</span>' + (fav ? '<span class="fav">&#9733;</span>' : '') +
           '<span class="name">' + esc(c.name) + '</span><span class="grp">' + esc(c.group || c.category) + (c.calidad ? ' · ' + esc(c.calidad) : '') + '</span></div>';
    }
    $('grid').innerHTML = g;
  }

  function diagHtml() {
    var rows = [['Versión', VERSION], ['Reproductor', { avplay: 'Samsung AVPlay (Tizen)', orsay: 'Samsung INFOLINK (Orsay)', html5: 'HTML5 video' }[RSPlayer.mode()]],
      ['Agente de usuario', navigator.userAgent.slice(0, 90)], ['Canales cargados', S.channels.length],
      ['Favoritos', S.favorites.length], ['Pantalla', window.innerWidth + 'x' + window.innerHeight],
      ['Conexión (navigator.onLine)', String(navigator.onLine)],
      ['Plataforma (USBTV Core)', S.platform || 'sin detectar']];
    if (S.update) {
      var u = S.update.resultado || {};
      rows.push(['Actualización', (USBTVUpdate.TEXTO[u.accion] || u.accion) + (u.vigente ? ' (publicada: ' + u.vigente + ')' : '')]);
      rows.push(['Catálogo de actualizaciones', S.update.estado]);
    }
    var h = '<table class="diag">';
    rows.forEach(function (r) { h += '<tr><td>' + esc(r[0]) + '</td><td>' + esc(r[1]) + '</td></tr>'; });
    /* el indice va en su fila; las listas .m3u se resumen en una sola fila para que quepa en 720p */
    var resumen = [];
    S.sources.forEach(function (s) {
      if (/\.m3u$/.test(s.url)) resumen.push(s.url.replace(/^.*\//, '').replace(/\.m3u$/, '') + ' ' + s.canales + ' (' + s.estado + ')');
      else h += '<tr><td>Fuente</td><td>' + esc(s.url) + ' : ' + esc(s.estado) + ' (' + s.canales + ')</td></tr>';
    });
    if (resumen.length) h += '<tr><td>Listas</td><td>' + esc(resumen.join(' · ')) + '</td></tr>';
    h += '</table><pre id="log">' + esc(S.log.slice(0, 4).join('\n')) + '</pre>';
    return h;
  }

  /* ---------- reproduccion con reconexion ---------- */
  function play(i) {
    if (i < 0 || i >= S.view.length) return;
    S.playing = i; S.retries = 0; S.altTried = {}; S.screen = 'player';
    $('home').style.display = 'none'; $('player').style.display = 'block';
    start(S.view[i].url);
    showOverlay();
  }
  function start(url) {
    S.currentUrl = url; S.lastPos = -1;
    $('status').textContent = 'Conectando...';
    log('reproducir ' + S.view[S.playing].name);
    RSPlayer.play(url);
    clearInterval(S.stallTimer);
    S.stallTimer = setInterval(checkStall, 8000);
  }
  function checkStall() {
    var p = RSPlayer.position();
    if (RSPlayer.mode() === 'orsay' && p === 0) return; // sin OnCurrentPlayTime no se puede medir avance
    if (S.lastPos >= 0 && p === S.lastPos) onError('sin_avance_8s');
    S.lastPos = p;
  }
  function onPlaying() { S.retries = 0; $('status').textContent = ''; log('reproduciendo'); }
  function onError(why) {
    if (S.screen !== 'player') return;
    var ch = S.view[S.playing];
    log('error ' + why);
    if (S.retries < 2) {
      S.retries++;
      var wait = 2000 * S.retries;
      $('status').textContent = 'Reconectando (' + S.retries + '/2)...';
      clearInterval(S.stallTimer);
      setTimeout(function () { if (S.screen === 'player' && S.view[S.playing] === ch) start(S.currentUrl); }, wait);
      return;
    }
    var alt = null;
    S.altTried[S.currentUrl] = 1;
    [ch.url].concat(ch.alts).forEach(function (u) { if (!alt && !S.altTried[u]) alt = u; });
    if (alt) { S.retries = 0; $('status').textContent = 'Probando fuente alternativa...'; log('fuente alternativa'); start(alt); return; }
    clearInterval(S.stallTimer);
    RSPlayer.stop();
    $('status').textContent = 'Canal no disponible en este momento. Pulse Volver.';
  }
  function stopPlayer() {
    clearInterval(S.stallTimer); RSPlayer.stop(); S.screen = 'home';
    $('player').style.display = 'none'; $('home').style.display = 'block';
    S.focus = 'grid'; S.idx = S.playing; render();
  }
  function zap(d) { var n = (S.playing + d + S.view.length) % S.view.length; play(n); }

  function showOverlay() {
    var ch = S.view[S.playing], fav = S.favorites.indexOf(ch.url) >= 0;
    $('ov-name').textContent = (S.playing + 1) + '  ' + ch.name;
    $('ov-grp').textContent = ch.group || ch.category;
    $('btn-fav').textContent = fav ? 'Quitar de favoritos' : 'Agregar a favoritos';
    $('btn-fav').className = S.overlayBtn === 0 ? 'focus' : '';
    $('btn-alt').className = S.overlayBtn === 1 ? 'focus' : '';
    $('btn-alt').style.display = ch.alts.length ? 'inline-block' : 'none';
    $('overlay').style.display = 'block';
    clearTimeout(S.overlayTimer);
    S.overlayTimer = setTimeout(function () { $('overlay').style.display = 'none'; }, 6000);
  }
  function toggleFav(url) {
    var k = S.favorites.indexOf(url);
    if (k >= 0) S.favorites.splice(k, 1); else S.favorites.push(url);
    store('rs_favoritos', S.favorites);
  }

  /* ---------- teclado / control remoto ---------- */
  function number(d) {
    S.numBuf = (S.numBuf + d).slice(-4);
    $('numbox').textContent = S.numBuf; $('numbox').style.display = 'block';
    clearTimeout(S.numTimer);
    S.numTimer = setTimeout(function () {
      var n = parseInt(S.numBuf, 10) - 1; S.numBuf = ''; $('numbox').style.display = 'none';
      if (CATS[S.cat].id === 'diag') return;
      if (n >= 0 && n < S.view.length) { if (S.screen === 'player') RSPlayer.stop(); S.idx = n; play(n); }
    }, 1500);
  }

  /* Samsung Orsay (2010-2014): las teclas llegan con codigos propios. Se traducen usando Common.API.TVKeyValue
     (lo provee el firmware) y la tecla RETURN se bloquea con widgetAPI.blockNavigation para que no cierre la app.
     Fuente del uso: github.com/Samsung/TizenTVApps (common.js). Sin probar en TV. */
  var ORSAY = null;
  function initOrsay() {
    try {
      if (!(window.Common && Common.API && Common.API.Widget)) return;
      ORSAY = { widget: new Common.API.Widget(), tv: new Common.API.TVKeyValue(), map: {} };
      try { ORSAY.plugin = new Common.API.Plugin(); } catch (x) {}
      var t = ORSAY.tv, m = ORSAY.map, i;
      m[t.KEY_LEFT] = K.LEFT; m[t.KEY_RIGHT] = K.RIGHT; m[t.KEY_UP] = K.UP; m[t.KEY_DOWN] = K.DOWN;
      m[t.KEY_ENTER] = K.OK; m[t.KEY_RETURN] = K.BACK; m[t.KEY_RED] = K.RED;
      if (t.KEY_CH_UP !== undefined) m[t.KEY_CH_UP] = K.CH_UP;
      if (t.KEY_CH_DOWN !== undefined) m[t.KEY_CH_DOWN] = K.CH_DOWN;
      for (i = 0; i <= 9; i++) if (t['KEY_' + i] !== undefined) m[t['KEY_' + i]] = 48 + i;
      ORSAY.widget.sendReadyEvent();
      log('plataforma Samsung Orsay detectada');
    } catch (x) { ORSAY = null; log('Orsay: error al iniciar ' + x); }
  }

  function onKey(e) {
    var k = e.keyCode;
    if (ORSAY) {
      if (k === ORSAY.tv.KEY_RETURN) {
        if (S.screen === 'home' && S.focus === 'menu') { try { ORSAY.widget.sendReturnEvent(); } catch (x) {} return; }
        try { ORSAY.widget.blockNavigation(e); } catch (x) {}
      }
      if (ORSAY.map[k] !== undefined) k = ORSAY.map[k];
    }
    if (k >= 48 && k <= 57) { number(String(k - 48)); e.preventDefault(); return; }
    if (S.screen === 'player') {
      if (k === K.BACK || k === K.BACK_LG || k === K.BACK_LAB || k === K.BACKSPACE) { stopPlayer(); }
      else if (k === K.UP || k === K.CH_UP) zap(-1);
      else if (k === K.DOWN || k === K.CH_DOWN) zap(1);
      else if (k === K.LEFT || k === K.RIGHT) { S.overlayBtn = (S.overlayBtn + 1) % (S.view[S.playing].alts.length ? 2 : 1); showOverlay(); }
      else if (k === K.RED) { toggleFav(S.view[S.playing].url); showOverlay(); }
      else if (k === K.OK) {
        if ($('overlay').style.display === 'block') {
          if (S.overlayBtn === 0) toggleFav(S.view[S.playing].url);
          else { S.retries = 2; onError('cambio_manual_de_fuente'); }
        }
        showOverlay();
      }
      e.preventDefault(); return;
    }
    if (S.focus === 'menu') {
      if (k === K.UP) { S.cat = (S.cat + CATS.length - 1) % CATS.length; S.idx = 0; buildView(); }
      else if (k === K.DOWN) { S.cat = (S.cat + 1) % CATS.length; S.idx = 0; buildView(); }
      else if ((k === K.RIGHT || k === K.OK) && S.view.length) S.focus = 'grid';
      else if (k === K.BACK || k === K.BACK_LG || k === K.BACK_LAB) exitApp();
    } else {
      if (k === K.LEFT) { if (S.idx % COLS === 0) S.focus = 'menu'; else S.idx--; }
      else if (k === K.RIGHT) { if (S.idx + 1 < S.view.length) S.idx++; }
      else if (k === K.UP) { if (S.idx - COLS >= 0) S.idx -= COLS; }
      else if (k === K.DOWN) { if (S.idx + COLS < S.view.length) S.idx += COLS; else if (S.idx < S.view.length - 1 && Math.floor(S.idx / COLS) < Math.floor((S.view.length - 1) / COLS)) S.idx = S.view.length - 1; }
      else if (k === K.OK) { play(S.idx); return; }
      else if (k === K.RED) { if (S.view[S.idx]) toggleFav(S.view[S.idx].url); if (CATS[S.cat].id === 'favoritos') buildView(); }
      else if (k === K.BACK || k === K.BACK_LG || k === K.BACK_LAB || k === K.BACKSPACE) S.focus = 'menu';
    }
    e.preventDefault();
    render();
  }

  function exitApp() {
    try { if (window.tizen) { tizen.application.getCurrentApplication().exit(); return; } } catch (x) {}
    try { if (window.webOS && webOS.platformBack) { webOS.platformBack(); return; } } catch (x) {}
    try { if (window.ReSmartAndroid) { ReSmartAndroid.exit(); return; } } catch (x) {}
    try { window.close(); } catch (x) {}
  }

  function registerKeys() {
    try {
      if (window.tizen && tizen.tvinputdevice) {
        ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'ChannelUp', 'ChannelDown', 'ColorF0Red'].forEach(function (n) {
          try { tizen.tvinputdevice.registerKey(n); } catch (e) {}
        });
      }
    } catch (e) {}
  }

  window.addEventListener('load', function () {
    initOrsay();
    registerKeys();
    S.favorites = store('rs_favoritos') || [];
    if (!(S.favorites instanceof Array)) S.favorites = [];
    RSPlayer.init($('video'), { onPlaying: onPlaying, onError: onError, onStall: function () {} });
    document.addEventListener('keydown', onKey);
    loadData(function () { buildView(); render(); });
  });
  window.ReSmartState = S; // solo para pruebas de laboratorio
})();
