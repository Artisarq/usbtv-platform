#!/usr/bin/env python3
"""Pruebas del nucleo de USBTV Instalador (app .dmg/.exe). SIMULADAS: la grabacion se hace en un archivo que hace de
pendrive y los discos vienen de listas fijas. La grabacion en discos virtuales de macOS y Windows se prueba en CI
(.github/workflows/instalador-app.yml); ningun pendrive fisico se prueba aqui."""
import hashlib, io, json, lzma, os, shutil, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "usb-creator", "app"))
import grabador as G

MIB = 1 << 20


def imagen(n):
    b = bytearray(os.urandom(n))
    b[510:512] = b"\x55\xaa"  # firma MBR en el primer sector
    return bytes(b)


class Grabar(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.datos = imagen(9 * MIB + 4096)
        self.sha = hashlib.sha256(self.datos).hexdigest()
        self.xz = os.path.join(self.d, "img.xz")
        with lzma.open(self.xz, "wb") as f:
            f.write(self.datos)
        self.pen = os.path.join(self.d, "pendrive.bin")
        open(self.pen, "wb").write(b"\xff" * (12 * MIB))  # contenido previo

    def tearDown(self):
        shutil.rmtree(self.d)

    def test_graba_y_verifica(self):
        fases = []
        rep = G.grabar(self.xz, self.sha, len(self.datos), self.pen, lambda f, h, t: fases.append(f), es_archivo=True)
        self.assertEqual(rep["verificacion"], "OK")
        self.assertEqual(open(self.pen, "rb").read(len(self.datos)), self.datos)
        self.assertIn("grabando", fases); self.assertIn("comprobando", fases)

    def test_sha_incorrecto_no_escribe_la_cabecera(self):
        with self.assertRaises(G.Bloqueo):
            G.grabar(self.xz, "0" * 64, len(self.datos), self.pen, es_archivo=True)
        cab = open(self.pen, "rb").read(MIB)
        self.assertEqual(cab, b"\xff" * MIB, "el primer MiB (tabla de particiones) no debe tocarse si la imagen no cuadra")

    def test_imagen_mas_grande_que_lo_publicado(self):
        with self.assertRaises(G.Bloqueo):
            G.grabar(self.xz, self.sha, 2 * MIB, self.pen, es_archivo=True)

    def test_imagen_no_alineada(self):
        datos = imagen(3 * MIB + 1000)
        p = os.path.join(self.d, "b.img"); open(p, "wb").write(datos)
        G.grabar(p, hashlib.sha256(datos).hexdigest(), len(datos), self.pen, es_archivo=True)
        self.assertEqual(open(self.pen, "rb").read(len(datos)), datos)


class Manifiesto(unittest.TestCase):
    def test_firma_real_valida(self):
        m = G.cargar_manifiesto()
        self.assertEqual(m["_firma"], "usbtv-prod-2026")

    def test_manifiesto_alterado_se_rechaza(self):
        d = tempfile.mkdtemp()
        try:
            src = G.recurso("preparar.json")
            raw = open(src, "rb").read().replace(b'"1.0.0"', b'"9.9.9"', 1)
            p = os.path.join(d, "preparar.json"); open(p, "wb").write(raw)
            shutil.copy(src + ".sig", p + ".sig")
            with self.assertRaises(G.Bloqueo):
                G.cargar_manifiesto(p)
        finally:
            shutil.rmtree(d)


class Descarga(unittest.TestCase):
    def test_descarga_correcta_e_incorrecta(self):
        d = tempfile.mkdtemp()
        try:
            datos = os.urandom(3 * MIB)
            im = {"url": "https://x/img.zst", "archivo": "img.zst", "bytes_comprimida": len(datos),
                  "sha256_comprimida": hashlib.sha256(datos).hexdigest()}
            ruta = G.descargar(im, d, abrir=lambda u: io.BytesIO(datos))
            self.assertEqual(open(ruta, "rb").read(), datos)
            # segunda vez reutiliza la descarga verificada (no llama a la red)
            self.assertEqual(G.descargar(im, d, abrir=lambda u: 1 / 0), ruta)
            im2 = dict(im, archivo="otra.zst")
            with self.assertRaises(G.Bloqueo):
                G.descargar(im2, d, abrir=lambda u: io.BytesIO(b"x" + datos[1:]))
            self.assertFalse(os.path.exists(os.path.join(d, "otra.zst.part")))
            with self.assertRaises(G.Bloqueo):
                G.descargar(dict(im, archivo="red.zst"), d, abrir=lambda u: (_ for _ in ()).throw(OSError("sin red")))
        finally:
            shutil.rmtree(d)


def dev(path, tran="usb", size=32 * 10**9, rm=True, montajes=(), model="Pendrive"):
    return {"name": os.path.basename(path), "path": path, "type": "disk", "tran": tran, "rm": rm, "hotplug": rm,
            "size": size, "model": model, "mountpoint": None,
            "children": [{"path": path + "s1", "type": "part", "mountpoint": m} for m in montajes]}


class Discos(unittest.TestCase):
    def test_solo_pendrives_usb(self):
        info = {"blockdevices": [dev("/dev/disk0", tran="interno", rm=False, montajes=["/"]),
                                 dev("/dev/disk4"), dev("/dev/disk5", size=1000 * 10**9),
                                 dev("/dev/disk6", size=1 * 10**9), dev("/dev/disk7", montajes=["/"]),
                                 dev("/dev/disk8", tran="Disk Image")]}
        self.assertEqual([d["path"] for d in G.pendrives(2_270_167_040, info)], ["/dev/disk4"])

    def test_windows_sistema_y_solo_lectura_fuera(self):
        crudo = [{"Number": 0, "FriendlyName": "NVMe", "BusType": "NVMe", "Size": 512 * 10**9, "IsBoot": True, "IsSystem": True, "UniqueId": "A"},
                 {"Number": 1, "FriendlyName": "SanDisk", "BusType": "USB", "Size": 32 * 10**9, "UniqueId": "B"},
                 {"Number": 2, "FriendlyName": "Protegido", "BusType": 7, "Size": 16 * 10**9, "IsReadOnly": True, "UniqueId": "C"},
                 {"Number": 3, "FriendlyName": "USB de arranque", "BusType": "USB", "Size": 64 * 10**9, "IsBoot": True, "UniqueId": "D"}]
        info = G.info_windows(crudo)
        aptos = G.pendrives(2_270_167_040, info)
        self.assertEqual([(d["numero"], d["uid"]) for d in aptos], [(1, "B")])

    def test_modo_prueba_solo_discos_virtuales(self):
        info = {"blockdevices": [dev("/dev/disk0", tran="interno", rm=False), dev("/dev/disk9", tran="Disk Image", rm=False)]}
        with self.assertRaises(G.Bloqueo):
            G._revisar_prueba(info, "/dev/disk0", 10, 256, "Apple Fabric")
        self.assertTrue(G._revisar_prueba(info, "/dev/disk9", 10, 256, "Disk Image"))
        info["blockdevices"][1]["children"] = [{"path": "/dev/disk9s1", "type": "part", "mountpoint": "/"}]
        with self.assertRaises(G.Bloqueo):  # aun en prueba, nunca un disco con el sistema
            G._revisar_prueba(info, "/dev/disk9", 10, 256, "Disk Image")

    def test_modo_prueba_exige_variable(self):
        os.environ.pop("USBTV_PRUEBA_CI", None)
        self.assertFalse(G.modo_prueba(True))
        os.environ["USBTV_PRUEBA_CI"] = "1"
        try:
            self.assertTrue(G.modo_prueba(True)); self.assertFalse(G.modo_prueba(False))
        finally:
            del os.environ["USBTV_PRUEBA_CI"]

    def test_identificadores(self):
        with self.assertRaises(G.Bloqueo):
            G.script_diskpart("1; clean all")
        self.assertIn("select disk 3\n", G.script_diskpart(3))

    def test_nombre_con_etiqueta_del_volumen(self):
        d = dev("/dev/disk4", model="Disk 2.0", size=62_300_000_000)
        d["children"] = [{"path": "/dev/disk4s1", "type": "part", "mountpoint": "/Volumes/PHILIPS UFD", "label": "PHILIPS UFD"}]
        self.assertEqual(G.nombre_disco(d), "PHILIPS UFD (Disk 2.0) — 62.3 GB (disk4)")


FALSO_AUTHOPEN = """#!/usr/bin/env python3
import os, socket, sys
args = sys.argv[1:]
if os.environ.get("AUTHOPEN_CANCELA"):
    sys.exit(1)
assert args[:2] == ["-stdoutpipe", "-o"], args
fd = os.open(args[3], int(args[2]))
s = socket.socket(fileno=1)
socket.send_fds(s, [b"x"], [fd])
"""


@unittest.skipUnless(hasattr(__import__("socket"), "AF_UNIX") and os.name == "posix", "authopen solo existe en macOS (se simula en POSIX)")
class Authopen(unittest.TestCase):
    """macOS: el descriptor llega por SCM_RIGHTS desde authopen (aqui un authopen falso que hace lo mismo)."""

    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.falso = os.path.join(self.d, "authopen")
        open(self.falso, "w").write(FALSO_AUTHOPEN.replace("/usr/bin/env python3", sys.executable))
        os.chmod(self.falso, 0o755)
        self.viejo, G.AUTHOPEN = G.AUTHOPEN, self.falso
        self.pen = os.path.join(self.d, "rdisk9"); open(self.pen, "wb").write(b"\0" * (4 * MIB))

    def tearDown(self):
        G.AUTHOPEN = self.viejo
        os.environ.pop("AUTHOPEN_CANCELA", None)
        shutil.rmtree(self.d)

    def test_recibe_descriptor_y_graba(self):
        fd = G.abrir_con_authopen(self.pen, timeout=20)
        datos = imagen(2 * MIB)
        p = os.path.join(self.d, "i.img"); open(p, "wb").write(datos)
        G.grabar(p, hashlib.sha256(datos).hexdigest(), len(datos), self.pen, fd=fd)
        os.close(fd)
        self.assertEqual(open(self.pen, "rb").read(len(datos)), datos)

    def test_cancelado(self):
        os.environ["AUTHOPEN_CANCELA"] = "1"
        with self.assertRaises(G.PermisoMac):
            G.abrir_con_authopen(self.pen, timeout=20)


class Sitio(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, os.path.join(HERE, "..", "..", "usb-creator", "app"))
        import sitio_instalador
        self.S = sitio_instalador
        self.d = tempfile.mkdtemp(); self.rel = os.path.join(self.d, "rel"); self.dl = os.path.join(self.d, "dl")
        os.makedirs(self.rel); os.makedirs(self.dl)
        self.base = {"preparar_zip_windows": "w.zip", "preparar_zip_macos": "m.zip", "preparar_zip_linux": "l.zip",
                     "preparar_tam_windows": "40 KB", "preparar_tam_macos": "39 KB", "preparar_tam_linux": "38 KB", "rufus_version": "4.16"}

    def tearDown(self):
        shutil.rmtree(self.d)

    def publicar(self, dmg=b"d" * 1000, exe=b"e" * 1000, sha_mal=False):
        open(os.path.join(self.rel, "U.dmg"), "wb").write(dmg); open(os.path.join(self.rel, "U.exe"), "wb").write(exe)
        sd = hashlib.sha256(dmg).hexdigest() if not sha_mal else "0" * 64
        open(os.path.join(self.rel, "SHA256SUMS.txt"), "w").write(f"{sd}  U.dmg\n{hashlib.sha256(exe).hexdigest()}  U.exe\n")
        json.dump({"version": "1.1.0", "tag": "usbtv-instalador-1.1.0", "macos_arquitecturas": ["arm64"]},
                  open(os.path.join(self.rel, "instalador.json"), "w"))

    def test_sin_publicar_quedan_los_zip(self):
        v = self.S.aplicar(dict(self.base), None, self.dl)
        self.assertEqual(v["preparar_href_macos"], "downloads/m.zip"); self.assertEqual(v["preparar_nativo_windows"], "no")
        self.assertEqual(v["preparar_alt_hidden_macos"], "hidden")

    def test_publicada_ofrece_dmg_y_exe(self):
        self.publicar()
        v = self.S.aplicar(dict(self.base), self.rel, self.dl)
        self.assertEqual(v["preparar_href_macos"], "downloads/U.dmg"); self.assertEqual(v["preparar_href_windows"], "downloads/U.exe")
        self.assertTrue(os.path.exists(os.path.join(self.dl, "U.dmg.sha256")))
        self.assertIn("Apple Silicon", v["preparar_desc_macos"]); self.assertEqual(v["preparar_href_linux"], "downloads/l.zip")
        self.assertEqual(v["preparar_alt_hidden_windows"], "")

    def test_sha_que_no_cuadra_detiene_la_compilacion(self):
        self.publicar(sha_mal=True)
        with self.assertRaises(SystemExit):
            self.S.aplicar(dict(self.base), self.rel, self.dl)

    def test_grande_va_a_github(self):
        self.S.LIMITE_PAGES, viejo = 500, self.S.LIMITE_PAGES
        try:
            self.publicar()
            v = self.S.aplicar(dict(self.base), self.rel, self.dl)
            self.assertTrue(v["preparar_href_macos"].endswith("/releases/download/usbtv-instalador-1.1.0/U.dmg"))
        finally:
            self.S.LIMITE_PAGES = viejo

    def test_arm64_y_minisign(self):
        self.publicar()
        arm = b"a" * 900
        open(os.path.join(self.rel, "U-arm64.exe"), "wb").write(arm)
        with open(os.path.join(self.rel, "SHA256SUMS.txt"), "a") as f:
            f.write(f"{hashlib.sha256(arm).hexdigest()}  U-arm64.exe\n")
        open(os.path.join(self.rel, "U.dmg.minisig"), "w").write("firma")
        v = self.S.aplicar(dict(self.base), self.rel, self.dl)
        self.assertEqual(v["preparar_href_windows"], "downloads/U.exe")  # el ARM64 no reemplaza al x64
        self.assertEqual(v["preparar_href_windows_arm64"], "downloads/U-arm64.exe"); self.assertEqual(v["preparar_arm64_hidden"], "")
        self.assertEqual(v["preparar_minisig_macos"], "downloads/U.dmg.minisig"); self.assertEqual(v["preparar_minisig_hidden_windows"], "hidden")
        self.assertTrue(os.path.exists(os.path.join(self.dl, "U.dmg.minisig")))
        self.assertTrue(v["preparar_minisign_pub"].startswith("RW"))

    def test_sin_publicar_oculta_verificacion(self):
        v = self.S.aplicar(dict(self.base), None, self.dl)
        self.assertEqual(v["preparar_verif_hidden_macos"], "hidden"); self.assertEqual(v["preparar_arm64_hidden"], "hidden")


class Distribucion(unittest.TestCase):
    """distribucion.py: no se publica si falta una compilacion o falla una prueba; trazabilidad y SHA-256."""
    def setUp(self):
        sys.path.insert(0, os.path.join(HERE, "..", "..", "usb-creator", "app"))
        import distribucion
        self.D = distribucion
        self.d = tempfile.mkdtemp(); self.art = os.path.join(self.d, "art"); self.pub = os.path.join(self.d, "pub")
        for so, ext in (("macos", ".dmg"), ("windows-x64", ".exe")):
            c = os.path.join(self.art, so); os.makedirs(c)
            open(os.path.join(c, "U" + ext), "wb").write(so.encode() * 100)
            self.D.anotar(os.path.join(c, f"compilacion-{so}.json"),
                          ["so", so.split("-")[0], "version", "2.0.0", "archivo", "U" + ext, "pruebas.autoprueba", "ok",
                           "pruebas.instalacion", "no aplica: portable", "firma", "ninguna"])

    def tearDown(self):
        shutil.rmtree(self.d)

    def test_reune_y_verifica(self):
        env = {"GITHUB_SHA": "abc", "GITHUB_SERVER_URL": "https://github.com", "GITHUB_REPOSITORY": "o/r", "GITHUB_RUN_ID": "7"}
        self.assertEqual(self.D.reunir(self.art, self.pub, "2.0.0", "t", env), 0)
        meta = json.load(open(os.path.join(self.pub, "instalador.json"), encoding="utf-8"))
        self.assertEqual(meta["commit"], "abc"); self.assertEqual(meta["corrida"], "https://github.com/o/r/actions/runs/7")
        self.assertEqual(meta["firma"]["U.exe"], "ninguna")
        self.assertIn("Ninguna usa un pendrive físico", open(os.path.join(self.pub, "informe-calidad.md"), encoding="utf-8").read())
        self.assertEqual(self.D.verificar(self.pub), 0)
        open(os.path.join(self.pub, "U.exe"), "ab").write(b"x")
        self.assertEqual(self.D.verificar(self.pub), 1)

    def test_prueba_fallida_no_publica(self):
        self.D.anotar(os.path.join(self.art, "macos", "compilacion-macos.json"), ["pruebas.grabacion", "falló"])
        self.assertEqual(self.D.reunir(self.art, self.pub, "2.0.0", "t", {}), 1)
        self.assertFalse(os.path.exists(os.path.join(self.pub, "SHA256SUMS.txt")))

    def test_falta_windows_no_publica(self):
        shutil.rmtree(os.path.join(self.art, "windows-x64"))
        self.assertEqual(self.D.reunir(self.art, self.pub, "2.0.0", "t", {}), 1)

    def test_version_distinta_no_publica(self):
        self.assertEqual(self.D.reunir(self.art, self.pub, "2.0.1", "t", {}), 1)


if __name__ == "__main__":
    unittest.main()
