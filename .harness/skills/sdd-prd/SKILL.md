---
name: sdd-prd
description: "Conduz a criacao e evolucao do PRD estruturado em arvore docs/prd/ com Feature IDs F01..F99, grafos de dependencia mecanicos e ondas de execucao. Use when: iniciar um projeto novo (greenfield), mapear um sistema existente (brownfield) ou adicionar requisitos de produto e features. NÃO use para: especificacao tecnica detalhada de implementacao, especificacao tecnica de feature (use sdd-spec), design docs arquiteturais C4/HLD (use sdd-design-docs), ou desenho técnico de arquitetura já decidido (use sdd-design-docs). Gera documentacao formal com criterios de aceite verificaveis, consome docs/decisions/ e aplica curadoria de escopo. Keywords: prd, product requirements, greenfield, brownfield, requisitos, ondas, decisions, curadoria."
domain: sdd
tags: [sdd, prd, harness, greenfield, brownfield, seguranca, planejamento]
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
  - references/modo-greenfield.md
  - references/modo-brownfield-instalando.md
  - references/modo-brownfield-ja-sdd.md
  - references/fase-1-entendimento.md
  - references/fase-2-entrevista.md
  - references/fase-3-construcao-prd.md
  - references/fase-4-validacao.md
  - references/fase-5-salvar.md
  - references/seguranca-owasp.md
  - references/privacidade-lgpd.md
  - references/observabilidade-otel.md
  - references/api-design-prd.md
  - references/piramide-arquitetura.md
  - references/dependency-graph-waves.md
  - references/adr-candidatos-regras.md
  - references/decisions-gate-curadoria.md
  - templates/index.md
  - templates/feature.md
  - templates/nfr.md
  - scripts/validate_prd.py
  - references/pesquisa-fundamentada.md
---

# sdd-prd — PRD Writer

Create or update a product requirements document in Brazilian Portuguese. The
approved product brief is the source of scope. Existing code, requirements and
decisions supply evidence. Keep the nine sections in `docs/prd/index.md`.
Link the summaries in sections 5, 6 and 9 to the detailed functional files.
Use separate NFR files for shared qualities and measurement. Keep existing
`F##` and `NFR##` identifiers stable when capabilities evolve.

## Execution

Read each reference at the start of its phase. Confirm the applicable mode at
preflight. Stop at either approval checkpoint whenever the user has yet to
give an explicit decision. An authorized playground or staging copy can contain
a candidate with its draft status visible. A structural pass does not approve
scope or authorize replacing the canonical tree.

```mermaid
flowchart TB
    IN["Product goal, scope, and evidence"] --> P1["1. Preflight and confirm mode"]
    P1 --> P2["2. Interview and collect evidence"]
    P2 --> C{"Scope confirmed?"}
    C -->|No| P2
    C -->|Yes| P3["3. Fill mandatory templates and compute waves"]
    P3 --> P4{"4. Structural and semantic review"}
    P4 -->|Revise| P3
    P4 -->|Pass| G{"5. Explicit approval to publish?"}
    G -->|Pending| D["Keep candidate only"]
    G -->|Yes| W["Write approved changes and validate again"]
```

## Five phases

1. **Preflight.** Use `references/fase-1-entendimento.md`. Confirm the target
   root, human-facing format, presence of mandatory templates and applicable
   mode. Separate agreed requirements, existing implementation and proposed
   expansion. For the assessed version of a training project, record the
   assignment as a primary source and keep additions outside that scope.
2. **Interview.** Use `references/fase-2-entrevista.md`. Ask a focused question
   per turn, reuse evidenced answers and resolve ambiguity before writing.
   Determine applicability of authentication, authorization, data protection,
   input validation, credentials, rate limits, observability and API surface.
   Confirm the scope summary and document unresolved decisions.
3. **Construct.** Use `references/fase-3-construcao-prd.md` and the mandatory
   templates. Add links in all index sections that summarize requirements.
   Give every active feature observable behaviour, acceptance criteria,
   failure handling and security criteria or a reason for inapplicability.
   Keep metrics tied to their evidence. Calculate waves from the DAG and
   classify each functional requirement as `lean` or `full`.
4. **Validate.** Use `references/fase-4-validacao.md`. Run the structural gate
   against the staged candidate. Review the meaning of stories, scenarios,
   acceptance criteria, security and measurement. Present the proposed
   scope and any additions/removals. A changed scope returns to construction.
5. **Approve and save.** Use `references/fase-5-salvar.md`. Present the
   candidate or a reviewable delta and ask for approval before writing the
   canonical PRD. Reread what was written and run the gate again. Report the
   resulting files, structural result and approval status separately.

## Format and safety rules

- Use `templates/index.md`, `templates/feature.md` and `templates/nfr.md` as
  source of truth. Copy their structure, replace each marked placeholder and
  add repeatable rows as needed. Keep paths `docs/prd/functional/F##-<slug>.md`
  and `docs/prd/non-functional/NFR##-<slug>.md`. Readers of earlier PRDs can
  still use their original paths, identifiers and compatibility fields.
- Use approval and provenance for decisions. Distinguish documented facts,
  observed code, user decisions, hypotheses and open questions. Treat
  `docs/decisions/` as input and keep a link to each decision used. An
  unevidenced amount, deployment goal or time is a question or stated
  proposal. A conflict blocks publication until resolved.
- For brownfield, distinguish verified existing behavior from planned work.
  A Wave 0 entry names its evidence and existing capabilities, with no
  implementation commitment. In Append, preserve unrelated requirements,
  accepted criteria and IDs. Update index summaries and dependency graph only as needed.
- Use evidence-based priority and ceremony. A critical boundary, foundation,
  cross-system integration or high-risk operation calls for `full`.
  A small change with bounded risk can be `lean`. Resolve uncertainty before
  recording the approved ceremony.
- Keep feature-local security criteria under Segurança and NFRs for controls
  shared by features. Collect testable requirements relevant to the surface.
  For authentication outside the scope, state the premise and test actual
  ownership or isolation constraints.
- Record confirmed scope, dispositions and decision links in the canonical
  PRD sections and requirement files. Do not create or update
  `prd_progress.json`. Reading an existing legacy file is compatibility
  work only; it does not authorize a new progress file or infer execution.
  Operational state belongs outside repositories. The PRD proceeds to
  `sdd-spec` for technical choices and contract details.

## Reference Index

| File | When to read |
| --- | --- |
| `references/fase-1-entendimento.md` | Phase 1 |
| `references/modo-greenfield.md` | Greenfield preflight |
| `references/modo-brownfield-instalando.md` | Brownfield preflight |
| `references/modo-brownfield-ja-sdd.md` | Append preflight |
| `references/fase-2-entrevista.md` | Phase 2 |
| `references/seguranca-owasp.md` | Security applicability |
| `references/privacidade-lgpd.md` | Personal data |
| `references/observabilidade-otel.md` | Service operation |
| `references/api-design-prd.md` | API product requirements |
| `references/fase-3-construcao-prd.md` | Phase 3 |
| `templates/index.md` | Before producing any index |
| `templates/feature.md` | Before producing a functional requirement |
| `templates/nfr.md` | Before producing an applicable NFR |
| `references/dependency-graph-waves.md` | Building the dependency graph |
| `references/piramide-arquitetura.md` | Considering platform foundations |
| `references/adr-candidatos-regras.md` | Collecting candidate decisions |
| `references/decisions-gate-curadoria.md` | Loading decisions and reviewing scope |
| `references/fase-4-validacao.md` | Phase 4 |
| `scripts/validate_prd.py` | Validating the tree |
| `references/fase-5-salvar.md` | Phase 5 |

- `references/pesquisa-fundamentada.md` — apoio interno carregado quando esta capacidade for necessária.
