"""USBTV Guardian - analisis de calidad de una senal con ffmpeg/ffprobe (gratuitos).

Una sola pasada de ffmpeg decodifica N segundos de video y audio y aplica filtros de medicion:
  - video: fotogramas decodificados, blackdetect (imagen negra), freezedetect (imagen congelada)
  - audio: volumedetect (muestras decodificadas y volumen medio/maximo), silencedetect (silencio)
ffprobe aporta codecs, resolucion, cuadros por segundo, frecuencia de muestreo y canales.

Ademas calcula una huella de imagen (dHash de 64 bits sobre un fotograma reducido a 9x8 en gris)
que el modulo duplicados.py usa para detectar el mismo contenido servido desde URLs distintas.

Nada de esto usa servicios externos ni de pago: solo ffmpeg/ffprobe locales.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import time

FFMPEG = shutil.which("ffmpeg")
FFPROBE = shutil.which("ffprobe")

# Umbrales (documentados en docs/GUARDIAN-CALIDAD.md)
NEGRO_PIX_TH = 0.10        # pixel "negro" si su luminancia esta bajo el 10 % del rango
SILENCIO_DB = -50.0        # audio bajo -50 dBFS se considera silencio
CONGELADO_MIN_S = 2.0      # una imagen identica por 2 s o mas se marca como congelada
PROPORCION_AVISO = 0.9     # si el 90 % de la muestra esta negra/congelada/en silencio, se considera todo el tramo


def _rw_timeout(timeout: float) -> list[str]:
    return ["-rw_timeout", str(int(timeout * 1e6))]


def probe(url: str, timeout: float) -> dict:
    """Streams presentes segun ffprobe. Devuelve {} si ffprobe no esta o falla."""
    if not FFPROBE:
        return {}
    cmd = [FFPROBE, "-v", "error", *_rw_timeout(timeout), "-show_streams", "-show_format", "-of", "json", "-i", url]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout + 15)
        data = json.loads(p.stdout or "{}")
    except (subprocess.TimeoutExpired, json.JSONDecodeError):
        return {}
    out = {"video": None, "audio": None}
    for s in data.get("streams", []):
        t = s.get("codec_type")
        if t == "video" and out["video"] is None and s.get("disposition", {}).get("attached_pic", 0) == 0:
            fr = s.get("avg_frame_rate") or s.get("r_frame_rate") or "0/0"
            try:
                n, d = fr.split("/")
                fps = round(int(n) / int(d), 2) if int(d) else None
            except ValueError:
                fps = None
            out["video"] = {"codec": s.get("codec_name", ""), "ancho": s.get("width"), "alto": s.get("height"),
                            "fps": fps, "perfil": s.get("profile")}
        elif t == "audio" and out["audio"] is None:
            out["audio"] = {"codec": s.get("codec_name", ""), "hz": int(s["sample_rate"]) if s.get("sample_rate") else None,
                            "canales": s.get("channels")}
    return out


def _f(rx: str, txt: str, cast=float, last=True):
    m = re.findall(rx, txt, re.M)
    if not m:
        return None
    try:
        return cast(m[-1] if last else m[0])
    except ValueError:
        return None


def _tramos(txt: str, start_rx: str, end_rx: str, dur_rx: str, total: float) -> float:
    """Suma la duracion de tramos (negro, congelado, silencio). Un tramo sin final dura hasta el fin de la muestra."""
    starts = [float(x) for x in re.findall(start_rx, txt, re.M)]
    durs = [float(x) for x in re.findall(dur_rx, txt, re.M)]
    ends = [float(x) for x in re.findall(end_rx, txt, re.M)]
    acc = sum(durs)
    if len(starts) > len(ends):           # el ultimo tramo llega hasta el final
        acc += max(0.0, total - starts[-1])
    return round(min(acc, total), 2)


def medir(url: str, seconds: float, timeout: float) -> dict:
    """Decodifica 'seconds' segundos y mide imagen y sonido. Requiere ffmpeg."""
    if not FFMPEG:
        return {"decode": "sin_ffmpeg"}
    cmd = [FFMPEG, "-hide_banner", "-nostdin", "-loglevel", "info", *_rw_timeout(timeout), "-t", str(seconds), "-i", url,
           "-map", "0:v:0?", "-map", "0:a:0?",
           "-vf", f"blackdetect=d=0.5:pix_th={NEGRO_PIX_TH},freezedetect=n=-60dB:d={CONGELADO_MIN_S}",
           "-af", f"volumedetect,silencedetect=n={SILENCIO_DB}dB:d=1",
           "-f", "null", "-", "-progress", "pipe:1", "-stats_period", "1"]
    t0 = time.monotonic()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout + seconds + 15)
    except subprocess.TimeoutExpired:
        return {"decode": "timeout", "decode_ms": round((time.monotonic() - t0) * 1000)}
    out, err = p.stdout, p.stderr
    frames = _f(r"^frame=(\d+)", out, int) or 0
    out_us = _f(r"^out_time_us=(\d+)", out, int) or 0
    dur = round(out_us / 1e6, 2)
    # volumedetect imprime un bloque por cada flujo de audio (y uno vacio si no hay audio): se usa el mayor
    n_samples = max([int(x) for x in re.findall(r"n_samples: (\d+)", err)] or [0])
    res = {
        "decode_ms": round((time.monotonic() - t0) * 1000), "rc": p.returncode,
        "segundos_decodificados": dur, "video_frames": frames, "audio_muestras": n_samples,
        "volumen_medio_db": _f(r"mean_volume: (-?[\d.]+|-inf) dB", err) if n_samples else None,
        "volumen_max_db": _f(r"max_volume: (-?[\d.]+|-inf) dB", err) if n_samples else None,
        "negro_s": _tramos(err, r"black_start:([\d.]+)", r"black_end:([\d.]+)", r"black_duration:([\d.]+)", dur) if frames else 0.0,
        "congelado_s": _tramos(err, r"freeze_start: ([\d.]+)", r"freeze_end: ([\d.]+)", r"freeze_duration: ([\d.]+)", dur) if frames else 0.0,
        "silencio_s": _tramos(err, r"silence_start: (-?[\d.]+)", r"silence_end: ([\d.]+)", r"silence_duration: ([\d.]+)", dur) if n_samples else 0.0,
        "stderr": "\n".join(l for l in err.splitlines() if "rror" in l or "nvalid" in l)[-400:],
    }
    return res


def huella(url: str, timeout: float, fotograma: int = 25) -> dict:
    """dHash de 64 bits de un fotograma (por defecto el n.o 25, ~1 s) reducido a 9x8 en gris.
    'plano' indica que la imagen es casi uniforme (negra, gris, un color): su huella no sirve para comparar."""
    if not FFMPEG:
        return {}
    cmd = [FFMPEG, "-hide_banner", "-nostdin", "-loglevel", "error", *_rw_timeout(timeout), "-t", "8", "-i", url,
           "-map", "0:v:0", "-vf", f"select=gte(n\\,{fotograma}),scale=9:8:flags=area,format=gray",
           "-frames:v", "1", "-f", "rawvideo", "-"]
    try:
        p = subprocess.run(cmd, capture_output=True, timeout=timeout + 20)
    except subprocess.TimeoutExpired:
        return {}
    px = p.stdout
    if len(px) != 72:
        return {}
    bits = 0
    for y in range(8):
        for x in range(8):
            bits = (bits << 1) | (1 if px[y * 9 + x] > px[y * 9 + x + 1] else 0)
    lo, hi = min(px), max(px)
    return {"dhash": f"{bits:016x}", "plano": (hi - lo) < 12}


def hamming(a: str, b: str) -> int:
    return bin(int(a, 16) ^ int(b, 16)).count("1")


def calidad_por_alto(alto) -> str:
    if not alto:
        return "desconocida"
    if alto >= 2160:
        return "UHD"
    if alto >= 1080:
        return "FHD"
    if alto >= 720:
        return "HD"
    return "SD"


def dictamen(med: dict, pr: dict) -> tuple[str, list[str]]:
    """Estado final y avisos a partir de la medicion y del probe.

    Estados publicables: funcional, solo_audio. El resto no se publica.
      funcional      video decodificado con contenido (y audio con sonido si el canal tiene audio)
      solo_audio     sin video, audio decodificado y no silencioso (radio)
      sin_contenido  todo el tramo negro o congelado y sin sonido: el servidor responde pero no emite
      solo_video     el canal declara audio pero no se decodifico ninguna muestra
      no_reproduce   no se decodifico nada
    Avisos (no impiden publicar): imagen_negra_parcial, imagen_congelada_parcial, silencio_parcial,
    audio_en_silencio (video bien pero audio todo el tramo en silencio).
    """
    if med.get("decode") in ("sin_ffmpeg", "timeout"):
        return ("responde_sin_verificar_reproduccion" if med["decode"] == "sin_ffmpeg" else "no_reproduce"), []
    dur = med.get("segundos_decodificados") or 0.0
    hay_v = med.get("video_frames", 0) > 0
    hay_a = med.get("audio_muestras", 0) > 0
    declara_audio = bool(pr.get("audio"))
    avisos = []
    if not hay_v and not hay_a:
        return "no_reproduce", avisos
    lim = max(dur * PROPORCION_AVISO, 0.5)
    negro_total = hay_v and med.get("negro_s", 0) >= lim
    congelado_total = hay_v and med.get("congelado_s", 0) >= lim
    silencio_total = hay_a and med.get("silencio_s", 0) >= lim
    if hay_v:
        if negro_total:
            avisos.append("imagen_negra")
        elif med.get("negro_s", 0) > 0:
            avisos.append("imagen_negra_parcial")
        if congelado_total and not negro_total:
            avisos.append("imagen_congelada")
        elif med.get("congelado_s", 0) > 0 and not negro_total:
            avisos.append("imagen_congelada_parcial")
    if hay_a:
        if silencio_total:
            avisos.append("audio_en_silencio")
        elif med.get("silencio_s", 0) > 0:
            avisos.append("silencio_parcial")
    if hay_v:
        sin_imagen = negro_total or congelado_total
        sin_sonido = (not hay_a) or silencio_total
        if sin_imagen and sin_sonido:
            return "sin_contenido", avisos
        if declara_audio and not hay_a:
            return "solo_video", avisos
        return "funcional", avisos
    # solo audio
    if silencio_total:
        return "sin_contenido", avisos
    return "solo_audio", avisos
