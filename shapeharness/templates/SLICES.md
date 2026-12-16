# Stack & Regras
- **Tech:** [Ex: Python + FastAPI + SQLite / HTML + HTMX]
- **Regra:** Código direto, funções pequenas, arquivos curtos (máx. ~150 linhas) e zero over-engineering (sem padrões complexos desnecessários).
- **Design:** [Ex: minimalista, fundo claro, uma cor de destaque, texto 16px. Defina uma vez por ciclo.]
- **Componentes:** [Ex: botão primário com uma ação por tela; formulários com rótulo acima do campo]
- **Definição de Pronto (DoD):** A fatia só é concluída quando o fluxo real funciona de ponta a ponta, sem erros no terminal/console, e foi validado manualmente, incluindo os estados de tela listados na fatia (vazio, erro, sucesso).

# Fatias Verticais (Executar 1 por vez)
- [ ] **Fatia 1 (Caminho Feliz / Protótipo):** Criar estrutura mínima de pastas e fazer o fluxo principal rodar de ponta a ponta (pode usar dados em memória/mockados para validar a tela e a lógica).
- [ ] **Fatia 2 (Persistência e Validação):** Conectar ao banco de dados real, salvar/ler os registros e tratar erros básicos de entrada do usuário.
- [ ] **Fatia 3 (Acabamento e Deploy):** Revisar variáveis de ambiente, travar dependências (`requirements.txt` / Docker) e publicar em produção.