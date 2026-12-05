"""[SIMULADA] USBTV Core (perfiles técnicos), kit de caracterización USB y sonda GPL.
Ninguna de estas pruebas usa un televisor."""
import io, json, os, shutil, subprocess, sys, tarfile, tempfile, unittest
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "core", "profiles")); sys.path.insert(0, os.path.join(ROOT, "core", "research"))
import usbtv_core as core
import probe_kit, gpl_probe


def copia_datos():
    d = tempfile.mkdtemp()
    shutil.copytree(core.DATA, os.path.join(d, "hw"))
    return os.path.join(d, "hw")


def escribir(base, rel, obj):
    with open(os.path.join(base, rel), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False)


class DatosReales(unittest.TestCase):
    def setUp(self):
        self.db = core.load()

    def test_datos_del_repo_validos(self):
        self.assertEqual(core.validate(self.db), [])

    def test_ningun_modelo_verificado_sin_prueba_real(self):
        for m in self.db["models"]:
            self.assertNotEqual(core.resolve(self.db, m)["nivel_validacion"], "verificado_fisicamente")

    def test_piloto_presente_y_sin_arranque_inventado(self):
        r = core.resolve(self.db, "samsung-un28f4000ag")
        self.assertEqual(r["arranque"]["estado"], "desconocida")  # no "incompatible": falta evidencia
        self.assertIsNone(r["campos"]["procesador"]["v"])
        self.assertEqual(core.installer_profile(self.db, "samsung-un28f4000ag")["modo"], "caracterizacion")

    def test_herencia_marca_origen(self):
        r = core.resolve(self.db, "sony-kdl-32r500c")
        self.assertEqual(r["campos"]["kernel_compatible"]["origen"], "modelo")
        p = core.resolve(self.db, "samsung-ue50f5000ak")
        self.assertEqual(p["campos"]["arquitectura"]["origen"], "desconocido")

    def test_busqueda(self):
        self.assertEqual(core.match(self.db, "SAMSUNG", "un28f4000ag"), ("samsung-un28f4000ag", "exacta"))
        self.assertEqual(core.match(self.db, "Sony", "KDL-32R304C")[0], "sony-kdl-32r304c")
        self.assertEqual(core.match(self.db, "Samsung", "UE40F5000AW"), ("samsung-ue50f5000ak", "patrón"))
        self.assertEqual(core.match(self.db, "Marca", "X")[0], None)

    def test_candidatos_solo_no_smart_y_ordenados(self):
        c = core.candidates(self.db)
        ids = [x["modelo"] for x in c]
        self.assertNotIn("sony-kdl-32r500c", ids)  # smart desconocido: no entra
        self.assertEqual(c, sorted(c, key=lambda x: (-x["puntos"], x["modelo"])))
        self.assertEqual(ids[0], "sony-kdl-32r300c")

    def test_indicadores_sin_porcentaje(self):
        i = core.indicators(self.db)
        self.assertEqual(i["mecanismos_verificados_tv_real"], 0)
        self.assertNotIn("%", json.dumps(i).replace("porcentaje", ""))

    def test_exportar(self):
        p = os.path.join(tempfile.mkdtemp(), "idx.json")
        idx = core.export(self.db, p)
        self.assertEqual(set(idx["modelos"]), set(self.db["models"]))
        self.assertTrue(json.load(open(p))["candidatos"])


class ReglasDeVeracidad(unittest.TestCase):
    def test_valor_sin_fuente_rechazado(self):
        hw = copia_datos()
        m = json.load(open(os.path.join(hw, "models", "sony-kdl-40r350c.json")))
        m["campos"]["procesador"] = {"v": "Cortex-A9", "src": []}
        escribir(hw, "models/sony-kdl-40r350c.json", m)
        errs = core.validate(core.load(hw))
        self.assertTrue(any("valor sin fuente" in e for e in errs), errs)

    def test_nivel_escrito_a_mano_rechazado(self):
        hw = copia_datos()
        m = json.load(open(os.path.join(hw, "models", "sony-kdl-40r350c.json")))
        m["nivel"] = "verificado_fisicamente"
        escribir(hw, "models/sony-kdl-40r350c.json", m)
        self.assertTrue(any("se deriva" in e for e in core.validate(core.load(hw))))

    def test_prueba_real_sin_registro_rechazada_y_con_registro_eleva(self):
        hw = copia_datos()
        s = json.load(open(os.path.join(hw, "sources.json")))
        s["sources"].append({"id": "tv-real-1", "tipo": "prueba_tv_real", "url": "local", "consultado": "2026-12-01", "afirma": "x"})
        escribir(hw, "sources.json", s)
        m = json.load(open(os.path.join(hw, "models", "sony-kdl-40r350c.json")))
        m["evidencia"] = ["tv-real-1"]
        escribir(hw, "models/sony-kdl-40r350c.json", m)
        self.assertTrue(any("registro" in e for e in core.validate(core.load(hw))))
        s["sources"][-1]["registro"] = "evidence/ficha.json"
        escribir(hw, "sources.json", s)
        db = core.load(hw)
        self.assertEqual(core.validate(db), [])
        self.assertEqual(core.resolve(db, "sony-kdl-40r350c")["nivel_validacion"], "verificado_fisicamente")

    def test_vinculo_sin_fuente_rechazado(self):
        hw = copia_datos()
        m = json.load(open(os.path.join(hw, "models", "sony-kdl-40r350c.json")))
        m["familia"] = "sony-2015-gn1s"
        escribir(hw, "models/sony-kdl-40r350c.json", m)
        self.assertTrue(any("vinculo_src" in e for e in core.validate(core.load(hw))))


class Arranque(unittest.TestCase):
    def setUp(self):
        self.db = core.load()

    def fam(self, mecs, **kw):
        return dict({"id": "f", "mecanismos": mecs}, **kw)

    def test_permanente_no_cuenta_como_via(self):
        f = self.fam([{"metodo": "firmware_update", "estado": "documentado", "src": ["mboot-intro"]}])
        self.assertEqual(core.boot_assessment(self.db, f)["estado"], "desconocida")

    def test_solo_reproduccion_no_es_via(self):
        f = self.fam([{"metodo": "media_playback", "estado": "documentado", "src": ["sony-r300c-manual"]}])
        self.assertEqual(core.boot_assessment(self.db, f)["estado"], "desconocida")

    def test_documentada_y_verificada(self):
        f = self.fam([{"metodo": "usb_boot", "estado": "documentado", "src": ["x"]}])
        self.assertEqual(core.boot_assessment(self.db, f)["estado"], "documentada_sin_probar")
        f = self.fam([{"metodo": "usb_boot", "estado": "verificado_tv_real", "src": ["x"]}])
        self.assertEqual(core.boot_assessment(self.db, f)["estado"], "verificada")

    def test_incompatibilidad_solo_con_evidencia(self):
        f = self.fam([], incompatibilidad_demostrada="bootloader firmado sin vía USB (fuente X)")
        self.assertEqual(core.boot_assessment(self.db, f)["estado"], "incompatibilidad_demostrada")

    def test_ediciones(self):
        self.assertEqual(core.choose_edition(self.db, "arm", 2048)["edicion"], "standard")
        self.assertEqual(core.choose_edition(self.db, "arm", 1024)["edicion"], "lite")
        self.assertEqual(core.choose_edition(self.db, "mips", 512)["edicion"], "nano")
        self.assertIsNone(core.choose_edition(self.db, "mips", 128)["edicion"])
        self.assertIsNone(core.choose_edition(self.db, None, 2048)["edicion"])

    def test_os_profile_imagen_misma_arquitectura_lleva_aviso(self):
        p = core.os_profile(self.db, "sony-kdl-32r300c")
        self.assertEqual(p["arquitectura"], "arm")  # heredada de la familia, leída del código de Sony
        self.assertTrue(p["arquitectura_origen"].startswith("heredado"))
        self.assertEqual(p["imagenes_misma_arquitectura"], [])  # aún no hay imagen ARM de USBTV OS
        self.assertIn("NO arranca", p["aviso"])


class KitCaracterizacion(unittest.TestCase):
    def test_plan_series_a_y_b(self):
        p = probe_kit.plan(10, False, {"libx264", "mpeg2video", "mpeg4"})
        a = [x for x in p if x["dir"] == "04-tasa-A-480p"]; b = [x for x in p if x["dir"] == "04-tasa-B-1080p"]
        self.assertEqual([x["tasa_mbps"] for x in a], list(probe_kit.TASAS_MBPS))
        self.assertEqual(len(a), len(b))
        self.assertFalse(any("hevc" in x["nombre"] for x in p))  # sin libx265 no se planifica

    def test_interpretar(self):
        def r(a, res): return {"archivo": a, "resultado": res}
        f = {"resultados": [r("04-tasa-A-480p/tasa-08mbps-480p.ts", "reproduce"), r("04-tasa-A-480p/tasa-12mbps-480p.ts", "entrecortado"),
                            r("04-tasa-B-1080p/tasa-08mbps-1080p.ts", "reproduce"), r("01-contenedores/h264-480p.mkv", "reproduce")]}
        i = probe_kit.interpretar(f)
        self.assertEqual((i["tasa_max_480p_mbps"], i["tasa_max_1080p_mbps"]), (8, 8))
        self.assertIn("USB", i["cuello_probable"])
        f["resultados"][0]["resultado"] = "reproduce"; f["resultados"][1]["resultado"] = "reproduce"
        self.assertIn("decodificador", probe_kit.interpretar(f)["cuello_probable"])

    @unittest.skipUnless(shutil.which("ffmpeg"), "falta ffmpeg")
    def test_generacion_real(self):
        d = tempfile.mkdtemp()
        m = probe_kit.build(d, secs=2, rapido=True)
        root = os.path.join(d, "USBTV-SONDA")
        for f in m["archivos"]:
            self.assertGreater(f["bytes"], 0, f["ruta"])
            self.assertTrue(os.path.exists(os.path.join(root, f["ruta"])))
        br = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=bit_rate", "-of", "csv=p=0",
                             os.path.join(root, "04-tasa-A-480p", "tasa-08mbps-480p.ts")], capture_output=True, text=True).stdout
        self.assertGreater(int(br), 6_000_000)  # la tasa pedida se cumple aproximadamente
        self.assertTrue(json.load(open(os.path.join(root, "ficha.json")))["resultados"])


class SondaGPL(unittest.TestCase):
    def tar(self):
        b = io.BytesIO()
        with tarfile.open(fileobj=b, mode="w:gz") as t:
            def add(n, s):
                data = s.encode(); i = tarfile.TarInfo(n); i.size = len(data); t.addfile(i, io.BytesIO(data))
            add("linux-3.10/Makefile", "VERSION = 3\nPATCHLEVEL = 10\nSUBLEVEL = 0\n")
            add("linux-3.10/arch/arm/mach-mt53xx/Kconfig", 'config MACH_MT5396\n\tbool "MediaTek MT5396(Cortex-A9 dual-core)"\n')
            add("linux-3.10/arch/arm/configs/tv_defconfig", "CONFIG_ARCH_MT5396=y\nCONFIG_SMP=y\nCONFIG_NR_CPUS=2\nCONFIG_FOO=y\n")
            add("u-boot/include/configs/tv.h", "#define CONFIG_CMD_USB\n#define CONFIG_CMD_FAT\n")
        b.seek(0); return b

    def test_analiza_tar_en_flujo(self):
        rep = gpl_probe.analyze_tar(self.tar())
        self.assertEqual(rep["kernel_version"], "3.10.0")
        self.assertIn("arm/mach-mt53xx", rep["mach_dirs"])
        self.assertEqual(rep["kconfig_machs"][0]["config"], "MACH_MT5396")
        self.assertIn("CONFIG_NR_CPUS=2", rep["defconfig_hallazgos"]["arch/arm/configs/tv_defconfig"])
        self.assertNotIn("CONFIG_FOO=y", rep["defconfig_hallazgos"]["arch/arm/configs/tv_defconfig"])
        self.assertEqual(set(rep["uboot_hallazgos"]["include/configs/tv.h"]), {"CONFIG_CMD_USB", "CONFIG_CMD_FAT"})
        self.assertTrue(any("mt53xx" in x for x in gpl_probe.resumen(rep)))

    def test_tar_anidado(self):
        interno = self.tar().getvalue()
        b = io.BytesIO()
        with tarfile.open(fileobj=b, mode="w:gz") as t:
            i = tarfile.TarInfo("linux-3.10-archive/linux-3.10.tar.gz"); i.size = len(interno)
            t.addfile(i, io.BytesIO(interno))
        b.seek(0)
        rep = gpl_probe.analyze_tar(b)
        self.assertEqual(rep["kernel_version"], "3.10.0")
        self.assertEqual(rep["anidados"], ["linux-3.10-archive/linux-3.10.tar.gz"])

    def test_url_con_espacios(self):
        got = gpl_probe.page_tarballs("https://oss.example/x.html", '<a href="/download/TV/Asia Pacific/linux-3.0-archive.tar.gz">k</a>')
        self.assertEqual(got, ["https://oss.example/download/TV/Asia%20Pacific/linux-3.0-archive.tar.gz"])

    def test_enlaces_de_pagina(self):
        html = '<a href="/dl/linux-3.10-archive.tar.gz">k</a><a href="busybox-1.15.3.tar.gz">b</a><a href="u-boot-2011.12-archive.tar.gz">u</a>'
        got = gpl_probe.page_tarballs("https://oss.example/Products/TV/x.html", html)
        self.assertEqual(got, ["https://oss.example/Products/TV/u-boot-2011.12-archive.tar.gz", "https://oss.example/dl/linux-3.10-archive.tar.gz"])


if __name__ == "__main__":
    unittest.main()
