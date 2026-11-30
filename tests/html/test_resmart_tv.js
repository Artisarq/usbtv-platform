// Prueba SIMULADA de la app ReSmart TV en Chromium de escritorio (NO es el navegador de un TV Samsung,
// y el reproductor usado es <video> HTML5, no AVPlay). Uso:
//   node test_resmart_tv.js <dir_app_construida> <dir_media> [captura_prefijo]
// <dir_media> debe contener ok.webm y lista_remota.m3u (los crea scripts/run_all_tests.sh).
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');

function serve(roots) {
  return new Promise(res => {
    const s = http.createServer((req, rsp) => {
      const u = decodeURIComponent(req.url.split('?')[0]);
      for (const [prefix, dir] of roots) {
        if (u.startsWith(prefix)) {
          const f = path.join(dir, u.slice(prefix.length));
          if (f.startsWith(dir) && fs.existsSync(f) && fs.statSync(f).isFile()) {
            const type = f.endsWith('.webm') ? 'video/webm' : f.endsWith('.js') ? 'application/javascript' :
              f.endsWith('.css') ? 'text/css' : f.endsWith('.html') ? 'text/html' : 'application/octet-stream';
            rsp.writeHead(200, { 'Content-Type': type, 'Access-Control-Allow-Origin': '*' });
            return fs.createReadStream(f).pipe(rsp);
          }
        }
      }
      rsp.writeHead(404); rsp.end();
    }).listen(0, '127.0.0.1', () => res(s));
  });
}

(async () => {
  const [appDir, mediaDir, shot] = process.argv.slice(2);
  const srv = await serve([['/media/', path.resolve(mediaDir)], ['/app/', path.resolve(appDir)]]);
  const base = `http://127.0.0.1:${srv.address().port}`;
  const ok = `${base}/media/ok.webm`, bad = `${base}/media/no-existe.webm`;
  // canales empaquetados y fuente remota escritos para esta prueba
  fs.writeFileSync(path.join(appDir, 'channels.json'), JSON.stringify([
    { name: 'TVN', url: ok, group: 'Nacionales' },
    { name: 'Canal 13', url: bad, group: 'Nacionales' },
    { name: 'Canal 13 HD', url: ok + '?alt', group: 'Nacionales' },
    { name: 'TV Senado', url: ok + '?s', group: 'Institucional' },
    { name: 'Canal Caido', url: bad + '?x', group: 'Regionales' },
    { name: 'file local', url: 'file:///etc/passwd', group: 'x' }
  ]));
  // listas "usbtv.win" de prueba: indice firmado con una clave Ed25519 generada para esta prueba
  const crypto = require('crypto');
  const { publicKey, privateKey } = crypto.generateKeyPairSync('ed25519');
  const pub = publicKey.export({ format: 'der', type: 'spki' }).slice(-32).toString('base64');
  const listDir = path.join(mediaDir, 'listas'); fs.mkdirSync(listDir, { recursive: true });
  const publicar = (chile, serial, firmaMala) => {
    fs.writeFileSync(path.join(listDir, 'chile.m3u'), chile);
    for (const n of ['internacional', 'noticias', 'cultura']) fs.writeFileSync(path.join(listDir, n + '.m3u'), '#EXTM3U\n');
    const idx = { formato: 2, serial, listas: ['chile', 'internacional', 'noticias', 'cultura'].map(n => {
      const d = fs.readFileSync(path.join(listDir, n + '.m3u'));
      return { archivo: n + '.m3u', sha256: crypto.createHash('sha256').update(d).digest('hex') }; }) };
    const raw = Buffer.from(JSON.stringify(idx, null, 1));
    fs.writeFileSync(path.join(listDir, 'index.json'), raw);
    let sig = crypto.sign(null, raw, privateKey); if (firmaMala) sig[3] ^= 1;
    fs.writeFileSync(path.join(listDir, 'index.json.sig'), sig.toString('base64'));
  };
  const remota = fs.readFileSync(path.join(mediaDir, 'lista_remota.m3u'), 'utf8');
  publicar(remota, 10, false);
  // catalogo de USBTV Update de prueba (mismo formato que core/update/catalogo.py), firmado con la misma clave
  const updDir = path.join(mediaDir, 'update'); fs.mkdirSync(updDir, { recursive: true });
  const cat = Buffer.from(JSON.stringify({ formato: 1, serial: 7, generado: '2026-11-30T00:00:00+00:00', producto: 'USBTV', componentes: [
    { id: 'usbtv-app-web', nombre: 'app', version: '0.5.0', version_code: 500, min_version_code: 0,
      plataformas: ['samsung-tizen', 'samsung-orsay', 'lg-webos', 'android-tv', 'navegador'], arquitecturas: null,
      versiones_revocadas: [], plataformas_bloqueadas: {}, paquete: { arbol_sha256: 'a'.repeat(64), bytes: 1, archivos: 1, url: null } }] }, null, 1));
  fs.writeFileSync(path.join(updDir, 'catalogo.json'), cat);
  fs.writeFileSync(path.join(updDir, 'catalogo.json.sig'), crypto.sign(null, cat, privateKey).toString('base64'));
  fs.writeFileSync(path.join(appDir, 'config.json'), JSON.stringify({ app_version: '0.4.0', update_url: `${base}/media/update/`,
    lists_base: `${base}/media/listas/`, pubkeys: [pub], refresh_hours: 6 }));

  const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
  const ctx = await b.newContext({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  const p = await ctx.newPage();
  const errors = []; p.on('pageerror', e => errors.push(String(e)));
  const res = []; const check = (n, c) => res.push((c ? 'PASS ' : 'FAIL ') + n);
  const st = () => p.evaluate(() => { const S = window.ReSmartState; return { screen: S.screen, cat: S.cat, focus: S.focus, idx: S.idx, n: S.channels.length, view: S.view.map(c => c.name), fav: S.favorites.slice(), status: document.getElementById('status').textContent, playing: S.playing, alts: S.channels.map(c => c.name + ':' + c.alts.length) }; });
  const key = async (k, n = 1) => { for (let i = 0; i < n; i++) await p.keyboard.press(k); };

  await p.goto(`${base}/app/index.html`);
  await p.waitForFunction(() => window.ReSmartState && window.ReSmartState.channels.length >= 5, null, { timeout: 10000 });
  let s = await st();
  check('carga lista empaquetada y rechaza file://', !s.view.includes('file local'));
  check('agrupa "Canal 13 HD" como fuente alternativa de "Canal 13"', s.alts.includes('Canal 13:1'));
  await p.waitForFunction(() => window.ReSmartState.channels.some(c => c.name === 'Radio Remota'), null, { timeout: 10000 });
  s = await st();
  check('incorpora la fuente remota M3U', s.view.includes('Radio Remota'));
  check('clasifica TV Senado como institucional', await p.evaluate(() => window.ReSmartState.channels.find(c => c.name === 'TV Senado').category === 'institucional'));

  // menu -> categoria Nacionales (indice 2)
  await key('ArrowDown', 2); s = await st();
  check('categoria Nacionales filtra', s.view.join(',') === 'Canal 13,TVN');
  await key('ArrowRight'); s = await st();
  check('foco pasa a la grilla', s.focus === 'grid' && s.idx === 0);
  if (shot) await p.screenshot({ path: shot + '-inicio.png' });

  // reproducir TVN (segundo): derecha + OK
  await key('ArrowRight'); await key('Enter');
  await p.waitForFunction(() => document.getElementById('video').currentTime > 0.5, null, { timeout: 15000 });
  s = await st();
  check('reproduce TVN (el video avanza)', s.screen === 'player' && s.view[s.playing] === 'TVN');
  if (shot) await p.screenshot({ path: shot + '-reproduciendo.png' });

  // favorito desde el overlay: OK con overlay visible y boton 0
  await key('Enter'); s = await st();
  check('agrega favorito desde el reproductor', s.fav.includes(ok));

  // canal anterior (Canal 13, roto) -> reintentos -> fuente alternativa
  await key('ArrowUp');
  await p.waitForFunction(() => window.ReSmartState.currentUrl.indexOf('?alt') > 0 && document.getElementById('video').currentTime > 0.5, null, { timeout: 30000 });
  check('canal roto: reintenta y pasa a la fuente alternativa', true);

  // volver
  await key('Escape'); s = await st();
  check('Volver regresa a la grilla', s.screen === 'home' && s.focus === 'grid');

  // canal sin alternativa -> mensaje de no disponible
  await key('Escape'); await key('ArrowDown'); // menu -> Regionales
  s = await st();
  check('categoria Regionales', s.view.join(',') === 'Canal Caido');
  await key('ArrowRight'); await key('Enter');
  await p.waitForFunction(() => /no disponible/.test(document.getElementById('status').textContent), null, { timeout: 30000 });
  check('canal caido sin alternativa muestra "no disponible"', true);
  await key('Escape');

  // seleccion por numero: categoria Todos, tecla 3
  await key('Escape'); await key('ArrowUp', 3); s = await st();
  check('vuelve a Todos', s.cat === 0);
  await key('3'); await p.waitForTimeout(1800); s = await st();
  check('numero 3 abre el tercer canal', s.screen === 'player' && s.playing === 2);
  await key('Escape');

  // persistencia de favoritos tras recargar
  await p.reload();
  await p.waitForFunction(() => window.ReSmartState && window.ReSmartState.channels.length >= 5);
  s = await st();
  check('favoritos persisten tras reiniciar la app', s.fav.includes(ok));
  await key('ArrowDown'); s = await st();
  check('categoria Favoritos muestra TVN', s.view.join(',') === 'TVN');

  // diagnostico
  await key('ArrowUp', 2); s = await st();
  const diag = await p.textContent('#grid');
  check('pantalla de diagnostico', s.cat === 10 && /Canales cargados/.test(diag) && /index.json/.test(diag));
  check('USBTV Core identifica la plataforma (navegador de escritorio)', /Plataforma \(USBTV Core\)navegador/.test(diag));
  check('USBTV Update: catalogo firmado verificado y version nueva informada',
    /verificado \(serial 7\)/.test(diag) && /Hay una versión nueva \(publicada: 0\.5\.0\)/.test(diag));
  if (shot) await p.screenshot({ path: shot + '-diagnostico.png' });

  // listas usbtv: lista manipulada (hash distinto) -> se conserva la ultima valida
  // (el indice firmado anuncia una lista nueva, pero el servidor entrega otra distinta)
  publicar(remota + '#EXTINF:-1,Canal Legitimo\nhttp://127.0.0.1:1/l.m3u8\n', 11, false);
  fs.writeFileSync(path.join(listDir, 'chile.m3u'), remota + '#EXTINF:-1,Canal Intruso\nhttp://127.0.0.1:1/x.m3u8\n');
  await p.reload(); await p.waitForFunction(() => window.ReSmartState && (window.ReSmartState.sources || []).length > 1, null, { timeout: 10000 });
  s = await st(); let src = await p.evaluate(() => JSON.stringify(window.ReSmartState.sources));
  check('lista manipulada: se rechaza y se usa la ultima valida', !s.alts.some(a => a.startsWith('Canal Intruso')) && s.alts.some(a => a.startsWith('Radio Remota')) && /hash distinto/.test(src));
  // indice con firma invalida -> rechazado
  publicar(remota + '#EXTINF:-1,Canal Firma Mala\nhttp://127.0.0.1:1/y.m3u8\n', 12, true);
  await p.reload(); await p.waitForFunction(() => window.ReSmartState && (window.ReSmartState.sources || []).length > 1, null, { timeout: 10000 });
  s = await st(); src = await p.evaluate(() => JSON.stringify(window.ReSmartState.sources));
  check('indice con firma invalida: rechazado', !s.alts.some(a => a.startsWith('Canal Firma Mala')) && /firma invalida/.test(src));
  // indice viejo (serial menor) firmado correctamente -> rechazado (reversion)
  publicar(remota + '#EXTINF:-1,Canal Viejo\nhttp://127.0.0.1:1/z.m3u8\n', 5, false);
  await p.reload(); await p.waitForFunction(() => window.ReSmartState && (window.ReSmartState.sources || []).length > 1, null, { timeout: 10000 });
  s = await st(); src = await p.evaluate(() => JSON.stringify(window.ReSmartState.sources));
  check('indice con serial anterior: rechazado', !s.alts.some(a => a.startsWith('Canal Viejo')) && /mas antiguo/.test(src));
  // lista nueva valida -> se detecta el cambio y se actualiza
  publicar(remota + '#EXTINF:-1,Canal Nuevo Valido\nhttp://127.0.0.1:1/n.m3u8\n', 13, false);
  await p.reload(); await p.waitForFunction(() => window.ReSmartState && window.ReSmartState.channels.some(c => c.name === 'Canal Nuevo Valido'), null, { timeout: 10000 });
  src = await p.evaluate(() => JSON.stringify(window.ReSmartState.sources));
  check('lista modificada y firmada: se actualiza', /modificada y actualizada/.test(src));
  // servidor sin la lista -> respaldo
  fs.renameSync(path.join(listDir, 'index.json'), path.join(listDir, 'index.json.off'));
  await p.reload(); await p.waitForFunction(() => window.ReSmartState && (window.ReSmartState.sources || []).length > 1, null, { timeout: 10000 });
  s = await st(); src = await p.evaluate(() => JSON.stringify(window.ReSmartState.sources));
  check('sin conexion al indice: usa la cache', s.alts.some(a => a.startsWith('Canal Nuevo Valido')) && /sin conexion/.test(src));
  fs.renameSync(path.join(listDir, 'index.json.off'), path.join(listDir, 'index.json'));

  check('sin errores JavaScript', errors.length === 0);
  await b.close(); srv.close();
  res.forEach(r => console.log(r));
  if (errors.length) console.log(errors.join('\n'));
  const fails = res.filter(r => r.startsWith('FAIL')).length;
  console.log(`RESUMEN pass=${res.length - fails} fail=${fails}`);
  process.exit(fails ? 1 : 0);
})().catch(e => { console.error('FAIL excepcion', e); process.exit(1); });
