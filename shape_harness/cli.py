
import argparse
import platform
import re
import shutil
import subprocess
from pathlib import Path

SOLO_DIR = Path(".solo")
ARCHIVE_DIR = SOLO_DIR / "archive"

TEMPLATES = {
    "PITCH.md": """# Pitch: [Nome do Projeto / Ciclo]
- **Apetite (Prazo Máximo):** [Ex: 15 horas / 2 semanas]
- **Problema:** [1 frase sobre a dor real]
- **Usuário:** [Quem vai usar nesta versão]

## Caminho Feliz (Core do Ciclo)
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
- [ ] **Fatia 3 (Deploy):** Preparar dependências e publicar.
""",
    "AGENTS.md": """# Regras e Slash Commands do ShapeHarness (Shape Up + Vertical Slice)

## Slash Commands no Chat da IA
Se o usuário digitar um dos comandos abaixo no chat, execute imediatamente a ação correspondente:
- **`/help`**: Liste os comandos disponíveis no chat (`/shaper`, `/slicer`, `/builder [N]`, `/review`, `/status`) e no terminal (`shape init`, `shape prompt next`, `shape done [N]`, `shape cycle [nome]`, `shape status`), explicando brevemente o fluxo Shape Up + Vertical Slice.
- **`/shaper`**: Atue como SHAPER. Faça até 3 perguntas curtas para cortar escopo e preencha `@.solo/PITCH.md` respeitando o Apetite.
- **`/slicer`**: Atue como SLICER. Leia `@.solo/PITCH.md` e preencha `@.solo/SLICES.md` com 3 a 5 fatias verticais completas.
- **`/builder [N]`**: Atue como BUILDER. Leia `@.solo/PITCH.md` e `@.solo/SLICES.md` e implemente APENAS a Fatia N (ou a próxima `- [ ]` se N não for informado).
- **`/review`**: Atue como REVIEWER. Revise o código alterado em busca de bugs críticos, falhas de validação e excesso de complexidade, sem reescrever o que já funciona.
- **`/status`**: Leia `@.solo/SLICES.md` e mostre o progresso atual do ciclo.

## Personas do Harness
1. **Shaper:** Corta funcionalidades sem piedade. Tudo que não for essencial vai para `No-Gos`.
2. **Slicer:** Cada fatia deve entregar valor visível (Banco + Lógica + Interface). Nunca separe por camadas técnicas.
3. **Builder:** Proibido criar arquivos extras, refatorar o que não foi pedido ou adicionar recursos fora do `PITCH.md`.
4. **Reviewer:** Foco cirúrgico em bugs, segurança básica e aderência ao `PITCH.md`.
"""
}

def copy_to_clipboard(text: str) -> bool:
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

def setup_ide_hooks():
    hook_content = (
        "# ShapeHarness Integration\n"
        "Sempre siga as regras e os slash commands (`/help`, `/shaper`, `/slicer`, `/builder`, `/review`, `/status`) "
        "definidos em `.solo/AGENTS.md`.\n"
    )
    for rule_file in [".cursorrules", ".windsurfrules"]:
        path = Path(rule_file)
        if not path.exists():
            path.write_text(hook_content, encoding="utf-8")

def init_project():
    if SOLO_DIR.exists():
        print("⚠️  A pasta '.solo' já existe neste diretório.")
        return
    SOLO_DIR.mkdir()
    for filename, content in TEMPLATES.items():
        (SOLO_DIR / filename).write_text(content, encoding="utf-8")
    setup_ide_hooks()
    print("✅ ShapeHarness inicializado em '.solo/' (com suporte a /help na IDE)!")
    print("👉 Próximo passo: Rode 'shape prompt shaper' ou digite '/shaper' no chat da IA.")


def get_next_slice_number() -> int:
    slices_file = SOLO_DIR / "SLICES.md"
    if not slices_file.exists():
        return 1
    lines = [l.strip() for l in slices_file.read_text(encoding="utf-8").splitlines() if l.strip().startswith("- [")]
    for idx, line in enumerate(lines, start=1):
        if line.startswith("- [ ]"):
            return idx
    return len(lines) if lines else 1

def generate_prompt(agent: str, slice_num: int = None, no_copy: bool = False):
    if not SOLO_DIR.exists():
        print("❌ Pasta '.solo' não encontrada. Rode 'shape init' primeiro.")
        return

    agent = agent.lower()
    if agent == "next":
        agent = "builder"
        slice_num = get_next_slice_number()
    elif slice_num is None:
        slice_num = get_next_slice_number()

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
        "review": (
            "Atue como o agente REVIEWER definido em @.solo/AGENTS.md.\n"
            "Leia @.solo/PITCH.md e revise o código implementado até agora. "
            "Aponte apenas bugs críticos, falhas de validação de entrada ou desvios dos No-Gos."
        ),
    }

    prompt_text = prompts[agent]
    label = f"{agent.upper()} (Fatia {slice_num})" if agent == "builder" else agent.upper()

    print("\n" + "=" * 50)
    print(f"🤖 AGENTE: {label}")
    print("=" * 50 + "\n")
    print(prompt_text)
    print("\n" + "=" * 50)

    if not no_copy:
        if copy_to_clipboard(prompt_text):
            print("📋 Prompt copiado automaticamente para a área de transferência (Ctrl+V)!")
        else:
            print("💡 Dica: Instale 'xclip' (sudo apt install xclip) para cópia automática.")
    print()

def mark_slice_done(slice_num: int):
    slices_file = SOLO_DIR / "SLICES.md"
    if not slices_file.exists():
        print("❌ Arquivo '.solo/SLICES.md' não encontrado.")
        return

    lines = slices_file.read_text(encoding="utf-8").splitlines()
    slice_count = 0
    updated = False

    for i, line in enumerate(lines):
        if line.strip().startswith("- ["):
            slice_count += 1
            if slice_count == slice_num:
                lines[i] = re.sub(r"- \[[ xX]\]", "- [x]", line, count=1)
                updated = True
                break

    if updated:
        slices_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"✅ Fatia {slice_num} marcada como concluída!")
        show_status()
    else:
        print(f"❌ Fatia {slice_num} não encontrada no SLICES.md.")

def start_new_cycle(cycle_name: str):
    if not SOLO_DIR.exists():
        print("❌ Pasta '.solo' não encontrada. Rode 'shape init' primeiro.")
        return

    target_dir = ARCHIVE_DIR / cycle_name
    if target_dir.exists():
        print(f"⚠️  O arquivo de ciclo '{cycle_name}' já existe em '.solo/archive/'.")
        return

    target_dir.mkdir(parents=True, exist_ok=True)
    for fname in ["PITCH.md", "SLICES.md"]:
        src = SOLO_DIR / fname
        if src.exists():
            shutil.move(str(src), str(target_dir / fname))
        (SOLO_DIR / fname).write_text(TEMPLATES[fname], encoding="utf-8")

    print(f"📦 Ciclo anterior arquivado em '.solo/archive/{cycle_name}/'!")
    print(f"🚀 Novo ciclo iniciado! Rode 'shape prompt shaper' ou digite '/shaper' na IA.")

def show_status():
    slices_file = SOLO_DIR / "SLICES.md"
    if not slices_file.exists():
        print("❌ Arquivo '.solo/SLICES.md' não encontrado.")
        return

    content = slices_file.read_text(encoding="utf-8")
    done = content.count("- [x]") + content.count("- [X]")
    todo = content.count("- [ ]")
    total = done + todo

    print(f"📊 Progresso do Ciclo Atual: {done}/{total} fatias concluídas.")
    for line in content.splitlines():
        if line.strip().startswith("- ["):
            print(f"  {line.strip()}")

def show_help_guide():
    guide = """
🎯 ShapeHarness — Guia Rápido de Uso (CLI + Slash Commands)

1. COMANDOS NO TERMINAL:
   shape init                -> Cria a pasta .solo/ e hooks para IDE
   shape prompt shaper       -> Copia o prompt para definir o Pitch (escopo + apetite)
   shape prompt slicer       -> Copia o prompt para fatiar o projeto em entregas
   shape prompt next         -> Copia o prompt da PRÓXIMA fatia pendente automaticamente
   shape prompt builder -s 2 -> Copia o prompt de uma fatia específica
   shape prompt review       -> Copia o prompt de revisão técnica antes do deploy
   shape done 1              -> Marca a Fatia 1 como concluída [x]
   shape status              -> Mostra o progresso das fatias
   shape cycle v1            -> Arquiva o ciclo atual em .solo/archive/v1 e inicia um novo

2. SLASH COMMANDS DIRETO NO CHAT DA IA (Após rodar 'shape init'):
   /help                     -> Mostra todos os comandos e explica o método na IA
   /shaper                   -> Inicia a modelagem do PITCH.md
   /slicer                   -> Gera as fatias verticais no SLICES.md
   /builder 1                -> Constrói a Fatia 1 de ponta a ponta
   /review                   -> Revisa o código em busca de bugs e desvios
   /status                   -> Exibe o status do ciclo atual
"""
    print(guide)

def main():
    parser = argparse.ArgumentParser(
        description="ShapeHarness: Framework leve de Shape Up + Vertical Slice para devs solo com IA."
    )
    parser.add_argument("--version", action="version", version="ShapeHarness 0.3.0")
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("init", help="Inicializa a pasta .solo e hooks de IDE.")
    subparsers.add_parser("help", help="Exibe o guia completo de comandos CLI e Slash Commands.")

    prompt_parser = subparsers.add_parser("prompt", help="Gera e copia o prompt otimizado para um agente.")
    prompt_parser.add_argument(
        "agent",
        choices=["shaper", "slicer", "builder", "next", "review"],
        help="Agente ou 'next' para a próxima fatia pendente."
    )
    prompt_parser.add_argument("-s", "--slice", type=int, default=None, help="Número da fatia (usado com builder).")
    prompt_parser.add_argument("--no-copy", action="store_true", help="Apenas exibe o prompt sem copiar.")

    done_parser = subparsers.add_parser("done", help="Marca uma fatia como concluída [x].")
    done_parser.add_argument("slice", type=int, help="Número da fatia concluída.")

    cycle_parser = subparsers.add_parser("cycle", help="Arquiva o ciclo atual e inicia um novo.")
    cycle_parser.add_argument("name", help="Nome do ciclo a arquivar (ex: v1, mvp).")

    subparsers.add_parser("status", help="Mostra o progresso das fatias verticais.")

    args = parser.parse_args()

    if args.command == "init":
        init_project()
    elif args.command == "help" or args.command is None:
        show_help_guide()
    elif args.command == "prompt":
        generate_prompt(args.agent, args.slice, args.no_copy)
    elif args.command == "done":
        mark_slice_done(args.slice)
    elif args.command == "cycle":
        start_new_cycle(args.name)
    elif args.command == "status":
        show_status()

if __name__ == "__main__":
    main()
