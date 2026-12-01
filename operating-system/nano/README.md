# USBTV OS Nano 0.1.0 y pendrive multiperfil

Leyenda: [H] comprobado con evidencia · [S] hipótesis. **Toda la validación es en emulación (QEMU). Ningún televisor probado.**

## Qué es
Edición mínima de USBTV OS para hardware muy limitado: kernel Linux + initramfs (busybox) + interfaz de TV propia
(`ui/usbtv_nano_ui.c`) que dibuja directo en `/dev/fb0` (16, 24 o 32 bpp) y lee el control/teclado desde `/dev/input`.
No es Android: es la base para los hitos 2 a 6 en arquitecturas de TV. Las ediciones Lite (Android reducido,
`operating-system/src/os`, 0.4.1) y Standard siguen como líneas separadas.

## Un solo pendrive, tres perfiles [H]
Una partición FAT32 (`build_nano.sh`):
- `/boot.scr`: script de **U-Boot** (cargador usado en muchos SoC de TV ARM). Elige el perfil por la CPU:
  `cpu=armv8` → `aarch64` (booti, kernel gzip), si no → `armv7` (bootz). Copia el DTB a zona libre antes de arrancar.
- `/syslinux.cfg` + MBR SYSLINUX: perfil `x86_64` para PC con BIOS.
- `/perfiles/<perfil>/{kernel.img,initrd.img,perfil.json}`, `/usbtv/{perfiles.json,manifest.json}` (SHA-256 de cada archivo).
- El sistema escribe un único registro por arranque en `/usbtv/registros/arranque-<perfil>.txt`, para leerlo en un PC.

## Resultados (QEMU 8.2.2 TCG, pendrive en xHCI, `prueba_qemu.sh`)
| Perfil | Máquina emulada | Cargador | Interfaz lista | Hitos alcanzados |
|---|---|---|---|---|
| armv7 | virt, Cortex-A7, 512 MB | U-Boot 2025.10 desde USB | 17 s | 2, 3, 4, 5, 6 |
| aarch64 | virt, Cortex-A53, 1 GB | U-Boot 2025.10 desde USB | 10 s | 2, 3, 4, 5, 6 |
| x86_64 | q35, 512 MB | SYSLINUX desde USB | 7 s | 2, 3, 4, 5, 6 |

Hito 6: las teclas enviadas al teclado USB emulado llegan a la interfaz (`tecla 108` = abajo, `tecla 28` = OK) y cambian la selección.
Evidencia: `tests/results/usbtv-os-nano-0.1.0/`.

## Ancho de banda USB (armv7, lectura limitada con `throttling.bps-read` de QEMU) [H en emulación]
| Límite | Equivale a | Kernel 13,1 MB leído por U-Boot | Interfaz lista | Lectura medida en Linux |
|---|---|---|---|---|
| 1 MB/s | USB 1.1 full speed (práctico) | 13,0 s | 41 s | 1,0 MB/s |
| 30 MB/s | USB 2.0 (práctico) | 0,34 s | 23 s | 32,8 MB/s |
| 100 MB/s | USB 3.0 | 0,04 s | 24 s | 95,6 MB/s |

Con USB 1.1 el arranque de Nano (14,4 MB leídos) sigue siendo usable. Cálculo, no medido: la edición Lite (Android)
leyó 362 MB al arrancar; a 1 MB/s serían unos 6 minutos solo de lectura. [S] Los límites de QEMU no reproducen la
latencia real de un controlador USB 1.1 de TV.

## Lo que esto no demuestra
- Que un televisor ejecute este pendrive: en emulación U-Boot busca `boot.scr` solo porque está configurado así.
  En un TV hace falta que su cargador ofrezca esa vía (investigación en `documentation/tv-piloto-UN28F4000AG.md`).
- Rendimiento en un SoC real, ni controladores gráficos propietarios de TV (aquí `virtio-gpu`, `bochs`).

## Reproducir
```
bash ui/build.sh BIN && bash build_nano.sh OUT 0.1.0 armv7=KERNEL:MODROOT:BUSYBOX:BIN/usbtv-nano-ui-armv7 ...
bash prueba_qemu.sh OUT/usbtv-os-nano-0.1.0.img armv7 RESULTADOS
```
Kernels y busybox: paquetes Ubuntu 24.04 (`linux-image-6.8.0-151-generic`, `busybox-static`) descargados de
ports.ubuntu.com y verificados contra el SHA-256 del índice `Packages` (`getdeb.py`).
