---
name: sdd-spec
description: "Transforma uma feature do PRD em especificação técnica de sete seções, plano de implementação com SIs e testes, e contrato de verificação em cerimônia full. Conduz entrevista, usa templates e publica após aprovação. Use when: detalhar tecnicamente uma feature do PRD, criar spec técnica de feature ou planejar passos de implementação. NÃO use para: definir requisitos de produto e escopo geral (use sdd-prd), desenhar arquitetura de alto nível C4/HLD (use sdd-design-docs) ou codificar a solução (use sdd-implement). Keywords: spec, sdd-spec, especificação técnica, plan.md, fdd, contrato, planejamento técnico, technical spec, feature design doc, implementation plan, batch mode."
domain: sdd
tags: [sdd, spec, plan, fdd, batch, seguranca, rastreabilidade]
version: 1.1.0
risk_tier: low
based_on: Spec-Driven Development + harness engineering (SDD)
permissions:
  files:
    read: ["docs/**", ".harness/**", "AGENTS.md", "README*", "src/**", "app/**", "apps/**", "packages/**", "services/**", "frontend/**", "backend/**", "web/**", "lib/**", "internal/**", "tests/**", "test/**", "scripts/**", "config/**", "migrations/**", "db/**", "**/package.json", "**/pyproject.toml", "**/go.mod", "**/Cargo.toml", "**/composer.json", "**/Gemfile", "**/pom.xml", "**/*.csproj", "**/Dockerfile", "**/docker-compose*.yml", "**/compose*.yaml", "prd_progress.json"]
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
    allow: ["mkdir", "ls", "find", "cat", "head", "grep", "git", "python3"]
    deny: "*"
references:
  - references/step-1-resolve-input.md
  - references/step-2-interview.md
  - references/step-3-summary-assumptions.md
  - references/step-4-generate-documents.md
  - references/step-5-validate-save.md
  - references/step-6-output.md
  - references/spec-md-7-secoes.md
  - references/plan-md.md
  - references/specs-transversais.md
  - references/consequencias-rf.md
  - references/batch-mode.md
  - references/seguranca-no-spec.md
  - references/codebase-pattern-discovery.md
  - references/mapeamento-prd-spec.md
  - references/edge-cases.md
  - references/contract-writer.md
  - references/cerimonia-lean-full.md
  - templates/spec.md
  - templates/plan.md
  - templates/contract.md
  - templates/library-refs.md
  - scripts/lint_spec.py
---

# sdd-spec — especificação técnica por feature

Transforme uma feature identificada no PRD em um contrato técnico que possa orientar a implementação e ser verificado. Aplique o processo abaixo e leia as referências de cada fase conforme a necessidade.

## Saída e entradas

- Entrada obrigatória: feature em `docs/prd/functional/`, localizada pelo identificador, nome ou caminho. Consulte `docs/prd/index.md` para dependências e cerimônia, e leia os NFRs associados.
- Use os templates versionados nesta skill para todos os documentos novos. Preencha `templates/spec.md` e `templates/plan.md`; em cerimônia `full`, preencha também `templates/contract.md`. Use `templates/library-refs.md` para dependências cuja versão ou contrato foi consultado durante o desenho.
- Destino: `docs/specs/<id>-<slug>/`. Preserve arquivos de specs existentes até acordar seu escopo de revisão. Para migrar uma spec antiga ao template atual, aplique a estrutura e os critérios completos, preservando decisões e evidências ainda válidas.

```mermaid
flowchart TD
    P[Preflight e descoberta] --> Q{PRD e dependências disponíveis?}
    Q -->|Faltam| X[Expor lacunas e aguardar]
    Q -->|Sim| E[Entrevista e resumo técnico]
    E --> R{Decisões de escopo resolvidas?}
    R -->|Faltam| E
    R -->|Sim| G[Preencher templates]
    G --> A[Auditar conteúdo e rodar lint]
    A -->|Falha| G
    A -->|Passou| H{Usuário confirma a especificação?}
    H -->|Pede mudanças| E
    H -->|Confirma| S[Salvar, reler e validar os arquivos]
    S --> O[Apresentar arquivos e evidência]
```

## Fase 1. Preflight

Leia `references/step-1-resolve-input.md` e `references/codebase-pattern-discovery.md`. Verifique a fonte do requisito, seus IDs de aceite, segurança e NFR, tecnologia e padrões já observáveis, dependências da feature, decisões de arquitetura e guias de teste locais. Registre se o projeto parte do zero. Se o PRD estiver ausente ou os critérios requeridos forem vagos ou inexistentes, relate a lacuna e retome pelo `sdd-prd`. Decida a cerimônia pelo índice do PRD ou confirme a calibração por risco usando `references/cerimonia-lean-full.md`.

## Fase 2. Entrevista

Leia `references/step-2-interview.md`, `references/step-3-summary-assumptions.md` e `references/consequencias-rf.md`. Pergunte apenas sobre decisões que afetam escopo técnico, dependências, contratos públicos, dados, impacto operacional ou segurança e ainda carecem de evidência. Formule uma questão por vez com recomendação e consequência, se houver. Trate concorrência, falhas e rollback quando a operação os introduzir. Confirme o resumo com fonte das decisões e separe fatos, hipóteses e escolhas acordadas. Se um esclarecimento alterar requisito de produto, retorne ao PRD para registrar e validar a alteração antes de trabalhar sobre ela.

Quando pedirem várias features ou uma onda, aplique `references/batch-mode.md`: valide a onda, as dependências e o escopo de trabalho antes de separar os rascunhos. Defaults técnicos de baixo risco podem ser registrados como decisões propostas. Lacunas de produto, segurança ou contrato exigem esclarecimento; confirmação da preparação de um lote não aprova automaticamente as specs geradas.

## Fase 3. Geração

Leia `references/step-4-generate-documents.md`, `references/spec-md-7-secoes.md`, `references/plan-md.md` e `references/mapeamento-prd-spec.md`. Abra os respectivos templates e preencha cada campo. Mantenha as sete seções mesmo quando determinada dimensão for inaplicável, explicando em termos do escopo ou do código por que ela não se aplica.

- Use os mesmos IDs do PRD na matriz de testes, no passo correspondente do plano e, para `full`, em pelo menos um item P0D executável. A evidência é o resultado observável esperado, e sua execução pertence à verificação.
- Use `references/specs-transversais.md` para autoria, erros ou eventos que cruzam componentes. Leia `references/seguranca-no-spec.md` quando houver entradas, fronteiras de confiança, dados pessoais, ações privilegiadas ou serviços remotos. Modele o fluxo e as ameaças relevantes, vincule defesa e teste a cada critério, e trate risco residual com o usuário. Uma lacuna de segurança do PRD precisa ser resolvida na origem.
- Descreva as responsabilidades, contratos, restrições e efeitos. Localize padrões de implementação nas guidelines já instaladas. Para decisão estrutural relevante, sinalize `candidata a ADR` para análise em `sdd-design-docs`.
- Quando houver API, leia `.harness/guidelines/api-design/GUIDELINE.md` e apenas as referências pertinentes. Preencha a seção 5 com operações, schemas, validações, autorização, respostas e erros ligados aos critérios do PRD. Em frontend sem API própria, aplique somente aos contratos consumidos. Se a guideline necessária não estiver instalada, informe `minibrain guidelines add api-design` e registre a dependência; não invente sua execução.
- Dê a cada SI ações, dependências, testes e critérios de aceite da etapa. Quando um SI preparar infraestrutura, explique seu gate e qual etapa recebe a capacidade criada.

## Fase 4. Auditoria e aprovação

Leia `references/step-5-validate-save.md`. Revise escopo, implicações de falha, dependências, decisões, contratos, segurança e rastreabilidade. Valide o conjunto preenchido numa pasta temporária de rascunho com o mesmo nome de arquivos:

```bash
python3 .harness/skills/sdd-spec/scripts/lint_spec.py "<pasta-do-rascunho>" --project-root . --strict --require-template
```

Se falhar, corrija a causa, execute novamente e mostre somente resultados reais. A aprovação exige revisão semântica além do lint. Apresente o resumo verificável, artefatos, decisões, lacunas e evidência prevista. Aguarde confirmação explícita do conteúdo antes de publicar em `docs/specs/`. A validação não marca testes de runtime como executados.

## Fase 5. Publicação

Grave os arquivos aprovados na pasta da feature, releia o conteúdo e valide novamente com o mesmo comando apontando para o destino. Se a gravação ou a validação falhar, corrija o problema ou exponha a pendência. Apresente caminhos, cobertura dos critérios, a saída verificada do lint e limitações restantes. O próximo passo é `sdd-implement`. A verificação de aceite é uma etapa posterior, executada com `sdd-evaluate`.

## Reference Index

| Recurso | Quando consultar |
| --- | --- |
| `references/step-1-resolve-input.md` | Resolver a feature e suas fontes antes da entrevista |
| `references/codebase-pattern-discovery.md` | Descobrir os padrões do código existente |
| `references/cerimonia-lean-full.md` | Definir a profundidade do contrato por risco |
| `references/step-2-interview.md` | Esclarecer decisões técnicas sem evidência |
| `references/step-3-summary-assumptions.md` | Apresentar resumo, decisões e hipóteses |
| `references/consequencias-rf.md` | Projetar consequências de restrições e falhas |
| `references/batch-mode.md` | Preparar uma onda sem presumir aprovação de conteúdo |
| `references/step-4-generate-documents.md` | Preencher os arquivos da feature |
| `references/spec-md-7-secoes.md` | Conferir conteúdo das sete seções técnicas |
| `references/plan-md.md` | Decompor os passos de implementação |
| `references/mapeamento-prd-spec.md` | Rastrear cada critério até o plano e os testes |
| `references/specs-transversais.md` | Registrar comportamentos que cruzam módulos |
| `references/seguranca-no-spec.md` | Modelar riscos, controles e evidências |
| `references/contract-writer.md` | Preparar o contrato de verificação full |
| `references/step-5-validate-save.md` | Auditar o rascunho e confirmar a publicação |
| `references/step-6-output.md` | Relatar arquivos e o resultado observado |
| `references/edge-cases.md` | Resolver os limites e as falhas catalogados |
| `scripts/lint_spec.py` | Validar a estrutura e a rastreabilidade do pacote |
