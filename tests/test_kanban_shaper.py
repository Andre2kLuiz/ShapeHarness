import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from shapeharness import cli
from shapeharness.models import AGENTS


class KanbanShaperTest(unittest.TestCase):
    def test_shaper_prompt_tem_entrevista_em_dois_turnos(self):
        prompt = AGENTS["shaper"].render()
        self.assertIn("2 turnos", prompt)
        self.assertIn("Turno 1", prompt)
        self.assertIn("Turno 2", prompt)
        self.assertIn("critério de sucesso", prompt.lower())
        self.assertIn("No-Gos", prompt)

    def test_status_exibe_quadro_kanban_em_andamento(self):
        with tempfile.TemporaryDirectory() as tmp:
            solo = Path(tmp) / ".solo"
            solo.mkdir()
            (solo / "PITCH.md").write_text(
                "# Pitch: Teste\n- **O que é:** App\n- **Sucesso:** Ok\n## Rabbit Holes\n- Nenhum\n",
                encoding="utf-8",
            )
            (solo / "SLICES.md").write_text(
                "# Stack & Regras\n- **Definição de Pronto (DoD):** Ok\n\n"
                "# Fatias Verticais\n"
                "- [x] **Fatia 1:** Setup inicial\n"
                "- [ ] **Fatia 2:** Persistência\n"
                "- [ ] **Fatia 3:** Deploy\n",
                encoding="utf-8",
            )

            buf = io.StringIO()
            with patch.object(cli, "SOLO_DIR", solo), patch.object(cli, "SLICES_FILE", solo / "SLICES.md"):
                with redirect_stdout(buf):
                    cli.show_status()

            out = buf.getvalue()
            self.assertIn("Kanban do Ciclo Atual (1/3 concluídas)", out)
            self.assertIn("🔥 FAZENDO (WIP: 1):\n  ▶ [2] **Fatia 2:** Persistência", out)
            self.assertIn("📋 A FAZER:\n  • [3] **Fatia 3:** Deploy", out)
            self.assertIn("✅ CONCLUÍDO:\n  ✔ [1] **Fatia 1:** Setup inicial", out)


if __name__ == "__main__":
    unittest.main()
