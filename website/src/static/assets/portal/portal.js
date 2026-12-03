// USBTV · portal usbtv.win. JavaScript nativo, sin dependencias. Todo es mejora progresiva:
// sin JS la pagina se lee completa (menu visible, todas las funcionalidades, comparador al 50 %).
(function () {
  "use strict";
  var raiz = document.documentElement;
  raiz.classList.add("js");
  var reducido = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // menu movil
  var boton = document.querySelector(".menu-boton");
  var menu = document.getElementById("menu");
  if (boton && menu) {
    var cerrar = function (devolverFoco) {
      boton.setAttribute("aria-expanded", "false");
      menu.classList.remove("abierto");
      if (devolverFoco) boton.focus();
    };
    boton.addEventListener("click", function () {
      var abierto = boton.getAttribute("aria-expanded") === "true";
      boton.setAttribute("aria-expanded", abierto ? "false" : "true");
      menu.classList.toggle("abierto", !abierto);
      if (!abierto) { var primero = menu.querySelector("a"); if (primero) primero.focus(); }
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && boton.getAttribute("aria-expanded") === "true") cerrar(true);
    });
    menu.addEventListener("click", function (e) {
      if (e.target.closest("a") && boton.getAttribute("aria-expanded") === "true") cerrar(false);
    });
  }

  // seccion activa en el menu
  var enlaces = Array.prototype.slice.call(document.querySelectorAll('.menu ul a[href^="/#"]'));
  if ("IntersectionObserver" in window && enlaces.length) {
    var mapa = {};
    enlaces.forEach(function (a) { mapa[a.getAttribute("href").slice(2)] = a; });
    var obs = new IntersectionObserver(function (entradas) {
      entradas.forEach(function (en) {
        if (!en.isIntersecting || !mapa[en.target.id]) return;
        enlaces.forEach(function (a) { a.removeAttribute("aria-current"); });
        mapa[en.target.id].setAttribute("aria-current", "page");
      });
    }, { rootMargin: "-45% 0px -50% 0px" });
    Object.keys(mapa).forEach(function (id) { var s = document.getElementById(id); if (s) obs.observe(s); });
  }

  // recorrido: el cable se dibuja al entrar en pantalla
  var recorrido = document.querySelector("[data-recorrido]");
  if (recorrido) {
    if ("IntersectionObserver" in window && !reducido) {
      var o2 = new IntersectionObserver(function (en) {
        if (en[0].isIntersecting) { recorrido.classList.add("visto"); o2.disconnect(); }
      }, { threshold: 0.4 });
      o2.observe(recorrido);
    } else {
      recorrido.classList.add("visto");
    }
  }

  // filtros de funcionalidades por estado
  var filtros = Array.prototype.slice.call(document.querySelectorAll("[data-filtro]"));
  var items = Array.prototype.slice.call(document.querySelectorAll("[data-funciones] > li"));
  var vacio = document.querySelector("[data-vacio]");
  filtros.forEach(function (f) {
    f.addEventListener("click", function () {
      var v = f.getAttribute("data-filtro");
      filtros.forEach(function (x) { x.setAttribute("aria-pressed", x === f ? "true" : "false"); });
      var visibles = 0;
      items.forEach(function (li) {
        var ok = v === "todas" || li.getAttribute("data-estado") === v;
        li.hidden = !ok;
        if (ok) visibles++;
      });
      if (vacio) vacio.hidden = visibles !== 0;
    });
  });

  // comparador antes/despues (input range: teclado, raton y tacto)
  var comp = document.querySelector("[data-comparador]");
  if (comp) {
    var rango = comp.querySelector("[data-rango]");
    var antes = comp.querySelector("[data-antes]");
    var linea = comp.querySelector("[data-linea]");
    var pintar = function () {
      var v = Number(rango.value);
      antes.style.clipPath = "inset(0 " + (100 - v) + "% 0 0)";
      linea.style.left = v + "%";
      rango.setAttribute("aria-valuetext", v + " % antes, " + (100 - v) + " % después");
    };
    rango.addEventListener("input", pintar);
    pintar();
  }
})();
