#!/usr/bin/env python3
"""USBTV Core: motor de perfiles técnicos de hardware.

Convierte los datos de investigación (core/hardware/) en perfiles que pueden usar
USBTV Installer y USBTV OS. Solo biblioteca estándar.

Datos (JSON, uno por archivo):
  core/hardware/sources.json        catálogo de fuentes (id, tipo, url, fecha, qué afirma)
  core/hardware/methods.json        mecanismos de ejecución/arranque y si son permanentes
  core/hardware/editions.json       parámetros de diseño de las ediciones Nano/Lite/Standard
  core/hardware/criteria.json       criterios para elegir candidatos de prueba física
  core/hardware/socs/*.json         SoC concretos
  core/hardware/families/*.json     familias de hardware (agrupan SoC, kernels, mecanismos)
  core/hardware/models/*.json       perfiles de televisores (campos de la sección 10)

Regla de veracidad: cada campo es {"v": valor, "src": [ids de fuente]}. Un valor sin
fuente es un error de validación. "v": null significa DESCONOCIDO, nunca "no aplica".
El nivel de validación de un modelo NO se escribe a mano: se deriva de la evidencia.

Uso:
  usbtv_core.py validar
  usbtv_core.py perfil MODELO_ID            perfil resuelto con procedencia de cada dato
  usbtv_core.py instalador MODELO_ID        perfil para USBTV Installer
  usbtv_core.py os MODELO_ID                perfil para USBTV OS
  usbtv_core.py buscar "MARCA" "MODELO"      identifica el perfil de un televisor
  usbtv_core.py candidatos                  ranking para primeras pruebas físicas
  usbtv_core.py indicadores                 indicadores de la sección 23 (solo conteos)
  usbtv_core.py exportar RUTA.json          índice completo para el sitio, D1 e Installer
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
DATA = os.path.join(ROOT, "core", "hardware")
ARTIFACTS = os.path.join(ROOT, "releases", "artifacts.json")

SOURCE_KINDS = {
    "documentacion_oficial", "fuente_secundaria", "comunidad", "codigo_fuente_publicado", "dato_propietario",
    "prueba_simulada", "prueba_emulada", "prueba_hardware_equivalente", "prueba_tv_real",
}
# Campos de la sección 10 de la directriz (en el orden en que la directriz los lista).
MODEL_FIELDS = (
    "marca", "modelo", "anio", "placa_principal", "procesador", "arquitectura", "ram_mb",
    "flash", "firmware", "bootloader", "controlador_usb", "subsistema_grafico", "audio",
    "conectividad", "mecanismos_arranque", "kernel_compatible", "controladores",
    "imagen_usbtv_os", "procedimiento_instalacion", "procedimiento_recuperacion",
)
# Campos que identifican hardware: si alguno tiene valor con fuente, el modelo está
# "parcialmente identificado".
HW_FIELDS = ("placa_principal", "procesador", "arquitectura", "ram_mb", "flash", "bootloader",
             "subsistema_grafico")
LEVELS = ("investigado", "parcialmente_identificado", "verificado_fisicamente")
MECH_STATUS = ("documentado", "no_identificado", "descartado_restricciones", "verificado_tv_real")
ARCH_ALIASES = {
    "arm": "arm", "armv7": "arm", "armv7-a": "arm", "arm32": "arm", "aarch64": "arm64",
    "arm64": "arm64", "armv8-a": "arm64", "mips": "mips", "mips32": "mips", "mipsel": "mips",
    "x86_64": "x86_64", "x86": "x86", "powerpc": "powerpc", "sh4": "sh4",
}


class CoreError(Exception):
    pass


# ---------------------------------------------------------------- carga

def _read(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _load_dir(base, sub):
    out = {}
    for p in sorted(glob.glob(os.path.join(base, sub, "*.json"))):
        d = _read(p)
        d["_path"] = os.path.relpath(p, ROOT)
        if d.get("id") in out:
            raise CoreError(f"id duplicado {d['id']} en {d['_path']}")
        out[d["id"]] = d
    return out


def load(base: str = DATA) -> dict:
    db = {
        "sources": {s["id"]: s for s in _read(os.path.join(base, "sources.json"))["sources"]},
        "methods": {m["id"]: m for m in _read(os.path.join(base, "methods.json"))["methods"]},
        "editions": _read(os.path.join(base, "editions.json")),
        "criteria": _read(os.path.join(base, "criteria.json")),
        "socs": _load_dir(base, "socs"),
        "families": _load_dir(base, "families"),
        "models": _load_dir(base, "models"),
    }
    db["artifacts"] = _read(ARTIFACTS)["artefactos"] if os.path.exists(ARTIFACTS) else []
    return db


# ---------------------------------------------------------------- validación

def _check_field(errs, where, name, f, sources):
    if not isinstance(f, dict) or "v" not in f:
        errs.append(f"{where}: campo '{name}' debe ser {{'v':..., 'src':[...]}}")
        return
    src = f.get("src") or []
    if f["v"] not in (None, "", []) and not src:
        errs.append(f"{where}: '{name}' tiene valor sin fuente")
    for s in src:
        if s not in sources:
            errs.append(f"{where}: '{name}' cita fuente inexistente '{s}'")


def validate(db: dict) -> list[str]:
    errs = []
    S = db["sources"]
    for sid, s in S.items():
        for k in ("id", "tipo", "url", "consultado", "afirma"):
            if not s.get(k):
                errs.append(f"fuente {sid}: falta {k}")
        if s.get("tipo") not in SOURCE_KINDS:
            errs.append(f"fuente {sid}: tipo inválido {s.get('tipo')}")
        if s.get("tipo") == "prueba_tv_real" and not s.get("registro"):
            errs.append(f"fuente {sid}: una prueba en TV real exige 'registro' (ruta del log/foto)")
    for mid, m in db["methods"].items():
        if not isinstance(m.get("cambio_permanente"), bool):
            errs.append(f"método {mid}: 'cambio_permanente' debe ser booleano")
    for cid, c in db["socs"].items():
        for k in ("vendor", "nombre", "familia"):
            if not c.get(k):
                errs.append(f"{c['_path']}: falta {k}")
        if c.get("familia") not in db["families"]:
            errs.append(f"{c['_path']}: familia inexistente {c.get('familia')}")
        for k, f in c.get("campos", {}).items():
            _check_field(errs, c["_path"], k, f, S)
    for fid, fam in db["families"].items():
        for k, f in fam.get("campos", {}).items():
            _check_field(errs, fam["_path"], k, f, S)
        for mech in fam.get("mecanismos", []):
            if mech.get("metodo") not in db["methods"]:
                errs.append(f"{fam['_path']}: método inexistente {mech.get('metodo')}")
            if mech.get("estado") not in MECH_STATUS:
                errs.append(f"{fam['_path']}: estado de mecanismo inválido {mech.get('estado')}")
            if mech.get("estado") in ("documentado", "descartado_restricciones") and not mech.get("src"):
                errs.append(f"{fam['_path']}: mecanismo {mech.get('metodo')} '{mech.get('estado')}' sin fuente")
            if mech.get("estado") == "verificado_tv_real" and not any(
                    S.get(s, {}).get("tipo") == "prueba_tv_real" for s in mech.get("src", [])):
                errs.append(f"{fam['_path']}: 'verificado_tv_real' exige una fuente prueba_tv_real")
            for s in mech.get("src", []):
                if s not in S:
                    errs.append(f"{fam['_path']}: fuente inexistente {s}")
    for mid, m in db["models"].items():
        p = m["_path"]
        if not re.fullmatch(r"[a-z0-9][a-z0-9._-]+", mid):
            errs.append(f"{p}: id inválido")
        if "nivel" in m:
            errs.append(f"{p}: 'nivel' no se escribe a mano; se deriva de la evidencia")
        if m.get("familia") and m["familia"] not in db["families"]:
            errs.append(f"{p}: familia inexistente {m['familia']}")
        if m.get("soc") and m["soc"] not in db["socs"]:
            errs.append(f"{p}: soc inexistente {m['soc']}")
        if (m.get("soc") or m.get("familia")) and not m.get("vinculo_src"):
            errs.append(f"{p}: el vínculo modelo→SoC/familia necesita 'vinculo_src' (fuente que lo afirme)")
        for s in m.get("vinculo_src", []):
            if s not in S:
                errs.append(f"{p}: vinculo_src cita fuente inexistente {s}")
        if not isinstance(m.get("smart"), dict):
            errs.append(f"{p}: falta 'smart' {{'v': true|false|null, 'src': [...]}}")
        else:
            _check_field(errs, p, "smart", m["smart"], S)
        campos = m.get("campos", {})
        for k in MODEL_FIELDS:
            if k not in campos:
                errs.append(f"{p}: falta el campo '{k}' (usar {{'v': null, 'src': []}} si es desconocido)")
        for k, f in campos.items():
            if k not in MODEL_FIELDS:
                errs.append(f"{p}: campo desconocido '{k}'")
            _check_field(errs, p, k, f, S)
        for s in m.get("evidencia", []):
            if s not in S:
                errs.append(f"{p}: evidencia cita fuente inexistente {s}")
        if not (m.get("evidencia") or any((f or {}).get("src") for f in campos.values())):
            errs.append(f"{p}: el modelo no cita ninguna fuente")
    return errs


# ---------------------------------------------------------------- resolución

def _val(f):
    return None if not f else f.get("v")


def classify(db: dict, model: dict) -> tuple[str, str]:
    """Nivel de validación derivado (sección 10: investigados / parcialmente / físicamente)."""
    S = db["sources"]
    cited = set(model.get("evidencia", []))
    for f in model.get("campos", {}).values():
        cited.update(f.get("src") or [])
    if any(S[s]["tipo"] == "prueba_tv_real" for s in cited if s in S):
        return "verificado_fisicamente", "existe al menos una prueba en un televisor real registrada"
    hw = [k for k in HW_FIELDS if _val(model["campos"].get(k)) not in (None, "", [])]
    if model.get("soc") and model.get("vinculo_src"):
        hw.append("soc (vínculo con fuente)")
    if hw:
        return "parcialmente_identificado", "hardware con fuente: " + ", ".join(hw)
    return "investigado", "solo datos comerciales o de firmware; hardware sin identificar"


def _inherit(db, model):
    """Combina modelo → SoC → familia. El valor del modelo siempre gana. Cada dato heredado
    se marca con su origen para que nadie lo confunda con un dato medido en ese modelo."""
    soc = db["socs"].get(model.get("soc") or "")
    fam = db["families"].get(model.get("familia") or (soc or {}).get("familia") or "")
    out = {}
    for k in MODEL_FIELDS:
        f = model["campos"].get(k) or {"v": None, "src": []}
        if _val(f) not in (None, "", []):
            out[k] = {"v": f["v"], "src": f.get("src", []), "origen": "modelo"}
            continue
        for layer, name in ((soc, "soc"), (fam, "familia")):
            lf = (layer or {}).get("campos", {}).get(k)
            if _val(lf) not in (None, "", []):
                out[k] = {"v": lf["v"], "src": lf.get("src", []) + model.get("vinculo_src", []),
                          "origen": f"heredado de {name} {layer['id']}"}
                break
        else:
            out[k] = {"v": None, "src": [], "origen": "desconocido"}
    return out, soc, fam


def boot_assessment(db, fam) -> dict:
    """Estado de la vía de ejecución desde USB para una familia.
    Distingue incompatibilidad demostrada de compatibilidad desconocida (sección 13)."""
    if not fam:
        return {"estado": "desconocida", "motivo": "familia de hardware sin identificar", "vias": []}
    vias = []
    for mech in fam.get("mecanismos", []):
        meth = db["methods"][mech["metodo"]]
        vias.append({"metodo": mech["metodo"], "nombre": meth["nombre"], "estado": mech["estado"],
                     "cambio_permanente": meth["cambio_permanente"], "src": mech.get("src", []),
                     "nota": mech.get("nota")})
    usable = [v for v in vias if v["estado"] in ("documentado", "verificado_tv_real")
              and not v["cambio_permanente"] and meth_exec(db, v["metodo"])]
    verified = [v for v in usable if v["estado"] == "verificado_tv_real"]
    if verified:
        return {"estado": "verificada", "motivo": "vía no permanente probada en TV real", "vias": vias}
    if usable:
        return {"estado": "documentada_sin_probar", "motivo": "vía no permanente documentada; falta prueba física", "vias": vias}
    if fam.get("incompatibilidad_demostrada"):
        return {"estado": "incompatibilidad_demostrada", "motivo": fam["incompatibilidad_demostrada"], "vias": vias}
    return {"estado": "desconocida",
            "motivo": "no hay vía no permanente documentada; no es incompatibilidad demostrada", "vias": vias}


def meth_exec(db, mid):
    return db["methods"][mid].get("ejecuta_codigo", False)


def resolve(db: dict, model_id: str) -> dict:
    m = db["models"].get(model_id)
    if not m:
        raise CoreError(f"modelo desconocido: {model_id}")
    campos, soc, fam = _inherit(db, m)
    nivel, motivo = classify(db, m)
    return {
        "id": m["id"], "smart": m["smart"], "campos": campos,
        "soc": soc["id"] if soc else None, "familia": fam["id"] if fam else None,
        "nivel_validacion": nivel, "motivo_nivel": motivo,
        "arranque": boot_assessment(db, fam),
        "lineas_investigacion": m.get("lineas_investigacion", []) + (fam or {}).get("lineas_investigacion", []),
        "evidencia": sorted(set(m.get("evidencia", [])) | {s for f in campos.values() for s in f["src"]}),
        "notas": m.get("notas"),
    }


# ---------------------------------------------------------------- perfiles para Installer y OS

def norm_arch(a):
    if not a:
        return None
    return ARCH_ALIASES.get(str(a).strip().lower().split()[0], None)


def choose_edition(db, arch, ram_mb) -> dict:
    """Elige edición según parámetros de diseño de editions.json. Los umbrales son decisiones
    internas de USBTV, provisionales, y se declaran así en la salida."""
    E = db["editions"]
    if arch is None or ram_mb is None:
        return {"edicion": None, "motivo": "faltan arquitectura o RAM con fuente; no se puede elegir edición",
                "base": E["nota"]}
    for ed in E["ediciones"]:  # ordenadas de mayor a menor exigencia
        if arch in ed["arquitecturas"] and ram_mb >= ed["ram_min_mb"]:
            return {"edicion": ed["id"], "motivo": f"{arch}, {ram_mb} MB ≥ {ed['ram_min_mb']} MB", "base": E["nota"]}
    return {"edicion": None, "motivo": f"{arch} con {ram_mb} MB no alcanza ninguna edición definida", "base": E["nota"]}


def os_profile(db, model_id) -> dict:
    r = resolve(db, model_id)
    arch = norm_arch(r["campos"]["arquitectura"]["v"])
    ram = r["campos"]["ram_mb"]["v"]
    ram = ram if isinstance(ram, int) else None
    imgs = [a for a in db["artifacts"] if arch and norm_arch(a.get("arquitectura")) == arch
            and str(a.get("tipo", "")).startswith("img")]
    return {
        "modelo": r["id"], "nivel_validacion": r["nivel_validacion"],
        "arquitectura": arch, "arquitectura_origen": r["campos"]["arquitectura"]["origen"],
        "ram_mb": ram, "kernel": r["campos"]["kernel_compatible"],
        "controladores": r["campos"]["controladores"], "edicion": choose_edition(db, arch, ram),
        "imagenes_misma_arquitectura": [{"id": a["id"], "plataforma": a.get("plataforma"),
                                          "validacion": a.get("validacion")} for a in imgs],
        "aviso": ("Una imagen de la misma arquitectura NO arranca por eso en el TV: además hace falta "
                  "una vía de ejecución, kernel con los controladores del SoC y salida de video."),
    }


def installer_profile(db, model_id) -> dict:
    """Qué debe escribir USBTV Installer en el pendrive para este modelo.
    Nunca devuelve una imagen de arranque si no hay vía verificada o documentada."""
    r = resolve(db, model_id)
    boot = r["arranque"]
    osp = os_profile(db, model_id)
    if boot["estado"] == "verificada" and osp["imagenes_misma_arquitectura"]:
        modo, contenido = "arranque_usbtv_os", ["imagen USBTV OS", "manifiesto firmado", "recuperación"]
    elif boot["estado"] == "documentada_sin_probar" and osp["imagenes_misma_arquitectura"]:
        modo, contenido = "experimental", ["imagen USBTV OS (EXPERIMENTAL, no probada en este TV)",
                                           "manifiesto firmado", "recuperación", "kit de caracterización"]
    else:
        modo, contenido = "caracterizacion", ["kit de caracterización USB (core/research/probe_kit.py)"]
    return {
        "modelo": r["id"], "modo": modo, "contenido": contenido,
        "nivel_validacion": r["nivel_validacion"], "arranque": boot["estado"],
        "motivo": boot["motivo"],
        "sistema_archivos": r["campos"]["procedimiento_instalacion"]["v"] or "FAT32 (recomendación general; sin fuente específica para este modelo)",
        "recuperacion": r["campos"]["procedimiento_recuperacion"],
        "advertencia": None if modo == "arranque_usbtv_os" else
        "Este pendrive NO convierte el TV en Smart TV: no hay una vía de arranque probada para este modelo.",
    }


# ---------------------------------------------------------------- búsqueda, candidatos, indicadores

def _norm(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def match(db, marca, modelo):
    """Devuelve el perfil más específico. Coincidencia exacta del modelo, luego patrones
    (regex en 'patrones') declarados por cada perfil."""
    nm, nb = _norm(modelo), _norm(marca)
    best = []
    for m in db["models"].values():
        if _norm(_val(m["campos"]["marca"])) != nb:
            continue
        if _norm(_val(m["campos"]["modelo"])) == nm:
            return m["id"], "exacta"
        for pat in m.get("patrones", []):
            if re.fullmatch(pat, nm):
                best.append(m["id"])
    if best:
        return best[0], "patrón"
    return None, "sin coincidencia"


def candidates(db) -> list[dict]:
    C = db["criteria"]
    out = []
    for mid in db["models"]:
        r = resolve(db, mid)
        if r["smart"].get("v") is not False:  # el objetivo son TV no Smart con evidencia
            continue
        pts, det = 0, []
        for c in C["criterios"]:
            ok = _criterion(db, r, c["id"])
            det.append({"id": c["id"], "cumple": ok, "puntos": c["puntos"] if ok else 0, "texto": c["texto"]})
            pts += c["puntos"] if ok else 0
        out.append({"modelo": mid, "puntos": pts, "nivel": r["nivel_validacion"],
                    "arranque": r["arranque"]["estado"], "criterios": det})
    return sorted(out, key=lambda x: (-x["puntos"], x["modelo"]))


def _criterion(db, r, cid):
    c, S = r["campos"], db["sources"]
    if cid == "codigo_fuente_por_modelo":
        return any(S[s]["tipo"] == "codigo_fuente_publicado" and r["id"] in S[s].get("modelos", [])
                   for s in r["evidencia"] if s in S)
    if cid == "arquitectura_con_fuente":
        return c["arquitectura"]["v"] is not None
    if cid == "kernel_publico_familia":
        return c["kernel_compatible"]["v"] is not None
    if cid == "via_no_permanente":
        return r["arranque"]["estado"] in ("documentada_sin_probar", "verificada")
    if cid == "red_integrada":
        v = (c["conectividad"]["v"] or "").lower()
        if v.startswith("ninguna"):
            return False
        return "ethernet" in v or "wi-fi" in v or "wifi" in v
    if cid == "ram_conocida":
        return isinstance(c["ram_mb"]["v"], int)
    if cid == "usb_reproduce_video":
        f = c["controlador_usb"]
        return "video" in str(f["v"] or "").lower() and any(
            S[s]["tipo"] == "documentacion_oficial" for s in f["src"] if s in S)
    raise CoreError(f"criterio sin implementar: {cid}")


def indicators(db) -> dict:
    res = [resolve(db, m) for m in db["models"]]
    lvl = {k: 0 for k in LEVELS}
    for r in res:
        lvl[r["nivel_validacion"]] += 1
    mech_ident = {(f["id"], x["metodo"]) for f in db["families"].values() for x in f.get("mecanismos", [])
                  if x["estado"] in ("documentado", "verificado_tv_real", "descartado_restricciones")}
    mech_ver = {(f["id"], x["metodo"]) for f in db["families"].values() for x in f.get("mecanismos", [])
                if x["estado"] == "verificado_tv_real"}
    archs = {norm_arch(_val(s["campos"].get("arquitectura"))) for s in db["socs"].values()} - {None}
    return {
        "tipo": "desarrollo/investigación (no son pruebas en hardware)",
        "fabricantes_investigados": len({_val(m["campos"]["marca"]) for m in db["models"].values()}),
        "modelos_por_nivel": lvl,
        "familias_hardware": len(db["families"]),
        "soc_documentados": len(db["socs"]),
        "arquitecturas_en_soc_documentados": sorted(archs),
        "mecanismos_identificados_familia": len(mech_ident),
        "mecanismos_verificados_tv_real": len(mech_ver),
        "modelos_con_via_documentada": sum(r["arranque"]["estado"] in ("documentada_sin_probar", "verificada") for r in res),
        "fuentes": len(db["sources"]),
        "nota": "Sin porcentaje global: no existe una metodología verificable para calcularlo (sección 23).",
    }


def export(db, path):
    idx = {
        "formato": 1,
        "indicadores": indicators(db),
        "modelos": {m: {"perfil": resolve(db, m), "instalador": installer_profile(db, m), "os": os_profile(db, m)}
                    for m in sorted(db["models"])},
        "familias": {k: {x: v for x, v in f.items() if x != "_path"} for k, f in db["families"].items()},
        "socs": {k: {x: v for x, v in s.items() if x != "_path"} for k, s in db["socs"].items()},
        "fuentes": db["sources"],
        "candidatos": candidates(db),
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(idx, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    return idx


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--datos", default=DATA)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validar")
    for c in ("perfil", "instalador", "os"):
        sub.add_parser(c).add_argument("modelo")
    b = sub.add_parser("buscar"); b.add_argument("marca"); b.add_argument("modelo")
    sub.add_parser("candidatos"); sub.add_parser("indicadores")
    sub.add_parser("exportar").add_argument("ruta")
    a = ap.parse_args(argv)
    db = load(a.datos)
    pr = lambda x: print(json.dumps(x, ensure_ascii=False, indent=1))
    if a.cmd == "validar":
        errs = validate(db)
        for e in errs:
            print("ERROR", e)
        print(f"{len(db['models'])} modelos, {len(db['families'])} familias, {len(db['socs'])} SoC, "
              f"{len(db['sources'])} fuentes: {'OK' if not errs else str(len(errs)) + ' errores'}")
        return 1 if errs else 0
    errs = validate(db)
    if errs:
        print("\n".join(errs), file=sys.stderr)
        return 1
    if a.cmd == "perfil": pr(resolve(db, a.modelo))
    elif a.cmd == "instalador": pr(installer_profile(db, a.modelo))
    elif a.cmd == "os": pr(os_profile(db, a.modelo))
    elif a.cmd == "buscar": pr(dict(zip(("modelo", "coincidencia"), match(db, a.marca, a.modelo))))
    elif a.cmd == "candidatos": pr(candidates(db))
    elif a.cmd == "indicadores": pr(indicators(db))
    elif a.cmd == "exportar": export(db, a.ruta); print(a.ruta)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except CoreError as e:
        print(f"error: {e}", file=sys.stderr)
        sys.exit(2)
