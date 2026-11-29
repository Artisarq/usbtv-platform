"""Pruebas unitarias del Compatibility Engine: reglas de estado y coincidencia de modelos."""
import os, sys, tempfile, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "compatibility"))
import engine

def ev(kind, result): return {"kind": kind, "result": result}

class TestRules(unittest.TestCase):
    M = {"exec_mechanism": "usb_app_loader", "restriction_conflicts": None}
    def test_docs_only_is_experimental(self):
        self.assertEqual(engine.derive_state(self.M, [ev("fuente_secundaria", "apoya")])[0], "compatibilidad_experimental")
    def test_emulated_never_verifies(self):
        s = engine.derive_state(self.M, [ev("prueba_emulada", "exito"), ev("prueba_hardware_equivalente", "exito")])[0]
        self.assertEqual(s, "pendiente_investigacion")
    def test_real_tv(self):
        self.assertEqual(engine.derive_state(self.M, [ev("prueba_tv_real", "exito")])[0], "compatible_verificado")
        self.assertEqual(engine.derive_state(self.M, [ev("prueba_tv_real", "parcial")])[0], "compatible_parcial")
    def test_conflicts(self):
        m = dict(self.M, restriction_conflicts="modifica bootloader")
        self.assertEqual(engine.derive_state(m, [ev("prueba_tv_real", "exito")])[0], "incompatible_restricciones")
    def test_no_mechanism(self):
        self.assertEqual(engine.derive_state({"exec_mechanism": "ninguno"}, [ev("comunidad", "apoya")])[0], "pendiente_investigacion")

class TestDB(unittest.TestCase):
    def setUp(self):
        self.db = os.path.join(tempfile.mkdtemp(), "t.db")
        self.con = engine.init_db(self.db)
    def test_seed_has_no_verified(self):
        self.assertFalse([m for m in engine.all_models(self.con) if m["state"] in ("compatible_verificado", "compatible_parcial")])
    def test_every_doc_evidence_has_url(self):
        for m in engine.all_models(self.con):
            for e in m["evidence"]:
                if e["kind"] in engine.DOC_KINDS:
                    self.assertTrue(e["url"], (m["id"], e["claim"]))
    def test_match(self):
        r = engine.match(self.con, "samsung", "UE40F6400")
        self.assertEqual((r[0]["id"], r[0]["match"]), ("samsung-orsay-2013-2014-f-h", "patron_familia"))
        r = engine.match(self.con, "Samsung", "UN55RU7100")
        self.assertEqual(r[0]["id"], "samsung-tizen-j-to-t")
        self.assertEqual(engine.match(self.con, "MarcaInexistente", "X1"), [])
    def test_match_samsung_por_ano(self):
        r = engine.match(self.con, "Samsung", "UE40ES6800")
        self.assertEqual((r[0]["id"], r[0]["state"]), ("samsung-orsay-2012-e", "compatibilidad_experimental"))
        self.assertEqual(engine.match(self.con, "Samsung", "UE40D5000")[0]["id"], "samsung-smarttv-2011-d")
        self.assertEqual(engine.match(self.con, "Samsung", "UE40C6710")[0]["id"], "samsung-internettv-2010")
    def test_tv_piloto_no_smart(self):
        r = engine.match(self.con, "Samsung", "UN28F4000AG")
        self.assertEqual((r[0]["id"], r[0]["match"], r[0]["state"]), ("samsung-un28f4000-piloto", "exacta", "pendiente_investigacion"))
        self.assertFalse([x for x in r if x["id"] == "samsung-orsay-2013-2014-f-h" and x["match"] != "debil_solo_fabricante"])
    def test_vidaa_viola_restricciones(self):
        con = self.con
        m = engine.model_with_state(con, "hisense-vidaa")
        self.assertEqual(m["state"], "incompatible_restricciones")
    def test_match_lg_netcast(self):
        r = engine.match(self.con, "LG", "42LM6200")
        self.assertEqual((r[0]["id"], r[0]["match"]), ("lg-netcast-usb-test", "patron_familia"))
        self.assertEqual(r[0]["state"], "compatibilidad_experimental")
    def test_add_real_evidence_changes_state(self):
        engine.add_evidence(self.con, "samsung-tizen-j-to-t", "prueba_tv_real", "exito", "prueba ficticia de unidad")
        self.assertEqual(engine.model_with_state(self.con, "samsung-tizen-j-to-t")["state"], "compatible_verificado")

if __name__ == "__main__":
    unittest.main(verbosity=2)
