// Prueba de punta a punta de la interfaz grafica de USBTV Installer en Chromium (Playwright). SIMULADO:
// discos de un JSON y la grabacion de la imagen real 0.4.1 va a un archivo (pendrive virtual), nunca a un disco.
// Uso: node tests/html/test_installer_gui.js <simulacion.json> [carpeta capturas]
// Requiere USBTV_RAIZ y USBTV_CACHE (con la imagen ya descargada) en el entorno.
const { chromium } = require("playwright");
const { spawn } = require("child_process");
const path = require("path"), fs = require("fs");

const [sim, capturas] = process.argv.slice(2);
const SERV = path.join(__dirname, "..", "..", "usb-creator", "installer_gui", "servidor.py");
let ok = 0, fallos = 0;
const check = (c, m) => { if (c) { ok++; console.log("OK   " + m); } else { fallos++; console.log("FALLO " + m); } };

(async () => {
  const p = spawn("python3", [SERV, "--no-abrir", "--simulacion", sim], { env: process.env });
  const url = await new Promise((res, rej) => {
    p.stdout.on("data", d => { const m = String(d).match(/http:\/\/127\.0\.0\.1:\d+\/\?t=\S+/); if (m) res(m[0]); });
    p.stderr.on("data", d => process.stderr.write(d));
    setTimeout(() => rej(new Error("el servidor no arranco")), 15000);
  });
  const browser = await chromium.launch();
  const shot = async (pg, n) => capturas && (fs.mkdirSync(capturas, { recursive: true }), await pg.screenshot({ path: path.join(capturas, n), fullPage: true }));
  try {
    for (const ancho of [390, 1280]) {
      const ctx = await browser.newContext({ viewport: { width: ancho, height: 900 } });
      const pg = await ctx.newPage();
      const errores = []; pg.on("pageerror", e => errores.push(e.message)); pg.on("console", m => m.type() === "error" && errores.push(m.text()));
      await pg.goto(url);
      check(!(await pg.url()).includes("t="), `${ancho}: el código de sesión no queda en la dirección`);
      await pg.waitForSelector("#fabricante option[value='Samsung']", { state: "attached" });

      // TV piloto: no instalable
      await pg.selectOption("#fabricante", "Samsung");
      await pg.click("label[for='m-samsung-un28f4000-piloto']");
      await pg.waitForSelector("#paso-ficha:not([hidden])");
      check(await pg.locator("#ficha").innerText().then(t => /Nada que preparar todav/.test(t)), `${ancho}: TV piloto sin paquete instalable`);
      check(await pg.locator("#paso-descarga").isHidden(), `${ancho}: TV piloto no muestra descarga`);
      check(await pg.locator("#ficha").innerText().then(t => /Sin dato verificado todav.a: .*Procesador/.test(t)), `${ancho}: datos desconocidos declarados`);
      await shot(pg, `installer-gui-${ancho}-piloto.png`);

      // PC de laboratorio: imagen experimental
      await pg.selectOption("#fabricante", "Generico (no es TV)");
      await pg.click("label[for='m-usbtv-os-pc-x86_64-lab']");
      await pg.waitForSelector("#paso-pendrive:not([hidden])");
      check(await pg.locator("#descarga").innerText().then(t => /Firma válida/.test(t)), `${ancho}: estado de firma visible (firma válida)`);
      const aptos = await pg.locator("#pendrives input[name=destino]").evaluateAll(es => es.map(e => e.value));
      check(JSON.stringify(aptos) === '["/dev/sdb"]', `${ancho}: solo /dev/sdb es elegible (${aptos})`);
      check(await pg.locator("#excluidos li").count() === 3, `${ancho}: 3 discos excluidos con motivo`);
      await pg.click("#pendrives label.opcion");
      const boton = pg.locator("#preparar");
      check(await boton.isDisabled(), `${ancho}: botón deshabilitado sin confirmar`);
      await pg.fill("#confirmacion", "BORRAR sdb");
      check(await boton.isDisabled(), `${ancho}: sigue deshabilitado sin aceptar que es experimental`);
      await pg.check("#acepto-experimental");
      await pg.fill("#confirmacion", "borrar sdb");
      check(await boton.isDisabled(), `${ancho}: confirmación en minúsculas no sirve`);
      await pg.fill("#confirmacion", "BORRAR sdb");
      check(await boton.isEnabled(), `${ancho}: habilitado con confirmación exacta`);
      check((await boton.innerText()) === "Borrar sdb y preparar", `${ancho}: el botón dice qué hará`);
      await pg.waitForTimeout(300); // deja terminar la transicion de color de 120 ms
      const bg = await boton.evaluate(e => getComputedStyle(e).backgroundColor);
      check(bg === "rgb(191, 191, 0)", `${ancho}: acción primaria en amarillo de foco`);
      await shot(pg, `installer-gui-${ancho}-confirmar.png`);
      if (ancho === 1280) {
        await boton.click();
        await pg.waitForFunction(() => /Terminado|Detenido/.test(document.getElementById("estado-trabajo").textContent), null, { timeout: 300000 });
        const res = await pg.locator("#resultado").innerText();
        check(/Verificación OK/.test(res), "grabación simulada verificada (imagen real 0.4.1 en archivo)");
        check(/PRUEBA EXPERIMENTAL/.test(res), "instrucciones personalizadas con aviso experimental");
        await shot(pg, `installer-gui-${ancho}-resultado.png`);
      }
      // diagnostico y recuperacion
      await pg.click("#abrir-diagnostico");
      await pg.waitForSelector("#panel-diagnostico:not([hidden])");
      check(/Simulación/.test(await pg.locator("#diagnostico").innerText()), `${ancho}: diagnóstico informa simulación`);
      await pg.click("#abrir-recuperacion");
      await pg.waitForSelector("#panel-recuperacion:not([hidden])");
      check(await pg.locator("#recuperacion li").count() >= 3, `${ancho}: pasos de recuperación`);
      // foco de teclado visible
      await pg.keyboard.press("Tab"); await pg.keyboard.press("Tab");
      const o = await pg.evaluate(() => { const s = getComputedStyle(document.activeElement); return s.outlineStyle + " " + s.outlineWidth + " " + s.outlineColor; });
      check(o.startsWith("solid 3px rgb(191, 191, 0)"), `${ancho}: foco visible (${o})`);
      check(await pg.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${ancho}: sin desborde horizontal`);
      check(errores.length === 0, `${ancho}: sin errores de JavaScript ${errores.join(" | ")}`);
      await shot(pg, `installer-gui-${ancho}-paneles.png`);
      await ctx.close();
    }
  } finally {
    await browser.close(); p.kill();
  }
  console.log(`\n${ok} correctas, ${fallos} fallidas`);
  process.exit(fallos ? 1 : 0);
})().catch(e => { console.error(e); process.exit(2); });
