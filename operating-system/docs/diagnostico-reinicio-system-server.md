# Reinicio de Android al abrir apps del sistema (T13): diagnóstico y corrección

**Síntoma.** En la prueba de laboratorio, al abrir el instalador de paquetes o la app Archivos, system_server se caía con
`java.lang.RuntimeException: Unknown error` en `BinderProxy.transactNative` (llamadas oneway como
`IAccessibilityManagerClient.setRelevantEventTypes` o `IApplicationThread.setProcessState`) y Android se reiniciaba solo.
Pasó una vez por ronda, siempre en emulación (QEMU con TCG en el laboratorio y con KVM en GitHub Actions), y hacía fallar
T13 (instalar un APK).

**Evidencia** (`tests/results/usbtv-os/diagnostico-reinicio-system-server/`):

1. `logcat-alrededor-del-fallo.txt`: justo antes del fallo, `IPCThreadState: *** BAD COMMAND 29204 received from Binder
   driver`. 29204 = 0x7214 = comando 20 del controlador binder, `BR_TRANSACTION_PENDING_FROZEN`.
2. En el código de Linux 6.8 (`drivers/android/binder.c`) ese comando se envía cuando se manda una transacción oneway a
   un proceso con `is_frozen`, que solo activa la ioctl `BINDER_FREEZE`. El libbinder de Android 12 no conoce ese comando
   (llegó en versiones posteriores), lo trata como `UNKNOWN_ERROR` y Java lo convierte en "Unknown error".
3. `kprobe-binder_ioctl_freeze.txt`: un kprobe sobre `binder_ioctl_freeze` muestra que quien congela es el hilo
   `CachedAppOptimizer` de Android, aunque `dumpsys activity settings` decía `use_freezer=false`.
4. En Android 12 `DEFAULT_USE_FREEZER = true`: el congelador se enciende al arrancar, antes de que `usbtv-bootok.sh`
   ejecute `settings put global cached_apps_freezer disabled`. Al apagarse después, las apps que ya estaban congeladas no
   se descongelan (la descongelación también comprueba `mUseFreezer`), y la siguiente llamada oneway a una de ellas
   provoca el fallo.

**Corrección** (`operating-system/src/os/rebuild_from_base.sh`): en `system/etc/task_profiles.json` el atributo
`FreezerState` apunta a `cgroup.freeze.usbtv-desactivado`, un archivo que no existe. `CachedAppOptimizer.isFreezerSupported()`
devuelve false desde el arranque y el congelador (cgroup y binder) nunca se usa. Los perfiles `Frozen`/`Unfrozen` siguen
siendo válidos.

**Resultado.** Ronda completa sobre la imagen corregida: 19 de 20 OK (T10 AVI no disponible), T13 OK, 0 excepciones
fatales del sistema y 0 del launcher (`tests/results/usbtv-os/1.0.0-alpha.1/`). Validado solo en emulación.
