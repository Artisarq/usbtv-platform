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


class TestAuditoria(unittest.TestCase):
    def test_auditoria_sin_fallas(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "audit_governance.py"), "--sin-red"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
