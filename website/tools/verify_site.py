#!/usr/bin/env python3
"""Verificacion de integridad del sitio construido (antes de cada despliegue).

  python3 tools/verify_site.py usbtv

Comprueba:
  - que todos los .json del sitio son JSON valido y que los principales tienen los campos esperados;
  - que cada archivo de updates.json existe en downloads/, con el tamano y SHA-256 declarados;
  - que cada .sha256 de downloads/ coincide con su archivo;
  - que las listas .m3u empiezan con #EXTM3U y solo contienen URL https;
  - que no hay archivos que parezcan secretos (claves privadas, .env, tokens).
Sale con codigo 1 si encuentra cualquier problema.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys

SECRETOS_NOMBRE = re.compile(r"(\.key$|\.pem$|^\.env|id_rsa|id_ed25519|\.p12$|\.pfx$|secret|credential)", re.I)
SECRETOS_TEXTO = re.compile(rb"(-----BEGIN [A-Z ]*PRIVATE KEY-----|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}|xox[baprs]-[A-Za-z0-9-]{10,})")
TEXTO_EXT = {".html", ".css", ".js", ".json", ".txt", ".md", ".xml", ".m3u", ".svg", ""}


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def requiere(obj: dict, campos: list[str], donde: str, errores: list[str]):
    for c in campos:
        if c not in obj:
            errores.append(f"{donde}: falta el campo '{c}'")


def verificar(site: str) -> list[str]:
    errores: list[str] = []
    jsons = {}
    for raiz, _, archivos in os.walk(site):
        for n in archivos:
            p = os.path.join(raiz, n)
            rel = os.path.relpath(p, site)
            if SECRETOS_NOMBRE.search(n) and not rel.startswith("keys/") :
                errores.append(f"{rel}: nombre de archivo sospechoso de contener un secreto")
            ext = os.path.splitext(n)[1].lower()
            if ext in TEXTO_EXT or n in ("_headers", "_redirects"):
                with open(p, "rb") as f:
                    if SECRETOS_TEXTO.search(f.read()):
                        errores.append(f"{rel}: contiene algo con forma de clave privada o token")
            if ext in (".json", ".webmanifest"):
                try:
                    with open(p, encoding="utf-8") as f:
                        jsons[rel] = json.load(f)
                except (ValueError, UnicodeDecodeError) as e:
                    errores.append(f"{rel}: JSON invalido ({e})")

    up = jsons.get("updates.json")
    if up is None:
        errores.append("updates.json: no existe o es invalido")
    else:
        requiere(up, ["schema_version", "product", "status", "releases", "integrity"], "updates.json", errores)
        for i, r in enumerate(up.get("releases", [])):
            d = f"updates.json releases[{i}]"
            requiere(r, ["version", "release_date", "url", "path", "sha256", "size_bytes", "architectures",
                         "min_compatible_version", "changelog", "publication_status"], d, errores)
            if not re.fullmatch(r"[0-9a-f]{64}", str(r.get("sha256", ""))):
                errores.append(f"{d}: sha256 con formato invalido")
            path = os.path.join(site, str(r.get("path", "")).lstrip("/"))
            if not os.path.isfile(path):
                errores.append(f"{d}: no existe {r.get('path')}")
                continue
            if os.path.getsize(path) != r.get("size_bytes"):
                errores.append(f"{d}: tamano distinto ({os.path.getsize(path)} != {r.get('size_bytes')})")
            if sha256(path) != r.get("sha256"):
                errores.append(f"{d}: SHA-256 NO coincide con el archivo")

    dl = os.path.join(site, "downloads")
    if os.path.isdir(dl):
        for n in os.listdir(dl):
            if n.endswith(".sha256"):
                with open(os.path.join(dl, n)) as f:
                    partes = f.read().split()
                objetivo = os.path.join(dl, partes[1] if len(partes) > 1 else n[:-7])
                if not os.path.isfile(objetivo):
                    errores.append(f"downloads/{n}: el archivo que describe no existe")
                elif sha256(objetivo) != partes[0]:
                    errores.append(f"downloads/{n}: SHA-256 NO coincide")

    comp = jsons.get(os.path.join("data", "compatibility.json"))
    if comp is None:
        errores.append("data/compatibility.json: no existe o es invalido")
    else:
        requiere(comp, ["categorias", "modelos", "resumen"], "data/compatibility.json", errores)
        cats = {c["id"] for c in comp.get("categorias", [])}
        for m in comp.get("modelos", []):
            if m.get("categoria") not in cats:
                errores.append(f"compatibility.json {m.get('id')}: categoria desconocida")
            if m.get("categoria") == "compatible_verificado" and not m.get("pruebas_tv_real", {}).get("exito"):
                errores.append(f"compatibility.json {m.get('id')}: verificado sin prueba exitosa en TV real")

    ldir = os.path.join(site, "listas")
    if os.path.isdir(ldir):
        for n in os.listdir(ldir):
            if not n.endswith(".m3u"):
                continue
            with open(os.path.join(ldir, n), encoding="utf-8") as f:
                lineas = [l.rstrip("\n") for l in f]
            if not lineas or lineas[0] != "#EXTM3U":
                errores.append(f"listas/{n}: no empieza con #EXTM3U")
            for l in lineas[1:]:
                if l and not l.startswith("#") and not l.startswith("https://"):
                    errores.append(f"listas/{n}: URL no https: {l[:60]}")
    return errores


def main(argv=None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    site = argv[0] if argv else "usbtv"
    errores = verificar(site)
    if errores:
        print("PROBLEMAS ENCONTRADOS:")
        for e in errores:
            print(" -", e)
        return 1
    print("OK: integridad del sitio verificada")
    return 0


if __name__ == "__main__":
    sys.exit(main())
