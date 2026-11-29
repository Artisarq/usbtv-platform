#!/usr/bin/env python3
"""Genera la matriz de compatibilidad en Markdown desde usbtv/data/compatibility.json.
   python3 tools/matriz_md.py usbtv/data/compatibility.json > docs/MATRIZ-COMPATIBILIDAD.md"""
import json
import sys

d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "usbtv/data/compatibility.json", encoding="utf-8"))
cat = {c["id"]: c["nombre"] for c in d["categorias"]}
sd = lambda v, suf="": "Sin dato" if v in (None, "") else f"{v}{suf}"
print("# Matriz inicial de compatibilidad de USBTV\n")
print(f"Generada desde `data/compatibility.json` ({d['generado']}), que a su vez viene de `{d['fuente']}` ({d['fuente_generada']}).\n")
print(d["nota"] + "\n")
print("## Resumen\n\n| Resultado | Registros |\n|---|---|")
for c in d["categorias"]:
    print(f"| {c['nombre']} | {d['resumen'][c['id']]} |")
print("\n## Registros\n")
print("| Fabricante | Modelo / familia | Años | Procesador | Arquitectura | RAM | Firmware | USB | Arranque externo | Mecanismo | Pruebas en TV real | Resultado | Estado del motor |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for m in d["modelos"]:
    esc = lambda s: str(s).replace("|", "/")
    print("| " + " | ".join(esc(x) for x in [m["fabricante"], m["modelo"], sd(m["anios"]), sd(m["procesador"]), sd(m["arquitectura"]),
          sd(m["ram_mb"], " MB"), sd(m["firmware"]), sd(m["version_usb"]), m["arranque_externo"], m["mecanismo"],
          m["pruebas_tv_real"]["total"], cat[m["categoria"]], m["estado_motor"]]) + " |")
print("\nEl laboratorio (`lab-linux-fb`, equipo Linux con framebuffer) se excluye porque no es un televisor.")
