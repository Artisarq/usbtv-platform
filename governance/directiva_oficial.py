"""Extrae la directiva oficial vigente y la compara con las fuentes anteriores (O01 y O02).

Uso: python3 governance/directiva_oficial.py
La fuente oficial es la entrada de governance/fuentes/indice.json con "oficial": true (hoy O03,
USBTV_MASTER_DIRECTIVE_AMPLIADO.md). Escribe governance/directiva_oficial.json y los registros de
la Parte IV (§151) en governance/registros/.
"""
import json
import re
from pathlib import Path

GOV = Path(__file__).resolve().parent
INDICE = json.loads((GOV / "fuentes" / "indice.json").read_text())["directivas"]
OFICIAL = next(d for d in INDICE if d.get("oficial"))
FUENTE = GOV.parent / OFICIAL["archivo"]
ANTERIOR = GOV / "fuentes" / "O02.md"
SALIDA = GOV / "directiva_oficial.json"
REGISTROS = GOV / "registros"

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
    fin3 = t.index("# Parte IV") if "# Parte IV" in t else len(t)
    parte3_txt = t[t.index("# Parte III"):fin3]
    parte3 = {}
    for m in re.finditer(r"^## (\d{3})\. (.+?)\n\n(.*?)(?=^## \d{3}\. |\Z)", parte3_txt, re.M | re.S):
        parte3[m.group(1)] = {"titulo": m.group(2).strip(), "texto": m.group(3).strip()}
    r121 = parte3["121"]["texto"]
    req_ad = {rid: norm(nom) for rid, nom in re.findall(r"(R0\d\d) ([^;.]+)", r121.split(". Crear")[0])}
    d133 = parte3["133"]["texto"]
    ent_ad = {did: norm(nom) for did, nom in re.findall(r"(D\d\d) ([^;.]+)", d133.split(". Mantener")[0])}
    traz_r = norm(r121[r121.index("Crear"):])
    return secciones, parte3, req_ad, ent_ad, traz_r


def tabla(texto):
    filas = [ln for ln in texto.splitlines() if ln.startswith("| ")]
    cab = [c.strip() for c in filas[0].strip("|").split("|")]
    return [dict(zip(cab, [c.strip() for c in f.strip("|").split("|")])) for f in filas[1:]]


def extraer_parte4(t):
    if "# Parte IV" not in t:
        return None
    p4 = t[t.index("# Parte IV"):]
    secs = {}
    for m in re.finditer(r"^## (\d{3})\. (.+?)\n(.*?)(?=^## \d{3}\. |\Z)", p4, re.M | re.S):
        secs[m.group(1)] = {"titulo": m.group(2).strip(), "texto": m.group(3).strip()}
    s145 = secs["145"]["texto"]
    req = {rid: norm(n) for rid, n in re.findall(r"(R0\d\d) ([^;.]+)", s145.split("Agregar D")[0])}
    lista_d = "D" + s145.split("Agregar D", 1)[1].split(". Mantener")[0]
    ent = {did: norm(n) for did, n in re.findall(r"(D\d\d) ([^,;.]+)", lista_d)}
    cat = {
        "RF": tabla(secs["146"]["texto"]),
        "HU": tabla(secs["147"]["texto"]),
        "RNF": tabla(secs["148"]["texto"]),
        "KPI": tabla(secs["149"]["texto"]),
        "KRI": tabla(secs["150"]["texto"]),
    }
    return secs, req, ent, cat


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
    p4 = extraer_parte4(t)
    previo = ANTERIOR.read_text()
    comun = t[:t.index("# Parte IV")] if p4 else t
    igual_o02 = comun.rstrip() == previo.rstrip()
    out = {
        "fuente": OFICIAL["archivo"],
        "fuente_id": OFICIAL["id"],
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
    if p4:
        secs4, req4, ent4, cat = p4
        out["parte4"] = {k: {"titulo": v["titulo"], "texto": v["texto"]} for k, v in secs4.items()}
        out["requisitos_notbrowser"] = req4
        out["entregables_notbrowser"] = ent4
        out["catalogos"] = {k: len(v) for k, v in cat.items()}
        out["comparacion_con_O02"] = {
            "partes_I_a_III_identicas": igual_o02,
            "agregado": f"Parte IV: secciones {min(secs4)}–{max(secs4)} (NotBrowser, {len(cat['RF'])} RF, "
                        f"{len(cat['HU'])} HU, {len(cat['RNF'])} RNF, {len(cat['KPI'])} KPI, {len(cat['KRI'])} KRI, "
                        f"{min(req4)}–{max(req4)}, {min(ent4)}–{max(ent4)})",
        }
        REGISTROS.mkdir(exist_ok=True)
        nombres = {"RF": "FUNCTIONAL_REQUIREMENTS.json", "RNF": "NONFUNCTIONAL_REQUIREMENTS.json",
                   "HU": "USER_STORIES.json", "KPI": "KPI_REGISTER.json", "KRI": "KRI_REGISTER.json"}
        for k, nombre in nombres.items():
            filas = [dict(f, estado="no auditado", evidencia=None) if k in ("RF", "RNF", "HU") else dict(f, valor=None, fecha_utc=None)
                     for f in cat[k]]
            reg = {"formato": "usbtv-registro/1", "fuente": f"{OFICIAL['archivo']} §{ {'RF': 146, 'HU': 147, 'RNF': 148, 'KPI': 149, 'KRI': 150}[k] }",
                   "nota": "Importado literal de la directiva oficial. Estado inicial 'no auditado' (§146); KPI y KRI sin mediciones registradas todavía.",
                   "total": len(filas), "filas": filas}
            (REGISTROS / nombre).write_text(json.dumps(reg, ensure_ascii=False, indent=1) + "\n")
    SALIDA.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(f"{len(secciones)} secciones, Parte III {len(parte3)}, R adicionales {len(req_ad)}, "
          f"D adicionales {len(ent_ad)}, diferencias con O01: {len(dif)}")
    if p4:
        print(f"Parte IV {len(out['parte4'])}, {out['catalogos']}, {list(out['requisitos_notbrowser'])}, "
              f"{list(out['entregables_notbrowser'])}, partes I–III idénticas a O02: {igual_o02}")
    for d in dif:
        print(" -", d)


if __name__ == "__main__":
    main()
