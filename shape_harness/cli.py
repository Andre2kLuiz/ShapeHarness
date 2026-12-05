import argparse
import platform
import shutil
import subprocess
from pathlib import Path

SOLO_DIR = Path(".solo")

TEMPLATES = {
    "PITCH.md": """# Pitch: [Nome do Projeto]
- **Apetite (Prazo Máximo):** [Ex: 15 horas / 2 semanas]
- **Problema:** [1 frase sobre a dor real]
- **Usuário:** [Quem vai usar na v1]

## Caminho Feliz (Core do MVP)
1. [Passo 1 do usuário]
2. [Passo 2 do usuário]
3. [Resultado entregue]

## No-Gos (Proibido fazer agora)
- Sem [ex: painel admin complexo / gateway de pagamento]
- Sem arquitetura complexa (manter simples)
""",
    "SLICES.md": """# Stack & Regras
- **Tech:** [Ex: Python + Streamlit / FastAPI + SQLite]
- **Regra:** Código direto, arquivos curtos, zero over-engineering.

# Fatias Verticais (Executar 1 por vez)
- [ ] **Fatia 1 (Caminho Feliz):** Criar estrutura mínima e fazer o fluxo principal rodar de ponta a ponta.
- [ ] **Fatia 2 (Persistência):** Salvar dados reais e validar entradas básicas.
- [ ] **Fatia 3 (Deploy):** Preparar dependências e publicar v1.
""",
    "AGENTS.md": """# Regras dos Agentes Solo (Shape Up + Vertical Slice)

## 1. Shaper (Modelador de Escopo)
- **Objetivo:** Transformar uma ideia vaga em um `PITCH.md` enxuto que caiba no Apetite definido.
- **Regra:** Corte funcionalidades sem piedade. Tudo que não for essencial vai para `No-Gos`.

## 2. Slicer (Fatiador Vertical)
- **Objetivo:** Ler o `PITCH.md` e quebrar o projeto em 3 a 5 fatias verticais no `SLICES.md`.
- **Regra:** Cada fatia deve entregar valor visível (Banco + Lógica + Interface). Nunca separe por camadas técnicas.

## 3. Builder (Construtor Focado)
- **Objetivo:** Implementar APENAS a fatia solicitada.
- **Regra:** Proibido criar arquivos extras, refatorar o que não foi pedido ou adicionar recursos fora do `PITCH.md`.
"""
}


def copy_to_clipboard(text: str) -> bool:
    """Copia texto para a área de transferência usando utilitários nativos do SO."""
    system = platform.system()
    commands = []

    if system == "Linux":
        if shutil.which("xclip"):
            commands.append(["xclip", "-selection", "clipboard"])
        elif shutil.which("xsel"):
            commands.append(["xsel", "--clipboard", "--input"])
        elif shutil.which("wl-copy"):
            commands.append(["wl-copy"])
    elif system == "Darwin":
        commands.append(["pbcopy"])
    elif system == "Windows":
        commands.append(["clip"])

    for cmd in commands:
        try:
            subprocess.run(cmd, input=text.encode("utf-8"), check=True)
            return True
        except Exception:
            continue

    return False


def init_project():
    if SOLO_DIR.exists():
        print("⚠️  A pasta '.solo' já existe neste diretório.")
        return

    SOLO_DIR.mkdir()
    for filename, content in TEMPLATES.items():
        (SOLO_DIR / filename).write_text(content, encoding="utf-8")

    print("✅ Estrutura ShapeHarness criada com sucesso em '.solo/'!")
    print("👉 Próximo passo: Edite '.solo/PITCH.md' ou rode: shape prompt shaper")


def generate_prompt(agent: str, slice_num: int = 1, no_copy: bool = False):
    if not SOLO_DIR.exists():
        print("❌ Pasta '.solo' não encontrada. Rode 'shape init' primeiro.")
        return

    agent = agent.lower()
    prompts = {
        "shaper": (
            "Atue como o agente SHAPER definido em @.solo/AGENTS.md.\n"
            "Vou te contar minha ideia e meu Apetite (tempo máximo). "
            "Sua missão é me fazer no máximo 3 perguntas rápidas para cortar escopo "
            "e depois preencher o arquivo @.solo/PITCH.md de forma direta e enxuta."
        ),
        "slicer": (
            "Atue como o agente SLICER definido em @.solo/AGENTS.md.\n"
            "Leia o @.solo/PITCH.md e preencha o @.solo/SLICES.md dividindo o projeto "
            "em 3 a 5 fatias verticais completas (de ponta a ponta). Respeite rigorosamente os No-Gos."
        ),
        "builder": (
            f"Atue como o agente BUILDER definido em @.solo/AGENTS.md.\n"
            f"Leia @.solo/PITCH.md e @.solo/SLICES.md.\n"
            f"Implemente APENAS a Fatia {slice_num} de ponta a ponta. "
            f"Não crie nada fora do escopo e avise quando terminar para eu testar."
        ),
    }

    prompt_text = prompts[agent]

    print("\n" + "=" * 50)
    print(f"🤖 AGENTE: {agent.upper()}")
    print("=" * 50 + "\n")
    print(prompt_text)
    print("\n" + "=" * 50)

    if not no_copy:
        if copy_to_clipboard(prompt_text):
            print("📋 Prompt copiado automaticamente para a área de transferência (Ctrl+V)!")
        else:
            print("💡 Dica: Instale 'xclip' (sudo apt install xclip) para cópia automática.")
    print()


def show_status():
    slices_file = SOLO_DIR / "SLICES.md"
    if not slices_file.exists():
        print("❌ Arquivo '.solo/SLICES.md' não encontrado.")
        return

    content = slices_file.read_text(encoding="utf-8")
    done = content.count("- [x]") + content.count("- [X]")
    todo = content.count("- [ ]")
    total = done + todo

    print(f"📊 Progresso do MVP: {done}/{total} fatias concluídas.")
    for line in content.splitlines():
        if line.strip().startswith("- ["):
            print(f"  {line.strip()}")


def main():
    parser = argparse.ArgumentParser(
        description="ShapeHarness: Framework leve de Shape Up + Vertical Slice para devs solo com IA."
    )
    parser.add_argument("--version", action="version", version="ShapeHarness 0.2.0")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("init", help="Inicializa a pasta .solo com os templates.")

    prompt_parser = subparsers.add_parser("prompt", help="Gera e copia o prompt otimizado para um agente.")
    prompt_parser.add_argument("agent", choices=["shaper", "slicer", "builder"], help="Nome do agente.")
    prompt_parser.add_argument("--slice", type=int, default=1, help="Número da fatia (usado com builder).")
    prompt_parser.add_argument("--no-copy", action="store_true", help="Apenas exibe o prompt sem copiar.")

    subparsers.add_parser("status", help="Mostra o progresso das fatias verticais.")

    args = parser.parse_args()

    if args.command == "init":
        init_project()
    elif args.command == "prompt":
        generate_prompt(args.agent, args.slice, args.no_copy)
    elif args.command == "status":
        show_status()


if __name__ == "__main__":
    main()
