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
    texto.textContent = "Detectamos " + NOMBRES[so] + ". Este es tu instalador:";
    boton.textContent = enlace.textContent;
    boton.setAttribute("href", enlace.getAttribute("href"));
    boton.setAttribute("download", "");
    art.className += " pu-opcion-actual";
    enlace.hidden = true; // el botón principal de arriba ya descarga este mismo archivo
    caja.hidden = false;
    // Solo se muestra el instalador del sistema detectado; los otros quedan detrás de "Otro sistema".
    // Sin JavaScript, o si no se reconoce el sistema, se ven los tres.
    var opciones = doc.getElementById("pu-opciones");
    var otras = opciones.querySelectorAll(".pu-opcion:not(.pu-opcion-actual)");
    for (var i = 0; i < otras.length; i++) otras[i].hidden = true;
    opciones.className += " pu-opciones-una";
    var otro = doc.createElement("button");
    otro.type = "button";
    otro.className = "pu-otro";
    otro.id = "pu-otro";
    otro.setAttribute("aria-expanded", "false");
    otro.setAttribute("aria-controls", "pu-opciones");
    otro.textContent = "¿No usas " + NOMBRES[so] + "? Ver instaladores para otros sistemas";
    otro.addEventListener("click", function () {
      var abrir = otro.getAttribute("aria-expanded") !== "true";
      for (var j = 0; j < otras.length; j++) otras[j].hidden = !abrir;
      opciones.className = abrir ? opciones.className.replace(" pu-opciones-una", "") : opciones.className + " pu-opciones-una";
      otro.setAttribute("aria-expanded", abrir ? "true" : "false");
      otro.textContent = abrir ? "Mostrar solo el instalador para " + NOMBRES[so] : "¿No usas " + NOMBRES[so] + "? Ver instaladores para otros sistemas";
    });
    caja.appendChild(otro);
  }

  if (typeof module !== "undefined") { module.exports = { detectar: detectar, aplicar: aplicar }; return; }
  aplicar(document, detectar(navigator));
})();
