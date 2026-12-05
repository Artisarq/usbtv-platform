"""Aviso anonimo y voluntario a usbtv.win cuando se prepara un pendrive (contador "USB preparados").

Que se envia (y nada mas): un id aleatorio del pendrive, un token aleatorio (el sitio guarda solo su SHA-256), el modelo
de TV elegido en el catalogo, la version de USBTV OS, la del instalador, el sistema del PC (windows/macos/linux) y el
origen (installer_gui/app/cli). Ni nombre, ni correo, ni rutas, ni numero de serie. El sitio no guarda la IP.

Ademas se deja en la particion USBTV_BOOT del pendrive el archivo usbtv/registro.json con el id, el token y el
consentimiento. USBTV OS lo lee al arrancar y, si hay internet y el consentimiento sigue activo, avisa el arranque con
el mismo id (contador "TV recuperados"; los arranques en emulacion o en un PC no cuentan como TV).

Solo biblioteca estandar. Ninguna funcion publica lanza excepciones ni bloquea mas de `timeout` segundos.

Uso desde otra app (por ejemplo usb-creator/app de los paquetes .dmg/.exe):
    import aviso_uso
    r = aviso_uso.enviar("samsung-un28f4000-piloto", "1.0.0-alpha.1", origen="app")      # al terminar la verificacion
    # r = {"ok": bool, "id": "...", "enviado": bool, "pendrive": ruta|None, "detalle": "..."}
"""
from __future__ import annotations

import datetime as dt
import json
import os
import platform
import secrets
import subprocess
import sys
import threading
import time
import urllib.request

URL = os.environ.get("USBTV_AVISOS_URL", "https://app.usbtv.win/api/avisos/preparado")
ETIQUETA_BOOT = "USBTV_BOOT"
# Texto anterior (casilla opcional). Se conserva por compatibilidad con versiones de la app que aun lo importan.
TEXTO_CONSENTIMIENTO = ("Contar este pendrive en los indicadores públicos de usbtv.win. Se envía solo un número al azar, "
                        "el modelo de TV elegido, la versión y el sistema de este computador. Sin nombre, correo ni IP. "
                        "Si el televisor arranca USBTV OS con internet, avisará una vez con el mismo número.")
POLITICA_URL = "https://app.usbtv.win/privacidad#avisos"
# Politica que el instalador muestra al inicio. Aceptarla ("Siguiente") autoriza los avisos; sin aceptarla la
# instalacion no sigue (decision de Manuel, 05-dic-2026).
TEXTO_POLITICA = (
    "Política de privacidad de USBTV Installer\n\n"
    "Para contar cuántos televisores vuelven a funcionar, USBTV envía dos avisos anónimos a usbtv.win:\n"
    "1. Al terminar de grabar el pendrive: un número al azar del pendrive, el modelo de TV que elegiste, la versión "
    "de USBTV OS y del instalador, y el sistema de este computador (Windows, macOS o Linux).\n"
    "2. La primera vez que el televisor arranca USBTV OS con internet: el mismo número, la versión, la arquitectura del "
    "procesador y datos del hardware que sirven para descartar emulación (por ejemplo, el fabricante de la placa).\n\n"
    "No se envía tu nombre, correo, ubicación, archivos ni números de serie. El sitio no guarda tu dirección IP: para "
    "frenar abusos usa durante el mismo día una huella cifrada de la IP, que se borra al día siguiente. Las cifras "
    "totales se publican en app.usbtv.win.\n\n"
    "Si después no quieres que el televisor avise, borra el archivo usbtv/registro.json de la partición USBTV_BOOT "
    "del pendrive.\n\n"
    "Al pulsar Siguiente aceptas esta política. Si no la aceptas, la instalación no continúa.\n"
    "Política completa: " + POLITICA_URL)
try:
    VERSION_INSTALADOR = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "VERSION"),
                              encoding="utf-8").read().strip()
except OSError:
    VERSION_INSTALADOR = ""


def so_local() -> str:
    return {"win32": "windows", "darwin": "macos"}.get(sys.platform, "linux" if sys.platform.startswith("linux") else "otro")


def nuevo_registro(modelo: str, version_os: str, origen: str = "installer_gui", consentimiento: bool = True) -> dict:
    return {"formato": 1, "id": secrets.token_hex(16), "token": secrets.token_hex(32), "modelo": modelo or "otro",
            "version_os": version_os or "", "origen": origen, "consentimiento": bool(consentimiento),
            "creado": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "nota": "Archivo de USBTV. Para no avisar el arranque, cambie consentimiento a false o borre este archivo."}


def cuerpo_aviso(reg: dict, so: str | None = None) -> dict:
    """Exactamente lo que viaja al sitio (las pruebas comprueban que no haya mas campos)."""
    return {"id": reg["id"], "token": reg["token"], "consentimiento": True, "modelo": reg["modelo"],
            "version_os": reg["version_os"], "version_instalador": VERSION_INSTALADOR, "so": so or so_local(),
            "origen": reg["origen"]}


def enviar_preparado(reg: dict, so: str | None = None, timeout: float = 6, url: str | None = None) -> dict:
    if not reg.get("consentimiento"):
        return {"enviado": False, "detalle": "sin consentimiento: no se envio nada"}
    datos = json.dumps(cuerpo_aviso(reg, so)).encode()
    req = urllib.request.Request(url or URL, data=datos, method="POST",
                                 headers={"content-type": "application/json", "user-agent": "USBTV-Installer"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return {"enviado": r.status in (200, 201), "detalle": f"HTTP {r.status}"}
    except Exception as e:  # sin red, sitio caido, 4xx: el pendrive igual queda listo
        return {"enviado": False, "detalle": f"no se pudo avisar: {e}"[:200]}


def escribir_en_pendrive(reg: dict, punto: str) -> str | None:
    """Escribe usbtv/registro.json en la particion USBTV_BOOT montada en `punto`. Devuelve la ruta o None."""
    try:
        d = os.path.join(punto, "usbtv")
        os.makedirs(d, exist_ok=True)
        ruta = os.path.join(d, "registro.json")
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(reg, f, ensure_ascii=False, indent=0)
            f.flush()
            os.fsync(f.fileno())
        return ruta
    except OSError:
        return None


def _etiqueta_windows(letra: str) -> str:
    import ctypes
    buf = ctypes.create_unicode_buffer(64)
    ok = ctypes.windll.kernel32.GetVolumeInformationW(f"{letra}:\\", buf, 64, None, None, None, None, 0)
    return buf.value if ok else ""


def buscar_volumen_boot() -> str | None:
    """Punto de montaje de la particion USBTV_BOOT de un pendrive recien grabado, o None."""
    try:
        if sys.platform == "win32":
            for c in "DEFGHIJKLMNOPQRSTUVWXYZ":
                if os.path.exists(f"{c}:\\") and _etiqueta_windows(c).upper() == ETIQUETA_BOOT:
                    return f"{c}:\\"
            return None
        cands = [f"/Volumes/{ETIQUETA_BOOT}"]
        for base in ("/media", "/run/media"):
            for raiz, dirs, _ in os.walk(base):
                if ETIQUETA_BOOT in dirs:
                    cands.append(os.path.join(raiz, ETIQUETA_BOOT))
                if raiz.count(os.sep) - base.count(os.sep) >= 2:
                    dirs[:] = []
        return next((c for c in cands if os.path.isdir(c)), None)
    except OSError:
        return None


def montar_boot(disco: str | None) -> None:
    """Intenta montar la particion de arranque de un disco recien grabado (sin privilegios extra). Best effort."""
    if not disco:
        return
    try:
        if sys.platform == "darwin":
            subprocess.run(["diskutil", "mountDisk", disco], capture_output=True, timeout=30)
        elif sys.platform.startswith("linux"):
            p1 = disco + ("p1" if disco[-1].isdigit() else "1")
            subprocess.run(["udisksctl", "mount", "--no-user-interaction", "-b", p1], capture_output=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        pass


def esperar_y_marcar(reg: dict, espera: float = 0, intervalo: float = 5, disco: str | None = None) -> str | None:
    """Busca USBTV_BOOT (montandola si hace falta) hasta `espera` segundos y escribe el registro. Devuelve la ruta."""
    montar_boot(disco)
    fin = time.monotonic() + espera
    while True:
        punto = buscar_volumen_boot()
        # un USBTV_BOOT que ya tiene registro es un pendrive anterior (la imagen recien grabada no lo trae)
        if punto and not os.path.exists(os.path.join(punto, "usbtv", "registro.json")):
            return escribir_en_pendrive(reg, punto)
        if time.monotonic() >= fin:
            return None
        time.sleep(intervalo)


def marcar_y_avisar(reg: dict, espera: float = 0, disco: str | None = None, so: str | None = None) -> dict:
    """Espera la particion USBTV_BOOT, deja el registro y avisa. Pensado para Windows+Rufus, donde la grabacion
    termina fuera del instalador: el aviso se manda solo cuando aparece el pendrive recien grabado."""
    try:
        ruta = esperar_y_marcar(reg, espera, disco=disco)
        if not ruta:
            return {"ok": True, "id": reg["id"], "enviado": False, "pendrive": None,
                    "detalle": "no aparecio la particion USBTV_BOOT: no se aviso"}
        r = enviar_preparado(reg, so)
        return {"ok": True, "id": reg["id"], "enviado": r["enviado"], "pendrive": ruta, "detalle": r["detalle"]}
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "id": None, "enviado": False, "pendrive": None, "detalle": str(e)[:200]}


def enviar(modelo: str, version: str, so: str | None = None, origen: str = "app", punto_montaje: str | None = None,
           consentimiento: bool = True, timeout: float = 6, disco: str | None = None) -> dict:
    """Todo en una llamada: crea el registro, lo deja en el pendrive (si encuentra USBTV_BOOT) y avisa al sitio.
    Nunca lanza excepciones. Con consentimiento=False no envia ni escribe nada."""
    try:
        if not consentimiento:
            return {"ok": True, "id": None, "enviado": False, "pendrive": None, "detalle": "aviso desactivado por la persona"}
        reg = nuevo_registro(modelo, version, origen, True)
        ruta = escribir_en_pendrive(reg, punto_montaje) if punto_montaje else esperar_y_marcar(reg, 0, disco=disco)
        r = enviar_preparado(reg, so, timeout)
        return {"ok": True, "id": reg["id"], "enviado": r["enviado"], "pendrive": ruta, "detalle": r["detalle"],
                "registro": reg}
    except Exception as e:  # noqa: BLE001 - promesa de la API: nunca romper la preparacion
        return {"ok": False, "id": None, "enviado": False, "pendrive": None, "detalle": str(e)[:200]}


def enviar_en_segundo_plano(*a, alfinal=None, **k) -> threading.Thread:
    """Igual que enviar() pero en un hilo; alfinal(resultado) se llama al terminar."""
    def run():
        r = enviar(*a, **k)
        if alfinal:
            alfinal(r)
    t = threading.Thread(target=run, daemon=True)
    t.start()
    return t
