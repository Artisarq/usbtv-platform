/* USBTV Update y USBTV Core en las apps de TV (ES5: navegadores de TV antiguos).
 *
 * Core: identifica la plataforma con los mismos ids que compatibility/compat.json
 *   (samsung-tizen, samsung-orsay, lg-webos, android-tv; 'navegador' si no es un TV conocido).
 * Update: descarga <update_url>catalogo.json y catalogo.json.sig, acepta el catalogo solo con firma Ed25519
 *   valida (claves de config.json) y serial no menor al ya aceptado, y evalua el componente 'usbtv-app-web'
 *   con las mismas reglas que core/update/catalogo.py (vectores comunes en core/update/vectores.json).
 * La app SOLO informa: no se reinstala sola. Si el catalogo no llega o la firma falla, se usa el ultimo
 * catalogo valido guardado y se dice asi en el Diagnostico. */
var USBTVUpdate = (function () {
  function detectarPlataforma(w) {
    w = w || (typeof window !== 'undefined' ? window : {});
    try {
      if (w.ReSmartAndroid) return 'android-tv';
      if (w.tizen) return 'samsung-tizen';
      if (w.webOS || w.PalmSystem) return 'lg-webos';
      if (w.Common && w.Common.API) return 'samsung-orsay';
      if (w.navigator && /Maple|SmartHub/i.test(w.navigator.userAgent || '')) return 'samsung-orsay';
    } catch (e) { /* entorno restringido */ }
    return 'navegador';
  }

  function versionCode(v) {
    var m = /^(\d+)\.(\d+)\.(\d+)$/.exec(String(v || ''));
    if (!m) return 0;
    return parseInt(m[1], 10) * 10000 + parseInt(m[2], 10) * 100 + parseInt(m[3], 10);
  }

  function contiene(arr, x) { if (!arr) return false; for (var i = 0; i < arr.length; i++) if (arr[i] === x) return true; return false; }

  function evaluar(cat, componente, plataforma, instalada, arquitectura) {
    var c = null, i, arr = (cat && cat.componentes) || [];
    for (i = 0; i < arr.length; i++) if (arr[i].id === componente) c = arr[i];
    if (!c) return { accion: 'sin_datos', motivo: 'el catalogo no incluye ' + componente };
    function r(accion, motivo) { return { componente: componente, vigente: c.version, vigente_code: c.version_code, accion: accion, motivo: motivo }; }
    if (c.plataformas && c.plataformas.length && !contiene(c.plataformas, plataforma))
      return r('incompatible', 'plataforma ' + (plataforma || 'desconocida') + ' no soportada por ' + componente);
    var bloq = plataforma && c.plataformas_bloqueadas ? c.plataformas_bloqueadas[plataforma] : null;
    if (bloq) return r('incompatible', 'plataforma ' + plataforma + ' bloqueada: ' + bloq);
    if (c.arquitecturas && c.arquitecturas.length && arquitectura && !contiene(c.arquitecturas, arquitectura))
      return r('incompatible', 'arquitectura ' + arquitectura + ' no soportada');
    if (contiene(c.versiones_revocadas, instalada)) return r('revocada', 'la version instalada fue retirada; instalar la vigente');
    if (instalada < (c.min_version_code || 0)) return r('requiere_intermedia', 'hace falta al menos la version ' + c.min_version_code + ' antes de esta');
    if (c.version_code > instalada) return r('actualizar', 'version ' + c.version + ' disponible');
    if (c.version_code === instalada) return r('al_dia', 'version vigente');
    return r('mas_nueva_que_catalogo', 'la version instalada es mas nueva que la publicada (desarrollo)');
  }

  /* comprobar(opts, xhr, store, cb): opts={base, pubkeys, version, plataforma, componente}
   * cb({estado, serial, resultado}) ; estado describe de donde salio el catalogo usado. */
  function comprobar(o, xhr, store, cb) {
    var base = o.base.charAt(o.base.length - 1) === '/' ? o.base : o.base + '/';
    var cache = store('usbtv_update') || { serial: -1, catalogo: null };
    var inst = versionCode(o.version), comp = o.componente || 'usbtv-app-web';
    function fin(estado, cat) {
      cb({ estado: estado, serial: cache.serial, plataforma: o.plataforma, instalada: o.version,
           resultado: cat ? evaluar(cat, comp, o.plataforma, inst, o.arquitectura) : { accion: 'sin_datos', motivo: 'sin catalogo valido' } });
    }
    xhr(base + 'catalogo.json', function (err, txt) {
      if (err) return fin('sin conexion (' + err + '): ultimo catalogo valido', cache.catalogo);
      xhr(base + 'catalogo.json.sig', function (err2, sig) {
        if (err2 || typeof USBTVLists === 'undefined' || !USBTVLists.verify(txt, sig, o.pubkeys || []))
          return fin('firma invalida o ausente: ultimo catalogo valido', cache.catalogo);
        var j; try { j = JSON.parse(txt); } catch (e) { return fin('catalogo ilegible', cache.catalogo); }
        if (j.formato !== 1 || typeof j.serial !== 'number') return fin('formato desconocido', cache.catalogo);
        if (j.serial < cache.serial) return fin('catalogo mas antiguo que el aceptado: rechazado', cache.catalogo);
        cache.serial = j.serial; cache.catalogo = j; store('usbtv_update', cache);
        fin('verificado (serial ' + j.serial + ')', j);
      });
    });
  }

  var TEXTO = {
    actualizar: 'Hay una versión nueva', al_dia: 'Al día', revocada: 'Esta versión fue retirada: actualiza',
    requiere_intermedia: 'Actualiza primero a una versión intermedia', incompatible: 'Sin actualizaciones para esta plataforma',
    mas_nueva_que_catalogo: 'Versión de desarrollo', sin_datos: 'Sin datos de actualización'
  };

  return { detectarPlataforma: detectarPlataforma, versionCode: versionCode, evaluar: evaluar, comprobar: comprobar, TEXTO: TEXTO };
})();
if (typeof module !== 'undefined') module.exports = USBTVUpdate;
