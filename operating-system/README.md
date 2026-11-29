# USBTV OS 0.4.0 (x86_64): documentación técnica

Leyenda: **[H]** hecho comprobado en este laboratorio · **[E]** estimación calculada · **[S]** hipótesis.

## Qué es
Una distribución Android reducida que arranca desde un pendrive. No es una APK ni un conjunto de scripts: es
un disco arrancable con cargador de arranque, kernel, initramfs propio y el sistema Android 12 completo
(init, servicios, SurfaceFlinger, system_server, framework) con un launcher de TV propio como pantalla de inicio.

## Arquitectura de la imagen (`usbtv-os-0.4.0-x86_64.img`, 2,26 GB; comprimida .zst 530 MB)
```
MBR ─ p1 FAT32 "USBTV_BOOT" 64 MB: SYSLINUX 6.04, vmlinuz (Linux 6.8.0-151, Ubuntu), initrd.img (busybox + 73 módulos)
    └ p2 ext4 "USBTV": boot/slot.env, tries_a|b, update.log, boot.log, device.json
                       slots/a/system.img  (Android 12 en squashfs zstd, 515 MB)   ← ranura activa
                       slots/b/            (ranura para la próxima actualización)
                       data/               (/data de Android: lo único que se escribe)
```
Arranque: BIOS → SYSLINUX → kernel → `init.stage0` (initramfs) → carga controladores (USB xHCI/EHCI/OHCI,
usb-storage, HID, bochs DRM, e1000/r8169/virtio, netfilter, binder) → busca la partición USBTV → elige ranura
(si la activa falló 3 veces vuelve a la anterior) → monta el squashfs de solo lectura con overlay en RAM →
DHCP → `switch_root` al `/init` de Android con los parámetros `androidboot.*`.

Componentes USBTV dentro del sistema:
| Componente | Archivo | Función |
|---|---|---|
| USBTV Launcher | `system/app/USBTVLauncher` (`src/launcher`) | Pantalla de inicio HOME: menú para TV con flechas/OK/Atrás/CH±, TV en vivo, listas, diagnóstico, actualizaciones |
| Motor IPTV y listas | `ListManager.java`, `M3U.java`, `Ed25519.java` | Solo `https://usbtv.win/listas/`; índice con firma Ed25519, SHA-256 por lista, caché y última lista válida, anti-reversión por `serial`, actualización cada 6 h, canales caídos marcados "no disponible" |
| Espejo de pantalla | `usbtv-fbmirror` (C, musl estático) | Copia la imagen de SurfaceFlinger al framebuffer del kernel (no hay HWC para estas GPU) |
| Permisos de dispositivos | `usbtv-devperm.sh` | Aplica los permisos de `ueventd.rc` a `/dev` (teclado/control remoto USB conectado en caliente) |
| Arranque correcto | `usbtv-bootok.sh` | Al completar el arranque pone en 0 los intentos de la ranura |
| Recuperación | `init.stage0` + entradas SYSLINUX `depuracion` y `recuperacion` | Vuelta automática de ranura; consola root serie; consola del initramfs |
| Actualizaciones | `updater/usbtv_update.py` | Manifiesto + SHA-256 + Ed25519, arquitectura, anti-reversión, escritura en la ranura inactiva y verificación |

Reducción: se quitaron 23 apps que no sirven en un TV (navegador, calendario, cámara, galería, contactos,
música, Launcher3, NFC, impresión, etc.). Se intentó quitar SystemUI: la pantalla quedó en negro y se volvió a incluir.

## Por qué no se compiló AOSP desde el código fuente (límite medido)
- [H] Recursos de este laboratorio: 4 CPU, 15 GB de RAM, 60 GB de disco libre, sin KVM.
- [H] `android.googlesource.com`, `ci.android.com` y `dl.google.com` están bloqueados por el proxy del laboratorio (respuesta 403/000).
- [S] Google pide para compilar AOSP 12 bastante más disco (del orden de 250 GB o más) y RAM (16 GB mínimo, 64 GB recomendado). No lo verifiqué aquí porque el código fuente no se puede descargar.
- Variante más cercana que sí es Android: binarios AOSP 12 (`SP1A.210812.016.C2`, userdebug) del proyecto **redroid** (Apache-2.0),
  descargados de Docker Hub con verificación SHA-256 de cada capa (`lab/regpull.py`), a los que se agregó
  kernel, initramfs, arranque, launcher, servicios y reducción. El `fingerprint` dice `redroid`; no se oculta.

## Mediciones (QEMU 8.2.2, TCG sin KVM, 4 vCPU, 4 GB)
| Medida | Valor | Tipo |
|---|---|---|
| Arranque hasta `sys.boot_completed=1` | 135 s (kernel) | [H] emulado, sin aceleración |
| Datos leídos del pendrive durante el arranque | 706 762 sectores = 362 MB | [H] `/sys/block/sda/stat` |
| Datos escritos en el pendrive en el primer arranque | 128 656 sectores = 66 MB | [H] |
| RAM usada al terminar el arranque | ~0,9 GB de 4 GB | [H] `/proc/meminfo` |
| Una captura de SurfaceFlinger (`screencap`) | 3,1 s | [H] por eso el espejo de pantalla va a ~0,3 cuadros/s en emulación |

### USB 1.0 / 1.1 / 2.0 / 3.0 [E]
Con los 362 MB que el sistema lee al arrancar:
| USB | Velocidad nominal | Rendimiento práctico típico de almacenamiento | Solo leer 362 MB |
|---|---|---|---|
| 1.0 low speed | 1,5 Mbit/s | no admite almacenamiento masivo | imposible |
| 1.1 full speed | 12 Mbit/s | ~0,8–1 MB/s | ~6–8 min |
| 2.0 high speed | 480 Mbit/s | ~20–35 MB/s | ~10–18 s |
| 3.0 | 5 Gbit/s | limitado por el pendrive | segundos |
Las cifras prácticas son estimaciones habituales, no mediciones de este laboratorio (QEMU no limita el ancho de banda del bus).
Conclusión: con USB 1.1 Android arrancaría pero muy lento; el squashfs comprimido y el overlay en RAM reducen lecturas y escrituras.
**La velocidad del puerto no es el problema principal:** el televisor tiene que tener una forma de arrancar o ejecutar código desde USB, y eso es lo que falta en los TV no Smart investigados.

## Nivel de madurez alcanzado
| Nivel | Estado | Evidencia |
|---|---|---|
| 0 Conceptual | Cumplido | este documento |
| 1 Compilado | **Cumplido** | `build_image.sh`, imagen y SHA-256 |
| 2 Emulado | **Cumplido parcialmente** | arranque desde USB emulado, interfaz, teclado, red, listas, recuperación: sí. **Video: no** (ver abajo) |
| 3 Hardware equivalente | No alcanzado | no hay PC físico ni placa disponible en este laboratorio |
| 4 Televisor real | No alcanzado | ningún TV con vía de arranque USB documentada; el TV piloto no la tiene |
| 5 Smart TV funcional | No alcanzado | — |
| 6 Producto distribuible | No alcanzado | falta lo anterior y las claves productivas |

## Problemas conocidos (con evidencia)
1. **Video no se ve en el emulador.** El HLS se descarga y se prepara (426x240, `tests/results/usbtv-os/lab-server.log`), pero
   el decodificador Codec2 falla con `C2SoftAvcDec: graphic view map failed 14` y luego `Decoder (video) reported error`.
   Causa probable [S]: el gralloc de redroid usa ashmem y el kernel 6.8 ya no tiene ashmem (se usa memfd). Vía de solución:
   compilar un módulo ashmem externo para este kernel, o usar virtio-gpu con gralloc gbm. No hecho en este ciclo.
2. **El espejo de pantalla es lento y a veces muestra un cuadro negro** (2 de 11 capturas finales). En emulación cada captura tarda 3,1 s.
   En hardware real sería más rápido, pero la solución correcta es un compositor de hardware (HWC/DRM), no el espejo.
3. Solo arranque BIOS/CSM (MBR + SYSLINUX). UEFI puro no está hecho.
4. Solo x86_64. Para ARM existe la misma base (redroid tiene arm64), pero no se construyó ni se probó.
5. `usbtv.win` no resuelve desde el laboratorio (DNS bloqueado): la integración productiva de listas **no está verificada** contra el dominio.
6. La consola de `depuracion` es root por puerto serie: solo para laboratorio.

## Construir y probar
```
USBTV_PUBKEY=<base64> bash usbtv-os/build.sh                     # imagen en usbtv-os/out/
python3 usbtv-os/lab/make_lab_lists.py LISTAS http://10.0.2.2:8088/hls CLAVE.pem   # listas de laboratorio firmadas
python3 usbtv-os/lab/serve_lab.py RAIZ 8088                       # servidor local equivalente a usbtv.win
bash usbtv-os/lab/run-qemu.sh usbtv-os/out/usbtv-os-0.4.0-x86_64.img arranque.log   # pendrive USB emulado
usbtv-os/lab/ser.py 'getprop sys.boot_completed'                  # consola serie
usbtv-os/lab/key.sh down ret ; usbtv-os/lab/shot.sh pantalla.png  # teclas y captura de la salida de video de QEMU
```
