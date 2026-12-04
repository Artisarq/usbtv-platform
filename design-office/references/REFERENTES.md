# Referentes visuales y de producto (3-dic-2026)

Lista elegida por Manuel el 3-dic-2026. Las páginas se capturaron de verdad con Playwright (Chromium, 1440×900 y 390×844) desde GitHub Actions con `references/capturar-referentes.js` (workflow `capturar-referentes.yml`, corrida 47010548466, 01:21 UTC). Las capturas son material de estudio: no se publican en el sitio ni se suben al repositorio público. Quedan en el artefacto `referentes` de esa corrida (90 días) en tamaño completo (PNG). En la carpeta de archivos del proyecto (`usbtv-portal/referentes/2026-12-03/`) hay miniaturas JPEG de 720 px sacadas del registro de esa corrida, porque desde la sesión no se puede descargar el artefacto.

Lo que escribo sobre cada sitio es mi lectura de su página de inicio capturada ese día, no una auditoría completa.

## Resultado de la captura

| Referente | Grupo | URL capturada | HTTP | Captura |
|---|---|---|---|---|
| ChromeOS Flex | **Principal** | chromeenterprise.google/os/chromeosflex/ | 200 | Sí |
| Back Market | **Principal** y ambiental | backmarket.com/en-us | 200 | Sí |
| LibreELEC | Tecnológico | libreelec.tv | 200 | Sí |
| CoreELEC | Tecnológico | coreelec.org | 200 | Sí |
| LineageOS | Tecnológico | lineageos.org | 200 | Sí |
| balenaEtcher | Tecnológico | etcher.balena.io | 200 | Sí |
| Kodi | Tecnológico | kodi.tv | 200 | Sí |
| Google TV Streamer | Comercial indirecto | store.google.com/us/product/google_tv_streamer | 200 | Sí |
| Roku | Comercial indirecto | roku.com | 200 | Sí |
| Xiaomi TV Stick 4K | Comercial indirecto | mi.com/global/… y mi.com/uk/… | **403 "Access Denied"** | No: el sitio bloquea al navegador automatizado. No se reemplaza por imágenes de búsqueda |
| iFixit | Ambiental | ifixit.com | 200 | Sí |
| Fairphone | Ambiental | fairphone.com/en | 200 | Sí (la mitad inferior la tapa su aviso de cookies) |

## Qué muestran y qué se toma para USBTV

| Referente | Lo que se ve en la captura | Qué se toma | Qué no se toma |
|---|---|---|---|
| **ChromeOS Flex** | Fondo blanco, titular grande "Upgrade your fleet in minutes", bajada "Don't replace your fleet, revitalize it", un solo botón y el sistema mostrado dentro de un equipo real | Es el mismo argumento de USBTV (no reemplazar, recuperar con un pendrive y un sistema nuevo). Confirma: una acción principal, el sistema real dentro del aparato real, la promesa de no reemplazar. El cierre del portal ("No reemplaces lo que todavía puede evolucionar.") ya sigue esta línea | El azul y la tipografía de Google; el enfoque de flota empresarial |
| **Back Market** | Fondo de color plano, titular serif negro, producto fotografiado, categorías con fotos | Hablar de ahorro y obsolescencia en lenguaje de compra, sin culpa | El tono de tienda y las ofertas; USBTV no vende hardware |
| LibreELEC | "Just enough OS for KODI", dos botones (Descargar imágenes, Crear medio de arranque) y la interfaz real como imagen principal | Separar "descargar la imagen" de "preparar el medio": es lo que hace app.usbtv.win (Descargas y Preparar USB) | El fondo con degradado y la interfaz oscura de Kodi |
| CoreELEC | Página tipo documentación, lista técnica de formatos y SoC compatibles | Compatibilidad por chip y modelo, con detalle técnico: ya está en `/compatibilidad` de la plataforma | La densidad de texto en la portada comercial |
| LineageOS | Hero oscuro con un teléfono estilizado y noticias de versiones | Publicar versiones con fecha y registro de cambios | Ilustración de dispositivo genérico |
| balenaEtcher | Tres pasos dibujados (imagen, unidad, grabar) y un botón de descarga | Proceso de pocos pasos visibles antes de descargar. El portal muestra 5 pasos en "Cómo funciona" | El banner de cookies (USBTV no usa cookies) |
| Kodi | Hero con la interfaz de fondo y tarjetas de funciones | Mostrar la experiencia en pantalla de TV | Tarjetas iguales en fila (patrón saturado) |
| Google TV Streamer | Producto blanco sobre fondo claro, precio y "Buy" | Explicar beneficios en frases cortas para público no técnico | El precio y la compra: USBTV es gratuito y no hay producto físico |
| Roku | Video de pantalla completa con estética de cine | Ninguno | Hero de video pesado (rendimiento) |
| iFixit | "Never take broken for an answer", educación y reparación | Reparar y reutilizar como orgullo, con guías | Fotos de tienda |
| Fairphone | Producto en fotografía grande, verde como acento | Sostenibilidad asociada a tecnología, sin hojas ni naturaleza | La foto de producto como protagonista |

## Matriz de diferenciación (de Manuel, 3-dic-2026)

| Proyecto | Reutiliza hardware existente | Sistema alternativo | Pendrive convencional | Enfoque ambiental |
|---|---|---|---|---|
| ChromeOS Flex | Sí, computadores | Sí | Sí | Alto |
| LibreELEC | Equipos compatibles | Sí | Según hardware | Secundario |
| CoreELEC | Equipos compatibles | Sí | Según hardware | Secundario |
| LineageOS | Dispositivos compatibles | Android | Según dispositivo | Indirecto |
| Google TV Streamer | Pantalla del TV | Hardware externo | No | Secundario |
| Roku | Pantalla del TV | Hardware externo | No | Secundario |
| Xiaomi TV Stick | Pantalla del TV | Hardware externo | No | Secundario |
| USBTV (objetivo) | Televisor completo | Android | Sí | Principal |

Nota de Manuel que se mantiene: no se identificó un competidor con todas las características de USBTV, pero eso no demuestra que sea único ni que la arquitectura funcione en todos los televisores. Por eso la matriz **no se publica en el portal** como afirmación comercial: la fila de USBTV es un objetivo y el portal solo muestra lo que respaldan `FEATURES.json` y `channels.json`.

## Referentes previos (búsqueda del 3-dic-2026, antes de la lista de Manuel)

Framework (actualizar el equipo propio) y Teenage Engineering (rótulos y fichas de manual técnico). Se mantienen como apoyo secundario.

## Patrones saturados que se evitan

Degradado morado o azul; hero centrado sobre tres tarjetas; casi negro con acento neón; crema con terracota; serif editorial con botón píldora negro; mayúsculas monoespaciadas en toda la interfaz; numeración decorativa 01/02/03; maquetas de pantallas flotando con sombra; "Lleva tu experiencia al siguiente nivel".
