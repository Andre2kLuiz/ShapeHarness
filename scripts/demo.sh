#!/usr/bin/env bash
set -e

REPO_ROOT="$(pwd)"
DEMO_DIR="/tmp/demo-barbearia"
CAST_FILE="/tmp/shapeharness_demo.cast"
GIF_OUT="$REPO_ROOT/docs/demo.gif"
AGG_BIN="/tmp/agg"

# 1. Verifica dependências (asciinema + agg)
if ! command -v asciinema &> /dev/null; then
    echo "📦 Instalando asciinema..."
    sudo apt update && sudo apt install -y asciinema
fi

if ! command -v agg &> /dev/null && [ ! -f "$AGG_BIN" ]; then
    echo "⬇️  Baixando agg (conversor cast -> gif)..."
    AGG_CMD=$(command -v agg) || { echo "Instale o agg: https://github.com/asciinema/agg/releases"; exit 1; }
    chmod +x "$AGG_BIN"
fi
AGG_CMD=$(command -v agg || echo "$AGG_BIN")

# 2. Prepara ambiente realista em /tmp/demo-barbearia
rm -rf "$DEMO_DIR" "$CAST_FILE"
mkdir -p "$DEMO_DIR"
cd "$DEMO_DIR"
git init -q
shape init > /dev/null

cat << 'EOF' > .solo/PITCH.md
# Pitch: AgendaBarbearia MVP
- **O que é (uma frase):** Sistema web leve para barbeiros gerenciarem horários sem conflitos.
- **Apetite (Prazo Máximo):** 1 semana (12 horas)
- **Problema:** Conflitos de horário anotados no papel e WhatsApp.
- **Usuário:** Dono da barbearia e barbeiros parceiros.
- **Sucesso (Critério do Ciclo):** Cliente agenda em menos de 1 minuto sem choque de horário.

## Rabbit Holes (riscos que podem consumir o apetite)
- Integração oficial com API do WhatsApp (deixar fora do MVP)

## No-Gos (Proibido fazer agora)
- Gateway de pagamento online e painel financeiro complexo
EOF

cat << 'EOF' > .solo/SLICES.md
# Stack & Regras
- **Tech:** Python + FastAPI + SQLite + HTML/HTMX
- **Regra:** Código direto, arquivos curtos e zero over-engineering.
- **Definição de Pronto (DoD):** Fluxo funciona de ponta a ponta sem erros no console.

# Fatias Verticais (Executar 1 por vez)
- [ ] **Fatia 1 (Caminho Feliz):** Criar horário e listar agenda do dia em memória.
- [ ] **Fatia 2 (Persistência e Bloqueio):** Salvar no SQLite e impedir horários duplicados.
- [ ] **Fatia 3 (Link Público):** Página simples para o cliente escolher barbeiro e horário.
EOF

clear
echo "=================================================================="
echo "🎬 ROTEIRO DA GRAVAÇÃO (digite com calma e dê 2s entre comandos):"
echo ""
echo "  1. shape prompt shaper --no-copy"
echo "  2. shape status"
echo "  3. shape done 1"
echo "  4. exit   (ou Ctrl+D para finalizar e gerar o GIF)"
echo "=================================================================="
read -p "Pressione ENTER para iniciar a gravação..."

# 3. Grava o terminal com tamanho ideal para o README do GitHub
asciinema rec "$CAST_FILE" --cols 95 --rows 26 --overwrite

# 4. Converte para GIF otimizado
echo "🎨 Gerando $GIF_OUT..."
mkdir -p "$REPO_ROOT/docs"
"$AGG_CMD" --theme monokai --font-size 15 --speed 1.1 "$CAST_FILE" "$GIF_OUT"

# 5. Limpa arquivos temporários
rm -rf "$DEMO_DIR" "$CAST_FILE"
cd "$REPO_ROOT"

echo "✅ Pronto! Novo GIF salvo em: $GIF_OUT"
