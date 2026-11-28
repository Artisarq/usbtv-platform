#!/usr/bin/env python3
"""Firma Ed25519 de updates.json (soporte preparado; el sitio se entrega SIN firma).

El SHA-256 de updates.json protege cada archivo descargable, pero no protege el propio
updates.json si alguien logra modificar el sitio. La firma cubre ese caso: USBTV OS llevara
la clave publica incorporada y rechazara un updates.json cuya firma no coincida.

  python3 tools/sign_updates.py keygen --privada ~/usbtv-claves/updates.key --publica usbtv/keys/updates.pub
  python3 tools/sign_updates.py sign   --privada ~/usbtv-claves/updates.key --archivo usbtv/updates.json
  python3 tools/sign_updates.py verify --publica usbtv/keys/updates.pub --archivo usbtv/updates.json

La firma se guarda en <archivo>.sig (base64 de 64 bytes) y cubre los bytes exactos del archivo.
La clave privada NUNCA debe quedar dentro de la carpeta del sitio ni en un repositorio.
Requiere el paquete 'cryptography' (pip install cryptography).
"""
from __future__ import annotations

import argparse
import base64
import os
import sys


def _crypto():
    try:
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
    except ImportError:
        sys.exit("Falta el paquete 'cryptography': python3 -m pip install cryptography")
    return serialization, Ed25519PrivateKey, Ed25519PublicKey


def keygen(privada: str, publica: str) -> None:
    ser, Priv, _ = _crypto()
    if os.path.exists(privada):
        sys.exit(f"Ya existe {privada}; no la sobrescribo.")
    k = Priv.generate()
    raw_priv = k.private_bytes(ser.Encoding.Raw, ser.PrivateFormat.Raw, ser.NoEncryption())
    raw_pub = k.public_key().public_bytes(ser.Encoding.Raw, ser.PublicFormat.Raw)
    os.makedirs(os.path.dirname(os.path.abspath(privada)), exist_ok=True)
    fd = os.open(privada, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(base64.b64encode(raw_priv).decode() + "\n")
    os.makedirs(os.path.dirname(os.path.abspath(publica)), exist_ok=True)
    with open(publica, "w") as f:
        f.write(base64.b64encode(raw_pub).decode() + "\n")


def sign(privada: str, archivo: str) -> str:
    _, Priv, _ = _crypto()
    with open(privada) as f:
        k = Priv.from_private_bytes(base64.b64decode(f.read().strip()))
    with open(archivo, "rb") as f:
        sig = k.sign(f.read())
    out = archivo + ".sig"
    with open(out, "w") as f:
        f.write(base64.b64encode(sig).decode() + "\n")
    return out


def verify(publica: str, archivo: str) -> bool:
    _, _, Pub = _crypto()
    from cryptography.exceptions import InvalidSignature
    with open(publica) as f:
        pk = Pub.from_public_bytes(base64.b64decode(f.read().strip()))
    try:
        with open(archivo + ".sig") as f:
            sig = base64.b64decode(f.read().strip())
    except FileNotFoundError:
        return False
    with open(archivo, "rb") as f:
        data = f.read()
    try:
        pk.verify(sig, data)
        return True
    except InvalidSignature:
        return False


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("keygen"); g.add_argument("--privada", required=True); g.add_argument("--publica", required=True)
    s = sub.add_parser("sign"); s.add_argument("--privada", required=True); s.add_argument("--archivo", required=True)
    v = sub.add_parser("verify"); v.add_argument("--publica", required=True); v.add_argument("--archivo", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "keygen":
        keygen(a.privada, a.publica)
        print("Claves creadas. Guarda la privada fuera del sitio y con respaldo.")
    elif a.cmd == "sign":
        print("Firma escrita en", sign(a.privada, a.archivo))
    else:
        ok = verify(a.publica, a.archivo)
        print("FIRMA VALIDA" if ok else "FIRMA INVALIDA O AUSENTE")
        return 0 if ok else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
