# ShapeHarness 🎯

🌎 **Idioma:** [English](README.md) | [Português (Brasil)](README.pt-BR.md)

**Um Agent Harness leve e econômico em tokens para desenvolvedores solo, baseado em Shape Up e Vertical Slicing.**

A maioria dos frameworks de desenvolvimento com IA (como o BMAD) foi projetada para equipes grandes, gerando dezenas de arquivos extensos que inflam a janela de contexto da LLM e consomem tokens rapidamente. O **ShapeHarness** corta a burocracia para apenas **2 arquivos centrais** e **3 modos de agente focados**, mantendo desenvolvedores solo e assistentes de IA concentrados em colocar um MVP funcional no ar rápido.

---

## 🧠 Por que usar o ShapeHarness?

- **Zero Excesso de Contexto:** Injeta apenas a fatia exata que você está construindo no momento — economizando tokens e evitando alucinações da IA.
- **Mentalidade Shape Up:** Obriga você a definir um **Apetite** (orçamento fixo de tempo) e **No-Gos** (o que não será feito) antes de escrever a primeira linha de código.
- **Vertical Slicing (Fatias Verticais):** Constrói funcionalidades completas de ponta a ponta (Banco + Lógica + Interface) uma fatia por vez, em vez de camadas técnicas desconexas.
- **Cópia Automática & Zero Dependências:** CLI em Python puro (apenas biblioteca padrão) que já copia os prompts direto para o seu `Ctrl+V`. Funciona perfeitamente com Antigravity, Cursor, Windsurf, VS Code ou qualquer chat de IA.

---

## 🚀 Instalação

Instale diretamente do GitHub via `pip` ou `pipx`:

```bash
pip install git+https://github.com
```

*(Ou clone o repositório e rode `pip install -e .` para desenvolvimento local. No Linux, ter `xclip`, `xsel` ou `wl-copy` instalado habilita a cópia automática para a área de transferência).*

---

## 🛠️ Fluxo de Trabalho (3 Passos Simples)

### 1. Inicialize seu projeto
Entre na pasta do seu projeto e execute:
```bash
shape init
```
Isso cria o diretório `.solo/` com os arquivos `PITCH.md`, `SLICES.md` e `AGENTS.md`.

### 2. Modele e Fatie seu MVP
Gere e copie automaticamente o prompt para o agente **Shaper** cortar escopo e definir seu Pitch:
```bash
shape prompt shaper
```
Com o `PITCH.md` pronto, divida o projeto em 3 a 5 fatias verticais completas:
```bash
shape prompt slicer
```

### 3. Construa uma fatia por vez (Contexto Limpo)
Abra um chat novo na sua IDE com IA, gere o prompt focado para a fatia atual (ele já vai direto para a área de transferência) e cole com `Ctrl+V`:
```bash
shape prompt builder --slice 1
```
Teste a fatia funcionando, marque `[x]` no arquivo `.solo/SLICES.md`, faça o commit do código e acompanhe seu progresso a qualquer momento com:
```bash
shape status
```

### Opções Extras do CLI
- `shape prompt <agente> --no-copy`: Exibe o prompt apenas no terminal, sem copiar para a área de transferência.
- `shape --version`: Mostra a versão instalada (`ShapeHarness 0.2.0`).

---

## 📄 Licença

MIT
