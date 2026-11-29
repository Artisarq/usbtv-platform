# USBTV-site: código fuente del sitio usbtv.win

Sitio promocional y de transparencia de USBTV. Estático (HTML5, CSS3, JavaScript nativo, SVG local y JSON), sin frameworks, sin CDN, sin dependencias de pago. Pensado para Cloudflare Pages en su plan gratuito.

**Estado:** construido y probado solo en local. No se ha publicado, ni se ha tocado DNS o Cloudflare.

## Uso rápido
```
bash run_tests.sh ../ReSmartUSB          # construye usbtv/ y ejecuta todas las pruebas
python3 tests/serve.py usbtv 8788        # verlo en http://127.0.0.1:8788
```
Requisitos: Python 3.8+, y para las pruebas de navegador Node.js con Playwright (Chromium). La firma de `updates.json` usa el paquete `cryptography` (opcional).

## Estructura
| Ruta | Contenido |
|---|---|
| `build.py` | Generador: lee los datos reales de `../ReSmartUSB` y produce `usbtv/` |
| `src/pages/`, `src/partials/` | Plantillas de las páginas |
| `src/static/` | CSS, JS, iconos SVG, PNG derivados, `_headers`, `_redirects`, `robots.txt`, `manifest.json` |
| `data_src/autorizaciones.json` | Registro de autorizaciones de canales (hoy vacío) |
| `tools/` | Guardian a listas, verificación de integridad, firma Ed25519, matriz en Markdown, render de imágenes |
| `tests/` | Servidor que imita Pages, pruebas de navegador y de herramientas, resultados y capturas |
| `docs/` | Documentación técnica, identidad visual, Guardian, informes de pruebas y seguridad, matriz |
| `usbtv/` | **Sitio construido, listo para desplegar** (ver `usbtv/DEPLOY.md`) |
