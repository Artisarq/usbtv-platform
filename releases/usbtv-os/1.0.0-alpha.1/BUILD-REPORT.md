# Informe de compilacion: USBTV OS 1.0.0-alpha.1

- Compilacion: `20261204T0950Z` (2026-12-04T09:50:00+00:00)
- Metodo: compilacion derivada (`operating-system/src/os/rebuild_from_base.sh`) sobre la imagen publicada `usbtv-os-0.4.1-x86_64.img` (SHA-256 `6b60c40b6aac2d48a11271c0c7cb362717c482a19fdac8c5c57b4b63aaf75776`), que a su vez se construyo con `operating-system/build.sh` desde los binarios AOSP 12 de redroid.
- Se conserva de la base: kernel Linux 6.8.0-151, initramfs (su `init` es identico a `src/os/init.stage0`, comprobado en la compilacion) y binarios Android.
- Se reemplaza: launcher USBTV (`USBTVLauncher-1.0.0-alpha.1.apk`, compilado desde `operating-system/src/launcher` con javac + d8/dx, firmado con la clave del proyecto), `usbtv.rc`, `usbtv-bootok.sh`, `usbtv-devperm.sh`, permisos por defecto del launcher, `build.prop` (version, canal, idioma es-CL, zona America/Santiago) y `syslinux.cfg` (menu visible 3 s).
- Se agrega: contenido de laboratorio propio en `/usbtv/media` (`operating-system/lab/make_lab_media.sh`).
- Por que no se compila AOSP desde el codigo fuente: ver `operating-system/README.md` (fuentes de Google bloqueadas en este laboratorio y recursos insuficientes).

## Artefactos

| Archivo | Bytes | SHA-256 |
|---|---|---|
| USBTVLauncher-1.0.0-alpha.1.apk | 44411 | `61d690331cae417b2f4740ce4eccc0cf02e9c4019a70086b06e8078f00f2cf6d` |
| system-1.0.0-alpha.1-x86_64.sqfs | 514891776 | `d5b269658bcde0d7c9f0a3a60682b593a089209533e4bb87e6188f69cd29e83a` |
| usbtv-os-1.0.0-alpha.1-x86_64.img | 2270167040 | `9ccf23da4c28a8f9788dd339bb4e2fa38335f105922aed23fe3606f60b91258d` |
| usbtv-os-1.0.0-alpha.1-x86_64.img.zst | 537282145 | `636d1de0f979b0bb478375f246acb594f16490f939169ab4bb4bf10af87997b5` |

Firma de laboratorio del manifiesto: `manifest.json.sig` (Ed25519, clave publica en `firma-laboratorio.pub.b64`).
Commit: `e5871b1b4ff2916f3d02c6639abd94a009b20b04`.
