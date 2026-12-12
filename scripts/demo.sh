#!/usr/bin/env bash
# Roteiro de demonstração para gravar o GIF do README.
# Roda num diretório temporário; não altera o repositório.
set -e

REPO="$(pwd)"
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
type_cmd "cp -r examples/lista-de-tarefas/.solo ." "rm -rf .solo && cp -r \"$REPO/examples/lista-de-tarefas/.solo\" ."
type_cmd "shape status" "shape status"
type_cmd "shape done 2" "shape done 2"
type_cmd "shape tutorial" "shape tutorial"
type_cmd "shape prompt next --no-copy" "shape prompt next --no-copy | head -n 8"

cd /
rm -rf "$DEMO"