# usbtv.win — sitio estático de USBTV

Carpeta lista para publicar en Cloudflare Pages (o cualquier hosting estático). La genera `build.py` a partir de los datos reales del proyecto; **no edites estos archivos a mano**: cambia `src/` o los datos y vuelve a construir.

| Ruta | Qué es |
|---|---|
| `index.html`, `descargas.html`, `compatibilidad.html`, `guia.html`, `privacidad.html`, `404.html` | Páginas |
| `assets/` | CSS, JS, iconos SVG y PNG derivados. Sin recursos externos |
| `downloads/` | Paquetes reales con su `.sha256` |
| `listas/` | Listas M3U de USBTV Guardian e `index.json` (hoy sin canales) |
| `data/compatibility.json` | Matriz de compatibilidad derivada de la evidencia |
| `data/indicators.json` | Indicadores del panel de transparencia |
| `updates.json` | Manifiesto de actualizaciones para USBTV OS |
| `manifest.json`, `sitemap.xml`, `robots.txt` | Web app manifest y SEO |
| `_headers`, `_redirects` | Configuración de Cloudflare Pages (seguridad y alias) |

Despliegue: ver `DEPLOY.md`.
