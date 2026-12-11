import unittest

from shapeharness.models import parse_slices


class SliceSectionsTest(unittest.TestCase):
    def test_aceita_secao_de_nivel_2(self):
        lines = ["## Fatias", "- [ ] a", "- [x] b"]
        self.assertEqual(len(parse_slices(lines)), 2)

    def test_secao_e_case_insensitive(self):
        lines = ["# fatias verticais", "- [ ] a"]
        self.assertEqual(len(parse_slices(lines)), 1)

    def test_proximo_cabecalho_encerra_a_secao(self):
        lines = [
            "# Fatias",
            "- [ ] a",
            "## Rabbit Holes",
            "- [ ] risco que não é fatia",
        ]
        slices = parse_slices(lines)
        self.assertEqual(len(slices), 1)
        self.assertEqual(slices[0].title, "a")

    def test_checkbox_antes_da_secao_nao_conta(self):
        lines = [
            "# Stack",
            "- [ ] item de stack",
            "# Fatias",
            "- [ ] a",
        ]
        slices = parse_slices(lines)
        self.assertEqual(len(slices), 1)
        self.assertEqual(slices[0].title, "a")

    def test_sem_secao_conta_todos(self):
        lines = ["- [ ] a", "## Outro", "- [x] b"]
        self.assertEqual(len(parse_slices(lines)), 2)

    def test_numeracao_continua_apos_cabecalho_de_nivel_2_dentro_da_secao(self):
        lines = ["# Fatias", "- [ ] a", "## Detalhe", "- [ ] b"]
        slices = parse_slices(lines)
        self.assertEqual(len(slices), 1)


if __name__ == "__main__":
    unittest.main()