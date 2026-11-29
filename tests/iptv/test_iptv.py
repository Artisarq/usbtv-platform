"""Pruebas unitarias (SIMULADAS) del motor IPTV: parser, deduplicacion, clasificacion, HLS, XMLTV, cache."""
import os, sys, tempfile, threading, unittest, http.server, functools
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "iptv-engine"))
from resmart_iptv import m3u, classify, hls, xmltv
from resmart_iptv.library import Library
from resmart_iptv.net import fetch, ListCache, HostRateLimiter

SAMPLE = """﻿#EXTM3U x-tvg-url="http://example.invalid/epg.xml"\r
#EXTINF:-1 tvg-id="TVN.cl" tvg-logo="http://l/tvn.png" group-title="Nacionales",TVN\r
https://example.invalid/tvn/playlist.m3u8\r
#EXTINF:-1 tvg-id="TVN.cl" group-title="Nacionales",TVN HD\r
https://EXAMPLE.invalid:443/tvn/playlist.m3u8\r
#EXTINF:-1 group-title="Nacionales",Canal 13\r
https://example.invalid/13/b.m3u8\r
#EXTINF:-1 group-title="Regionales",Canal Regional Sur, Temuco\r
http://example.invalid/sur.m3u8\r
#EXTINF:-1,Archivo local\r
file:///etc/passwd\r
#EXTINF:-1,Sin url\r
#EXTINF:-1 group-title='Radios',Radio X\r
http://example.invalid/radio.mp3\r
http://huerfana.invalid/x.m3u8\r
#EXTINF:-1 tvg-name=TVSenado group-title=Institucional,TV Senado\r
https://example.invalid/senado.m3u8\r
"""

class TestM3U(unittest.TestCase):
    def test_parse(self):
        r = m3u.parse_m3u(SAMPLE.encode())
        names = [c.name for c in r.channels]
        self.assertEqual(names, ["TVN", "TVN HD", "Canal 13", "Canal Regional Sur, Temuco", "Radio X", "TV Senado"])
        self.assertEqual(r.channels[0].tvg_logo, "http://l/tvn.png")
        self.assertEqual(r.channels[5].tvg_name, "TVSenado")
        self.assertEqual(r.header_attrs.get("x-tvg-url"), "http://example.invalid/epg.xml")
        reasons = sorted(x[1] for x in r.rejected)
        self.assertIn("esquema_no_permitido:file", reasons)
        self.assertIn("extinf_sin_url", reasons)
        self.assertIn("url_sin_extinf", reasons)

    def test_dedupe(self):
        r = m3u.parse_m3u(SAMPLE)
        u, d = m3u.dedupe(r.channels)
        self.assertEqual(len(d), 1)       # misma URL con mayusculas y puerto por defecto
        self.assertEqual(len(u), 5)

    def test_classify_and_search(self):
        r = m3u.parse_m3u(SAMPLE)
        u, _ = m3u.dedupe(r.channels)
        classify.classify_all(u)
        cats = {c.name: c.category for c in u}
        self.assertEqual(cats["TVN"], "nacional")
        self.assertEqual(cats["Canal 13"], "nacional")
        self.assertEqual(cats["TV Senado"], "institucional")
        self.assertEqual(cats["Canal Regional Sur, Temuco"], "regional")
        self.assertEqual(cats["Radio X"], "radio")
        self.assertEqual([c.name for c in classify.search(u, "senado")], ["TV Senado"])

    def test_malformed_inputs(self):
        for data in [b"", b"\x00\xff" * 1000, b"#EXTM3U\n" + b"A" * 20000 + b"\n", "#EXTINF:" * 5000,
                     b"#EXTM3U\n#EXTINF:-1 tvg-id=\"unterminated,Nombre\nhttp://h/x\n"]:
            r = m3u.parse_m3u(data)
            self.assertIsInstance(r.channels, list)

    def test_limits(self):
        big = "#EXTM3U\n" + "".join(f"#EXTINF:-1,C{i}\nhttp://h/{i}.m3u8\n" for i in range(m3u.MAX_CHANNELS + 50))
        r = m3u.parse_m3u(big)
        self.assertEqual(len(r.channels), m3u.MAX_CHANNELS)

    def test_roundtrip(self):
        r = m3u.parse_m3u(SAMPLE)
        r2 = m3u.parse_m3u(m3u.to_m3u(r.channels))
        self.assertEqual([c.name for c in r.channels], [c.name for c in r2.channels])
        self.assertEqual([c.group for c in r.channels], [c.group for c in r2.channels])

class TestHLS(unittest.TestCase):
    MASTER = """#EXTM3U
#EXT-X-STREAM-INF:BANDWIDTH=800000,RESOLUTION=640x360,CODECS="avc1.4d401e,mp4a.40.2"
low/index.m3u8
#EXT-X-STREAM-INF:BANDWIDTH=2500000,RESOLUTION=1280x720
mid/index.m3u8
#EXT-X-STREAM-INF:BANDWIDTH=5000000,RESOLUTION=1920x1080
hi/index.m3u8
"""
    def test_master(self):
        i = hls.parse(self.MASTER, "https://h/a/master.m3u8")
        self.assertEqual(i.kind, "master")
        self.assertEqual(len(i.variants), 3)
        self.assertEqual(hls.pick_variant(i, 720).uri, "https://h/a/mid/index.m3u8")
        self.assertEqual(hls.pick_variant(i, 1080).resolution, "1920x1080")
        self.assertEqual(hls.pick_variant(i, 240).resolution, "640x360")

    def test_media_and_drm(self):
        i = hls.parse("#EXTM3U\n#EXT-X-TARGETDURATION:6\n#EXTINF:6,\nseg1.ts\n#EXT-X-ENDLIST\n", "http://h/x/p.m3u8")
        self.assertEqual(i.segments, ["http://h/x/seg1.ts"]); self.assertFalse(i.live); self.assertFalse(i.drm)
        d = hls.parse('#EXTM3U\n#EXT-X-KEY:METHOD=SAMPLE-AES,URI="skd://k",KEYFORMAT="com.apple.streamingkeydelivery"\n#EXTINF:6,\ns.ts\n', "http://h/")
        self.assertTrue(d.drm)
        a = hls.parse('#EXTM3U\n#EXT-X-KEY:METHOD=AES-128,URI="k.bin"\n#EXTINF:6,\ns.ts\n', "http://h/")
        self.assertFalse(a.drm); self.assertEqual(a.encryption, "AES-128")
        self.assertEqual(hls.parse("basura", "http://h/").kind, "invalido")

class TestXMLTV(unittest.TestCase):
    def test_parse_and_now_next(self):
        import datetime as dt
        x = b"""<?xml version="1.0"?><tv><channel id="TVN.cl"><display-name>TVN</display-name></channel>
<programme start="20261126120000 -0300" stop="20261126130000 -0300" channel="TVN.cl"><title>Noticias</title></programme>
<programme start="20261126130000 -0300" stop="20261126140000 -0300" channel="TVN.cl"><title>Despues</title></programme></tv>"""
        ch, pr = xmltv.parse(x)
        self.assertEqual(ch["TVN.cl"]["name"], "TVN")
        now = dt.datetime(2026, 11, 26, 15, 30, tzinfo=dt.timezone.utc)  # 12:30 -03
        cur, nxt = xmltv.now_next(pr, "TVN.cl", now)
        self.assertEqual((cur.title, nxt.title), ("Noticias", "Despues"))

    def test_rejects_entities(self):
        bomb = b'<?xml version="1.0"?><!DOCTYPE l [<!ENTITY a "aaaa"><!ENTITY b "&a;&a;">]><tv>&b;</tv>'
        with self.assertRaises(ValueError):
            xmltv.parse(bomb)

class _Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

class TestNetAndLibrary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.mkdtemp()
        with open(os.path.join(cls.dir, "CL.m3u"), "w") as f: f.write(SAMPLE)
        cls.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_Handler, directory=cls.dir))
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.srv.server_port}"
    @classmethod
    def tearDownClass(cls): cls.srv.shutdown()

    def test_fetch_limits(self):
        r = fetch(self.base + "/CL.m3u", limiter=None)
        self.assertEqual(r.status, 200)
        self.assertEqual(fetch(self.base + "/CL.m3u", max_bytes=10, limiter=None).error, "respuesta_demasiado_grande")
        self.assertEqual(fetch(self.base + "/nada", limiter=None).error, "http_404")
        self.assertEqual(fetch("ftp://x/y").error, "esquema_no_permitido")
        self.assertTrue(fetch("http://127.0.0.1:9/", timeout=2, limiter=None).error.startswith("red:"))

    def test_cache_fallback(self):
        d = tempfile.mkdtemp()
        c = ListCache(d)
        self.assertEqual(c.get(self.base + "/CL.m3u").status, 200)
        r = c.get(self.base + "/CL.m3u", min_age_s=3600)
        self.assertTrue(r.from_cache)
        # simular servidor caido: se apunta la misma clave a un puerto cerrado reescribiendo meta
        os.rename(os.path.join(self.dir, "CL.m3u"), os.path.join(self.dir, "CL.bak"))
        try:
            r = c.get(self.base + "/CL.m3u")
            self.assertTrue(r.from_cache); self.assertIn(b"TVN", r.body); self.assertEqual(r.error, "http_404")
        finally:
            os.rename(os.path.join(self.dir, "CL.bak"), os.path.join(self.dir, "CL.m3u"))

    def test_library_favorites(self):
        d = tempfile.mkdtemp()
        lib = Library(d)
        rep = lib.import_sources([{"name": "local", "url": self.base + "/CL.m3u"}])
        self.assertEqual(rep["total"], 5); self.assertEqual(rep["duplicados_eliminados"], 1)
        url = lib.search("canal 13")[0].url
        self.assertTrue(lib.toggle_favorite(url))
        self.assertEqual([c.url for c in lib.favorite_channels()], [url])
        lib2 = Library(d); self.assertEqual(lib2.favorites, [url])
        lib.save(); self.assertTrue(os.path.exists(os.path.join(d, "canales.m3u")))

    def test_rate_limiter(self):
        import time
        l = HostRateLimiter(0.2); t0 = time.monotonic()
        for _ in range(3): l.wait("http://h/x")
        self.assertGreaterEqual(time.monotonic() - t0, 0.39)

if __name__ == "__main__":
    unittest.main(verbosity=2)
