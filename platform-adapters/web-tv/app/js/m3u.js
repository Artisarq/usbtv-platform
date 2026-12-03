/* ReSmart IPTV - parser M3U en JavaScript (ES5, para motores web antiguos de TV).
   Misma politica que iptv/resmart_iptv/m3u.py: limites, solo http/https, sin excepciones. */
var RSM3U = (function () {
  var MAX_BYTES = 4 * 1024 * 1024, MAX_LINE = 8192, MAX_CH = 5000;
  var ATTR = /([A-Za-z0-9_\-]+)=("([^"]*)"|'([^']*)'|([^\s,]+))/g;
  function validUrl(u) {
    if (u.length > 2048 || /[\s]/.test(u)) return false;
    var m = /^(https?):\/\/([^\/?#:]+)/i.exec(u);
    return !!m;
  }
  function parseExtinf(line) {
    var body = line.substring(8), q = null, cut = -1, i, ch;
    for (i = 0; i < body.length; i++) {
      ch = body.charAt(i);
      if (ch === '"' || ch === "'") { q = (q === ch) ? null : (q === null ? ch : q); }
      else if (ch === ',' && q === null) { cut = i; break; }
    }
    if (cut < 0) return { name: body.trim(), attrs: {} };
    var head = body.substring(0, cut), attrs = {}, m;
    ATTR.lastIndex = 0;
    while ((m = ATTR.exec(head)) !== null) {
      attrs[m[1].toLowerCase()] = (m[3] !== undefined ? m[3] : (m[4] !== undefined ? m[4] : m[5])).trim();
    }
    return { name: body.substring(cut + 1).trim(), attrs: attrs };
  }
  function parse(text) {
    var out = [], rejected = 0, pending = null, i, line, lines, grp = '';
    if (typeof text !== 'string') return { channels: [], rejected: 0 };
    if (text.length > MAX_BYTES) text = text.substring(0, MAX_BYTES);
    lines = text.replace(/^﻿/, '').split(/\r?\n/);
    for (i = 0; i < lines.length; i++) {
      line = lines[i];
      if (line.length > MAX_LINE) { rejected++; pending = null; continue; }
      line = line.trim();
      if (!line) continue;
      if (line.toUpperCase().indexOf('#EXTINF:') === 0) { if (pending) rejected++; pending = parseExtinf(line); grp = ''; }
      else if (line.toUpperCase().indexOf('#EXTGRP:') === 0) { grp = line.substring(8).trim(); }
      else if (line.charAt(0) === '#') { continue; }
      else {
        if (!pending || !validUrl(line)) { rejected++; pending = null; continue; }
        if (out.length >= MAX_CH) break;
        out.push({ name: (pending.name || pending.attrs['tvg-name'] || '(sin nombre)').substring(0, 120),
                   url: line, group: (pending.attrs['group-title'] || grp).substring(0, 80),
                   logo: (pending.attrs['tvg-logo'] || '').substring(0, 1024), tvg_id: pending.attrs['tvg-id'] || '',
                   calidad: (pending.attrs['usbtv-calidad'] || '').substring(0, 12) });
        pending = null;
      }
    }
    return { channels: out, rejected: rejected };
  }
  function normName(s) {
    s = (s || '').toLowerCase();
    if (s.normalize) s = s.normalize('NFD').replace(/[̀-ͯ]/g, '');
    return s.replace(/\b(hd|sd|fhd|uhd|4k|720p|1080p)\b/g, ' ').replace(/[^a-z0-9]+/g, '');
  }
  return { parse: parse, normName: normName, validUrl: validUrl };
})();
if (typeof module !== 'undefined') module.exports = RSM3U;
