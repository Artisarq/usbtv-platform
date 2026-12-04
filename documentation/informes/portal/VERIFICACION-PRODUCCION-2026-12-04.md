# Verificación en producción · 4-dic-2026

Publicación: PR #12 fusionado (commit 5e09dc0), workflow "Publicar usbtv.win" corrida 47259664036 (deployment `2c1908f5.usbtv-5da.pages.dev`). Verificación: workflow `verificar-produccion.yml`, corrida 47260117172 (GitHub Actions, red pública).

## DNS, HTTPS y certificados

| Dominio | DNS (Cloudflare, proxied) | Certificado | HTTPS |
|---|---|---|---|
| usbtv.win | 104.21.15.61, 172.67.161.192 | CN usbtv.win, Google Trust Services WE1, vence 28-feb-2027 | 200, portal |
| www.usbtv.win | mismas IP | CN www.usbtv.win, WE1, vence 4-mar-2027 | 200 |
| app.usbtv.win | mismas IP | CN app.usbtv.win, WE1, vence 4-mar-2027 | 200, plataforma (`X-USBTV-Sitio: plataforma`) |

Los CNAME `app` y `www` → `usbtv-5da.pages.dev` se crearon el 4-dic-2026 a las 02:45 UTC con la API de Cloudflare. No se modificó el registro existente de `usbtv.win`. No existió nunca un registro `smartv.usbtv.win`, así que no hace falta redirección desde ese nombre.

## Botón "Instalar USBTV"

En `https://usbtv.win/`, los cinco botones de la página (menú, hero, cómo funciona, funcionalidades, cierre) apuntan a `https://app.usbtv.win/`. El del menú móvil es el mismo enlace del menú.

## Rutas (en app.usbtv.win y en usbtv.win)

`/`, `/descargas`, `/compatibilidad`, `/guia`, `/estado`, `/investigacion`, `/versiones`, `/faq`, `/sostenibilidad`, `/privacidad`, `/updates.json`, `/data/compatibility.json`, `/sitemap-app.xml` y `/robots.txt` responden 200 en los dos dominios. `/listas` responde 302 hacia `/guia#guardian`, una redirección prevista en `_redirects` desde antes de este cambio.

## Descargas

- Imagen USBTV OS 0.4.1 (GitHub Releases): GET con Range → 206.
- Paquetes ReSmartUSB 0.1.0 a 0.4.0 y USBTV Installer 0.4.1 para Linux, macOS y Windows: 200.

## Portal publicado con Playwright (Chromium, Firefox y WebKit, 7 resoluciones)

Única falla, la misma en los tres motores: Cloudflare inserta automáticamente su script de Web Analytics (`static.cloudflareinsights.com/beacon.min.js`) y nuestra CSP lo bloquea. El script no se ejecuta: el navegador lo rechaza antes de cargarlo y no se envía ningún dato. El resto de las comprobaciones pasan: diseño, menús, foco, comparador, filtros, enlaces, axe y destinos de los botones.

Para que el script deje de insertarse hay que desactivar Web Analytics en la cuenta de Cloudflare. El token de la sesión no tiene permiso para la API de Web Analytics (`/rum/site_info`, error 10000). La opción `rum` de la zona ya está en `off`, así que la inserción viene de un sitio de Web Analytics asociado al proyecto de Pages.
