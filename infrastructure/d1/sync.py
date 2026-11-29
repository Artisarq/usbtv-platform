#!/usr/bin/env python3
"""Genera el SQL que sincroniza D1 con las fuentes versionadas del repositorio (GitHub = fuente de verdad).

Tablas proyectadas (se reemplazan completas en cada sync): manufacturers, chipsets, board_revisions, television_models,
compatibility_results, firmware_licenses, firmware_versions, firmware_sources, execution_methods, platform_adapters,
research_tasks, releases, release_artifacts, test_runs, system_incidents, channel_sources.
Tablas de solo agregar (nunca se borran aqui): tv_reports, agent_runs, channel_checks, deployment_history, channels.

  sync.py --out seed.sql        # luego: wrangler d1 execute usbtv --file seed.sql [--local|--remote]
Imprime un resumen con el numero de filas por tabla para verificar despues contra D1."""
import argparse, json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "firmware-registry", "tools"))
import registry  # noqa: E402

STATE_MAP = {"compatible_verificado": "fisica_verificada", "compatible_parcial": "parcial", "compatibilidad_experimental": "experimental",
             "pendiente_investigacion": "investigacion_insuficiente", "incompatible_restricciones": "incompatible_restricciones"}


def q(v):
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "1" if v else "0"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, (list, dict)):
        v = json.dumps(v, ensure_ascii=False)
    return "'" + str(v).replace("'", "''") + "'"


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-") or "desconocido"


def ins(table, rows):
    out = []
    for r in rows:
        cols = list(r)
        out.append(f"INSERT OR REPLACE INTO {table} ({', '.join(cols)}) VALUES ({', '.join(q(r[c]) for c in cols)});")
    return out


def construir():
    T = {k: [] for k in ["manufacturers", "chipsets", "board_revisions", "television_models", "compatibility_results", "firmware_licenses",
                         "firmware_versions", "firmware_sources", "execution_methods", "platform_adapters", "research_tasks", "releases",
                         "release_artifacts", "test_runs", "system_incidents", "channel_sources"]}
    mfr = {}
    def m(name):
        if name and slug(name) not in mfr:
            mfr[slug(name)] = {"id": slug(name), "name": name}
        return slug(name)
    compat = json.load(open(os.path.join(ROOT, "compatibility", "compat.json")))
    for p in compat["platforms"]:
        T["chipsets"].append({"id": p["id"], "vendor": p["vendor"], "family": p.get("family"), "model": None, "architecture": p.get("architecture"),
                              "cpu": p.get("cpu"), "ram_mb": p.get("ram_mb"), "notes": p.get("notes"), "last_review": p["last_review"]})
    for x in compat["models"]:
        T["television_models"].append({"id": x["id"], "manufacturer_id": m(x["manufacturer"]), "model": x["model"], "is_family": bool(x["is_family"]),
            "year_from": x.get("year_from"), "year_to": x.get("year_to"), "region": x.get("region"), "board_revision_id": None,
            "chipset_id": x.get("platform_id"), "architecture": x.get("architecture"), "ram_mb": x.get("memory_mb"), "smart": None, "usb": None,
            "network": x.get("connectivity"), "media_formats": None, "research_status": "concluida_con_fuentes" if x.get("evidence") else "pendiente",
            "compatibility_level": STATE_MAP.get(x["state"], "investigacion_insuficiente"), "notes": x.get("notes"), "last_review": x["last_review"]})
        for e in x.get("evidence", []):
            T["compatibility_results"].append({"model_id": x["id"], "method_id": None, "adapter_id": None, "evidence_kind": e["kind"],
                "result": e["result"], "claim": e["claim"], "url": e.get("url"), "recorded": e["retrieved"]})
    reg = registry.cargar()
    errs = registry.validar(reg)
    if errs:
        raise SystemExit("registro de firmware invalido:\n" + "\n".join(errs))
    for c in reg["chipsets"]:
        T["chipsets"].append({"id": c["id"], "vendor": c["vendor"], "family": c.get("family"), "model": c.get("model"),
                              "architecture": c.get("architecture"), "cpu": c.get("cpu"), "ram_mb": None, "notes": c.get("notes"), "last_review": c.get("last_review")})
    for x in reg["models"]:
        board = None
        if x.get("board"):
            board = f"{slug(x['manufacturer'])}-{slug(x['board'])}"
            T["board_revisions"].append({"id": board, "manufacturer_id": m(x["manufacturer"]), "code": x["board"], "chipset_id": x.get("chipset"), "notes": None})
        T["television_models"].append({"id": x["id"], "manufacturer_id": m(x["manufacturer"]), "model": x["model"], "is_family": x["is_family"],
            "year_from": x.get("year_from"), "year_to": x.get("year_to"), "region": x.get("region"), "board_revision_id": board, "chipset_id": x.get("chipset"),
            "architecture": x.get("architecture"), "ram_mb": x.get("ram_mb"), "smart": x.get("smart"), "usb": x.get("usb"), "network": x.get("network"),
            "media_formats": x.get("media_formats"), "research_status": x["research_status"], "compatibility_level": x["compatibility_level"],
            "notes": x.get("notes"), "last_review": x["last_review"]})
        for s in x["sources"]:
            T["compatibility_results"].append({"model_id": x["id"], "method_id": None, "adapter_id": None, "evidence_kind": s["kind"],
                "result": "informativo", "claim": s["claim"], "url": s["url"], "recorded": s["retrieved"]})
    for lic in reg["licenses"]:
        T["firmware_licenses"].append({"id": lic["id"], "name": lic["name"], "redistribution": lic["redistribution"], "url": lic.get("url")})
    for f in reg["firmware"]:
        for mid in f["model_ids"]:
            fid = f"{f['id']}@{mid}" if len(f["model_ids"]) > 1 else f["id"]
            T["firmware_versions"].append({"id": fid, "model_id": mid, "chipset_id": f.get("chipset"), "version": f["version"], "os": f.get("os"),
                "bootloader_id": None, "file_name": f.get("file_name"), "bytes": f.get("bytes"), "sha256": f.get("sha256"), "published": f.get("published"),
                "researched": f["researched"], "license_id": f.get("license"), "notes": f.get("notes")})
            for s in f["sources"]:
                T["firmware_sources"].append({"firmware_id": fid, "kind": s["kind"], "url": s["url"], "retrieved": s["retrieved"], "http_status": s.get("http_status")})
    for meth in (reg["methods"][0]["methods"] if reg["methods"] else []):
        T["execution_methods"].append({"id": meth["id"], "name": meth["name"], "priority": meth["priority"], "permanent_change": meth["permanent_change"], "description": meth["description"]})
    ad = os.path.join(ROOT, "platform-adapters", "adapters.json")
    if os.path.exists(ad):
        for a in json.load(open(ad))["adapters"]:
            T["platform_adapters"].append({k: a.get(k) for k in ("id", "name", "architecture", "app_format", "load_method", "status", "path", "notes")})
    tq = json.load(open(os.path.join(ROOT, "TASK_QUEUE.json")))
    for t in tq["tareas"]:
        T["research_tasks"].append({"id": t["id"], "component": t["componente"], "objective": t["objetivo"], "status": t["estado"],
            "depends_on": ",".join(t["dependencias"]), "started": None, "last_run": t.get("ultima_ejecucion"), "next_action": t.get("proxima_accion"),
            "block_reason": t.get("motivo_bloqueo"), "acceptance": t.get("criterio_aceptacion"), "result": t.get("evidencia")})
    arts = json.load(open(os.path.join(ROOT, "releases", "artifacts.json")))
    vers = sorted({a["version"] for a in arts["artefactos"]})
    for v in vers:
        T["releases"].append({"id": v, "version": v, "published": None, "notes": None, "url": None})
    for a in arts["artefactos"]:
        urls = [u["url"] for u in a["ubicaciones"] if u["tipo"] == "url"]
        persist = any(u["tipo"] in ("archivo", "partes") for u in a["ubicaciones"])
        T["release_artifacts"].append({"id": a["id"], "release_id": a["version"], "name": a["nombre"], "kind": a["tipo"], "architecture": a.get("arquitectura"),
            "platform": a.get("plataforma"), "bytes": a["bytes"], "sha256": a["sha256"], "signature": (a.get("firma") or {}).get("sig"),
            "validation": a["validacion"], "storage_state": "publicado" if urls else ("almacenado" if persist else "sin_copia_persistente"),
            "download_url": urls[0] if urls else None, "license": a.get("licencia")})
    tr = json.load(open(os.path.join(ROOT, "TEST_RESULTS.json")))
    for r in tr["resultados"]:
        T["test_runs"].append({"suite": r["suite"], "kind": r["tipo"], "result": r["resultado"], "run_at": r["fecha"], "commit_sha": r.get("commit"), "url": r.get("url")})
    bl = json.load(open(os.path.join(ROOT, "BLOCKERS.json")))
    for b in bl["bloqueos"]:
        T["system_incidents"].append({"opened": b["desde"], "closed": b.get("cerrado"), "component": b["tarea"], "severity": "bloqueo",
            "title": f"{b['id']}: {b['operacion']} ({b['recurso']})", "detail": f"{b['mensaje']} | accion: {b['accion']}", "status": b["estado"]})
    cs = os.path.join(ROOT, "channel-guardian", "sources.json")
    if os.path.exists(cs):
        for s in json.load(open(cs))["fuentes"]:
            T["channel_sources"].append({k: s.get(k) for k in ("id", "name", "url", "terms_class", "terms_url", "terms_summary", "allowed_use", "last_review")})
    T["manufacturers"] = list(mfr.values())
    return T


ORDER_DEL = ["compatibility_results", "firmware_sources", "firmware_versions", "television_models", "board_revisions", "chipsets", "manufacturers",
             "firmware_licenses", "execution_methods", "platform_adapters", "research_tasks", "release_artifacts", "releases", "test_runs",
             "system_incidents", "channel_sources"]
ORDER_INS = ["manufacturers", "chipsets", "board_revisions", "television_models", "compatibility_results", "firmware_licenses", "firmware_versions",
             "firmware_sources", "execution_methods", "platform_adapters", "research_tasks", "releases", "release_artifacts", "test_runs",
             "system_incidents", "channel_sources"]


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args(argv)
    T = construir()
    # channels referencia channel_sources: se desvinculan antes de reemplazar las fuentes
    sql = ["PRAGMA defer_foreign_keys = ON;", "UPDATE channels SET source_id = NULL;"] + [f"DELETE FROM {t};" for t in ORDER_DEL]
    for t in ORDER_INS:
        sql += ins(t, T[t])
    with open(a.out, "w", encoding="utf-8") as f:
        f.write("\n".join(sql) + "\n")
    print(json.dumps({t: len(T[t]) for t in ORDER_INS}))


if __name__ == "__main__":
    main()
