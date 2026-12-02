"""Tests del modo backlog local de backlog-seeder (FEAT-001 T-2, AB#45995).

Correr desde la raíz del repo: python tests/test_plan_backlog_local.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "plugins" / "axxon-strategize-suite" / "skills" / "backlog-seeder" / "scripts"
PLAN = SCRIPTS / "plan_backlog.py"
sys.path.insert(0, str(SCRIPTS))
import backlog_local as bl  # noqa: E402
import plan_backlog as pb  # noqa: E402

FILAS = [
    {"proceso_bpc": "10.15 · Gestionar originación", "enfoque": "Configuración + Customización", "peso": 13},
    {"proceso_bpc": "20.30 · Atender casos", "enfoque": "OOTB", "peso": 5},
]


def correr(*args: str, cwd: Path) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k != "ADO_PROCESS"}
    env["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run([sys.executable, str(PLAN), *args], cwd=cwd, capture_output=True,
                          text=True, encoding="utf-8", env=env)


class Local(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        (self.dir / "backlog.json").write_text(json.dumps(FILAS, ensure_ascii=False), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_sin_ado_escribe_backlog_local_valido(self):
        r = correr("--backlog-json", "backlog.json", "--local", "--nombre-proyecto", "Prueba", cwd=self.dir)
        self.assertEqual(r.returncode, 0, r.stderr)
        ruta = self.dir / ".d365-backlog" / "backlog.json"
        backlog = bl.cargar(ruta)
        self.assertEqual(bl.validar(backlog), [])
        self.assertEqual([e["id"] for e in backlog["epicas"]], ["EP-01", "EP-02"])
        self.assertEqual(backlog["epicas"][0]["peso_fase0"], 13)
        self.assertEqual(len(backlog["historias"]), 3)  # 2 candidatas + 1
        self.assertTrue(all(h["tipo"] == "candidata" and h["estado"] == "borrador" for h in backlog["historias"]))
        self.assertTrue((self.dir / ".d365-backlog" / "backlog.md").exists())
        self.assertEqual(json.loads(r.stdout)["fuente"], "local")

    def test_correr_dos_veces_no_duplica(self):  # mutación de T-2
        correr("--backlog-json", "backlog.json", "--local", cwd=self.dir)
        r = correr("--backlog-json", "backlog.json", "--local", cwd=self.dir)
        self.assertEqual(r.returncode, 0, r.stderr)
        salida = json.loads(r.stdout)
        self.assertEqual(salida["agregadas"], [])
        self.assertEqual(len(salida["ya_estaban"]), 2)
        self.assertEqual(salida["epicas_total"], 2)
        self.assertEqual(salida["historias_total"], 3)

    def test_fila_nueva_sigue_la_numeracion(self):
        correr("--backlog-json", "backlog.json", "--local", cwd=self.dir)
        (self.dir / "mas.json").write_text(json.dumps([{"proceso_bpc": "30.10 · Facturar", "enfoque": "Integración", "peso": 8}]), encoding="utf-8")
        r = correr("--backlog-json", "mas.json", "--local", cwd=self.dir)
        salida = json.loads(r.stdout)
        self.assertEqual(salida["agregadas"], ["EP-03"])
        backlog = bl.cargar(self.dir / ".d365-backlog" / "backlog.json")
        self.assertEqual(backlog["historias"][-1]["id"], "US-04")

    def test_proceso_invalido_no_escribe(self):
        r = correr("--backlog-json", "backlog.json", "--local", "--process", "kanban", cwd=self.dir)
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse((self.dir / ".d365-backlog" / "backlog.json").exists())


class ErroresClaros(unittest.TestCase):  # code-review PR 4631
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        (self.dir / "backlog.json").write_text(json.dumps(FILAS, ensure_ascii=False), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_backlog_existente_invalido_da_error_claro(self):
        correr("--backlog-json", "backlog.json", "--local", cwd=self.dir)
        ruta = self.dir / ".d365-backlog" / "backlog.json"
        b = json.loads(ruta.read_text(encoding="utf-8")); b["historias"][0]["id"] = "US-1a"
        ruta.write_text(json.dumps(b, ensure_ascii=False), encoding="utf-8")
        r = correr("--backlog-json", "backlog.json", "--local", cwd=self.dir)
        self.assertEqual(r.returncode, 1)
        self.assertIn("ya es inválido", r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_proceso_distinto_del_guardado_es_error(self):
        correr("--backlog-json", "backlog.json", "--local", "--process", "agile", cwd=self.dir)
        r = correr("--backlog-json", "backlog.json", "--local", "--process", "scrum", cwd=self.dir)
        self.assertEqual(r.returncode, 1)
        self.assertIn("'agile'", r.stderr)
        self.assertEqual(bl.cargar(self.dir / ".d365-backlog" / "backlog.json")["proceso"], "agile")

    def test_mismo_proceso_sin_distinguir_mayusculas(self):
        correr("--backlog-json", "backlog.json", "--local", cwd=self.dir)
        ruta = self.dir / ".d365-backlog" / "backlog.json"
        b = json.loads(ruta.read_text(encoding="utf-8")); b["proceso"] = "Agile"
        ruta.write_text(json.dumps(b, ensure_ascii=False), encoding="utf-8")
        r = correr("--backlog-json", "backlog.json", "--local", "--process", "agile", cwd=self.dir)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_fila_sin_proceso_bpc_en_los_dos_modos(self):
        (self.dir / "mala.json").write_text(json.dumps([{"enfoque": "OOTB", "peso": 3}]), encoding="utf-8")
        for args in (("--local",), ("--process", "agile")):
            r = correr("--backlog-json", "mala.json", *args, cwd=self.dir)
            self.assertEqual(r.returncode, 1)
            self.assertIn("fila 1: falta proceso_bpc", r.stderr)
            self.assertNotIn("Traceback", r.stderr)

    def test_fuente_cuenta_pendientes_en_otra_ruta(self):
        correr("--backlog-json", "backlog.json", "--local", "otra/backlog.json", cwd=self.dir)
        r = correr("--fuente", "--mcp", "si", "--organizacion", "O", "--project", "P",
                   "--backlog", "otra/backlog.json", cwd=self.dir)
        self.assertEqual(json.loads(r.stdout)["pendientes_locales"], 5)


class Fuente(unittest.TestCase):
    def test_reglas(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            self.assertEqual(json.loads(correr("--fuente", "--mcp", "si", cwd=d).stdout)["fuente"], "local")
            (d / ".d365-project.md").write_text("# P\n\n## Azure DevOps\n- Organización: AXX\n- Project: Cliente\n", encoding="utf-8")
            self.assertEqual(json.loads(correr("--fuente", "--mcp", "si", cwd=d).stdout)["fuente"], "ado")
            self.assertEqual(json.loads(correr("--fuente", "--mcp", "no", cwd=d).stdout)["fuente"], "local")
            r = correr("--fuente", "--mcp", "si", "--organizacion", "O", "--project", "P", cwd=d)
            self.assertIn("O / P", json.loads(r.stdout)["motivo"])

    def test_ado_con_pendientes_locales_lo_informa(self):  # mutación de T-2: no publicar sin avisar
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "backlog.json").write_text(json.dumps(FILAS, ensure_ascii=False), encoding="utf-8")
            correr("--backlog-json", "backlog.json", "--local", cwd=d)
            r = correr("--fuente", "--mcp", "si", "--organizacion", "O", "--project", "P", cwd=d)
            self.assertEqual(json.loads(r.stdout)["pendientes_locales"], 5)

    def test_fuente_sin_mcp_es_error(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertNotEqual(correr("--fuente", cwd=Path(d)).returncode, 0)


class Pendientes(unittest.TestCase):
    def test_cuenta_solo_borradores(self):
        b = bl.vacio("P")
        b["epicas"] = [{"id": "EP-01", "titulo": "x", "estado": "publicada", "ado_id": 1, "hash_publicado": "h"}]
        b["historias"] = [{"id": "US-01", "epica": "EP-01", "tipo": "candidata", "titulo": "a", "estado": "reemplazada"},
                          {"id": "US-02", "epica": "EP-01", "tipo": "real", "titulo": "b", "estado": "borrador"}]
        self.assertEqual(pb.pendientes(b), ["US-02"])

    def test_sin_backlog_local(self):
        with tempfile.TemporaryDirectory() as d:
            r = correr("--pendientes", cwd=Path(d))
            self.assertEqual(json.loads(r.stdout), {"pendientes": []})


class AdoSinCambios(unittest.TestCase):
    def test_plan_mcp_igual_que_antes(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "backlog.json").write_text(json.dumps(FILAS, ensure_ascii=False), encoding="utf-8")
            r = correr("--backlog-json", "backlog.json", "--process", "agile", cwd=d)
            self.assertEqual(r.returncode, 0, r.stderr)
            plan = json.loads(r.stdout)
            self.assertEqual(plan, pb.build_plan(FILAS, pb.get_process("agile")))
            self.assertFalse((d / ".d365-backlog").exists())

    def test_ado_sin_process_sigue_siendo_error(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "backlog.json").write_text(json.dumps(FILAS), encoding="utf-8")
            self.assertNotEqual(correr("--backlog-json", "backlog.json", cwd=d).returncode, 0)


if __name__ == "__main__":
    unittest.main(verbosity=1)
