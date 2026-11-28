# TV piloto Samsung UN28F4000AG: investigación con documentación pública (2026-11-27)

Leyenda: **[H]** hecho con fuente · **[S]** hipótesis · **[NE]** no encontrado en fuentes públicas gratuitas.
Reglas: sin modificar firmware, sin eludir protecciones, sin pedir datos del TV al propietario (no tiene acceso al equipo).

## Fuentes consultadas en este ciclo
| Fuente | Qué aporta | Acceso |
|---|---|---|
| Samsung Download Center, "2013 TV Firmware Upgrade Instruction T-MX13AUSC" (PDF, dic. 2014) — https://downloadcenter.samsung.com/content/FM/201412/20141231125136322/2013_TV_Firmware_Upgrade_Instruction_T-MX13AUSC.pdf | [H] El título confirma que T-MX13AUSC es firmware de **TV Samsung 2013** con guía oficial de actualización por USB | Solo título y URL (resultado de búsqueda). La lectura automática fue rechazada: robots.txt del sitio y política del entorno de laboratorio |
| Soporte Samsung México UN28F4000AF — https://www.samsung.com/mx/support/model/UN28F4000AFXZX/ | [H] (ciclo 2) "Archivo de mejora (tipo USB)" T-MX13AUSC.zip | ciclo 2 |
| Copias de la misma guía en dokumen.tips y scribd | Mismo documento | Lectura bloqueada en este entorno |
| emanualonline: "Samsung UN28F4000 UN28F4000AF UN28F4000AFXZA Service Manual" | [H] Existe un manual de servicio publicado | **De pago**: descartado por la restricción de costo cero |
| manualslib: página de manuales de UN28F4000 | [H] Existe la página (manual de usuario) | Lectura bloqueada en este entorno |
| Búsquedas de placa principal (BN41/BN94) para UN28F4000 | [NE] Ninguna fuente pública gratuita asocia un número de placa a este modelo. Los BN41-01958 que aparecen son de series F5500/F6300 (otra plataforma) | — |
| Ficha UA28F4000 (fullspecs.net, ciclo 2) | [H] USB 2.0 "ConnectShare Movie"; formatos de video, audio y foto; sin Wi-Fi, LAN ni Smart Hub | ciclo 2 |

## Resultado por pregunta
| Pregunta | Resultado |
|---|---|
| Placa principal | [NE] |
| Procesador / SoC / arquitectura | [NE]. [S] El prefijo "MX" del firmware podría indicar MStar, pero Samsung no lo documenta y no hay fuente que lo confirme. **No se asigna arquitectura al modelo.** |
| RAM / flash | [NE] |
| Firmware | [H] T-MX13AUSC (actualización oficial por USB, archivo .zip autoextraíble según la página de soporte) |
| Bootloader | [NE] |
| Controlador gráfico / USB | [NE] |
| Sistemas de archivos del USB | [S] FAT32 es el formato que Samsung pide en sus guías de actualización; no pude leer la guía 2013 para confirmarlo en este modelo |
| Funciones reales del USB | [H] (1) reproducir video, música y fotos (ConnectShare Movie); (2) actualizar firmware |
| Interfaces de diagnóstico | [NE] en fuentes gratuitas. El manual de servicio de pago probablemente lo describe; no se compró |
| Arranque externo desde USB | [NE] Ninguna fuente documenta arranque de otro sistema desde USB |
| Ejecución de código | [NE] Sin Smart Hub, sin tienda, sin modo desarrollador documentado. La única forma conocida de cargar código es el propio paquete de firmware, que Samsung firma y que reemplaza el sistema del TV (permanente) |
| Kernel alternativo / Android | No: depende de los dos puntos anteriores |
| Restricciones criptográficas | [S] Los paquetes de firmware Samsung de esa época están cifrados/firmados (lo afirma la comunidad SamyGO); no verificado en documentación oficial |
| Recuperación oficial | [H] Solo reinstalar el firmware oficial por USB o servicio técnico |

## Evaluación separada (pedida en la sección 6)
| Capacidad | ¿Existe vía autorizada? | Evidencia |
|---|---|---|
| Lectura de archivos | **Sí** | ConnectShare Movie |
| Actualización de firmware | Sí, solo firmware oficial firmado | Página de soporte Samsung, T-MX13AUSC |
| Ejecución de código propio | **No encontrada** | Ninguna fuente |
| Arranque externo | **No encontrada** | Ninguna fuente |
| Kernel alternativo | **No** | Requeriría reemplazar o modificar el firmware: prohibido sin autorización y sin recuperación comprobada |
| Android | **No** | Igual que arriba |

## Conclusión
Con documentación pública y sin modificar el firmware, **USBTV OS no puede arrancar en el UN28F4000AG**. No es una conclusión por "no ser Smart TV": es porque no hay ningún mecanismo documentado que cargue código externo desde USB, y el único que carga código (el firmware) está firmado por Samsung y es una escritura permanente.
Lo que sí funciona en este TV desde un pendrive es reproducir archivos multimedia. USB Creator marca este modelo como **NO INSTALABLE**.

## Acción mínima para avanzar con este modelo (requiere al propietario)
1. Autorizar o no la compra del manual de servicio (tiene costo; hoy está descartado).
2. Si se quisiera investigar el hardware: abrir el TV para leer el número de placa y del SoC (acceso físico; Manuel hoy no tiene el equipo).
3. Cualquier vía por consola serie o modificación de firmware necesita autorización explícita y un plan de recuperación probado.

## Bloqueos de este ciclo
La lectura automática de la guía oficial (downloadcenter.samsung.com), de sus copias y de manualslib fue rechazada por el entorno (robots.txt y política de acceso). Por eso varios campos quedan en [NE] aunque la información podría existir en esos documentos.
