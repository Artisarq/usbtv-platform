#!/usr/bin/env python3
"""Asistente "Preparar USB" de USBTV para macOS y Linux.

Hace todo en orden y se detiene ante cualquier duda:
  1. Descarga la imagen de USBTV OS indicada en preparar.json (o usa --imagen si ya la tiene) y verifica su SHA-256.
  2. La descomprime (.zst con el programa zstd o el modulo zstandard; .xz con la biblioteca estandar) y verifica el
     SHA-256 de la imagen descomprimida.
  3. Muestra SOLO los pendrives aptos: discos USB extraibles, sin particiones del sistema y de hasta --max-gb.
     Los discos internos y los del sistema ni siquiera aparecen como opcion.
  4. Pide elegir uno por numero y escribir "BORRAR <disco>". Sin eso no toca nada.
  5. Graba con usbtv_installer.grabar (relee todo y compara el SHA-256) y deja un informe JSON.

La imagen 0.4.0 solo arranco en emulacion (QEMU). Por eso el asistente la graba en modo laboratorio y lo dice.

Uso:
  sudo python3 preparar_usb.py                       # descarga, elige pendrive y graba
  sudo python3 preparar_usb.py --imagen usbtv.img.zst
  python3 preparar_usb.py --listar                   # solo muestra los discos y por que se aceptan o rechazan
"""
from __future__ import annotations

import argparse
import json
import lzma
import os
import shutil
import subprocess
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import usbtv_installer as I  # noqa: E402

MANIFIESTO = os.path.join(HERE, "preparar.json")


def cargar_manifiesto(path=MANIFIESTO):
    return json.load(open(path, encoding="utf-8"))


def clasificar(info, tam, max_gb):
    """Separa discos aptos y rechazados (con motivo). Nunca lanza: el motivo queda escrito."""
    aptos, rechazados = [], []
    for d in info.get("blockdevices", []):
        try:
            I.revisar_disco({"blockdevices": [d]}, d["path"], tam, max_gb)
            aptos.append(d)
        except I.Bloqueo as e:
            rechazados.append((d, str(e)))
    return aptos, rechazados


def descargar(url, destino, sha, out=print):
    if os.path.exists(destino) and I.sha256_file(destino)[0] == sha:
        out("ya descargada y verificada: " + destino)
        return destino
    out("descargando " + url)
    try:
        urllib.request.urlretrieve(url, destino + ".part")
    except Exception as e:  # red caida, 404 (la URL aun no esta publicada), etc.
        raise I.Bloqueo(f"no se pudo descargar la imagen ({e}). Si ya la tiene, use --imagen RUTA.")
    os.replace(destino + ".part", destino)
    real = I.sha256_file(destino)[0]
    if real != sha:
        os.remove(destino)
        raise I.Bloqueo("la descarga no coincide con el SHA-256 publicado; se borro.")
    return destino


def descomprimir(comp, destino, out=print):
    if comp.endswith(".xz"):
        with lzma.open(comp, "rb") as src, open(destino + ".part", "wb") as dst:
            shutil.copyfileobj(src, dst, 4 << 20)
    elif comp.endswith(".zst"):
        if shutil.which("zstd"):
            subprocess.run(["zstd", "-d", "-q", "-f", comp, "-o", destino + ".part"], check=True)
        else:
            try:
                import zstandard
            except ImportError:
                raise I.Bloqueo("para abrir .zst hace falta el programa zstd (macOS: 'brew install zstd'; "
                                "Debian/Ubuntu: 'sudo apt install zstd') o el modulo Python 'zstandard'.")
            with open(comp, "rb") as src, open(destino + ".part", "wb") as dst:
                zstandard.ZstdDecompressor().copy_stream(src, dst)
    else:
        return comp
    os.replace(destino + ".part", destino)
    out("descomprimida: " + destino)
    return destino


def preparar_imagen(man, imagen=None, cache="usbtv-cache", out=print):
    im = man["imagen"]
    os.makedirs(cache, exist_ok=True)
    if imagen is None:
        imagen = descargar(im["url"], os.path.join(cache, im["archivo"]), im["sha256_comprimida"], out)
    elif imagen.endswith((".zst", ".xz")) and I.sha256_file(imagen)[0] != im["sha256_comprimida"]:
        raise I.Bloqueo("el archivo indicado no coincide con el SHA-256 publicado de la imagen comprimida.")
    if imagen.endswith((".zst", ".xz")):
        img = os.path.join(cache, os.path.basename(imagen).rsplit(".", 1)[0])
        if not (os.path.exists(img) and I.sha256_file(img)[0] == im["sha256_img"]):
            img = descomprimir(imagen, img, out)
    else:
        img = imagen
    if I.sha256_file(img)[0] != im["sha256_img"]:
        raise I.Bloqueo("la imagen descomprimida no coincide con el SHA-256 publicado.")
    out("imagen lista y verificada: " + img)
    return img


def elegir(aptos, entrada=input, out=print):
    if not aptos:
        raise I.Bloqueo("no hay ningun pendrive apto conectado. Conecte uno USB de al menos 4 GB (y de no mas de 256 GB) y vuelva a abrir el asistente.")
    out("\nPendrives aptos:")
    for i, d in enumerate(aptos, 1):
        out(f"  {i}. {d['path']}  {int(d.get('size') or 0) / 1e9:.1f} GB  {(d.get('model') or '').strip()}")
    t = entrada("\nEscriba el numero del pendrive que quiere BORRAR y preparar (o Enter para salir): ").strip()
    if not t:
        raise I.Bloqueo("cancelado: no se toco ningun disco.")
    if not t.isdigit() or not 1 <= int(t) <= len(aptos):
        raise I.Bloqueo("opcion no valida: no se toco ningun disco.")
    return aptos[int(t) - 1]


def main(argv=None, entrada=input, out=print, info_discos=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--imagen", help="imagen ya descargada (.img, .img.zst o .img.xz)")
    ap.add_argument("--manifiesto", default=MANIFIESTO)
    ap.add_argument("--catalogo", default=I.CATALOGO)
    ap.add_argument("--cache", default=os.path.join(os.path.expanduser("~"), "USBTV-descargas"))
    ap.add_argument("--max-gb", type=float, default=256)
    ap.add_argument("--listar", action="store_true", help="solo lista los discos y por que se aceptan o rechazan")
    ap.add_argument("--informe", default="informe-preparacion.json")
    a = ap.parse_args(argv)
    man = cargar_manifiesto(a.manifiesto)
    try:
        if sys.platform not in ("linux", "darwin") and info_discos is None:
            raise I.Bloqueo("este asistente es para macOS y Linux. En Windows use Preparar-USBTV.cmd.")
        info = info_discos or I.leer_discos()
        tam = man["imagen"]["bytes_img"]
        aptos, rechazados = clasificar(info, tam, a.max_gb)
        if a.listar:
            for d in aptos:
                out(f"APTO       {d['path']:14} {int(d.get('size') or 0) / 1e9:7.1f} GB  {(d.get('model') or '').strip()}")
            for d, m in rechazados:
                out(f"EXCLUIDO   {d['path']:14} {m}")
            return 0
        out("AVISO: USBTV OS " + man["version"] + " solo se probo en emulacion (QEMU). Se graba en modo laboratorio.")
        img = preparar_imagen(man, a.imagen, a.cache, out)
        d = elegir(aptos, entrada, out)
        I.grabar(I.cargar(a.catalogo), man["modelo"], img, disco=d["path"], laboratorio=True, max_gb=a.max_gb,
                 informe=a.informe, out=out, entrada=entrada, info_discos=info,
                 macos_experimental=sys.platform == "darwin")
    except I.Bloqueo as e:
        out("BLOQUEADO: " + str(e))
        return 4
    except KeyboardInterrupt:
        out("\ncancelado.")
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
