#!/usr/bin/env node
/* D69 · Prototipos comparativos medidos (sección 137 y 142): escritorio web, emulación Wasm (v86) e híbrido.
 * Mide en Chromium headless del laboratorio (x86_64): tiempo de inicio en frío (N repeticiones), memoria residente
 * (RSS sumado del árbol de procesos de Chromium, menos una línea base con about:blank), CPU durante 10 s y
 * liberación de memoria al detener la emulación. NO es una medición en televisor ni en Android.
 * Uso: node notbrowser/research/measure_prototypes.js [SALIDA.json] [N] */
"use strict";
const http = require("http"), fs = require("fs"), path = require("path");
const { chromium } = require("playwright");
const ROOT = path.resolve(__dirname, "..", "desktop");
const OUT = process.argv[2] || path.join(__dirname, "..", "..", "evidence", "notbrowser", "prototipos", "mediciones.json");
const N = parseInt(process.argv[3] || "5", 10);
const TYPES = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".css": "text/css", ".json": "application/json", ".wasm": "application/wasm" };

function serve() {
  return new Promise((res) => {
    const s = http.createServer((q, r) => {
      const p = path.join(ROOT, decodeURIComponent(q.url.split("?")[0]).replace(/^\/+/, ""));
      if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); }
      r.writeHead(200, { "Content-Type": TYPES[path.extname(p)] || "application/octet-stream" }); fs.createReadStream(p).pipe(r);
    }).listen(0, "127.0.0.1", () => res(s));
  });
}

function tree(pid) {
  const kids = {}; for (const d of fs.readdirSync("/proc")) { if (!/^\d+$/.test(d)) continue;
    try { const st = fs.readFileSync(`/proc/${d}/stat`, "utf8"); const pp = parseInt(st.slice(st.lastIndexOf(")") + 2).split(" ")[1], 10); (kids[pp] = kids[pp] || []).push(parseInt(d, 10)); } catch (e) {} }
  const out = [], st = [pid]; while (st.length) { const p = st.pop(); out.push(p); (kids[p] || []).forEach((k) => st.push(k)); } return out;
}
function rssMiB(pid) { let kb = 0; for (const p of tree(pid)) { try { const m = /VmRSS:\s+(\d+)/.exec(fs.readFileSync(`/proc/${p}/status`, "utf8")); if (m) kb += +m[1]; } catch (e) {} } return kb / 1024; }
function cpuTicks(pid) { let t = 0; for (const p of tree(pid)) { try { const s = fs.readFileSync(`/proc/${p}/stat`, "utf8").slice(0); const f = s.slice(s.lastIndexOf(")") + 2).split(" "); t += +f[11] + +f[12]; } catch (e) {} } return t; }
const HZ = 100;
function findPid(tag) {
  const c = [];
  for (const d of fs.readdirSync("/proc")) { if (!/^\d+$/.test(d)) continue; try { if (fs.readFileSync(`/proc/${d}/cmdline`, "utf8").split("\0").includes(tag)) c.push(+d); } catch (e) {} }
  // el proceso principal es el de menor pid entre los que llevan la marca (los hijos la heredan en algunos casos)
  if (!c.length) throw new Error("no encuentro el proceso de Chromium"); return Math.min(...c);
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
function pct(a, q) { const s = a.slice().sort((x, y) => x - y); return s[Math.min(s.length - 1, Math.ceil(q * s.length) - 1)]; }

(async () => {
  const srv = await serve(); const base = `http://127.0.0.1:${srv.address().port}/`;
  const fake = fs.readFileSync(path.join(__dirname, "..", "tests", "fake_host.js"), "utf8");
  const res = { fecha: new Date().toISOString(), tipo_evidencia: "laboratorio (Chromium headless x86_64, contenedor 4 vCPU); no Android ni TV", repeticiones: N, chromium: null, prototipos: {} };

  async function run(name, url, ready, cfg, extra) {
    const starts = [], rss = [], cpu = [];
    let after = null;
    for (let i = 0; i < N; i++) {
      const tag = "--nb-medicion=" + name + i + Date.now();
      const b = await chromium.launch({ args: [tag, "--js-flags=--expose-gc"] }); res.chromium = b.version();
      const pid = findPid(tag);
      const ctx = await b.newContext({ viewport: { width: 1280, height: 720 } });
      if (cfg) { await ctx.addInitScript(`window.__nbFakeCfg=${JSON.stringify(cfg)};`); await ctx.addInitScript(fake); }
      const p = await ctx.newPage(); await p.goto("about:blank"); await sleep(500);
      const r0 = rssMiB(pid);
      const t0 = Date.now(); await p.goto(base + url); await p.waitForFunction(ready, null, { timeout: 120000 }); starts.push(Date.now() - t0);
      if (extra) await extra(p);
      await sleep(1000); const c0 = cpuTicks(pid); await sleep(10000); const c1 = cpuTicks(pid);
      rss.push(rssMiB(pid) - r0); cpu.push(((c1 - c0) / HZ) / 10 * 100);
      if (name === "hibrido") { await p.click("text=Detener emulación"); await sleep(3000); await p.evaluate(() => window.gc && window.gc()); after = (after || []).concat([rssMiB(pid) - r0]); }
      await b.close();
    }
    res.prototipos[name] = { inicio_ms: { p50: pct(starts, 0.5), p95: pct(starts, 0.95), muestras: starts }, rss_extra_mib: { p50: +pct(rss, 0.5).toFixed(1), max: +Math.max(...rss).toFixed(1) }, cpu_pct_10s: { p50: +pct(cpu, 0.5).toFixed(1), max: +Math.max(...cpu).toFixed(1) } };
    if (after) res.prototipos[name].rss_tras_detener_mib = { p50: +pct(after, 0.5).toFixed(1) };
    console.log(name, JSON.stringify(res.prototipos[name]));
  }

  await run("escritorio_web", "index.html", () => document.documentElement.getAttribute("data-ready") === "1", { total_mib: 2048 });
  await run("wasm_v86", "wasm/wasm.html?mem=32", () => window.__nbWasm && window.__nbWasm.invitado_ms > 0);
  await run("hibrido", "index.html", () => document.documentElement.getAttribute("data-ready") === "1", { total_mib: 4096, profile_hint: "laboratorio-x86_64" }, async (p) => {
    const tw = Date.now(); await p.evaluate(() => NB.apps.wasm()); await p.click("text=Iniciar emulación");
    await p.waitForFunction(() => { const f = document.querySelector(".nb-wasm-box iframe"); return f && f.contentWindow.__nbWasm && f.contentWindow.__nbWasm.invitado_ms > 0; }, null, { timeout: 120000 });
    (res.hibrido_invitado_ms = res.hibrido_invitado_ms || []).push(Date.now() - tw);
  });
  const size = (p) => fs.statSync(path.join(ROOT, p)).size;
  res.tamanos_bytes = { escritorio: ["index.html", "css/notbrowser.css", "js/url.js", "js/store.js", "js/host.js", "js/focus.js", "js/keyboard.js", "js/wm.js", "js/desktop.js", "profiles.json"].reduce((a, f) => a + size(f), 0),
    wasm: ["wasm/wasm.html", "wasm/wasm.js", "wasm/wasm.css", "wasm/usbtv-demo.bin", "wasm/vendor/libv86.js", "wasm/vendor/v86.wasm", "wasm/vendor/seabios.bin", "wasm/vendor/vgabios.bin"].reduce((a, f) => a + size(f), 0) };
  fs.mkdirSync(path.dirname(OUT), { recursive: true });
  fs.writeFileSync(OUT, JSON.stringify(res, null, 2) + "\n");
  srv.close(); console.log("escrito", OUT);
})().catch((e) => { console.error(e); process.exit(1); });
