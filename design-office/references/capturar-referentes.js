// Captura reproducible de los referentes visuales con Playwright (1440x900 y 390x844).
// Uso: node capturar-referentes.js <carpeta>. Las capturas son material de estudio interno: no se publican en el sitio
// ni se versionan en este repositorio publico (quedan como artefacto de Actions y en la copia local del proyecto).
const {chromium}=require(process.env.PW || 'playwright');const fs=require('fs');
const out=process.argv[2];
const sitios=[["chromeos-flex","https://chromeenterprise.google/os/chromeosflex/"],["back-market","https://www.backmarket.com/en-us"],["libreelec","https://libreelec.tv/"],["coreelec","https://coreelec.org/"],["lineageos","https://lineageos.org/"],["balena-etcher","https://etcher.balena.io/"],["kodi","https://kodi.tv/"],["google-tv-streamer","https://store.google.com/us/product/google_tv_streamer"],["roku","https://www.roku.com/"],["xiaomi-tv-stick-4k","https://www.mi.com/global/product/xiaomi-tv-stick-4k/"],["xiaomi-tv-stick-4k-alt","https://www.mi.com/uk/product/xiaomi-tv-stick-4k/"],["ifixit","https://www.ifixit.com/"],["fairphone","https://www.fairphone.com/en"]];
(async()=>{const b=await chromium.launch();const res=[];
for(const [n,u] of sitios){const p=await b.newPage({viewport:{width:1440,height:900},userAgent:'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'});
 let r={id:n,url:u,fecha:new Date().toISOString()};
 try{const resp=await p.goto(u,{waitUntil:'domcontentloaded',timeout:30000});await p.waitForTimeout(3500);r.http=resp&&resp.status();r.titulo=await p.title();
  await p.screenshot({path:`${out}/${n}-1440x900.png`});await p.setViewportSize({width:390,height:844});await p.waitForTimeout(800);await p.screenshot({path:`${out}/${n}-390x844.png`});r.ok=!!r.http&&r.http<400;}
 catch(e){r.ok=false;r.error=e.message.split('\n')[0]}
 console.log(JSON.stringify(r));res.push(r);await p.close();}
fs.writeFileSync(`${out}/capturas.json`,JSON.stringify(res,null,1));await b.close();})();
