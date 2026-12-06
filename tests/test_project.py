
from shapeharness import cli
import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from shapeharness import cli

class ProjectRootTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name).resolve()

    def tearDown(self):
        self.tmp.cleanup()

    def test_encontra_solo_em_diretorio_pai(self):
        (self.base / ".solo").mkdir()
        sub = self.base / "a" / "b"
        sub.mkdir(parents=True)
        self.assertEqual(cli.find_project_root(sub), self.base)

    def test_para_na_raiz_do_git_sem_usar_solo_de_fora(self):
        (self.base / ".git").mkdir()
        sub = self.base / "sub"
        sub.mkdir()
        self.assertIsNone(cli.find_project_root(sub))

    def test_solo_na_mesma_pasta_do_git_e_encontrado(self):
        (self.base / ".git").mkdir()
        (self.base / ".solo").mkdir()
        self.assertEqual(cli.find_project_root(self.base), self.base)


class StartNewCycleTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        solo = self.root / ".solo"
        solo.mkdir()
        for name, content in cli.TEMPLATES.items():
            (solo / name).write_text(content, encoding="utf-8")
        cli.set_project_root(self.root)

    def tearDown(self):
        self.tmp.cleanup()

    def _run_cycle(self, name, assume_yes=True):
        with contextlib.redirect_stdout(io.StringIO()):
            cli.start_new_cycle(name, assume_yes=assume_yes)

    def test_arquiva_ciclo_e_restaura_templates(self):
        (self.root / ".solo" / "PITCH.md").write_text("pitch antigo", encoding="utf-8")
        self._run_cycle("v1")
        archived = self.root / ".solo" / "archive" / "v1" / "PITCH.md"
        self.assertEqual(archived.read_text(encoding="utf-8"), "pitch antigo")
        self.assertEqual(
            (self.root / ".solo" / "PITCH.md").read_text(encoding="utf-8"),
            cli.TEMPLATES["PITCH.md"],
        )

    def test_nao_sobrescreve_ciclo_ja_arquivado(self):
        existing = self.root / ".solo" / "archive" / "v1"
        existing.mkdir(parents=True)
        (existing / "PITCH.md").write_text("original", encoding="utf-8")
        (self.root / ".solo" / "PITCH.md").write_text("atual", encoding="utf-8")
        self._run_cycle("v1")
        self.assertEqual((existing / "PITCH.md").read_text(encoding="utf-8"), "original")
        self.assertEqual((self.root / ".solo" / "PITCH.md").read_text(encoding="utf-8"), "atual")

    def test_rejeita_nome_com_caminho(self):
        self._run_cycle("../fora")
        self.assertFalse((self.root / ".solo" / "fora").exists())
        self.assertTrue((self.root / ".solo" / "PITCH.md").exists())
        self.assertFalse((self.root / ".solo" / "archive").exists())


if __name__ == "__main__":
    unittest.main()