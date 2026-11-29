/* USBTV Listas: cliente de las listas oficiales de usbtv.win (ES5, sirve en navegadores de TV antiguos).
 * Protocolo (igual al de USBTV OS y al de tools/guardian_to_listas.py):
 *   <base>index.json      {"formato":2,"serial":N,"listas":[{"archivo":"chile.m3u","sha256":"..."}]}
 *   <base>index.json.sig  base64 de la firma Ed25519 de los bytes exactos de index.json
 * Solo acepta un indice con firma valida (clave publica de config.json) y serial no menor al ya aceptado.
 * Cada lista se acepta solo si su SHA-256 coincide con el indice; si no, se conserva la ultima valida.
 * Firma: TweetNaCl-js 1.0.3 (dominio publico). SHA-256: implementacion propia de abajo. */
var USBTVLists = (function () {
  function utf8(s) { var b = unescape(encodeURIComponent(s)), a = new Uint8Array(b.length); for (var i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); return a; }
  function b64(s) { var b = atob(String(s).replace(/\s+/g, '')), a = new Uint8Array(b.length); for (var i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); return a; }
  var K = [0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5, 0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3,
    0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174, 0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967, 0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13,
    0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85, 0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3, 0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208,
    0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2];
  function sha256(bytes) {
    var l = bytes.length, n = ((l + 9 + 63) >> 6) << 6, m = new Uint8Array(n), w = new Array(64), i, j;
    m.set(bytes); m[l] = 0x80; var bits = l * 8;
    m[n - 4] = (bits >>> 24) & 255; m[n - 3] = (bits >>> 16) & 255; m[n - 2] = (bits >>> 8) & 255; m[n - 1] = bits & 255;
    m[n - 5] = Math.floor(l / 0x20000000) & 255;
    var h = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19];
    for (i = 0; i < n; i += 64) {
      for (j = 0; j < 16; j++) w[j] = (m[i + 4 * j] << 24) | (m[i + 4 * j + 1] << 16) | (m[i + 4 * j + 2] << 8) | m[i + 4 * j + 3];
      for (j = 16; j < 64; j++) {
        var a = w[j - 15], b = w[j - 2];
        var s0 = ((a >>> 7) | (a << 25)) ^ ((a >>> 18) | (a << 14)) ^ (a >>> 3);
        var s1 = ((b >>> 17) | (b << 15)) ^ ((b >>> 19) | (b << 13)) ^ (b >>> 10);
        w[j] = (w[j - 16] + s0 + w[j - 7] + s1) | 0;
      }
      var A = h[0], B = h[1], C = h[2], D = h[3], E = h[4], F = h[5], G = h[6], H = h[7];
      for (j = 0; j < 64; j++) {
        var S1 = ((E >>> 6) | (E << 26)) ^ ((E >>> 11) | (E << 21)) ^ ((E >>> 25) | (E << 7));
        var t1 = (H + S1 + ((E & F) ^ (~E & G)) + K[j] + w[j]) | 0;
        var S0 = ((A >>> 2) | (A << 30)) ^ ((A >>> 13) | (A << 19)) ^ ((A >>> 22) | (A << 10));
        var t2 = (S0 + ((A & B) ^ (A & C) ^ (B & C))) | 0;
        H = G; G = F; F = E; E = (D + t1) | 0; D = C; C = B; B = A; A = (t1 + t2) | 0;
      }
      h[0] = (h[0] + A) | 0; h[1] = (h[1] + B) | 0; h[2] = (h[2] + C) | 0; h[3] = (h[3] + D) | 0;
      h[4] = (h[4] + E) | 0; h[5] = (h[5] + F) | 0; h[6] = (h[6] + G) | 0; h[7] = (h[7] + H) | 0;
    }
    var out = ''; for (i = 0; i < 8; i++) out += ('00000000' + (h[i] >>> 0).toString(16)).slice(-8);
    return out;
  }
  function verify(text, sigB64, pubkeys) {
    if (typeof Uint8Array === 'undefined' || typeof nacl === 'undefined') return false;
    try {
      var msg = utf8(text), sig = b64(sigB64);
      for (var i = 0; i < pubkeys.length; i++) if (nacl.sign.detached.verify(msg, sig, b64(pubkeys[i]))) return true;
    } catch (e) { /* firma ilegible */ }
    return false;
  }
  /* refresh(opts, xhr, store, cb): opts={base, lists, pubkeys}; cb({indexState, serial, lists:{nombre:{estado,texto}}}) */
  function refresh(o, xhr, store, cb) {
    var base = o.base.charAt(o.base.length - 1) === '/' ? o.base : o.base + '/';
    var cache = store('usbtv_listas') || { serial: -1, index: null, files: {} };
    var res = { indexState: '', serial: cache.serial, lists: {} };
    function finish(idx) {
      var pend = o.lists.length;
      o.lists.forEach(function (name) {
        var file = name + '.m3u', meta = null, i, old = cache.files[file];
        var arr = idx && idx.listas || [];
        for (i = 0; i < arr.length; i++) if (arr[i].archivo === file) meta = arr[i];
        function done(st, txt) { res.lists[name] = { estado: st, texto: txt || '' }; if (--pend === 0) { store('usbtv_listas', cache); cb(res); } }
        if (!meta) return done(old ? 'respaldo (no esta en el indice)' : 'sin datos', old);
        if (old && sha256(utf8(old)) === meta.sha256) return done('sin cambios', old);
        xhr(base + file, function (err, txt) {
          if (err) return done((old ? 'respaldo' : 'sin datos') + ' (' + err + ')', old);
          if (sha256(utf8(txt)) !== meta.sha256) return done(old ? 'hash distinto: respaldo de la ultima valida' : 'hash distinto: descartada', old);
          cache.files[file] = txt; done(old ? 'modificada y actualizada' : 'actualizada', txt);
        });
      });
    }
    xhr(base + 'index.json', function (err, txt) {
      if (err) { res.indexState = 'sin conexion (' + err + '): se usa la cache'; return finish(cache.index); }
      xhr(base + 'index.json.sig', function (err2, sig) {
        if (err2 || !verify(txt, sig, o.pubkeys || [])) { res.indexState = 'firma invalida o ausente: se usa la ultima lista valida'; return finish(cache.index); }
        var j; try { j = JSON.parse(txt); } catch (e) { res.indexState = 'indice ilegible'; return finish(cache.index); }
        if ((j.serial || 0) < cache.serial) { res.indexState = 'indice mas antiguo que el aceptado: rechazado'; return finish(cache.index); }
        res.indexState = j.serial === cache.serial ? 'verificado, sin cambios' : 'verificado, nuevo (serial ' + j.serial + ')';
        cache.serial = j.serial; cache.index = j; res.serial = j.serial; finish(j);
      });
    });
  }
  return { refresh: refresh, sha256: sha256, verify: verify, utf8: utf8 };
})();
if (typeof module !== 'undefined') module.exports = USBTVLists;
