import unittest
from importlib import resources


class TemplatesTest(unittest.TestCase):
    def test_agents_do_pacote_tem_secao_proximo_passo(self):
        text = resources.files("shapeharness.templates").joinpath("AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("## Próximo passo", text)


if __name__ == "__main__":
    unittest.main()