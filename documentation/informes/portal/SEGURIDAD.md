# Seguridad y privacidad del portal usbtv.win (3-dic-2026)

Fuente: `website/src/static/_headers` (la misma configuración que ya tenía la plataforma; el portal no la relaja).

| Control | Valor | Estado |
|---|---|---|
| Content-Security-Policy | `default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; connect-src 'self'; form-action 'none'; frame-ancestors 'none'; object-src 'none'; base-uri 'self'; upgrade-insecure-requests` | Sin `unsafe-inline` ni `unsafe-eval`. El portal no tiene `<style>`, `style=` ni scripts en línea (comprobado con grep y con las pruebas, que fallan ante cualquier error de consola) |
| HSTS | `max-age=31536000; includeSubDomains` | Activo |
| X-Frame-Options / frame-ancestors | `DENY` / `'none'` | Activo |
| X-Content-Type-Options | `nosniff` | Activo |
| Referrer-Policy | `no-referrer` | Activo |
| Permissions-Policy | cámara, micrófono, ubicación, pago, USB y sensores desactivados | Activo |
| COOP / CORP | `same-origin` | Activo |
| security.txt | `/.well-known/security.txt` | Publicado con el sitio |

## Terceros y rastreo

- El portal no carga nada de otros dominios: fuentes (Barlow Condensed y Atkinson Hyperlegible, licencia OFL) e imágenes se sirven desde usbtv.win.
- Sin analítica, cookies, píxeles ni formularios. Los únicos enlaces salientes son a GitHub (código fuente) y a app.usbtv.win.
- Sin secretos en el frontend: la búsqueda de `token`, `api_key`, `analytics`, `gtag` y similares en `website/portal/` y `assets/portal/` no da resultados.

## Diferencia en pruebas locales

El servidor de pruebas (`website/tests/serve.py`) usa HTTP y quita solo `upgrade-insecure-requests`, porque WebKit lo aplicaba a `http://127.0.0.1` y no cargaba los estilos. En producción la cabecera se publica completa. Las pruebas públicas después de publicar usan la cabecera real.
