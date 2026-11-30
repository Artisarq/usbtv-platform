#!/usr/bin/env python3
"""USBTV Research: kit de caracterización USB para televisores (sección 8 de la directriz).

Genera una carpeta para copiar a un pendrive y medir, SIN modificar nada en el TV, qué
acepta su puerto USB y su reproductor: contenedores, códecs, resoluciones, sistemas de
archivos y, sobre todo, el límite real de lectura (tasa de bits sostenida).

Cómo se separa "límite del USB" de "límite del decodificador":
  - Serie A (tasa-480p): video 480p con tasa creciente. A 480p cualquier decodificador
    sobra; si se corta al subir la tasa, el cuello es la lectura USB/sistema de archivos.
  - Serie B (tasa-1080p): mismas tasas a 1080p. Si A pasa y B falla, el cuello es el
    decodificador, no el USB.
  Referencia: USB 1.1 full speed = 12 Mbit/s de señal; USB 2.0 high speed = 480 Mbit/s.
  La tasa útil real es menor y es justamente lo que el kit mide.

Cada video muestra en pantalla su nombre y parámetros. El resultado se anota en
FICHA.md (o ficha.json) y se registra en USBTV Core como fuente 'prueba_tv_real' con el
archivo de la ficha como 'registro'. Mientras no exista esa ficha, nada de esto es una
prueba física.

Uso:
  probe_kit.py SALIDA [--segundos 20] [--rapido]
Requiere ffmpeg (con libx264; libx265 y libvpx son opcionales).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/Library/Fonts/Arial Unicode.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
]
TASAS_MBPS = (2, 5, 8, 12, 20, 30, 40)


def _font():
    for f in FONT_CANDIDATES:
        if os.path.exists(f):
            return f
    return None


def _encoders():
    out = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True).stdout
    return {line.split()[1] for line in out.splitlines()[10:] if len(line.split()) > 1}


def _src(w, h, secs, label, font):
    v = f"testsrc2=size={w}x{h}:rate=25:duration={secs}"
    if font:
        txt = label.replace(":", r"\:").replace("'", "")
        v += (f",drawtext=fontfile={font}:text='{txt}':fontcolor=white:fontsize={max(18, h // 18)}"
              f":box=1:boxcolor=black@0.6:x=20:y=20,drawtext=fontfile={font}:text='%{{pts\\:hms}}'"
              f":fontcolor=yellow:fontsize={max(18, h // 18)}:box=1:boxcolor=black@0.6:x=20:y=h-th-20")
    return ["-f", "lavfi", "-i", v, "-f", "lavfi", "-i", f"sine=frequency=440:duration={secs}"]


def _run(cmd):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *cmd], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"ffmpeg falló: {' '.join(cmd)}\n{r.stderr[-800:]}")


def plan(secs: int, rapido: bool, enc: set[str]) -> list[dict]:
    """Lista de archivos a generar. Pura (sin ffmpeg) para poder probarla."""
    p = []
    s_corto = max(2, secs // 4)
    # 1. contenedores (mismo H.264 480p + AAC)
    for ext in ("mp4", "mkv", "avi", "ts", "mov"):
        p.append({"dir": "01-contenedores", "nombre": f"h264-480p.{ext}", "w": 854, "h": 480, "seg": s_corto,
                  "v": ["-c:v", "libx264", "-profile:v", "main", "-pix_fmt", "yuv420p", "-b:v", "1500k"],
                  "a": ["-c:a", "aac", "-b:a", "128k"], "mide": f"¿Abre el contenedor {ext}?"})
    # 2. códecs
    codecs = [
        ("h264-baseline.mp4", ["-c:v", "libx264", "-profile:v", "baseline", "-pix_fmt", "yuv420p", "-b:v", "1500k"], "libx264"),
        ("h264-high.mp4", ["-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-b:v", "1500k"], "libx264"),
        ("mpeg2.mpg", ["-c:v", "mpeg2video", "-b:v", "3000k"], "mpeg2video"),
        ("mpeg4-part2.avi", ["-c:v", "mpeg4", "-vtag", "XVID", "-b:v", "1500k"], "mpeg4"),
        ("hevc-main.mp4", ["-c:v", "libx265", "-tag:v", "hvc1", "-pix_fmt", "yuv420p", "-b:v", "1500k", "-x265-params", "log-level=error"], "libx265"),
        ("vp8.webm", ["-c:v", "libvpx", "-b:v", "1500k"], "libvpx"),
    ]
    for nombre, v, need in codecs:
        if need not in enc:
            continue
        a = ["-c:a", "libopus"] if nombre.endswith(".webm") else (["-c:a", "mp2"] if nombre.endswith(".mpg") else ["-c:a", "aac"])
        p.append({"dir": "02-codecs", "nombre": nombre, "w": 854, "h": 480, "seg": s_corto, "v": v, "a": a,
                  "mide": f"¿Decodifica {nombre.split('.')[0]}?"})
    for nombre, a in (("audio-mp3.mp4", ["-c:a", "libmp3lame"]), ("audio-ac3.mkv", ["-c:a", "ac3"])):
        p.append({"dir": "02-codecs", "nombre": nombre, "w": 854, "h": 480, "seg": s_corto,
                  "v": ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-b:v", "1000k"], "a": a, "mide": "¿Suena el audio?"})
    # 3. resoluciones
    for w, h in ((854, 480), (1280, 720), (1920, 1080)):
        p.append({"dir": "03-resoluciones", "nombre": f"h264-{h}p.mp4", "w": w, "h": h, "seg": s_corto,
                  "v": ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-b:v", "4000k"], "a": ["-c:a", "aac"],
                  "mide": f"¿Reproduce {h}p sin saltos?"})
    # 4. tasa de bits: serie A (480p, aísla el USB) y B (1080p, suma el decodificador)
    tasas = TASAS_MBPS[:3] if rapido else TASAS_MBPS
    for serie, (w, h) in (("A-480p", (854, 480)), ("B-1080p", (1920, 1080))):
        for t in tasas:
            k = f"{t}M"
            p.append({"dir": f"04-tasa-{serie}", "nombre": f"tasa-{t:02d}mbps-{h}p.ts", "w": w, "h": h, "seg": secs,
                      "v": ["-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-x264-params", "nal-hrd=cbr",
                            "-b:v", k, "-minrate", k, "-maxrate", k, "-bufsize", f"{t // 2 or 1}M"],
                      "a": ["-c:a", "aac", "-b:a", "128k"], "tasa_mbps": t,
                      "mide": f"¿Reproduce {t} Mbit/s sostenidos a {h}p sin cortes? (anotar el segundo del primer corte)"})
    return p


def build(out: str, secs: int = 20, rapido: bool = False) -> dict:
    if not shutil.which("ffmpeg"):
        raise SystemExit("falta ffmpeg")
    enc = _encoders()
    if "libx264" not in enc:
        raise SystemExit("ffmpeg sin libx264")
    font = _font()
    root = os.path.join(out, "USBTV-SONDA")
    os.makedirs(root, exist_ok=True)
    items = plan(secs, rapido, enc)
    for it in items:
        d = os.path.join(root, it["dir"])
        os.makedirs(d, exist_ok=True)
        label = f"USBTV {it['dir']}/{it['nombre']}"
        _run([*_src(it["w"], it["h"], it["seg"], label, font), *it["v"], *it["a"], "-shortest",
              os.path.join(d, it["nombre"])])
    # 5. sistema de archivos: nombres largos, Unicode y carpetas profundas
    fs = os.path.join(root, "05-sistema-archivos")
    deep = os.path.join(fs, *[f"nivel{i}" for i in range(1, 9)])
    os.makedirs(deep, exist_ok=True)
    base = os.path.join(root, "01-contenedores", "h264-480p.mp4")
    names = [os.path.join(fs, "nombre-de-archivo-muy-largo-para-probar-el-limite-de-caracteres-del-televisor-usbtv-sonda-0123456789.mp4"),
             os.path.join(fs, "ñandú-canción-é.mp4"), os.path.join(deep, "profundo-8-niveles.mp4")]
    for n in names:
        shutil.copyfile(base, n)
    # 6. fotos
    ph = os.path.join(root, "06-fotos")
    os.makedirs(ph, exist_ok=True)
    for w, h, ext in ((1920, 1080, "jpg"), (4000, 3000, "jpg"), (1920, 1080, "png")):
        _run(["-f", "lavfi", "-i", f"testsrc2=size={w}x{h}", "-frames:v", "1", os.path.join(ph, f"foto-{w}x{h}.{ext}")])
    manifest = _manifest(root, items, font)
    _ficha(root, manifest)
    return manifest


def _manifest(root, items, font):
    files = []
    for dp, _, fns in os.walk(root):
        for fn in sorted(fns):
            p = os.path.join(dp, fn)
            if fn in ("manifest.json", "FICHA.md", "ficha.json"):
                continue
            h = hashlib.sha256(open(p, "rb").read()).hexdigest()
            files.append({"ruta": os.path.relpath(p, root), "bytes": os.path.getsize(p), "sha256": h})
    mide = {f"{i['dir']}/{i['nombre']}": i["mide"] for i in items}
    for f in files:
        f["mide"] = mide.get(f["ruta"].replace(os.sep, "/"))
    files.sort(key=lambda f: f["ruta"])
    m = {"kit": "USBTV-SONDA", "formato": 1, "texto_en_pantalla": bool(font),
         "advertencia": "Generado en computador. Solo cuenta como prueba física cuando alguien completa ficha.json con un TV real.",
         "archivos": files}
    with open(os.path.join(root, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(m, f, ensure_ascii=False, indent=1)
    return m


def _ficha(root, m):
    rows = [f for f in m["archivos"] if f["mide"] or f["ruta"].startswith(("05-", "06-"))]
    ficha = {"tv": {"marca": None, "modelo": None, "version_firmware": None, "fecha": None, "formato_pendrive": None,
                    "pendrive_usb": None},
             "resultados": [{"archivo": f["ruta"], "resultado": None, "primer_corte_seg": None, "nota": None} for f in rows],
             "valores_resultado": ["reproduce", "entrecortado", "sin_audio", "sin_video", "no_aparece", "error"]}
    with open(os.path.join(root, "ficha.json"), "w", encoding="utf-8") as f:
        json.dump(ficha, f, ensure_ascii=False, indent=1)
    lines = ["# Ficha de caracterización USB (USBTV-SONDA)", "",
             "1. Formatee el pendrive en FAT32 y copie la carpeta USBTV-SONDA completa.",
             "2. Conéctelo al TV, abra el reproductor USB del televisor y pruebe cada archivo.",
             "3. Anote el resultado: reproduce / entrecortado / sin_audio / sin_video / no_aparece / error.",
             "4. En las series 04-tasa anote el segundo del primer corte (el reloj amarillo de la esquina).",
             "5. Repita con el pendrive en exFAT y NTFS si el TV los acepta.", "",
             "Este kit no modifica el TV: solo reproduce archivos.", "",
             "| Archivo | Qué mide | Resultado | Primer corte (s) |", "|---|---|---|---|"]
    for f in rows:
        lines.append(f"| {f['ruta']} | {f['mide'] or 'nombre/ruta/foto'} |  |  |")
    with open(os.path.join(root, "FICHA.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def interpretar(ficha: dict) -> dict:
    """Deduce los límites a partir de una ficha completada. Pura, para usarla en Core."""
    res = {r["archivo"].replace(os.sep, "/"): r for r in ficha["resultados"]}
    def max_ok(serie):
        ok = [int(re.search(r"tasa-(\d+)mbps", k).group(1)) for k, r in res.items()
              if k.startswith(f"04-tasa-{serie}") and r["resultado"] == "reproduce"]
        return max(ok) if ok else None
    a, b = max_ok("A-480p"), max_ok("B-1080p")
    if a is None:
        cuello = "desconocido (la serie A no tiene resultados positivos)"
    elif b is not None and b >= a:
        cuello = "USB/sistema de archivos (ambas series topan en la misma tasa)"
    else:
        cuello = "decodificador (480p soporta más tasa que 1080p)"
    return {"tasa_max_480p_mbps": a, "tasa_max_1080p_mbps": b, "cuello_probable": cuello,
            "contenedores_ok": sorted(k.split("/")[-1] for k, r in res.items()
                                      if k.startswith("01-") and r["resultado"] == "reproduce"),
            "codecs_ok": sorted(k.split("/")[-1] for k, r in res.items()
                                if k.startswith("02-") and r["resultado"] == "reproduce")}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("salida")
    ap.add_argument("--segundos", type=int, default=20)
    ap.add_argument("--rapido", action="store_true", help="menos tasas (para pruebas automáticas)")
    ap.add_argument("--interpretar", metavar="FICHA_JSON", help="no genera: interpreta una ficha completada")
    a = ap.parse_args(argv)
    if a.interpretar:
        print(json.dumps(interpretar(json.load(open(a.interpretar, encoding="utf-8"))), ensure_ascii=False, indent=1))
        return 0
    m = build(a.salida, a.segundos, a.rapido)
    total = sum(f["bytes"] for f in m["archivos"])
    print(f"{len(m['archivos'])} archivos, {total / 1e6:.1f} MB en {os.path.join(a.salida, 'USBTV-SONDA')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
