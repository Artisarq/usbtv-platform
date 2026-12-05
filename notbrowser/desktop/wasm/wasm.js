/* Laboratorio Wasm de NotBrowser (R084, RF133, RF134): v86 con el invitado propio "USBTV demo de arranque".
 * La memoria del invitado se limita con ?mem=MiB (presupuesto del perfil). Al cerrar el marco el escritorio libera todo. */
(function () {
  "use strict";
  var t0 = performance.now();
  var mem = Math.max(8, Math.min(256, parseInt(new URLSearchParams(location.search).get("mem") || "32", 10) || 32));
  var estado = document.getElementById("estado"), medidas = document.getElementById("medidas");
  function report(k, v) { window.__nbWasm = window.__nbWasm || {}; window.__nbWasm[k] = v; try { parent.postMessage({ nbWasm: window.__nbWasm }, location.origin); } catch (e) {} }
  if (typeof WebAssembly !== "object") { estado.textContent = "Este motor no tiene WebAssembly: la emulación no está disponible."; report("error", "sin-webassembly"); return; }
  fetch("usbtv-demo.bin").then(function (r) { return r.arrayBuffer(); }).then(function (boot) {
    var img = new Uint8Array(1474560); img.set(new Uint8Array(boot), 0);   // disquete de 1,44 MB: sector de arranque + ceros
    var emu = new V86({
      wasm_path: "vendor/v86.wasm",
      memory_size: mem * 1024 * 1024,
      vga_memory_size: 2 * 1024 * 1024,
      screen_container: document.getElementById("screen_container"),
      bios: { url: "vendor/seabios.bin" },
      vga_bios: { url: "vendor/vgabios.bin" },
      fda: { buffer: img.buffer },
      autostart: true,
      disable_mouse: true,
      disable_speaker: true
    });
    window.__nbEmu = emu;
    emu.add_listener("emulator-ready", function () {
      var ms = Math.round(performance.now() - t0); report("listo_ms", ms);
      estado.textContent = "Emulador listo en " + ms + " ms · memoria del invitado " + mem + " MiB · sistema invitado: USBTV demo de arranque (propio, MIT).";
    });
    var seen = false;
    var poll = setInterval(function () {
      var txt = document.getElementById("texto").textContent || "";
      if (!seen && txt.indexOf("USBTV demo de arranque") >= 0) { seen = true; var ms = Math.round(performance.now() - t0); report("invitado_ms", ms); medidas.textContent = "Invitado en pantalla a los " + ms + " ms."; }
      var m = /Segundos emulados: (\d+)/.exec(txt); if (m) report("segundos_emulados", parseInt(m[1], 10));
    }, 250);
    window.addEventListener("pagehide", function () { clearInterval(poll); try { emu.destroy(); } catch (e) {} });
  }).catch(function (e) { estado.textContent = "No se pudo iniciar la emulación: " + e; report("error", String(e)); });
})();
