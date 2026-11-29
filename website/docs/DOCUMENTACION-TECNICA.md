# Documentación técnica del sitio USBTV

## Principio de diseño
Todas las cifras, hashes, tamaños, fechas, estados de compatibilidad y canales del sitio salen de archivos reales del proyecto en el momento de construir. Si un dato no existe, el sitio dice «Sin dato» o «en desarrollo». No hay cifras escritas a mano en las plantillas.

## Flujo de construcción (`build.py`)
| Paso | Fuente | Salida |
|---|---|---|
| Versiones | `ReSmartUSB/releases/ReSmartUSB-*.zip` + `.sha256` + `CHANGELOG.md` | `downloads/`, historial en `descargas.html`, `updates.json` |
| Hash | Se recalcula el SHA-256 de cada ZIP y se compara con su `.sha256` de origen. Si no coincide, la construcción se detiene | `.sha256` nuevos con el nombre de archivo local |
| Arquitecturas | Nombres `launcher/build/resmart-hello-*` **dentro de cada ZIP** | `architectures` por versión |
| Emulación | Líneas `PASS emulada` del último `tests/results/resultados-*.txt` de ReSmartUSB | Indicador de arquitecturas |
| Compatibilidad | `compatibility/compat.json` (estado derivado de evidencia por `engine.py`) | `data/compatibility.json`, fichas prerenderizadas |
| Canales | `data_src/autorizaciones.json` + informe del Guardian (opcional) | `listas/*.m3u`, `listas/index.json` |
| Indicadores | Todo lo anterior | `data/indicators.json` y panel de inicio |

## Correspondencia de estados de compatibilidad
El motor de ReSmartUSB tiene 5 estados; el sitio muestra las 5 categorías pedidas:

| Estado del motor | Categoría del sitio |
|---|---|
| `compatible_verificado` (prueba en TV real con éxito) | Compatible verificado |
| `compatible_parcial` | Parcialmente compatible |
| Prueba en TV real con `fallo` y ninguna con éxito | Incompatible verificado |
| `compatibilidad_experimental` | En investigación |
| `incompatible_restricciones` sin prueba real | En investigación, con la nota «descartado por las reglas del proyecto». No se llama «incompatible verificado» porque no hubo prueba |
| `pendiente_investigacion` con evidencia | En investigación |
| `pendiente_investigacion` sin evidencia | Sin información suficiente |

El registro de laboratorio `lab-linux-fb` se excluye porque no es un televisor. La versión USB no existe aún en el esquema de la base: se muestra como «Sin dato» (campo `version_usb: null`). «Arranque externo» es «Sin evidencia de arranque desde USB» para todos, porque ninguna evidencia lo documenta.

Enlaces de evidencia: se muestran como enlaces normales (no se cargan). Se omite el enlace (pero se conserva la afirmación) cuando la evidencia describe una vulnerabilidad o exploit, para no promocionarla desde el sitio.

## Mapa de componentes de marca
| Marca | Componente real | Estado |
|---|---|---|
| USBTV OS | Android AOSP personalizado | No existe imagen todavía |
| USBTV Core | ReSmart Compatibility Engine | Prototipo funcional (simulado) |
| USBTV Guardian | ReSmart Channel Guardian + `tools/guardian_to_listas.py` | Prototipo funcional (servidores locales) |
| USBTV Installer | ReSmart USB Creator (CLI) | Prototipo funcional, sin interfaz gráfica |
| USBTV Update | `updates.json` + `tools/sign_updates.py` | Manifiesto listo, sin cliente en el TV |

## updates.json (esquema 1)
Campos de primer nivel: `schema_version`, `product`, `generated`, `status` (`en_desarrollo`), `message`, `latest` (`stable`, `experimental`), `releases[]`, `integrity`.
Cada versión: `version`, `name`, `release_date`, `url`, `path`, `sha256`, `size_bytes`, `architectures`, `architectures_note`, `min_compatible_version` (null: no hay instalación que actualizar), `min_compatible_note`, `changelog[]`, `publication_status` (`experimental` o `reemplazada`), `tv_tested` (false).

Cliente esperado (USBTV OS, futuro): descargar `updates.json`; si existe clave pública incorporada, verificar `updates.json.sig` (Ed25519 sobre los bytes exactos) y rechazar si falla; elegir versión; descargar; comparar `size_bytes` y `sha256`; solo entonces instalar. Nunca instalar si algo no coincide.

Firma: `tools/sign_updates.py keygen|sign|verify`. La clave privada debe quedar fuera del sitio. Hoy `integrity.signature.status = "sin_firmar"` porque la clave la debe generar y custodiar Manuel.

## JavaScript
- `main.js`: clase `js`, menú móvil (Escape cierra), verificador SHA-256 local con `crypto.subtle` (requiere HTTPS o localhost; si no está disponible, lo dice y remite a los comandos).
- `compat.js`: filtra las fichas ya presentes en el HTML (texto libre sin tildes, fabricante, resultado, año). Estado en la URL (`?q=&fabricante=&resultado=&anio=`), validado contra las opciones existentes.
- Solo `textContent`; ningún `innerHTML`, `eval` ni estilos en línea. Sin JavaScript, todas las páginas y fichas se ven completas.

## SEO
Título y descripción por página, canonical con URL sin `.html` (Pages las sirve así), Open Graph con imagen local 1200×630, `sitemap.xml`, `robots.txt` (bloquea `/downloads/`), JSON-LD `WebSite`, HTML semántico, un `h1` por página, jerarquía de títulos verificada. Las frases de búsqueda del encargo aparecen en textos verdaderos; ningún texto afirma compatibilidad.

## Accesibilidad
Enlace «Saltar al contenido», foco visible, etiquetas en todos los controles, `aria-live` en resultados, `aria-current` en navegación, SVG decorativos con `aria-hidden`, visualización del hero con título y descripción, `prefers-reduced-motion` desactiva la animación, tablas con `scope`. No se hizo una auditoría con lector de pantalla real.
