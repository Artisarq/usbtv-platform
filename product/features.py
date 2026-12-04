#!/usr/bin/env python3
"""Catalogo funcional de USBTV OS: valida product/FEATURES.json contra las pruebas y calcula los indicadores.

FEATURES.json es la unica fuente. Este programa:
  validar   comprueba el esquema, que cada estado sea valido, que las dependencias y modulos existan, que toda
            funcionalidad "emulacion" tenga evidencia y que las pruebas citadas (Txx) hayan dado "ok" en el
            resultados.json de la version. Sale con error si algo no cuadra (el pipeline no aprueba la version).
  sync      ademas escribe en FEATURES.json los campos calculados del bloque "portal" (estado y resumen).
  panel     imprime los indicadores del dashboard (JSON) calculados desde FEATURES.json y las pruebas.

Uso: features.py {validar,sync,panel} [--features product/FEATURES.json] [--resultados RUTA]
"""
import argparse, json, os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESTADOS = ["verificada", "emulacion", "sin_validar", "desarrollo", "hardware", "no_disponible"]
CAMPOS = ["id", "modulo", "nombre", "descripcion", "beneficio", "version", "estado", "dependencias",
          "plataforma_validada", "evidencia", "minimo_0_4_1"]
IMPLEMENTADAS = {"verificada", "emulacion", "sin_validar"}


def cargar(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def resultados_por_id(ruta):
    if not ruta or not os.path.exists(ruta):
        return None
    return {r["id"]: r for r in cargar(ruta).get("pruebas", [])}


def validar(doc, res, raiz=RAIZ):
    err = []
    mods = {m["id"] for m in doc["modulos"]}
    ids = [f["id"] for f in doc["funcionalidades"]]
    if len(ids) != len(set(ids)):
        err.append("ids repetidos: %s" % sorted({i for i in ids if ids.count(i) > 1}))
    idset = set(ids)
    minimos = {}
    for f in doc["funcionalidades"]:
        for c in CAMPOS:
            if c not in f:
                err.append("%s: falta el campo %s" % (f.get("id"), c))
        if f.get("estado") not in ESTADOS:
            err.append("%s: estado invalido %r" % (f.get("id"), f.get("estado")))
        if f.get("modulo") not in mods:
            err.append("%s: modulo desconocido %r" % (f["id"], f.get("modulo")))
        if f.get("estado") == "verificada":
            err.append("%s: 'verificada' exige prueba en hardware real; no hay ninguna registrada" % f["id"])
        if f.get("estado") == "emulacion":
            if not f.get("evidencia"):
                err.append("%s: estado emulacion sin evidencia" % f["id"])
            if not f.get("plataforma_validada"):
                err.append("%s: estado emulacion sin plataforma validada" % f["id"])
        for e in f.get("evidencia", []):
            ruta = os.path.join(raiz, e["ruta"].split("#")[0])
            if not os.path.exists(ruta):
                err.append("%s: la evidencia %s no existe" % (f["id"], e["ruta"]))
            p = e.get("prueba", "")
            if res is not None and p.startswith("T") and p[1:].isdigit():
                r = res.get(p)
                if r is None:
                    err.append("%s: la prueba %s no esta en los resultados" % (f["id"], p))
                elif f["estado"] == "emulacion" and r["resultado"] != "ok":
                    err.append("%s: estado emulacion pero la prueba %s dio %s" % (f["id"], p, r["resultado"]))
                elif f["estado"] == "no_disponible" and r["resultado"] == "ok":
                    err.append("%s: marcada no_disponible pero la prueba %s dio ok" % (f["id"], p))
        if f.get("minimo_0_4_1"):
            minimos.setdefault(f["minimo_0_4_1"], []).append(f)
    for p in doc.get("portal", []):
        for i in p["funcionalidades"]:
            if i not in idset:
                err.append("portal %s: funcionalidad desconocida %s" % (p["id"], i))
    falt = [n for n in range(1, 19) if n not in minimos]
    if falt:
        err.append("requisitos minimos 0.4.1 sin funcionalidad asociada: %s" % falt)
    for n, fs in sorted(minimos.items()):
        if not any(f["estado"] in ("emulacion", "verificada") for f in fs):
            err.append("requisito minimo %d sin funcionalidad probada: %s" % (n, [f["id"] for f in fs]))
    return err


def calcular_portal(doc):
    por = {f["id"]: f for f in doc["funcionalidades"]}
    et = doc["estados"]
    for p in doc.get("portal", []):
        fs = [por[i] for i in p["funcionalidades"] if i in por]
        # el estado de la tarjeta es el de su funcionalidad principal (la primera), nunca el mas optimista del grupo
        p["estado"] = fs[0]["estado"] if fs else "no_disponible"
        n = {e: sum(f["estado"] == e for f in fs) for e in ESTADOS}
        partes = ["%d %s" % (v, et[e].lower()) for e, v in n.items() if v]
        p["resumen"] = "; ".join(partes)
    return doc


def panel(doc, res, artefactos=None):
    fs = doc["funcionalidades"]
    n = {e: sum(f["estado"] == e for f in fs) for e in ESTADOS}
    definidas = len(fs)
    impl = sum(n[e] for e in IMPLEMENTADAS)
    pr = list(res.values()) if res else []
    ok = sum(r["resultado"] == "ok" for r in pr); fallo = sum(r["resultado"] == "fallo" for r in pr)
    nd = sum(r["resultado"] == "no_disponible" for r in pr)
    minimos = {}
    for f in fs:
        if f.get("minimo_0_4_1"):
            minimos.setdefault(f["minimo_0_4_1"], []).append(f["estado"])
    min_ok = sum(1 for k, v in minimos.items() if "emulacion" in v or "verificada" in v)

    def pct(a, b):
        return round(100.0 * a / b, 1) if b else None
    return {
        "version": doc["version_actual"], "canal": doc["canal"],
        "software": {
            "funcionalidades_definidas": definidas,
            "implementadas": impl, "probadas_en_emulacion": n["emulacion"], "verificadas_hardware_real": n["verificada"],
            "implementadas_sin_validar": n["sin_validar"], "en_desarrollo": n["desarrollo"],
            "dependientes_del_hardware": n["hardware"], "no_disponibles": n["no_disponible"],
            "pct_probadas_en_emulacion": pct(n["emulacion"], definidas),
            "requisitos_minimos_0_4_1": {"definidos": 18, "con_prueba_ok": min_ok, "pct": pct(min_ok, 18)},
            "pruebas_funcionales": {"ejecutadas": len(pr), "ok": ok, "fallidas": fallo, "no_disponible": nd},
        },
        "hardware_real": {
            "televisores_verificados": 0, "pcs_fisicos_verificados": 0,
            "funcionalidades_verificadas": n["verificada"], "pct_funcionalidades_verificadas": pct(n["verificada"], definidas),
            "nota": "Ninguna prueba en hardware real. Los porcentajes de software no indican funcionamiento en televisores.",
        },
    }


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("accion", choices=["validar", "sync", "panel"])
    ap.add_argument("--features", default=os.path.join(RAIZ, "product", "FEATURES.json"))
    ap.add_argument("--resultados", default=None, help="resultados.json de test_release.py (por defecto el de la version actual)")
    a = ap.parse_args(argv)
    doc = cargar(a.features)
    rpath = a.resultados or os.path.join(RAIZ, "tests", "results", "usbtv-os", doc["version_actual"], "resultados.json")
    res = resultados_por_id(rpath)
    if a.accion == "panel":
        print(json.dumps(panel(doc, res), ensure_ascii=False, indent=1)); return 0
    err = validar(doc, res)
    if a.accion == "sync":
        calcular_portal(doc)
        with open(a.features, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=1); f.write("\n")
    if err:
        print("FEATURES.json NO valido (%d problemas):" % len(err))
        for e in err:
            print("  -", e)
        return 1
    print("FEATURES.json valido: %d funcionalidades, resultados %s" % (len(doc["funcionalidades"]), "comprobados" if res else "no encontrados"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
