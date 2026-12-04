# Instalar y ejecutar USBTV OS 1.0.0-alpha.1

Plataforma validada: **QEMU q35 x86_64 (emulacion)**. Tambien deberia arrancar en un PC x86_64 con BIOS/CSM y arranque USB, pero eso **no esta probado**. No sirve para televisores.

## 1. Descargar y verificar

```
curl -LO https://github.com/Artisarq/usbtv-platform/releases/download/usbtv-os-1.0.0-alpha.1/usbtv-os-1.0.0-alpha.1-x86_64.img.zst
echo '15da20032cbbbfff2b62e71f01b68237ce1a8e17491f2485565818f2f0ae24fd  usbtv-os-1.0.0-alpha.1-x86_64.img.zst' | sha256sum -c -
zstd -d usbtv-os-1.0.0-alpha.1-x86_64.img.zst   # usbtv-os-1.0.0-alpha.1-x86_64.img, SHA-256 71c878b2c2c101e6ef07ee9d011caf05ab4df314712b213615f3723bcd5ebb00
```

## 2a. Probar en QEMU (sin pendrive)

```
qemu-system-x86_64 -machine q35 -accel kvm -cpu host -smp 4 -m 4096 \
  -device qemu-xhci,id=xhci -drive if=none,id=usb,format=raw,file=usbtv-os-1.0.0-alpha.1-x86_64.img \
  -device usb-storage,bus=xhci.0,drive=usb,bootindex=0 -netdev user,id=n0 -device virtio-net-pci,netdev=n0 -vga std
```
Sin KVM use `-accel tcg,thread=multi -cpu max` (Android tarda unos 2 minutos en arrancar). Teclado: flechas, Enter (OK), Esc (Atras), Re Pag/Av Pag (CH+/CH-), F/G/T/A/S/I (atajos).

## 2b. Grabar un pendrive con USBTV Installer

Interfaz grafica: `usb-creator/USBTV-Installer.command` (Mac), `USBTV-Installer.cmd` (Windows) o `python3 usb-creator/installer_gui/` (Linux).
Linea de comandos (Linux):
```
python3 usb-creator/usbtv_installer.py grabar --modelo pc-x86_64-bios-usb --imagen usbtv-os-1.0.0-alpha.1-x86_64.img --disco /dev/sdX --laboratorio
```
El instalador verifica el SHA-256, solo acepta discos USB extraibles, pide escribir `BORRAR /dev/sdX` y relee el pendrive para comparar.

## 3. Arrancar

Elija el pendrive en el menu de arranque del PC en modo Legacy/CSM. En `boot:` espere 3 s (normal) o escriba `recuperacion` o `depuracion`.

## Laboratorio reproducible

```
bash operating-system/lab/make_lab_media.sh MEDIA        # contenido de prueba propio
python3 operating-system/lab/make_lab_lists.py LAB/listas http://10.0.2.2:8088/hls CLAVE.pem
python3 operating-system/lab/test_release.py --image usbtv-os-1.0.0-alpha.1-x86_64.img --lab LAB --out EVIDENCIAS
```
