#!/usr/bin/env bash
# Roteiro de demonstração para o GIF do README. Roda em diretório temporário.
set -e

DEMO="$(mktemp -d)"
cd "$DEMO"
git init -q

type_cmd() {
    # $1: texto exibido; $2: comando realmente executado
    printf '\033[1;32m$ \033[0m'
    for ((i = 0; i < ${#1}; i++)); do
        printf '%s' "${1:i:1}"
        sleep 0.03
    done
    echo
    sleep 0.4
    eval "$2"
    sleep 1.8
}

type_cmd "shape init" "shape init"
type_cmd "shape tutorial" "shape tutorial"
type_cmd "shape prompt shaper" "shape prompt shaper --no-copy | head -n 3"
type_cmd "printf '%s\n' ... > .solo/PITCH.md" "printf '%s\n' '# Pitch: Lista' '- **Apetite:** 1 semana' '## Caminho Feliz' '1. Adicionar tarefa' '## No-Gos' '- Sem login' > .solo/PITCH.md"
type_cmd "printf '%s\n' ... > .solo/SLICES.md" "printf '%s\n' '# Fatias Verticais' '- [ ] **Fatia 1:** adicionar tarefa' '- [ ] **Fatia 2:** marcar como concluída' '- [ ] **Fatia 3:** filtrar pendentes' > .solo/SLICES.md"
type_cmd "shape status" "shape status"
type_cmd "shape prompt next --no-copy" "shape prompt next --no-copy | head -n 6"
type_cmd "shape done 1" "shape done 1"
type_cmd "shape tutorial" "shape tutorial"

cd /
rm -rf "$DEMO"