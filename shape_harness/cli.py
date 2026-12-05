import argparse
import platform
import re
import shutil
import subprocess
from pathlib import Path

SOLO_DIR = Path(".solo")
ARCHIVE_DIR = SOLO_DIR / "archive"
SLICES_FILE = SOLO_DIR / "SLICES.md"

# Linha de fatia: "- [ ] ..." ou "- [x] ..." / "- [X] ..."
SLICE_RE = re.compile(r"^\s*- \[([ xX])\]")
# Cabeçalhos de nível 1 ("# Titulo"), não "## Subtitulo"
HEADER_RE = re.compile(r"^#\s")
SECTION_RE = re.compile(r"^#\s+Fatias")
# Letras, números, ponto, sublinhado e hífen; precisa começar com letra ou número
CYCLE_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")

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


def write_atomic(path: Path, content: str) -> None:
    """Escreve em um arquivo temporário e substitui o original. Evita arquivo pela metade."""
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(content, encoding="utf-8")
    tmp.replace(path)

SOLO_NAME = ".solo"


def find_project_root(start: Path | None = None) -> Path | None:
    """Sobe pelos diretórios pais a partir de `start` até achar '.solo/'.
    Para ao encontrar a raiz de um repositório Git ('.git'), para não usar um
    '.solo/' de fora do projeto atual."""
    current = (start or Path.cwd()).resolve()
    for candidate in [current, *current.parents]:
        if (candidate / SOLO_NAME).is_dir():
            return candidate
        if (candidate / ".git").exists():
            return None
    return None


def set_project_root(root: Path) -> None:
    """Aponta os caminhos globais para a raiz encontrada."""
    global SOLO_DIR, ARCHIVE_DIR, SLICES_FILE
    SOLO_DIR = root / SOLO_NAME
    ARCHIVE_DIR = SOLO_DIR / "archive"
    SLICES_FILE = SOLO_DIR / "SLICES.md"

def _find_slice_indices(lines: list[str]) -> list[int]:
    """Retorna os índices das linhas de fatia. Só conta checkboxes dentro da seção '# Fatias'.
    Se o arquivo não tiver essa seção, conta todos os checkboxes."""
    has_section = any(SECTION_RE.match(line) for line in lines)
    in_section = not has_section
    indices = []
    for i, line in enumerate(lines):
        if HEADER_RE.match(line):
            if has_section:
                in_section = bool(SECTION_RE.match(line))
            continue
        if in_section and SLICE_RE.match(line):
            indices.append(i)
    return indices


def _load_slices() -> tuple[list[str], list[int]] | None:
    """Fonte única de verdade: retorna (linhas do arquivo, índices das fatias) ou None se não existir."""
    if not SLICES_FILE.exists():
        return None
    lines = SLICES_FILE.read_text(encoding="utf-8").splitlines()
    return lines, _find_slice_indices(lines)


def _slice_count() -> int:
    loaded = _load_slices()
    return len(loaded[1]) if loaded else 0


def _is_done(line: str) -> bool:
    match = SLICE_RE.match(line)
    return bool(match) and match.group(1) != " "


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


HOOK_BEGIN = "<!-- shapeharness:begin -->"
HOOK_END = "<!-- shapeharness:end -->"
HOOK_BODY = (
    "# ShapeHarness Integration\n"
    "Sempre siga as regras e os slash commands (`/help`, `/shaper`, `/slicer`, `/builder`, `/review`, `/status`) "
    "definidos em `.solo/AGENTS.md`.\n"
)
HOOK_BLOCK = f"{HOOK_BEGIN}\n{HOOK_BODY}{HOOK_END}\n"


def _upsert_hook(path: Path) -> None:
    """Cria o arquivo se não existir. Se existir, substitui só o bloco do ShapeHarness
    (ou acrescenta o bloco no fim, preservando o conteúdo do usuário)."""
    if not path.exists():
        write_atomic(path, HOOK_BLOCK)
        print(f"✅ '{path.name}' criado com as regras do ShapeHarness.")
        return

    content = path.read_text(encoding="utf-8")
    has_begin = HOOK_BEGIN in content
    has_end = HOOK_END in content

    # Marcadores incompletos ou fora de ordem: não mexe no arquivo para não estragar o conteúdo do usuário.
    if has_begin != has_end or (
        has_begin and content.index(HOOK_END) < content.index(HOOK_BEGIN)
    ):
        print(f"⚠️  Marcadores do ShapeHarness em '{path.name}' estão incompletos. Arquivo não foi alterado.")
        print(f"    Remova o trecho entre '{HOOK_BEGIN}' e '{HOOK_END}' e rode 'shape init' de novo.")
        return

    if has_begin:
        start = content.index(HOOK_BEGIN)
        end = content.index(HOOK_END) + len(HOOK_END)
        if content[end:end + 1] == "\n":
            end += 1
        new_content = content[:start] + HOOK_BLOCK + content[end:]
        action = "atualizadas"
    else:
        prefix = content if not content or content.endswith("\n") else content + "\n"
        if prefix:
            prefix += "\n"  # linha em branco separando o conteúdo do usuário do bloco
        new_content = prefix + HOOK_BLOCK
        action = "adicionadas"

    if new_content != content:
        write_atomic(path, new_content)
        print(f"✅ Regras do ShapeHarness {action} em '{path.name}'.")


def setup_ide_hooks(root: Path) -> None:
    for rule_file in [".cursorrules", ".windsurfrules"]:
        _upsert_hook(root / rule_file)


def find_git_root(start: Path | None = None) -> Path | None:
    """Sobe a partir de `start` até achar a raiz de um repositório Git ('.git' como pasta ou arquivo)."""
    current = (start or Path.cwd()).resolve()
    for candidate in [current, *current.parents]:
        if (candidate / ".git").exists():
            return candidate
    return None


def init_project():
    root = find_git_root() or Path.cwd()
    solo = root / SOLO_NAME
    if solo.exists():
        print(f"⚠️  A pasta '.solo' já existe em '{root}'.")
        print("👉 Para atualizar as regras de IDE, rode 'shape hooks'.")
        return
    solo.mkdir()
    for filename, content in TEMPLATES.items():
        write_atomic(solo / filename, content)
    setup_ide_hooks(root)
    print(f"✅ ShapeHarness inicializado em '{solo}' (com suporte a /help na IDE)!")
    print("👉 Próximo passo: Rode 'shape prompt shaper' ou digite '/shaper' no chat da IA.")

def update_hooks():
    """Recria/atualiza só as regras de IDE na raiz do projeto encontrado."""
    setup_ide_hooks(SOLO_DIR.parent)
    print("✅ Regras de IDE sincronizadas com a raiz do projeto.")
def get_next_slice_number() -> int:
    loaded = _load_slices()
    if loaded is None:
        return 1
    lines, indices = loaded
    if not indices:
        return 1
    for n, i in enumerate(indices, start=1):
        if not _is_done(lines[i]):
            return n
    return len(indices)


def generate_prompt(agent: str, slice_num: int | None = None, no_copy: bool = False):
    if not SOLO_DIR.exists():
        print("❌ Pasta '.solo' não encontrada. Rode 'shape init' primeiro.")
        return

    agent = agent.lower()
    if agent == "next":
        agent = "builder"
        slice_num = get_next_slice_number()
    elif agent == "builder" and slice_num is None:
        slice_num = get_next_slice_number()

    if agent == "builder":
        total = _slice_count()
        if total and not 1 <= slice_num <= total:
            print(f"❌ Fatia {slice_num} inválida. Use um número entre 1 e {total}.")
            return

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
    loaded = _load_slices()
    if loaded is None:
        print("❌ Arquivo '.solo/SLICES.md' não encontrado.")
        return

    lines, indices = loaded
    total = len(indices)
    if total == 0:
        print("❌ Nenhuma fatia encontrada no SLICES.md.")
        return
    if not 1 <= slice_num <= total:
        print(f"❌ Fatia {slice_num} inválida. Use um número entre 1 e {total}.")
        return

    i = indices[slice_num - 1]
    lines[i] = re.sub(r"\[[ xX]\]", "[x]", lines[i], count=1)
    write_atomic(SLICES_FILE, "\n".join(lines) + "\n")
    print(f"✅ Fatia {slice_num} marcada como concluída!")
    show_status()


def start_new_cycle(cycle_name: str, assume_yes: bool = False):
    if not SOLO_DIR.exists():
        print("❌ Pasta '.solo' não encontrada. Rode 'shape init' primeiro.")
        return

    if not CYCLE_NAME_RE.match(cycle_name):
        print("❌ Nome de ciclo inválido. Use letras, números, '.', '_' ou '-', começando com letra ou número.")
        return

    target_dir = ARCHIVE_DIR / cycle_name
    if target_dir.exists():
        print(f"⚠️  O arquivo de ciclo '{cycle_name}' já existe em '.solo/archive/'.")
        return

    if not assume_yes:
        print(f"⚠️  PITCH.md e SLICES.md serão movidos para '.solo/archive/{cycle_name}/' "
              "e substituídos por templates novos.")
        try:
            answer = input("Continuar? [s/N] ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\nOperação cancelada.")
            return
        if answer not in ("s", "sim", "y", "yes"):
            print("Operação cancelada.")
            return

    target_dir.mkdir(parents=True)
    for fname in ["PITCH.md", "SLICES.md"]:
        src = SOLO_DIR / fname
        if src.exists():
            shutil.move(str(src), str(target_dir / fname))
        write_atomic(SOLO_DIR / fname, TEMPLATES[fname])

    print(f"📦 Ciclo anterior arquivado em '.solo/archive/{cycle_name}/'!")
    print("🚀 Novo ciclo iniciado! Rode 'shape prompt shaper' ou digite '/shaper' na IA.")


def show_status():
    loaded = _load_slices()
    if loaded is None:
        print("❌ Arquivo '.solo/SLICES.md' não encontrado.")
        return

    lines, indices = loaded
    total = len(indices)
    done = sum(1 for i in indices if _is_done(lines[i]))

    print(f"📊 Progresso do Ciclo Atual: {done}/{total} fatias concluídas.")
    for i in indices:
        print(f"  {lines[i].strip()}")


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
   shape cycle v1 --yes      -> Igual ao anterior, sem pedir confirmação
   shape hooks               -> Atualiza as regras de IDE (.cursorrules/.windsurfrules)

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
    cycle_parser.add_argument("-y", "--yes", action="store_true", help="Não pedir confirmação.")

    subparsers.add_parser("status", help="Mostra o progresso das fatias verticais.")

    args = parser.parse_args()

    PROJECT_COMMANDS = {"prompt", "done", "cycle", "status", "hooks"}
    if args.command in PROJECT_COMMANDS:
        root = find_project_root()
        if root is None:
            print("❌ Pasta '.solo' não encontrada neste diretório nem nos diretórios pais. Rode 'shape init' primeiro.")
            return
        set_project_root(root)

    if args.command == "init":
        init_project()
    elif args.command == "help" or args.command is None:
        show_help_guide()
    elif args.command == "prompt":
        generate_prompt(args.agent, args.slice, args.no_copy)
    elif args.command == "done":
        mark_slice_done(args.slice)
    elif args.command == "cycle":
        start_new_cycle(args.name, args.yes)
    elif args.command == "status":
        show_status()
    elif args.command == "hooks":
        update_hooks()


if __name__ == "__main__":
    main()