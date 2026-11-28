# Manual de instalación de USBTV OS 0.4.0 (laboratorio)

**Importante:** hoy ningún televisor tiene una vía comprobada para arrancar USBTV OS desde USB. Esta imagen arranca en un
PC x86_64 con BIOS/CSM o en una máquina virtual QEMU. El instalador lo indica y exige `--laboratorio`.

1. Descargue `usbtv-os-0.4.0-x86_64.img.zst` y verifique: `sha256sum -c usbtv-os-0.4.0-x86_64.img.zst.sha256`.
2. Descomprima: `zstd -d usbtv-os-0.4.0-x86_64.img.zst`.
3. Vea modelos y discos:
   `python3 usb-creator/usbtv_installer.py modelos` · `python3 usb-creator/usbtv_installer.py discos`
   El comando `discos` marca como NO aptos los discos que no son USB, los que tienen `/`, `/boot`, `/home` o swap, y los de más de 256 GB.
4. Grabe (Linux, como root):
   `python3 usb-creator/usbtv_installer.py grabar --modelo pc-x86_64-bios-usb --laboratorio --imagen usbtv-os-0.4.0-x86_64.img --disco /dev/sdX`
   Escriba exactamente `BORRAR sdX` cuando lo pida. Se desmonta, se graba, se relee todo y se compara el SHA-256.
   Queda `informe-preparacion.json`.
5. Arranque el PC desde el pendrive en modo Legacy/CSM. Primer arranque: varios minutos.
6. Manejo: flechas, Enter (OK), Esc o Retroceso (Atrás), Re Pág/Av Pág (CH+/CH-). Un control remoto USB HID que envíe esas teclas funciona igual.

Windows y macOS: la grabación directa no está habilitada porque no se pudo probar sin riesgo en este laboratorio.
