"""Pruebas de gobernanza (enmienda E01, R051-R062)."""
import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("bd", ROOT / "governance" / "build_directive.py")
bd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bd)


class TestDirectiva(unittest.TestCase):
    def test_enmienda_tiene_20_secciones(self):
        txt = (ROOT / "governance" / "fuentes" / "E01.txt").read_text()
        self.assertEqual(len(bd.secciones(txt)), 20)

    def test_smartv_se_reemplaza_y_queda_anotado(self):
        out = bd.anotar("Este botón deberá dirigir a https://smarTV.usbtv.win", "D13")
        self.assertIn("https://app.usbtv.win", out)
        self.assertNotIn("https://smarTV", out)
        self.assertIn("⟦E01§3", out)

    def test_d14_se_conserva_literal(self):
        out = bd.anotar("cambia traslado de la plataforma funcional a smarTV.usbtv.win a app.usbtv.win", "D14")
        self.assertIn("smarTV.usbtv.win a app.usbtv.win", out)
        self.assertIn("registro histórico", out)

    def test_clausula_de_autorizacion_ordinaria_queda_enmendada(self):
        out = bd.anotar("La publicación productiva y los cambios de DNS deberán realizarse cuando exista la autorización correspondiente.", "D11")
        self.assertIn("E01§7: enmendado", out)

    def test_limite_de_firmware_sigue_vigente(self):
        out = bd.anotar("No modificar firmware sin autorización específica.", "D02")
        self.assertIn("E01§11: límite vigente", out)

    def test_directiva_versionada_esta_al_dia(self):
        r = subprocess.run([sys.executable, str(ROOT / "governance" / "build_directive.py"), "--check"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_requisitos_r051_a_r062_completos(self):
        req = json.loads((ROOT / "governance" / "requisitos_protegidos.json").read_text())
        ids = [q["id"] for q in req["requisitos"]]
        self.assertEqual(ids, [f"R{n:03d}" for n in range(51, 63)])
        for q in req["requisitos"]:
            for campo in ("criterios_aceptacion", "pruebas", "secciones", "evidencia", "estado"):
                self.assertTrue(q.get(campo), f"{q['id']} sin {campo}")
            self.assertIn(q["estado"], req["estados_validos"])


class TestEspecificacion(unittest.TestCase):
    def test_conteos_de_la_especificacion_integral(self):
        e = json.loads((ROOT / "governance" / "especificacion.json").read_text())
        self.assertEqual(sorted(e["secciones"]), [f"S{i:03d}" for i in range(1, 101)])
        self.assertTrue(all(v["prueba"] == "T" + k[1:] for k, v in e["secciones"].items()))
        self.assertEqual(sorted(e["requisitos"]), [f"R{i:03d}" for i in range(1, 63)])
        self.assertEqual(len(e["entregables"]), 58)
        self.assertEqual(len(e["quality_gates"]), 12)
        self.assertEqual(len(e["lineas"]), 12)
        self.assertEqual(e["capturas_previstas"], 112)

    def test_fuente_o01_sin_ruta_local(self):
        self.assertNotIn("/Users/", (ROOT / "governance" / "fuentes" / "O01.txt").read_text())

    def test_directiva_oficial_o02(self):
        o = json.loads((ROOT / "governance" / "directiva_oficial.json").read_text())
        self.assertEqual(sorted(o["secciones"]), [f"S{i:03d}" for i in range(1, 101)])
        self.assertTrue(all(v["procedimiento"] for v in o["secciones"].values()))
        self.assertEqual(sorted(o["parte3"]), [str(n) for n in range(121, 136)])
        self.assertEqual(sorted(o["requisitos_adicionales"]), [f"R{n:03d}" for n in range(63, 76)])
        self.assertEqual(sorted(o["entregables_adicionales"]), [f"D{n}" for n in range(59, 66)])
        self.assertEqual(o["comparacion_con_O01"]["diferencias_de_contenido"], [])
        self.assertNotIn("/Users/", (ROOT / "governance" / "fuentes" / "O02.md").read_text())

    def test_directiva_ampliada_o03(self):
        o = json.loads((ROOT / "governance" / "directiva_oficial.json").read_text())
        self.assertEqual(o["fuente_id"], "O03")
        self.assertTrue(o["comparacion_con_O02"]["partes_I_a_III_identicas"])
        self.assertEqual(sorted(o["parte4"]), [str(n) for n in range(136, 152)])
        self.assertEqual(o["catalogos"], {"RF": 150, "HU": 150, "RNF": 72, "KPI": 24, "KRI": 22})
        self.assertEqual(sorted(o["requisitos_notbrowser"]), [f"R{n:03d}" for n in range(76, 86)])
        self.assertEqual(sorted(o["entregables_notbrowser"]), [f"D{n}" for n in range(66, 73)])
        self.assertNotIn("/Users/", (ROOT / "governance" / "fuentes" / "O03.md").read_text())
        rf = json.loads((ROOT / "governance" / "registros" / "FUNCTIONAL_REQUIREMENTS.json").read_text())["filas"]
        # Estado inicial "no auditado" (§146); solo cambia a un estado de E01 §13 y con evidencia registrada.
        estados = {"no auditado", "No iniciado", "En investigación", "En implementación", "En pruebas", "En corrección",
                   "En integración", "En auditoría", "Bloqueado con evidencia", "Aprobado", "Publicado", "Verificado en producción"}
        for x in rf:
            self.assertIn(x["estado"], estados, x["ID"])
            if x["estado"] != "no auditado":
                self.assertTrue(x.get("evidencia"), x["ID"])
        self.assertIn("Congelamiento de la directiva hasta producción", (ROOT / "USBTV_MASTER_DIRECTIVE.md").read_text())

    def test_matriz_r001_r050(self):
        m = json.loads((ROOT / "governance" / "REQUIREMENTS_TRACEABILITY_MATRIX.json").read_text())
        ids = [r["id"] for r in m["requisitos"]]
        self.assertEqual(ids, [f"R{i:03d}" for i in range(1, 76) if not 51 <= i <= 62] + [f"R{i:03d}" for i in range(76, 86)])
        for r in m["requisitos"]:
            self.assertIn(r["resultado"], {"Cumplido", "Parcial", "Pendiente"})
            self.assertTrue(r["evidencia"])
            if r["resultado"] != "Cumplido":
                self.assertTrue(r["falta"], r["id"])
            # Nada se declara cumplido en hardware real sin evidencia física (R062).
            if r["nivel"] in {"hardware_real", "integral"}:
                self.assertNotEqual(r["resultado"], "Cumplido", r["id"])


class TestAuditoria(unittest.TestCase):
    def test_auditoria_sin_fallas(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "audit_governance.py"), "--sin-red"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
