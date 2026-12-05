# Búsqueda del USBTV_MASTER_DIRECTIVE.md original (100 secciones)

Fecha: 2026-12-04, entre 03:00 y 03:10 UTC. Hecha por el hilo "Actualizar directiva maestra a USBTV 1.0 Alpha".

La enmienda E01 (punto 1 y punto 14) pide actualizar "las 100 secciones existentes" de USBTV_MASTER_DIRECTIVE.md y verificar 50 requisitos protegidos, 58 entregables, 12 líneas de desarrollo, 12 puertas de calidad y 112 capturas competitivas.

## Dónde se buscó y qué se encontró

| Lugar | Método | Resultado |
|---|---|---|
| Carpeta maestra USBTV del Mac (sin `secrets/`) | `find` por nombre (`*DIRECTIVE*`, `*directiva*`, `AGENTS*`, `*trazab*`, `*traceab*`, `*requisit*`) y `grep -r` por `R050`, `R001`, `Quality Gate`, `112 capturas`, `58 entregables`, `smarTV` | Ningún archivo con esos nombres. Única coincidencia de texto: `SMARTV_FREE_REMOTE_STATE.md`, que solo menciona que la plataforma va a app.usbtv.win "no a smarTV". `CLAUDE.md` existía con 6 líneas (bloque ZRT-90). No había `AGENTS.md`. |
| Repositorio Artisarq/usbtv-platform, las 9 ramas remotas | `git ls-tree` por nombre y `git grep -i smartv.usbtv` | Ninguno de esos archivos. 0 apariciones de smarTV.usbtv.win. |
| Archivos del proyecto (`/mnt/project-files/`) | `grep -r` por `MASTER_DIRECTIVE` y `smartv.usbtv` en .md y .json; tipo de cada archivo subido | Nada. Los 25 archivos subidos por el propietario son imágenes PNG/JPEG. |
| Chat del proyecto, mensajes del propietario del 26-nov al 04-dic | Lectura completa de los mensajes; búsqueda en los textos largos por `R0nn`, `100 secciones`, `112 capturas`, `12 puertas`, `quality gate`, `58 entregables` y por la frase "Solo el propietario del proyecto podrá autorizar" | 15 directivas textuales y 9 instrucciones breves. Ninguna contiene esas listas. La frase a eliminar solo aparece en la propia enmienda. Las directivas suman 181 secciones numeradas de primer nivel (más 20 de la enmienda), no 100. |
| Zona DNS usbtv.win (API de Cloudflare) | listado de registros | Solo `usbtv.win`, `app.usbtv.win` y `www.usbtv.win` (CNAME a usbtv-5da.pages.dev). No existe `smartv.usbtv.win`. |

## Conclusión

El documento de 100 secciones no está en ningún lugar al que este proyecto tiene acceso. Puede haberse escrito en otra herramienta o en otra carpeta del Mac fuera de la carpeta USBTV. No se reconstruye de memoria porque eso sería inventar requisitos del propietario.

Lo que sí se hizo: USBTV_MASTER_DIRECTIVE.md consolida la enmienda y las 15 directivas reales, con su texto literal, y la auditoría marca como NO_VERIFICABLE los seis puntos que dependen del original. Cuando aparezca el archivo, se agrega a `governance/fuentes/`, se regenera la directiva y se vuelve a auditar.

## Actualización 2026-12-05

El 05-dic a las 12:32 UTC el propietario subió `USBTV_Especificacion_Integral.docx`. Es una especificación consolidada, producida en otra conversación, que resume las 100 secciones con su requisito, prueba y criterio de aceptación, y trae R001–R050, 58 entregables, 12 líneas, 12 Quality Gates y 112 capturas previstas. No es el texto literal del documento de 100 secciones, pero cubre todo lo que la enmienda pide verificar. Se incorporó como fuente O01 (línea base LB-2026-12-05) y los seis puntos que estaban NO_VERIFICABLE ahora pasan.
