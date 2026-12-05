// Prueba del bloque "Preparar un pendrive" en Chromium (Playwright). SIMULADO: el sistema operativo se imita
// cambiando el user agent; no se descarga ni se ejecuta nada.
// Uso: node tests/html/test_preparar_usb.js <carpeta website/src> <vars.json> [carpeta capturas]
//   vars.json: python3 usb-creator/app/sitio_instalador.py --zip-vars preparar-usb.vars.json [--publicada DIR] --salida vars.json
const { chromium } = require("playwright");
const fs = require("fs"), path = require("path"), http = require("http");

const [src, varsPath, capturas] = process.argv.slice(2);
const vars = JSON.parse(fs.readFileSync(varsPath, "utf8"));
let parcial = fs.readFileSync(path.join(src, "partials", "preparar-usb.html"), "utf8");
parcial = parcial.replace(/\{\{(\w+)\}\}/g, (m, k) => { if (!(k in vars)) throw new Error("variable sin valor: " + k); return vars[k]; });
const pagina = `<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Prueba</title></head><body style="margin:0;background:#1B1D1C">${parcial}</body></html>`;

const srv = http.createServer((req, res) => {
  if (req.url === "/" ) { res.writeHead(200, { "content-type": "text/html; charset=utf-8" }); return res.end(pagina); }
  const f = path.join(src, "static", decodeURIComponent(req.url.split("?")[0]));
  if (f.startsWith(path.join(src, "static")) && fs.existsSync(f)) {
    res.writeHead(200, { "content-type": f.endsWith(".css") ? "text/css" : "application/javascript" });
    return res.end(fs.readFileSync(f));
  }
  res.writeHead(404); res.end();
});

const UA = {
  windows: "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
  macos: "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
  linux: "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
  android: "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Mobile Safari/537.36",
};

let ok = 0, fallos = 0;
function check(cond, msg) { if (cond) { ok++; console.log("OK   " + msg); } else { fallos++; console.log("FALLO " + msg); } }

(async () => {
  await new Promise(r => srv.listen(0, "127.0.0.1", r));
  const url = `http://127.0.0.1:${srv.address().port}/`;
  const browser = await chromium.launch();
  for (const [so, ua] of Object.entries(UA)) {
    for (const ancho of [390, 1366]) {
      const ctx = await browser.newContext({ userAgent: ua, viewport: { width: ancho, height: 900 }, deviceScaleFactor: 1 });
      const p = await ctx.newPage();
      const errores = []; p.on("pageerror", e => errores.push(e.message)); p.on("console", m => m.type() === "error" && errores.push(m.text()));
      await p.goto(url);
      const r = await p.evaluate(() => ({
        visible: !document.getElementById("pu-detectado").hidden,
        texto: document.getElementById("pu-detectado-texto").textContent,
        botonOculto: document.getElementById("pu-boton-principal").hidden,
        href: document.getElementById("pu-boton-principal").getAttribute("href"),
        etiqueta: document.getElementById("pu-boton-principal").textContent,
        actual: [...document.querySelectorAll(".pu-opcion-actual")].map(e => e.dataset.so),
        desborde: document.documentElement.scrollWidth > window.innerWidth,
        fondoBoton: getComputedStyle(document.getElementById("pu-boton-principal")).backgroundColor,
        minFuente: Math.min(...[...document.querySelectorAll(".preparar-usb *")].filter(e => e.childNodes.length && [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())).map(e => parseFloat(getComputedStyle(e).fontSize))),
      }));
      const tag = `${so} ${ancho}px`;
      check(errores.length === 0, `${tag}: sin errores de JavaScript ${errores.join(" | ")}`);
      check(!r.desborde, `${tag}: sin desborde horizontal`);
      check(r.minFuente >= 13, `${tag}: letra mínima ${r.minFuente}px (>= 13)`);
      if (so === "android") {
        check(r.visible && r.botonOculto && /No reconocimos/.test(r.texto), `${tag}: en un teléfono no ofrece descarga destacada`);
        check(r.actual.length === 0, `${tag}: ninguna opción marcada como actual`);
      } else {
        check(r.visible && !r.botonOculto, `${tag}: muestra el botón principal`);
        check(r.href === vars["preparar_href_" + so], `${tag}: el botón apunta a ${r.href}`);
        check(r.etiqueta.includes(so === "macos" ? "macOS" : so === "windows" ? "Windows" : "Linux"), `${tag}: la etiqueta nombra el sistema ("${r.etiqueta}")`);
        check(r.actual.length === 1 && r.actual[0] === so, `${tag}: solo la opción ${so} queda marcada`);
        check(r.fondoBoton === "rgb(191, 191, 0)", `${tag}: botón primario en amarillo de foco`);
      }
      // foco visible con teclado
      await p.keyboard.press("Tab");
      const foco = await p.evaluate(() => { const e = document.activeElement; const s = getComputedStyle(e); return { tag: e.tagName, outline: s.outlineStyle + " " + s.outlineWidth + " " + s.outlineColor }; });
      check(foco.outline.startsWith("solid 3px rgb(191, 191, 0)"), `${tag}: foco de teclado visible (${foco.tag}: ${foco.outline})`);
      if (capturas) { fs.mkdirSync(capturas, { recursive: true }); await p.screenshot({ path: path.join(capturas, `preparar-usb-${so}-${ancho}.png`), fullPage: true }); }
      await ctx.close();
    }
  }
  // Sin JavaScript: las tres opciones visibles, bloque detectado oculto
  const ctx = await browser.newContext({ javaScriptEnabled: false, viewport: { width: 1366, height: 900 } });
  const p = await ctx.newPage(); await p.goto(url);
  const n = await p.locator(".pu-opcion > a.pu-boton[download]").count();
  const oculto = await p.locator("#pu-detectado").isHidden();
  check(n === 3 && oculto, "sin JavaScript: tres descargas visibles y sin bloque detectado");
  await browser.close(); srv.close();
  console.log(`\n${ok} correctas, ${fallos} fallidas`);
  process.exit(fallos ? 1 : 0);
})();
