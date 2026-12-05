# DESIGN.md · Plataforma funcional app.usbtv.win · "Pared" v2.1

Contrato visual de la plataforma de instalación `https://app.usbtv.win` (instalación, descargas, compatibilidad, USBTV Installer, USBTV OS, Guardian, actualizaciones, diagnóstico, documentación). El portal comercial `https://usbtv.win` tiene su propio contrato en [`../portal/DESIGN.md`](../portal/DESIGN.md).

Fecha: 3 de diciembre de 2026. Esta plataforma **no se rediseñó**: es el sitio publicado el 2-dic-2026 (diseño "Pared", aprobado por Manuel). Este archivo fija su contrato como plataforma independiente; el detalle original sigue en [`../docs/DESIGN-web-v2.md`](../docs/DESIGN-web-v2.md).

## 1. Concepto

Un panel de pared que se lee como la pantalla de un televisor: fondo carbón, titulares condensados grandes y cifras reales del proyecto. Prioriza claridad, eficiencia y facilidad de instalación sobre la expresión.

## 2. Qué cambió el 3-dic-2026 (solo integración, sin rediseño)

| Cambio | Motivo |
|---|---|
| El inicio de la plataforma se construye como `plataforma.html` y `functions/index.js` lo sirve en `app.usbtv.win/` | `usbtv.win/` pasa a ser el portal comercial |
| "Inicio" y el logotipo apuntan a `/` (en app.usbtv.win es el inicio de la plataforma) | Antes apuntaban a `index.html` |
| El pie agrega "Portal usbtv.win" | Volver al portal |
| Canonical y sitemap (`sitemap-app.xml`) usan `https://app.usbtv.win` | Un dominio por plataforma |
| Comentario `avoid-ai-design-ignore-file: K7` en cabecera, pie y 404 | El foco visible está en `style.css`; el escáner analiza cada HTML por separado |

Rutas conservadas (también siguen respondiendo en usbtv.win para no romper enlaces antiguos): `/descargas`, `/compatibilidad`, `/guia`, `/estado`, `/investigacion`, `/versiones`, `/listas`, `/faq`, `/sostenibilidad`, `/privacidad`, `/updates.json`, `/listas/*`, `/data/*`, `/downloads/*`, `/keys/*`, `/api/*`. Verificado: 298 de 298 pruebas de `tests/test_site.js` en modo app.usbtv.win.

## 2b. Inicio de instalación animado (v2.1, 4-dic-2026)

Manuel revisó app.usbtv.win y pidió una plataforma operacional y gráfica: que "Instalar USBTV" empiece la descarga y que, mientras baja, el sitio muestre con movimiento los pasos y lo que le pasa al televisor.

| Pieza | Regla |
|---|---|
| Botón **Instalar USBTV** | Descarga USBTV Installer del sistema detectado (Windows, macOS o Linux). En móvil no descarga: explica que hace falta un computador. Sin JS lleva a la guía con los tres instaladores. |
| Guía animada (`#instalar`) | Escena SVG de 6 pasos: descarga, instalador, grabación, pendrive al TV, fuente USB, arranque. Avanza sola, con Anterior, Pausar y Siguiente (WCAG 2.2.2). |
| Veracidad | Etiqueta por paso: Publicado (1-3), Objetivo (4), Depende del modelo (5), Aún no logrado en un TV real (6). La pantalla final es una captura de USBTV OS en emulación y lo dice sobre la imagen. Las barras son ilustrativas y lo dice el pie. |
| Movimiento | Solo transiciones y animaciones CSS dentro de `prefers-reduced-motion: no-preference`; con movimiento reducido no hay reproducción automática y se ven los estados finales. Sin bibliotecas externas. |
| Archivos | `assets/css/instalar.css`, `assets/js/instalar.js`; datos del manifiesto firmado (`os_*`) y del canal vigente (`os_nombre`). |

Esto reemplaza, solo en el inicio, la regla "sin animaciones" de la sección 4.

## 2c. Indicadores "De chatarra digital a Smart TV" (v2.2, 5-dic-2026)

Manuel pidió cambiar "Aún no logrado en un TV real" por un mensaje positivo y agregar un panel de indicadores tipo Power BI con televisores que pasan de un montón de chatarra a una casa con una cara feliz.

| Pieza | Regla |
|---|---|
| Etiqueta de los pasos 4 a 6 | "En proceso de implementación" (`tag-part`, ámbar). El texto sigue diciendo que la versión publicada es x86_64 y que la captura es de emulación. |
| Ilustración (`#indicadores`) | SVG conceptual y no proporcional (lo dice el pie). Con 0 TV recuperados la pantalla de la casa está apagada y la cara en espera: no se dibuja una cara feliz sin datos. Un TV con USB viaja por el camino solo con `prefers-reduced-motion: no-preference`. |
| Cifras | Solo desde `/api/contadores` (D1, avisos anónimos autorizados al aceptar la política de privacidad del instalador). Sin respuesta, quedan en "—". Tarjeta principal "Televisores recuperados" con borde `sube`; emulación, PC y placas de desarrollo van aparte y nunca suman como TV. |
| Gráficos | Barras de una sola serie (ámbar `senal`, sin leyenda, valor rotulado) y tabla por modelo como vista de datos. |
| Archivos | `assets/css/indicadores.css`, `assets/js/indicadores.js`. Prueba local con la muestra marcada `tests/fixtures/contadores.muestra.json`. |

## 3. Identidad y coherencia con el portal

Comparte con el portal la tira de barras de ajuste, el logotipo del televisor de línea, Barlow Condensed para titulares y el ámbar `#F4B740` para la acción principal. Se diferencia a propósito en el fondo (carbón aquí, claro en el portal) y en la densidad (aquí tablas, filtros y cifras).

## 4. Tokens

| Token | Valor | Rol |
|---|---|---|
| pared | `#1F201E` | fondo dominante |
| panel | `#282926` | superficies |
| panel-alto | `#31332F` | cabeceras de tabla |
| linea | `#43453F` | bordes de 1 px |
| texto | `#F1F0EA` | texto principal |
| apagado | `#ABACA4` | texto secundario |
| senal | `#F4B740` | botón primario, subrayado de enlaces, foco |
| sube / baja | `#86D69C` / `#F28B82` | notas de cifra, siempre con texto |
| info | `#8CC8E8` | etiqueta "En investigación" |

Tipografía: Barlow Condensed 600/700 (titulares y cifras), fuente del sistema 17 px / 1.6 (cuerpo), monoespaciada solo para SHA-256 y rutas. Radio 10 px en tarjetas, 6 px en botones. Sin sombras ni animaciones.

## 5. Componentes

Panel, cifra, línea de tendencia (desde `git log`), tablero de indicadores, fichas de compatibilidad con filtros, tabla de descargas con SHA-256, asistente "Preparar USB", listas del Guardian. Detalle en `../docs/DESIGN-web-v2.md`.

## 6. Accesibilidad y responsive

Contraste AA, foco visible ámbar, "Saltar al contenido", menú móvil con Escape, sin JS las fichas siguen visibles, movimiento reducido. Vistas de prueba: escritorio, tablet y móvil (`tests/test_site.js`).

## 7. Reglas

1. Ninguna cifra se escribe a mano: todo sale de archivos del repositorio o de pruebas al publicar.
2. El detalle técnico del catálogo de funcionalidades se toma de `product/FEATURES.json`, la misma fuente que usa el portal.
3. No se elimina ninguna función operativa para simplificar.

## 8. Patrones prohibidos

Los del portal, más: gráficos sin datos reales, porcentajes globales de avance, etiquetas de estado solo por color.

## 9. Auditorías

Avoid AI Design: el único hallazgo de código es K7 (falso positivo documentado). Pruebas: 298/298 en Chromium al 3-dic-2026.

## 10. Historial

| Fecha | Decisión |
|---|---|
| 2026-11-30 | v1.0 "SMPTE/fósforo" publicada |
| 2026-12-01 | Manuel pide estilo panel de pared: v2.0 "Pared" |
| 2026-12-02 | v2.0 publicada en usbtv.win |
| 2026-12-03 | La plataforma pasa a app.usbtv.win sin rediseño; usbtv.win queda para el portal |
| 2026-12-05 | v2.2: "En proceso de implementación" y panel de indicadores con contadores reales (pedido de Manuel) |
| 2026-12-04 | v2.1: inicio con botón Instalar USBTV que descarga el instalador y guía animada de 6 pasos (pedido de Manuel) |
