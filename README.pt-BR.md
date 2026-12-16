# ShapeHarness 🎯

![Demonstração do ShapeHarness](docs/demo.gif)

🌎 **Idioma:** [English](README.md) | [Português (Brasil)](README.pt-BR.md)

**Um Agent Harness leve e econômico em tokens para desenvolvedores solo, baseado em Shape Up e Vertical Slicing.**

A maioria dos frameworks de desenvolvimento com IA (como o BMAD) foi projetada para equipes grandes, gerando dezenas de arquivos extensos que inflam a janela de contexto da LLM e consomem tokens rapidamente. O **ShapeHarness** corta a burocracia para apenas **3 arquivos centrais** (`PITCH.md`, `SLICES.md`, `AGENTS.md`) e **4 modos de agente focados**, mantendo desenvolvedores solo e assistentes de IA concentrados em colocar um MVP funcional no ar rápido.

---

## 🧠 Por que usar o ShapeHarness?

- **Sem excesso de contexto:** injeta apenas a fatia que você está construindo no momento, economizando tokens e reduzindo alucinações da IA.
- **Mentalidade Shape Up:** defina um **Apetite** (orçamento fixo de tempo), **Rabbit Holes** (riscos) e **No-Gos** (o que não será feito) antes de escrever código.
- **Vertical Slicing:** constrói funcionalidades de ponta a ponta, uma fatia por vez, em vez de camadas técnicas desconexas.
- **Circuit Breaker:** se uma fatia passar do apetite, replaneje o problema em vez de estender o prazo.
- **CLI em Python puro:** apenas biblioteca padrão, com prompts copiados para a área de transferência e slash commands para o chat da sua IDE.

---

## 📚 Metodologia

O ShapeHarness adapta o método **Shape Up**, criado por Ryan Singer na Basecamp e publicado gratuitamente em [basecamp.com/shapeup](https://basecamp.com/shapeup). O livro foi escrito para equipes de produto. O ShapeHarness aplica suas ideias principais a um desenvolvedor solo trabalhando com um assistente de IA:

- **Apetite em vez de estimativa:** parta de um orçamento de tempo e molde a solução para caber nele.
- **Tempo fixo, escopo variável:** o prazo é fixo; o que é cortado é o escopo.
- **Pitch:** problema, apetite, solução, rabbit holes e no-gos, escritos antes de construir.
- **Integrar uma fatia por vez:** construa uma funcionalidade de ponta a ponta antes de expandir.
- **Circuit breaker:** um projeto que estoura o apetite é replanejado, não estendido.
- **Definição de pronto:** uma fatia só está concluída quando funciona de ponta a ponta no fluxo real e foi testada manualmente.

Para equipes maiores, use o método original.

---

## ✅ Requisitos

- Python 3.9 ou mais novo
- Git (o ShapeHarness usa a raiz do Git para localizar o `.solo/`)
- Opcional: `xclip`, `xsel` ou `wl-copy` no Linux, para cópia automática para a área de transferência

---

## 🚀 Instalação

### Recomendado (CLI global via `pipx`, que evita a restrição PEP 668 no Linux)
```bash
pipx install git+https://github.com/Andre2kLuiz/ShapeHarness
```

### Ou dentro de um ambiente virtual (`.venv`)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install git+https://github.com/Andre2kLuiz/ShapeHarness
```

Para instalar uma versão específica, acrescente a tag no fim, por exemplo `@v0.5.11`.

Para desenvolvimento local, clone o repositório e rode `pip install -e .`.

---

## 🛠️ Fluxo de Trabalho

Primeira vez aqui? Siga o guia passo a passo em [docs/TUTORIAL.md](docs/TUTORIAL.md), ou rode `shape tutorial` a qualquer momento para ver o próximo passo do seu projeto.

### 1. Inicialize seu projeto
```bash
shape init
```
Isso cria o `.solo/` (com `PITCH.md`, `SLICES.md` e `AGENTS.md`) e os arquivos de regras da IDE: `.cursorrules`, `.windsurfrules`, `CLAUDE.md` e `AGENTS.md`.

- Dentro de um repositório Git, o `.solo/` é criado na **raiz do repositório**, mesmo que você rode o comando de uma subpasta.
- Fora de um repositório Git, ele é criado no diretório atual.
- Se algum desses arquivos de regras já existir, o ShapeHarness **acrescenta** as regras dentro de um bloco delimitado e mantém o seu conteúdo intacto.

### 2. Modele e fatie seu MVP
```bash
shape prompt shaper
```
Cole o prompt no chat da IA (ou digite /shaper). O Shaper conduz uma entrevista guiada em 2 turnos (propósito, dor e critério de sucesso no Turno 1; apetite, rabbit holes, no-gos e stack no Turno 2) para evitar Vibe Coding sem direção antes de preencher o PITCH.md.

Com o `PITCH.md` pronto, divida o projeto em 3 a 5 fatias verticais:
```bash
shape prompt slicer
```

### 3. Construa uma fatia por vez (contexto limpo)
Abra um chat novo na sua IDE e pegue o prompt da **próxima fatia pendente**:
```bash
shape prompt next
```
*(Ou escolha uma fatia com `shape prompt builder --slice 1` ou `/builder 1`. Números fora da faixa válida são recusados, e a mensagem mostra a faixa correta.)*

Se a fatia não couber no apetite, o Builder corta detalhes e registra o que ficou de fora. Ele não estende o prazo. Se o apetite for estourado, o circuit breaker manda você de volta ao Shaper (`/shaper`).

Uma fatia está pronta quando funciona de ponta a ponta no fluxo real e foi testada manualmente. Depois, marque:
```bash
shape done 1
shape status
```
O shape status exibe o ciclo como um quadro Kanban no terminal (FAZENDO [WIP: 1], A FAZER e CONCLUÍDO), mantendo o foco em uma fatia por vez.

Quando todas as fatias estiverem concluídas, `shape prompt next` avisa que o ciclo terminou.

### 4. Revise e inicie o próximo ciclo (V2, V3...)
```bash
shape prompt review
```
O Reviewer olha as bordas: entradas inválidas, estados vazios, valores limite e falhas de validação.

Quando o ciclo terminar, arquive-o e comece o próximo:
```bash
shape cycle v1
```
O nome é o do ciclo que você está **fechando**, não o do próximo. O comando move o `PITCH.md` e o `SLICES.md` atuais para `.solo/archive/v1/` e cria templates novos. Ele pede confirmação; use `shape cycle v1 --yes` para pular. O nome pode conter apenas letras, números, `.`, `_` e `-`, e precisa começar com letra ou número.

### 5. Atualize as regras da IDE
Se você instalou uma versão mais nova do ShapeHarness, atualize os arquivos de regras:
```bash
shape hooks
```
Só o bloco do ShapeHarness é substituído; o restante de cada arquivo é preservado.

> **Nota:** os templates são copiados no `shape init` e no `shape cycle`. Projetos criados com versões antigas mantêm os arquivos que já tinham. Para usar seções novas, como Rabbit Holes ou a definição de pronto, edite os arquivos manualmente ou inicie um novo ciclo. O `shape status` avisa quando alguma seção está faltando.

---

## 📋 Referência de Comandos

| Terminal CLI | Slash Command no Chat | Descrição |
| :--- | :--- | :--- |
| `shape init` | — | Inicializa templates em `.solo/` e arquivos de regras da IDE (na raiz do Git, se houver) |
| `shape help` | `/help` | Exibe o guia completo do fluxo e comandos |
| `shape prompt shaper` | `/shaper` | Conduz entrevista de descoberta em 2 turnos, corta escopo e preenche o `PITCH.md` |
| `shape prompt slicer` | `/slicer` | Divide o `PITCH.md` em fatias verticais |
| `shape prompt next` | `/builder [N]` | Constrói a próxima fatia pendente (ou a fatia N) |
| `shape prompt review` | `/review` | Revisa bordas, bugs e desvios de escopo |
| `shape done <N>` | — | Marca a fatia `<N>` como concluída `[x]` |
| `shape status` | `/status` | Exibe o progresso do ciclo atual em formato Kanban (`FAZENDO [WIP: 1]`, `A FAZER`, `CONCLUÍDO`) |
| `shape tutorial` | — | Mostra o próximo passo, pelo estado do projeto |
| `shape cycle <nome>` | — | Arquiva o ciclo que você está fechando e reseta o `.solo/` (pede confirmação; `--yes` pula) |
| `shape hooks` | — | Atualiza as regras em `.cursorrules`, `.windsurfrules`, `CLAUDE.md` e `AGENTS.md` |
| `shape --version` | — | Mostra a versão instalada (`ShapeHarness 0.5.14`) |

*(Adicione `--no-copy` em qualquer comando `shape prompt` para exibir sem copiar para a área de transferência.)*

### Executando comandos de subpastas

Comandos como `status`, `done`, `prompt`, `cycle`, `hooks` e `tutorial` procuram o `.solo/` subindo a partir do diretório atual. A busca para na raiz do repositório Git, então o `.solo/` de outro projeto nunca é usado por engano.

---

## 🧪 Exemplo

[`examples/lista-de-tarefas`](examples/lista-de-tarefas/README.md) mostra um ciclo concluído: uma V1 arquivada e uma V2 em andamento, com os artefatos que o método produz.

---

## 🧩 Compatibilidade

O CLI funciona em qualquer terminal. Os slash commands e o comportamento dos agentes dependem de a IDE ler os arquivos de regras.

| Ambiente | Arquivo de regras | Situação |
| :--- | :--- | :--- |
| Cursor | `.cursorrules` | A verificar |
| Windsurf | `.windsurfrules` | A verificar |
| Claude Code | `CLAUDE.md` | A verificar |
| Outras ferramentas | `AGENTS.md` (raiz ou `.solo/`) | Não testado. Cole a saída de `shape prompt` manualmente. |

Se o seu ambiente não ler `@.solo/AGENTS.md`, cole o conteúdo desse arquivo no chat junto com o prompt.

---

## 📄 Licença

MIT. Veja [LICENSE](LICENSE).