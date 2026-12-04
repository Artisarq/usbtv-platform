# Recuperacion de USBTV OS 1.0.0-alpha.1

USBTV OS no escribe en el disco interno del equipo: si algo falla, apague, quite el pendrive y el equipo vuelve a su sistema.

1. **Vuelta automatica de version:** cada arranque suma un intento en `boot/tries_<ranura>`; al completar el arranque se pone en 0. Si la ranura activa falla 3 veces, el initramfs vuelve sola a la ranura anterior (registrado en `boot/update.log`).
2. **Menu de arranque:** en `boot:` escriba `recuperacion` para una consola del initramfs (el pendrive queda montado en `/usb`), o `depuracion` para una consola root por puerto serie (laboratorio).
3. **Restablecer preferencias:** Configuracion > Restablecer preferencias de USBTV (OK dos veces). Borra favoritos, historial y ajustes del launcher.
4. **Borrar datos de Android:** desde `recuperacion`: `rm -rf /usb/data/*` y reiniciar. Se pierde todo lo instalado; el sistema queda como recien grabado.
5. **Volver a grabar:** use USBTV Installer con la misma imagen; verifica el SHA-256 antes y despues de grabar.

Probado en emulacion en 0.4.0 (`tests/results/usbtv-os/boot-rollback.log`, `prueba-rollback-qemu.txt`). En esta version no se repitio la prueba de vuelta automatica.
