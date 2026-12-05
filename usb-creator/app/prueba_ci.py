#!/usr/bin/env python3
"""Ayuda para las pruebas de CI de USBTV Instalador (no se incluye en la app).

  imagen --salida DIR      crea una imagen de prueba de 16 MiB (con firma MBR), su .zst y un preparar-prueba.json
  comprobar --disco RUTA --manifiesto JSON
                           relee el disco (virtual) y compara con el SHA-256 de la imagen de prueba
"""
import argparse, hashlib, json, os, sys


def imagen(salida):
    from compression import zstd  # Python 3.14
    os.makedirs(salida, exist_ok=True)
    datos = bytearray(os.urandom(16 << 20))
    datos[510:512] = b"\x55\xaa"
    datos = bytes(datos)
    comp = zstd.compress(datos)
    p = os.path.join(salida, "prueba.img.zst")
    open(p, "wb").write(comp)
    man = {"version": "prueba", "release": "prueba-ci", "nombre_publico": "Imagen de prueba de CI",
           "imagen": {"url": "file://" + p, "archivo": "prueba.img.zst", "sha256_comprimida": hashlib.sha256(comp).hexdigest(),
                      "bytes_comprimida": len(comp), "sha256_img": hashlib.sha256(datos).hexdigest(), "bytes_img": len(datos)}}
    json.dump(man, open(os.path.join(salida, "preparar-prueba.json"), "w"), indent=1)
    print(json.dumps(man["imagen"]))


def comprobar(disco, manifiesto):
    im = json.load(open(manifiesto))["imagen"]
    h = hashlib.sha256(); n = 0
    fd = os.open(disco, os.O_RDONLY | getattr(os, "O_BINARY", 0))
    try:
        while n < im["bytes_img"]:
            b = os.read(fd, 1 << 20)
            if not b:
                break
            b = b[:im["bytes_img"] - n]
            h.update(b); n += len(b)
    finally:
        os.close(fd)
    ok = n == im["bytes_img"] and h.hexdigest() == im["sha256_img"]
    print(f"relectura independiente de {disco}: {n} bytes sha256={h.hexdigest()} -> {'OK' if ok else 'FALLO'}")
    return 0 if ok else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("accion", choices=["imagen", "comprobar"])
    ap.add_argument("--salida"); ap.add_argument("--disco"); ap.add_argument("--manifiesto")
    a = ap.parse_args()
    sys.exit(imagen(a.salida) if a.accion == "imagen" else comprobar(a.disco, a.manifiesto))
