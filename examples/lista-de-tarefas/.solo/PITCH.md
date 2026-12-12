# Pitch: Lista de Tarefas V2 — Prazos e Filtro
- **Apetite (Prazo Máximo):** 2 semanas
- **Problema:** Tarefas sem data limite se acumulam e não dá para saber o que vence primeiro.
- **Usuário:** Eu mesmo, usando a lista no dia a dia.

## Caminho Feliz (Core do Ciclo)
1. Usuário adiciona uma tarefa com data limite.
2. A lista mostra as tarefas ordenadas pela data limite.
3. Usuário filtra por "pendentes" e vê só o que falta fazer.

## Rabbit Holes (riscos que podem consumir o apetite)
- Fuso e formatos de data podem gerar bugs. Aceitar só o formato AAAA-MM-DD e não tratar fuso horário.
- Escrita do JSON pode ficar pela metade se o programa fechar durante o salvamento. Usar escrita atômica (gravar em arquivo temporário e substituir).

## No-Gos (Proibido fazer agora)
- Sem login nem múltiplos usuários.
- Sem notificações por e-mail.
- Sem tarefas recorrentes.
