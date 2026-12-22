---
name: sdd-design-docs
description: "Cria documentação arquitetural com diagramas C4, fluxos de dados, modelos entidade-relacionamento e ADRs em um processo integrado. Use when: documentar a arquitetura, desenhar C4 e fluxos de dados, modelar entidades de domínio ou registrar decisões arquiteturais com trade-offs. NÃO use para: especificação técnica de feature (use sdd-spec), requisitos de produto (use sdd-prd) ou implementação (use sdd-implement). Contratos de API seguem a guideline api-design na sdd-spec. Keywords: design doc, hld, c4 context, container, fluxo de dados, dfd, entidade relacionamento, er diagram, arquitetura, architecture, ddd, decisao arquitetural, MADR."
domain: sdd
tags: [sdd, hld, c4, arquitetura, data-model, sdd-design-docs, er-diagram]
version: 1.0.0
risk_tier: low
based_on: Spec-Driven Development + harness engineering (C4 model, MADR, DDD tatico)
permissions:
  files:
    read: ["docs/**", ".harness/**", "AGENTS.md", "README*", "src/**", "app/**", "apps/**", "packages/**", "services/**", "frontend/**", "backend/**", "web/**", "lib/**", "internal/**", "tests/**", "test/**", "scripts/**", "config/**", "migrations/**", "db/**", "**/package.json", "**/pyproject.toml", "**/go.mod", "**/Cargo.toml", "**/composer.json", "**/Gemfile", "**/pom.xml", "**/*.csproj", "**/Dockerfile", "**/docker-compose*.yml", "**/compose*.yaml"]
    deny_read: [".vault/**", "**/.vault/**", ".env*", "**/.env*", "**/*.pem", "**/*.key", "**/id_rsa", "**/id_ed25519", "**/.netrc"]
    write: ["docs/**"]
    deny_write:
      [
        ".vault/**",
        "AGENTS.md",
        "CLAUDE.md",
        "GEMINI.md",
        "**/.env*",
        "**/SOUL.md",
        "**/MEMORY.md",
      ]
  network: { allow: [], deny: "*" }
  shell:
    allow: ["mkdir", "ls", "find", "cat", "head", "grep", "git"]
    deny: "*"
references:
  - references/architecture.md
  - references/c4-context.md
  - references/data-model.md
  - references/quando-gerar.md
  - references/integracao-sdd.md
  - references/decisoes-adr.md
  - references/fase-1-preflight.md
  - references/fase-2-analise-adr.md
  - references/fase-3-diagramas.md
  - references/fase-4-documentacao.md
  - references/design-doc-template.md
---


# sdd-design-docs — arquitetura, decisões e diagramas

Conduz um processo único em quatro fases. A análise e a escrita de ADR pertencem à fase 2, com templates e regras em `references/adr/`; não há seleção de uma skill ou modo ADR. Leia apenas a referência da fase atual e os detalhes que o escopo exige.

## Fluxo

```mermaid
flowchart TB
    START["Solicitação de documentação arquitetural"] --> PREF["1. Preflight: PRD, documentos existentes e evidências"]
    PREF --> INPUT{"PRD e escopo suficientes?"}
    INPUT -->|não| LACUNA["Registrar lacuna e retomar sdd-prd ou entrevista"]
    INPUT -->|sim| PLAN["Definir plano de documentos e reutilizar aprovação existente"]
    PLAN --> DEC["2. Analisar decisões: 3 Es, impacto e histórico ADR"]
    DEC --> CAND{"Há candidato qualificado pelos 3 Es?"}
    CAND -->|não| NONE["Registrar motivo; não criar ADR"]
    NONE --> DIAG["3. Diagramas: C1/C2 e modelos pertinentes ao objetivo"]
    CAND -->|sim| EXISTS{"ADR existente representa a decisão atual?"}
    EXISTS -->|sim| REUSE["Reutilizar ADR e conferir vínculos"]
    REUSE --> DIAG
    EXISTS -->|não| CHOICE{"Há escolha estrutural ainda sem confirmação?"}
    CHOICE -->|sim| ASK["Apresentar contexto, opções e trade-offs ao usuário"]
    ASK --> CONFIRM{"Decisão confirmada?"}
    CONFIRM -->|não| PENDING["Registrar pendência; não marcar como accepted"]
    CONFIRM -->|sim| ADR["Numerar e preencher ADR; atualizar índice e vínculos"]
    CHOICE -->|não| ADR
    PENDING --> DIAG
    ADR --> DIAG
    DIAG --> DOC["4. Documento pelo gabarito; conferir texto, links e diagramas"]
    DOC --> VALID{"Evidências e coerência suficientes?"}
    VALID -->|não| FIX["Corrigir a fase responsável; registrar pendências restantes"]
    FIX --> DOC
    VALID -->|sim| OUT["Publicar documentos, evidências e handoff para sdd-spec"]
```

## Fases do processo

| Fase | Trabalho e decisão | Referência obrigatória ao entrar |
| --- | --- | --- |
| 1. Preflight | Ler PRD, inspecionar arquitetura existente e aprovar/reutilizar o plano de documentos. Não adivinhar lacunas de negócio. | `references/fase-1-preflight.md` |
| 2. Análise de decisões ADR | Levantar decisões, aplicar os 3 Es e critérios de impacto, separar recomendações de decisões aprovadas; registrar ADRs pertinentes e manter seu histórico. | `references/fase-2-analise-adr.md` |
| 3. Diagramas | Selecionar nível e público, produzir C1/C2 e modelo conceitual quando úteis; validar relações contra as fontes. | `references/fase-3-diagramas.md` |
| 4. Documento e validação | Preencher gabarito, vincular decisões e diagramas, revisar com o usuário e publicar o resultado com evidências. | `references/fase-4-documentacao.md` |

Um pedido restrito, como registrar uma decisão ou atualizar um C2, percorre as mesmas fases com escopo proporcional. Registre como não aplicáveis os artefatos sem relação com o pedido; não crie um HLD inteiro para uma decisão pontual. Sem candidato qualificado na fase 2, registre o motivo e continue o processo sem criar ADR vazio.

## Contrato de entrada e saída

- **Entrada:** PRD consolidado em `docs/prd/index.md`, objetivo técnico e documentos existentes. Specs, manifests e código acessível comprovam o legado; não substituem decisões de produto ausentes.
- **Saída:** `docs/design/architecture.md`; C1/C2 e modelo conceitual integrados ou em `docs/design/c4-context.md` e `docs/design/data-model.md` quando o plano justificar arquivos separados. ADRs ficam em `docs/adr/ADR-NNNN-<slug>.md`, com índice `docs/adr/README.md` e vínculos para sua origem.
- **Handoff:** `sdd-spec` usa estes documentos e suas decisões para detalhar cada feature, mantendo `spec.md` em sete seções. Detalhes de endpoints, payloads e respostas seguem `.harness/guidelines/api-design/GUIDELINE.md` quando aplicáveis.

## Regras operacionais

- Reutilize decisões e autorização já presentes na conversa. Confirmação adicional só resolve escolha em aberto, alteração de escopo ou decisão retroativa ainda não aprovada; não repita uma aprovação já concedida.
- Registre origem de cada decisão e diagrama. Hipótese e recomendação não se tornam fato nem ADR `accepted` sem confirmação da escolha.
- Segurança, disponibilidade, escala e observabilidade orientam decisões desde o preflight. Registre requisitos transversais com evidência e lacunas explícitas.
- Preserve numeração global, idempotência, estados e histórico dos ADRs. Alterar uma decisão aceita exige novo registro que a substitui, sem apagar a anterior.
- Produza diagramas com a guideline `.harness/guidelines/diagram-generation/GUIDELINE.md`; ela é uma referência de trabalho, não outra skill.
- Pare no nível do sistema, containers e modelo conceitual. Contrato detalhado e implementação de feature pertencem à `sdd-spec` e `sdd-implement`. Telas, temas e componentes pertencem ao Synapse.
- Escreva somente em `docs/**`. Não leia arquivos negados, segredos ou dados pessoais para preencher exemplos. Use rótulos neutros e links relativos nos documentos gerados.
- Não crie nem atualize tickets ou integrações de acompanhamento.

## Reference Index

Carregue referências sob demanda, segundo a fase e a pergunta atual.

- `references/fase-1-preflight.md` — fontes, entrevista técnica, plano e lacunas antes da construção.
- `references/fase-2-analise-adr.md` — análise de impacto, decisão e execução do processo ADR.
- `references/decisoes-adr.md` — roteiro da fase 2 e mapa das regras detalhadas preservadas em `references/adr/`.
- `references/fase-3-diagramas.md` — escolha dos diagramas e validação de fidelidade.
- `references/fase-4-documentacao.md` — construção pelo gabarito, revisão conjunta, publicação e evidências.
- `references/design-doc-template.md` — gabarito obrigatório do documento de arquitetura, com aplicação proporcional ao escopo.
- `references/architecture.md` — dez seções do HLD e limites entre arquitetura e contrato detalhado.
- `references/camadas-fronteiras.md` — responsabilidades, fronteiras e relações com verbo e protocolo.
- `references/arquitetura-piramide.md` — nível de abstração do HLD em relação ao PRD e à spec.
- `references/c4-context.md` — preparação dos níveis C1 e C2.
- `references/c4-context-container.md` — montagem de atores, fronteiras e relações C1/C2.
- `references/data-model.md` — modelo conceitual de domínio e seu gate de consistência.
- `references/data-model-entidades.md` — entidades, agregados, chaves e cardinalidades.
- `references/quando-gerar.md` — adequação dos documentos e limites de granularidade.
- `references/integracao-sdd.md` — relação entre PRD, design docs, guideline de API e spec.
