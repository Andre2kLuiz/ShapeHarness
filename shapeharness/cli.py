
from __future__ import annotations

import argparse
import platform
import re
import shutil
import subprocess
import sys

from pathlib import Path
from importlib import resources
from shapeharness.models import AGENTS
from shapeharness.models import parse_slices, next_pending
from shapeharness.models.slice import Slice, mark_done

TEMPLATE_FILES = ["PITCH.md", "SLICES.md", "AGENTS.md"]

# Trechos que só existem nos templates. Se ainda estão no PITCH ou no SLICES, o projeto não foi preenchido.
# 1. Atualize se mudar os colchetes do template PITCH.md
PITCH_PLACEHOLDERS = (
    "[Nome do Projeto",
    "[Defina",
    "[Tempo máximo",
    "[1 frase",
    "[Ex:",
    "[Passo 1",
    "[Passo 2",
    "[Resultado",
    "[Quem",
)

PLACEHOLDER_RE = re.compile(r"\[[A-ZÀ-Ú][^\]]*\]")

SLICES_PLACEHOLDERS = ("[Ex:",)

IDE_RULE_FILES = [
    ".cursorrules",
    ".windsurfrules",
    "CLAUDE.md",
    "AGENTS.md",
]

SOLO_DIR = Path(".solo")
ARCHIVE_DIR = SOLO_DIR / "archive"
SLICES_FILE = SOLO_DIR / "SLICES.md"

# Letras, números, ponto, sublinhado e hífen; precisa começar com letra ou número
CYCLE_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")

def load_template(name: str) -> str:
    return resources.files("shapeharness.templates").joinpath(name).read_text(encoding="utf-8")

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

def _load_slices() -> tuple[list[str], list[Slice]] | None:
    """Retorna (linhas do arquivo, fatias) ou None se o SLICES.md não existir."""
    if not SLICES_FILE.exists():
        return None
    lines = SLICES_FILE.read_text(encoding="utf-8").splitlines()
    return lines, parse_slices(lines)


def _slice_count() -> int:
    loaded = _load_slices()
    return len(loaded[1]) if loaded else 0

def _all_slices_done() -> bool:
    """True quando há fatias e todas estão concluídas."""
    loaded = _load_slices()
    if loaded is None:
        return False
    _, slices = loaded
    return bool(slices) and next_pending(slices) is None

def _project_stage() -> str:
    """Descobre a etapa atual do projeto e devolve a orientação para o próximo passo."""
    if not SOLO_DIR.exists():
        return "Rode `shape init` para começar."

    pitch_file = SOLO_DIR / "PITCH.md"
    pitch = pitch_file.read_text(encoding="utf-8") if pitch_file.exists() else ""
    if not pitch.strip() or PLACEHOLDER_RE.search(pitch):
        return "Rode `shape prompt shaper` (ou `/shaper` no chat) para definir o Pitch."

    loaded = _load_slices()
    slices_text = SLICES_FILE.read_text(encoding="utf-8") if SLICES_FILE.exists() else ""
    if loaded is None or not loaded[1] or any(p in slices_text for p in SLICES_PLACEHOLDERS):
        return "Rode `shape prompt slicer` (ou `/slicer` no chat) para dividir o Pitch em fatias."

    _, slices = loaded
    if next_pending(slices) is None:
        return "Todas as fatias estão concluídas. Rode `shape cycle <nome>` para o próximo ciclo."

    return "Próximo passo: `shape prompt next` (ou `/builder` no chat) para construir a próxima fatia."


def show_tutorial():
    root = find_project_root()
    if root is None:
        print("🧭 Próximo passo:")
        print("   Rode `shape init` para começar.")
        return
    set_project_root(root)
    print("🧭 Próximo passo:")
    print(f"   {_project_stage()}")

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
    for rule_file in IDE_RULE_FILES:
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
    for filename in TEMPLATE_FILES:
        write_atomic(solo / filename, load_template(filename))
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
    _, slices = loaded
    pending = next_pending(slices)
    if pending is not None:
        return pending.number
    return len(slices) if slices else 1


def generate_prompt(agent: str, slice_num: int | None = None, no_copy: bool = False):
    if not SOLO_DIR.exists():
        print("❌ Pasta '.solo' não encontrada. Rode 'shape init' primeiro.")
        return

    agent = agent.lower()
    wants_next_slice = agent == "next" or (agent == "builder" and slice_num is None)
    if wants_next_slice and _all_slices_done():
        print("✅ Todas as fatias deste ciclo estão concluídas.")
        print("👉 Rode 'shape cycle <nome>' para arquivar o ciclo e iniciar o próximo.")
        return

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

    agent_def = AGENTS[agent]
    prompt_text = agent_def.render(slice_num)
    label = f"{agent.upper()} (Fatia {slice_num})" if agent_def.needs_slice else agent.upper()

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

def _upgrade_hints() -> list[str]:
    """Avisa seções novas que projetos criados em versões antigas não têm."""
    hints = []
    pitch = SOLO_DIR / "PITCH.md"
    if pitch.exists():
        pitch_text = pitch.read_text(encoding="utf-8")
        if "## Rabbit Holes" not in pitch_text:
            hints.append(
                "PITCH.md sem a seção 'Rabbit Holes'. Adicione-a para o Shaper registrar riscos."
            )
    if SLICES_FILE.exists() and "definição de pronto" not in SLICES_FILE.read_text(encoding="utf-8").lower():
        hints.append(
            "SLICES.md sem 'Definição de pronto'. Adicione a linha para o `[x]` ter um critério fixo."
        )
    return hints

def _next_step_after_done() -> str:
    """Sugestão de ação depois de marcar uma fatia como concluída."""
    loaded = _load_slices()
    if loaded is None or not loaded[1]:
        return "shape status"
    _, slices = loaded
    if next_pending(slices) is None:
        return "shape cycle <nome-do-ciclo> (feche este ciclo e dê um nome a ele)"
    return "shape prompt next"

def mark_slice_done(slice_num: int):
    loaded = _load_slices()
    if loaded is None:
        print("❌ Arquivo '.solo/SLICES.md' não encontrado.")
        return

    lines, slices = loaded
    total = len(slices)
    if total == 0:
        print("❌ Nenhuma fatia encontrada no SLICES.md.")
        return
    if not 1 <= slice_num <= total:
        print(f"❌ Fatia {slice_num} inválida. Use um número entre 1 e {total}.")
        return

    target = next(s for s in slices if s.number == slice_num)
    write_atomic(SLICES_FILE, "\n".join(mark_done(lines, target)) + "\n")
    print(f"✅ Fatia {slice_num} marcada como concluída!")
    show_status()
    print(f"👉 Próximo passo: {_next_step_after_done()}")


def _suggest_next_cycle(cycle_name: str) -> str:
    """Sugere o nome do próximo ciclo: v2 -> v3; outros nomes ganham o sufixo -2."""
    match = re.match(r"^v(\d+)$", cycle_name)
    if match:
        return f"v{int(match.group(1)) + 1}"
    return f"{cycle_name}-2"

def _cycle_is_blank() -> bool:
    """True quando o PITCH ou o SLICES ainda são os templates, sem conteúdo do ciclo."""
    pitch_file = SOLO_DIR / "PITCH.md"
    slices_file = SOLO_DIR / "SLICES.md"
    pitch = pitch_file.read_text(encoding="utf-8") if pitch_file.exists() else ""
    slices_text = slices_file.read_text(encoding="utf-8") if slices_file.exists() else ""
    pitch_blank = not pitch.strip() or any(p in pitch for p in PITCH_PLACEHOLDERS)
    slices_blank = not slices_text.strip() or any(p in slices_text for p in SLICES_PLACEHOLDERS)
    return pitch_blank or slices_blank

def start_new_cycle(cycle_name: str, assume_yes: bool = False):
    if not SOLO_DIR.exists():
        print("❌ Pasta '.solo' não encontrada. Rode 'shape init' primeiro.")
        return

    if not CYCLE_NAME_RE.match(cycle_name):
        print("❌ Nome de ciclo inválido. Use letras, números, '.', '_' ou '-', começando com letra ou número.")
        return

    target_dir = ARCHIVE_DIR / cycle_name
    if target_dir.exists():
        print(f"⚠️  O ciclo '{cycle_name}' já foi arquivado em '.solo/archive/{cycle_name}/'. Escolha outro nome.")
        return
    
    if _cycle_is_blank():
        print(f"⚠️  O ciclo atual parece vazio (PITCH.md ou SLICES.md ainda são templates).")
        print("   Arquivar agora guardaria só templates. Preencha o Pitch e as fatias antes de fechar o ciclo.")

    next_name = _suggest_next_cycle(cycle_name)

    if not assume_yes:
        if _cycle_is_blank():
            print("⚠️  Atenção: o ciclo atual parece vazio (PITCH.md ou SLICES.md ainda são templates).")
            print("   Arquivar agora guardaria só templates.")
            
        print(f"⚠️  Você está fechando o ciclo '{cycle_name}'.")
        print(f"   PITCH.md e SLICES.md atuais vão para '.solo/archive/{cycle_name}/' "
              "e o '.solo/' volta a ter templates novos.")
        print(f"   O próximo ciclo pode ser fechado depois com 'shape cycle {next_name}' (ou outro nome).")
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
        write_atomic(SOLO_DIR / fname, load_template(fname))

    print(f"📦 Ciclo '{cycle_name}' arquivado em '.solo/archive/{cycle_name}/'.")
    print("🚀 Novo ciclo iniciado. Próximo passo: shape prompt shaper (ou /shaper no chat).")
    print(f"   Quando ele terminar, feche-o com 'shape cycle {next_name}' (ou outro nome).")

def show_status():
    loaded = _load_slices()
    if loaded is None:
        print("❌ Arquivo '.solo/SLICES.md' não encontrado.")
        return

    _, slices = loaded
    if not slices:
        print("⚠️  Nenhuma fatia encontrada em '.solo/SLICES.md'.")
        return

    done_slices = [s for s in slices if s.done]
    pending_slices = [s for s in slices if not s.done]
    doing = pending_slices[0] if pending_slices else None
    todo_slices = pending_slices[1:] if len(pending_slices) > 1 else []

    print(f"📊 Kanban do Ciclo Atual ({len(done_slices)}/{len(slices)} concluídas)\n")

    print("🔥 FAZENDO (WIP: 1):")
    if doing:
        print(f"  ▶ [{doing.number}] {doing.title}")
    else:
        print("  (nenhuma — todas as fatias concluídas!)")

    print("\n📋 A FAZER:")
    if todo_slices:
        for s in todo_slices:
            print(f"  • [{s.number}] {s.title}")
    else:
        print("  (vazio)")

    print("\n✅ CONCLUÍDO:")
    if done_slices:
        for s in done_slices:
            print(f"  ✔ [{s.number}] {s.title}")
    else:
        print("  (nenhuma ainda)")

    print()
    for hint in _upgrade_hints():
        print(f"💡 {hint}")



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


def _main():
    parser = argparse.ArgumentParser(
        description="ShapeHarness: Framework leve de Shape Up + Vertical Slice para devs solo com IA."
    )
    parser.add_argument("--version", action="version", version="ShapeHarness 0.5.14")
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("init", help="Inicializa a pasta .solo e hooks de IDE.")
    subparsers.add_parser("help", help="Exibe o guia completo de comandos CLI e Slash Commands.")
    subparsers.add_parser("tutorial", help="Mostra o próximo passo do fluxo, pelo estado do projeto.")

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
    subparsers.add_parser("hooks", help="Atualiza as regras em .cursorrules e .windsurfrules.")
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
    elif args.command == "tutorial":
        show_tutorial()
    elif args.command == "hooks":
        update_hooks()

def main():
    """Ponto de entrada: traduz erros de arquivo em mensagens claras."""
    try:
        _main()
    except OSError as exc:
        print(f"❌ Erro de arquivo ({exc.strerror}): {exc.filename or 'caminho desconhecido'}.")
        print("   Verifique as permissões da pasta .solo/.")
        sys.exit(1)
    except UnicodeDecodeError as exc:
        print(f"❌ Não consegui ler um arquivo do .solo/ como UTF-8: {exc}.")
        print("   Salve o SLICES.md e o PITCH.md em UTF-8.")
        sys.exit(1)

# 1. Atualize se mudar os colchetes do template PITCH.md
PITCH_PLACEHOLDERS = (
    "[Nome do Projeto",
    "[Defina",
    "[Tempo máximo",
    "[1 frase",
    "[Ex:",
    "[Passo 1",
    "[Passo 2",
    "[Resultado",
    "[Quem",
)

# 2. Deixe a checagem de case-insensitive em _upgrade_hints
def _upgrade_hints() -> list[str]:
    """Avisa seções novas que projetos criados em versões antigas não têm."""
    hints = []
    pitch = SOLO_DIR / "PITCH.md"
    if pitch.exists():
        text = pitch.read_text(encoding="utf-8").lower()
        if "## rabbit holes" not in text:
            hints.append("PITCH.md sem a seção 'Rabbit Holes'. Adicione-a para o Shaper registrar riscos.")
        if "o que é" not in text or "sucesso" not in text:
            hints.append("PITCH.md sem 'O que é' ou 'Sucesso'. Adicione as linhas para dar âncora ao Builder.")
    if SLICES_FILE.exists():
        text = SLICES_FILE.read_text(encoding="utf-8").lower()
        if "definição de pronto" not in text and "definição de pronto (dod)" not in text:
            hints.append("SLICES.md sem 'Definição de Pronto'. Adicione a linha para o [x] ter um critério fixo.")
    return hints

# 3. No final do arquivo, chame main() para proteger execuções diretas
if __name__ == "__main__":
    main()
