# Como medir a economia de tokens

Hipótese: construir cada fatia em um chat novo, com só PITCH, SLICES, AGENTS e a fatia atual, consome menos tokens e gera menos trabalho fora do escopo do que construir tudo em um chat longo.

## Protocolo

1. Escolha um MVP pequeno, com 3 fatias. Use o mesmo PITCH nas duas condições.
2. Condição A: construa as três fatias num único chat longo.
3. Condição B: construa cada fatia num chat novo, com `shape prompt next`.
4. Registre por fatia, para cada condição:

| Métrica | Como medir |
| :--- | :--- |
| Tokens consumidos | Painel de uso da IDE ou da API, no início e no fim da fatia |
| Rodadas até a fatia funcionar | Contagem de mensagens do usuário |
| Arquivos criados fora do escopo | Comparar `git status` com a lista da fatia |
| Retrabalhos | Mensagens de correção ("isso não era o que eu pedi") |

5. Repita com pelo menos dois MVPs diferentes. Com amostra pequena, o resultado é indicativo, não prova.

## Estimativa do contexto injetado

`scripts/medir_contexto.py` estima o tamanho do contexto fixo que cada chat novo recebe (PITCH + SLICES + AGENTS). É uma aproximação de 4 caracteres por token, não a contagem real do modelo.