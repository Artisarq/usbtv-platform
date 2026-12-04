/* Inicio de app.usbtv.win: el botón "Instalar USBTV" descarga USBTV Installer para el sistema detectado
   y pone en marcha la guía animada. Solo lee el navegador; no envía nada a ningún servidor. */
(function () {
  "use strict";
  var NOMBRES = { windows: "Windows", macos: "macOS", linux: "Linux" };
  var DURACION = [5000, 6500, 6500, 5000, 5500, 9000];

  function detectar(nav) {
    var p = "";
    if (nav.userAgentData && nav.userAgentData.platform) p = nav.userAgentData.platform;
    p = (p + " " + (nav.platform || "") + " " + (nav.userAgent || "")).toLowerCase();
    if (/android|iphone|ipad|ipod|cros|tizen|webos|smart-?tv/.test(p)) return null;
    if (/win/.test(p)) return "windows";
    if (/mac/.test(p)) return "macos";
    if (/linux|x11/.test(p)) return "linux";
    return null;
  }

  // Deja "Otro sistema: A · B" sin separadores sobrantes al ocultar el sistema detectado.
  function limpiarSeparadores(p) {
    var vis = [];
    var ls = p.querySelectorAll("a[data-so]");
    for (var i = 0; i < ls.length; i++) if (!ls[i].hidden) vis.push(ls[i]);
    while (p.childNodes.length > 1) p.removeChild(p.lastChild);
    p.firstChild.nodeValue = "Otro sistema: ";
    for (var j = 0; j < vis.length; j++) {
      if (j) p.appendChild(p.ownerDocument.createTextNode(" · "));
      vis[j].hidden = false;
      p.appendChild(vis[j]);
    }
  }

  function iniciar(doc, win) {
    var btn = doc.getElementById("btn-instalar");
    var escena = doc.getElementById("escena");
    var lista = doc.getElementById("pasos");
    if (!btn || !escena || !lista) return;
    var items = lista.querySelectorAll("li[data-paso]");
    var controles = doc.getElementById("guia-controles");
    var bPausa = controles.querySelector('[data-accion="pausa"]');
    var anuncio = doc.getElementById("guia-anuncio");
    var estado = doc.getElementById("guia-descarga");
    var reducido = win.matchMedia && win.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var paso = 1, temporizador = null, andando = false, terminado = false, visto = false;

    var so = detectar(win.navigator);
    var zip = so && btn.getAttribute("data-zip-" + so);
    if (zip) {
      var archivo = zip.split("/").pop();
      btn.setAttribute("href", zip);
      btn.setAttribute("download", "");
      btn.textContent = "Instalar USBTV para " + NOMBRES[so];
      doc.getElementById("instalar-detalle").textContent = "Detectamos " + NOMBRES[so] + ": descargarás " + archivo + " (" +
        btn.getAttribute("data-tam-" + so) + ").";
      var otro = doc.getElementById("instalar-otro");
      if (otro) {
        var ls = otro.querySelectorAll("a[data-so]");
        for (var k = 0; k < ls.length; k++) if (ls[k].getAttribute("data-so") === so) { ls[k].hidden = true; }
        limpiarSeparadores(otro);
        otro.hidden = false;
      }
      var t = doc.getElementById("escena-zip");
      if (t) t.textContent = archivo;
    }

    function mostrar(n, anunciar) {
      paso = n;
      escena.setAttribute("data-paso", String(n));
      for (var i = 0; i < items.length; i++) {
        if (i === n - 1) items[i].setAttribute("aria-current", "step");
        else items[i].removeAttribute("aria-current");
      }
      if (anunciar) anuncio.textContent = "Paso " + n + " de " + items.length + ": " + items[n - 1].textContent.replace(/\s+/g, " ").trim();
    }
    function programar() {
      win.clearTimeout(temporizador);
      if (!andando) return;
      temporizador = win.setTimeout(function () {
        if (paso < items.length) { mostrar(paso + 1, false); programar(); }
        else { andando = false; terminado = true; rotular(); }
      }, DURACION[paso - 1]);
    }
    function rotular() {
      bPausa.textContent = andando ? "Pausar" : (terminado ? "Repetir" : "Reproducir");
      bPausa.setAttribute("aria-pressed", andando ? "false" : "true");
    }
    function reproducir(desde) {
      if (desde) mostrar(desde, false);
      terminado = false; andando = true; rotular(); programar();
    }
    function pausar() { andando = false; win.clearTimeout(temporizador); rotular(); }

    controles.hidden = false;
    mostrar(1, false);
    rotular();

    controles.addEventListener("click", function (e) {
      var a = e.target.closest("[data-accion]");
      if (!a) return;
      var acc = a.getAttribute("data-accion");
      if (acc === "pausa") { if (andando) pausar(); else reproducir(terminado ? 1 : 0); return; }
      pausar();
      mostrar(acc === "siguiente" ? Math.min(paso + 1, items.length) : Math.max(paso - 1, 1), true);
    });
    lista.addEventListener("click", function (e) {
      var b = e.target.closest(".paso-btn");
      if (!b) return;
      pausar();
      mostrar(Number(b.parentNode.getAttribute("data-paso")), true);
    });

    btn.addEventListener("click", function (e) {
      if (zip) {
        estado.innerHTML = "";
        estado.appendChild(doc.createTextNode("La descarga de " + zip.split("/").pop() + " empezó en tu navegador. Si no aparece, "));
        var a = doc.createElement("a");
        a.href = zip; a.setAttribute("download", ""); a.textContent = "descárgalo aquí";
        estado.appendChild(a);
        estado.appendChild(doc.createTextNode(". Mientras baja, sigue los pasos."));
      } else {
        e.preventDefault();
        estado.textContent = "Para preparar el pendrive necesitas un computador con Windows, macOS o Linux. Mira cómo funciona y vuelve desde el computador; los tres instaladores están más abajo.";
      }
      estado.hidden = false;
      visto = true;
      reproducir(1);
      doc.getElementById("instalar").scrollIntoView({ behavior: reducido ? "auto" : "smooth", block: "start" });
    });

    // Quien baja a la guía sin pulsar el botón también la ve en movimiento (salvo movimiento reducido).
    if (!reducido && "IntersectionObserver" in win) {
      var io = new win.IntersectionObserver(function (ents) {
        if (ents[0].isIntersecting && !visto) { visto = true; reproducir(1); io.disconnect(); }
      }, { threshold: 0.5 });
      io.observe(escena);
    }
  }

  if (typeof module !== "undefined") { module.exports = { detectar: detectar }; return; }
  iniciar(document, window);
})();
