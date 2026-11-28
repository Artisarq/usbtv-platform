"""Acceso HTTP/HTTPS con limites, validacion de certificados y cache condicional.

- TLS: usa ssl.create_default_context() (verifica certificado y nombre). No existe opcion para
  desactivarlo.
- Limita tamano de respuesta, tiempo de espera y redirecciones.
- Respeta un intervalo minimo por host para no saturar servidores (seccion 13).
"""
from __future__ import annotations

import hashlib
import json
import os
import ssl
import threading
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from urllib.parse import urlsplit

USER_AGENT = "ReSmartUSB/0.1 (+software libre; verificador de listas)"


@dataclass
class FetchResult:
    url: str
    final_url: str
    status: int
    body: bytes
    headers: dict
    elapsed_ms: float
    error: str = ""
    from_cache: bool = False


class HostRateLimiter:
    def __init__(self, min_interval_s: float = 1.0):
        self.min_interval = min_interval_s
        self._last = {}
        self._lock = threading.Lock()

    def wait(self, url: str):
        host = urlsplit(url).hostname or ""
        with self._lock:
            now = time.monotonic()
            nxt = self._last.get(host, 0.0) + self.min_interval
            delay = max(0.0, nxt - now)
            self._last[host] = now + delay
        if delay:
            time.sleep(delay)


_DEFAULT_LIMITER = HostRateLimiter(0.5)


def _ssl_context(cafile: str | None = None) -> ssl.SSLContext:
    ctx = ssl.create_default_context(cafile=cafile or os.environ.get("SSL_CERT_FILE") or None)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    return ctx


def fetch(url: str, max_bytes: int = 8 * 1024 * 1024, timeout: float = 10.0,
          headers: dict | None = None, limiter: HostRateLimiter | None = _DEFAULT_LIMITER,
          range_bytes: int | None = None) -> FetchResult:
    if urlsplit(url).scheme not in ("http", "https"):
        return FetchResult(url, url, 0, b"", {}, 0.0, "esquema_no_permitido")
    if limiter:
        limiter.wait(url)
    h = {"User-Agent": USER_AGENT, "Accept": "*/*"}
    if headers:
        h.update(headers)
    if range_bytes:
        h["Range"] = f"bytes=0-{range_bytes - 1}"
    req = urllib.request.Request(url, headers=h)
    t0 = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=_ssl_context()) as r:
            body = r.read(max_bytes + 1)
            if len(body) > max_bytes:
                return FetchResult(url, r.geturl(), r.status, b"", dict(r.headers),
                                   (time.monotonic() - t0) * 1000, "respuesta_demasiado_grande")
            return FetchResult(url, r.geturl(), r.status, body, dict(r.headers), (time.monotonic() - t0) * 1000)
    except urllib.error.HTTPError as e:
        return FetchResult(url, url, e.code, b"", dict(e.headers or {}), (time.monotonic() - t0) * 1000,
                           f"http_{e.code}")
    except ssl.SSLError as e:
        return FetchResult(url, url, 0, b"", {}, (time.monotonic() - t0) * 1000, f"tls:{e.reason or e}")
    except urllib.error.URLError as e:
        reason = e.reason
        if isinstance(reason, ssl.SSLError):
            return FetchResult(url, url, 0, b"", {}, (time.monotonic() - t0) * 1000, f"tls:{reason.reason or reason}")
        return FetchResult(url, url, 0, b"", {}, (time.monotonic() - t0) * 1000, f"red:{reason}")
    except (TimeoutError, OSError) as e:
        return FetchResult(url, url, 0, b"", {}, (time.monotonic() - t0) * 1000, f"red:{type(e).__name__}:{e}")


class ListCache:
    """Cache local de listas en disco (pendrive). Guarda cuerpo + ETag/Last-Modified y usa
    peticiones condicionales. Si la descarga falla, devuelve la ultima copia buena."""

    def __init__(self, directory: str):
        self.dir = directory
        os.makedirs(directory, exist_ok=True)

    def _paths(self, url):
        k = hashlib.sha256(url.encode()).hexdigest()[:24]
        return os.path.join(self.dir, k + ".body"), os.path.join(self.dir, k + ".json")

    def get(self, url: str, min_age_s: float = 0, **kw) -> FetchResult:
        body_p, meta_p = self._paths(url)
        meta = {}
        if os.path.exists(meta_p) and os.path.exists(body_p):
            try:
                with open(meta_p, encoding="utf-8") as f:
                    meta = json.load(f)
            except (OSError, ValueError):
                meta = {}
        if meta and time.time() - meta.get("fetched", 0) < min_age_s:
            with open(body_p, "rb") as f:
                return FetchResult(url, url, 200, f.read(), {}, 0.0, from_cache=True)
        cond = {}
        if meta.get("etag"):
            cond["If-None-Match"] = meta["etag"]
        if meta.get("last_modified"):
            cond["If-Modified-Since"] = meta["last_modified"]
        r = fetch(url, headers=cond, **kw)
        if r.status == 304 or (r.error and meta):
            with open(body_p, "rb") as f:
                cached = f.read()
            return FetchResult(url, url, r.status or 0, cached, r.headers, r.elapsed_ms,
                               error=r.error if r.status != 304 else "", from_cache=True)
        if not r.error and r.status == 200:
            tmp = body_p + ".tmp"
            with open(tmp, "wb") as f:
                f.write(r.body)
            os.replace(tmp, body_p)
            hdr = {k.lower(): v for k, v in r.headers.items()}
            with open(meta_p + ".tmp", "w", encoding="utf-8") as f:
                json.dump({"url": url, "fetched": time.time(), "etag": hdr.get("etag"),
                           "last_modified": hdr.get("last-modified"),
                           "sha256": hashlib.sha256(r.body).hexdigest()}, f)
            os.replace(meta_p + ".tmp", meta_p)
        return r
