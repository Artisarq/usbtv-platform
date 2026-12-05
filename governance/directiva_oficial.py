"""Extrae la directiva oficial de 100 secciones (fuente O02) y la compara con la especificación O01.

Uso: python3 governance/directiva_oficial.py
Lee governance/fuentes/O02.md y governance/especificacion.json; escribe governance/directiva_oficial.json.
"""
import json
import re
from pathlib import Path

GOV = Path(__file__).resolve().parent
FUENTE = GOV / "fuentes" / "O02.md"
SALIDA = GOV / "directiva_oficial.json"

SECCION = re.compile(
    r"^## (\d{3})\. (.+?) \((S\d{3}) / ([^)]+)\)\n\n"
    r"\*\*Obligación:\*\* (.+?)\n\n"
    r"\*\*Procedimiento de ejecución:\*\* (.+?)\n\n"
    r"\*\*Aceptación obligatoria:\*\* (T\d{3}): (.+?)\n",
    re.M | re.S,
)


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def extraer(t):
    secciones = {}
    for num, nombre, sid, tipo, ob, proc, prueba, acept in SECCION.findall(t):
        secciones[sid] = {"numero": num, "nombre": norm(nombre), "tipo": tipo, "obligacion": norm(ob),
                          "procedimiento": norm(proc), "prueba": prueba, "aceptacion": norm(acept)}
    parte3_txt = t[t.index("# Parte III"):]
    parte3 = {}
    for m in re.finditer(r"^## (\d{3})\. (.+?)\n\n(.*?)(?=^## \d{3}\. |\Z)", parte3_txt, re.M | re.S):
        parte3[m.group(1)] = {"titulo": m.group(2).strip(), "texto": m.group(3).strip()}
    r121 = parte3["121"]["texto"]
    req_ad = {rid: norm(nom) for rid, nom in re.findall(r"(R0\d\d) ([^;.]+)", r121.split(". Crear")[0])}
    d133 = parte3["133"]["texto"]
    ent_ad = {did: norm(nom) for did, nom in re.findall(r"(D\d\d) ([^;.]+)", d133.split(". Mantener")[0])}
    traz_r = norm(r121[r121.index("Crear"):])
    return secciones, parte3, req_ad, ent_ad, traz_r


def comparar(secciones, espec, t):
    """Diferencias de contenido con O01 (S001–S100 y Parte II)."""
    dif = []
    for sid, s in secciones.items():
        o = espec["secciones"].get(sid)
        if o is None:
            dif.append(f"{sid} no existe en O01")
            continue
        if norm(f"{s['nombre']}: {s['obligacion']}") != norm(o["requisito"]):
            dif.append(f"{sid}: obligación distinta")
        if s["aceptacion"] != norm(o["aceptacion"]) or s["prueba"] != o["prueba"] or s["tipo"] != o["tipo"]:
            dif.append(f"{sid}: aceptación, prueba o tipo distintos")
    for rid, x in espec["requisitos"].items():
        fila = re.search(rf"\| {rid}\s*\| (.+?)\s*\| (.+?)\s*\|", t)
        if not fila or norm(fila.group(1)) != norm(x["requisito"]):
            dif.append(f"{rid}: nombre distinto o ausente")
            continue
        traz = [y.strip() for y in fila.group(2).split("/")]
        if traz != x["trazabilidad"]:
            dif.append(f"{rid}: trazabilidad distinta {traz} vs {x['trazabilidad']}")
    for did, nom in espec["entregables"].items():
        if f"{did} {nom}" not in norm(t):
            dif.append(f"{did}: ausente o distinto")
    return dif


def main():
    t = FUENTE.read_text()
    espec = json.loads((GOV / "especificacion.json").read_text())
    secciones, parte3, req_ad, ent_ad, traz_r = extraer(t)
    dif = comparar(secciones, espec, t)
    out = {
        "fuente": "governance/fuentes/O02.md",
        "advertencia_del_documento": next(norm(x) for x in t.split("\n\n") if "reconstrucción normativa" in x),
        "secciones": secciones,
        "parte3": parte3,
        "requisitos_adicionales": req_ad,
        "requisitos_adicionales_trazabilidad_declarada": traz_r,
        "entregables_adicionales": ent_ad,
        "comparacion_con_O01": {
            "diferencias_de_contenido": dif,
            "agregados": [
                "Procedimiento de ejecución en cada una de las 100 secciones",
                f"Parte III: secciones {min(parte3)}–{max(parte3)}",
                f"Requisitos protegidos adicionales {min(req_ad)}–{max(req_ad)} ({len(req_ad)})",
                f"Entregables adicionales {min(ent_ad)}–{max(ent_ad)} ({len(ent_ad)})",
            ],
            "sin_numerar": "El documento salta de la sección 100 a la 121: no hay secciones 101–120 con ese número",
        },
    }
    SALIDA.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(f"{len(secciones)} secciones, Parte III {len(parte3)}, R adicionales {len(req_ad)}, "
          f"D adicionales {len(ent_ad)}, diferencias con O01: {len(dif)}")
    for d in dif:
        print(" -", d)


if __name__ == "__main__":
    main()
