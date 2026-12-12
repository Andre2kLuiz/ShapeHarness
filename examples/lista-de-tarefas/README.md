# Exemplo: Lista de Tarefas

Um ciclo real de planejamento com o ShapeHarness. O código do app não está aqui: o exemplo mostra só os artefatos do método, para você ver como o escopo, as fatias e o arquivo de ciclo se relacionam.

## O que observar

- **`archive/v1/`**: a V1 já fechada. O PITCH tem apetite de 1 semana e uma lista curta de No-Gos. Todas as fatias estão `[x]`.
- **`PITCH.md` da V2**: apetite de 2 semanas. Os **Rabbit Holes** dizem onde o tempo pode escapar (formato de data e escrita do JSON). Os **No-Gos** dizem o que não entra neste ciclo.
- **`SLICES.md` da V2**: três fatias verticais, cada uma entregando algo visível do início ao fim. A Fatia 1 já está concluída; a Fatia 2 é a próxima.

## Testando você mesmo

A partir desta pasta:

```bash
cd examples/lista-de-tarefas
shape status
```

Esperado: `1/3 fatias concluídas`.

```bash
shape prompt next --no-copy
```

Esperado: o prompt do Builder para a **Fatia 2**.

Não rode `shape done` nem `shape cycle` aqui, porque eles alteram os arquivos de exemplo. Para praticar, copie a pasta para outro lugar antes.
