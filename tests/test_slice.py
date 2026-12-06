
import unittest

from shape_harness.models import Slice, parse_slices
from shape_harness.models.slice import mark_done, next_pending

SAMPLE = """# Stack & Regras
- **Tech:** Python + Streamlit
- [ ] item solto fora da seção, não é fatia

# Fatias Verticais (Executar 1 por vez)
- [ ] **Fatia 1 (Caminho Feliz):** fluxo principal
- [x] **Fatia 2 (Persistência):** salvar dados
- [X] **Fatia 3 (Deploy):** publicar
""".splitlines()


class ParseSlicesTest(unittest.TestCase):
    def test_conta_apenas_checkboxes_da_secao_de_fatias(self):
        slices = parse_slices(SAMPLE)
        self.assertEqual(len(slices), 3)

    def test_numeracao_comeca_em_1_e_e_sequencial(self):
        slices = parse_slices(SAMPLE)
        self.assertEqual([s.number for s in slices], [1, 2, 3])

    def test_reconhece_concluidas_com_x_minusculo_e_maiusculo(self):
        slices = parse_slices(SAMPLE)
        self.assertEqual([s.done for s in slices], [False, True, True])

    def test_guarda_a_posicao_da_linha(self):
        slices = parse_slices(SAMPLE)
        self.assertEqual(SAMPLE[slices[0].line_index], "- [ ] **Fatia 1 (Caminho Feliz):** fluxo principal")

    def test_titulo_sem_checkbox(self):
        slices = parse_slices(SAMPLE)
        self.assertEqual(slices[0].title, "**Fatia 1 (Caminho Feliz):** fluxo principal")

    def test_sem_secao_conta_todos_os_checkboxes(self):
        lines = ["- [ ] a", "- [x] b"]
        self.assertEqual(len(parse_slices(lines)), 2)

    def test_arquivo_vazio(self):
        self.assertEqual(parse_slices([]), [])


class MarkDoneTest(unittest.TestCase):
    def test_marca_somente_a_fatia_escolhida(self):
        lines = SAMPLE[:]
        slices = parse_slices(lines)
        updated = mark_done(lines, slices[0])
        self.assertEqual(parse_slices(updated)[0].done, True)
        self.assertEqual(parse_slices(updated)[1].done, True)
        self.assertEqual(lines, SAMPLE)  # a entrada não é alterada

    def test_nao_altera_linhas_fora_da_fatia(self):
        slices = parse_slices(SAMPLE)
        updated = mark_done(SAMPLE, slices[0])
        changed = [i for i, (a, b) in enumerate(zip(SAMPLE, updated)) if a != b]
        self.assertEqual(changed, [slices[0].line_index])


class NextPendingTest(unittest.TestCase):
    def test_primeira_pendente(self):
        slices = parse_slices(SAMPLE)
        self.assertEqual(next_pending(slices).number, 1)

    def test_none_quando_tudo_concluido(self):
        lines = ["# Fatias", "- [x] a", "- [X] b"]
        self.assertIsNone(next_pending(parse_slices(lines)))


if __name__ == "__main__":
    unittest.main()