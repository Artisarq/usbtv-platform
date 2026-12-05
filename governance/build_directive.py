#!/usr/bin/env python3
"""Genera USBTV_MASTER_DIRECTIVE.md y governance/TRAZABILIDAD.md.

Fuentes (texto literal del propietario): governance/fuentes/*.txt, indice.json,
breves.json y requisitos_protegidos.json. El texto de las directivas no se
reescribe: solo se agregan anotaciones entre ⟦ ⟧ donde la enmienda E01 cambia
o acota una cláusula anterior.

Uso: python3 governance/build_directive.py [--check]
  --check  falla si los archivos generados no coinciden con lo versionado.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GOV = ROOT / "governance"
FUENTES = GOV / "fuentes"
OUT = ROOT / "USBTV_MASTER_DIRECTIVE.md"
OUT_TRAZ = GOV / "TRAZABILIDAD.md"

LINEA_BASE = "LB-2026-12-04"

# Cláusulas que piden autorización o confirmación. Se usan aquí para anotar y
# en scripts/audit_governance.py para comprobar que ninguna quede sin anotar.
PATRONES_AUTORIZACION = [
    r"sin autorizaci[oó]n (expresa|expl[ií]cita|espec[ií]fica)",
    r"autorizaci[oó]n correspondiente",
    r"autorizaci[oó]n expl[ií]cita y acceso",
    r"existe autorizaci[oó]n",
    r"no tomes decisiones que me afectan",
    r"confirmaci[oó]n expl[ií]cita",
    r"solicitar confirmaci[oó]n antes",
    r"con autorizaci[oó]n del propietario",
    r"autorizaci[oó]n de publicaci[oó]n",
]
# Si la cláusula trata de un límite que la enmienda mantiene (punto 11), se
# marca como compatible; si no, queda enmendada por la autorización general.
LIMITES_PUNTO_11 = re.compile(
    r"firmware|irreversib|formate|clave|seguridad|destructiv|contratar", re.I)

ORDINARIAS = re.compile(r"publica|despliegue|DNS", re.I)

SMARTV = re.compile(r"https?://smarTV\.usbtv\.win|smarTV\.usbtv\.win", re.I)


def secciones(texto):
    """Devuelve (indice_linea, numero, titulo) de las secciones de primer nivel."""
    out, ultimo = [], 0
    for i, ln in enumerate(texto.split("\n")):
        m = re.match(r"^(\d{1,2})\.\s+(.+)$", ln.strip())
        if (m and int(m.group(1)) == ultimo + 1
                and not m.group(2).rstrip().endswith(".")
                and len(m.group(2)) < 110):
            ultimo += 1
            out.append((i, ultimo, m.group(2).strip()))
    return out


def anotar(linea, did):
    notas = []
    if SMARTV.search(linea) and did == "D14":
        notas.append("registro histórico: origen del cambio a app.usbtv.win (E01§3, R051)")
    elif SMARTV.search(linea):
        linea = SMARTV.sub(lambda m: m.group(0).replace("smarTV", "app").replace("smartv", "app"), linea)
        notas.append("E01§3: decía smarTV.usbtv.win; la plataforma funcional oficial es app.usbtv.win (R051)")
    for p in PATRONES_AUTORIZACION:
        if re.search(p, linea, re.I):
            if LIMITES_PUNTO_11.search(linea) and ORDINARIAS.search(linea):
                notas.append("E01§7 y §11: enmendado en lo que es actividad ordinaria (publicar, desplegar, DNS); se mantiene el límite sobre lo demás (costos, operaciones destructivas, credenciales, seguridad)")
            elif LIMITES_PUNTO_11.search(linea):
                notas.append("E01§11: límite vigente, compatible con la autorización general")
            else:
                notas.append("E01§7: enmendado; actividad ordinaria autorizada de forma general (R054, R055). Persisten los límites de E01§11")
            break
    if did == "D12" and re.search(r"versi[oó]n 0\.4\.1 como el siguiente lanzamiento", linea):
        notas.append("E01§4: la 0.4.1 se conserva como antecedente histórico; la versión inicial oficial es USBTV 1.0 Alpha, id técnico 1.0.0-alpha.1 (R052, R060)")
    if notas:
        linea = linea.rstrip() + " ⟦" + " · ".join(notas) + "⟧"
    return linea


def escapar(ln):
    # Evita que líneas literales se interpreten como encabezados o HTML.
    if ln.startswith("#"):
        ln = "\\" + ln
    return ln.replace("<", "&lt;")


def cuerpo(did, texto, contador, mapa, anotaciones=True):
    lineas = texto.rstrip("\n").split("\n")
    secs = {i: (n, t) for i, n, t in secciones(texto)}
    out = []
    for i, ln in enumerate(lineas):
        if i in secs:
            n, t = secs[i]
            contador[0] += 1
            sid = f"S{contador[0]:03d}"
            mapa.append({"seccion": sid, "ref": f"{did}§{n}", "titulo": t})
            out.append(f"\n#### {sid} · {did} §{n}. {escapar(t)}\n")
            continue
        ln = anotar(ln, did) if anotaciones else ln
        out.append(escapar(ln) + "  " if ln.strip() else "")
    return "\n".join(out)


def tabla_requisitos(req):
    filas = ["| ID | Requisito | Estado | Pruebas | Secciones |", "|---|---|---|---|---|"]
    filas.append(f"| R001–R050 | Requisitos protegidos anteriores (texto original no localizado) | {req['r001_r050']['estado']} | — | — |")
    for r in req["requisitos"]:
        filas.append(f"| {r['id']} | {r['requisito']} | {r['estado']} | {', '.join(r['pruebas'])} | {', '.join(r['secciones'])} |")
    return "\n".join(filas)


INVARIANTES = [
    ("USB 1.0 como objetivo de investigación", "D02§8, D11§8, D12§9"),
    ("Android AOSP personalizado", "E01§2, D11§5, D12§4"),
    ("Pendrive USB convencional", "D11§1, D12§2"),
    ("Procesamiento con el hardware original del TV", "D11§6, D12§2, E01§19"),
    ("Prioridad de televisores no Smart", "D11§1, D11§13, B05"),
    ("Misión ambiental (residuos, economía circular, reutilización)", "D01§3, D11§16, E01§17"),
    ("UI UX Pro Max y Avoid AI Design", "D10, D13§4, D13§5"),
    ("USBTV Guardian", "D01§7, D02§10, D11§14, D12§17"),
    ("Aplicaciones complementarias (Tizen, webOS, Android TV)", "D11§17, D12§3"),
    ("Presupuesto adicional USD 0", "E01§2, D02§21, D11§24, D12§20, D13§23"),
    ("Dominio funcional oficial app.usbtv.win", "E01§2, E01§3, D14"),
    ("Versión inicial oficial USBTV 1.0 Alpha", "E01§2, E01§4, E01§16"),
    ("Sin sustitutos HDMI, Raspberry Pi, TV Box o Chromecast", "D03§4, D11§26, D12§2"),
]

HOJA_RUTA = [
    ("USBTV 1.0 Alpha", "1.0.0-alpha.1", "Primera distribución oficial de Android personalizado."),
    ("USBTV 1.1 Alpha", "1.1.0-alpha.N", "Optimización y estabilidad."),
    ("USBTV 1.2 Alpha", "1.2.0-alpha.N", "Adaptación de arquitecturas y hardware."),
    ("USBTV 1.3 Alpha", "1.3.0-alpha.N", "Lanzadores y mecanismos de arranque candidatos."),
    ("USBTV 1.4 Alpha", "1.4.0-alpha.N", "Objetivo de primera ejecución física desde USB."),
    ("USBTV 1.5 Alpha", "1.5.0-alpha.N", "Controladores y multimedia."),
    ("USBTV 1.6 Alpha", "1.6.0-alpha.N", "Aplicaciones y conectividad."),
    ("USBTV 1.7 Alpha", "1.7.0-alpha.N", "Instalación y recuperación."),
    ("USBTV 1.8 Alpha", "1.8.0-alpha.N", "Integración y optimización general."),
    ("USBTV 1.9 Beta", "1.9.0-beta.N", "Validación integral de hardware compatible."),
    ("USBTV 2.0 Stable", "2.0.0", "Primera distribución estable certificada."),
]


def construir():
    indice = json.loads((FUENTES / "indice.json").read_text())["directivas"]
    breves = json.loads((FUENTES / "breves.json").read_text())["instrucciones"]
    req = json.loads((GOV / "requisitos_protegidos.json").read_text())
    previas = [d for d in indice if d["id"].startswith("D")]
    enmienda = next(d for d in indice if d["id"] == "E01")

    contador, mapa = [0], []
    e_txt = (FUENTES / "E01.txt").read_text()
    e_md = cuerpo("E01", e_txt, contador, mapa, anotaciones=False)
    d_md = []
    for d in previas:
        txt = (FUENTES / f"{d['id']}.txt").read_text()
        d_md.append(f"\n### {d['id']} · {d['titulo']}\n\nFecha: {d['fecha_utc']} · Mensaje del propietario `{d['mensaje']}` · Fuente literal: `{d['archivo']}`\n")
        d_md.append(cuerpo(d["id"], txt, contador, mapa))
    n_prev = sum(1 for m in mapa if not m["ref"].startswith("E01"))
    n_e = sum(1 for m in mapa if m["ref"].startswith("E01"))

    p = []
    p.append(f"""# USBTV_MASTER_DIRECTIVE

**USBTV — Un USB. Una segunda vida.**

Línea base oficial: **{LINEA_BASE}** (Enmienda constitucional del 2026-12-04, E01).
Documento generado por `governance/build_directive.py` desde el texto literal de las directivas del propietario. No editar a mano: editar las fuentes o las anotaciones y regenerar.

## Parte 0. Alcance y forma de leer este documento

1. Este es el único documento maestro del proyecto. Reúne la enmienda E01 y todas las directivas textuales anteriores del propietario ({len(previas)} directivas, D01 a D{len(previas):02d}, más {len(breves)} instrucciones breves B01 a B{len(breves):02d}).
2. Precedencia: E01 prevalece sobre todo lo anterior. Entre directivas anteriores prevalece la más reciente en lo que se contradigan. Todo requisito anterior que E01 no modifica expresamente sigue vigente (E01§1).
3. El texto de cada directiva se conserva literal. Donde E01 cambia o acota una cláusula, la línea lleva una anotación entre ⟦ ⟧. Así se mantiene la trazabilidad histórica sin dejar instrucciones contradictorias vigentes.
4. Las secciones llevan un identificador global S001, S002… en orden de aparición. Este documento tiene {n_e + n_prev} secciones: {n_e} de la enmienda y {n_prev} de las directivas anteriores.
5. **Sobre las "100 secciones" y R001–R050.** E01 se refiere a un USBTV_MASTER_DIRECTIVE.md previo de 100 secciones con 50 requisitos protegidos, 58 entregables, 12 líneas de desarrollo, 12 puertas de calidad y 112 capturas competitivas. Ese archivo no se encontró en la carpeta maestra del Mac, en ninguna rama del repositorio ni en los archivos del proyecto, y ninguna directiva del chat contiene esas listas (detalle en `evidence/governance/busqueda-directiva-original.md`). No se reconstruyen de memoria para no inventar su contenido. Cuando el propietario entregue ese archivo, sus secciones se incorporan literalmente en la Parte 6 y se vuelve a ejecutar la auditoría.

## Parte 1. Identificación oficial del proyecto (E01§2)

| Campo | Valor |
|---|---|
| Proyecto | USBTV / ReSmartUSB |
| Portal institucional | https://usbtv.win |
| Plataforma funcional | https://app.usbtv.win |
| Repositorio | https://github.com/Artisarq/usbtv-platform |
| Versión inicial oficial del sistema operativo | USBTV 1.0 Alpha (id técnico `1.0.0-alpha.1`) |
| Base tecnológica | Android AOSP personalizado específicamente para USBTV |
| Presupuesto adicional autorizado | USD 0 |
| Eslogan | Un USB. Una segunda vida. |
| Botón "Instalar USBTV" del portal | dirige a https://app.usbtv.win |

Versiones anteriores conservadas como antecedentes históricos, experimentales y de investigación: 0.1.0, 0.2.0, 0.3.0, 0.4.0 y 0.4.1 (E01§4, R060).

## Parte 2. Enmienda constitucional E01 (texto íntegro y vigente)

Fecha: {enmienda['fecha_utc']} · Mensaje del propietario `{enmienda['mensaje']}` · Fuente literal: `{enmienda['archivo']}`
{"".join(chr(10) + f"Reenviada el {x['fecha_utc']} (`{x['mensaje']}`): {x['resultado']}." for x in enmienda.get('reenvios', []))}
""")
    p.append(e_md)
    p.append(f"""

## Parte 3. Requisitos protegidos

Detalle completo (criterios de aceptación, pruebas, evidencias y responsables) en `governance/requisitos_protegidos.json` y la matriz en `governance/TRAZABILIDAD.md`. Ningún requisito puede pasar a Aprobado, Publicado o Verificado en producción con alguna de sus pruebas en rojo (R062).

{tabla_requisitos(req)}

### Parte 3b. Invariantes protegidos que la auditoría comprueba (E01§14)

| Invariante | Secciones fuente |
|---|---|
""" + "\n".join(f"| {a} | {b} |" for a, b in INVARIANTES) + """

## Parte 4. Hoja de ruta oficial (E01§5)

| Versión pública | Id técnico (SemVer) | Objetivo |
|---|---|---|
""" + "\n".join(f"| {a} | `{b}` | {c} |" for a, b, c in HOJA_RUTA) + f"""

Ninguna versión se declara terminada sin superar sus criterios de aceptación. El número de versión nunca sustituye la evidencia técnica. Si USBTV 1.0 Alpha solo se valida en laboratorio, se publica como "USBTV 1.0 Alpha — Edición de laboratorio" (E01§16).

## Parte 5. Estados de trabajo (E01§13)

{chr(10).join('- ' + e for e in req['estados_validos'])}

Una tarea conserva su estado real. Las simulaciones y la emulación nunca cuentan como evidencia de funcionamiento físico.

## Parte 6. Directivas anteriores vigentes (texto literal con anotaciones de E01)
""")
    p.extend(d_md)
    p.append("\n### Instrucciones breves del propietario\n")
    for b in breves:
        p.append(f"- **{b['id']}** ({b['fecha_utc']}, `{b['mensaje']}`): {escapar(anotar(b['texto'], b['id'])).replace(chr(10), ' / ')}")
    p.append(f"""

## Parte 7. Registro de línea base

| Línea base | Fecha | Cambio | Fuente |
|---|---|---|---|
| {LINEA_BASE} | 2026-12-04 (reconfirmada 2026-12-05) | Enmienda constitucional E01 incorporada; consolidación de D01–D{len(previas):02d} y B01–B{len(breves):02d} en un único documento; R051–R062 agregados; smarTV.usbtv.win reemplazado por app.usbtv.win; versión inicial USBTV 1.0 Alpha | `governance/fuentes/E01.txt` |

Copia independiente bajo control del propietario: carpeta maestra USBTV del Mac (`USBTV_MASTER_DIRECTIVE.md` y `governance/`).
""")
    directiva = "\n".join(p).rstrip() + "\n"
    directiva = re.sub(r"\n{3,}", "\n\n", directiva)

    # Matriz de trazabilidad
    t = [f"# Matriz de trazabilidad — {LINEA_BASE}", "",
         "Generada por `governance/build_directive.py`. Pruebas G01–G16: `scripts/audit_governance.py`; último resultado en `evidence/governance/auditoria-ultima.json`.", "",
         "| Requisito | Secciones (directiva) | Criterios de aceptación | Pruebas | Evidencia | Responsable | Estado |",
         "|---|---|---|---|---|---|---|"]
    ref2s = {m["ref"]: m["seccion"] for m in mapa}
    for r in req["requisitos"]:
        secs = ", ".join(f"{s} ({ref2s[s]})" if s in ref2s else s for s in r["secciones"])
        crit = "<br>".join(f"{i+1}. {c}" for i, c in enumerate(r["criterios_aceptacion"]))
        t.append(f"| {r['id']} {r['requisito']} | {secs} | {crit} | {', '.join(r['pruebas'])} | {', '.join(r['evidencia'])} | {r['responsable']} | {r['estado']} |")
    t += ["", f"R001–R050: {req['r001_r050']['estado']}. {req['r001_r050']['detalle']}", "",
          "## Mapa de secciones", "", "| Sección | Referencia | Título |", "|---|---|---|"]
    t += [f"| {m['seccion']} | {m['ref']} | {m['titulo']} |" for m in mapa]
    traz = "\n".join(t) + "\n"
    return directiva, traz, mapa


def main():
    directiva, traz, mapa = construir()
    (GOV / "secciones.json").write_text(json.dumps(mapa, ensure_ascii=False, indent=1) + "\n") if "--check" not in sys.argv else None
    if "--check" in sys.argv:
        ok = OUT.exists() and OUT.read_text() == directiva and OUT_TRAZ.read_text() == traz
        print("directiva al día" if ok else "directiva desactualizada: ejecutar governance/build_directive.py")
        sys.exit(0 if ok else 1)
    OUT.write_text(directiva)
    OUT_TRAZ.write_text(traz)
    print(f"{OUT.name}: {len(mapa)} secciones, {len(directiva)} bytes")


if __name__ == "__main__":
    main()
