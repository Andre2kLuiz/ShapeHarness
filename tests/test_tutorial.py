import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path

from shapeharness import cli


class TutorialTest(unittest.TestCase):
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
        out = io.StringIO()
        old_argv = sys.argv
        sys.argv = ["shape", *args]
        try:
            with contextlib.redirect_stdout(out):
                cli.main()
        finally:
            sys.argv = old_argv
        return out.getvalue()

    def write(self, name, content):
        (self.root / ".solo" / name).write_text(content, encoding="utf-8")

    def test_sem_solo_pede_init(self):
        self.assertIn("shape init", self.run_cli("tutorial"))

    def test_recem_iniciado_pede_shaper(self):
        self.run_cli("init")
        self.assertIn("shape prompt shaper", self.run_cli("tutorial"))

    def test_pitch_preenchido_pede_slicer(self):
        self.run_cli("init")
        self.write("PITCH.md", "# Pitch: Lista\n- **Apetite:** 2 semanas\n")
        self.assertIn("shape prompt slicer", self.run_cli("tutorial"))

    def test_fatias_pendentes_pedem_next(self):
        self.run_cli("init")
        self.write("PITCH.md", "# Pitch: Lista\n- **Apetite:** 2 semanas\n")
        self.write("SLICES.md", "# Fatias\n- [x] **Fatia 1:** a\n- [ ] **Fatia 2:** b\n")
        self.assertIn("shape prompt next", self.run_cli("tutorial"))

    def test_ciclo_concluido_pede_cycle(self):
        self.run_cli("init")
        self.write("PITCH.md", "# Pitch: Lista\n- **Apetite:** 2 semanas\n")
        self.write("SLICES.md", "# Fatias\n- [x] **Fatia 1:** a\n- [X] **Fatia 2:** b\n")
        self.assertIn("shape cycle", self.run_cli("tutorial"))

    def test_tutorial_de_subpasta_usa_a_raiz(self):
        self.run_cli("init")
        sub = self.root / "src"
        sub.mkdir()
        os.chdir(sub)
        self.assertIn("shape prompt shaper", self.run_cli("tutorial"))


if __name__ == "__main__":
    unittest.main()