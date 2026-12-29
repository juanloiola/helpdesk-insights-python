import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from helpdesk_insights import analisar, carregar_chamados  # noqa: E402

DADOS = os.path.join(os.path.dirname(__file__), "..", "data",
                     "chamados-exemplo.csv")


class TestAnalise(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.resumo = analisar(carregar_chamados(DADOS))

    def test_total_e_resolvidos(self):
        self.assertEqual(self.resumo["total"], 6)
        self.assertEqual(self.resumo["resolvidos"], 5)

    def test_categorias(self):
        self.assertEqual(self.resumo["por_categoria"]["rede"], 2)
        self.assertEqual(self.resumo["por_categoria"]["acesso"], 2)

    def test_fora_do_sla(self):
        ids = {item["id"] for item in self.resumo["fora_do_sla"]}
        # #3 baixa: 74h > 72h; #4 critica: 6h > 4h
        self.assertEqual(ids, {"3", "4"})


if __name__ == "__main__":
    unittest.main()
