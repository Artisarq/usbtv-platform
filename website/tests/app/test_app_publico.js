// Prueba pública de app.usbtv.win en un motor de Playwright: botón "Instalar USBTV", descarga real del
// instalador, guía animada de 6 pasos, aviso de veracidad, movimiento reducido y desbordes en 3 tamaños.
//   node website/tests/app/test_app_publico.js --motor firefox [--base https://app.usbtv.win]
// Informa por consola (los artefactos de Actions no siempre se pueden descargar). Errores de consola que
// vienen del beacon de Cloudflare Web Analytics se cuentan aparte: los inyecta Cloudflare y la CSP los bloquea.
// playwright se instala en website/tests/portal: se resuelve desde el directorio de trabajo
const pw = require(require.resolve('playwright', { paths: [process.cwd(), __dirname] }));
const arg = (n, d) => { const i = process.argv.indexOf('--' + n); return i > 0 ? process.argv[i + 1] : d; };
const BASE = arg('base', 'https://app.usbtv.win').replace(/\/$/, '');
const MOTOR = arg('motor', 'chromium');
let pass = 0, fail = 0;
const check = (n, ok, info) => { ok ? pass++ : fail++; console.log((ok ? 'PASS ' : 'FAIL ') + MOTOR + ' ' + n + (ok ? '' : ' :: ' + JSON.stringify(info))); };
const BEACON = /cloudflareinsights/;

(async () => {
  const b = await pw[MOTOR].launch();
  for (const vp of [{ width: 1440, height: 900 }, { width: 768, height: 1024 }, { width: 360, height: 800 }]) {
    const ctx = await b.newContext({ viewport: vp, acceptDownloads: true });
    const p = await ctx.newPage();
    const errs = [], beacon = [];
    p.on('console', m => { if (m.type() === 'error') (BEACON.test(m.text()) ? beacon : errs).push(m.text()); });
    p.on('pageerror', e => errs.push(String(e)));
    const t = vp.width + 'x' + vp.height;
    const r = await p.goto(BASE + '/', { waitUntil: 'load', timeout: 60000 });
    check(t + ': responde 200 con la plataforma', r.status() === 200 && r.headers()['x-usbtv-sitio'] === 'plataforma', r.status());
    check(t + ': CSP sin unsafe-inline', /script-src 'self'/.test(r.headers()['content-security-policy'] || '') && !/unsafe-inline/.test(r.headers()['content-security-policy'] || ''));
    const espera = p.waitForEvent('download', { timeout: 20000 }).catch(() => null);
    await p.click('#btn-instalar');
    const d = await espera;
    check(t + ': Instalar USBTV inicia la descarga del instalador', d && /^usbtv-preparar-(windows|macos|linux)-.+\.zip$/.test(d.suggestedFilename()), d && d.suggestedFilename());
    if (d) { const f = await d.failure(); check(t + ': la descarga termina sin error', f === null, f); }
    check(t + ': la guía arranca en el paso 1', (await p.getAttribute('#escena', 'data-paso')) === '1' && await p.isVisible('#guia-descarga'));
    await p.waitForTimeout(5600);
    check(t + ': la guía avanza sola al paso 2', (await p.getAttribute('#escena', 'data-paso')) === '2');
    await p.click('[data-accion="pausa"]');
    await p.click('#pasos li[data-paso="6"] .paso-btn');
    await p.waitForTimeout(3800);
    const op = await p.evaluate(() => getComputedStyle(document.querySelector('.e-captura')).opacity);
    check(t + ': paso 6 muestra la pantalla de USBTV OS', Number(op) > 0.9, op);
    const txt = await p.textContent('#instalar');
    check(t + ': dice que los pasos 4 a 6 están en implementación y la captura es de emulación', /En proceso de implementación/.test(txt) && /emulación/.test(txt));
    const sw = await p.evaluate(() => document.documentElement.scrollWidth);
    check(t + ': sin desborde horizontal', sw <= vp.width, sw);
    check(t + ': sin errores de JavaScript propios', errs.length === 0, errs.slice(0, 3));
    if (beacon.length) console.log('AVISO ' + MOTOR + ' ' + t + ': ' + beacon.length + ' error(es) del beacon de Cloudflare Web Analytics bloqueado por la CSP');
    await ctx.close();
  }
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 }, reducedMotion: 'reduce' });
  const p = await ctx.newPage();
  await p.goto(BASE + '/', { waitUntil: 'load', timeout: 60000 });
  await p.locator('#escena').scrollIntoViewIfNeeded();
  await p.waitForTimeout(6500);
  const an = await p.$$eval('#escena *', els => els.filter(e => getComputedStyle(e).animationName !== 'none').length);
  check('movimiento reducido: sin animaciones ni avance automático', an === 0 && (await p.getAttribute('#escena', 'data-paso')) === '1', an);
  await ctx.close();
  await b.close();
  console.log(`RESUMEN ${MOTOR} pass=${pass} fail=${fail}`);
  process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL ' + MOTOR + ': el motor se ejecutó completo :: ' + e.message); process.exit(1); });
