// Pruebas funcionales del sitio USBTV en Chromium (Playwright).
//   python3 tests/serve.py usbtv 8788 &   y luego   node tests/test_site.js http://127.0.0.1:8788
// Escribe capturas y un registro en tests/results/.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const BASE = (process.argv[2] || 'http://127.0.0.1:8788').replace(/\/$/, '');
const OUT = path.join(__dirname, 'results');
const SITE = path.join(__dirname, '..', 'usbtv');
fs.mkdirSync(OUT, { recursive: true });
const PAGES = ['/', '/descargas', '/compatibilidad', '/guia', '/privacidad', '/estado', '/investigacion', '/versiones', '/listas', '/faq', '/sostenibilidad'];
const VIEWPORTS = { escritorio: { width: 1366, height: 900 }, tablet: { width: 820, height: 1180 }, movil: { width: 390, height: 844 } };
const results = [];
let fails = 0;
function check(name, ok, info) {
  results.push({ name, ok: !!ok, info: info === undefined ? '' : String(info) });
  if (!ok) { fails++; }
  console.log((ok ? 'PASS ' : 'FAIL ') + name + (info !== undefined && !ok ? ' -> ' + info : ''));
}

async function newPage(browser, vp, opts = {}) {
  const ctx = await browser.newContext({ viewport: vp, deviceScaleFactor: opts.dsf || 1, javaScriptEnabled: opts.js !== false, reducedMotion: opts.reducedMotion || 'no-preference' });
  const page = await ctx.newPage();
  page._errors = []; page._external = [];
  page.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') { page._errors.push(m.type() + ': ' + m.text()); } });
  page.on('pageerror', e => page._errors.push('pageerror: ' + e.message));
  page.on('request', r => { const u = new URL(r.url()); if (!['127.0.0.1', 'localhost'].includes(u.hostname) && u.protocol !== 'data:') { page._external.push(r.url()); } });
  return { ctx, page };
}

(async () => {
  const browser = await chromium.launch();

  // 1. cabeceras de seguridad (servidor local que aplica _headers)
  const r0 = await fetch(BASE + '/');
  const csp = r0.headers.get('content-security-policy') || '';
  check('cabecera CSP presente', csp.includes("default-src 'none'") && csp.includes("script-src 'self'"), csp);
  check('cabecera X-Content-Type-Options', r0.headers.get('x-content-type-options') === 'nosniff');
  check('cabecera Referrer-Policy', r0.headers.get('referrer-policy') === 'no-referrer');
  check('cabecera X-Frame-Options', r0.headers.get('x-frame-options') === 'DENY');
  const r404 = await fetch(BASE + '/no-existe/ruta');
  check('ruta inexistente devuelve 404', r404.status === 404, r404.status);

  // 2. cada página en tres tamaños
  const linkSet = new Set();
  for (const [vpName, vp] of Object.entries(VIEWPORTS)) {
    for (const p of PAGES.concat(['/no-existe'])) {
      const { ctx, page } = await newPage(browser, vp);
      const resp = await page.goto(BASE + p, { waitUntil: 'networkidle' });
      const tag = `[${vpName}] ${p}`;
      check(`${tag} carga`, resp && (p === '/no-existe' ? resp.status() === 404 : resp.status() === 200), resp && resp.status());
      const errs = page._errors.filter(e => !(p === '/no-existe' && /status of 404/.test(e)));
      check(`${tag} sin errores ni avisos de consola (incluye CSP)`, errs.length === 0, errs.join(' | '));
      check(`${tag} sin recursos externos`, page._external.length === 0, page._external.join(' '));
      const ov = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
      check(`${tag} sin desplazamiento horizontal`, ov <= 0, ov + 'px');
      if (vpName === 'escritorio') {
        const seo = await page.evaluate(() => ({
          lang: document.documentElement.lang,
          title: document.title,
          desc: (document.querySelector('meta[name=description]') || {}).content || '',
          canon: (document.querySelector('link[rel=canonical]') || {}).href || '',
          og: !!document.querySelector('meta[property="og:title"]') && !!document.querySelector('meta[property="og:image"]'),
          h1: document.querySelectorAll('h1').length,
          ids: (() => { const s = {}, d = []; document.querySelectorAll('[id]').forEach(e => { if (s[e.id]) { d.push(e.id); } s[e.id] = 1; }); return d; })(),
          unlabeled: Array.from(document.querySelectorAll('input,select,textarea')).filter(e => !(e.labels && e.labels.length) && !e.getAttribute('aria-label')).map(e => e.id || e.name),
          emptyLinks: Array.from(document.querySelectorAll('a')).filter(a => !(a.textContent.trim() || a.getAttribute('aria-label'))).length,
          emptyButtons: Array.from(document.querySelectorAll('button')).filter(b => !(b.textContent.trim() || b.getAttribute('aria-label'))).length,
          imgsNoAlt: document.querySelectorAll('img:not([alt])').length,
          svgImgNoTitle: Array.from(document.querySelectorAll('svg[role=img]')).filter(s => !s.querySelector('title')).length,
          links: Array.from(document.querySelectorAll('a[href],link[href],script[src]')).map(e => e.href || e.src),
          headingOrder: (() => { let prev = 1, bad = []; document.querySelectorAll('main h1,main h2,main h3,main h4').forEach(h => { const n = +h.tagName[1]; if (n > prev + 1) { bad.push(h.textContent.trim().slice(0, 30)); } prev = n; }); return bad; })(),
        }));
        check(`${tag} lang es`, seo.lang.startsWith('es'));
        check(`${tag} título`, seo.title.length > 10 && seo.title.length <= 90, seo.title);
        check(`${tag} meta description`, seo.desc.length >= 50 && seo.desc.length <= 200, seo.desc.length);
        check(`${tag} canonical y Open Graph`, seo.canon.startsWith('https://app.usbtv.win') && seo.og, seo.canon);
        check(`${tag} un solo h1`, seo.h1 === 1, seo.h1);
        check(`${tag} jerarquía de títulos sin saltos`, seo.headingOrder.length === 0, seo.headingOrder.join(' | '));
        check(`${tag} ids únicos`, seo.ids.length === 0, seo.ids.join(','));
        check(`${tag} controles con etiqueta`, seo.unlabeled.length === 0, seo.unlabeled.join(','));
        check(`${tag} enlaces y botones con nombre`, seo.emptyLinks === 0 && seo.emptyButtons === 0, `${seo.emptyLinks}/${seo.emptyButtons}`);
        check(`${tag} imágenes con alternativa`, seo.imgsNoAlt === 0 && seo.svgImgNoTitle === 0);
        seo.links.forEach(l => linkSet.add(l.split('#')[0] + (l.includes('#') ? '#' + l.split('#')[1] : '')));
      }
      if (p !== '/no-existe') {
        const name = (p === '/' ? 'inicio' : p.slice(1)) + '-' + vpName;
        await page.screenshot({ path: path.join(OUT, `revision-${name}.png`), fullPage: true });
      }
      await ctx.close();
    }
  }

  // 3. enlaces internos y anclas
  const internal = [...linkSet].filter(l => l.startsWith(BASE));
  const external = [...linkSet].filter(l => !l.startsWith(BASE));
  const anchorCache = {};
  let broken = [];
  for (const l of internal) {
    const [url, hash] = l.split('#');
    const r = await fetch(url, { redirect: 'follow' });
    // el cuerpo se lee siempre: dejarlo sin consumir hace fallar a undici (assert(!this.paused)) con archivos grandes
    const body = await r.text();
    if (r.status !== 200) { broken.push(`${l} (${r.status})`); continue; }
    if (hash) {
      if (!(url in anchorCache)) { anchorCache[url] = body; }
      if (!anchorCache[url].includes(`id="${hash}"`)) { broken.push(`${l} (ancla inexistente)`); }
    }
  }
  check(`enlaces internos sin errores (${internal.length} revisados)`, broken.length === 0, broken.join(' | '));
  fs.writeFileSync(path.join(OUT, 'enlaces-externos.txt'), external.sort().join('\n') + '\n');
  check('enlaces externos solo a fuentes de evidencia (no se cargan como recursos)', external.every(e => /^https:\/\//.test(e)), external.filter(e => !/^https:\/\//.test(e)).join(' '));

  // 4. buscador de compatibilidad
  {
    const { ctx, page } = await newPage(browser, VIEWPORTS.escritorio);
    await page.goto(BASE + '/compatibilidad', { waitUntil: 'networkidle' });
    const data = JSON.parse(fs.readFileSync(path.join(SITE, 'data', 'compatibility.json'), 'utf8'));
    const total = data.modelos.length;
    const vis = () => page.$$eval('.model', els => els.filter(e => !e.hidden).map(e => e.dataset.id));
    check('compat: todas las fichas visibles al inicio', (await vis()).length === total, (await vis()).length);
    await page.fill('#q', 'samsung');
    const sams = data.modelos.filter(m => (m.fabricante + ' ' + m.modelo).toLowerCase().includes('samsung')).map(m => m.id).sort();
    check('compat: búsqueda "samsung"', JSON.stringify((await vis()).sort()) === JSON.stringify(sams), (await vis()).join(','));
    await page.fill('#q', 'sharp');
    check('compat: "sharp" encuentra el grupo Varios', (await vis()).includes('pend-otros'), (await vis()).join(','));
    await page.fill('#q', 'TIZEN');
    check('compat: búsqueda sin distinguir mayúsculas', (await vis()).includes('samsung-tizen-j-to-t'));
    await page.fill('#q', '');
    await page.selectOption('#f-cat', 'compatible_verificado');
    check('compat: filtro "Compatible verificado" devuelve 0', (await vis()).length === 0);
    check('compat: mensaje de sin resultados visible', await page.isVisible('#sin-resultados'));
    check('compat: URL compartible', page.url().includes('resultado=compatible_verificado'), page.url());
    await page.click('button[type=reset]');
    await page.waitForTimeout(50);
    check('compat: limpiar restaura todo', (await vis()).length === total);
    await page.fill('#f-anio', '2013');
    const v13 = await vis();
    check('compat: año 2013 incluye LG NetCast y Samsung Orsay', v13.includes('lg-netcast-usb-test') && v13.includes('samsung-orsay-2013-2014-f-h'), v13.join(','));
    check('compat: año 2013 excluye Samsung 2010', !v13.includes('samsung-internettv-2010'));
    await page.fill('#f-anio', '');
    await page.selectOption('#f-fab', 'LG');
    check('compat: filtro fabricante LG', (await vis()).every(id => id.startsWith('lg-')) && (await vis()).length === data.modelos.filter(m => m.fabricante === 'LG').length);
    await page.fill('#q', '<img src=x onerror=alert(1)>');
    check('compat: entrada maliciosa no ejecuta nada ni rompe la página', page._errors.length === 0 && (await vis()).length === 0);
    await page.goto(BASE + '/compatibilidad?fabricante=Samsung&resultado=en_investigacion', { waitUntil: 'networkidle' });
    check('compat: filtros desde la URL', (await vis()).length === data.modelos.filter(m => m.fabricante === 'Samsung' && m.categoria === 'en_investigacion').length);
    const prer = await page.$$eval('.model', e => e.length);
    check('compat: datos de la página = compatibility.json', prer === total);
    check('compat: ningún registro verificado sin prueba en TV real', data.modelos.every(m => m.categoria !== 'compatible_verificado' || m.pruebas_tv_real.exito > 0));
    await ctx.close();
  }

  // 5. verificador SHA-256 local
  {
    const { ctx, page } = await newPage(browser, VIEWPORTS.escritorio);
    await page.goto(BASE + '/descargas', { waitUntil: 'networkidle' });
    const up = JSON.parse(fs.readFileSync(path.join(SITE, 'updates.json'), 'utf8'));
    const latest = up.releases[0];
    check('descargas: hash en la página = updates.json', (await page.textContent('#hash-ultima')).trim() === latest.sha256);
    await page.setInputFiles('#archivo-verificar', path.join(SITE, latest.path));
    await page.waitForFunction(() => /coincide/i.test(document.getElementById('verify-out').textContent), null, { timeout: 15000 });
    const ok = await page.textContent('#verify-out');
    check('descargas: verificador acepta el archivo correcto', ok.startsWith('Coincide'), ok);
    await page.setInputFiles('#archivo-verificar', path.join(SITE, 'updates.json'));
    await page.waitForFunction(() => /NO coincide/.test(document.getElementById('verify-out').textContent), null, { timeout: 15000 });
    check('descargas: verificador rechaza un archivo distinto', true);
    const dl = await fetch(BASE + latest.path);
    const buf = Buffer.from(await dl.arrayBuffer());
    const h = require('crypto').createHash('sha256').update(buf).digest('hex');
    check('descargas: el ZIP servido coincide con su SHA-256', h === latest.sha256 && buf.length === latest.size_bytes, h);
    const n = await page.$$eval('a[href^="downloads/"]', a => a.map(x => x.getAttribute('href')));
    check('descargas: cada enlace de descarga apunta a un archivo real', n.every(href => fs.existsSync(path.join(SITE, href))), n.join(','));
    await ctx.close();
  }

  // 5b. inicio de la plataforma: "Instalar USBTV" descarga el instalador y pone en marcha la guía animada
  {
    const { ctx, page } = await newPage(browser, VIEWPORTS.escritorio);
    await page.goto(BASE + '/', { waitUntil: 'networkidle' });
    if (await page.$('#btn-instalar')) {
      const espera = page.waitForEvent('download', { timeout: 10000 }).catch(() => null);
      await page.click('#btn-instalar');
      const d = await espera;
      const zips = await page.$eval('#btn-instalar', b => ['windows', 'macos', 'linux'].map(s => b.getAttribute('data-zip-' + s)));
      check('instalar: el botón inicia la descarga de un instalador publicado', d && zips.some(z => z.endsWith('/' + d.suggestedFilename()) && fs.existsSync(path.join(SITE, z))), d && d.suggestedFilename());
      check('instalar: la guía arranca en el paso 1 y avisa la descarga', (await page.getAttribute('#escena', 'data-paso')) === '1' && await page.isVisible('#guia-descarga'));
      await page.click('#pasos li[data-paso="6"] .paso-btn');
      check('instalar: el paso 6 se marca como actual', (await page.getAttribute('#pasos li[data-paso="6"]', 'aria-current')) === 'step');
      const aviso = await page.textContent('#instalar');
      check('instalar: la guía dice que los pasos 4 a 6 están en implementación y que la captura es de emulación', /En proceso de implementación/.test(aviso) && /emulación/.test(aviso));
      await page.waitForFunction(() => document.getElementById('ind-tablero').getAttribute('data-estado') !== 'cargando', null, { timeout: 10000 }).catch(() => {});
      const ind = await page.evaluate(() => ({ estado: document.getElementById('ind-tablero').getAttribute('data-estado'),
        tv: document.getElementById('ind-tv').textContent, usb: document.getElementById('ind-usb').textContent }));
      // el servidor de prueba no tiene /api: las cifras deben quedar en "—" (nunca inventadas); con API deben ser números
      check('indicadores: cifras solo desde /api/contadores', ind.estado === 'error' ? ind.tv === '—' && ind.usb === '—' : /^\d[\d.]*$/.test(ind.tv) && /^\d[\d.]*$/.test(ind.usb), ind);
      check('indicadores: la ilustración dice que es conceptual', /no proporcional/.test(await page.textContent('#indicadores')));
    } else {
      check('instalar: (portal) sin guía de instalación en esta raíz', true);
    }
    await ctx.close();
  }

  // 5c. instalador según el sistema operativo: solo el del sistema detectado, los otros detrás de un botón
  for (const [so, ua] of [['macos', 'Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'],
                          ['windows', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36']]) {
    const ctx = await browser.newContext({ viewport: VIEWPORTS.escritorio, userAgent: ua });
    const page = await ctx.newPage();
    await page.goto(BASE + '/descargas', { waitUntil: 'networkidle' });
    const vis = await page.$$eval('.pu-opcion', a => a.filter(x => !x.hidden).map(x => x.dataset.so));
    check(`sistema (${so}): solo se ofrece su instalador`, vis.length === 1 && vis[0] === so, vis.join(','));
    const href = await page.getAttribute('#pu-boton-principal', 'href');
    check(`sistema (${so}): el botón principal descarga su ZIP`, new RegExp('preparar-' + so + '-').test(href || ''), href);
    await page.click('#pu-otro');
    const n = await page.$$eval('.pu-opcion', a => a.filter(x => !x.hidden).length);
    check(`sistema (${so}): "otros sistemas" muestra los tres`, n === 3 && (await page.getAttribute('#pu-otro', 'aria-expanded')) === 'true', n);
    await ctx.close();
  }
  {
    const { ctx, page } = await newPage(browser, VIEWPORTS.movil, { js: false });
    await page.goto(BASE + '/descargas');
    check('sin JS: se ven los tres instaladores', (await page.$$eval('.pu-opcion', a => a.filter(x => !x.hidden).length)) === 3);
    await ctx.close();
  }

  // 6. menú móvil y teclado
  {
    const { ctx, page } = await newPage(browser, VIEWPORTS.movil);
    await page.goto(BASE + '/', { waitUntil: 'networkidle' });
    check('móvil: menú oculto al inicio', !(await page.isVisible('#nav-principal')));
    await page.click('.nav-toggle');
    check('móvil: el botón abre el menú', await page.isVisible('#nav-principal') && (await page.getAttribute('.nav-toggle', 'aria-expanded')) === 'true');
    await page.keyboard.press('Escape');
    check('móvil: Escape cierra el menú', !(await page.isVisible('#nav-principal')));
    await page.screenshot({ path: path.join(OUT, 'usbtv-movil-inicio.png') });
    await ctx.close();
  }
  {
    const { ctx, page } = await newPage(browser, VIEWPORTS.escritorio);
    await page.goto(BASE + '/', { waitUntil: 'networkidle' });
    await page.keyboard.press('Tab');
    const f = await page.evaluate(() => document.activeElement.className + '|' + document.activeElement.textContent.trim());
    check('teclado: el primer Tab llega a "Saltar al contenido"', f.startsWith('skip'), f);
    await ctx.close();
  }

  // 7. sin JavaScript y con movimiento reducido
  {
    const { ctx, page } = await newPage(browser, VIEWPORTS.movil, { js: false });
    await page.goto(BASE + '/compatibilidad');
    check('sin JS: las fichas de compatibilidad siguen visibles', (await page.$$('.model')).length > 0);
    check('sin JS: la navegación sigue visible', await page.isVisible('#nav-principal'));
    await ctx.close();
  }
  {
    const { ctx, page } = await newPage(browser, VIEWPORTS.escritorio, { reducedMotion: 'reduce' });
    await page.goto(BASE + '/', { waitUntil: 'networkidle' });
    // DESIGN.md (Motion): el portal no tiene animaciones; solo transiciones de color de 120 ms, desactivadas aquí
    const an = await page.$$eval('*', els => els.filter(e => { const c = getComputedStyle(e); return c.animationName !== 'none' || (c.transitionDuration.split(',').some(d => parseFloat(d) > 0)); }).map(e => e.tagName + '.' + e.className));
    check('movimiento reducido: sin animaciones ni transiciones', an.length === 0, an.slice(0, 5).join(','));
    await ctx.close();
  }

  // 8. capturas para el informe (deviceScaleFactor 2)
  for (const [p, n] of [['/', 'inicio'], ['/descargas', 'descargas'], ['/compatibilidad', 'compatibilidad'], ['/guia', 'guia'], ['/privacidad', 'privacidad']]) {
    const { ctx, page } = await newPage(browser, VIEWPORTS.escritorio, { dsf: 2, reducedMotion: 'reduce' });
    await page.goto(BASE + p, { waitUntil: 'networkidle' });
    await page.screenshot({ path: path.join(OUT, `usbtv-${n}.png`) });
    if (p === '/') {
      await page.evaluate(() => document.getElementById('transparencia').scrollIntoView());
      await page.screenshot({ path: path.join(OUT, 'usbtv-indicadores.png') });
    }
    await ctx.close();
  }

  await browser.close();
  const pass = results.filter(r => r.ok).length;
  const stamp = new Date().toISOString();
  fs.writeFileSync(path.join(OUT, 'resultado-pruebas-sitio.json'), JSON.stringify({ fecha: stamp, base: BASE, total: results.length, pass, fail: fails, resultados: results }, null, 1));
  console.log(`RESUMEN pass=${pass} fail=${fails}`);
  process.exit(fails ? 1 : 0);
})().catch(e => { console.error(e); process.exit(2); });
