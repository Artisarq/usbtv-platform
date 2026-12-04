# Rendimiento del portal usbtv.win (3-dic-2026)

Lighthouse 12.8.2 (código abierto), Chromium de Playwright, sitio construido y servido en el runner de GitHub Actions. Tres corridas por modo; se informa la **mediana**, sin descartar corridas. Corrida 47009973485 del workflow `portal-calidad.yml`.

| Modo | Rendimiento | Accesibilidad | Buenas prácticas | SEO | LCP | CLS | TBT |
|---|---|---|---|---|---|---|---|
| Móvil | 99 | 100 | 100 | 100 | 1955 ms | 0 | 0 ms |
| Escritorio | 100 | 100 | 100 | 100 | 402 ms | 0,0014 | 0 ms |

Meta pedida: 95 o más en cada categoría. Se cumple en la medición local en CI.

## Qué hay detrás

- Sin frameworks ni librerías de terceros: un CSS y un JS propios.
- Imagen principal: captura real de USBTV OS 0.4.1 en emulación, en AVIF y WebP a 640 y 1280 px con `srcset`.
- Fuentes propias en WOFF2, solo los pesos usados (Barlow Condensed 700, Atkinson Hyperlegible 400 y 700).
- La animación del hero es CSS puro y se desactiva con movimiento reducido.

## Pendiente

- Estas cifras son del sitio construido con la **muestra de pruebas** de `FEATURES.json` y `channels.json` (los archivos reales todavía no están en la rama). Hay que repetir la medición con los datos reales.
- Medición sobre `https://usbtv.win` publicado: se hará después de publicar. No se declara una cifra pública antes de medirla.
