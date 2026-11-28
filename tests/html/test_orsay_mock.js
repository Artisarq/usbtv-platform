// Prueba SIMULADA con dobles de prueba (mocks) del adaptador Samsung Orsay de la app ReSmart TV.
// Se imitan Common.API.Widget/TVKeyValue/Plugin y el plugin SAMSUNG-INFOLINK-PLAYER. Verifica que la app
// llama a las APIs como indica el codigo de referencia citado en player.js/app.js. NO prueba el firmware real:
// si las APIs reales se comportan distinto, esta prueba no lo detecta.
// Uso: node test_orsay_mock.js <dir_app_orsay_construida>
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');

(async () => {
  const appDir = path.resolve(process.argv[2]);
  const srv = await new Promise(r => { const s = http.createServer((q, w) => {
    const f = path.join(appDir, decodeURIComponent(q.url.split('?')[0]));
    if (f.startsWith(appDir) && fs.existsSync(f) && fs.statSync(f).isFile()) { w.writeHead(200); fs.createReadStream(f).pipe(w); }
    else { w.writeHead(404); w.end(); } }).listen(0, '127.0.0.1', () => r(s)); });
  const base = `http://127.0.0.1:${srv.address().port}`;
  fs.writeFileSync(path.join(appDir, 'channels.json'), JSON.stringify([
    { name: 'TVN', url: 'http://tv.example/tvn/master.m3u8', group: 'Nacionales' },
    { name: 'Canal 13', url: 'http://tv.example/roto.m3u8', group: 'Nacionales' },
    { name: 'Canal 13 HD', url: 'http://tv.example/c13/index.m3u8', group: 'Nacionales' },
    { name: 'Radio X', url: 'http://tv.example/radio.mp3', group: 'Radios' }]));
  fs.writeFileSync(path.join(appDir, 'config.json'), JSON.stringify({ sources: [] }));

  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 960, height: 540 } });
  const errors = []; p.on('pageerror', e => errors.push(String(e)));
  await p.addInitScript(() => {
    const K = { KEY_LEFT: 4, KEY_RIGHT: 5, KEY_UP: 29460, KEY_DOWN: 29461, KEY_ENTER: 29443, KEY_RETURN: 88, KEY_RED: 108,
      KEY_CH_UP: 68, KEY_CH_DOWN: 65, KEY_0: 17, KEY_1: 101, KEY_2: 98, KEY_3: 6, KEY_4: 8, KEY_5: 9, KEY_6: 10, KEY_7: 12, KEY_8: 13, KEY_9: 14 };
    window.__calls = [];
    window.Common = { API: {
      Widget: function () { this.sendReadyEvent = () => __calls.push('sendReadyEvent');
        this.blockNavigation = () => __calls.push('blockNavigation'); this.sendReturnEvent = () => __calls.push('sendReturnEvent'); },
      TVKeyValue: function () { Object.assign(this, K); },
      Plugin: function () {} } };
    document.addEventListener('DOMContentLoaded', () => {
      const pl = document.getElementById('pluginPlayer');
      const fire = name => { const fn = name.split('.').reduce((o, k) => o && o[k], window); if (fn) fn(1000); };
      pl.SetDisplayArea = (x, y, w, h) => __calls.push(`SetDisplayArea:${x},${y},${w},${h}`);
      pl.Stop = () => __calls.push('Stop');
      pl.Play = u => { __calls.push('Play:' + u);
        setTimeout(() => fire(/roto/.test(u) ? pl.OnStreamNotFound : pl.OnRenderingComplete), 100); return true; };
    });
  });
  const res = []; const check = (n, c) => res.push((c ? 'PASS ' : 'FAIL ') + n);
  const key = async (code, n = 1) => { for (let i = 0; i < n; i++) await p.evaluate(c => {
    const e = new KeyboardEvent('keydown', { bubbles: true }); Object.defineProperty(e, 'keyCode', { get: () => c });
    document.dispatchEvent(e); }, code); };
  const calls = () => p.evaluate(() => window.__calls.slice());
  const st = () => p.evaluate(() => ({ screen: ReSmartState.screen, focus: ReSmartState.focus, cat: ReSmartState.cat, playing: ReSmartState.playing, url: ReSmartState.currentUrl }));

  await p.goto(`${base}/index.html`);
  await p.waitForFunction(() => window.ReSmartState && ReSmartState.channels.length === 3);
  let c = await calls();
  check('sendReadyEvent al iniciar', c.includes('sendReadyEvent'));
  check('modo de reproductor orsay', await p.evaluate(() => RSPlayer.mode()) === 'orsay');
  check('SetDisplayArea 960x540', c.includes('SetDisplayArea:0,0,960,540'));
  await key(29461, 2); // ABAJO x2 -> Nacionales
  check('tecla ABAJO de Samsung mueve el menu', (await st()).cat === 2);
  await key(5); await key(5); await key(29443); // DERECHA, DERECHA, OK -> TVN
  await p.waitForTimeout(300);
  c = await calls();
  check('OK reproduce y agrega |COMPONENT=HLS a la URL .m3u8', c.includes('Play:http://tv.example/tvn/master.m3u8|COMPONENT=HLS'));
  await key(29460); await p.waitForTimeout(9000); // ARRIBA -> Canal 13 roto -> reintentos -> alternativa
  c = await calls();
  check('error del plugin: reintenta y pasa a la fuente alternativa', c.includes('Play:http://tv.example/c13/index.m3u8|COMPONENT=HLS'));
  await key(88); let s = await st(); c = await calls();
  check('RETURN en el reproductor: blockNavigation y vuelve a la grilla', c.includes('blockNavigation') && s.screen === 'home' && c.includes('Stop'));
  await key(88); await key(29460, 2); await key(6); await p.waitForTimeout(1800); s = await st();
  check('tecla numerica KEY_3 abre el canal 3', s.screen === 'player' && s.playing === 2);
  c = await calls();
  check('URL no HLS se envia sin sufijo', c.includes('Play:http://tv.example/radio.mp3'));
  await key(88); await key(88); await key(88); c = await calls(); // reproductor -> grilla -> menu -> salir
  check('RETURN en el menu principal: sendReturnEvent (salir)', c.includes('sendReturnEvent'));
  check('sin errores JavaScript', errors.length === 0);
  await b.close(); srv.close();
  res.forEach(r => console.log(r)); if (errors.length) console.log(errors.join('\n'));
  const f = res.filter(r => r.startsWith('FAIL')).length; console.log(`RESUMEN pass=${res.length - f} fail=${f}`); process.exit(f ? 1 : 0);
})().catch(e => { console.error('FAIL excepcion', e); process.exit(1); });
