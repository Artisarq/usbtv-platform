// Prueba SIMULADA del Hello World web en Chromium de escritorio (no es el navegador de un TV).
// Verifica que la pagina carga, muestra el texto del hito y responde a teclas del control remoto
// (flechas, OK y numeros llegan como eventos keydown estandar).
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const file = 'file://' + path.resolve(__dirname, '../../platform-adapters/samsung-tizen/hello-world/index.html');
  const out = process.argv[2];
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  const errors = []; p.on('pageerror', e => errors.push(String(e)));
  await p.goto(file);
  const h1 = await p.textContent('h1');
  const res = [];
  const check = (n, ok) => { res.push((ok ? 'PASS ' : 'FAIL ') + n); };
  check('titulo del hito', h1 === 'ReSmart USB — Hello World');
  for (const [k, exp] of [['ArrowUp', 'ARRIBA'], ['ArrowDown', 'ABAJO'], ['ArrowLeft', 'IZQUIERDA'], ['ArrowRight', 'DERECHA'], ['Enter', 'OK'], ['7', 'NUMERO 7']]) {
    await p.keyboard.press(k);
    check('tecla ' + k, (await p.textContent('#k')) === 'Tecla: ' + exp);
  }
  check('sin errores JS', errors.length === 0);
  if (out) await p.screenshot({ path: out });
  await b.close();
  res.forEach(r => console.log(r));
  const fails = res.filter(r => r.startsWith('FAIL')).length;
  console.log(`RESUMEN pass=${res.length - fails} fail=${fails}`);
  process.exit(fails ? 1 : 0);
})();
