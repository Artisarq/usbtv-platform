#!/usr/bin/env python3
"""Firma y verificacion Ed25519 de cualquier archivo de USBTV (listas, updates.json, manifiestos, ZIP).

  usbtv_sign.py firmar    --clave CLAVE.pem ARCHIVO [--sig ARCHIVO.sig]
  usbtv_sign.py verificar --pub PUB.b64|PUB.pem|base64 ARCHIVO [ARCHIVO.sig]

La firma es base64 de los 64 bytes Ed25519 sobre los bytes exactos del archivo (mismo formato que index.json.sig).
La clave privada se lee de un archivo o de la variable USBTV_SIGNING_KEY (PEM); nunca se imprime.
Codigo de salida: 0 valida, 3 invalida, 2 error de uso."""
import argparse, base64, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "updater"))


def _load_priv(src: str):
    from cryptography.hazmat.primitives import serialization
    raw = open(src, "rb").read() if src and os.path.exists(src) else (src or os.environ.get("USBTV_SIGNING_KEY", "")).encode()
    if not raw.strip():
        raise SystemExit("falta la clave privada (--clave o USBTV_SIGNING_KEY)")
    return serialization.load_pem_private_key(raw, password=None)


def leer_pub(src: str) -> bytes:
    raw = open(src, "rb").read() if os.path.exists(src) else src.encode()
    if b"BEGIN" in raw:
        der = base64.b64decode(b"".join(l for l in raw.splitlines() if l and not l.startswith(b"-----")))
        return der[-32:]
    k = base64.b64decode(raw.strip())
    if len(k) != 32:
        raise ValueError("la clave publica debe tener 32 bytes")
    return k


def firmar_bytes(priv, data: bytes) -> str:
    return base64.b64encode(priv.sign(data)).decode()


def verificar_bytes(pub: bytes, data: bytes, sig_b64: str) -> bool:
    try:
        sig = base64.b64decode(sig_b64.strip(), validate=True)
    except Exception:
        return False
    if len(sig) != 64:
        return False
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        try:
            Ed25519PublicKey.from_public_bytes(pub).verify(sig, data)
            return True
        except Exception:
            return False
    except ImportError:
        import ed25519_puro
        return ed25519_puro.verify(pub, data, sig)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    f = sp.add_parser("firmar"); f.add_argument("--clave", default=None); f.add_argument("archivo"); f.add_argument("--sig")
    v = sp.add_parser("verificar"); v.add_argument("--pub", required=True); v.add_argument("archivo"); v.add_argument("sig", nargs="?")
    a = ap.parse_args(argv)
    if a.cmd == "firmar":
        out = a.sig or a.archivo + ".sig"
        with open(out, "w") as fh:
            fh.write(firmar_bytes(_load_priv(a.clave), open(a.archivo, "rb").read()) + "\n")
        print(out)
        return 0
    ok = verificar_bytes(leer_pub(a.pub), open(a.archivo, "rb").read(), open(a.sig or a.archivo + ".sig").read())
    print("firma valida" if ok else "FIRMA INVALIDA")
    return 0 if ok else 3


if __name__ == "__main__":
    sys.exit(main())
