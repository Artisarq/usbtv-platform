# Informe de pruebas funcionales: sitio USBTV

Fecha: 2026-11-26 · Entorno: Linux x86_64 en la nube, Python 3.13, Node 22, Chromium de Playwright.
Tipo de prueba: **local**. El sitio no se probó publicado en Cloudflare.

## Resultado
| Conjunto | Comando | Resultado |
|---|---|---|
| Construcción desde datos reales | `python3 build.py` | OK. Hashes recalculados coinciden con los `.sha256` de origen |
| Integridad del sitio | `python3 tools/verify_site.py usbtv` | OK |
| Herramientas (Guardian a listas, verificación, firma) | `python3 -m unittest tests/test_tools.py` | 8/8 |
| Navegador (Chromium) | `node tests/test_site.js` | **166/166** |

Registro detallado: `tests/results/resultado-pruebas-sitio.json`. Capturas: `tests/results/usbtv-*.png` (2x) y `revision-*.png` (página completa en escritorio 1366 px, tablet 820 px y móvil 390 px).

## Qué cubren las 166 comprobaciones
- Cabeceras del servidor local que imita Pages: CSP, `nosniff`, `Referrer-Policy`, `X-Frame-Options`, 404 propio.
- Cada página en 3 tamaños: carga, **cero errores o avisos de consola (incluidas violaciones de CSP)**, cero peticiones a otros dominios, sin desplazamiento horizontal.
- SEO y accesibilidad básica en escritorio: `lang`, título, descripción, canonical, Open Graph, un `h1`, jerarquía de títulos, ids únicos, controles etiquetados, enlaces y botones con nombre, alternativas de imágenes.
- Todos los enlaces internos (incluidas las anclas) responden 200 y las anclas existen. 18 enlaces externos, todos `https` a fuentes de evidencia (lista en `tests/results/enlaces-externos.txt`); son enlaces, no recursos cargados.
- Buscador: búsqueda por texto, sin distinguir mayúsculas ni tildes, «sharp» encuentra el grupo «Varios», filtro por resultado (verificado = 0 con mensaje), fabricante, año, limpiar, filtros desde la URL, entrada maliciosa (`<img onerror>`) sin efecto.
- Descargas: el hash mostrado coincide con `updates.json`; el verificador local acepta el ZIP correcto y rechaza otro archivo; el ZIP servido tiene el SHA-256 y tamaño declarados; cada botón de descarga apunta a un archivo real.
- Menú móvil (abre, Escape cierra), primer Tab en «Saltar al contenido», página utilizable sin JavaScript, animación desactivada con movimiento reducido.

## Pruebas de herramientas
- Sin informe del Guardian, las 6 listas quedan vacías y válidas (`#EXTM3U`).
- Solo se publican canales funcionales **y** autorizados; se descartan caídos, DRM, sin autorización, revisiones antiguas y URL duplicadas; clasificación por país y categoría correcta.
- Autorización incompleta o URL sin https: error de validación.
- Nombre de canal con salto de línea no puede inyectar una entrada adicional.
- `verify_site` detecta un ZIP alterado y un texto con forma de clave privada.
- Firma Ed25519: válida con el archivo original, inválida tras modificarlo.

## Errores encontrados y corregidos durante las pruebas
1. Salto de jerarquía de títulos en compatibilidad (de `h1` a `h3`): se agregó un `h2` para lectores de pantalla.
2. Descripción de la página 404 demasiado corta.
3. Indicador «Televisores analizados» contaba registros sin evidencia: ahora cuenta solo familias con evidencia (8) y explica los 6 restantes.
4. Las arquitecturas de cada versión se tomaban de la carpeta de compilación actual: ahora se leen de dentro de cada ZIP.
5. Barra de estado mal alineada en móvil y valores de texto demasiado grandes en el panel de indicadores.
6. Las pruebas de herramientas usaban ids de 1 carácter que el validador (correctamente) rechaza.

## Lo que NO se probó
- El sitio publicado en Cloudflare Pages (cabeceras reales, URL sin `.html`, tipo de contenido de `.m3u`, HTTPS real).
- Firefox, Safari y navegadores de televisores. Solo Chromium.
- Lectores de pantalla reales y contraste medido con herramienta. No se ejecutó Lighthouse.
- El paquete descargable en sí (eso corresponde a los informes de ciclo de ReSmartUSB).
