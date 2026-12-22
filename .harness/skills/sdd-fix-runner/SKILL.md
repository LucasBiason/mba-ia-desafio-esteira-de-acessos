---
name: sdd-fix-runner
description: "Corrige um bug reportado pelo usuário ou uma falha comprovada por avaliação ou revisão. Localiza o critério, reproduz o problema, planeja a correção, distingue ajuste delimitado de replanejamento e verifica o resultado. Use when: corrigir falhas do evaluator, consertar teste reprovado ou executar triagem de falhas. NÃO use para: implementar features novas (use sdd-implement), avaliar e emitir veredito de aceite (use sdd-evaluate) ou refatorar fora do bug apontado. Keywords: sdd-fix-runner, corrigir falhas, consertar teste, triagem de falhas, bug resolution, fix runner, retry cycle, fix commit."
domain: sdd
tags: [fix, bug-resolution, evaluator, harness, correcao]
version: 1.0.0
risk_tier: medium
based_on: "Spec-Driven Development + harness engineering (Conventional Commits)"
permissions:
  files:
    read: ["docs/**", ".harness/**", "AGENTS.md", "README*", "src/**", "app/**", "apps/**", "packages/**", "services/**", "frontend/**", "backend/**", "web/**", "lib/**", "internal/**", "tests/**", "test/**", "scripts/**", "config/**", "migrations/**", "db/**", "**/package.json", "**/pyproject.toml", "**/go.mod", "**/Cargo.toml", "**/composer.json", "**/Gemfile", "**/pom.xml", "**/*.csproj", "**/Dockerfile", "**/docker-compose*.yml", "**/compose*.yaml", "**/.progress.md"]
    deny_read: [".vault/**", "**/.vault/**", ".env*", "**/.env*", "**/*.pem", "**/*.key", "**/id_rsa", "**/id_ed25519", "**/.netrc"]
    write: ["docs/**", "src/**", "app/**", "apps/**", "packages/**", "services/**", "frontend/**", "backend/**", "web/**", "lib/**", "internal/**", "tests/**", "test/**", "scripts/**", "config/**", "migrations/**", "db/**", "package.json", "pyproject.toml", "Makefile", "tsconfig.json", "vitest.config.*", "jest.config.*", "pytest.ini", "playwright.config.*", "compose*.yaml", "docker-compose*.yml", "Dockerfile", "requirements*.txt", "uv.lock", "package-lock.json", "pnpm-lock.yaml", "yarn.lock", "Cargo.toml", "Cargo.lock", "go.mod", "go.sum"]
    deny_write:
      - ".vault/**"
      - "AGENTS.md"
      - "CLAUDE.md"
      - "GEMINI.md"
      - "**/.env*"
      - "**/SOUL.md"
      - "**/MEMORY.md"
  network:
    allow: []
    deny: "*"
  shell:
    allow: ["git", "pytest", "npm", "pnpm", "vitest", "eslint", "ruff", "tsc"]
    deny: "*"
references:
  - ler-fails-evidencia
  - correcao-estrutural-vs-minima
  - corrigir-e-commitar
  - quando-nao-rodar
  - fase-heal
---
# sdd-fix-runner

Corrige um defeito reportado pelo usuário ou comprovado por `sdd-evaluate` ou `sdd-codereview`. Recebe o problema, o resultado esperado, a evidência disponível e a feature afetada. Quando faltar um caso reproduzível, investiga primeiro e registra a hipótese e o que falta comprovar.

Resultados, hipóteses, contadores de tentativas, roteiros e provas ficam no chat ou no diretório externo confirmado da execução, fora de todos os repositórios envolvidos. Não crie relatórios ou evidências no consumidor, mesmo ignorados. Vincule o registro à revisão e aos arquivos afetados; sem destino externo acessível, informe persistência pendente. Não leia nem copie segredos para o registro.

## Fluxo

```mermaid
flowchart TB
    A["Pedido de correção ou relatório de falha"] --> B["Localizar critério, evidência e código afetado"]
    B --> C{"Falha reproduzida ou causa demonstrada?"}
    C -->|"Falta evidência"| D["Investigar e registrar o resultado"]
    D --> B
    C -->|"Sim"| E{"Correção altera requisito, contrato ou arquitetura?"}
    E -->|"Sim"| F["Preparar replanejamento em sdd-spec"]
    E -->|"Correção delimitada"| G["Apresentar plano de correção"]
    G --> H["Aplicar a correção autorizada"]
    H --> I["Executar verificação focal e regressões pertinentes"]
    I -->|"Falha"| J{"Menos de três falhas neste episódio?"}
    J -->|"Sim, hipótese revisada"| H
    J -->|"Limite alcançado"| K["Expor evidência e condição de retomada"]
    I -->|"Passou"| L["Registrar diff e evidência"]
    L --> M["Nova avaliação por sdd-evaluate"]
    F --> N["Implementar plano revisado por sdd-implement"]
```

## 1. Resolver o problema

Leia `references/ler-fails-evidencia.md`. Localize o caso, o resultado esperado e a evidência concreta. Compare com o requisito e a spec para distinguir falha de implementação, lacuna de requisito e falha de ambiente.

Um pedido direto de correção é uma entrada válida. A etapa pode investigar e produzir um plano a partir de um relato do usuário, mesmo que ainda não exista `eval-report`. Registre esse relato como a origem da ocorrência e indique a evidência obtida durante a reprodução.

Use o recorte do defeito e os arquivos chamados por ele. Preserve outras alterações locais. Em dados sensíveis, registre a ocorrência e a localização com valores suprimidos.

## 2. Triar e planejar a correção

Leia `references/correcao-estrutural-vs-minima.md`. Explique causa, arquivos envolvidos, ação proposta e como verificar o resultado.

- Correção delimitada resolve o defeito dentro do comportamento aprovado.
- Mudança de requisito, contrato público, modelo de dados ou decisão arquitetural exige atualizar a origem e reabrir os passos afetados com `sdd-spec`.
- Para decisão que merece registro histórico, use o processo ADR da fase 2 de `sdd-design-docs`.
- Alterações destrutivas ou ações externas precisam do escopo e da autorização correspondentes.

Reaproveite a autorização já dada pelo usuário para correções do escopo pedido. Uma questão nova de produto precisa de decisão explícita antes de virar requisito.

## 3. Aplicar e verificar

Leia `references/fase-heal.md` e `references/corrigir-e-commitar.md`. Aplique a menor mudança que resolve a causa e preserve o comportamento esperado pelos outros chamadores.

Execute primeiro o caso que demonstrou a falha. Amplie para os testes que cobrem os efeitos da correção. Mantenha os critérios originais e as asserções relevantes. Se o ambiente impedir a verificação, registre a condição e a cobertura pendente.

A primeira verificação com falha atribuível à correção já é tentativa 1. Falha de ambiente sem execução é bloqueio com prova pendente, não tentativa de produto nem aprovação. Não faça uma quarta execução automática por interpretar três retries além da primeira falha.

Conte as tentativas no mesmo episódio de correção, incluindo as hipóteses anteriores. Após a terceira falha consecutiva, pare e apresente a causa investigada, as tentativas, os resultados e a condição de retomada para revisão humana. Trocar a hipótese, reinvocar a skill ou abrir outra sessão não zera esse contador. Só retome com uma decisão de revisão ou um plano corrigido que resolva o bloqueio, registrando a origem do novo episódio. Uma correção estrutural retorna à spec com o problema, a causa, os critérios afetados e os SIs a revisar.

## 4. Entregar a evidência

Mostre a causa confirmada, o diff, os comandos e resultados observados e o que ainda falta verificar. `sdd-evaluate` faz a nova avaliação independente. A preparação de commit, push e PR pertence a `sdd-delivery`, dentro da autorização da entrega.

O resultado pode ser correção verificada, falha de ambiente, necessidade de replanejamento ou investigação pendente. Registre o resultado sem marcar aceite humano ou integração como concluídos antes da respectiva evidência.

## Reference Index

| Recurso | Quando consultar |
| --- | --- |
| `references/ler-fails-evidencia.md` | Localizar o caso, a causa provável e o ponto afetado |
| `references/correcao-estrutural-vs-minima.md` | Decidir se a correção cabe no contrato existente |
| `references/fase-heal.md` | Aplicar uma correção delimitada e verificável |
| `references/corrigir-e-commitar.md` | Registrar a prova e preparar a entrega da correção |
| `references/quando-nao-rodar.md` | Identificar autorização ausente ou condição que impede a ação |
