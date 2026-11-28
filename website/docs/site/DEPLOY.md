# Despliegue de usbtv.win en Cloudflare Pages (plan gratuito)

> Nada de esto se ha ejecutado todavía. El sitio se construyó y probó solo en local. Publicar, tocar DNS o cambiar la configuración de Cloudflare requiere la autorización de Manuel.
> Los nombres de menús del panel de Cloudflare pueden cambiar con el tiempo; si algo no coincide, busca la opción equivalente.

## 0. Antes de cada despliegue
```
python3 build.py --resmart ../ReSmartUSB --out usbtv
python3 tools/verify_site.py usbtv          # integridad: hashes, JSON, listas, secretos
python3 tests/serve.py usbtv 8788 &         # servidor local que imita Pages (cabeceras y URL sin .html)
node tests/test_site.js http://127.0.0.1:8788
```
Despliega solo si las tres verificaciones terminan sin errores.

## 1. Crear el proyecto de Pages (una vez)
Opción A, sin instalar nada (recomendada para empezar):
1. Panel de Cloudflare, cuenta de Manuel. **Workers & Pages** > **Create** > pestaña **Pages** > **Upload assets** (Direct Upload).
2. Nombre del proyecto: `usbtv`. Cloudflare asignará una dirección de prueba del tipo `usbtv.pages.dev` (si el nombre está ocupado, propone otro).
3. Arrastra **el contenido** de la carpeta `usbtv/` (no la carpeta padre). Confirma el despliegue.
4. Abre la dirección `*.pages.dev` y revisa las cinco páginas antes de asociar el dominio.

Opción B, desde la terminal con Wrangler (gratuito):
```
npm install -g wrangler
wrangler login
wrangler pages project create usbtv --production-branch main
wrangler pages deploy usbtv --project-name usbtv --branch main
```

No se necesita build en Cloudflare: el sitio ya viene construido (sin comando de compilación ni framework).

## 2. Asociar el dominio usbtv.win
La zona usbtv.win ya está en la cuenta de Cloudflare de Manuel, así que Pages puede crear el registro DNS por sí mismo.
1. Proyecto `usbtv` > **Custom domains** > **Set up a custom domain** > escribe `usbtv.win` > **Continue**.
2. Cloudflare propone crear un registro **CNAME** en la raíz (`usbtv.win` → `usbtv.pages.dev`, con proxy). Revisa que no exista otro registro A/AAAA/CNAME en la raíz que lo impida; si existe, anótalo antes de cambiar nada. Acepta con **Activate domain**.
3. Repite para `www.usbtv.win` si quieres que también funcione.
4. Espera a que el estado diga **Active** (el certificado SSL lo emite Cloudflare automáticamente).

### Redirigir www a la raíz (opcional, gratuito)
`_redirects` no puede redirigir entre dominios. Usa una regla de la zona: **Rules** > **Redirect Rules** > crear regla «www a raíz»: si el host es `www.usbtv.win`, redirección dinámica 301 a `concat("https://usbtv.win", http.request.uri.path)` conservando la consulta.

## 3. Ajustes de seguridad de la zona (gratuitos)
- **SSL/TLS** > modo **Full (strict)** si hay otros servicios en la zona; para Pages basta con que el dominio esté activo.
- **SSL/TLS** > **Edge Certificates** > activar **Always Use HTTPS** y **Automatic HTTPS Rewrites**.
- HSTS: `_headers` ya envía `Strict-Transport-Security: max-age=31536000; includeSubDomains`. **No** actives «preload» sin decidirlo: es difícil de revertir. Si algún subdominio de usbtv.win no tendrá HTTPS, quita `includeSubDomains` antes de publicar.
- **Web Analytics** del proyecto Pages: **dejar desactivado**. La página de privacidad promete que no hay analítica.
- No agregues scripts de Cloudflare (Zaraz, Rocket Loader, Email Obfuscation, etc.): inyectan JavaScript y romperían la CSP y la promesa de privacidad. Si alguno está activo en la zona, desactívalo.

## 4. Comprobación después de publicar
```
curl -sI https://usbtv.win/ | grep -i -E 'content-security|strict-transport|x-frame|referrer'
curl -s https://usbtv.win/updates.json | python3 -m json.tool | head
curl -s https://usbtv.win/downloads/ReSmartUSB-0.2.0.zip | sha256sum
```
El último valor debe coincidir con el SHA-256 de `updates.json`. Revisa también:
- `https://usbtv.win/descargas` (sin .html) carga la página. Pages redirige `descargas.html` a `descargas` automáticamente.
- `https://usbtv.win/no-existe` muestra la página 404 propia.
- El tipo de contenido con que Pages sirve `/listas/*.m3u` (no se pudo comprobar en local). Si no es `audio/x-mpegurl` o `application/vnd.apple.mpegurl` y algún reproductor lo rechaza, se ajusta en `_headers`.

## 5. Límites del plan gratuito (verificar en la documentación de Cloudflare)
Al escribir esto entiendo que Pages gratuito admite archivos de hasta 25 MiB y 20 000 archivos por sitio, con 500 despliegues al mes. **No lo verifiqué contra la documentación vigente**: revisa https://developers.cloudflare.com/pages/platform/limits/ antes de subir una imagen grande de USBTV OS. Una imagen de sistema operativo probablemente superará 25 MiB; para eso habrá que evaluar otra opción gratuita (por ejemplo, adjuntos de GitHub Releases) y apuntar `updates.json` allí, manteniendo el SHA-256.

## 6. Actualizar el sitio
1. Nueva versión en `ReSmartUSB/releases/` con su `.sha256` y su entrada en `CHANGELOG.md`.
2. `python3 build.py` (recalcula hashes, tamaños, indicadores y matriz).
3. Si se usa firma: `python3 tools/sign_updates.py sign --privada <clave> --archivo usbtv/updates.json`.
4. Verificaciones del paso 0 y nuevo despliegue (opción A o B).

## 7. Volver atrás
Pages guarda los despliegues anteriores: proyecto > **Deployments** > elegir uno > **Rollback to this deployment**. Quitar el dominio: **Custom domains** > el dominio > **Remove** (y borrar el CNAME que creó).
