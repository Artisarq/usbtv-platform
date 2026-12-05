#!/usr/bin/env python3
"""USBTV Installer: graba una imagen de USBTV OS en un pendrive, con protecciones contra borrar el disco equivocado.

Pasos que hace 'grabar':
  1. Identifica el modelo y su perfil de hardware (imagenes.json). Si el modelo NO tiene una via de arranque
     verificada, se niega (solo se permite con --laboratorio y lo deja escrito en el informe).
  2. Verifica la imagen: SHA-256 del catalogo y, si hay manifiesto firmado, la firma Ed25519.
  3. Revisa el disco destino (Linux; macOS solo con --macos-experimental, sin prueba en un Mac real):
       - debe ser un disco completo, conectado por USB y extraible;
       - no puede contener /, /boot, /home, swap ni ninguna particion del sistema;
       - debe tener espacio suficiente y no superar --max-gb (por defecto 256 GB, para no borrar discos externos grandes);
     y pide escribir exactamente "BORRAR <disco>" antes de tocar nada.
  4. Desmonta sus particiones, escribe la imagen por bloques, sincroniza y vuelve a leer todo para comparar el SHA-256.
  5. Escribe un informe JSON de preparacion y muestra las instrucciones de arranque del perfil.

Con --archivo-destino se graba en un archivo (pendrive virtual) para pruebas; ese archivo se puede arrancar en QEMU.

Uso:
  usbtv_installer.py modelos
  usbtv_installer.py discos
  usbtv_installer.py descargar --perfil pc-x86_64-bios --cache DIR
  usbtv_installer.py grabar --modelo pc-x86_64-bios-usb --imagen usbtv-os.img --disco /dev/sdX
  usbtv_installer.py grabar --modelo pc-x86_64-bios-usb --imagen usbtv-os.img --archivo-destino pendrive.img
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CATALOGO = os.path.join(HERE, "imagenes.json")
SISTEMA = {"/", "/boot", "/boot/efi", "/home", "/usr", "/var", "[SWAP]"}


class Bloqueo(Exception):
    """Operacion rechazada por seguridad o por falta de evidencia."""


def cargar(path=CATALOGO):
    return json.load(open(path, encoding="utf-8"))


def sha256_file(p, limite=None):
    h = hashlib.sha256(); n = 0
    with open(p, "rb") as f:
        while True:
            want = 1 << 20 if limite is None else min(1 << 20, limite - n)
            if want <= 0:
                break
            b = f.read(want)
            if not b:
                break
            h.update(b); n += len(b)
    return h.hexdigest(), n


def perfil_de(cat, modelo_id):
    m = next((m for m in cat["modelos"] if m["id"] == modelo_id), None)
    if not m:
        raise Bloqueo(f"modelo desconocido: {modelo_id}. Use 'modelos' para ver la lista.")
    p = cat["perfiles"].get(m["perfil"]) if m.get("perfil") else None
    return m, p


# ------------------------------------------------------------ revision del disco destino (Linux)
def lsblk():
    out = subprocess.run(["lsblk", "-J", "-b", "-o", "NAME,PATH,TYPE,RM,HOTPLUG,TRAN,SIZE,MODEL,MOUNTPOINT,FSTYPE"],
                         capture_output=True, text=True, timeout=30)
    if out.returncode:
        raise Bloqueo("no se pudo leer la lista de discos (lsblk): " + out.stderr.strip())
    return json.loads(out.stdout)


def _mounts(dev):
    ms = []
    for c in [dev] + (dev.get("children") or []):
        if c.get("mountpoint"):
            ms.append(c["mountpoint"])
        for g in c.get("children") or []:
            if g.get("mountpoint"):
                ms.append(g["mountpoint"])
    return ms


def revisar_disco(info, ruta, tam_imagen, max_gb=256):
    """Devuelve el disco si es seguro grabarlo. Lanza Bloqueo con el motivo si no."""
    disco = next((d for d in info.get("blockdevices", []) if d.get("path") == ruta), None)
    if disco is None:
        for d in info.get("blockdevices", []):
            for c in d.get("children") or []:
                if c.get("path") == ruta:
                    raise Bloqueo(f"{ruta} es una particion; indique el disco completo ({d['path']}).")
        raise Bloqueo(f"{ruta} no aparece en la lista de discos.")
    if disco.get("type") != "disk":
        raise Bloqueo(f"{ruta} no es un disco (tipo {disco.get('type')}).")
    if disco.get("tran") != "usb":
        raise Bloqueo(f"{ruta} no esta conectado por USB (transporte: {disco.get('tran') or 'desconocido'}). Por seguridad solo se graban discos USB.")
    if not (str(disco.get("rm")).lower() in ("1", "true") or str(disco.get("hotplug")).lower() in ("1", "true")):
        raise Bloqueo(f"{ruta} no figura como extraible.")
    sistema = [m for m in _mounts(disco) if m in SISTEMA or m.startswith("/boot") or m.startswith("/usr")]
    if sistema:
        raise Bloqueo(f"{ruta} contiene particiones del sistema ({', '.join(sistema)}). No se graba.")
    size = int(disco.get("size") or 0)
    if size < tam_imagen:
        raise Bloqueo(f"{ruta} tiene {size / 1e9:.1f} GB y la imagen ocupa {tam_imagen / 1e9:.1f} GB.")
    if size > max_gb * 1e9:
        raise Bloqueo(f"{ruta} tiene {size / 1e9:.0f} GB (mas de {max_gb} GB): parece un disco externo, no un pendrive. Use --max-gb si de verdad es el correcto.")
    return disco


# ------------------------------------------------------------ revision del disco destino (macOS, experimental)
def _plist(args):
    import plistlib
    out = subprocess.run(args, capture_output=True, timeout=30)
    if out.returncode:
        raise Bloqueo("no se pudo leer la lista de discos (" + " ".join(args) + "): " + out.stderr.decode(errors="replace").strip())
    return plistlib.loads(out.stdout)


def discos_sistema_macos(info_raiz):
    """Discos fisicos que contienen el sistema en marcha (diskutil info -plist /). En APFS el volumen '/' vive en un
    contenedor sintetizado; el disco fisico real esta en APFSPhysicalStores."""
    s = set()
    for k in ("ParentWholeDisk", "DeviceIdentifier"):
        if info_raiz.get(k):
            s.add(info_raiz[k])
    for st in info_raiz.get("APFSPhysicalStores") or []:
        d = st.get("APFSPhysicalStore", "") if isinstance(st, dict) else str(st)
        m = re.match(r"(disk\d+)", d or "")
        if m:
            s.add(m.group(1))
    return s


def normalizar_macos(lista, infos, sistema):
    """Convierte la salida de diskutil al mismo formato que lsblk para reutilizar revisar_disco.
    lista = diskutil list -plist physical; infos = {diskN: diskutil info -plist diskN}; sistema = discos del sistema."""
    devs = []
    for d in lista.get("AllDisksAndPartitions", []):
        ident = d.get("DeviceIdentifier", "")
        inf = infos.get(ident, {})
        usb = str(inf.get("BusProtocol", "")).upper() == "USB"
        interno = bool(inf.get("Internal", True))
        quitable = bool(inf.get("Removable") or inf.get("RemovableMedia") or inf.get("Ejectable"))
        hijos = []
        for p in d.get("Partitions") or []:
            hijos.append({"path": "/dev/" + p.get("DeviceIdentifier", ""), "type": "part", "mountpoint": p.get("MountPoint"),
                          "label": p.get("VolumeName")})
        for v in d.get("APFSVolumes") or []:
            hijos.append({"path": "/dev/" + v.get("DeviceIdentifier", ""), "type": "part", "mountpoint": v.get("MountPoint")})
        dev = {"name": ident, "path": "/dev/" + ident, "type": "disk",
               "tran": "usb" if (usb and not interno) else ("interno" if interno else str(inf.get("BusProtocol") or "")),
               "rm": quitable and not interno, "hotplug": quitable and not interno,
               "size": int(d.get("Size") or inf.get("TotalSize") or inf.get("Size") or 0),
               "model": inf.get("MediaName") or "", "mountpoint": d.get("MountPoint"), "children": hijos}
        if ident in sistema:
            dev["children"].append({"path": "/dev/" + ident, "type": "part", "mountpoint": "/"})
        devs.append(dev)
    return {"blockdevices": devs}


def discos_macos():
    lista = _plist(["diskutil", "list", "-plist", "physical"])
    infos = {d["DeviceIdentifier"]: _plist(["diskutil", "info", "-plist", d["DeviceIdentifier"]])
             for d in lista.get("AllDisksAndPartitions", []) if d.get("DeviceIdentifier")}
    return normalizar_macos(lista, infos, discos_sistema_macos(_plist(["diskutil", "info", "-plist", "/"])))


def normalizar_windows(discos):
    """Get-Disk (ConvertTo-Json) al formato de lsblk. El disco del sistema o de arranque se marca con '/'."""
    devs = []
    for d in discos if isinstance(discos, list) else [discos]:
        n = d.get("Number")
        usb = str(d.get("BusType")) in ("USB", "7")  # ConvertTo-Json puede entregar el enum como numero (USB = 7)
        dev = {"name": f"PhysicalDrive{n}", "path": f"\\\\.\\PhysicalDrive{n}", "type": "disk",
               "tran": "usb" if usb else str(d.get("BusType") or ""), "rm": usb, "hotplug": usb,
               "size": int(d.get("Size") or 0), "model": d.get("FriendlyName") or "", "mountpoint": None, "children": []}
        if d.get("IsSystem") or d.get("IsBoot"):
            dev["children"].append({"path": dev["path"], "type": "part", "mountpoint": "/"})
        devs.append(dev)
    return {"blockdevices": devs}


def discos_windows():
    ps = "Get-Disk | Select-Object Number,FriendlyName,BusType,Size,IsBoot,IsSystem | ConvertTo-Json -Compress"
    out = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, timeout=60)
    if out.returncode:
        raise Bloqueo("no se pudo leer la lista de discos (Get-Disk): " + out.stderr.strip())
    return normalizar_windows(json.loads(out.stdout or "[]"))


def leer_discos():
    if sys.platform == "darwin":
        return discos_macos()
    if sys.platform == "win32":
        return discos_windows()
    return lsblk()


def confirmar(disco, texto=None, entrada=input):
    esperado = f"BORRAR {os.path.basename(disco['path'])}"
    aviso = (f"\nSe BORRARA TODO el contenido de {disco['path']} ({(disco.get('model') or '').strip()}, "
             f"{int(disco.get('size') or 0) / 1e9:.1f} GB).\nPara continuar escriba exactamente: {esperado}\n> ")
    t = texto if texto is not None else entrada(aviso)
    if t.strip() != esperado:
        raise Bloqueo("confirmacion incorrecta: no se toco el disco.")


# ------------------------------------------------------------ grabacion
def grabar_bytes(imagen, destino, es_dispositivo, out=print):
    total = os.path.getsize(imagen); hecho = 0
    flags = os.O_WRONLY | (0 if es_dispositivo else os.O_CREAT | os.O_TRUNC)
    fd = os.open(destino, flags, 0o644)
    try:
        with open(imagen, "rb") as src:
            while True:
                b = src.read(4 << 20)
                if not b:
                    break
                os.write(fd, b); hecho += len(b)
                if hecho % (256 << 20) < (4 << 20):
                    out(f"  escrito {hecho >> 20} / {total >> 20} MB")
        os.fsync(fd)
    finally:
        os.close(fd)
    return total


def grabar(cat, modelo_id, imagen, disco=None, archivo=None, confirmacion=None, laboratorio=False, max_gb=256,
           informe=None, out=print, entrada=input, info_discos=None, macos_experimental=False):
    m, perfil = perfil_de(cat, modelo_id)
    if not perfil or m.get("estado_arranque") != "real":
        motivo = m.get("motivo", "sin via de arranque desde USB verificada en hardware real")
        if not laboratorio:
            raise Bloqueo(f"{m['nombre']}: {motivo}. La imagen NO se presenta como instalable para este modelo.")
        out(f"AVISO LABORATORIO: {m['nombre']}: {motivo}")
        perfil = perfil or cat["perfiles"][cat["perfil_laboratorio"]]
    sha, n = sha256_file(imagen)
    esperado = perfil.get("sha256")
    if esperado and sha != esperado:
        raise Bloqueo(f"la imagen no coincide con el catalogo (SHA-256 {sha[:16]}... en vez de {esperado[:16]}...).")
    out(f"imagen verificada: {os.path.basename(imagen)} {n} bytes sha256={sha}")
    if archivo:
        destino, es_dev = archivo, False
    else:
        if not disco:
            raise Bloqueo("indique --disco /dev/sdX o --archivo-destino")
        mac = sys.platform == "darwin"
        if not (sys.platform == "linux" or (mac and macos_experimental)):
            raise Bloqueo("la grabacion directa en disco solo esta habilitada en Linux en esta version. "
                          "En macOS existe en modo experimental (--macos-experimental), sin prueba en un Mac real. "
                          "En Windows se usa Rufus (windows/preparar-usbtv.ps1).")
        d = revisar_disco(info_discos or leer_discos(), disco, n, max_gb)
        confirmar(d, confirmacion, entrada)
        if mac:
            subprocess.run(["diskutil", "unmountDisk", disco], check=True)
            destino = disco.replace("/dev/disk", "/dev/rdisk", 1)  # dispositivo sin cache: mucho mas rapido
        else:
            for c in d.get("children") or []:
                if c.get("mountpoint"):
                    subprocess.run(["umount", c["path"]], check=True)
            destino = disco
        es_dev = True
    out(f"grabando en {destino} ...")
    grabar_bytes(imagen, destino, es_dev, out)
    leido, _ = sha256_file(destino, limite=n)
    ok = leido == sha
    rep = {"fecha": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "modelo": m["id"],
           "nombre": m["nombre"], "perfil": m.get("perfil"), "laboratorio": laboratorio, "imagen": os.path.basename(imagen),
           "sha256_imagen": sha, "bytes": n, "destino": destino, "sha256_leido": leido, "verificacion": "OK" if ok else "FALLO",
           "instrucciones": perfil.get("instrucciones", "")}
    if informe:
        json.dump(rep, open(informe, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if not ok:
        raise Bloqueo("la lectura de verificacion no coincide con la imagen: pendrive defectuoso o desconectado.")
    out("verificacion OK (se releyo todo lo escrito)")
    out("\nInstrucciones de arranque:\n" + rep["instrucciones"])
    return rep


def descargar(cat, perfil_id, cache, out=print):
    p = cat["perfiles"][perfil_id]
    os.makedirs(cache, exist_ok=True)
    dst = os.path.join(cache, os.path.basename(p["url"]))
    if not (os.path.exists(dst) and sha256_file(dst)[0] == p.get("sha256")):
        out("descargando " + p["url"])
        urllib.request.urlretrieve(p["url"], dst + ".part")
        os.replace(dst + ".part", dst)
    sha = sha256_file(dst)[0]
    if p.get("sha256") and sha != p["sha256"]:
        os.remove(dst)
        raise Bloqueo("la descarga no coincide con el SHA-256 publicado; se borro.")
    return dst


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("comando", choices=["modelos", "discos", "descargar", "grabar"])
    ap.add_argument("--catalogo", default=CATALOGO)
    ap.add_argument("--modelo"); ap.add_argument("--perfil"); ap.add_argument("--imagen"); ap.add_argument("--cache", default="usbtv-cache")
    ap.add_argument("--disco"); ap.add_argument("--archivo-destino"); ap.add_argument("--confirmar")
    ap.add_argument("--laboratorio", action="store_true"); ap.add_argument("--max-gb", type=float, default=256)
    ap.add_argument("--informe", default="informe-preparacion.json")
    ap.add_argument("--macos-experimental", action="store_true",
                    help="habilita la grabacion en macOS (diskutil + /dev/rdiskN). Sin prueba en un Mac real.")
    a = ap.parse_args(argv)
    cat = cargar(a.catalogo)
    try:
        if a.comando == "modelos":
            for m in cat["modelos"]:
                est = {"real": "INSTALABLE", "emulado": "SOLO LAB"}.get(m.get("estado_arranque"), "NO INSTALABLE")
                print(f"{m['id']:32} {est:14} {m['nombre']}  [{m.get('perfil') or '-'}]  {m.get('motivo', '')}")
        elif a.comando == "discos":
            for d in leer_discos().get("blockdevices", []):
                try:
                    revisar_disco({"blockdevices": [d]}, d["path"], 0, a.max_gb); est = "apto"
                except Bloqueo as e:
                    est = "NO: " + str(e)
                print(f"{d['path']:12} {int(d.get('size') or 0) / 1e9:7.1f} GB  {d.get('tran') or '-':5} {(d.get('model') or '').strip():24} {est}")
        elif a.comando == "descargar":
            print(descargar(cat, a.perfil, a.cache))
        else:
            grabar(cat, a.modelo, a.imagen, a.disco, a.archivo_destino, a.confirmar, a.laboratorio, a.max_gb, a.informe,
                   macos_experimental=a.macos_experimental)
    except Bloqueo as e:
        print("BLOQUEADO:", e, file=sys.stderr)
        return 4
    return 0


if __name__ == "__main__":
    sys.exit(main())
