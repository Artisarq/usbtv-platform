#!/usr/bin/env python3
"""Descarga y verifica (SHA-256 fijado) los componentes de terceros del Laboratorio Wasm de NotBrowser.

v86 0.5.494 (BSD-2-Clause) desde el registro npm; SeaBIOS y SeaVGABIOS (LGPL-3.0) del repositorio de v86.
Auditoría de licencia, tamaño y mantenimiento: notbrowser/research/WASM_PROTOTIPOS.md. Si un hash no coincide, se aborta.
Uso: fetch_v86.py DESTINO   (normalmente notbrowser/desktop/wasm/vendor, ignorado por git)"""
import hashlib, io, os, sys, tarfile, urllib.request

NPM = "https://registry.npmjs.org/v86/-/v86-0.5.494.tgz"
TGZ_SHA = "dca62ce13eed80cb3733251103c3770d3ef6e778bdff73cde429b885efef95d4"
RAW = "https://raw.githubusercontent.com/copy/v86/3d290f2fcdde31e41a70374fc87fc6ba19bc6849/bios/"  # commit fijado
FILES = {
    "libv86.js": "512855811e6888bc85dbd3d7a3b0b54f28232d9eb0ec7252bd9f01cc60691d04",
    "v86.wasm": "89743e8a7cceb91f8a702b0bd84b975711e7feacff7803f577cde3cb4087502a",
    "seabios.bin": "73e3f359102e3a9982c35fce98eb7cd08f18303ac7f1ba6ebfbe6cdc1c244d98",
    "vgabios.bin": "a4bc0d80cc3ca028c73dafa8fee396b8d054ce87ebd8abfbd31b06b437607880",
}


def get(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read()


def main():
    dest = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "desktop", "wasm", "vendor")
    os.makedirs(dest, exist_ok=True)
    have = all(os.path.exists(os.path.join(dest, f)) and hashlib.sha256(open(os.path.join(dest, f), "rb").read()).hexdigest() == h for f, h in FILES.items())
    if have:
        print("v86: ya verificado en", dest); return
    tgz = get(NPM)
    if hashlib.sha256(tgz).hexdigest() != TGZ_SHA: raise SystemExit("SHA-256 distinto para el paquete npm de v86")
    with tarfile.open(fileobj=io.BytesIO(tgz)) as t:
        for name in ("libv86.js", "v86.wasm"):
            data = t.extractfile("package/build/" + name).read()
            open(os.path.join(dest, name), "wb").write(data)
        open(os.path.join(dest, "LICENSE-v86.txt"), "wb").write(t.extractfile("package/LICENSE").read())
    for name in ("seabios.bin", "vgabios.bin"):
        open(os.path.join(dest, name), "wb").write(get(RAW + name))
    for f, h in FILES.items():
        got = hashlib.sha256(open(os.path.join(dest, f), "rb").read()).hexdigest()
        if got != h: raise SystemExit("SHA-256 distinto para %s: %s" % (f, got))
    open(os.path.join(dest, "LEEME.txt"), "w").write(
        "Componentes de terceros (verificados por SHA-256 con fetch_v86.py):\n"
        "- libv86.js, v86.wasm: v86 0.5.494, BSD-2-Clause (LICENSE-v86.txt). Incluye SoftFloat y zstd con sus licencias BSD.\n"
        "- seabios.bin, vgabios.bin: SeaBIOS / SeaVGABIOS, LGPL-3.0. Fuente: https://www.seabios.org/ y https://github.com/copy/v86/tree/3d290f2fcdde31e41a70374fc87fc6ba19bc6849/bios\n")
    print("v86: descargado y verificado en", dest)


if __name__ == "__main__":
    main()
