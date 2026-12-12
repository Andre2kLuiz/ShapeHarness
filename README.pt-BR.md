# ShapeHarness 🎯

![Demonstração do ShapeHarness](docs/demo.gif)

🌎 **Idioma:** [English](README.md) | [Português (Brasil)](README.pt-BR.md)

**Um Agent Harness leve e econômico em tokens para desenvolvedores solo, baseado em Shape Up e Vertical Slicing.**

A maioria dos frameworks de desenvolvimento com IA (como o BMAD) foi projetada para equipes grandes, gerando dezenas de arquivos extensos que inflam a janela de contexto da LLM e consomem tokens rapidamente. O **ShapeHarness** corta a burocracia para apenas **3 arquivos centrais** e **4 modos de agente focados**, mantendo desenvolvedores solo e assistentes de IA concentrados em colocar um MVP funcional no ar rápido.

---

## 🧠 Por que usar o ShapeHarness?

- **Zero Excesso de Contexto:** Injeta apenas a fatia exata que você está construindo no momento, economizando tokens e evitando alucinações da IA.
- **Mentalidade Shape Up:** Obriga você a definir um **Apetite** (orçamento fixo de tempo), **Rabbit Holes** (riscos que podem consumir esse orçamento) e **No-Gos** (o que não será feito) antes de escrever a primeira linha de código.
- **Vertical Slicing (Fatias Verticais):** Constrói funcionalidades completas de ponta a ponta (Banco + Lógica + Interface) uma fatia por vez, em vez de camadas técnicas desconexas.
- **Circuit Breaker:** Se uma fatia passar do apetite, o agente para e volta ao shaping, em vez de estender o prazo.
- **Slash Commands na IDE & Cópia Automática:** CLI em Python puro (apenas biblioteca padrão) que já copia os prompts direto para o seu `Ctrl+V` e integra `/help`, `/shaper`, `/slicer`, `/builder`, `/review` e `/status` direto no chat da sua IDE.

---

## 📚 Metodologia

O ShapeHarness é uma adaptação do método **Shape Up**, criado por Ryan Singer na Basecamp e publicado gratuitamente em [basecamp.com/shapeup](https://basecamp.com/shapeup). Leia o livro para entender a lógica por trás do fluxo. As ideias principais usadas aqui são:

- **Apetite em vez de estimativa:** você parte de um orçamento de tempo e molda a solução para caber nele.
- **Tempo fixo, escopo variável:** o prazo é fixo; o que é cortado é o escopo.
- **Pitch:** problema, apetite, solução, rabbit holes e no-gos, escritos antes de construir.
- **Integrar uma fatia por vez:** construir uma funcionalidade de ponta a ponta antes de expandir, para ter algo real para testar.
- **Circuit breaker:** um projeto que estoura o apetite é reformulado, não estendido.
- **Pronto significa publicado:** uma fatia só conta como concluída quando funciona no fluxo real.

O livro foi escrito para equipes de produto. O ShapeHarness aplica essas ideias a um desenvolvedor solo trabalhando com um assistente de IA. Para equipes maiores, use o método original.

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

Para instalar uma versão específica, acrescente a tag no fim, por exemplo `@v0.5.3`.

*(Para desenvolvimento local, clone o repositório e rode `pip install -e .`. No Linux, ter `xclip`, `xsel` ou `wl-copy` instalado habilita a cópia automática para a área de transferência).*

---

## 🛠️ Fluxo de Trabalho

Primeira vez aqui? Siga o guia passo a passo em [docs/TUTORIAL.md](docs/TUTORIAL.md).

### 1. Inicialize seu projeto
Entre na pasta do seu projeto e execute:
```bash
shape init
```
Isso cria o diretório `.solo/` (`PITCH.md`, `SLICES.md`, `AGENTS.md`) e os ganchos de regras da IDE (`.cursorrules`, `.windsurfrules`, `CLAUDE`, `.GitHub Copilot`).

- Dentro de um repositório Git, o `.solo/` é criado na **raiz do repositório**, mesmo que você rode o comando de uma subpasta.
- Fora de um repositório Git, ele é criado no diretório atual.
- Se você já tiver `.cursorrules` ou `.windsurfrules`, o ShapeHarness **acrescenta** as regras dentro de um bloco delimitado e mantém intacto o que já existia.

### 2. Modele e Fatie seu MVP
Gere e copie automaticamente o prompt para o agente **Shaper** (ou digite `/shaper` no chat da IA) para cortar escopo e definir seu Pitch:
```bash
shape prompt shaper
```
O Pitch inclui o apetite, o caminho feliz, os **rabbit holes** (riscos a checar antes de construir) e os no-gos.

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

Se a fatia não couber no apetite, o Builder corta detalhes dela e registra o que ficou de fora. Ele não estende o prazo. Se o apetite for estourado, o circuit breaker manda você de volta ao Shaper (`/shaper`) para reformular o problema.

Uma fatia está pronta quando funciona de ponta a ponta no fluxo real e foi testada manualmente. Depois, marque como concluída e acompanhe o progresso:
```bash
shape done 1
shape status
```

### 4. Revise e Inicie o Próximo Ciclo (V2, V3...)
Antes de publicar, rode uma revisão focada. O Reviewer olha as bordas: entradas inválidas, estados vazios, valores limite e falhas de validação.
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

> **Nota:** os templates são copiados no `shape init` e no `shape cycle`. Projetos criados com versões antigas mantêm o `PITCH.md`, o `SLICES.md` e o `AGENTS.md` que já tinham. Para usar as novas seções (rabbit holes, definição de pronto, circuit breaker), edite esses arquivos manualmente ou inicie um novo ciclo.

---

## 📋 Referência de Comandos

| Terminal CLI | Slash Command no Chat | Descrição |
| :--- | :--- | :--- |
| `shape init` | — | Inicializa templates em `.solo/` e ganchos da IDE (na raiz do Git, se houver) |
| `shape help` | `/help` | Exibe o guia completo do fluxo e comandos |
| `shape prompt shaper` | `/shaper` | Corta escopo e preenche o `PITCH.md` (apetite, rabbit holes, no-gos) |
| `shape prompt slicer` | `/slicer` | Divide o `PITCH.md` em fatias verticais |
| `shape prompt next` | `/builder [N]` | Constrói a próxima fatia pendente (ou a fatia N) |
| `shape prompt review` | `/review` | Revisa bordas, bugs e desvios de escopo |
| `shape done <N>` | — | Marca a fatia `<N>` como concluída `[x]` |
| `shape status` | `/status` | Exibe o progresso do ciclo atual |
| `shape tutorial` | — | Mostra o próximo passo, pelo estado do projeto |
| `shape cycle <nome>` | — | Arquiva o ciclo atual e reseta para V2+ (pede confirmação; `--yes` pula) |
| `shape hooks` | — | Atualiza as regras em `.cursorrules`, `.windsurfrules`, `CLAUDE.md` e `AGENTS.md` |
| `shape --version` | — | Mostra a versão instalada (`ShapeHarness 0.5.11`) |

*(Adicione `--no-copy` em qualquer comando `shape prompt` para apenas exibir no terminal sem copiar).*

### Executando comandos de subpastas

Comandos como `status`, `done`, `prompt`, `cycle` e `hooks` procuram o `.solo/` subindo a partir do diretório atual. A busca para na raiz do repositório Git, então um `.solo/` de outro projeto nunca é usado por engano. Se nenhum `.solo/` for encontrado, o comando orienta a rodar `shape init`.

---

## 🧩 Compatibilidade

O CLI funciona em qualquer terminal. Os slash commands e o comportamento dos agentes dependem de a IDE ler `.solo/AGENTS.md` e os arquivos de regras (`.cursorrules`, `.windsurfrules`, `CLAUDE.md`, `GitHub Copilot`):

| Ambiente | Situação |
| :--- | :--- |
| Cursor | Testado:  |
| Windsurf | Testado:  |
| Claude |  
| GitHub Copilot |  |
| Outras ferramentas | Não testado. Cole o prompt de `shape prompt` manualmente. |

Se um ambiente não ler `@.solo/AGENTS.md`, o agente não terá as regras. A saída de `shape prompt` sempre inclui as instruções completas, então funciona como alternativa.

## 📄 Licença

MIT
