/* USBTV · buscador de compatibilidad. Filtra las fichas ya presentes en la página (funciona sin red). */
(function () {
  'use strict';
  function norm(s) {
    return (s || '').toString().toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
  }
  document.addEventListener('DOMContentLoaded', function () {
    var form = document.getElementById('buscador');
    var list = document.getElementById('lista-modelos');
    if (!form || !list) { return; }
    var q = document.getElementById('q');
    var fab = document.getElementById('f-fab');
    var cat = document.getElementById('f-cat');
    var anio = document.getElementById('f-anio');
    var count = document.getElementById('resultado-busqueda');
    var empty = document.getElementById('sin-resultados');
    var cards = Array.prototype.slice.call(list.querySelectorAll('.model'));
    var total = cards.length;

    function apply() {
      var terms = norm(q.value).split(/\s+/).filter(Boolean).slice(0, 12);
      var f = fab.value, c = cat.value;
      var y = parseInt(anio.value, 10);
      var shown = 0;
      cards.forEach(function (el) {
        var text = norm(el.getAttribute('data-texto'));
        var ok = terms.every(function (t) { return text.indexOf(t) !== -1; });
        if (ok && f) { ok = el.getAttribute('data-fab') === f; }
        if (ok && c) { ok = el.getAttribute('data-cat') === c; }
        if (ok && !isNaN(y)) {
          var y1 = parseInt(el.getAttribute('data-y1'), 10), y2 = parseInt(el.getAttribute('data-y2'), 10);
          // sin años registrados: se muestra, porque no hay dato que lo excluya
          if (!isNaN(y1)) { ok = y >= y1 && y <= (isNaN(y2) ? y1 : y2); }
        }
        el.hidden = !ok;
        if (ok) { shown++; }
      });
      count.textContent = shown === total ? total + ' registros.' : shown + ' de ' + total + ' registros.';
      empty.hidden = shown !== 0;
      var params = new URLSearchParams();
      if (q.value) { params.set('q', q.value); }
      if (f) { params.set('fabricante', f); }
      if (c) { params.set('resultado', c); }
      if (!isNaN(y)) { params.set('anio', String(y)); }
      var qs = params.toString();
      try { history.replaceState(null, '', qs ? '?' + qs : location.pathname); } catch (e) { /* file:// */ }
    }

    // estado inicial desde la URL (enlaces compartibles)
    var p = new URLSearchParams(location.search);
    if (p.get('q')) { q.value = p.get('q').slice(0, 100); }
    if (p.get('fabricante')) { fab.value = p.get('fabricante'); if (fab.value !== p.get('fabricante')) { fab.value = ''; } }
    if (p.get('resultado')) { cat.value = p.get('resultado'); if (cat.value !== p.get('resultado')) { cat.value = ''; } }
    if (p.get('anio') && /^\d{4}$/.test(p.get('anio'))) { anio.value = p.get('anio'); }

    form.addEventListener('input', apply);
    form.addEventListener('change', apply);
    form.addEventListener('submit', function (e) { e.preventDefault(); apply(); });
    form.addEventListener('reset', function () { setTimeout(apply, 0); });
    apply();
  });
})();
