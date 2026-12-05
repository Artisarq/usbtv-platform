#!/usr/bin/env node
/* Pruebas del escritorio NotBrowser en Chromium (Playwright) con un anfitrión simulado (fake_host.js).
 * Tipo de evidencia: DESARROLLO (navegador de escritorio + anfitrión simulado). No acredita Android, WebView real,
 * Google OAuth real ni hardware. Uso: node notbrowser/tests/test_desktop.js [DIR_EVIDENCIA] */
"use strict";
const http = require("http"), fs = require("fs"), path = require("path");
const { chromium } = require("playwright");
const ROOT = path.resolve(__dirname, "..", "desktop");
const OUT = path.resolve(process.argv[2] || path.join(__dirname, "..", "..", "evidence", "notbrowser", "desktop"));
fs.mkdirSync(OUT, { recursive: true });
const TYPES = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".css": "text/css", ".json": "application/json", ".svg": "image/svg+xml", ".wasm": "application/wasm", ".bin": "application/octet-stream", ".img": "application/octet-stream" };

function serve() {
  return new Promise((res) => {
    const s = http.createServer((q, r) => {
      const p = path.join(ROOT, decodeURIComponent(q.url.split("?")[0]).replace(/^\/+/, "") || "index.html");
      if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); }
      r.writeHead(200, { "Content-Type": TYPES[path.extname(p)] || "application/octet-stream" }); fs.createReadStream(p).pipe(r);
    }).listen(0, "127.0.0.1", () => res(s));
  });
}

const results = [];
async function t(id, name, fn) {
  try { await fn(); results.push({ id, name, result: "PASA" }); console.log("PASA", id, name); }
  catch (e) { results.push({ id, name, result: "FALLA", error: String(e && e.message || e) }); console.log("FALLA", id, name, "\n   ", e && e.message); }
}
function assert(c, m) { if (!c) throw new Error(m || "aserción falsa"); }

(async () => {
  const srv = await serve(); const base = `http://127.0.0.1:${srv.address().port}/index.html`;
  const fake = fs.readFileSync(path.join(__dirname, "fake_host.js"), "utf8");
  const browser = await chromium.launch();
  async function page(cfg) {
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
    await ctx.addInitScript(`window.__nbFakeCfg = ${JSON.stringify(cfg || {})};`);
    await ctx.addInitScript(fake);
    const p = await ctx.newPage();
    const errors = []; p.on("pageerror", (e) => errors.push(String(e)));
    await p.goto(base); await p.waitForSelector("html[data-ready='1']");
    p.errors = errors; return p;
  }
  const calls = (p, fn) => p.evaluate((f) => window.__nbCalls.filter((c) => c.fn === f), fn);
  const key = async (p, k, n = 1) => { for (let i = 0; i < n; i++) await p.keyboard.press(k); };
  const state = (p) => p.evaluate(() => NB.state());
  const shot = (p, n) => p.screenshot({ path: path.join(OUT, n + ".png") });

  let p = await page();
  await t("TF098", "Escritorio con fondo, iconos, barra de tareas y reloj local", async () => {
    assert(await p.locator("#nb-icons .nb-icon").count() === 10, "faltan iconos");
    assert(await p.locator("#nb-icon-mipc").innerText() === "MI PC", "MI PC");
    const clock = await p.locator("#nb-clock").innerText(); assert(/^\d{1,2}:\d{2}/.test(clock), "reloj: " + clock);
    assert(await p.evaluate(() => document.activeElement.id) === "nb-icon-mipc", "foco inicial en MI PC");
    const fs22 = await p.evaluate(() => parseFloat(getComputedStyle(document.body).fontSize)); assert(fs22 >= 22, "texto < 22 px: " + fs22);
    await shot(p, "01-escritorio");
  });
  await t("TF128", "Solo control remoto: abrir el navegador con flechas y OK", async () => {
    await key(p, "ArrowDown"); await key(p, "Enter");
    const s = await state(p); assert(s.windows.length === 1 && s.windows[0].app === "browser", JSON.stringify(s.windows));
    assert(await p.evaluate(() => document.activeElement.classList.contains("nb-url")), "foco en la barra de direcciones");
  });
  await t("TF126", "Teclado virtual con D-pad escribe en la barra", async () => {
    await key(p, "Enter"); // barra vacía + OK abre el teclado
    assert(await p.locator(".nb-osk:not([hidden])").count() === 1, "teclado no abierto");
    await p.evaluate(() => { ["u", "s", "b", "t", "v", ".", "w", "i", "n"].forEach((c) => NBKeyboard.typeChar(c)); });
    await key(p, "ArrowRight"); // navegación dentro del teclado
    await shot(p, "02-teclado-virtual");
    await p.locator(".nb-osk [data-k=OK]").focus(); await key(p, "Enter");
    const s = await state(p); assert(s.browsers[0].url === "https://usbtv.win/", "url: " + s.browsers[0].url);
  });
  await t("TF108", "Navegar a URL: valida esquema y abre HTTPS en superficie nativa", async () => {
    const c = await calls(p, "surfaceOpen"); assert(c.length === 1 && c[0].args[1] === "https://usbtv.win/", JSON.stringify(c));
    await p.waitForFunction(() => document.querySelector(".nb-sec").textContent.includes("HTTPS"));
    await p.fill(".nb-url", "javascript:alert(1)"); await p.press(".nb-url", "Enter");
    assert((await calls(p, "surfaceOpen")).length === 1, "javascript: no debe abrirse");
    assert((await p.locator(".nb-surface-status").innerText()).includes("no abre direcciones javascript:"), "mensaje de bloqueo");
    await p.fill(".nb-url", "file:///etc/passwd"); await p.press(".nb-url", "Enter");
    assert((await calls(p, "surfaceOpen")).length === 1, "file: no debe abrirse");
  });
  await t("TF109", "Buscar en web con codificación correcta", async () => {
    await p.fill(".nb-url", "televisor año 2013 & usb"); await p.press(".nb-url", "Enter");
    const c = await calls(p, "surfaceOpen"); const u = c[c.length - 1].args[1];
    assert(u === "https://duckduckgo.com/?q=televisor+a%C3%B1o+2013+%26+usb", u);
  });
  await t("TF110", "Retroceder restaura la página anterior", async () => {
    await p.waitForFunction(() => !document.querySelector(".nb-toolbar button").disabled);
    await p.click("text=Atrás");
    await p.waitForFunction(() => NB.state().browsers[0].url === "https://usbtv.win/");
  });
  await t("TF111", "Avanzar recupera la página siguiente", async () => {
    await p.waitForFunction(() => !document.querySelectorAll(".nb-toolbar button")[1].disabled);
    await p.click("text=Adelante");
    await p.waitForFunction(() => NB.state().browsers[0].url.startsWith("https://duckduckgo.com/"));
  });
  await t("TF112", "Recargar y error de red informado", async () => {
    await p.click("text=Recargar"); assert((await calls(p, "surfaceReload")).length === 1, "reload");
    await p.fill(".nb-url", "https://fallo.invalid/"); await p.press(".nb-url", "Enter");
    await p.waitForFunction(() => document.querySelector(".nb-surface-status").textContent.includes("ERR_NAME_NOT_RESOLVED"));
  });
  await t("TF118", "Guardar marcador persiste localmente", async () => {
    await p.fill(".nb-url", "usbtv.win"); await p.press(".nb-url", "Enter");
    await p.waitForFunction(() => !NB.state().browsers[0].url.includes("fallo"));
    await p.click("text=Guardar marcador");
    await p.reload(); await p.waitForSelector("html[data-ready='1']");
    const bm = await p.evaluate(() => NBStore.bookmarks()); assert(bm.length === 1 && bm[0].url === "https://usbtv.win/", JSON.stringify(bm));
  });
  await t("TF119", "Eliminar marcador sin afectar otros", async () => {
    await p.evaluate(() => NBStore.addBookmark("Otro", "https://example.org/"));
    await p.click("#nb-icon-bookmarks");
    await p.click("button[aria-label='Eliminar Título de usbtv.win']");
    const bm = await p.evaluate(() => NBStore.bookmarks()); assert(bm.length === 1 && bm[0].title === "Otro", JSON.stringify(bm));
  });
  await t("TF120", "Consultar historial con visitas locales", async () => {
    const h = await p.evaluate(() => NBStore.history()); assert(h.length >= 3, "visitas: " + h.length);
    await p.click("#nb-icon-history"); assert(await p.locator("[data-app=history] .nb-item").count() >= 3, "lista");
    await shot(p, "03-historial");
  });
  await t("TF121", "Borrar historial seleccionado y completo", async () => {
    const before = (await p.evaluate(() => NBStore.history())).length;
    await p.locator("[data-app=history] input[type=checkbox]").first().check();
    await p.click("text=Borrar seleccionados");
    assert((await p.evaluate(() => NBStore.history())).length === before - 1, "borrado parcial");
    await p.click("text=Borrar todo"); await p.click(".nb-modal button:has-text('Borrar todo')");
    assert((await p.evaluate(() => NBStore.history())).length === 0, "borrado total");
    assert(await p.evaluate(() => localStorage.getItem("nb.v1.history")) === null, "clave eliminada");
  });
  await p.close();

  p = await page();
  await t("TF122", "Ventana privada no guarda historial", async () => {
    await p.click("#nb-icon-private"); await p.fill(".nb-url", "https://example.org/privado"); await p.press(".nb-url", "Enter");
    await p.waitForFunction(() => NB.state().browsers[0].url === "https://example.org/privado");
    await p.waitForTimeout(50);
    assert((await p.evaluate(() => NBStore.history())).length === 0, "historial guardado en privada");
    const c = await calls(p, "surfaceOpen"); assert(c[0].args[3] === true, "superficie no marcada privada");
  });
  await t("TF113", "Nueva ventana con foco y estado independiente", async () => {
    await p.keyboard.press("Control+t");
    const s = await state(p); assert(s.windows.length === 2 && s.windows[1].active && !s.windows[0].active, JSON.stringify(s.windows));
    assert(s.browsers[1].url === null, "estado independiente");
  });
  await t("TF114", "Minimizar: la ventana queda en la barra de tareas", async () => {
    const id = (await state(p)).windows[1].id;
    await p.click(`#nb-${id} [data-act=min]`);
    const s = await state(p); assert(s.windows[1].state === "minimized", "estado");
    assert(await p.locator(`.nb-task[data-win=${id}]`).count() === 1, "botón en barra");
    await p.click(`.nb-task[data-win=${id}]`); assert((await state(p)).windows[1].state === "normal", "restaurar desde barra");
  });
  await t("TF115", "Maximizar ocupa el área útil sin ocultar la barra de tareas", async () => {
    const id = (await state(p)).windows[1].id;
    await p.click(`#nb-${id} [data-act=max]`);
    const r = await p.locator(`#nb-${id}`).boundingBox(), tb = await p.locator("#nb-taskbar").boundingBox();
    assert(r.y + r.height <= tb.y + 1, "tapa la barra"); assert(r.width > 1000, "ancho " + r.width);
    await shot(p, "04-ventana-maximizada");
    await p.click(`#nb-${id} [data-act=max]`);
  });
  await t("TF117", "Cambiar ventana activa con el remoto (Menú)", async () => {
    const before = (await state(p)).windows.find((w) => w.active).id;
    await key(p, "ContextMenu"); const after = (await state(p)).windows.find((w) => w.active).id;
    assert(before !== after, "no cambió");
    await p.evaluate(() => NB.remoteKey("menu")); assert((await state(p)).windows.find((w) => w.active).id === before, "remote-key menu");
  });
  await t("TF116", "Cerrar ventana libera la superficie y advierte texto no enviado", async () => {
    const s = await state(p); const id = s.windows[0].id;
    await p.fill(`#nb-${id} .nb-url`, "texto sin abrir");
    await p.click(`#nb-${id} [data-act=close]`);
    assert(await p.locator(".nb-modal:has-text('se perderá')").count() === 1, "sin advertencia");
    await p.click("text=Cerrar de todos modos");
    assert((await calls(p, "surfaceClose")).some((c) => c.args[0] === id), "superficie no cerrada");
    assert((await state(p)).windows.length === 1, "ventana sigue");
  });
  await t("TF127", "Atajos de teclado físico", async () => {
    await p.keyboard.press("Control+w"); assert((await state(p)).windows.length === 0, "Ctrl+W");
    await p.keyboard.press("Control+l"); assert((await state(p)).windows.length === 1, "Ctrl+L abre navegador");
    await p.keyboard.press("Control+h"); assert((await state(p)).windows.some((w) => w.app === "history"), "Ctrl+H");
  });
  await p.close();

  p = await page({ total_mib: 1024 });
  await t("TF130", "Modo liviano: limita ventanas y páginas activas según perfil", async () => {
    const s = await state(p); assert(s.profile.id === "tv-ligero", s.profile.id);
    await p.evaluate(() => { NB.openBrowser("https://a.example/"); NB.openBrowser("https://b.example/"); NB.openBrowser("https://c.example/"); });
    const s2 = await state(p); assert(s2.windows.length === 2, "ventanas: " + s2.windows.length);
    assert(s2.browsers.filter((b) => !b.suspended).length === 1, "páginas activas: " + JSON.stringify(s2.browsers));
    assert(await p.locator(".nb-notice:has-text('permite 2 ventana')").count() === 1, "aviso de límite");
    await shot(p, "05-modo-liviano");
  });
  await t("TF133", "Wasm deshabilitado en perfil de TV", async () => {
    await p.keyboard.press("Control+w"); await p.click("#nb-icon-wasm"); assert(await p.locator("text=No disponible en el perfil").count() === 1, "debería estar bloqueado");
  });
  await p.close();

  p = await page({ total_mib: 4096, pss: 650, profile_hint: "laboratorio-x86_64" });
  await t("TF131", "Recuperar tras falta de memoria: cierra la página y ofrece restauración", async () => {
    await p.evaluate(() => { NB.openBrowser("https://a.example/"); NB.openBrowser("https://b.example/"); });
    await p.evaluate(() => NB.onNative({ type: "memory", level: "critico", pss_mib: 650 }));
    const s = await state(p); assert(s.browsers.every((b) => b.suspended), JSON.stringify(s.browsers));
    assert(await p.locator("button:has-text('Reanudar'):visible").count() >= 1, "sin opción de reanudar");
    await p.locator(".nb-window.nb-active button:has-text('Reanudar')").click();
    assert((await state(p)).browsers.some((b) => !b.suspended && b.opened), "no se reanudó");
    await shot(p, "06-memoria-critica");
  });
  await t("TF134", "Detener emulación Wasm libera el marco (perfil de laboratorio)", async () => {
    await p.evaluate(() => NB.apps.wasm());
    await p.click("text=Iniciar emulación"); assert(await p.locator(".nb-wasm-box iframe").count() === 1, "no inició");
    await p.click("text=Detener emulación"); assert(await p.locator(".nb-wasm-box iframe").count() === 0, "no liberó");
  });
  await t("TF132", "Sin conexión: aviso y funciones locales disponibles", async () => {
    await p.evaluate(() => NB.onNative({ type: "network", online: false }));
    assert(await p.locator("#nb-offline:visible").count() === 1, "aviso");
    const n = (await calls(p, "surfaceOpen")).length;
    await p.evaluate(() => NB.openBrowser("https://usbtv.win/"));
    assert((await calls(p, "surfaceOpen")).length === n, "no debe abrir sin red");
    await p.click("#nb-icon-bookmarks"); assert((await state(p)).windows.some((w) => w.app === "bookmarks"), "marcadores offline");
    await shot(p, "07-sin-conexion");
    await p.evaluate(() => NB.onNative({ type: "network", online: true }));
  });
  await p.close();

  p = await page();
  await t("TF099", "MI PC abre modal propio de acceso a Google Drive", async () => {
    await p.click("#nb-icon-mipc");
    await p.waitForSelector("#nb-mipc"); await p.waitForFunction(() => document.querySelector("#nb-mipc-state").textContent.includes("No hay ninguna cuenta"));
    assert(await p.locator("#nb-mipc button:has-text('Conectar con Google')").count() === 1, "botón");
    assert(await p.locator("#nb-mipc input[type=password]").count() === 0, "formulario de contraseña propio");
    await shot(p, "08-mipc-desconectado");
  });
  await t("TF100", "Conectar muestra autorización oficial (código para google.com/device)", async () => {
    await p.click("#nb-mipc button:has-text('Conectar con Google')");
    await p.waitForSelector(".nb-code"); assert(await p.locator(".nb-code").innerText() === "ABCD-EFGH", "código");
    assert((await p.locator(".nb-code-url").innerText()).startsWith("https://www.google.com/"), "url oficial");
    await shot(p, "09-mipc-codigo");
  });
  await t("TF101", "Cancelar conexión vuelve sin token ni sesión", async () => {
    await p.click("text=Cancelar conexión");
    await p.waitForFunction(() => document.querySelector("#nb-mipc-state").textContent.includes("No hay ninguna cuenta"));
    assert((await state(p)).drive.state === "disconnected", "estado");
    const ls = await p.evaluate(() => JSON.stringify(localStorage)); assert(!/token|ya29\.|refresh/i.test(ls), "token en localStorage");
  });
  await p.close();

  p = await page({ drive: "connected" });
  await t("TF102", "Cuenta conectada visible sin exponer token", async () => {
    await p.click("#nb-icon-mipc"); await p.waitForFunction(() => document.querySelector("#nb-mipc-state").textContent.includes("prueba@example.com"));
    const html = await p.content(); assert(!/ya29\.|access_token|refresh_token/.test(html), "token en DOM");
  });
  await t("TF104", "Listar archivos Drive con limitación de permiso informada", async () => {
    await p.click("text=Ver archivos"); await p.waitForSelector("[data-app=drive] .nb-item");
    assert(await p.locator("[data-app=drive] .nb-item").count() === 2, "archivos");
    assert(await p.locator("text=drive.file").count() >= 1, "limitación");
    await shot(p, "10-drive-lista");
  });
  await t("TF105", "Buscar archivos Drive", async () => {
    await p.fill("[data-app=drive] .nb-url", "notas"); await p.press("[data-app=drive] .nb-url", "Enter");
    await p.waitForFunction(() => document.querySelectorAll("[data-app=drive] .nb-item").length === 1);
    const c = await calls(p, "driveList"); assert(c[c.length - 1].args[0] === "notas", JSON.stringify(c));
  });
  await t("TF106", "Abrir archivo Drive con visor compatible", async () => {
    await p.click("button[aria-label='Abrir notas.txt']"); await p.waitForSelector("text=contenido de prueba");
  });
  await t("TF107", "Desconectar Google pide confirmación y limpia la sesión", async () => {
    await p.click("#nb-icon-mipc"); await p.click("text=Desconectar Google"); await p.click(".nb-modal[aria-label=Confirmar] button:has-text('Desconectar')");
    await p.waitForFunction(() => NB.state().drive.state === "disconnected");
    assert((await calls(p, "driveDisconnect")).length === 1, "llamada");
  });
  await p.close();

  p = await page({ drive: "no-config" });
  await t("TF103", "Sin cliente OAuth: modo enlace oficial a drive.google.com, sin simular API", async () => {
    await p.click("#nb-icon-mipc"); await p.waitForFunction(() => document.querySelector("#nb-mipc-state").textContent.includes("Modo enlace oficial"));
    await p.click("text=Abrir drive.google.com");
    const c = await calls(p, "openExternal"); assert(c.length === 1 && c[0].args[0] === "https://drive.google.com/", JSON.stringify(c));
    await shot(p, "11-mipc-enlace-oficial");
  });
  await p.close();

  p = await page();
  await t("TF123", "Descarga con consentimiento y estado real", async () => {
    await p.evaluate(() => NB.openBrowser("https://example.org/descarga"));
    await p.waitForSelector(".nb-modal:has-text('archivo.zip')");
    await shot(p, "12-descarga-consentimiento");
    await p.click("text=Guardar…");
    assert((await calls(p, "downloadAccept")).length === 1, "accept");
    await p.click("#nb-icon-downloads"); await p.waitForSelector("[data-app=downloads] .nb-item:has-text('descargando')");
  });
  await t("TF124", "Cancelar descarga", async () => {
    await p.click("[data-app=downloads] button:has-text('Cancelar')");
    await p.waitForSelector("[data-app=downloads] .nb-item:has-text('cancelada')");
  });
  await t("TF125", "Abrir archivo local con selector Android (separado de MI PC)", async () => {
    await p.click("#nb-icon-files"); await p.click("text=Elegir archivo…");
    await p.waitForSelector("text=video.mp4"); assert((await calls(p, "pickLocalFile")).length === 1, "picker");
  });
  await t("TF129", "Cambiar escala de interfaz", async () => {
    await p.click("#nb-icon-settings"); const before = await p.evaluate(() => parseFloat(getComputedStyle(document.body).fontSize));
    await p.click("button:has-text('150 %')"); const after = await p.evaluate(() => parseFloat(getComputedStyle(document.body).fontSize));
    assert(Math.abs(after / before - 1.5) < 0.05, before + " -> " + after);
    await shot(p, "13-configuracion-150");
  });
  await t("TF136", "Restablecer escritorio tras confirmación sin borrar marcadores ni Drive", async () => {
    await p.evaluate(() => NBStore.addBookmark("Conservar", "https://example.org/"));
    await p.click("text=Restablecer escritorio"); await p.click(".nb-modal button:has-text('Restablecer')");
    assert((await p.evaluate(() => NBStore.prefs().scale)) === 1, "escala");
    assert((await p.evaluate(() => NBStore.bookmarks().length)) === 1, "marcadores");
    assert((await calls(p, "driveDisconnect")).length === 0, "Drive tocado");
  });
  await t("TF135", "Privacidad explica almacenamiento, permisos y servicios", async () => {
    await p.keyboard.press("Control+w"); await p.click("#nb-icon-privacy");
    for (const s of ["drive.file", "Android Keystore".replace("Android Keystore", "almacén de claves"), "oauth2.googleapis.com", "DuckDuckGo"]) assert(await p.locator(`[data-app=privacy] >> text=${s}`).count() >= 1, s);
    await shot(p, "14-privacidad");
  });
  await t("RNF-errores", "Sin errores de JavaScript en las sesiones", async () => { assert(p.errors.length === 0, p.errors.join("; ")); });
  await p.close();

  await browser.close(); srv.close();
  const ok = results.filter((r) => r.result === "PASA").length;
  const summary = { suite: "notbrowser-escritorio", tipo_evidencia: "desarrollo (Chromium + anfitrión simulado)", fecha: new Date().toISOString(), pasa: ok, falla: results.length - ok, resultados: results };
  fs.writeFileSync(path.join(OUT, "resultados.json"), JSON.stringify(summary, null, 2) + "\n");
  console.log(`\n${ok}/${results.length} pruebas PASA`);
  process.exit(ok === results.length ? 0 : 1);
})().catch((e) => { console.error(e); process.exit(2); });
