#!/usr/bin/env python3
"""ReSmart Channel Guardian - agente local y determinista de mantenimiento de listas IPTV.

Para cada canal de las fuentes configuradas:
  1. Comprueba la URL (DNS + HTTP/HTTPS con validacion de certificado).
  2. Si es HLS, analiza la lista (variantes, resoluciones, cifrado/DRM, en vivo).
  3. Comprueba REPRODUCCION REAL decodificando unos segundos con ffmpeg y contando
     fotogramas de video y muestras de audio decodificados (no basta con que responda HTTP).
  4. Registra tiempos, errores y resolucion, y escribe:
       - informe JSON con el detalle de cada canal,
       - lista M3U solo con canales que reprodujeron ('ultima lista funcional'),
     conservando la lista funcional anterior si la nueva ejecucion queda vacia o muy por debajo.

Proteccion de servidores: concurrencia limitada, intervalo minimo por host, reintentos con espera
exponencial acotada y cache condicional de las listas. No usa ningun servicio de IA ni de pago.

Uso:
  guardian.py run --config guardian.json --out DIR [--decode-seconds 6] [--workers 3]
  guardian.py run --m3u lista.m3u --out DIR       (fuente local)
  guardian.py loop --config guardian.json --out DIR --every-minutes 360
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime as dt
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
from urllib.parse import urlsplit

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "iptv-engine"))

from resmart_iptv import hls  # noqa: E402
from resmart_iptv.library import Library  # noqa: E402
from resmart_iptv.m3u import to_m3u  # noqa: E402
from resmart_iptv.net import HostRateLimiter, fetch  # noqa: E402

FFMPEG = shutil.which("ffmpeg")


def now_iso():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def dns_check(url: str) -> tuple[bool, str, float]:
    host = urlsplit(url).hostname or ""
    t0 = time.monotonic()
    try:
        socket.getaddrinfo(host, None)
        return True, "", (time.monotonic() - t0) * 1000
    except socket.gaierror as e:
        return False, f"dns:{e}", (time.monotonic() - t0) * 1000


def decode_check(url: str, seconds: float, timeout: float) -> dict:
    """Decodifica 'seconds' segundos y cuenta fotogramas/muestras. Requiere ffmpeg."""
    if not FFMPEG:
        return {"decode": "sin_ffmpeg"}
    cmd = [FFMPEG, "-hide_banner", "-nostdin", "-loglevel", "error", "-rw_timeout", str(int(timeout * 1e6)),
           "-t", str(seconds), "-i", url, "-map", "0:v:0?", "-map", "0:a:0?",
           "-f", "null", "-", "-progress", "pipe:1", "-stats_period", "1"]
    t0 = time.monotonic()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout + seconds + 10)
    except subprocess.TimeoutExpired:
        return {"decode": "timeout", "decode_ms": round((time.monotonic() - t0) * 1000)}
    out = p.stdout
    frames = [int(x) for x in re.findall(r"^frame=(\d+)", out, re.M)]
    out_time = re.findall(r"^out_time_us=(\d+)", out, re.M)
    res = {"decode_ms": round((time.monotonic() - t0) * 1000), "rc": p.returncode,
           "video_frames": frames[-1] if frames else 0,
           "decoded_us": int(out_time[-1]) if out_time and out_time[-1].isdigit() else 0,
           "stderr": p.stderr.strip()[-400:]}
    # ffprobe-lite: streams presentes
    probe = subprocess.run([FFMPEG, "-hide_banner", "-nostdin", "-t", "0.5", "-i", url, "-f", "null", "-"],
                           capture_output=True, text=True, timeout=timeout + 10) if p.returncode == 0 else None
    streams = probe.stderr if probe else ""
    vm = re.search(r"Stream #\S+.*Video: (\w+).*?, (\d{2,5})x(\d{2,5})", streams)
    am = re.search(r"Stream #\S+.*Audio: (\w+)", streams)
    res["video_codec"] = vm.group(1) if vm else ""
    res["resolution"] = f"{vm.group(2)}x{vm.group(3)}" if vm else ""
    res["audio_codec"] = am.group(1) if am else ""
    has_v = res["video_frames"] > 0
    has_a = bool(am) and res["decoded_us"] > 0
    if p.returncode == 0 and (has_v or has_a):
        res["decode"] = "ok" if (has_v and (has_a or not am)) else ("solo_audio" if has_a else "solo_video")
    else:
        res["decode"] = "fallo"
    return res


def check_channel(ch, opts, limiter) -> dict:
    r = {"name": ch.name, "url": ch.url, "group": ch.group, "category": ch.category, "checked": now_iso()}
    ok, err, ms = dns_check(ch.url)
    r["dns_ms"] = round(ms)
    if not ok:
        r.update(status="caido", error=err)
        return r
    attempt, backoff = 0, 1.0
    while True:
        attempt += 1
        f = fetch(ch.url, max_bytes=2 * 1024 * 1024, timeout=opts.timeout, limiter=limiter)
        if not f.error or attempt >= opts.retries or f.status in (401, 403, 404, 410, 451):
            break
        time.sleep(min(backoff, 8.0))
        backoff *= 2
    r.update(http=f.status, connect_ms=round(f.elapsed_ms), attempts=attempt)
    if f.error:
        r.update(status="caido" if f.status in (404, 410) else "error", error=f.error)
        return r
    play_url = ch.url
    body_head = f.body[:7].decode("latin-1", "replace")
    if body_head.startswith("#EXTM3U"):
        info = hls.parse(f.body.decode("utf-8", "replace"), f.final_url)
        r["hls"] = {"kind": info.kind, "variants": [v.resolution or str(v.bandwidth) for v in info.variants],
                    "live": info.live, "encryption": info.encryption, "drm": info.drm, "errors": info.errors}
        if info.drm:
            r.update(status="protegido_drm", error="contenido protegido: ReSmart no evade DRM")
            return r
        if info.kind == "invalido" or info.errors:
            r.update(status="error", error="hls_invalido:" + ";".join(info.errors))
            return r
        v = hls.pick_variant(info, opts.max_height) if info.kind == "master" else None
        if v:
            play_url = v.uri
            r["variant"] = v.resolution or str(v.bandwidth)
    if opts.decode_seconds > 0:
        d = decode_check(play_url, opts.decode_seconds, opts.timeout)
        r["decode"] = d
        if d.get("decode") == "sin_ffmpeg":
            r["status"] = "responde_sin_verificar_reproduccion"
        elif d.get("decode") in ("ok", "solo_audio", "solo_video"):
            r["status"] = "funcional" if d["decode"] == "ok" else d["decode"]
        else:
            r.update(status="no_reproduce", error=d.get("stderr", "")[-200:])
    else:
        r["status"] = "responde_sin_verificar_reproduccion"
    return r


def run_once(cfg: dict, out_dir: str, opts) -> dict:
    os.makedirs(out_dir, exist_ok=True)
    lib = Library(os.path.join(out_dir, "datos"))
    rep = lib.import_sources(cfg["sources"], min_age_s=opts.min_list_age)
    channels = lib.channels[: opts.max_channels]
    limiter = HostRateLimiter(opts.host_interval)
    t0 = time.monotonic()
    results = []
    with cf.ThreadPoolExecutor(max_workers=opts.workers) as ex:
        futs = {ex.submit(check_channel, c, opts, limiter): c for c in channels}
        for fu in cf.as_completed(futs):
            try:
                results.append(fu.result())
            except Exception as e:  # nunca abortar la ejecucion completa por un canal
                c = futs[fu]
                results.append({"name": c.name, "url": c.url, "status": "error_interno", "error": repr(e)})
    results.sort(key=lambda x: x["name"].lower())
    ok_urls = {x["url"] for x in results if x["status"] in ("funcional", "solo_audio")}
    good = [c for c in channels if c.url in ok_urls]
    summary = {}
    for x in results:
        summary[x["status"]] = summary.get(x["status"], 0) + 1
    report = {"ejecucion": now_iso(), "duracion_s": round(time.monotonic() - t0, 1),
              "ffmpeg": FFMPEG or "no disponible", "fuentes": rep, "resumen": summary,
              "canales_revisados": len(results), "canales_funcionales": len(good), "canales": results}
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    with open(os.path.join(out_dir, f"informe-{stamp}.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    # ultima lista funcional: no se reemplaza por una mucho peor (posible caida de red local)
    last = os.path.join(out_dir, "ultima_lista_funcional.m3u")
    prev_n = 0
    if os.path.exists(last):
        with open(last, encoding="utf-8") as f:
            prev_n = sum(1 for l in f if l.startswith("#EXTINF"))
    if good and (prev_n == 0 or len(good) >= prev_n * 0.5):
        with open(last + ".tmp", "w", encoding="utf-8") as f:
            f.write(to_m3u(good))
        os.replace(last + ".tmp", last)
        report["lista_funcional"] = "actualizada"
    else:
        report["lista_funcional"] = f"conservada (anterior={prev_n}, nueva={len(good)})"
    return report


def main(argv=None):
    ap = argparse.ArgumentParser(description="ReSmart Channel Guardian")
    ap.add_argument("cmd", choices=["run", "loop"])
    ap.add_argument("--config")
    ap.add_argument("--m3u", action="append", default=[])
    ap.add_argument("--url", action="append", default=[])
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--retries", type=int, default=3)
    ap.add_argument("--timeout", type=float, default=10.0)
    ap.add_argument("--decode-seconds", type=float, default=6.0)
    ap.add_argument("--max-height", type=int, default=1080)
    ap.add_argument("--max-channels", type=int, default=300)
    ap.add_argument("--host-interval", type=float, default=1.0, help="segundos minimos entre peticiones al mismo host")
    ap.add_argument("--min-list-age", type=float, default=3600, help="no volver a descargar una lista antes de N segundos")
    ap.add_argument("--every-minutes", type=float, default=360)
    a = ap.parse_args(argv)
    a.workers = max(1, min(a.workers, 8))
    a.every_minutes = max(30.0, a.every_minutes)
    cfg = {"sources": []}
    if a.config:
        with open(a.config, encoding="utf-8") as f:
            cfg = json.load(f)
    cfg["sources"] += [{"name": os.path.basename(p), "file": p} for p in a.m3u]
    cfg["sources"] += [{"name": u, "url": u} for u in a.url]
    if not cfg["sources"]:
        ap.error("sin fuentes")
    while True:
        rep = run_once(cfg, a.out, a)
        print(json.dumps({k: rep[k] for k in ("ejecucion", "duracion_s", "resumen", "canales_funcionales", "lista_funcional")},
                         ensure_ascii=False))
        if a.cmd == "run":
            return 0
        time.sleep(a.every_minutes * 60)


if __name__ == "__main__":
    sys.exit(main())
