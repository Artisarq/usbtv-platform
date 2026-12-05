/* NotBrowser · teclado virtual para escribir con el control remoto (RF126).
 * Se abre con OK sobre un campo de texto (o con el botón "Teclado"). Funciona solo con flechas + OK + Atrás. */
(function (root) {
  "use strict";
  var ROWS = [
    ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"],
    ["q", "w", "e", "r", "t", "y", "u", "i", "o", "p"],
    ["a", "s", "d", "f", "g", "h", "j", "k", "l", "ñ"],
    ["z", "x", "c", "v", "b", "n", "m", ".", "-", "_"],
    ["/", ":", "@", "?", "=", "&", "#", "%", "+", "~"]
  ];
  var SPECIAL = [["https://", "https://"], [".com", ".com"], [".cl", ".cl"], ["Espacio", " "], ["Mayús", "SHIFT"], ["Borrar", "BKSP"], ["Listo", "OK"], ["Cancelar", "CANCEL"]];

  var panel, target, original, shift = false, onDone = null;

  function render() {
    panel.querySelectorAll("[data-k]").forEach(function (b) {
      var k = b.getAttribute("data-k");
      if (k.length === 1) b.textContent = shift ? k.toUpperCase() : k;
    });
    panel.querySelector("[data-k=SHIFT]").setAttribute("aria-pressed", shift ? "true" : "false");
  }

  function build() {
    panel = document.createElement("div");
    panel.className = "nb-modal nb-osk"; panel.hidden = true;
    panel.setAttribute("role", "dialog"); panel.setAttribute("aria-label", "Teclado en pantalla");
    var preview = document.createElement("div"); preview.className = "nb-osk-preview"; preview.id = "nb-osk-preview"; preview.setAttribute("aria-live", "polite");
    panel.appendChild(preview);
    ROWS.concat([SPECIAL.map(function (s) { return s[1]; })]).forEach(function (row, ri) {
      var r = document.createElement("div"); r.className = "nb-osk-row";
      row.forEach(function (k, i) {
        var b = document.createElement("button"); b.type = "button"; b.className = "nb-key";
        b.setAttribute("data-k", k);
        b.textContent = ri === ROWS.length ? SPECIAL[i][0] : k;
        if (ri === ROWS.length) b.classList.add("nb-key-wide");
        b.addEventListener("click", function () { press(k); });
        r.appendChild(b);
      });
      panel.appendChild(r);
    });
    document.body.appendChild(panel);
  }

  function update() { panel.querySelector("#nb-osk-preview").textContent = target.value || " "; }

  function press(k) {
    if (!target) return;
    if (k === "OK") return close(true);
    if (k === "CANCEL") return close(false);
    if (k === "SHIFT") { shift = !shift; render(); return; }
    if (k === "BKSP") target.value = target.value.slice(0, -1);
    else target.value += (k.length === 1 && shift) ? k.toUpperCase() : k;
    target.dispatchEvent(new Event("input", { bubbles: true }));
    update();
  }

  function close(accept) {
    if (!target) return;
    if (!accept) target.value = original;
    panel.hidden = true;
    var t = target, cb = onDone; target = null; onDone = null;
    t.focus();
    if (cb) cb(accept, t.value);
  }

  root.NBKeyboard = {
    open: function (input, done) {
      if (!panel) build();
      target = input; original = input.value; onDone = done || null; shift = false;
      render(); update(); panel.hidden = false;
      var first = panel.querySelector("[data-k='h']") || panel.querySelector(".nb-key"); first.focus();
    },
    isOpen: function () { return !!(panel && !panel.hidden); },
    cancel: function () { close(false); },
    typeChar: function (ch) { if (target) press(ch); }
  };
})(window);
