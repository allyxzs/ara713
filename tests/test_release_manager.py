import json
import os
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from release_manager import core  # noqa: E402
from release_manager.cli import main  # noqa: E402
from release_manager.server import criar_servidor  # noqa: E402


class TestSemver(unittest.TestCase):
    def test_parse_e_tag(self):
        v = core.analisar_versao("v2.3.1-rc.2+build5")
        self.assertEqual(str(v), "2.3.1-rc.2+build5")
        self.assertEqual(v.tag, "v2.3.1-rc.2")

    def test_invalida(self):
        for ruim in ["2.3", "02.3.1", "a.b.c", "2.3.1-"]:
            with self.assertRaises(ValueError):
                core.analisar_versao(ruim)

    def test_bumps(self):
        self.assertEqual(str(core.bump("2.3.1", "major")), "3.0.0")
        self.assertEqual(str(core.bump("2.3.1", "minor")), "2.4.0")
        self.assertEqual(str(core.bump("2.3.1", "patch")), "2.3.2")
        self.assertEqual(str(core.bump("2.3.1", "prerelease")), "2.3.2-rc.1")
        self.assertEqual(str(core.bump("2.3.2-rc.1", "prerelease")), "2.3.2-rc.2")

    def test_precedencia_semver(self):
        ordem = ["1.0.0-alpha", "1.0.0-alpha.1", "1.0.0-alpha.beta", "1.0.0-beta",
                 "1.0.0-beta.2", "1.0.0-beta.11", "1.0.0-rc.1", "1.0.0"]
        for a, b in zip(ordem, ordem[1:]):
            self.assertEqual(core.comparar(a, b), -1, (a, b))
        self.assertEqual(core.comparar("1.0.0+build", "1.0.0"), 0)

    def test_validar_tag(self):
        self.assertTrue(core.validar_tag("v2.4.0"))
        self.assertFalse(core.validar_tag("2.4.0"))
        self.assertFalse(core.validar_tag("v2.4.0+build"))


class TestPlano(unittest.TestCase):
    def test_plano_demo(self):
        p = core.plano("2.3.1", "minor", "notas")
        self.assertEqual(p["nova"], "2.4.0")
        self.assertEqual(p["tag"], "v2.4.0")
        self.assertEqual(p["branch"], "release/2.4.x")
        self.assertEqual(len(p["passos"]), 7)

    def test_cadencia_demo(self):
        c = core.cadencia(core.DEMO_RELEASES)
        self.assertEqual(c["releases"], 6)
        self.assertEqual(c["commits_total"], 224)
        self.assertEqual(c["intervalos_dias"], [21, 19, 14, 21, 14])
        self.assertEqual(c["mediana_dias"], 19)

    def test_checksum_estavel(self):
        self.assertEqual(core.checksum("notas-2.4.0"), core.checksum(b"notas-2.4.0"))
        self.assertEqual(len(core.checksum("x")), 64)

    def test_grafico_deterministico(self):
        self.assertEqual(core.grafico_svg(), core.grafico_svg())
        self.assertIn("224 commits", core.grafico_svg())

    def test_cli_bump(self):
        self.assertEqual(main(["bump", "2.3.1", "minor"]), 0)
        self.assertEqual(main(["comando-que-nao-existe"]), 2)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(0)
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{caminho}", timeout=5) as r:
            return r.read().decode("utf-8")

    def test_health(self):
        d = json.loads(self._get("/api/health"))
        self.assertTrue(d["ok"])
        self.assertEqual(d["porta"], 7130)

    def test_demo_e_pagina(self):
        self.assertEqual(json.loads(self._get("/api/demo"))["plano"]["nova"], "2.4.0")
        self.assertIn("RELEASE MANAGER", self._get("/"))

    def test_plano_post(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/plano",
            data=json.dumps({"atual": "1.9.9", "tipo": "major", "projeto": "x"}).encode(),
            headers={"content-type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=5) as r:
            self.assertEqual(json.loads(r.read())["nova"], "2.0.0")


if __name__ == "__main__":
    unittest.main()
