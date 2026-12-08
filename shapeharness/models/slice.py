
from __future__ import annotations

import re
from dataclasses import dataclass

# Linha de fatia: "- [ ] ..." ou "- [x] ..." / "- [X] ..."
SLICE_RE = re.compile(r"^\s*- \[([ xX])\]\s*(.*)$")
# Cabeçalho de nível 1 ("# Titulo"), não "## Subtitulo"
HEADER_RE = re.compile(r"^#{1,2}\s")
# Seção que contém as fatias
SECTION_RE = re.compile(r"^#{1,2}\s+Fatias", re.IGNORECASE)


@dataclass(frozen=True)
class Slice:
    number: int        # 1-based, como o usuário vê
    line_index: int    # posição da linha no arquivo, para reescrever
    title: str
    done: bool


def parse_slices(lines: list[str]) -> list[Slice]:
    """Extrai as fatias de um SLICES.md.

    Só conta checkboxes dentro da seção '# Fatias...'. Se o arquivo não tiver
    essa seção, conta todos os checkboxes, como nas versões anteriores.
    """
    has_section = any(SECTION_RE.match(line) for line in lines)
    in_section = not has_section
    slices: list[Slice] = []

    for index, line in enumerate(lines):
        if HEADER_RE.match(line):
            if has_section:
                in_section = bool(SECTION_RE.match(line))
            continue
        if not in_section:
            continue
        match = SLICE_RE.match(line)
        if match:
            slices.append(
                Slice(
                    number=len(slices) + 1,
                    line_index=index,
                    title=match.group(2).strip(),
                    done=match.group(1) != " ",
                )
            )
    return slices


def mark_done(lines: list[str], slice_: Slice) -> list[str]:
    """Retorna uma cópia das linhas com a fatia marcada como [x]."""
    updated = list(lines)
    updated[slice_.line_index] = re.sub(r"\[[ xX]\]", "[x]", lines[slice_.line_index], count=1)
    return updated


def next_pending(slices: list[Slice]) -> Slice | None:
    """Primeira fatia não concluída, ou None se todas estiverem prontas."""
    return next((s for s in slices if not s.done), None)

