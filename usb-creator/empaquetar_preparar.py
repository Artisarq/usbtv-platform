#!/usr/bin/env python3
"""Arma los ZIP del asistente "Preparar USB" (uno por sistema) y el archivo de variables para el portal.

Los ZIP son reproducibles: fecha fija, orden fijo y permisos fijos, asi el SHA-256 solo cambia si cambia el contenido.

Uso: python3 empaquetar_preparar.py --salida ../releases/preparar-usb [--licencia ../LICENSE]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
FECHA = (2026, 11, 28, 0, 0, 0)
COMUNES = ["preparar.json", "preparar.json.sig", "LEEME-PREPARAR.txt", "imagenes.json", "payloads.json", "usbtv_installer.py",
           "preparar_usb.py", "resmart_creator.py", "ed25519_puro.py", "aviso_uso.py",
           "installer_gui/motor.py", "installer_gui/servidor.py", "installer_gui/claves-publicas.json",
           "installer_gui/web/index.html", "installer_gui/web/app.css", "installer_gui/web/app.js"]
PAQUETES = {
    "windows": COMUNES + ["AVISO-RUFUS.txt", "USBTV-Installer.cmd", "windows/Preparar-USBTV.cmd", "windows/preparar-usbtv.ps1"],
    "macos": COMUNES + ["USBTV-Installer.command", "preparar-usbtv.command"],
    "linux": COMUNES + ["usbtv-installer.sh", "preparar-usbtv.sh"],
}
EJECUTABLES = {"preparar-usbtv.command", "preparar-usbtv.sh", "preparar_usb.py", "usbtv_installer.py",
               "USBTV-Installer.command", "usbtv-installer.sh", "servidor.py"}


def tam_legible(n):
    return f"{n / 1024:.0f} KB" if n < 1024 * 1024 else f"{n / 1024 / 1024:.1f} MB"


def empaquetar(salida, licencia=None, compat=None):
    man = json.load(open(os.path.join(HERE, "preparar.json"), encoding="utf-8"))
    os.makedirs(salida, exist_ok=True)
    vars_sitio = {"preparar_version": man["version"], "rufus_version": man["rufus"]["version"]}
    sumas = []
    for so, archivos in PAQUETES.items():
        nombre = f"usbtv-preparar-{so}-{man['version']}.zip"
        ruta = os.path.join(salida, nombre)
        carpeta = f"usbtv-preparar-{so}"
        with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
            extra = [("LICENSE", licencia)] if licencia else []
            if compat:  # copia de USBTV Core para que la interfaz funcione sin el resto del proyecto
                extra.append(("installer_gui/compat.json", compat))
            for rel, src in sorted([(a, os.path.join(HERE, a)) for a in archivos] + extra):
                info = zipfile.ZipInfo(f"{carpeta}/{rel}", FECHA)
                info.compress_type = zipfile.ZIP_DEFLATED
                modo = 0o755 if os.path.basename(rel) in EJECUTABLES else 0o644
                info.external_attr = (0o100000 | modo) << 16
                z.writestr(info, open(src, "rb").read())
        sha = hashlib.sha256(open(ruta, "rb").read()).hexdigest()
        n = os.path.getsize(ruta)
        sumas.append(f"{sha}  {nombre}")
        vars_sitio.update({f"preparar_zip_{so}": nombre, f"preparar_tam_{so}": tam_legible(n),
                           f"preparar_sha256_{so}": sha, f"preparar_bytes_{so}": n})
    open(os.path.join(salida, f"usbtv-preparar-{man['version']}-SHA256SUMS.txt"), "w").write("\n".join(sumas) + "\n")
    json.dump(vars_sitio, open(os.path.join(salida, "preparar-usb.vars.json"), "w", encoding="utf-8"), indent=1)
    return vars_sitio


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--salida", required=True)
    ap.add_argument("--licencia")
    ap.add_argument("--compat", help="compatibility/compat.json de USBTV Core")
    a = ap.parse_args()
    for k, v in empaquetar(a.salida, a.licencia, a.compat).items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()
