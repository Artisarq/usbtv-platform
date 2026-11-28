#!/usr/bin/env python3
"""Convierte data_src/autorizaciones.json en la lista de CANDIDATOS que revisa el Channel Guardian.
Solo entran canales con autorizacion documentada: el Guardian ya no recorre agregadores de terceros
(m3u.cl u otros). Uso: autorizaciones_a_m3u.py data_src/autorizaciones.json candidatos.m3u"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guardian_to_listas import validar_autorizaciones, _attr  # noqa: E402

def main(src, out):
    canales = validar_autorizaciones(json.load(open(src, encoding="utf-8")))
    lines = ["#EXTM3U", "# Candidatos con autorizacion documentada (generado desde autorizaciones.json)"]
    for c in canales:
        lines.append(f'#EXTINF:-1 tvg-id="{_attr(c["id"])}" tvg-country="{c["pais"]}" group-title="{_attr(c["categorias"][0])}",{_attr(c["nombre"])}')
        lines.append(c["url"])
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print(f"candidatos: {len(canales)} -> {out}")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
