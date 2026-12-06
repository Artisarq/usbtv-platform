"""Trazabilidad, validacion e informe de cada compilacion de USBTV Instalador (usado por instalador-app.yml).

Subcomandos:
  anotar   --archivo F clave valor [clave valor ...]   agrega datos a compilacion-<so>.json (clave con puntos: a.b)
  reunir   --art DIR --salida DIR --version V --tag T   junta instaladores + compilacion-*.json, exige que todas las
                                                        pruebas hayan pasado, escribe SHA256SUMS.txt, instalador.json
                                                        e informe-calidad.md. Sale con 1 si algo falta o fallo.
  verificar --pub DIR [--minisign-pub F]               comprueba SHA256SUMS.txt y, si hay .minisig, la firma minisign.

No declara firmas que no existen: cada compilacion dice que firma lleva ("ad hoc", "ninguna", "Authenticode ...").
Solo biblioteca estandar (corre en los runners sin instalar nada); la verificacion minisign usa el binario minisign.
"""
from __future__ import annotations

import argparse
import datetime
import glob
import hashlib
import json
import os
import shutil
import subprocess
import sys

EXT = (".dmg", ".exe")


def sha256(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def anotar(archivo, pares):
    datos = json.load(open(archivo, encoding="utf-8")) if os.path.exists(archivo) else {}
    for clave, valor in zip(pares[::2], pares[1::2]):
        nodo = datos
        *ruta, hoja = clave.split(".")
        for p in ruta:
            nodo = nodo.setdefault(p, {})
        nodo[hoja] = valor
    with open(archivo, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)


def es_ok(v):
    return isinstance(v, str) and (v == "ok" or v.startswith("ok ") or v.startswith("no aplica"))


def reunir(art, salida, version, tag, entorno=os.environ):
    os.makedirs(salida, exist_ok=True)
    compilaciones, errores, archivos = [], [], []
    for c in sorted(glob.glob(os.path.join(art, "**", "compilacion-*.json"), recursive=True)):
        d = json.load(open(c, encoding="utf-8"))
        carpeta = os.path.dirname(c)
        nombre = d.get("archivo", "")
        ruta = os.path.join(carpeta, nombre)
        if not nombre.endswith(EXT) or not os.path.exists(ruta):
            errores.append(f"{os.path.basename(c)}: falta el instalador {nombre!r}")
            continue
        if d.get("version") != version:
            errores.append(f"{nombre}: version {d.get('version')} distinta de {version}")
        for prueba, res in sorted(d.get("pruebas", {}).items()):
            if not es_ok(res):
                errores.append(f"{nombre}: prueba {prueba} = {res}")
        if not d.get("pruebas"):
            errores.append(f"{nombre}: sin pruebas registradas")
        shutil.copy2(ruta, os.path.join(salida, nombre))
        d["sha256"], d["bytes"] = sha256(ruta), os.path.getsize(ruta)
        compilaciones.append(d)
        archivos.append(nombre)
    sistemas = {d.get("so") for d in compilaciones}
    for so in ("macos", "windows"):
        if so not in sistemas:
            errores.append(f"falta la compilacion de {so}")
    if errores:
        print("NO SE PUBLICA:\n- " + "\n- ".join(errores), file=sys.stderr)
        return 1
    with open(os.path.join(salida, "SHA256SUMS.txt"), "w", newline="\n") as f:
        for d in compilaciones:
            f.write(f"{d['sha256']}  {d['archivo']}\n")
    servidor, repo, run = (entorno.get(k, "") for k in ("GITHUB_SERVER_URL", "GITHUB_REPOSITORY", "GITHUB_RUN_ID"))
    mac = next(d for d in compilaciones if d["so"] == "macos")
    meta = {
        "version": version, "tag": tag, "commit": entorno.get("GITHUB_SHA", ""),
        "corrida": f"{servidor}/{repo}/actions/runs/{run}" if run else "",
        "fecha": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "macos_arquitecturas": sorted(mac.get("arquitecturas", "").split()),
        "pruebas": "CI: autoprueba, ventana con discos simulados y grabacion en disco virtual (macOS RAM, Windows VHD). "
                   "Sin prueba con un pendrive fisico en esta compilacion.",
        "firma": {d["archivo"]: d.get("firma", "ninguna") for d in compilaciones},
        "compilaciones": compilaciones,
    }
    with open(os.path.join(salida, "instalador.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    with open(os.path.join(salida, "informe-calidad.md"), "w", encoding="utf-8") as f:
        f.write(informe(meta))
    print("\n".join(archivos))
    return 0


def informe(meta):
    l = [f"# Informe de calidad: USBTV Instalador {meta['version']}", "",
         f"- Commit: `{meta['commit']}`", f"- Corrida de GitHub Actions: {meta['corrida'] or '(local)'}",
         f"- Fecha (UTC): {meta['fecha']}", "",
         "Todas las pruebas de esta lista corren en máquinas de GitHub Actions. Ninguna usa un pendrive físico, "
         "un Mac o un PC de un usuario, ni un televisor.", ""]
    for d in meta["compilaciones"]:
        l += [f"## {d['archivo']}", "", f"- Sistema: {d['so']} ({d.get('arquitecturas', '')})",
              f"- SHA-256: `{d['sha256']}` ({d['bytes']} bytes)", f"- Firma de código: {d.get('firma', 'ninguna')}",
              f"- Sistema mínimo: {d.get('minimo', 'sin dato')}", f"- Máquina de compilación: {d.get('runner', 'sin dato')}"]
        for k, v in sorted(d.get("herramientas", {}).items()):
            l.append(f"- Herramienta {k}: {v}")
        l += ["", "| Prueba | Resultado |", "|---|---|"]
        for k, v in sorted(d.get("pruebas", {}).items()):
            l.append(f"| {k} | {v} |")
        for k, v in sorted(d.get("observaciones", {}).items()):
            l.append(f"\n- Observación ({k}): {v}")
        l.append("")
    return "\n".join(l) + "\n"


def verificar(pub, clave_pub=None):
    errores = 0
    for linea in open(os.path.join(pub, "SHA256SUMS.txt"), encoding="utf-8"):
        sha, nombre = linea.split()
        ruta = os.path.join(pub, nombre.lstrip("*"))
        ok = sha256(ruta) == sha
        errores += not ok
        print(f"{'OK ' if ok else 'MAL'} sha256 {nombre}")
        firma = ruta + ".minisig"
        if clave_pub and os.path.exists(firma):
            r = subprocess.run(["minisign", "-V", "-p", clave_pub, "-m", ruta], capture_output=True, text=True)
            errores += r.returncode != 0
            print(f"{'OK ' if r.returncode == 0 else 'MAL'} minisign {nombre}")
    return 1 if errores else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("anotar"); a.add_argument("--archivo", required=True); a.add_argument("pares", nargs="+")
    r = sub.add_parser("reunir")
    for opt in ("--art", "--salida", "--version", "--tag"):
        r.add_argument(opt, required=True)
    v = sub.add_parser("verificar"); v.add_argument("--pub", required=True); v.add_argument("--minisign-pub")
    a = ap.parse_args(argv)
    if a.cmd == "anotar":
        if len(a.pares) % 2:
            ap.error("anotar necesita pares clave valor")
        anotar(a.archivo, a.pares)
        return 0
    if a.cmd == "reunir":
        return reunir(a.art, a.salida, a.version, a.tag)
    return verificar(a.pub, a.minisign_pub)


if __name__ == "__main__":
    sys.exit(main())
