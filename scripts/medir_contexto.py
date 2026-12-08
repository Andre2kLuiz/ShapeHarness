"""Estima o contexto fixo injetado a cada chat novo (chars/4 ~ tokens).

Uso: python3 scripts/medir_contexto.py [caminho/do/.solo]
Esta é uma estimativa. A contagem real está no painel de uso da IDE ou da API.
"""
import sys
from pathlib import Path


def estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


def main() -> None:
    solo = Path(sys.argv[1] if len(sys.argv) > 1 else ".solo")
    total = 0
    for name in ("PITCH.md", "SLICES.md", "AGENTS.md"):
        path = solo / name
        if not path.exists():
            print(f"❌ {path} não encontrado.")
            return
        tokens = estimate_tokens(path.read_text(encoding="utf-8"))
        total += tokens
        print(f"  {name:<10} ~{tokens} tokens")
    print(f"Contexto fixo por chat novo: ~{total} tokens (estimativa chars/4)")


if __name__ == "__main__":
    main()