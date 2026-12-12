import unittest

from shapeharness.models import AGENTS


class AgentsRegistryTest(unittest.TestCase):
    def test_registro_tem_os_quatro_agentes(self):
        self.assertEqual(set(AGENTS), {"shaper", "slicer", "builder", "review"})

    def test_builder_exige_fatia(self):
        with self.assertRaises(ValueError):
            AGENTS["builder"].render()

    def test_builder_substitui_numero_da_fatia(self):
        text = AGENTS["builder"].render(3)
        self.assertIn("Implemente APENAS a Fatia 3 de ponta a ponta", text)
        self.assertNotIn("{slice}", text)

    def test_agentes_sem_fatia_ignoram_numero(self):
        self.assertEqual(AGENTS["shaper"].render(), AGENTS["shaper"].template)

    def test_chaves_no_texto_nao_quebram_render(self):
        agent = AGENTS["review"].__class__(name="x", template="use {json} aqui")
        self.assertEqual(agent.render(), "use {json} aqui")

    def test_todos_os_agentes_sugerem_proximo_passo(self):
        for name, agent in AGENTS.items():
            with self.subTest(agent=name):
                slice_num = 1 if agent.needs_slice else None
                self.assertIn("Próximo passo", agent.render(slice_num))
if __name__ == "__main__":
    unittest.main()