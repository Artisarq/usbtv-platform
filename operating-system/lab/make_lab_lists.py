#!/usr/bin/env python3
"""Genera listas de LABORATORIO con el mismo formato que publica usbtv.win (index.json formato 2 + firma).
Solo para pruebas locales: contienen una senal de prueba generada con ffmpeg y un canal roto a proposito.
NO son canales reales y nunca se publican en usbtv.win.
Uso: make_lab_lists.py OUT_DIR BASE_HLS CLAVE_PEM [serial]"""
import base64, datetime as dt, hashlib, json, os, sys
from cryptography.hazmat.primitives import serialization
out, hls, key = sys.argv[1], sys.argv[2], sys.argv[3]
serial = int(sys.argv[4]) if len(sys.argv) > 4 else int(dt.datetime.now(dt.timezone.utc).timestamp())
os.makedirs(out, exist_ok=True)
L = {"chile": ["#EXTM3U", "# LABORATORIO USBTV - no es una lista publicada",
               '#EXTINF:-1 tvg-id="lab-prueba" tvg-country="CL" group-title="laboratorio",USBTV LAB senal de prueba',
               hls + "/prueba.m3u8",
               '#EXTINF:-1 tvg-id="lab-roto" tvg-country="CL" group-title="laboratorio",USBTV LAB canal caido (prueba de error)',
               hls + "/no-existe.m3u8",
               '#EXTINF:-1 tvg-id="lab-prueba-dup" group-title="laboratorio",Duplicado (debe eliminarse)',
               hls + "/prueba.m3u8"],
     "internacional": ["#EXTM3U", "# LABORATORIO USBTV - no es una lista publicada",
               '#EXTINF:-1 tvg-id="lab-barras" tvg-country="INT" group-title="pruebas",USBTV LAB barras de color',
               hls + "/barras.m3u8"], "noticias": ["#EXTM3U"], "cultura": ["#EXTM3U"]}
idx = {"formato": 2, "serial": serial, "generado": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
       "laboratorio": True, "listas": []}
for n, lines in L.items():
    data = ("\n".join(lines) + "\n").encode()
    open(os.path.join(out, n + ".m3u"), "wb").write(data)
    idx["listas"].append({"archivo": n + ".m3u", "canales": sum(1 for l in lines if l.startswith("#EXTINF")),
                          "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)})
raw = json.dumps(idx, indent=1).encode()
open(os.path.join(out, "index.json"), "wb").write(raw)
k = serialization.load_pem_private_key(open(key, "rb").read(), password=None)
open(os.path.join(out, "index.json.sig"), "w").write(base64.b64encode(k.sign(raw)).decode() + "\n")
print("listas de laboratorio en", out, "serial", serial)
