#!/usr/bin/env python3
"""Lee por stdin uno o varios archivos cpio "newc" concatenados (como un initramfs) y escribe por stdout el contenido
de la ULTIMA entrada con el nombre pedido, que es la que queda en el sistema de archivos al desempaquetar el kernel.
Uso: zcat initrd.img | initrd_ultimo.py init > init"""
import sys

def entradas(d):
    i = 0
    while i + 110 <= len(d):
        if d[i:i + 6] not in (b"070701", b"070702"):
            if d[i] == 0:          # relleno entre archivos
                i += 1
                continue
            raise SystemExit(f"cabecera cpio invalida en {i}")
        h = d[i:i + 110]
        campo = lambda k: int(h[6 + 8 * k:14 + 8 * k], 16)
        tam, ntam = campo(6), campo(11)
        nombre = d[i + 110:i + 110 + ntam - 1].decode()
        i = (i + 110 + ntam + 3) & ~3
        yield nombre, d[i:i + tam]
        i = (i + tam + 3) & ~3

if __name__ == "__main__":
    buscado, ultimo = sys.argv[1].lstrip("./"), None
    for n, c in entradas(sys.stdin.buffer.read()):
        if n.lstrip("./") == buscado:
            ultimo = c
    if ultimo is None:
        raise SystemExit(f"no hay {buscado}")
    sys.stdout.buffer.write(ultimo)
