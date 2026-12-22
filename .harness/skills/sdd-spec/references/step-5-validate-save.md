# Auditoria e gravação

Audite o rascunho antes da publicação.

- As sete seções do template possuem conteúdo específico da feature; a ausência de mudanças em interface ou dados tem justificativa vinculada ao escopo.
- Cada critério funcional, de segurança e de NFR associado tem um teste e resultado observável na matriz; cada ID aparece nos passos correspondentes do plano.
- Fronteiras de confiança, autenticação e autorização, tratamento de dados, falhas e concorrência têm análise proporcional ao risco. Controles aplicáveis têm verificação. Trate a lacuna na origem quando um controle necessário não está no PRD.
- Decisões técnicas são compatíveis com código, ADRs e requisitos citados. Registre escolhas, consequências e hipóteses aceitas.
- Cada SI liga mudanças concretas e testes reproduzíveis a um resultado. Dependências determinam a ordem. Critérios para infraestrutura são objetivos.
- Em `full`, cada critério tem cobertura P0D com pré-requisitos, ação e resultado observável. Em `lean` a cobertura está na seção 7 e nos SIs.

Execute o lint estrito sobre os arquivos preenchidos, indicando a raiz do projeto que contém o PRD:

```bash
python3 .harness/skills/sdd-spec/scripts/lint_spec.py "<pasta-do-rascunho>" --project-root . --strict --require-template
```

Avisos lexicais do lint exigem revisão semântica: mantenha alternativas rejeitadas documentadas e confirme a escolha vigente. Uma contradição real ou decisão pendente bloqueia a publicação mesmo se o lint passar.

Apresente divergências, resumo, resultado real do lint, evidências previstas e artefatos para revisão. Resolva falhas antes de solicitar aprovação. A aprovação do usuário é sobre o conteúdo e precisa ocorrer antes de salvar em `docs/specs/<id>-<slug>/`. Na publicação, releia todos os arquivos escritos e rode o lint novamente no destino.

Para refatoração FastAPI com código existente, execute também o gate estrutural da guideline FastAPI sobre os serviços. Corrija violações ou mantenha sua migração explicitamente nos passos pendentes; não declare a arquitetura já atendida apenas porque o lint do documento passou. O gate imprime o resultado no terminal.
