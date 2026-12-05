# ShapeHarness 🎯

🌎 **Idioma:** [English](README.md) | [Português (Brasil)](README.pt-BR.md)

**Um Agent Harness leve e econômico em tokens para desenvolvedores solo, baseado em Shape Up e Vertical Slicing.**

A maioria dos frameworks de desenvolvimento com IA (como o BMAD) foi projetada para equipes grandes, gerando dezenas de arquivos extensos que inflam a janela de contexto da LLM e consomem tokens rapidamente. O **ShapeHarness** corta a burocracia para apenas **2 arquivos centrais** e **4 modos de agente focados**, mantendo desenvolvedores solo e assistentes de IA concentrados em colocar um MVP funcional no ar rápido.

---

## 🧠 Por que usar o ShapeHarness?

- **Zero Excesso de Contexto:** Injeta apenas a fatia exata que você está construindo no momento — economizando tokens e evitando alucinações da IA.
- **Mentalidade Shape Up:** Obriga você a definir um **Apetite** (orçamento fixo de tempo) e **No-Gos** (o que não será feito) antes de escrever a primeira linha de código.
- **Vertical Slicing (Fatias Verticais):** Constrói funcionalidades completas de ponta a ponta (Banco + Lógica + Interface) uma fatia por vez, em vez de camadas técnicas desconexas.
- **Slash Commands na IDE & Cópia Automática:** CLI em Python puro (apenas biblioteca padrão) que já copia os prompts direto para o seu `Ctrl+V` e integra `/help`, `/shaper`, `/slicer`, `/builder`, `/review` e `/status` direto no chat da sua IDE.

---

## 🚀 Instalação

### Recomendado (CLI Global via `pipx` — evita bloqueio PEP 668 no Linux)
```bash
pipx install git+https://github.com/Andre2kLuiz/ShapeHarness
```

### Ou dentro de um Ambiente Virtual (`.venv`)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install git+https://github.com/Andre2kLuiz/ShapeHarness
```

*(Para desenvolvimento local, clone o repositório e rode `pip install -e .`. No Linux, ter `xclip`, `xsel` ou `wl-copy` instalado habilita a cópia automática para a área de transferência).*

---

## 🛠️ Fluxo de Trabalho

### 1. Inicialize seu projeto
Entre na pasta do seu projeto e execute:
```bash
shape init
```
Isso cria o diretório `.solo/` (`PITCH.md`, `SLICES.md`, `AGENTS.md`) e os ganchos de regras da IDE (`.cursorrules`, `.windsurfrules`).

- Dentro de um repositório Git, o `.solo/` é criado na **raiz do repositório**, mesmo que você rode o comando de uma subpasta.
- Fora de um repositório Git, ele é criado no diretório atual.
- Se você já tiver `.cursorrules` ou `.windsurfrules`, o ShapeHarness **acrescenta** as regras dentro de um bloco delimitado e mantém intacto o que já existia.

### 2. Modele e Fatie seu MVP
Gere e copie automaticamente o prompt para o agente **Shaper** (ou digite `/shaper` no chat da IA) para cortar escopo e definir seu Pitch:
```bash
shape prompt shaper
```
Com o `PITCH.md` pronto, divida o projeto em 3 a 5 fatias verticais completas (ou digite `/slicer`):
```bash
shape prompt slicer
```

### 3. Construa uma fatia por vez (Contexto Limpo)
Abra um chat novo na sua IDE com IA e puxe automaticamente o prompt da **próxima fatia pendente** (já copiado para o seu `Ctrl+V`):
```bash
shape prompt next
```
*(Ou escolha uma fatia específica com `shape prompt builder --slice 1` ou `/builder 1` no chat. Números de fatia fora da faixa válida são recusados com a faixa correta exibida na mensagem.)*

Após testar a fatia funcionando, marque como concluída e acompanhe o progresso:
```bash
shape done 1
shape status
```

### 4. Revise e Inicie o Próximo Ciclo (V2, V3...)
Antes de publicar, rode uma revisão focada em bugs e escopo:
```bash
shape prompt review
```
Pronto para a V2? Arquive o ciclo atual e comece um novo:
```bash
shape cycle v1
```
O `shape cycle` pede confirmação antes de mover os arquivos. Use `shape cycle v1 --yes` para pular a confirmação. O nome do ciclo pode conter apenas letras, números, `.`, `_` e `-`, e precisa começar com letra ou número.

### 5. Atualize as regras da IDE
Se você instalou uma versão mais nova do ShapeHarness, atualize as regras em `.cursorrules` e `.windsurfrules`:
```bash
shape hooks
```
Só o bloco do ShapeHarness é substituído; o restante dos arquivos é preservado.

---

## 📋 Referência de Comandos

| Terminal CLI | Slash Command no Chat | Descrição |
| :--- | :--- | :--- |
| `shape init` | — | Inicializa templates em `.solo/` e ganchos da IDE (na raiz do Git, se houver) |
| `shape help` | `/help` | Exibe o guia completo do fluxo e comandos |
| `shape prompt shaper` | `/shaper` | Corta escopo e preenche o `PITCH.md` |
| `shape prompt slicer` | `/slicer` | Divide o `PITCH.md` em fatias verticais |
| `shape prompt next` | `/builder [N]` | Constrói a próxima fatia pendente (ou a fatia N) |
| `shape prompt review` | `/review` | Revisa o código em busca de bugs e desvios |
| `shape done <N>` | — | Marca a fatia `<N>` como concluída `[x]` |
| `shape status` | `/status` | Exibe o progresso do ciclo atual |
| `shape cycle <nome>` | — | Arquiva o ciclo atual e reseta para V2+ (pede confirmação; `--yes` pula) |
| `shape hooks` | — | Atualiza as regras em `.cursorrules` e `.windsurfrules` |
| `shape --version` | — | Mostra a versão instalada (`ShapeHarness 0.3.0`) |

*(Adicione `--no-copy` em qualquer comando `shape prompt` para apenas exibir no terminal sem copiar).*

### Executando comandos de subpastas

Comandos como `status`, `done`, `prompt`, `cycle` e `hooks` procuram o `.solo/` subindo a partir do diretório atual. A busca para na raiz do repositório Git, então um `.solo/` de outro projeto nunca é usado por engano. Se nenhum `.solo/` for encontrado, o comando orienta a rodar `shape init`.

---

## 📄 Licença

MIT