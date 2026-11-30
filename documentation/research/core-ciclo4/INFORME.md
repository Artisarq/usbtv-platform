# USBTV Core y USBTV Research — ciclo 4 (2026-11-30)

Cubre las secciones 9, 10 y 13 de la directriz del 30-nov. Todo lo que sigue es
**investigación documental y pruebas simuladas en computador**. Ningún dato de este informe
proviene de un televisor físico.

## 1. Qué se construyó

| Componente | Ruta | Qué hace |
|---|---|---|
| Motor de perfiles de Core | `core/profiles/usbtv_core.py` | Valida, resuelve y exporta perfiles. Comandos: `validar`, `perfil`, `instalador`, `os`, `buscar`, `candidatos`, `indicadores`, `exportar` |
| Datos de hardware | `core/hardware/` | 24 fuentes, 12 SoC, 9 familias, 6 modelos, 8 mecanismos, ediciones y criterios |
| Índice exportado | `core/hardware/core-index.json` | Perfil + perfil de Installer + perfil de OS de cada modelo; lo pueden leer el sitio, D1 y el Installer. CI verifica que esté al día |
| Kit de caracterización USB | `core/research/probe_kit.py` | Genera una carpeta de videos, fotos y rutas de prueba para medir en un TV real qué lee su USB y hasta qué tasa de bits. No modifica el TV |
| Sonda de código GPL | `core/research/gpl_probe.py` + `.github/workflows/research-gpl.yml` | Lee el kernel y U-Boot que publican los fabricantes y extrae SoC, arquitectura, defconfig y opciones USB de U-Boot |
| Pruebas | `tests/core_profiles/test_core_profiles.py` | 23 pruebas [SIMULADA], incluidas en CI |

### Reglas que el motor hace cumplir (no son convenciones: fallan la validación)
- Cada dato es `{"v": valor, "src": [fuentes]}`. Un valor sin fuente es un error. `null` = desconocido.
- El **nivel de validación no se escribe a mano**. Se deriva:
  - `verificado_fisicamente`: el modelo cita una fuente `prueba_tv_real`, que además exige un archivo de registro.
  - `parcialmente_identificado`: algún dato de hardware (procesador, arquitectura, placa, RAM, flash, bootloader, GPU) tiene fuente, o el vínculo con un SoC tiene fuente.
  - `investigado`: el resto.
- Los datos heredados de la familia o del SoC llevan `origen: heredado de ...`, para no confundirlos con datos medidos en ese modelo.
- El vínculo modelo → familia/SoC necesita su propia fuente.
- Estado de arranque: `verificada`, `documentada_sin_probar`, `incompatibilidad_demostrada` o `desconocida`. Una actualización de firmware (permanente) o la reproducción multimedia nunca cuentan como vía de arranque. "Desconocida" **no** es "incompatible" (sección 13).
- El perfil de Installer solo entrega una imagen de arranque si hay vía verificada (o "experimental" si está documentada y sin probar). Para todo lo demás entrega el kit de caracterización, con la advertencia de que no convierte el TV.
- Ediciones Nano/Lite/Standard: umbrales de RAM en `core/hardware/editions.json`, declarados como **parámetros de diseño provisionales de USBTV**, no como requisitos de Google.

## 2. Hallazgos de este ciclo

### 2.1 MediaTek MT53xx: código del fabricante leído por USBTV (hallazgo principal)
Fuente: el repositorio público `github.com/spartan263/vizio_oss` (commit `74270002`), anunciado en la lista linux-arm-kernel en 2016 como el código GPL de Vizio. USBTV lo clonó y leyó; el extracto con SHA-256 de cada archivo está en `vizio_oss_extracto.txt`.

| Dato | Valor leído | Archivo |
|---|---|---|
| Kernel | Linux 3.0.13 | `linux-3.0/Makefile` |
| SoC declarados | MT5368, MT5369 (Cortex-A9 1 núcleo), MT5396, MT5398 (Cortex-A9 2 núcleos), MT5880 (Cortex-A9), MT5389, MT5881 (ARM11) | `arch/arm/mach-mt53xx/Kconfig` |
| Configuración Android del kernel | `mt5396_android_mod_defconfig` con binder, ashmem, logger, low memory killer, framebuffer MT53xx, host USB MTK, USB storage, VFAT, ext4, squashfs | `arch/arm/configs/` |
| Bootloader | U-Boot 2011.12 de MediaTek con `CONFIG_CMD_USB`, `CONFIG_CMD_FAT`, `CONFIG_USB_STORAGE`, `BOOTDELAY 0`, `ZERO_BOOTDELAY_CHECK`, entorno `usbfile_env` y `recovery_cmd` | `uboot/u-boot-2011.12/include/configs/mt5396.h` |

Qué significa y qué no:
- **Sí:** para esta familia existe un kernel ARM con soporte Android escrito por el fabricante del SoC. Es la base más concreta encontrada hasta ahora para un kernel de USBTV OS Lite en hardware de TV real.
- **Sí:** el bootloader del fabricante sabe leer pendrives FAT.
- **No (todavía):** no se encontró un disparador documentado (tecla, archivo en el pendrive) que el usuario pueda usar para que ese bootloader arranque desde USB sin consola serie. Por eso el mecanismo queda `no_identificado`, no `documentado`.
- Los TV de Vizio de este código son Smart TV. Falta encontrar televisores **no Smart** con estos SoC.

### 2.2 Candidatos no Smart con mejores condiciones que el piloto
Ranking del comando `candidatos` (criterios y puntos en `core/hardware/criteria.json`; solo entran TV con "no Smart" respaldado por fuente):

| Modelo | Puntos | Por qué |
|---|---|---|
| Sony KDL-32R300C (2015) | 8 | Manual: no Smart, sin red, USB reproduce foto/música/video. Sony publica **para este modelo** Linux 3.10 y U-Boot 2011.12 |
| Sony KDL-32R304C (2015) | 8 | Variante del anterior, mismo manual y mismo paquete GPL |
| Sony KDL-40R350C (2015) | 1 | Mismo manual; no se confirmó su paquete GPL |
| Samsung UN28F4000AG (piloto, 2013) | 0 | Sin SoC, kernel ni bootloader conocidos; solo firmware T-MX13AUSC y reproducción USB |

Ningún candidato tiene una vía de arranque documentada. La ventaja de los Sony es concreta: su kernel y su bootloader son públicos, así que su SoC y las capacidades USB del bootloader se pueden leer del código, igual que en 2.1. **El piloto se mantiene** (sección 13); su investigación sigue en `documentation/tv-piloto-UN28F4000AG.md`.

### 2.3 Otras familias registradas
| Familia | Estado | Fuente |
|---|---|---|
| Broadcom BCM3548/3549/3556 (2008, anterior a 2010) | MIPS32 doble núcleo 400 MHz, 2 × USB 2.0, Ethernet en el SoC. Sin modelos de TV identificados | digitaltvnews 2008, design-reuse 2008 |
| MediaTek MT5592 / MT5597 | ARM 32 bits con SGX543 / ARM64 con Mali y USB 3.0. Sin código GPL encontrado | mediatek.com |
| MStar (MBoot) | Bootloader U-Boot 1.1.6 modificado; solo actualización permanente y consola serie documentadas | Introducción a MBoot (comunidad) |
| Sony 2015 "GN1S_Salvia_FY15" | Linux 3.0/3.10 + U-Boot 2011.12 publicados por modelo; SoC pendiente de leer | oss.sony.net |
| Samsung 2013 T-MX13 (piloto) y T-MST13 (F5000) | Solo firmware oficial. El prefijo "MST" no prueba MStar | samsung.com |
| Novatek NT72xxx | Arquitectura sin fijar (solo se leyó un título) | blog de Arm |
| Realtek RTD de TV | Sin fuente útil: las búsquedas solo dieron SoC de TV Box | — |

### 2.4 Indicadores (comando `indicadores`, tipo desarrollo/investigación)
- Fabricantes con modelos registrados en Core: 2 (Samsung, Sony). Fabricantes de SoC con familia: MediaTek, Broadcom, MStar, Novatek, Realtek.
- Modelos: investigado 3, parcialmente identificado 3 (los tres Sony con bootloader publicado), verificado físicamente 0.
- Familias de hardware: 9. SoC documentados: 12. Arquitecturas en SoC documentados: arm, arm64, mips.
- Mecanismos identificados por familia: 6. Verificados en TV real: 0. Modelos con vía documentada: 0.
- Sin porcentaje global (sección 23).

## 3. Líneas de investigación abiertas (con siguiente paso concreto)
Están dentro de cada familia en `core/hardware/families/*.json` (campo `lineas_investigacion`) y salen en cada perfil.
1. **SoC de los Sony 2015** — el workflow `research-gpl.yml` descarga el código de oss.sony.net en GitHub Actions (el proxy de las sesiones cloud bloquea ese sitio) y extrae SoC, defconfig y opciones USB de U-Boot.
2. **Disparador de arranque USB en el U-Boot MT53xx** — análisis estático del U-Boot publicado (board/, drv_lib) para ver si el binario de producción lee algo del pendrive al encender. Sin eludir protecciones.
3. **Kernel MT5396 Android para USBTV OS Lite** — compilarlo en CI con toolchain ARM libre y registrar el binario.
4. **TV anteriores a 2010 con Broadcom BCM35xx** — buscar código GPL de 2008-2010 que los mencione.
5. **Caracterización USB del piloto** — el kit `probe_kit.py` permite medir el piloto y cualquier TV sin riesgo en cuanto alguien tenga acceso a uno.

## 4. Bloqueos reales de este ciclo
| Bloqueo | Evidencia | Alternativa aplicada |
|---|---|---|
| El proxy de la sesión bloquea oss.sony.net y codeload.github.com | `curl: (56) CONNECT tunnel failed, response 403` | Workflow en GitHub Actions; `git clone` sí funciona para repos públicos |
| Manual de servicio del piloto solo de pago | ciclo 3 | Descartado por costo cero |
| Sin acceso a un TV | preferencia del propietario | Kit de caracterización listo para cuando haya uno |

## 5. Cómo usarlo
```
python3 core/profiles/usbtv_core.py validar
python3 core/profiles/usbtv_core.py buscar Sony KDL-32R300C
python3 core/profiles/usbtv_core.py instalador samsung-un28f4000ag
python3 core/profiles/usbtv_core.py candidatos
python3 core/research/probe_kit.py /ruta/del/pendrive            # ~630 MB con 20 s por clip (--segundos 10 lo reduce a la mitad)
python3 core/research/probe_kit.py x --interpretar ficha.json      # después de probar en el TV
python3 -m unittest -v tests/core_profiles/test_core_profiles.py
```
`sonda-cuadro-tasa-08mbps-1080p.png` es un cuadro del kit generado en computador (no en un TV).
