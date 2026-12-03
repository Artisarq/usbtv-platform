#!/usr/bin/env node
// Lighthouse (código abierto) sobre una URL, en móvil y escritorio, 3 corridas cada uno; se informa la mediana.
//   node lighthouse.js <url> <carpeta-salida>
// Usa el Chromium de Playwright. Registra puntuaciones reales; no redondea hacia arriba ni descarta corridas.
"use strict";
const fs = require("fs");
const path = require("path");

(async () => {
  const url = process.argv[2] || "http://127.0.0.1:8789/";
  const out = path.resolve(process.argv[3] || "resultados-lighthouse");
  fs.mkdirSync(out, { recursive: true });
  const { default: lighthouse, desktopConfig } = await import("lighthouse");
  const chromeLauncher = await import("chrome-launcher");
  const { chromium } = require("playwright");
  const chrome = await chromeLauncher.launch({ chromePath: chromium.executablePath(),
    chromeFlags: ["--headless=new", "--no-sandbox", "--disable-gpu"] });
  const cats = ["performance", "accessibility", "best-practices", "seo"];
  const resumen = { url, fecha: new Date().toISOString(), lighthouse: require("lighthouse/package.json").version, modos: {} };
  for (const modo of ["movil", "escritorio"]) {
    const corridas = [];
    for (let i = 0; i < 3; i++) {
      const r = await lighthouse(url, { port: chrome.port, output: ["json", "html"], onlyCategories: cats, logLevel: "error" },
        modo === "escritorio" ? desktopConfig : undefined);
      const lhr = r.lhr;
      fs.writeFileSync(path.join(out, `lighthouse-${modo}-${i + 1}.html`), r.report[1]);
      fs.writeFileSync(path.join(out, `lighthouse-${modo}-${i + 1}.json`), r.report[0]);
      corridas.push(Object.fromEntries(cats.map((c) => [c, Math.round(lhr.categories[c].score * 100)]))
        );
      corridas[i].lcp_ms = Math.round(lhr.audits["largest-contentful-paint"].numericValue);
      corridas[i].cls = lhr.audits["cumulative-layout-shift"].numericValue;
      corridas[i].tbt_ms = Math.round(lhr.audits["total-blocking-time"].numericValue);
    }
    const med = (k) => corridas.map((c) => c[k]).sort((a, b) => a - b)[1];
    resumen.modos[modo] = { corridas, mediana: Object.fromEntries([...cats, "lcp_ms", "cls", "tbt_ms"].map((k) => [k, med(k)])) };
    console.log(modo, JSON.stringify(resumen.modos[modo].mediana));
  }
  await chrome.kill();
  fs.writeFileSync(path.join(out, "resumen.json"), JSON.stringify(resumen, null, 1));
})().catch((e) => { console.error(e); process.exit(1); });
