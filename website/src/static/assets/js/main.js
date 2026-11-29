/* USBTV · comportamiento común. Sin dependencias. Nunca usa innerHTML con datos. */
(function () {
  'use strict';
  document.documentElement.classList.add('js');

  document.addEventListener('DOMContentLoaded', function () {
    // menú en pantallas pequeñas
    var btn = document.querySelector('.nav-toggle');
    var nav = document.getElementById('nav-principal');
    if (btn && nav) {
      btn.addEventListener('click', function () {
        var open = nav.classList.toggle('open');
        btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      });
      document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape' && nav.classList.contains('open')) {
          nav.classList.remove('open');
          btn.setAttribute('aria-expanded', 'false');
          btn.focus();
        }
      });
    }

    // verificador local de SHA-256 (descargas)
    var box = document.querySelector('.verify');
    var input = document.getElementById('archivo-verificar');
    var out = document.getElementById('verify-out');
    if (box && input && out) {
      var expected = (box.getAttribute('data-expected') || '').toLowerCase();
      var hasCrypto = window.crypto && window.crypto.subtle && typeof window.crypto.subtle.digest === 'function';
      out.textContent = hasCrypto
        ? 'Selecciona el archivo descargado para calcular su SHA-256.'
        : 'Tu navegador no permite calcular SHA-256 aquí (requiere HTTPS). Usa los comandos de abajo.';
      input.disabled = !hasCrypto;
      input.addEventListener('change', function () {
        var f = input.files && input.files[0];
        out.className = 'verify-out';
        if (!f) { return; }
        out.textContent = 'Calculando SHA-256 de ' + f.name + '…';
        f.arrayBuffer().then(function (buf) {
          return window.crypto.subtle.digest('SHA-256', buf);
        }).then(function (digest) {
          var hex = Array.prototype.map.call(new Uint8Array(digest), function (b) {
            return ('0' + b.toString(16)).slice(-2);
          }).join('');
          if (/^[0-9a-f]{64}$/.test(expected) && hex === expected) {
            out.className = 'verify-out ok';
            out.textContent = 'Coincide. El archivo está intacto. SHA-256: ' + hex;
          } else {
            out.className = 'verify-out bad';
            out.textContent = 'NO coincide con la última versión publicada. Calculado: ' + hex + '. No uses este archivo.';
          }
        }).catch(function () {
          out.className = 'verify-out bad';
          out.textContent = 'No se pudo leer el archivo. Prueba con los comandos de abajo.';
        });
      });
    }
  });
})();
