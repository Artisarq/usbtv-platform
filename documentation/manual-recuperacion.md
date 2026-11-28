# Manual de recuperación (USBTV OS 0.4.0 y apps)

## USBTV OS
- **Automática:** si una versión nueva no termina de arrancar 3 veces seguidas, el initramfs vuelve solo a la versión anterior
  (probado en QEMU: `tests/results/usbtv-os/prueba-rollback-qemu.txt`). Queda anotado en `boot/update.log` del pendrive.
- **Manual desde un PC:** monte la partición `USBTV` del pendrive y ejecute
  `python3 updater/usbtv_update.py volver --usb /ruta/montaje`.
- **Menú de arranque (SYSLINUX):** `recuperacion` abre una consola del initramfs (puerto serie y pantalla); `depuracion` abre consola root de Android por puerto serie.
- **Último recurso:** volver a grabar la imagen con USBTV Installer (borra `/data`, es decir, la caché de listas).
- USBTV OS no modifica el equipo: basta retirar el pendrive para volver al sistema original.

## Apps ReSmart TV (Samsung, LG, Android TV)
Retire el pendrive o desinstale la app desde el menú del TV. La app nunca modifica el firmware.
