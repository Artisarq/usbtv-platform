"""Nucleo de "USBTV Instalador" (app de un clic para macOS y Windows).

Lo usan la ventana (usbtv_app.py) y el proceso con permisos de administrador que graba el pendrive. No tiene interfaz
y se puede probar en Linux grabando en un archivo que hace de pendrive.

Reglas de seguridad (no se relajan):
  - Solo se graba un disco USB extraible, sin particiones del sistema, de al menos el tamano de la imagen y de no mas
    de 256 GB. Se revisa al listar y se vuelve a revisar justo antes de escribir (el disco pudo cambiar).
  - El manifiesto preparar.json debe tener firma Ed25519 valida de una clave de USBTV. Sin eso no se descarga nada.
  - La descarga se compara con su SHA-256 antes de tocar el disco. La imagen descomprimida tambien: se escribe todo
    menos el primer MiB, se comprueba el SHA-256 y solo entonces se escribe el primer MiB (tabla de particiones).
    Si algo falla antes, el pendrive queda sin tabla de particiones y ningun sistema lo monta a medias.
  - Despues se relee todo lo escrito y se compara el SHA-256.
  - Modo de prueba de CI (--prueba-ci + variable USBTV_PRUEBA_CI=1): permite ademas discos VIRTUALES (imagen de
    disco de macOS, VHD de Windows) para probar la grabacion real en los runners. Nunca discos fisicos internos.
"""
from __future__ import annotations

import base64
import hashlib
import json
import logging
import lzma
import os
import re
import shutil
import socket
import ssl
import subprocess
import sys
import tempfile
import time
import urllib.request

APP_VERSION = "1.4.1"
APP_NOMBRE = "USBTV Instalador"
MIB = 1 << 20
CABECERA = MIB          # se escribe al final
BLOQUE = 4 * MIB
MAX_GB = 256
NO_VENTANA = 0x08000000 if sys.platform == "win32" else 0  # CREATE_NO_WINDOW: sin consolas que parpadean


def _base():
    """Carpeta con los recursos: dentro del ejecutable de PyInstaller (sys._MEIPASS) o usb-creator/ en el codigo."""
    if getattr(sys, "frozen", False):
        return getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


BASE = _base()
if BASE not in sys.path:
    sys.path.insert(0, BASE)
import ed25519_puro  # noqa: E402
import usbtv_installer as I  # noqa: E402

Bloqueo = I.Bloqueo
log = logging.getLogger("usbtv")


class PermisoMac(Bloqueo):
    """macOS no dejo abrir el pendrive: falta 'Acceso total al disco' para la app o se cancelo la contrasena."""


def iniciar_registro(carpeta=None):
    """Registro detallado de cada intento (para investigar fallos). Devuelve la ruta del archivo."""
    if carpeta is None:
        if sys.platform == "darwin":
            carpeta = os.path.expanduser("~/Library/Logs/USBTV")
        else:
            carpeta = os.path.join(carpeta_cache(), "registros")
    os.makedirs(carpeta, exist_ok=True)
    ruta = os.path.join(carpeta, time.strftime("instalador-%Y%m%d-%H%M%S.log"))
    h = logging.FileHandler(ruta, encoding="utf-8")
    h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    log.addHandler(h)
    log.setLevel(logging.DEBUG)
    import platform
    log.info("USBTV Instalador %s | Python %s | %s %s | %s", APP_VERSION, sys.version.split()[0], platform.system(),
             platform.release(), platform.mac_ver()[0] or platform.version())
    return ruta


def recurso(*partes):
    return os.path.join(BASE, *partes)


def modo_prueba(flag):
    return bool(flag) and os.environ.get("USBTV_PRUEBA_CI") == "1"


# ------------------------------------------------------------------ manifiesto firmado
def cargar_manifiesto(ruta=None, claves=None, exigir_firma=True):
    ruta = ruta or recurso("preparar.json")
    claves = claves or recurso("installer_gui", "claves-publicas.json")
    raw = open(ruta, "rb").read()
    man = json.loads(raw)
    if exigir_firma:
        try:
            sig = base64.b64decode(open(ruta + ".sig", "rb").read().strip(), validate=True)
        except (OSError, ValueError):
            raise Bloqueo("el manifiesto de descargas no tiene una firma legible. No se usa.")
        ok = [k for k in json.load(open(claves, encoding="utf-8"))["claves"]
              if ed25519_puro.verify(base64.b64decode(k["publica_b64"]), raw, sig)]
        if not ok:
            raise Bloqueo("la firma del manifiesto no corresponde a ninguna clave de USBTV. No se usa.")
        man["_firma"] = ok[0]["id"]
    im = man.get("imagen") or {}
    for k in ("url", "archivo", "sha256_comprimida", "bytes_comprimida", "sha256_img", "bytes_img"):
        if k not in im:
            raise Bloqueo(f"al manifiesto le falta imagen.{k}")
    return man


# ------------------------------------------------------------------ descarga
def carpeta_cache():
    if sys.platform == "darwin":
        c = os.path.expanduser("~/Library/Caches/USBTV")
    elif sys.platform == "win32":
        c = os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"), "USBTV")
    else:
        c = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "usbtv")
    os.makedirs(c, exist_ok=True)
    return c


def contexto_ssl():
    """macOS: el Python de python.org no usa los certificados del sistema; se usa el paquete certifi incluido."""
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return ssl.create_default_context()


def sha256_archivo(ruta, progreso=None):
    h = hashlib.sha256(); n = 0; total = os.path.getsize(ruta)
    with open(ruta, "rb") as f:
        for b in iter(lambda: f.read(BLOQUE), b""):
            h.update(b); n += len(b)
            if progreso:
                progreso("verificando", n, total)
    return h.hexdigest()


def descargar(im, cache=None, progreso=None, abrir=None):
    """Descarga la imagen comprimida (o reutiliza la ya descargada) y comprueba tamano y SHA-256."""
    destino = os.path.join(cache or carpeta_cache(), im["archivo"])
    if os.path.exists(destino) and os.path.getsize(destino) == im["bytes_comprimida"]:
        if sha256_archivo(destino, progreso) == im["sha256_comprimida"]:
            return destino
        os.remove(destino)
    libre = shutil.disk_usage(os.path.dirname(destino)).free
    if libre < im["bytes_comprimida"] + 50 * MIB:
        raise Bloqueo(f"falta espacio en el disco del computador: se necesitan {im['bytes_comprimida'] / 1e9:.1f} GB libres.")
    parte = destino + ".part"
    abrir = abrir or (lambda url: urllib.request.urlopen(
        urllib.request.Request(url, headers={"User-Agent": f"usbtv-instalador/{APP_VERSION}"}), timeout=60,
        context=contexto_ssl()))
    h = hashlib.sha256(); n = 0
    try:
        with abrir(im["url"]) as r, open(parte, "wb") as f:
            for b in iter(lambda: r.read(MIB), b""):
                f.write(b); h.update(b); n += len(b)
                if progreso:
                    progreso("descargando", n, im["bytes_comprimida"])
    except Bloqueo:
        raise
    except Exception as e:  # sin red, 404, certificado, etc.
        raise Bloqueo(f"no se pudo descargar la imagen ({e}). Revisa la conexion a internet y vuelve a intentarlo.")
    if n != im["bytes_comprimida"] or h.hexdigest() != im["sha256_comprimida"]:
        os.remove(parte)
        raise Bloqueo("la descarga no coincide con el SHA-256 publicado; se borro. Vuelve a intentarlo.")
    os.replace(parte, destino)
    return destino


def abrir_descompresor(ruta):
    """Flujo de lectura de la imagen descomprimida. .zst: modulo compression.zstd (Python 3.14) o zstandard."""
    if ruta.endswith(".xz"):
        return lzma.open(ruta, "rb")
    if ruta.endswith(".zst"):
        try:
            from compression import zstd  # Python 3.14+
            return zstd.open(ruta, "rb")
        except ImportError:
            pass
        try:
            import zstandard
        except ImportError:
            raise Bloqueo("esta copia del instalador no puede abrir archivos .zst (falta el descompresor).")
        return zstandard.ZstdDecompressor().stream_reader(open(ruta, "rb"), closefd=True)
    return open(ruta, "rb")


# ------------------------------------------------------------------ discos
VIRTUALES = {"disk image", "virtual interface", "file backed virtual", "15"}  # solo en modo de prueba de CI


def leer_discos():
    if sys.platform == "win32":
        return info_windows(discos_windows_crudo())
    return I.leer_discos()


def pendrives(tam_imagen, info=None, max_gb=MAX_GB):
    """Lista de pendrives aptos (formato lsblk de usbtv_installer). Los discos internos ni aparecen."""
    info = info if info is not None else leer_discos()
    aptos = []
    for d in info.get("blockdevices", []):
        if d.get("solo_lectura"):
            continue
        try:
            I.revisar_disco({"blockdevices": [d]}, d["path"], tam_imagen, max_gb)
            aptos.append(d)
        except Bloqueo:
            pass
    return aptos


def nombre_disco(d):
    etiquetas = [c.get("label") for c in d.get("children") or [] if c.get("label")]
    modelo = (d.get("model") or "").strip() or "Pendrive USB"
    if etiquetas and etiquetas[0] != modelo:
        modelo = f"{etiquetas[0]} ({modelo})"
    return f"{modelo} — {int(d.get('size') or 0) / 1e9:.1f} GB ({os.path.basename(d['path'])})"


def _revisar_prueba(info, ruta, tam, max_gb, bus_crudo):
    """Modo prueba de CI: acepta un disco virtual tratandolo como USB, con las demas comprobaciones intactas."""
    d = next((x for x in info.get("blockdevices", []) if x.get("path") == ruta), None)
    if d is None:
        raise Bloqueo(f"{ruta} no aparece en la lista de discos.")
    if str(bus_crudo).strip().lower() not in VIRTUALES:
        raise Bloqueo(f"modo prueba: {ruta} no es un disco virtual (bus {bus_crudo}); no se graba.")
    d = dict(d, tran="usb", rm=True, hotplug=True)
    return I.revisar_disco({"blockdevices": [d]}, ruta, tam, max_gb)


# --- macOS
def desmontar_mac(disco):
    r = subprocess.run(["diskutil", "unmountDisk", "force", "/dev/" + disco], capture_output=True, text=True, timeout=120)
    log.info("diskutil unmountDisk %s -> %s %s", disco, r.returncode, (r.stdout + r.stderr).strip())
    if r.returncode:
        raise Bloqueo("macOS no dejo desmontar el pendrive: " + (r.stderr or r.stdout).strip())


AUTHOPEN = "/usr/libexec/authopen"


def abrir_con_authopen(ruta, timeout=300):
    """Abre el dispositivo con authopen de Apple: macOS pide la contrasena de administrador con su propia ventana y
    entrega el descriptor abierto por un socket (SCM_RIGHTS). Es la via que usan los grabadores de imagenes en macOS."""
    padre, hijo = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
    try:
        p = subprocess.Popen([AUTHOPEN, "-stdoutpipe", "-o", str(os.O_RDWR), ruta], stdout=hijo.fileno(),
                             stdin=subprocess.DEVNULL, stderr=subprocess.PIPE)
        hijo.close()
        padre.settimeout(timeout)
        try:
            _msg, fds, _f, _a = socket.recv_fds(padre, 64, 1)
        except (socket.timeout, OSError) as e:
            p.kill()
            raise PermisoMac(f"authopen no respondio ({e}).")
        err = ""
        try:
            _, err = p.communicate(timeout=30)
            err = (err or b"").decode(errors="replace").strip()
        except subprocess.TimeoutExpired:
            p.kill()
        log.info("authopen %s -> codigo %s, fds %s, stderr %r", ruta, p.returncode, fds, err)
        if not fds:
            if p.returncode in (1,) and not err:
                raise PermisoMac("no se autorizo el acceso al pendrive (contrasena cancelada).")
            raise PermisoMac(f"macOS no permitio abrir el pendrive ({err or 'codigo ' + str(p.returncode)}).")
        return fds[0]
    finally:
        padre.close()


def abrir_disco_mac(disco, permitir_directo=False):
    """Descriptor de /dev/rdiskN listo para escribir. permitir_directo solo en CI como root si authopen no responde."""
    ruta = "/dev/r" + disco
    try:
        return abrir_con_authopen(ruta, timeout=60 if permitir_directo else 300), "authopen"
    except PermisoMac:
        if not (permitir_directo and os.geteuid() == 0):
            raise
        log.warning("authopen no entrego el disco; modo prueba como root: apertura directa")
        return os.open(ruta, os.O_RDWR), "directo"


def expulsar_mac(disco):
    subprocess.run(["diskutil", "eject", "/dev/" + disco], capture_output=True, timeout=120)


# --- Windows
PS_DISCOS = ("Get-Disk | Select-Object Number,FriendlyName,BusType,Size,IsBoot,IsSystem,IsOffline,IsReadOnly,"
             "UniqueId,SerialNumber | ConvertTo-Json -Compress")


def _ps(cmd, timeout=120):
    r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", cmd], capture_output=True,
                       text=True, timeout=timeout, creationflags=NO_VENTANA)
    if r.returncode:
        raise Bloqueo("PowerShell fallo: " + (r.stderr or r.stdout).strip()[:400])
    return r.stdout


def discos_windows_crudo():
    out = _ps(PS_DISCOS).strip() or "[]"
    d = json.loads(out)
    return d if isinstance(d, list) else [d]


def info_windows(crudo):
    info = I.normalizar_windows(crudo)
    for dev, c in zip(info["blockdevices"], crudo):
        dev["uid"] = c.get("UniqueId") or ""
        dev["numero"] = c.get("Number")
        dev["bus_crudo"] = str(c.get("BusType"))
        dev["solo_lectura"] = bool(c.get("IsReadOnly"))
    return info


def script_diskpart(numero):
    if not isinstance(numero, int) or numero < 0:
        raise Bloqueo(f"numero de disco no valido: {numero!r}")
    return f"select disk {numero}\nattributes disk clear readonly noerr\nonline disk noerr\nclean\nrescan\n"


def disco_windows_listo(numero, uid, tam, prueba=False, max_gb=MAX_GB):
    """Revisa de nuevo el disco por numero e identificador unico, lo limpia con diskpart (borra la tabla de
    particiones, asi Windows no tiene volumenes montados) y devuelve \\\\.\\PhysicalDriveN."""
    info = info_windows(discos_windows_crudo())
    ruta = f"\\\\.\\PhysicalDrive{numero}"
    d = next((x for x in info["blockdevices"] if x.get("numero") == numero), None)
    if d is None:
        raise Bloqueo("el pendrive ya no esta conectado.")
    if uid and d.get("uid") != uid:
        raise Bloqueo("el disco cambio desde que lo elegiste (otro dispositivo tiene ese numero). No se toco nada.")
    if d.get("solo_lectura"):
        raise Bloqueo("el pendrive esta protegido contra escritura (revisa su interruptor de bloqueo).")
    if prueba:
        _revisar_prueba(info, ruta, tam, max_gb, d.get("bus_crudo"))
    else:
        I.revisar_disco(info, ruta, tam, max_gb)
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        f.write(script_diskpart(numero))
    try:
        r = subprocess.run(["diskpart", "/s", f.name], capture_output=True, text=True, timeout=300, creationflags=NO_VENTANA)
    finally:
        os.remove(f.name)
    if r.returncode:
        raise Bloqueo("diskpart no pudo limpiar el pendrive: " + (r.stdout or r.stderr).strip()[-400:])
    time.sleep(2)
    return ruta


# ------------------------------------------------------------------ grabacion
def _abrir_destino(ruta, es_archivo):
    flags = os.O_RDWR | getattr(os, "O_BINARY", 0)
    if es_archivo:
        flags |= os.O_CREAT
    return os.open(ruta, flags, 0o644)


def _escribir_en(fd, pos, datos):
    os.lseek(fd, pos, os.SEEK_SET)
    vista = memoryview(datos)
    while vista:
        n = os.write(fd, vista)
        vista = vista[n:]


def _alinear(b, a=4096):
    resto = len(b) % a
    return b if not resto else b + bytes(a - resto)


def grabar(origen, sha_img, bytes_img, destino, progreso=None, es_archivo=False, fd=None):
    """Descomprime 'origen' directo al destino (sin archivo temporal de 2 GB) y verifica.

    Orden: todo menos el primer MiB -> comprobar SHA-256 de la imagen -> primer MiB -> sincronizar -> releer y comparar.
    """
    progreso = progreso or (lambda *a: None)
    h = hashlib.sha256(); leidos = 0
    cabecera = bytearray(); buf = bytearray(); buf_ini = CABECERA
    propio = fd is None
    if propio:
        fd = _abrir_destino(destino, es_archivo)
    log.info("grabando %s -> %s (%d bytes, fd %s)", origen, destino, bytes_img, "propio" if propio else "recibido")
    try:
        with abrir_descompresor(origen) as src:
            while True:
                b = src.read(BLOQUE)
                if not b:
                    break
                h.update(b)
                if leidos < CABECERA:
                    toma = min(len(b), CABECERA - leidos)
                    cabecera += b[:toma]
                    buf += b[toma:]
                else:
                    buf += b
                leidos += len(b)
                if leidos > bytes_img:
                    raise Bloqueo("la imagen descomprimida es mas grande de lo publicado. No se completo la grabacion.")
                while len(buf) >= BLOQUE:
                    _escribir_en(fd, buf_ini, bytes(buf[:BLOQUE]))
                    del buf[:BLOQUE]
                    buf_ini += BLOQUE
                progreso("grabando", leidos, bytes_img)
        if buf:
            _escribir_en(fd, buf_ini, _alinear(bytes(buf)))
        if leidos != bytes_img or h.hexdigest() != sha_img:
            raise Bloqueo("la imagen descomprimida no coincide con el SHA-256 publicado. El pendrive quedo sin tabla de "
                          "particiones (no se usa); vuelve a intentarlo.")
        _escribir_en(fd, 0, _alinear(bytes(cabecera)))
        os.fsync(fd)
        log.info("escritura terminada; SHA-256 de la imagen OK")
    except BaseException:
        if propio:
            os.close(fd)
        raise
    if propio:
        os.close(fd)
    progreso("comprobando", 0, bytes_img)
    hl = hashlib.sha256(); n = 0
    if propio:
        fd = os.open(destino, os.O_RDONLY | getattr(os, "O_BINARY", 0))
    os.lseek(fd, 0, os.SEEK_SET)
    try:
        while n < bytes_img:
            b = os.read(fd, min(BLOQUE, bytes_img - n) if es_archivo else BLOQUE)
            if not b:
                break
            b = b[:bytes_img - n]
            hl.update(b); n += len(b)
            progreso("comprobando", n, bytes_img)
    finally:
        if propio:
            os.close(fd)
    log.info("relectura: %d bytes sha256=%s", n, hl.hexdigest())
    if n != bytes_img or hl.hexdigest() != sha_img:
        raise Bloqueo("al releer el pendrive no coincide con la imagen: pendrive defectuoso o se desconecto.")
    return {"sha256": sha_img, "bytes": bytes_img, "verificacion": "OK"}


# ------------------------------------------------------------------ proceso de grabacion (con permisos)
class Estado:
    """Archivo JSON con el avance; la ventana lo lee mientras el proceso de administrador graba (macOS)."""

    def __init__(self, ruta=None):
        self.ruta = ruta
        self._ultimo = 0.0

    def __call__(self, fase, hecho=0, total=0, error=None, fin=False):
        ahora = time.monotonic()
        if not (fin or error or ahora - self._ultimo > 0.4):
            return
        self._ultimo = ahora
        if not self.ruta:
            return
        tmp = self.ruta + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"fase": fase, "hecho": hecho, "total": total, "error": error, "fin": fin}, f)
        os.replace(tmp, self.ruta)


def revisar_destino(disco, tam, prueba=False, uid=None):
    """Solo revisa (no desmonta ni limpia). La preparacion vuelve a revisar justo antes de escribir."""
    if sys.platform == "darwin":
        if not re.fullmatch(r"disk\d+", disco or ""):
            raise Bloqueo(f"identificador de disco no valido: {disco!r}")
        if prueba:
            datos = I._plist(["diskutil", "info", "-plist", disco])
            info = I.normalizar_macos(I._plist(["diskutil", "list", "-plist", disco]), {disco: datos},
                                      I.discos_sistema_macos(I._plist(["diskutil", "info", "-plist", "/"])))
            return _revisar_prueba(info, "/dev/" + disco, tam, MAX_GB, datos.get("BusProtocol", ""))
        return I.revisar_disco(I.discos_macos(), "/dev/" + disco, tam, MAX_GB)
    if sys.platform == "win32":
        numero = int(disco)
        info = info_windows(discos_windows_crudo())
        d = next((x for x in info["blockdevices"] if x.get("numero") == numero), None)
        if d is None:
            raise Bloqueo("el pendrive ya no esta conectado.")
        if uid and d.get("uid") != uid:
            raise Bloqueo("el disco cambio desde que lo elegiste (otro dispositivo tiene ese numero). No se toco nada.")
        if d.get("solo_lectura"):
            raise Bloqueo("el pendrive esta protegido contra escritura (revisa su interruptor de bloqueo).")
        if prueba:
            return _revisar_prueba(info, d["path"], tam, MAX_GB, d.get("bus_crudo"))
        return I.revisar_disco(info, d["path"], tam, MAX_GB)
    raise Bloqueo("en Linux usa el asistente usbtv-installer.sh (esta app es para macOS y Windows).")


def ejecutar_grabacion(origen, disco, estado=None, manifiesto=None, prueba=False, uid=None, expulsar=True):
    """Lo que corre con permisos de administrador. Vuelve a leer el manifiesto firmado (no confia en argumentos para
    los SHA-256), revisa la descarga y el disco, y graba. Devuelve un informe."""
    est = estado or Estado()
    man = cargar_manifiesto(manifiesto, exigir_firma=not prueba) if (manifiesto and prueba) else cargar_manifiesto()
    im = man["imagen"]
    revisar_destino(disco, im["bytes_img"], prueba, uid)  # primero el disco: rapido y sin tocar nada
    est("verificando", 0, im["bytes_comprimida"])
    if os.path.getsize(origen) != im["bytes_comprimida"] or sha256_archivo(origen, est) != im["sha256_comprimida"]:
        raise Bloqueo("el archivo descargado no coincide con el SHA-256 publicado.")
    fd, metodo = None, "directo"
    if sys.platform == "darwin":
        est("desmontando", 0, 0)
        revisar_destino(disco, im["bytes_img"], prueba)
        desmontar_mac(disco)
        est("permiso", 0, 0)
        destino = "/dev/r" + disco
        fd, metodo = abrir_disco_mac(disco, permitir_directo=prueba)
    elif sys.platform == "win32":
        est("desmontando", 0, 0)
        destino = disco_windows_listo(int(disco), uid, im["bytes_img"], prueba)
    else:
        raise Bloqueo("en Linux usa el asistente usbtv-installer.sh (esta app es para macOS y Windows).")
    est("grabando", 0, im["bytes_img"])
    try:
        rep = grabar(origen, im["sha256_img"], im["bytes_img"], destino, est, fd=fd)
    except PermissionError as e:
        if sys.platform == "darwin":
            raise PermisoMac(f"macOS no permitio escribir en el pendrive ({e}).")
        raise Bloqueo(f"Windows no permitio escribir en el pendrive ({e}). Cierra programas que lo esten usando.")
    finally:
        if fd is not None:
            try:
                os.close(fd)
            except OSError:
                pass
    rep.update(disco=disco, destino=destino, metodo=metodo, release=man.get("release"), app=APP_VERSION)
    if sys.platform == "darwin" and expulsar and not prueba:
        expulsar_mac(disco)
    est("listo", im["bytes_img"], im["bytes_img"], fin=True)
    return rep
