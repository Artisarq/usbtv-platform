#!/usr/bin/env python3
"""ReSmart Compatibility Engine.

Mantiene la base de datos de plataformas, modelos y evidencia, y DERIVA el estado de
compatibilidad a partir de la evidencia registrada. Solo usa la biblioteca estandar.

Estados (seccion 8 del documento maestro):
  compatible_verificado        - al menos una prueba_tv_real con resultado 'exito' y sin conflictos con las restricciones
  compatible_parcial           - al menos una prueba_tv_real con resultado 'parcial'
  compatibilidad_experimental  - mecanismo documentado que apoya la ejecucion, sin prueba en TV real
  incompatible_restricciones   - el unico mecanismo conocido viola una restriccion de la seccion 3
  pendiente_investigacion      - todo lo demas

Uso:
  engine.py init [--db RUTA]                       crea la base y carga seed.json
  engine.py list [--estado E] [--fabricante F]
  engine.py show ID
  engine.py match FABRICANTE MODELO               busca el registro que corresponde a un TV
  engine.py add-evidence ID KIND RESULT "afirmacion" [--url U] [--quote Q]
  engine.py export RUTA.json                      exporta para el USB Creator
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import re
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DB = os.path.join(HERE, "resmart_compat.db")
SCHEMA = os.path.join(HERE, "schema.sql")
SEED = os.path.join(HERE, "seed.json")

STATES = (
    "compatible_verificado",
    "compatible_parcial",
    "compatibilidad_experimental",
    "pendiente_investigacion",
    "incompatible_restricciones",
)
DOC_KINDS = {"documentacion_oficial", "fuente_secundaria", "comunidad"}
TEST_KINDS = {"prueba_simulada", "prueba_emulada", "prueba_hardware_equivalente", "prueba_tv_real"}

MODEL_FIELDS = (
    "id", "manufacturer", "model", "is_family", "year_from", "year_to", "region", "board_revision",
    "platform_id", "processor", "architecture", "firmware", "bootloader", "memory_mb", "connectivity",
    "exec_mechanism", "app_format", "drivers", "risk_level", "restriction_conflicts", "notes", "last_review",
)
PLATFORM_FIELDS = (
    "id", "vendor", "family", "architecture", "cpu", "frequency_mhz", "ram_mb", "flash_mb", "os",
    "bootloader", "usb_controller", "display", "audio", "decoders", "gpu", "network", "interfaces",
    "external_exec", "limitations", "documentation", "notes", "last_review",
)
EVIDENCE_FIELDS = ("model_id", "platform_id", "kind", "result", "claim", "url", "quote", "license", "retrieved")


def connect(path: str = DEFAULT_DB) -> sqlite3.Connection:
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


def init_db(path: str = DEFAULT_DB, seed_path: str | None = SEED) -> sqlite3.Connection:
    if os.path.exists(path):
        os.remove(path)
    con = connect(path)
    with open(SCHEMA, encoding="utf-8") as f:
        con.executescript(f.read())
    if seed_path:
        load_seed(con, seed_path)
    return con


def _insert(con, table, fields, row):
    unknown = set(row) - set(fields)
    if unknown:
        raise ValueError(f"campos desconocidos en {table}: {sorted(unknown)}")
    cols = [k for k in fields if k in row]
    con.execute(
        f"INSERT INTO {table} ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})",
        [row[c] for c in cols],
    )


def load_seed(con: sqlite3.Connection, seed_path: str) -> None:
    with open(seed_path, encoding="utf-8") as f:
        data = json.load(f)
    for p in data.get("platforms", []):
        _insert(con, "platform", PLATFORM_FIELDS, p)
    for m in data.get("models", []):
        ev = m.pop("evidence", [])
        _insert(con, "tv_model", MODEL_FIELDS, m)
        for e in ev:
            e = dict(e, model_id=m["id"])
            _insert(con, "evidence", EVIDENCE_FIELDS, e)
    for e in data.get("platform_evidence", []):
        _insert(con, "evidence", EVIDENCE_FIELDS, e)
    con.commit()


def derive_state(model: dict, evidence: list[dict]) -> tuple[str, str]:
    """Devuelve (estado, motivo). Funcion pura para poder probarla."""
    real = [e for e in evidence if e["kind"] == "prueba_tv_real"]
    conflicts = (model.get("restriction_conflicts") or "").strip()
    if any(e["result"] == "exito" for e in real):
        if conflicts:
            return "incompatible_restricciones", f"funciona en TV real pero viola: {conflicts}"
        return "compatible_verificado", "prueba en TV real con resultado exito"
    if any(e["result"] == "parcial" for e in real):
        return "compatible_parcial", "prueba en TV real con resultado parcial"
    if conflicts and (model.get("exec_mechanism") or "ninguno") != "ninguno":
        return "incompatible_restricciones", f"el mecanismo conocido viola: {conflicts}"
    docs_support = [e for e in evidence if e["kind"] in DOC_KINDS and e["result"] == "apoya"]
    docs_against = [e for e in evidence if e["kind"] in DOC_KINDS and e["result"] == "contradice"]
    if docs_support and (model.get("exec_mechanism") or "ninguno") != "ninguno":
        why = f"{len(docs_support)} fuente(s) documentan el mecanismo; sin prueba en TV real"
        if docs_against:
            why += f"; {len(docs_against)} fuente(s) lo contradicen"
        return "compatibilidad_experimental", why
    return "pendiente_investigacion", "sin evidencia suficiente de un mecanismo de ejecucion autorizado"


def model_with_state(con, model_id: str) -> dict | None:
    row = con.execute("SELECT * FROM tv_model WHERE id = ?", (model_id,)).fetchone()
    if not row:
        return None
    m = dict(row)
    ev = [dict(r) for r in con.execute("SELECT * FROM evidence WHERE model_id = ? ORDER BY id", (model_id,))]
    m["evidence"] = ev
    m["state"], m["state_reason"] = derive_state(m, ev)
    return m


def all_models(con) -> list[dict]:
    ids = [r[0] for r in con.execute("SELECT id FROM tv_model ORDER BY manufacturer, model")]
    return [model_with_state(con, i) for i in ids]


def _norm(s: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", (s or "").upper())


def match(con, manufacturer: str, model: str) -> list[dict]:
    """Busca registros para un fabricante/modelo. Los patrones de familia usan expresiones regulares
    guardadas en notes con el prefijo 'patron:'; si no hay patron, solo coincide por fabricante y se
    marca como coincidencia debil (el usuario debe confirmar)."""
    out = []
    mm = _norm(model)
    for m in all_models(con):
        if _norm(m["manufacturer"]) != _norm(manufacturer):
            continue
        if _norm(m["model"]) == mm and not m["is_family"]:
            out.append(dict(m, match="exacta"))
            continue
        pat = None
        for part in (m.get("notes") or "").split(";"):
            part = part.strip()
            if part.startswith("patron:"):
                pat = part[len("patron:"):].strip()
        if pat and mm and re.fullmatch(pat, mm):
            out.append(dict(m, match="patron_familia"))
        elif m["is_family"]:
            out.append(dict(m, match="debil_solo_fabricante"))
    rank = {"exacta": 0, "patron_familia": 1, "debil_solo_fabricante": 2}
    out.sort(key=lambda x: rank[x["match"]])
    return out


def add_evidence(con, model_id, kind, result, claim, url=None, quote=None):
    if not con.execute("SELECT 1 FROM tv_model WHERE id=?", (model_id,)).fetchone():
        raise KeyError(model_id)
    con.execute(
        "INSERT INTO evidence (model_id, kind, result, claim, url, quote, retrieved) VALUES (?,?,?,?,?,?,?)",
        (model_id, kind, result, claim, url, quote, _dt.date.today().isoformat()),
    )
    con.commit()


def export(con, path: str) -> dict:
    data = {
        "generated": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
        "states": list(STATES),
        "platforms": [dict(r) for r in con.execute("SELECT * FROM platform ORDER BY id")],
        "models": all_models(con),
    }
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)
    return data


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="ReSmart Compatibility Engine")
    ap.add_argument("--db", default=DEFAULT_DB)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    pl = sub.add_parser("list"); pl.add_argument("--estado"); pl.add_argument("--fabricante")
    ps = sub.add_parser("show"); ps.add_argument("id")
    pm = sub.add_parser("match"); pm.add_argument("fabricante"); pm.add_argument("modelo")
    pe = sub.add_parser("add-evidence")
    pe.add_argument("id"); pe.add_argument("kind"); pe.add_argument("result"); pe.add_argument("claim")
    pe.add_argument("--url"); pe.add_argument("--quote")
    px = sub.add_parser("export"); px.add_argument("path")
    a = ap.parse_args(argv)

    if a.cmd == "init":
        con = init_db(a.db)
        n = con.execute("SELECT COUNT(*) FROM tv_model").fetchone()[0]
        print(f"base creada en {a.db} con {n} registros")
        return 0
    con = connect(a.db)
    if a.cmd == "list":
        for m in all_models(con):
            if a.estado and m["state"] != a.estado:
                continue
            if a.fabricante and _norm(m["manufacturer"]) != _norm(a.fabricante):
                continue
            print(f"{m['state']:<28} {m['manufacturer']:<10} {m['model']:<40} [{m['id']}]")
    elif a.cmd == "show":
        m = model_with_state(con, a.id)
        if not m:
            print("no existe", file=sys.stderr); return 1
        print(json.dumps(m, ensure_ascii=False, indent=1))
    elif a.cmd == "match":
        res = match(con, a.fabricante, a.modelo)
        if not res:
            print("sin registros: el modelo queda como pendiente_investigacion")
        for m in res:
            print(f"{m['match']:<22} {m['state']:<28} {m['id']}  ({m['state_reason']})")
    elif a.cmd == "add-evidence":
        add_evidence(con, a.id, a.kind, a.result, a.claim, a.url, a.quote)
        m = model_with_state(con, a.id)
        print(f"estado actual: {m['state']} ({m['state_reason']})")
    elif a.cmd == "export":
        d = export(con, a.path)
        print(f"exportados {len(d['models'])} modelos a {a.path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
