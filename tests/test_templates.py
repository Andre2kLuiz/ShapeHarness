import unittest
from importlib import resources


class TemplatesTest(unittest.TestCase):
    def test_agents_do_pacote_tem_secao_proximo_passo(self):
        text = resources.files("shapeharness.templates").joinpath("AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("## Próximo passo", text)

    def test_slices_do_pacote_tem_secao_design(self):
        text = resources.files("shapeharness.templates").joinpath("SLICES.md").read_text(encoding="utf-8")
        self.assertIn("**Design:**", text)
        self.assertIn("**Componentes:**", text)
        self.assertIn("estados de tela", text)

    def test_subitens_de_estado_nao_viram_fatia(self):
        from shapeharness.models import parse_slices
        lines = [
            "# Fatias Verticais",
            "- [ ] **Fatia 1:** Lista.",
            "  - Estado vazio: texto.",
            "  - Erro: mensagem.",
        ]
        self.assertEqual(len(parse_slices(lines)), 1)
if __name__ == "__main__":
    unittest.main()