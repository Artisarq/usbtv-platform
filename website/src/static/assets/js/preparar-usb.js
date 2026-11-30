/* Bloque "Preparar un pendrive": detecta el sistema operativo y destaca su asistente.
   Solo lee el navegador; no envia nada. Si no reconoce el sistema, deja las tres opciones como estan. */
(function () {
  "use strict";
  var NOMBRES = { windows: "Windows", macos: "macOS", linux: "Linux" };

  function detectar(nav) {
    var p = "";
    if (nav.userAgentData && nav.userAgentData.platform) p = nav.userAgentData.platform;
    p = (p + " " + (nav.platform || "") + " " + (nav.userAgent || "")).toLowerCase();
    if (/android|iphone|ipad|ipod|cros|tizen|webos|smart-?tv/.test(p)) return null; // no sirven para grabar un pendrive
    if (/win/.test(p)) return "windows";
    if (/mac/.test(p)) return "macos";
    if (/linux|x11/.test(p)) return "linux";
    return null;
  }

  function aplicar(doc, so) {
    var caja = doc.getElementById("pu-detectado");
    if (!caja) return;
    var texto = doc.getElementById("pu-detectado-texto");
    var boton = doc.getElementById("pu-boton-principal");
    if (!so) {
      caja.hidden = false;
      texto.textContent = "No reconocimos un computador con Windows, macOS o Linux. Para preparar el pendrive necesitas uno de ellos.";
      boton.hidden = true;
      return;
    }
    var art = doc.querySelector('.pu-opcion[data-so="' + so + '"]');
    var enlace = art && art.querySelector("a[download]");
    if (!enlace) return;
    texto.textContent = "Parece que usas " + NOMBRES[so] + ". Si no es así, elige tu sistema más abajo.";
    boton.textContent = enlace.textContent;
    boton.setAttribute("href", enlace.getAttribute("href"));
    boton.setAttribute("download", "");
    art.className += " pu-opcion-actual";
    caja.hidden = false;
  }

  if (typeof module !== "undefined") { module.exports = { detectar: detectar, aplicar: aplicar }; return; }
  aplicar(document, detectar(navigator));
})();
