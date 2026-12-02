# DESIGN web v2.0 "Pared" (propuesta, 1 de diciembre de 2026)

Reemplaza la parte **web** de `usbtv-design/DESIGN.md` v1.0 cuando Manuel la apruebe. La parte de TV (launcher, apps) no cambia.

**Origen.** Manuel no quedó conforme con la v1.0 y pidió seguir una referencia de "panel de pared" (fondo carbón, tipografía condensada muy grande, acento amarillo en botones, tarjetas con números grandes y una línea de tendencia). No se copia la marca ni los textos de la referencia. El vínculo con USBTV: es un panel pensado para verse como una pantalla de televisor, con cifras reales del proyecto.

## Colores
| Token | Valor | Rol |
|---|---|---|
| pared | #1F201E | fondo dominante |
| panel | #282926 | superficies: tarjetas, panel, tablas |
| panel-alto | #31332F | cabeceras de tabla dentro de secciones alternas |
| linea | #43453F | bordes de 1 px |
| texto | #F1F0EA | texto principal |
| apagado | #ABACA4 | texto secundario y etiquetas de cifra |
| senal | #F4B740 | botón primario, subrayado de enlaces, línea de tendencia, foco |
| sube / baja | #86D69C / #F28B82 | notas de cifra (mejora / falta); siempre con texto, nunca solo color |
| info | #8CC8E8 | etiqueta "En investigación" |

La tira de barras SMPTE del encabezado se mantiene como firma propia de USBTV.

## Tipografía
- Titulares y cifras: **Barlow Condensed** 600/700 (SIL OFL 1.1), servida desde `/assets/fonts/` (la CSP solo permite fuentes propias). h1 del inicio `clamp(3.2rem, 7vw, 5.6rem)`, interlineado 0.92.
- Cuerpo: fuente del sistema, 17 px / 1.6.
- Monoespaciada solo para SHA-256, rutas y comandos.

## Forma
- Radio 10 px en tarjetas y tablas, 14 px en el panel contenedor, 6 px en botones.
- Sin sombras, sin degradados (salvo la tira de barras), sin animaciones.

## Componentes nuevos
- **Panel** (`.panel`): contenedor del inicio con título, una cifra grande con línea y dos cifras pares.
- **Cifra** (`.cifra`): etiqueta, número condensado grande, nota con color de estado.
- **Línea de tendencia** (`.linea`): SVG generado en `build.py` desde `git log`. Solo datos reales; si el clon no tiene historial, se muestra "Sin dato" en vez de una línea.
- **Tablero** (`.tablero`): todas las cifras de `indicators.json` como tarjetas.

## Regla de datos
Ninguna cifra ni punto de la línea se escribe a mano. La línea mide commits (trabajo de desarrollo) y lo dice en pantalla; no representa compatibilidad.
