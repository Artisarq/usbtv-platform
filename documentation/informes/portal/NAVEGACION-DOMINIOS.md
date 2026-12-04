# Navegación entre usbtv.win y app.usbtv.win (3-dic-2026)

## Cómo funciona

Un solo proyecto de Cloudflare Pages (`usbtv`) sirve los dos dominios. La función `website/functions/index.js` corre solo en la ruta `/`:

- Si el host es `app.usbtv.win`, responde con `/plataforma` (el inicio de la plataforma) y agrega la cabecera `X-USBTV-Sitio: plataforma`.
- Con cualquier otro host sigue al portal (`index.html`).

Todas las demás rutas son estáticas y responden igual en los dos dominios. Así no se rompe ningún enlace antiguo de usbtv.win (`/descargas`, `/compatibilidad`, `/guia`, `/listas/*`, `/updates.json`, `/api/*`, etc.).

## Enlaces del portal hacia la plataforma

| Origen en el portal | Destino |
|---|---|
| "Instalar USBTV": menú, menú móvil, hero, cómo funciona, funcionalidades, cierre | `https://app.usbtv.win/` |
| "Comprobar mi televisor" | `https://app.usbtv.win/compatibilidad` |
| Plataforma → pie "Portal usbtv.win" | `https://usbtv.win/` |

Las pruebas de Playwright pulsan cada botón y comprueban que la página que abre es la plataforma (en local se simula el host `app.usbtv.win`).

## Estado del dominio app.usbtv.win

- Agregado al proyecto de Pages por la API el 3-dic-2026 (estado "initializing").
- **Falta el registro DNS** `CNAME app → usbtv-5da.pages.dev` con proxy. El token de la sesión no puede leer ni escribir DNS (error 10000), así que lo crea Manuel en el panel de Cloudflare o agregando el permiso Zone DNS Edit al token "usbtv".
- No se publica el portal hasta que app.usbtv.win responda con HTTPS, para que el botón principal nunca lleve a una página rota.

## Reversión

El deployment de producción anterior a estos cambios es `b627bf65-5329-4d27-b200-26b8163c28eb` (commit 6237be7). Volver a él desde el panel de Pages ("Rollback") deja el sitio como estaba el 2-dic-2026. Respaldo completo en la carpeta de archivos del proyecto (`usbtv-portal/backups/2026-12-03-antes-del-portal/`).
