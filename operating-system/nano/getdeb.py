#!/usr/bin/env python3
"""Descarga un .deb de ports.ubuntu.com verificando el SHA-256 del indice Packages. Uso: getdeb.py Packages-ARCH paquete destino"""
import sys, hashlib, urllib.request, os
idx, name, dest = sys.argv[1:4]
recs = open(idx).read().split("\n\n")
r = next(x for x in recs if x.startswith(f"Package: {name}\n"))
f = dict(l.split(": ", 1) for l in r.splitlines() if ": " in l and not l.startswith(" "))
url = "http://ports.ubuntu.com/ubuntu-ports/" + f["Filename"]
out = os.path.join(dest, os.path.basename(f["Filename"]))
if not os.path.exists(out):
    import subprocess; subprocess.run(["curl", "-sSfL", "-m", "600", "-o", out, url], check=True)
h = hashlib.sha256(open(out, "rb").read()).hexdigest()
if h != f["SHA256"]: os.remove(out); sys.exit(f"SHA-256 no coincide para {name}")
print(out, h)
