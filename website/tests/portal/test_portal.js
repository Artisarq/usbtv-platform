#!/usr/bin/env node
// Pruebas del portal usbtv.win y de su integracion con app.usbtv.win (Playwright, sin @playwright/test).
//
//   node test_portal.js --base http://127.0.0.1:8788 [--motores chromium,firefox,webkit] [--salida DIR] [--publico]
//
// Modo local (por defecto): las URL https://app.usbtv.win/... se resuelven contra el servidor local enviando
//   "Host: app.usbtv.win" (tests/serve.py imita functions/index.js). Sirve para probar antes de publicar.
// Modo --publico: --base es https://usbtv.win y app.usbtv.win se visita de verdad (DNS, HTTPS y certificados reales).
// Escribe capturas PNG, resultados.json y un resumen PASS/FAIL. Sale con 1 si algo falla.
"use strict";
const fs = require("fs");
const path = require("path");

function req(nombre) {
  try { return require(nombre); } catch (e) {
    return require(path.join(require("child_process").execSync("npm root -g").toString().trim(), nombre));
  }
}
const pw = req("playwright");

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const BASE = opt("--base", "http://127.0.0.1:8788").replace(/\/$/, "");
const MOTORES = opt("--motores", "chromium").split(",");
const SALIDA = path.resolve(opt("--salida", path.join(__dirname, "..", "results", "portal")));
const PUBLICO = args.includes("--publico");
const APP = "https://app.usbtv.win";
const VISTAS = [[360, 800], [390, 844], [768, 1024], [1024, 768], [1280, 800], [1440, 900], [1920, 1080]];
fs.mkdirSync(SALIDA, { recursive: true });

const res = [];
let pass = 0, fail = 0;
function ok(cond, nombre, detalle) {
  res.push({ ok: !!cond, nombre, detalle: detalle === undefined ? null : detalle });
  if (cond) pass++; else fail++;
  console.log(`${cond ? "PASS" : "FAIL"} ${nombre}${!cond && detalle !== undefined ? " :: " + JSON.stringify(detalle).slice(0, 400) : ""}`);
}

// en modo local, app.usbtv.win -> servidor local con la cabecera Host correcta
async function enrutarApp(ctx) {
  if (PUBLICO) return;
  await ctx.route(/^https:\/\/app\.usbtv\.win\//, async (route) => {
    const u = new URL(route.request().url());
    const r = await ctx.request.fetch(BASE + u.pathname + u.search, { headers: { Host: "app.usbtv.win" }, maxRedirects: 0 });
    const h = r.headers();
    if (h.location && h.location.startsWith("/")) h.location = APP + h.location;
    await route.fulfill({ status: r.status(), headers: h, body: await r.body() });
  });
}

// WebKit: al tomar una captura, Playwright inserta una hoja de estilo propia y la CSP del sitio la rechaza (un aviso
// por captura, linea 0 del documento). Solo esos avisos, y solo durante una captura, se cuentan aparte; cualquier
// otro error, o ese mismo aviso fuera de una captura, sigue haciendo fallar la prueba.
let enFoto = 0;
const AVISO_CAPTURA = "Refused to apply a stylesheet because its hash, its nonce, or 'unsafe-inline' does not appear in the style-src directive";
async function foto(fn) {
  enFoto++;
  try { return await fn(); } finally { await new Promise((r) => setTimeout(r, 100)); enFoto--; }
}

async function vigilar(page) {
  const errores = [], fallidos = [];
  page.on("pageerror", (e) => errores.push(e.message));
  page.on("console", (m) => {
    if (m.type() !== "error") return;
    const l = m.location() || {};
    if (enFoto && m.text().startsWith(AVISO_CAPTURA) && !l.lineNumber) { errores.avisosCaptura = (errores.avisosCaptura || 0) + 1; return; }
    errores.push(`${m.text()} @ ${l.url || "?"}:${l.lineNumber ?? "?"} [${errores.paso || "?"}]`);
  });
  page.on("response", (r) => { if (r.status() >= 400) fallidos.push(`${r.status()} ${r.url()}`); });
  page.on("requestfailed", (r) => fallidos.push(`fallo ${r.url()} ${r.failure() && r.failure().errorText}`));
  return { errores, fallidos };
}

async function desbordes(page) {
  return page.evaluate(() => {
    const doc = document.documentElement;
    const horizontal = doc.scrollWidth - doc.clientWidth;
    const cortados = [];
    for (const el of document.querySelectorAll("h1,h2,h3,p,a,button,summary,dt,dd,li,span,label,figcaption")) {
      const cs = getComputedStyle(el);
      if (cs.display === "none" || cs.visibility === "hidden" || el.closest("[hidden],.saltar,.comp-rango,.osd")) continue;
      if (el.offsetParent === null && cs.position !== "fixed") continue;
      if (el.scrollWidth > el.clientWidth + 1 && (cs.overflow === "hidden" || cs.overflowX === "hidden" || cs.textOverflow === "ellipsis")) {
        cortados.push(el.tagName + "." + el.className + ": " + el.textContent.trim().slice(0, 40));
      }
      // texto que se sale de su caja aunque no quede oculto (palabra larga en una columna angosta)
      if (!cs.display.startsWith("inline") && el.clientWidth > 0 && el.scrollWidth > el.clientWidth + 1 && cs.overflowX === "visible") {
        cortados.push("texto sale de su caja " + el.tagName + "." + el.className + ": " + el.textContent.trim().slice(0, 40));
      }
      const r = el.getBoundingClientRect();
      if (r.width > 0 && (r.right > doc.clientWidth + 1 || r.left < -1) && !el.closest(".barras,.tabla-desliza")) {
        cortados.push("fuera de pantalla " + el.tagName + "." + el.className + ": " + el.textContent.trim().slice(0, 40));
      }
    }
    // textos encimados: hijos de un mismo bloque que se superponen (p. ej. titulo y estado de una funcionalidad)
    for (const blq of document.querySelectorAll(".funcion, .ficha > div, .marcas li, .acciones, .recorrido li, .cabecera-in, .titulo-con-dato, .menu ul")) {
      const hijos = [...blq.children].filter((c) => c.offsetParent !== null && !c.hidden);
      for (let i = 0; i < hijos.length; i++) for (let j = i + 1; j < hijos.length; j++) {
        const a = hijos[i].getBoundingClientRect(), b = hijos[j].getBoundingClientRect();
        const ix = Math.min(a.right, b.right) - Math.max(a.left, b.left), iy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
        if (ix > 2 && iy > 2) cortados.push("encimados en " + blq.className + ": " + hijos[i].textContent.trim().slice(0, 25) + " / " + hijos[j].textContent.trim().slice(0, 25));
      }
    }
    return { horizontal, cortados: cortados.slice(0, 10) };
  });
}

// la cabecera es fija (sticky): para fotografiar una seccion entera se deja estatica un momento (solo la captura)
async function capturaSeccion(page, sel, archivo) {
  const el = await page.$(sel);
  if (!el) return false;
  await page.evaluate(() => { document.querySelector(".cabecera").style.position = "static"; });
  await el.scrollIntoViewIfNeeded();
  await foto(() => el.screenshot({ caret: "initial", path: archivo }));
  await page.evaluate(() => { document.querySelector(".cabecera").style.position = ""; });
  return true;
}

async function probarMotor(nombreMotor) {
  const motor = pw[nombreMotor];
  const nav = await motor.launch();
  const dir = path.join(SALIDA, nombreMotor);
  fs.mkdirSync(dir, { recursive: true });

  for (const [w, h] of VISTAS) {
    const ctx = await nav.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
    await enrutarApp(ctx);
    const page = await ctx.newPage();
    const v = await vigilar(page);
    const et = `${nombreMotor} ${w}x${h}`;
    v.errores.paso = "carga";
    const resp = await page.goto(BASE + "/", { waitUntil: "load" });
    ok(resp && resp.status() === 200, `${et}: portal responde 200`, resp && resp.status());
    await page.waitForTimeout(2300); // fin de la animacion del televisor
    v.errores.paso = "captura-hero";
    await foto(() => page.screenshot({ caret: "initial", path: path.join(dir, `${w}x${h}-hero.png`) }));
    v.errores.paso = "captura-pagina-completa";
    await foto(() => page.screenshot({ caret: "initial", path: path.join(dir, `${w}x${h}-pagina-completa.png`), fullPage: true }));
    v.errores.paso = "desbordes";
    const d = await desbordes(page);
    ok(d.horizontal <= 0, `${et}: sin desborde horizontal`, d.horizontal);
    ok(d.cortados.length === 0, `${et}: sin textos cortados, encimados ni fuera de pantalla`, d.cortados);

    // navegacion y menu movil
    v.errores.paso = "navegacion";
    await capturaSeccion(page, ".cabecera", path.join(dir, `${w}x${h}-navegacion.png`));
    const boton = page.locator(".menu-boton");
    if (await boton.isVisible()) {
      await page.evaluate(() => window.scrollTo(0, 0));
      await boton.click();
      ok(await page.locator("#menu").isVisible(), `${et}: el botón Menú abre el menú`);
      ok((await boton.getAttribute("aria-expanded")) === "true", `${et}: aria-expanded=true con el menú abierto`);
      await foto(() => page.screenshot({ caret: "initial", path: path.join(dir, `${w}x${h}-menu-movil.png`) }));
      await page.keyboard.press("Escape");
      ok(!(await page.locator("#menu").isVisible()), `${et}: Escape cierra el menú`);
    }

    if (w === 390 || w === 1440 || w === 768) {
      for (const [sel, n] of [["#funcionalidades", "funcionalidades"], ["#transformacion", "transformacion"],
        ["#compatibilidad", "compatibilidad"], ["#version", "version"], ["#preguntas", "preguntas"], [".pie", "footer"],
        ["#como-funciona", "como-funciona"], ["#sostenibilidad", "sostenibilidad"]]) {
        ok(await capturaSeccion(page, sel, path.join(dir, `${w}x${h}-${n}.png`)), `${et}: captura de ${n}`);
      }
      v.errores.paso = "estados";
      // estados interactivos: hover y foco en el boton principal, filtro activo, pregunta abierta, comparador
      const cta = page.locator('.hero [data-instalar="hero"]');
      await cta.scrollIntoViewIfNeeded();
      await cta.hover();
      await foto(() => cta.screenshot({ caret: "initial", path: path.join(dir, `${w}x${h}-estado-hover.png`) }));
      // foco por teclado (Firefox no aplica :focus-visible a un focus() programatico despues de usar el raton)
      await cta.focus();
      await page.keyboard.press("Shift+Tab");
      await page.keyboard.press("Tab");
      const foco = await cta.evaluate((e) => getComputedStyle(e).outlineStyle);
      ok(foco !== "none", `${et}: el botón principal muestra foco visible`, foco);
      await foto(() => page.locator(".hero").screenshot({ caret: "initial", path: path.join(dir, `${w}x${h}-estado-foco.png`) }));
      const filtros = page.locator("[data-filtro]");
      if (await filtros.count() > 1) {
        await filtros.nth(1).click();
        const visibles = await page.locator("[data-funciones] > li:not([hidden])").count();
        const esperadas = Number(await filtros.nth(1).locator(".cuenta").textContent());
        ok(visibles === esperadas, `${et}: el filtro muestra solo su estado`, { visibles, esperadas });
        await foto(() => page.locator("#funcionalidades").screenshot({ caret: "initial", path: path.join(dir, `${w}x${h}-estado-filtro.png`) }));
        await filtros.nth(0).click();
      }
      const det = page.locator(".faq details").first();
      await det.locator("summary").click();
      ok(await det.evaluate((e) => e.open), `${et}: una pregunta frecuente se abre`);
      await foto(() => page.locator("#preguntas").screenshot({ caret: "initial", path: path.join(dir, `${w}x${h}-estado-pregunta-abierta.png`) }));
      const rango = page.locator("[data-rango]");
      await rango.focus();
      for (let i = 0; i < 6; i++) await page.keyboard.press("ArrowLeft");
      const clip = await page.locator("[data-antes]").evaluate((e) => e.style.clipPath);
      ok(/inset\(0(px)? 5[6-9]%|inset\(0(px)? 56%/.test(clip), `${et}: el comparador responde al teclado`, clip);
      await foto(() => page.locator("[data-comparador]").screenshot({ caret: "initial", path: path.join(dir, `${w}x${h}-estado-comparador.png`) }));
    }

    const resumenErrores = {};
    for (const e of v.errores) resumenErrores[e.replace(/^.*?@/, "@")] = (resumenErrores[e.replace(/^.*?@/, "@")] || 0) + 1;
    ok(v.errores.length === 0, `${et}: sin errores de JavaScript`, { total: v.errores.length, por_paso: resumenErrores, primero: v.errores[0] });
    ok(v.fallidos.length === 0, `${et}: todos los recursos cargan`, v.fallidos);
    await ctx.close();
  }

  // Instalar USBTV: cada ubicacion lleva a app.usbtv.win (clic real, navegacion real)
  for (const [donde, vista] of [["menu", [1440, 900]], ["hero", [1440, 900]], ["como-funciona", [1440, 900]],
    ["funcionalidades", [1440, 900]], ["cierre", [1440, 900]], ["menu-movil", [390, 844]]]) {
    const ctx = await nav.newContext({ viewport: { width: vista[0], height: vista[1] } });
    await enrutarApp(ctx);
    const page = await ctx.newPage();
    await page.goto(BASE + "/");
    let sel = `[data-instalar="${donde}"]`;
    if (donde === "menu-movil") { await page.locator(".menu-boton").click(); sel = '[data-instalar="menu"]'; }
    const a = page.locator(sel);
    const href = await a.getAttribute("href");
    await a.scrollIntoViewIfNeeded();
    await Promise.all([page.waitForURL(/app\.usbtv\.win/, { timeout: 20000 }).catch(() => {}), a.click()]);
    const u = new URL(page.url());
    const titulo = await page.title();
    const plataforma = await page.locator("main#contenido").count();
    ok(u.hostname === "app.usbtv.win" && u.protocol === "https:" && href === APP + "/" && plataforma === 1
      && !/Tu televisor todavía tiene futuro/.test(await page.content()),
      `${nombreMotor}: "Instalar USBTV" (${donde}) abre la plataforma en app.usbtv.win`, { url: page.url(), href, titulo });
    if (donde === "hero") await foto(() => page.screenshot({ caret: "initial", path: path.join(dir, "destino-app.usbtv.win.png") }));
    await ctx.close();
  }

  // Comprobar mi televisor
  {
    const ctx = await nav.newContext({ viewport: { width: 1280, height: 800 } });
    await enrutarApp(ctx);
    const page = await ctx.newPage();
    await page.goto(BASE + "/");
    const a = page.locator("[data-comprobar]");
    await a.scrollIntoViewIfNeeded();
    await Promise.all([page.waitForURL(/app\.usbtv\.win\/compatibilidad/, { timeout: 20000 }).catch(() => {}), a.click()]);
    ok(page.url().startsWith(APP + "/compatibilidad") && (await page.locator("main").count()) === 1,
      `${nombreMotor}: "Comprobar mi televisor" abre la compatibilidad en app.usbtv.win`, page.url());
    await foto(() => page.screenshot({ caret: "initial", path: path.join(dir, "destino-compatibilidad.png") }));
    await ctx.close();
  }

  // teclado, movimiento reducido y sin JavaScript
  {
    const ctx = await nav.newContext({ viewport: { width: 1280, height: 800 } });
    const page = await ctx.newPage();
    await page.goto(BASE + "/");
    await page.keyboard.press("Tab");
    ok(await page.evaluate(() => document.activeElement && document.activeElement.classList.contains("saltar")),
      `${nombreMotor}: el primer Tab llega a "Saltar al contenido"`);
    let llego = false;
    for (let i = 0; i < 14 && !llego; i++) {
      await page.keyboard.press("Tab");
      llego = await page.evaluate(() => document.activeElement && document.activeElement.hasAttribute("data-instalar"));
    }
    ok(llego, `${nombreMotor}: con Tab se llega a "Instalar USBTV"`);
    await ctx.close();
    const ctx2 = await nav.newContext({ viewport: { width: 1280, height: 800 }, reducedMotion: "reduce" });
    const p2 = await ctx2.newPage();
    await p2.goto(BASE + "/");
    await p2.waitForTimeout(300);
    const anim = await p2.evaluate(() => document.getAnimations().filter((a) => a.playState === "running").length);
    ok(anim === 0, `${nombreMotor}: movimiento reducido sin animaciones en curso`, anim);
    ok(await p2.locator(".tele-pantalla img").evaluate((e) => getComputedStyle(e).opacity === "1"),
      `${nombreMotor}: movimiento reducido muestra la pantalla final`);
    await ctx2.close();
    const ctx3 = await nav.newContext({ viewport: { width: 390, height: 844 }, javaScriptEnabled: false });
    const p3 = await ctx3.newPage();
    await p3.goto(BASE + "/");
    ok(await p3.locator('#menu [data-instalar="menu"]').isVisible(), `${nombreMotor}: sin JS el enlace Instalar USBTV del menú sigue visible`);
    ok((await p3.locator("[data-funciones] > li:visible").count()) === (await p3.locator("[data-funciones] > li").count()),
      `${nombreMotor}: sin JS se ven todas las funcionalidades`);
    await ctx3.close();
  }

  // UI UX Pro Max: lista previa a la entrega (Pre-Delivery Checklist de su SKILL.md), adaptada a comprobaciones
  // automaticas. Reglas: touch-target-size / web-target-size, cursor-pointer, no-emoji-icons, heading-hierarchy,
  // primary-action, viewport-meta, readable-font-size, alt-text.
  for (const [w, h] of [[390, 844], [1440, 900]]) {
    const ctx = await nav.newContext({ viewport: { width: w, height: h } });
    const page = await ctx.newPage();
    await page.goto(BASE + "/");
    if (w === 390) await page.locator(".menu-boton").click();
    const u = await page.evaluate(() => {
      const visibles = [...document.querySelectorAll("a[href], button, summary, input")].filter((e) => {
        const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && !e.closest(".saltar");
      });
      const chicos = visibles.filter((e) => { const r = e.getBoundingClientRect(); return (r.width < 24 || r.height < 24) && !e.closest("p, dd, li:not(.pie li)") ; })
        .map((e) => `${e.tagName} ${e.textContent.trim().slice(0, 30)} ${Math.round(e.getBoundingClientRect().width)}x${Math.round(e.getBoundingClientRect().height)}`);
      const principales = [...document.querySelectorAll(".boton, .filtro, .menu-boton, .faq summary")].filter((e) => e.getBoundingClientRect().width > 0);
      const bajo44 = principales.filter((e) => e.getBoundingClientRect().height < 44).map((e) => e.textContent.trim().slice(0, 30));
      const sinCursor = visibles.filter((e) => e.tagName !== "INPUT" && getComputedStyle(e).cursor !== "pointer").map((e) => e.tagName + " " + e.textContent.trim().slice(0, 30));
      const emoji = /[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/u.test(document.body.innerText);
      const hs = [...document.querySelectorAll("main h1, main h2, main h3")].map((e) => Number(e.tagName[1]));
      let saltos = 0; for (let i = 1; i < hs.length; i++) if (hs[i] - hs[i - 1] > 1) saltos++;
      const h1 = document.querySelectorAll("h1").length;
      const vp = (document.querySelector('meta[name="viewport"]') || {}).content || "";
      const fuente = parseFloat(getComputedStyle(document.body).fontSize);
      const sinAlt = [...document.querySelectorAll("img")].filter((i) => !i.hasAttribute("alt")).length;
      const ctaPrincipal = new Set([...document.querySelectorAll("[data-instalar]")].map((a) => a.textContent.trim())).size;
      return { chicos, bajo44, sinCursor, emoji, saltos, h1, vp, fuente, sinAlt, ctaPrincipal };
    });
    const et = `${nombreMotor} ${w}x${h} UI UX Pro Max`;
    ok(u.chicos.length === 0, `${et}: objetivos táctiles de al menos 24×24 px (WCAG 2.5.8)`, u.chicos);
    ok(u.bajo44.length === 0, `${et}: botones principales de al menos 44 px de alto`, u.bajo44);
    ok(u.sinCursor.length === 0, `${et}: cursor de mano en todo lo que se puede pulsar`, u.sinCursor);
    ok(!u.emoji, `${et}: sin emojis usados como iconos`);
    ok(u.saltos === 0 && u.h1 === 1, `${et}: jerarquía de títulos sin saltos y un solo h1`, u);
    ok(/width=device-width/.test(u.vp) && !/user-scalable=no|maximum-scale=1\b/.test(u.vp), `${et}: viewport correcto sin bloquear el zoom`, u.vp);
    ok(u.fuente >= 16, `${et}: texto base de 16 px o más`, u.fuente);
    ok(u.sinAlt === 0, `${et}: todas las imágenes tienen texto alternativo`);
    ok(u.ctaPrincipal === 1, `${et}: una sola acción principal ("Instalar USBTV") repetida con el mismo texto`, u.ctaPrincipal);
    await ctx.close();
  }

  // axe-core (WCAG 2.0/2.1/2.2 A y AA)
  {
    const axe = fs.readFileSync(require.resolve("axe-core/axe.min.js"), "utf8");
    for (const [w, h] of [[390, 844], [1440, 900]]) {
      const ctx = await nav.newContext({ viewport: { width: w, height: h }, reducedMotion: "reduce", bypassCSP: true }); // solo para inyectar axe
      const page = await ctx.newPage();
      await page.goto(BASE + "/");
      await page.addScriptTag({ content: axe });
      const r = await page.evaluate(() => window.axe.run(document, {
        runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"] } }));
      const v = r.violations.map((x) => ({ id: x.id, impacto: x.impact, nodos: x.nodes.length, ej: x.nodes[0] && x.nodes[0].target }));
      fs.writeFileSync(path.join(dir, `axe-${w}x${h}.json`), JSON.stringify({ violations: r.violations, passes: r.passes.length, incomplete: r.incomplete.map((x) => x.id) }, null, 1));
      ok(v.length === 0, `${nombreMotor} ${w}x${h}: axe-core sin infracciones WCAG A/AA`, v);
      await ctx.close();
    }
  }

  // enlaces: todos los href del portal responden (internos y de app.usbtv.win)
  {
    const ctx = await nav.newContext();
    await enrutarApp(ctx);
    const page = await ctx.newPage();
    await page.goto(BASE + "/");
    const hrefs = await page.evaluate(() => [...new Set([...document.querySelectorAll("a[href]")].map((a) => a.href))]);
    const malos = [];
    for (const href of hrefs) {
      const u = new URL(href);
      if (u.hash && u.origin + u.pathname === new URL(BASE + "/").origin + "/") {
        if (u.hash.length > 1 && !(await page.$(u.hash))) malos.push(`ancla inexistente ${u.hash}`);
        continue;
      }
      // externos: se informan, no se prueban. LinkedIn responde 429/999 a cualquier cliente automatizado.
      if (u.hostname === "github.com" || u.hostname === "www.linkedin.com") continue;
      let r;
      if (u.hostname === "app.usbtv.win" && !PUBLICO) {
        r = await ctx.request.get(BASE + u.pathname, { headers: { Host: "app.usbtv.win" } });
      } else {
        r = await ctx.request.get(href);
      }
      if (r.status() !== 200) malos.push(`${r.status()} ${href}`);
    }
    ok(malos.length === 0, `${nombreMotor}: ${hrefs.length} enlaces del portal responden 200`, malos);
    ok(!(await page.$('a[href=""], a[href="#"], a:not([href])')), `${nombreMotor}: ningún enlace vacío ni botón ficticio`);
    await ctx.close();
  }
  await nav.close();
}

(async () => {
  for (const m of MOTORES) {
    try { await probarMotor(m); } catch (e) { ok(false, `${m}: el motor se ejecutó completo`, e.message.split("\n")[0]); }
  }
  const resumen = { fecha: new Date().toISOString(), base: BASE, modo: PUBLICO ? "publico" : "local", motores: MOTORES,
    vistas: VISTAS.map((v) => v.join("x")), pass, fail, resultados: res };
  fs.writeFileSync(path.join(SALIDA, "resultados.json"), JSON.stringify(resumen, null, 1));
  console.log(`RESUMEN pass=${pass} fail=${fail}`);
  process.exit(fail ? 1 : 0);
})();
