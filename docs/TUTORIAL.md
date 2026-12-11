# Tutorial: do zero ao primeiro ciclo

Este guia mostra o fluxo completo do ShapeHarness com um projeto de exemplo. Cada passo tem o comando, o resultado esperado e o que fazer se a saída for diferente.

Se quiser ver um ciclo pronto antes de começar, veja [`examples/lista-de-tarefas`](../examples/lista-de-tarefas/README.md).

---

## Antes de começar

Você precisa de:

- Python 3.9 ou mais novo
- Git instalado
- Uma IDE com IA que leia regras de projeto (Cursor ou Windsurf, por exemplo). O terminal funciona sem IA, mas os slash commands dependem dela.

## Passo 1: instalar

```bash
pipx install git+https://github.com/Andre2kLuiz/ShapeHarness
shape --version
```

**Esperado:** `ShapeHarness 0.5.8` (ou versão mais nova).

**Se `pipx` não existir:** instale com `sudo apt install pipx` (Linux) ou `brew install pipx` (macOS), e rode `pipx ensurepath`. Feche e reabra o terminal.

## Passo 2: criar o projeto

Crie um repositório Git para o seu app. O ShapeHarness procura o `.solo/` a partir do diretório atual e para na raiz do Git, então o repositório é importante.

```bash
mkdir minha-lista && cd minha-lista
git init -q
shape init
```

**Esperado:** mensagens confirmando a criação de `.solo/`, `.cursorrules` e `.windsurfrules`.

Depois disso, a pasta tem:

```
minha-lista/
├── .git/
├── .cursorrules
├── .windsurfrules
└── .solo/
    ├── PITCH.md
    ├── SLICES.md
    └── AGENTS.md
```

**Se o comando disser que `.solo/` já existe:** o projeto já foi iniciado. Use `shape status` para ver o estado atual.

## Passo 3: definir o Pitch (Shaper)

O Pitch define o problema, o apetite (quanto tempo você vai gastar), o caminho feliz, os riscos e o que não será feito. Ele é o ponto de partida de tudo.

No terminal, gere o prompt:

```bash
shape prompt shaper
```

O prompt é copiado para a área de transferência. Cole no chat da sua IDE (`Ctrl+V`). A IA vai fazer até 3 perguntas curtas e depois preencher o `.solo/PITCH.md`.

Ou, direto no chat, digite `/shaper`.

**Esperado:** o `PITCH.md` com o apetite, o caminho feliz, os rabbit holes e os no-gos preenchidos.

**Dica:** escolha um apetite pequeno, de 1 a 2 semanas. Se o problema não cabe nisso, corte o escopo, não estenda o prazo.

**Como saber que deu certo:** o `PITCH.md` tem um problema de uma frase, um apetite explícito e no máximo 3 itens no caminho feliz.

## Passo 4: dividir em fatias (Slicer)

Com o Pitch pronto, divida o projeto em 3 a 5 fatias verticais. Cada fatia entrega algo que funciona de ponta a ponta, não uma camada técnica isolada.

```bash
shape prompt slicer
```

Cole no chat (ou use `/slicer`). A IA preenche o `.solo/SLICES.md`.

**Esperado:** o `SLICES.md` com fatias numeradas, todas com `- [ ]`.

**Exemplo de fatia boa:** "Adicionar tarefa com título, salvar em JSON e mostrar na lista". Ela tem banco, lógica e interface, e dá para testar.

**Exemplo de fatia ruim:** "Criar a camada de banco de dados". Ninguém consegue testar isso sozinho.

**Como saber que deu certo:** cada fatia pode ser testada manualmente, sem depender das outras, exceto pela ordem.

## Passo 5: construir uma fatia por vez (Builder)

Este é o passo principal. Cada fatia é construída num chat novo, para a IA trabalhar só com o contexto necessário.

Peça o prompt da próxima fatia pendente:

```bash
shape prompt next
```

Abra um **chat novo** na IDE e cole o prompt (ou use `/builder 1`).

Quando a IA terminar, teste a fatia no fluxo real: abra o app, faça a ação e confira o resultado.

**Se a fatia não couber no apetite:** o Builder corta detalhes e registra o que ficou de fora. Ele não estende o prazo.

**Se o apetite estourar:** o circuit breaker manda você de volta ao Shaper. Use `/shaper` para reformular o problema antes de continuar.

## Passo 6: marcar a fatia como concluída

Depois de testar a fatia funcionando:

```bash
shape done 1
shape status
```

**Esperado:**

```
📊 Progresso do Ciclo Atual: 1/3 fatias concluídas.
  - [x] **Fatia 1 ...
  - [ ] **Fatia 2 ...
  - [ ] **Fatia 3 ...
```

**Atenção:** marque só depois de testar. `[x]` significa "funciona de ponta a ponta no fluxo real", não "a IA disse que terminou".

Repita os passos 5 e 6 para cada fatia.

## Passo 7: revisar antes de fechar

Quando as fatias estiverem prontas, rode a revisão:

```bash
shape prompt review
```

O Reviewer olha as bordas: entradas inválidas, estados vazios, valores limite e falhas de validação. Cole no chat ou use `/review`.

## Passo 8: fechar o ciclo

Quando todas as fatias estiverem concluídas, `shape prompt next` avisa que o ciclo terminou. Para começar o próximo:

```bash
shape cycle v1
```

O comando pede confirmação. Ele arquiva o `PITCH.md` e o `SLICES.md` atuais em `.solo/archive/v1/` e cria templates novos.

Para pular a confirmação, use `shape cycle v1 --yes`.

Depois, volte ao passo 3 para o Pitch da próxima versão (V2).

---

## Problemas comuns

| Sintoma | Causa provável | O que fazer |
| :--- | :--- | :--- |
| `Pasta '.solo' não encontrada` | Comando fora do projeto | Entre na pasta do projeto ou rode `shape init` |
| `Fatia N inválida` | Número fora da faixa | Veja o total em `shape status` |
| `/builder` não reconhecido | IDE não lê `.cursorrules` | Confira o arquivo e reinicie a IDE |
| IA ignora o escopo do PITCH | Prompt colado sem o contexto | Confirme que o chat novo tem `@.solo/PITCH.md` referenciado |
| Projeto antigo sem Rabbit Holes | Criado com versão antiga | Edite o `PITCH.md` ou inicie um ciclo novo. `shape status` avisa isso |
| Erro de permissão ou UTF-8 | Pasta `.solo/` sem escrita ou arquivo fora do UTF-8 | Corrija a permissão ou salve o arquivo em UTF-8 |

## Próximos passos

- Veja um ciclo completo em [`examples/lista-de-tarefas`](../examples/lista-de-tarefas/README.md).
- Entenda o método original em [basecamp.com/shapeup](https://basecamp.com/shapeup).
- Consulte a tabela completa de comandos no [README](../README.md).