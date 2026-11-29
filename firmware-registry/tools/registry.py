#!/usr/bin/env python3
"""USBTV Firmware Registry: validacion e indice.

  registry.py validar      # reglas: campos obligatorios, ids unicos, referencias validas, cada dato con fuente
  registry.py indice       # escribe compatibility/index.json (proyeccion para D1 y el sitio)
  registry.py resumen

Reglas de veracidad que se validan (no solo formato):
- Todo modelo tiene al menos una fuente con URL y fecha.
- 'fisica_verificada' exige una fuente de tipo prueba_tv_real.
- 'documentada' exige documentacion_oficial.
- Si un modelo declara chipset/arquitectura/placa, alguna fuente debe listar ese campo en 'fields'.
- El firmware propietario sin permiso de redistribucion no puede tener binario en authorized-artifacts/."""
import glob, json, os, sys

HERE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
LEVELS = {"fisica_verificada", "documentada", "experimental", "parcial", "mecanismo_no_identificado", "investigacion_insuficiente", "incompatible_restricciones"}
KINDS = {"documentacion_oficial", "fuente_secundaria", "comunidad", "prueba_simulada", "prueba_emulada", "prueba_hardware_equivalente", "prueba_tv_real"}


def _load(pattern):
    out = []
    for p in sorted(glob.glob(os.path.join(HERE, pattern), recursive=True)):
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        d["_path"] = os.path.relpath(p, HERE)
        out.append(d)
    return out


def cargar():
    return {"models": _load("manufacturers/**/*.json"), "chipsets": _load("chipsets/**/*.json"),
            "firmware": _load("manifests/firmware/*.json"), "methods": _load("research/execution-methods.json"),
            "licenses": _load("licenses/*.json")}


def validar(reg=None) -> list[str]:
    reg = reg or cargar()
    errs = []
    chips = {c["id"] for c in reg["chipsets"]}
    fws = {f["id"]: f for f in reg["firmware"]}
    ids = set()
    for c in reg["chipsets"]:
        for k in ("id", "vendor", "sources"):
            if not c.get(k):
                errs.append(f"{c['_path']}: falta {k}")
    for m in reg["models"]:
        p = m["_path"]
        for k in ("id", "manufacturer", "model", "compatibility_level", "research_status", "sources", "last_review"):
            if m.get(k) in (None, "", []):
                errs.append(f"{p}: falta {k}")
        if m.get("id") in ids:
            errs.append(f"{p}: id duplicado {m['id']}")
        ids.add(m.get("id"))
        if m.get("compatibility_level") not in LEVELS:
            errs.append(f"{p}: nivel invalido {m.get('compatibility_level')}")
        srcs = m.get("sources") or []
        for s in srcs:
            if s.get("kind") not in KINDS or not s.get("url") or not s.get("retrieved") or not s.get("claim"):
                errs.append(f"{p}: fuente incompleta {s}")
        kinds = {s.get("kind") for s in srcs}
        if m.get("compatibility_level") == "fisica_verificada" and "prueba_tv_real" not in kinds:
            errs.append(f"{p}: fisica_verificada sin prueba_tv_real")
        if m.get("compatibility_level") == "documentada" and "documentacion_oficial" not in kinds:
            errs.append(f"{p}: documentada sin documentacion_oficial")
        respaldados = {f for s in srcs for f in s.get("fields", [])}
        for campo in ("chipset", "architecture", "board", "ram_mb"):
            if m.get(campo) not in (None, "") and campo not in respaldados:
                errs.append(f"{p}: '{campo}' declarado sin fuente que lo respalde (fields)")
        if m.get("chipset") and m["chipset"] not in chips:
            errs.append(f"{p}: chipset desconocido {m['chipset']}")
        for f in m.get("firmware", []):
            if f not in fws:
                errs.append(f"{p}: firmware desconocido {f}")
    for f in reg["firmware"]:
        p = f["_path"]
        for k in ("id", "model_ids", "version", "redistribution", "sources", "researched"):
            if f.get(k) in (None, "", []):
                errs.append(f"{p}: falta {k}")
        for mid in f.get("model_ids", []):
            if mid not in ids:
                errs.append(f"{p}: modelo desconocido {mid}")
        if f.get("redistribution") != "permitida":
            bins = glob.glob(os.path.join(HERE, "authorized-artifacts", f.get("id", "?") + "*"))
            if bins:
                errs.append(f"{p}: binario en authorized-artifacts sin permiso de redistribucion")
    return errs


def indice(reg=None) -> dict:
    reg = reg or cargar()
    strip = lambda d: {k: v for k, v in d.items() if not k.startswith("_")}
    return {"formato": 1, "modelos": [strip(m) for m in reg["models"]], "chipsets": [strip(c) for c in reg["chipsets"]],
            "firmware": [strip(f) for f in reg["firmware"]],
            "metodos": strip(reg["methods"][0]).get("methods", []) if reg["methods"] else []}


def main(argv=None) -> int:
    cmd = (argv or sys.argv[1:] or ["validar"])[0]
    reg = cargar()
    if cmd == "validar":
        e = validar(reg)
        print("\n".join(e) if e else f"OK: {len(reg['models'])} modelos, {len(reg['chipsets'])} chipsets, {len(reg['firmware'])} firmware")
        return 1 if e else 0
    if cmd == "indice":
        e = validar(reg)
        if e:
            print("\n".join(e)); return 1
        out = os.path.join(HERE, "compatibility", "index.json")
        with open(out, "w", encoding="utf-8") as f:
            json.dump(indice(reg), f, ensure_ascii=False, indent=1); f.write("\n")
        print(out); return 0
    if cmd == "resumen":
        from collections import Counter
        print("modelos:", len(reg["models"]), "exactos:", sum(not m["is_family"] for m in reg["models"]))
        print("por fabricante:", dict(Counter(m["manufacturer"] for m in reg["models"])))
        print("por nivel:", dict(Counter(m["compatibility_level"] for m in reg["models"])))
        print("por arquitectura:", dict(Counter(m.get("architecture") or "desconocida" for m in reg["models"])))
        return 0
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main())
