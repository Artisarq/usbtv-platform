// Genera los PNG derivados de los SVG locales (iconos de la app y la imagen Open Graph).
// node tools/render_images.js   (requiere Playwright con Chromium)
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const root = path.join(__dirname, '..', 'src', 'static');
const fav = fs.readFileSync(path.join(root, 'assets/icons/favicon.svg'), 'utf8');

const og = `<!doctype html><html><head><meta charset="utf-8"><style>
html,body{margin:0;width:1200px;height:630px;background:#050912;font-family:system-ui,"Segoe UI",Roboto,sans-serif;color:#eef4ff;overflow:hidden}
.bg{position:absolute;inset:0;background:radial-gradient(700px 420px at 85% 10%,rgba(47,123,255,.35),transparent 60%),radial-gradient(500px 400px at 0% 100%,rgba(34,211,238,.18),transparent 60%)}
.c{position:absolute;left:80px;top:90px;width:640px}
.logo{display:flex;align-items:center;gap:18px;font-weight:800;font-size:44px;letter-spacing:.02em}
.logo svg{width:72px;height:72px}
h1{font-size:62px;line-height:1.08;margin:44px 0 20px;font-weight:800}
p{font-size:28px;color:#a3b3cf;margin:0}
.tag{position:absolute;left:80px;bottom:60px;font:600 20px ui-monospace,Menlo,monospace;letter-spacing:.12em;color:#22d3ee;text-transform:uppercase}
.tv{position:absolute;right:70px;top:150px;width:390px;height:250px;border-radius:18px;border:3px solid #2a3b5a;background:#0c1320;box-shadow:0 30px 80px rgba(47,123,255,.35)}
.scr{position:absolute;inset:18px;border-radius:6px;background:linear-gradient(135deg,#0b2a6b,#04122e);display:grid;grid-template-columns:repeat(3,1fr);gap:12px;padding:18px}
.scr i{border-radius:10px;background:#123a86}.scr i:first-child{background:linear-gradient(135deg,#2f7bff,#22d3ee)}
.usb{position:absolute;right:28px;top:300px;width:46px;height:30px;border-radius:6px;background:#2f7bff}
.stand{position:absolute;right:205px;top:400px;width:120px;height:40px;background:#1a2438;clip-path:polygon(20% 0,80% 0,100% 100%,0 100%)}
</style></head><body><div class="bg"></div>
<div class="c"><div class="logo">${fav.replace('<svg ', '<svg aria-hidden="true" ')}<span>USBTV</span></div>
<h1>Tu televisor merece una segunda vida.</h1><p>Un USB. Una nueva experiencia.</p></div>
<div class="tv"><div class="scr"><i></i><i></i><i></i><i></i><i></i><i></i></div></div><div class="usb"></div><div class="stand"></div>
<div class="tag">usbtv.win · proyecto en desarrollo</div></body></html>`;

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
  await p.setContent(og);
  await p.screenshot({ path: path.join(root, 'assets/images/og-usbtv.png') });
  for (const s of [192, 512]) {
    const q = await b.newPage({ viewport: { width: s, height: s }, deviceScaleFactor: 1 });
    await q.setContent(`<html><body style="margin:0;background:#050912">${fav.replace('<svg ', `<svg width="${s}" height="${s}" `)}</body></html>`);
    await q.screenshot({ path: path.join(root, `assets/icons/icon-${s}.png`), omitBackground: false });
  }
  await b.close();
  console.log('PNG generados');
})();
