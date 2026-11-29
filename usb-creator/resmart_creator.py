#!/usr/bin/env python3
"""ReSmart USB Creator (CLI, Windows / macOS / Linux, solo biblioteca estandar de Python 3.8+).

Flujo:
  1. 'dispositivos'  lista SOLO unidades USB extraibles montadas (nunca discos internos).
  2. 'modelos'       consulta la base de compatibilidad exportada (compat.json).
  3. 'preparar'      copia los archivos de la plataforma del modelo elegido a la unidad,
                     incorpora listas M3U y configuracion, escribe SHA256SUMS y verifica.
  4. 'verificar'     vuelve a calcular los SHA-256 de una unidad ya preparada.

Este programa NO formatea. Ningun mecanismo soportado en el ciclo 1 lo necesita (solo copiar archivos).
Si la unidad no tiene un sistema de archivos FAT32/exFAT, se avisa y se detiene.

Ejemplos:
  python3 resmart_creator.py dispositivos
  python3 resmart_creator.py modelos --fabricante Samsung
  python3 resmart_creator.py preparar --modelo-id samsung-tizen-j-to-t --destino /media/usuario/PENDRIVE
  python3 resmart_creator.py preparar --modelo-id lab-linux-fb --destino ./usb-de-prueba --directorio-de-prueba
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import platform
import plistlib
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
VERSION_FILE = os.path.join(ROOT, "VERSION")
DEFAULT_COMPAT = os.path.join(ROOT, "compatibility", "compat.json")
PAYLOADS = os.path.join(HERE, "payloads.json")
OK_FS = {"vfat", "fat32", "msdos", "exfat", "fat", "ms-dos fat32", "ms-dos (fat32)", "ms-dos"}


class CreatorError(Exception):
    pass


# ---------------------------------------------------------------- deteccion de unidades
def _run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=30)


def _root_disk_linux():
    try:
        src = _run(["findmnt", "-n", "-o", "SOURCE", "/"]).stdout.strip()
        pk = _run(["lsblk", "-n", "-o", "PKNAME", src]).stdout.strip()
        return pk or os.path.basename(src)
    except Exception:
        return ""


def list_devices_linux():
    p = _run(["lsblk", "-J", "-b", "-o", "NAME,PATH,TYPE,RM,HOTPLUG,TRAN,SIZE,MODEL,FSTYPE,MOUNTPOINT,LABEL"])
    if p.returncode:
        raise CreatorError("lsblk fallo: " + p.stderr.strip())
    data = json.loads(p.stdout)
    rootdisk = _root_disk_linux()
    out = []
    for disk in data.get("blockdevices", []):
        if disk.get("type") != "disk":
            continue
        usb = disk.get("tran") == "usb"
        removable = str(disk.get("rm")) in ("1", "True", "true") or str(disk.get("hotplug")) in ("1", "True", "true")
        if not (usb and removable) or disk.get("name") == rootdisk:
            continue
        for part in disk.get("children") or [disk]:
            mp = part.get("mountpoint")
            if not mp or mp in ("/", "/boot", "/home") or mp.startswith("/boot"):
                continue
            out.append({"device": part.get("path"), "disk": disk.get("path"), "model": (disk.get("model") or "").strip(),
                        "size": int(disk.get("size") or 0), "fstype": (part.get("fstype") or "").lower(),
                        "mountpoint": mp, "label": part.get("label") or ""})
    return out


def list_devices_macos():
    p = _run(["diskutil", "list", "-plist", "external", "physical"])
    if p.returncode:
        raise CreatorError("diskutil fallo: " + p.stderr.strip())
    pl = plistlib.loads(p.stdout.encode())
    out = []
    for d in pl.get("AllDisksAndPartitions", []):
        for part in d.get("Partitions", []) or [d]:
            ident = part.get("DeviceIdentifier")
            info = plistlib.loads(_run(["diskutil", "info", "-plist", ident]).stdout.encode())
            if info.get("Internal", True) or info.get("BusProtocol") != "USB":
                continue
            mp = info.get("MountPoint")
            if not mp:
                continue
            out.append({"device": "/dev/" + ident, "disk": "/dev/" + d.get("DeviceIdentifier", ""),
                        "model": info.get("MediaName", ""), "size": int(info.get("TotalSize", 0)),
                        "fstype": (info.get("FilesystemName") or info.get("FilesystemType") or "").lower(),
                        "mountpoint": mp, "label": info.get("VolumeName", "")})
    return out


def list_devices_windows():
    ps = ("Get-Disk | Where-Object { $_.BusType -eq 'USB' -and -not $_.IsBoot -and -not $_.IsSystem } | ForEach-Object { "
          "$d=$_; Get-Partition -DiskNumber $d.Number | Where-Object DriveLetter | ForEach-Object { "
          "$v = Get-Volume -DriveLetter $_.DriveLetter; [pscustomobject]@{device=\"$($_.DriveLetter):\"; disk=$d.Number; "
          "model=$d.FriendlyName; size=$d.Size; fstype=$v.FileSystem; mountpoint=\"$($_.DriveLetter):\\\"; label=$v.FileSystemLabel} } } "
          "| ConvertTo-Json -Compress")
    p = _run(["powershell", "-NoProfile", "-Command", ps])
    if p.returncode:
        raise CreatorError("PowerShell fallo: " + p.stderr.strip())
    txt = p.stdout.strip()
    if not txt:
        return []
    v = json.loads(txt)
    v = v if isinstance(v, list) else [v]
    for x in v:
        x["fstype"] = (x.get("fstype") or "").lower()
        x["size"] = int(x.get("size") or 0)
    return v


def list_devices():
    s = platform.system()
    if s == "Linux":
        return list_devices_linux()
    if s == "Darwin":
        return list_devices_macos()
    if s == "Windows":
        return list_devices_windows()
    raise CreatorError(f"sistema no soportado: {s}")


# ---------------------------------------------------------------- compatibilidad y payloads
def load_compat(path):
    if not os.path.exists(path):
        raise CreatorError(f"no existe {path}; genere con: python3 compatibility/engine.py init && "
                           f"python3 compatibility/engine.py export {path}")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_payloads():
    with open(PAYLOADS, encoding="utf-8") as f:
        return json.load(f)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def plan_for(model: dict, payloads: dict):
    key = model.get("id")
    p = payloads["por_modelo"].get(key)
    if not p:
        raise CreatorError(f"no hay paquete para '{key}' (estado: {model.get('state')}). "
                           "Este modelo no se puede preparar en esta version.")
    if p.get("bloqueado"):
        raise CreatorError(f"paquete bloqueado para '{key}': {p['bloqueado']}")
    files = []
    for item in p["archivos"]:
        if "origen_dir" in item:  # copia un arbol completo (p.ej. paquete lgapps generado por LG)
            srcdir = os.path.join(ROOT, item["origen_dir"])
            if not os.path.isdir(srcdir) or not any(os.scandir(srcdir)):
                raise CreatorError(f"falta el directorio {item['origen_dir']}: {item.get('si_falta', '')}")
            for d, _, names in os.walk(srcdir):
                for n in names:
                    full = os.path.join(d, n)
                    files.append((full, os.path.join(item["destino"], os.path.relpath(full, srcdir))))
            continue
        src = os.path.join(ROOT, item["origen"])
        if not os.path.exists(src):
            raise CreatorError(f"falta el archivo {item['origen']}: {item.get('si_falta', 'compile primero')}")
        files.append((src, item["destino"]))
    return p, files


def free_bytes(path):
    return shutil.disk_usage(path).free


def prepare(model: dict, dest: str, m3u_files: list, fs_type: str | None, test_dir: bool, assume_yes: bool, out=print):
    payloads = load_payloads()
    p, files = plan_for(model, payloads)
    if not test_dir:
        if not fs_type:
            raise CreatorError("no se pudo determinar el sistema de archivos de la unidad")
        if fs_type.lower() not in OK_FS:
            raise CreatorError(f"sistema de archivos '{fs_type}' no recomendado; se requiere FAT32 o exFAT. "
                               "Este programa no formatea: formatee la unidad con la herramienta de su sistema.")
    for f in m3u_files:
        if not os.path.isfile(f):
            raise CreatorError(f"no existe la lista M3U {f}")
        sys.path.insert(0, os.path.join(ROOT, "iptv-engine"))
        from resmart_iptv.m3u import parse_m3u
        with open(f, "rb") as fh:
            pr = parse_m3u(fh.read())
        if not pr.channels:
            raise CreatorError(f"la lista {f} no contiene canales validos (rechazados: {len(pr.rejected)})")
        out(f"lista {os.path.basename(f)}: {len(pr.channels)} canales validos, {len(pr.rejected)} lineas rechazadas")
    os.makedirs(dest, exist_ok=True)
    extra = [(f, os.path.join("resmart", "listas", os.path.basename(f))) for f in m3u_files]
    allf = files + extra
    need = sum(os.path.getsize(s) for s, _ in allf) + 1024 * 1024
    if free_bytes(dest) < need:
        raise CreatorError(f"espacio insuficiente: se necesitan {need} bytes")
    existing = [d for _, d in allf if os.path.exists(os.path.join(dest, d))]
    if existing and not assume_yes:
        ans = input(f"Se sobrescribiran {len(existing)} archivo(s) en {dest}. Escriba SI para continuar: ")
        if ans.strip().upper() != "SI":
            raise CreatorError("cancelado por el usuario")
    manifest = []
    for src, rel in allf:
        dst = os.path.join(dest, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(src, dst)
        manifest.append((sha256_file(dst), rel.replace(os.sep, "/")))
    with open(VERSION_FILE, encoding="utf-8") as f:
        version = f.read().strip()
    cfg = {"version": version, "modelo_id": model["id"], "fabricante": model["manufacturer"],
           "modelo": model["model"], "estado_compatibilidad": model["state"],
           "motivo_estado": model["state_reason"], "mecanismo": model.get("exec_mechanism"),
           "preparado": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
           "listas": [r for _, r in extra]}
    os.makedirs(os.path.join(dest, "resmart"), exist_ok=True)
    cfg_rel = os.path.join("resmart", "config.json")
    with open(os.path.join(dest, cfg_rel), "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=1)
    manifest.append((sha256_file(os.path.join(dest, cfg_rel)), cfg_rel.replace(os.sep, "/")))
    instr = os.path.join("resmart", "INSTRUCCIONES.txt")
    with open(os.path.join(dest, instr), "w", encoding="utf-8") as f:
        f.write(p["instrucciones"].strip() + "\n\nEstado de compatibilidad: " + model["state"] + "\n" + model["state_reason"] + "\n")
    manifest.append((sha256_file(os.path.join(dest, instr)), instr.replace(os.sep, "/")))
    with open(os.path.join(dest, "resmart", "SHA256SUMS"), "w", encoding="utf-8") as f:
        for h, r in manifest:
            f.write(f"{h}  {r}\n")
    bad = verify(dest)
    if bad:
        raise CreatorError(f"verificacion fallida: {bad}")
    if model["state"] != "compatible_verificado":
        out(f"AVISO: '{model['id']}' NO esta verificado en un TV real ({model['state']}). Es una prueba experimental.")
    out(f"Preparado y verificado: {len(manifest)} archivos en {dest}")
    out(p["instrucciones"].strip())
    return manifest


def verify(dest):
    path = os.path.join(dest, "resmart", "SHA256SUMS")
    bad = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            h, rel = line.rstrip("\n").split("  ", 1)
            fp = os.path.join(dest, *rel.split("/"))
            if not os.path.exists(fp):
                bad.append(f"falta {rel}")
            elif sha256_file(fp) != h:
                bad.append(f"hash distinto {rel}")
    return bad


def main(argv=None):
    ap = argparse.ArgumentParser(description="ReSmart USB Creator")
    ap.add_argument("--compat", default=DEFAULT_COMPAT)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("dispositivos")
    m = sub.add_parser("modelos"); m.add_argument("--fabricante")
    pr = sub.add_parser("preparar")
    pr.add_argument("--modelo-id", required=True)
    pr.add_argument("--destino", required=True, help="punto de montaje de la unidad USB (o directorio con --directorio-de-prueba)")
    pr.add_argument("--m3u", action="append", default=[])
    pr.add_argument("--directorio-de-prueba", action="store_true", help="preparar en un directorio cualquiera (laboratorio)")
    pr.add_argument("--si", action="store_true", help="no preguntar antes de sobrescribir")
    v = sub.add_parser("verificar"); v.add_argument("--destino", required=True)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "dispositivos":
            devs = list_devices()
            if not devs:
                print("No se encontraron unidades USB extraibles montadas.")
            for d in devs:
                print(f"{d['mountpoint']:<30} {d['device']:<14} {d['fstype']:<8} {d['size']/1e9:6.1f} GB  {d['model']} {d['label']}")
        elif a.cmd == "modelos":
            c = load_compat(a.compat)
            for x in c["models"]:
                if a.fabricante and x["manufacturer"].lower() != a.fabricante.lower():
                    continue
                print(f"{x['id']:<26} {x['state']:<28} {x['manufacturer']} {x['model']}")
        elif a.cmd == "preparar":
            c = load_compat(a.compat)
            model = next((x for x in c["models"] if x["id"] == a.modelo_id), None)
            if not model:
                raise CreatorError(f"modelo desconocido: {a.modelo_id}")
            fs = None
            if not a.directorio_de_prueba:
                devs = {os.path.realpath(d["mountpoint"]): d for d in list_devices()}
                dev = devs.get(os.path.realpath(a.destino))
                if not dev:
                    raise CreatorError("el destino no es el punto de montaje de una unidad USB extraible detectada. "
                                       "Por seguridad no se escribe en discos internos. Use 'dispositivos' para ver las unidades.")
                fs = dev["fstype"]
            prepare(model, a.destino, a.m3u, fs, a.directorio_de_prueba, a.si)
        elif a.cmd == "verificar":
            bad = verify(a.destino)
            print("OK: todos los archivos coinciden con SHA256SUMS" if not bad else "FALLO:\n" + "\n".join(bad))
            return 0 if not bad else 2
    except CreatorError as e:
        print("ERROR: " + str(e), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
