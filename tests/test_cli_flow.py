import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from shapeharness import cli


class CliFlowTest(unittest.TestCase):
    """Executa main() de ponta a ponta num projeto temporário com .git."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        (self.root / ".git").mkdir()
        self.old_cwd = os.getcwd()
        os.chdir(self.root)

    def tearDown(self):
        os.chdir(self.old_cwd)
        self.tmp.cleanup()

    def run_cli(self, *args):
        """Roda o CLI com os argumentos dados e devolve o que foi impresso."""
        out = io.StringIO()
        old_argv = sys.argv
        sys.argv = ["shape", *args]
        try:
            with contextlib.redirect_stdout(out):
                cli.main()
        finally:
            sys.argv = old_argv
        return out.getvalue()

    def test_init_cria_gemini_md_com_bloco_do_shapeharness(self):
        self.run_cli("init")
        gemini = self.root / "GEMINI.md"
        self.assertTrue(gemini.exists())
        self.assertIn(cli.HOOK_BEGIN, gemini.read_text(encoding="utf-8"))

    def slices_text(self):
        return (self.root / ".solo" / "SLICES.md").read_text(encoding="utf-8")

    def test_init_cria_solo_e_templates(self):
        self.run_cli("init")
        for name in ("PITCH.md", "SLICES.md", "AGENTS.md"):
            self.assertTrue((self.root / ".solo" / name).exists(), name)
        self.assertTrue((self.root / ".cursorrules").exists())
        self.assertTrue((self.root / ".windsurfrules").exists())

    def test_init_nao_sobrescreve_solo_existente(self):
        self.run_cli("init")
        pitch = self.root / ".solo" / "PITCH.md"
        pitch.write_text("meu pitch", encoding="utf-8")
        output = self.run_cli("init")
        self.assertIn("já existe", output)
        self.assertEqual(pitch.read_text(encoding="utf-8"), "meu pitch")

    def test_status_inicial_mostra_zero_de_tres(self):
        self.run_cli("init")
        self.assertIn("0/3", self.run_cli("status"))

    def test_done_marca_a_fatia_e_atualiza_status(self):
        self.run_cli("init")
        self.run_cli("done", "2")
        self.assertIn("- [x] **Fatia 2", self.slices_text())
        self.assertIn("1/3", self.run_cli("status"))

    def test_done_fora_da_faixa_nao_altera_o_arquivo(self):
        self.run_cli("init")
        before = self.slices_text()
        output = self.run_cli("done", "99")
        self.assertIn("inválida", output)
        self.assertEqual(self.slices_text(), before)

    def test_prompt_next_escolhe_a_primeira_pendente(self):
        self.run_cli("init")
        self.run_cli("done", "1")
        output = self.run_cli("prompt", "next", "--no-copy")
        self.assertIn("Fatia 2", output)

    def test_prompt_builder_com_slice_fora_da_faixa(self):
        self.run_cli("init")
        output = self.run_cli("prompt", "builder", "-s", "7", "--no-copy")
        self.assertIn("inválida", output)

    def test_prompt_review_sem_copiar(self):
        self.run_cli("init")
        output = self.run_cli("prompt", "review", "--no-copy")
        self.assertIn("REVIEWER", output)

    def test_comando_sem_solo_orienta_a_rodar_init(self):
        output = self.run_cli("status")
        self.assertIn("shape init", output)

    def test_comando_de_subpasta_encontra_o_solo_da_raiz(self):
        self.run_cli("init")
        sub = self.root / "src" / "app"
        sub.mkdir(parents=True)
        os.chdir(sub)
        self.assertIn("0/3", self.run_cli("status"))

    def test_cycle_com_yes_arquiva_e_reseta(self):
        self.run_cli("init")
        self.run_cli("done", "1")
        self.run_cli("cycle", "v1", "--yes")
        self.assertTrue((self.root / ".solo" / "archive" / "v1" / "SLICES.md").exists())
        self.assertIn("0/3", self.run_cli("status"))

    def test_cycle_sem_confirmacao_cancelado_nao_arquiva(self):
        self.run_cli("init")
        with mock.patch("builtins.input", return_value="n"):
            output = self.run_cli("cycle", "v1")
        self.assertIn("cancelada", output)
        self.assertFalse((self.root / ".solo" / "archive").exists())

    def test_hooks_preserva_regras_do_usuario(self):
        self.run_cli("init")
        rules = self.root / ".cursorrules"
        rules.write_text("minhas regras\n", encoding="utf-8")
        self.run_cli("hooks")
        content = rules.read_text(encoding="utf-8")
        self.assertIn("minhas regras", content)
        self.assertIn(cli.HOOK_BEGIN, content)
    def test_prompt_todos_os_agentes_funcionam(self):
        self.run_cli("init")
        for agent in ("shaper", "slicer", "review"):
            output = self.run_cli("prompt", agent, "--no-copy")
            self.assertIn(agent.upper(), output)
        output = self.run_cli("prompt", "builder", "-s", "1", "--no-copy")
        self.assertIn("BUILDER (Fatia 1)", output)

    def test_prompt_next_com_ciclo_concluido_avisa(self):
        self.run_cli("init")
        for n in (1, 2, 3):
            self.run_cli("done", str(n))
        output = self.run_cli("prompt", "next", "--no-copy")
        self.assertIn("concluídas", output)
        self.assertIn("shape cycle", output)
        self.assertNotIn("AGENTE", output)

    def test_prompt_builder_sem_fatia_com_ciclo_concluido_avisa(self):
        self.run_cli("init")
        for n in (1, 2, 3):
            self.run_cli("done", str(n))
        output = self.run_cli("prompt", "builder", "--no-copy")
        self.assertIn("concluídas", output)
        self.assertNotIn("AGENTE", output)

    def test_done_mostra_proximo_passo(self):
        self.run_cli("init")
        output = self.run_cli("done", "1")
        self.assertIn("Próximo passo: shape prompt next", output)

    def test_done_da_ultima_fatia_sugere_cycle(self):
        self.run_cli("init")
        for n in (1, 2):
            self.run_cli("done", str(n))
        output = self.run_cli("done", "3")
        self.assertIn("shape cycle", output)
        self.assertNotIn("shape prompt next", output)

    def test_cycle_confirmacao_explica_ciclo_e_sugere_proximo_nome(self):
        self.run_cli("init")
        with mock.patch("builtins.input", return_value="n"):
            output = self.run_cli("cycle", "v2")
        self.assertIn("fechando o ciclo 'v2'", output)
        self.assertIn("shape cycle v3", output)

    def test_cycle_alerta_ciclo_vazio_sem_yes(self):
        self.run_cli("init")
        with mock.patch("builtins.input", return_value="n"):
            output = self.run_cli("cycle", "v1")
        self.assertIn("parece vazio", output)
        self.assertFalse((self.root / ".solo" / "archive" / "v1").exists())

    def test_cycle_com_yes_arquiva_ciclo_vazio(self):
        self.run_cli("init")
        self.run_cli("cycle", "v1", "--yes")
        self.assertTrue((self.root / ".solo" / "archive" / "v1").exists())
if __name__ == "__main__":
    unittest.main()