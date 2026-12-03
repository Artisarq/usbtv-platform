"""Prueba de INTEGRACION (simulada, red local) de la verificacion de calidad y duplicados del Guardian.

Las senales se generan con ffmpeg (lavfi) y se sirven por HTTP en 127.0.0.1: NO son canales reales
ni se publican. Sirven para comprobar que el Guardian distingue con decodificacion real:
  - canal con imagen y sonido                      -> funcional, calidad HD
  - imagen negra y audio en silencio               -> sin_contenido (no se publica)
  - imagen congelada con sonido                    -> funcional con aviso imagen_congelada
  - imagen bien y audio en silencio                -> funcional con aviso audio_en_silencio
  - el mismo contenido en otra ruta (espejo)       -> duplicado por contenido
  - la misma URL con parametros utm_ y otro orden  -> duplicado por url
  - dos canales negros distintos                   -> NO se marcan duplicados (imagen plana)
y que guardian_to_listas publica solo el canonico, con calidad y resolucion en la lista.
"""
import datetime as dt
import functools, http.server, json, os, shutil, subprocess, sys, tempfile, threading, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "channel-guardian"))
sys.path.insert(0, os.path.join(ROOT, "website", "tools"))
import guardian  # noqa: E402
import duplicados  # noqa: E402
import guardian_to_listas  # noqa: E402


def mk(d, name, video, audio, seconds=8):
    os.makedirs(os.path.join(d, name))
    a = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
    if video:
        a += ["-f", "lavfi", "-i", video]
    if audio:
        a += ["-f", "lavfi", "-i", audio]
    a += ["-t", str(seconds)]
    if video:
        a += ["-c:v", "libx264", "-preset", "ultrafast", "-g", "25", "-pix_fmt", "yuv420p"]
    if audio:
        a += ["-c:a", "aac", "-ac", "2"]
    a += ["-f", "hls", "-hls_time", "2", "-hls_list_size", "0", os.path.join(d, name, "index.m3u8")]
    subprocess.run(a, check=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


SINE = "sine=frequency=440:sample_rate=48000"
MUDO = "anullsrc=r=48000:cl=stereo"


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requiere ffmpeg y ffprobe")
class TestCalidad(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = tempfile.mkdtemp()
        mk(cls.d, "ok", "testsrc2=size=1280x720:rate=25", SINE)
        shutil.copytree(os.path.join(cls.d, "ok"), os.path.join(cls.d, "espejo"))
        mk(cls.d, "negro", "color=black:size=640x360:rate=25", MUDO)
        mk(cls.d, "negro2", "color=black:size=640x360:rate=25", MUDO)
        mk(cls.d, "congelado", "testsrc=size=640x360:rate=25,trim=end_frame=1,loop=loop=-1:size=1,setpts=N/25/TB", SINE)
        mk(cls.d, "mudo", "mandelbrot=size=640x360:rate=25", MUDO)
        cls.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=cls.d))
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        b = cls.b = f"http://127.0.0.1:{cls.srv.server_port}"
        cls.urls = {
            "ok": f"{b}/ok/index.m3u8",
            "espejo": f"{b}/espejo/index.m3u8",
            "ok_utm": f"{b}/ok/index.m3u8?utm_source=x",
            "negro": f"{b}/negro/index.m3u8",
            "negro2": f"{b}/negro2/index.m3u8",
            "congelado": f"{b}/congelado/index.m3u8",
            "mudo": f"{b}/mudo/index.m3u8",
        }
        lst = "#EXTM3U\n" + "".join(f"#EXTINF:-1,Prueba {k}\n{u}\n" for k, u in cls.urls.items())
        cls.m3u = os.path.join(cls.d, "lista.m3u")
        with open(cls.m3u, "w") as f:
            f.write(lst)
        cls.out = tempfile.mkdtemp()
        rc = guardian.main(["run", "--m3u", cls.m3u, "--out", cls.out, "--decode-seconds", "5",
                            "--host-interval", "0.02", "--retries", "1", "--timeout", "5", "--workers", "3"])
        assert rc == 0
        rep = [f for f in os.listdir(cls.out) if f.startswith("informe-")][0]
        cls.inf_path = os.path.join(cls.out, rep)
        cls.rep = json.load(open(cls.inf_path))
        cls.by = {k: next(r for r in cls.rep["canales"] if r["url"] == u) for k, u in cls.urls.items()}

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def test_funcional_con_medicion(self):
        r = self.by["ok"]
        self.assertEqual(r["status"], "funcional", r)
        self.assertEqual(r["calidad"], "HD")
        self.assertEqual(r["medios"]["video"]["alto"], 720)
        self.assertEqual(r["medios"]["audio"]["codec"], "aac")
        self.assertGreater(r["decode"]["video_frames"], 50)
        self.assertGreater(r["decode"]["audio_muestras"], 48000)
        self.assertEqual(r["avisos"], [])

    def test_negro_y_silencio_no_es_funcional(self):
        r = self.by["negro"]
        self.assertEqual(r["status"], "sin_contenido", r)
        self.assertIn("imagen_negra", r["avisos"])
        self.assertIn("audio_en_silencio", r["avisos"])

    def test_congelado_con_sonido(self):
        r = self.by["congelado"]
        self.assertEqual(r["status"], "funcional", r)
        self.assertIn("imagen_congelada", r["avisos"])

    def test_audio_en_silencio(self):
        r = self.by["mudo"]
        self.assertEqual(r["status"], "funcional", r)
        self.assertIn("audio_en_silencio", r["avisos"])

    def test_duplicados(self):
        # ok y espejo tienen el mismo contenido y la misma calidad: uno es canonico y el otro apunta a el
        # (desempate determinista por el orden de la fuente, no por la latencia medida)
        par = [self.by["ok"], self.by["espejo"]]
        canon = [r for r in par if "duplicado_de" not in r]
        self.assertEqual(len(canon), 1, par)
        otro = par[1] if canon[0] is par[0] else par[0]
        self.assertEqual(otro["duplicado_por"], "contenido")
        self.assertEqual(otro["duplicado_de"], canon[0]["url"])
        self.assertIn(self.by["ok_utm"].get("duplicado_de"), (self.urls["ok"], self.urls["espejo"]))
        # imagenes planas (negras) no cuentan como el mismo contenido
        self.assertNotEqual(self.by["negro"].get("duplicado_por"), "contenido")
        self.assertNotEqual(self.by["negro2"].get("duplicado_por"), "contenido")
        self.assertEqual(self.rep["canales_funcionales"], 3)  # ok, congelado, mudo

    def test_listas_publican_solo_canonico(self):
        aut = {"canales": []}
        for k in ("ok", "espejo", "negro", "congelado"):
            aut["canales"].append({
                "id": f"prueba-{k}", "nombre": f"Prueba {k}", "url": self.urls[k], "pais": "CL", "categorias": ["noticias"],
                "autorizacion": {"tipo": "permiso_escrito", "descripcion": "solo para esta prueba local",
                                 "evidencia_url": "https://usbtv.win/", "revisado_por": "prueba automatica", "fecha": "2026-11-30"}})
        # guardian_to_listas exige https en autorizaciones: la prueba cruza en memoria con cruzar()
        pub, desc = guardian_to_listas.cruzar(aut["canales"], self.rep, dt.datetime.now(dt.timezone.utc), 7)
        ids = {c["id"] for c in pub}
        self.assertEqual(len(ids & {"prueba-ok", "prueba-espejo"}), 1, ids)
        self.assertIn("prueba-congelado", ids)
        self.assertEqual(len(ids), 2)
        motivos = dict(desc)
        perdedor = "prueba-espejo" if "prueba-ok" in ids else "prueba-ok"
        self.assertIn("duplicado (contenido)", motivos[perdedor])
        self.assertIn("sin_contenido", motivos["prueba-negro"])
        out = tempfile.mkdtemp()
        guardian_to_listas.escribir_listas(pub, out, dt.datetime.now(dt.timezone.utc), self.rep["ejecucion"])
        txt = open(os.path.join(out, "noticias.m3u")).read()
        self.assertIn('usbtv-calidad="HD"', txt)
        self.assertIn('usbtv-resolucion="1280x720"', txt)
        self.assertIn('usbtv-avisos="imagen_congelada"', txt)


class TestNormalizarUrl(unittest.TestCase):
    def test_formas_equivalentes(self):
        n = duplicados.normalizar_url
        self.assertEqual(n("HTTPS://Ejemplo.CL:443/a/b/?z=1&a=2&utm_source=x#f"), n("https://ejemplo.cl/a/b?a=2&z=1"))
        self.assertNotEqual(n("https://ejemplo.cl/a?x=1"), n("https://ejemplo.cl/a?x=2"))
        self.assertEqual(n("http://h:80/x"), "http://h/x")
        self.assertEqual(n("http://h:8080/x"), "http://h:8080/x")


if __name__ == "__main__":
    unittest.main()
