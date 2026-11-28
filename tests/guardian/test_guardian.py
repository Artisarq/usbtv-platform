"""Prueba de INTEGRACION (simulada, red local) del Channel Guardian con reproduccion real.

Genera con ffmpeg canales HLS reales (video H.264 + audio AAC), los sirve por HTTP en 127.0.0.1
y comprueba que el Guardian distingue: canal funcional, solo audio, 404, DRM, HLS roto,
host inexistente y servidor que se cae durante la prueba (desconexion simulada).
"""
import functools, http.server, json, os, shutil, subprocess, sys, tempfile, threading, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "channel-guardian"))
import guardian

def mk_hls(d, name, audio_only=False):
    os.makedirs(os.path.join(d, name))
    args = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
    if not audio_only:
        args += ["-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=25"]
    args += ["-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000", "-t", "12"]
    if not audio_only:
        args += ["-c:v", "libx264", "-preset", "ultrafast", "-g", "50"]
    args += ["-c:a", "aac", "-f", "hls", "-hls_time", "4", "-hls_list_size", "0", os.path.join(d, name, "index.m3u8")]
    subprocess.run(args, check=True)

class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

@unittest.skipUnless(shutil.which("ffmpeg"), "requiere ffmpeg")
class TestGuardian(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = tempfile.mkdtemp()
        mk_hls(cls.d, "ok"); mk_hls(cls.d, "radio", audio_only=True)
        with open(os.path.join(cls.d, "master.m3u8"), "w") as f:
            f.write("#EXTM3U\n#EXT-X-STREAM-INF:BANDWIDTH=3000000,RESOLUTION=1280x720\nok/index.m3u8\n")
        with open(os.path.join(cls.d, "drm.m3u8"), "w") as f:
            f.write('#EXTM3U\n#EXT-X-KEY:METHOD=SAMPLE-AES,URI="skd://x",KEYFORMAT="com.apple.streamingkeydelivery"\n#EXTINF:4,\nok/index0.ts\n')
        with open(os.path.join(cls.d, "roto.m3u8"), "w") as f:
            f.write("#EXTM3U\n#EXT-X-TARGETDURATION:4\n#EXTINF:4,\nno_existe.ts\n#EXT-X-ENDLIST\n")
        cls.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=cls.d))
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        b = f"http://127.0.0.1:{cls.srv.server_port}"
        lst = ("#EXTM3U\n"
               f'#EXTINF:-1 group-title="Nacionales",Canal Prueba HD\n{b}/master.m3u8\n'
               f'#EXTINF:-1 group-title="Radios",Radio Prueba\n{b}/radio/index.m3u8\n'
               f"#EXTINF:-1,Canal Caido\n{b}/caido.m3u8\n"
               f"#EXTINF:-1,Canal DRM\n{b}/drm.m3u8\n"
               f"#EXTINF:-1,Canal Roto\n{b}/roto.m3u8\n"
               "#EXTINF:-1,Host Inexistente\nhttp://host-que-no-existe.invalid/x.m3u8\n")
        cls.m3u = os.path.join(cls.d, "lista.m3u")
        with open(cls.m3u, "w") as f: f.write(lst)

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def test_run(self):
        out = tempfile.mkdtemp()
        rc = guardian.main(["run", "--m3u", self.m3u, "--out", out, "--decode-seconds", "4",
                            "--host-interval", "0.05", "--retries", "2", "--timeout", "5"])
        self.assertEqual(rc, 0)
        rep = [f for f in os.listdir(out) if f.startswith("informe-")][0]
        with open(os.path.join(out, rep)) as f: r = json.load(f)
        st = {c["name"]: c for c in r["canales"]}
        self.assertEqual(st["Canal Prueba HD"]["status"], "funcional")
        self.assertEqual(st["Canal Prueba HD"]["decode"]["resolution"], "1280x720")
        self.assertGreater(st["Canal Prueba HD"]["decode"]["video_frames"], 50)
        self.assertEqual(st["Radio Prueba"]["status"], "solo_audio")
        self.assertEqual(st["Canal Caido"]["status"], "caido")
        self.assertEqual(st["Canal DRM"]["status"], "protegido_drm")
        self.assertEqual(st["Canal Roto"]["status"], "no_reproduce")
        self.assertEqual(st["Host Inexistente"]["status"], "caido")
        with open(os.path.join(out, "ultima_lista_funcional.m3u")) as f: good = f.read()
        self.assertIn("Canal Prueba HD", good); self.assertIn("Radio Prueba", good); self.assertNotIn("DRM", good)
        self._out = out
        # desconexion total simulada: lista inaccesible -> se conserva la ultima lista funcional
        os.rename(self.m3u, self.m3u + ".bak")
        try:
            empty = os.path.join(self.d, "vacia.m3u")
            with open(empty, "w") as f: f.write("#EXTM3U\n" + "\n".join(
                f"#EXTINF:-1,X{i}\nhttp://127.0.0.1:9/x{i}.m3u8" for i in range(3)) + "\n")
            guardian.main(["run", "--m3u", empty, "--out", out, "--decode-seconds", "2", "--retries", "1", "--timeout", "2"])
            with open(os.path.join(out, "ultima_lista_funcional.m3u")) as f:
                self.assertEqual(f.read(), good)
        finally:
            os.rename(self.m3u + ".bak", self.m3u)

if __name__ == "__main__":
    unittest.main(verbosity=2)
