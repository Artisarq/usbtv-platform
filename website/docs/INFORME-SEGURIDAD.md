# Informe de seguridad: sitio USBTV

Fecha: 2026-11-26 · Alcance: el sitio estático `usbtv/` y sus herramientas. Revisión hecha por mí sobre el código y con pruebas automáticas; no es una auditoría externa.

## Controles implementados
| Control | Cómo | Verificado |
|---|---|---|
| Content Security Policy | `default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'self'; manifest-src 'self'; font-src 'self'; base-uri 'self'; form-action 'none'; frame-ancestors 'none'; object-src 'none'; upgrade-insecure-requests` en `_headers` | Sí, en local: 0 violaciones en 18 cargas de página |
| Sin scripts ni estilos en línea | Solo archivos propios; ningún atributo `style` ni manejador `on*` | Sí (búsqueda en el HTML construido) |
| Protección XSS | JS usa solo `textContent`; sin `innerHTML`, `eval`, `document.write`; datos escapados con `html.escape` al construir; parámetros de URL validados contra las opciones existentes | Sí, incluida prueba con entrada maliciosa |
| Clickjacking | `frame-ancestors 'none'` y `X-Frame-Options: DENY` | Cabecera en local |
| Otras cabeceras | `nosniff`, `Referrer-Policy: no-referrer`, `Permissions-Policy` restrictiva, `COOP same-origin`, `CORP same-origin` (excepto `updates.json` y `listas/`, que permiten lectura desde otros orígenes para el cliente del TV) | En local |
| HTTPS | `upgrade-insecure-requests`, HSTS de 1 año; «Always Use HTTPS» documentado en DEPLOY.md | **Pendiente de publicación** |
| Integridad de descargas | SHA-256 calculado desde los archivos reales; la construcción falla si no coincide con el `.sha256` de origen; `verify_site.py` lo recomprueba; verificador local en el navegador | Sí |
| Modificaciones no autorizadas de `updates.json` | Soporte de firma Ed25519 (`tools/sign_updates.py`) | Probado con clave temporal. **Sin clave real** |
| Validación JSON | `verify_site.py` valida todos los JSON y los campos de `updates.json` y `compatibility.json`; impide «verificado» sin prueba exitosa en TV real | Sí |
| Validación de listas | Solo `https://`, cabecera `#EXTM3U`, sin inyección por nombres | Sí |
| Secretos | No hay credenciales en el frontend. `verify_site.py` busca nombres y contenidos con forma de clave privada o token; el ZIP 0.2.0 también se revisó | Sí, sin hallazgos |
| Privacidad | Sin cookies, sin almacenamiento, sin analítica, sin peticiones a terceros | Sí: 0 peticiones externas en las pruebas |
| Firmware | El sitio no ofrece ni describe ningún procedimiento que modifique firmware; advierte no copiar `*upgrade*.bin`. Los enlaces a evidencias de vulnerabilidades se omiten | Revisión de contenido |

## Riesgos y pendientes
1. **HSTS con `includeSubDomains`**: si algún subdominio de usbtv.win no tendrá HTTPS, hay que quitarlo antes de publicar. No se activó «preload».
2. **Funciones de Cloudflare que inyectan scripts** (Rocket Loader, Email Obfuscation, Zaraz, Web Analytics) romperían la CSP y la promesa de privacidad. Deben quedar desactivadas.
3. **Clave de firma**: mientras no exista, `updates.json` está protegido solo por HTTPS y por el control de la cuenta de Cloudflare. Se recomienda generar la clave en el equipo de Manuel y activar la verificación de dos pasos en Cloudflare.
4. **JSON-LD en línea**: es un bloque de datos (`application/ld+json`) que el navegador no ejecuta; Chromium no reportó violación de CSP. No se probó en otros navegadores.
5. **Paquete descargable**: es un prototipo sin firmar (las apps Tizen/webOS van sin firmar). El sitio lo presenta como experimental.
6. **Hosting**: Cloudflare, como cualquier servidor, recibe las IP de los visitantes. Está explicado en la página de privacidad.
