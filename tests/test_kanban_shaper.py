from pathlib import Path
from shapeharness.models import AGENTS
from shapeharness import cli


def test_shaper_prompt_has_two_turn_interview():
    prompt = AGENTS["shaper"].render()
    assert "2 turnos" in prompt
    assert "Turno 1" in prompt
    assert "Turno 2" in prompt
    assert "critério de sucesso" in prompt.lower()
    assert "No-Gos" in prompt


def test_show_status_kanban_in_progress(tmp_path: Path, monkeypatch, capsys):
    solo = tmp_path / ".solo"
    solo.mkdir()
    (solo / "PITCH.md").write_text(
        "# Pitch: Teste\n- **O que é:** App\n- **Sucesso:** Funcionar\n## Rabbit Holes\n- Nenhum\n",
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

    monkeypatch.setattr(cli, "SOLO_DIR", solo)
    monkeypatch.setattr(cli, "SLICES_FILE", solo / "SLICES.md")

    cli.show_status()
    out = capsys.readouterr().out

    assert "Kanban do Ciclo Atual (1/3 concluídas)" in out
    assert "🔥 FAZENDO (WIP: 1):\n  ▶ [2] **Fatia 2:** Persistência" in out
    assert "📋 A FAZER:\n  • [3] **Fatia 3:** Deploy" in out
    assert "✅ CONCLUÍDO:\n  ✔ [1] **Fatia 1:** Setup inicial" in out


def test_show_status_kanban_all_done(tmp_path: Path, monkeypatch, capsys):
    solo = tmp_path / ".solo"
    solo.mkdir()
    (solo / "PITCH.md").write_text(
        "# Pitch: Teste\n- **O que é:** App\n- **Sucesso:** Funcionar\n## Rabbit Holes\n- Nenhum\n",
        encoding="utf-8",
    )
    (solo / "SLICES.md").write_text(
        "# Stack & Regras\n- **Definição de Pronto (DoD):** Ok\n\n"
        "# Fatias Verticais\n"
        "- [x] **Fatia 1:** Setup inicial\n"
        "- [x] **Fatia 2:** Persistência\n",
        encoding="utf-8",
    )

    monkeypatch.setattr(cli, "SOLO_DIR", solo)
    monkeypatch.setattr(cli, "SLICES_FILE", solo / "SLICES.md")

    cli.show_status()
    out = capsys.readouterr().out

    assert "Kanban do Ciclo Atual (2/2 concluídas)" in out
    assert "(nenhuma — todas as fatias concluídas!)" in out
    assert "📋 A FAZER:\n  (vazio)" in out
