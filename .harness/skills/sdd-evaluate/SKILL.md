---
name: sdd-evaluate
description: "Avalia criterios de aceite em sessao limpa e independente (zero conluio), consumindo o contrato full ou a matriz lean item a item e transformando cada AC na cadeia caso de uso, cenario BDD e teste E2E com provas reais. Use when: verificar formalmente a entrega de funcionalidade recem-implementada antes de merge/PR, com gate de execucao real (app de pe, banco de verdade) e preparacao de gate humano. NÃO use para: gerar codigo ou implementar correcoes (use sdd-implement ou sdd-fix-runner), testes unitários durante TDD da implementação, ou analise de requisitos (use sdd-prd). Keywords: evaluator, avaliacao, aceite, BDD, given-when-then, contract, e2e, playwright, prova visual, verificacao, catalogo de erros."
domain: sdd
tags:
  - evaluation
  - verificacao-funcional
  - agente-revisor
  - state-machine
  - playwright
  - screenshots-prova
  - contract
version: 1.0.0
risk_tier: medium
based_on: "Spec-Driven Development + harness engineering"
permissions:
  files:
    read: ["docs/**", ".harness/**", "AGENTS.md", "README*", "**/.progress.md", "prd_progress.json", "tests/**", "test/**", "e2e/**", "scripts/**", "migrations/**", "fixtures/**", "db/**", "reports/**", "artifacts/**", "**/playwright.config.*", "**/pytest.ini", "**/pyproject.toml", "**/package.json", "**/compose*.yaml", "**/docker-compose*.yml"]
    deny_read: [".vault/**", "**/.vault/**", ".env*", "**/.env*", "**/*.pem", "**/*.key", "**/id_rsa", "**/id_ed25519", "**/.netrc"]
    write: []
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
    allow:
      - "docker compose up*"
      - "docker compose down*"
      - "docker compose ps*"
      - "docker compose logs*"
      - "curl*"
      - "npx playwright*"
      - "pytest*"
      - "python3"
    deny: "*"
references:
  - references/contract-verification.md
  - references/bdd-acceptance.md
  - references/catalogo-erros-dominio.md
  - references/state-machine-status.md
  - references/report-format.md
  - references/playwright-prova.md
  - references/soft-fail-ambiente.md
  - references/grader-autocritica.md
  - references/teste-humano-gate.md
  - references/testes-e-navegacao.md
  - scripts/evaluation_manifest.py
---

# sdd-evaluate

Verifica o aceite em sessão limpa e independente da implementação. A fonte é a matriz da seção 7 da spec lean ou cada item P0D do contrato full, com os IDs publicados no PRD.

## Fluxo

```mermaid
flowchart TB
    A["Revisão, fonte de aceite e diretório externo do run"] --> B["Conferir critérios, build e isolamento"]
    B --> C{"Ambiente pronto?"}
    C -->|"Não"| D["Registrar não executado/bloqueado; pending ou aborted"]
    C -->|"Sim"| E["Critério → caso de uso → BDD → teste real → prova"]
    E --> F["Classificar cada resultado e consolidar clean/fail/pending/aborted"]
    F --> G{"Automático clean e runtime aplicável?"}
    G -->|"Sim"| H["Preparar roteiro externo; human-pending"]
    H --> I["Registrar apenas a decisão informada pelo humano"]
    G -->|"Não"| J["Registrar motivo e limitações"]
    D --> K["Emitir manifesto externo por feature e parecer externo"]
    I --> K
    J --> K
    K --> L["Validar manifesto; encerrar recursos e liberar lock do run"]
```

## 1. Preparar o run

Leia `references/contract-verification.md` e `references/testes-e-navegacao.md`. Confirme revisão, arquivos avaliados, cerimônia, critérios e build executável. Se faltar uma pré-condição, mantenha cada item afetado visível, com motivo e condição de retomada.

Resolva o diretório de evidências **fora do repositório consumidor** no contexto autorizado da sessão. Vincule somente esse destino à execução; o YAML não concede acesso global nem configura o cliente. `files.write: []` impede escrita documental no consumidor. Use o destino externo autorizado pelo usuário e disponível no cliente, sem ampliar globs, ACL ou rede. Se o cliente não permitir o destino, mantenha a saída no chat/stdout e registre o bloqueio.

Relatórios, roteiros humanos, capturas, transcrições e manifesto ficam nesse diretório, inclusive quando seriam ignorados pelo Git. `docs/` do consumidor admite apenas PRD, spec, design e enunciado original. Preserve README e changelog de distribuição. Nunca abrir/copiar Vault, segredos, cookies ou dados pessoais para provas.

## 2. Executar cada critério

Suba ambiente efêmero isolado com migrations e seed sintético. Espere readiness real, sem usar desenvolvimento ou produção do usuário. Leia `references/soft-fail-ambiente.md` antes de classificar falha de infraestrutura. A rede externa continua negada; use somente o runtime local autorizado pelo cliente.

Relacione feature → critério → teste da fonte de aceite → observação → prova. Execute a asserção de negócio contra a superfície real aplicável (HTTP, UI, banco ou CLI). Em UI/E2E, capture um screenshot por critério no ponto da asserção; em sad paths, confira a mensagem de domínio exata. Inspeção de código e teste planejado não provam execução.

Classifique cada caso como `passed`, `failed`, `not-run` ou `blocked`. A cadeia bloqueada pela mesma causa não vira uma coleção de bugs. Use `references/state-machine-status.md` para a agregação, sem confundir `pending`/`aborted` com defeito de produto. O limite S2 é duas reexecuções por critério além da inicial; budget menor encerra antes.

## 3. Separar aceite automático e humano

Após automático `clean`, prepare **externamente** o roteiro `.http`/Postman ou equivalente de runtime, conforme `references/teste-humano-gate.md`. Mantenha `human-pending` até receber a decisão explícita do humano; nunca executar o roteiro em seu lugar para fabricar aceite. `skip human test` só se não há superfície de runtime e há justificativa.

Defeito comprovado segue para `sdd-fix-runner`; mudança de contrato retorna à spec. MANUAL, segurança, autenticação, autorização, arquitetura ou dependência nova exigem decisão humana; não aplicar correção nesta skill. Circuit breaker, budget e PR bloqueado encerram o run sem auto-fix.

## 4. Emitir e conferir

Leia `references/report-format.md`. O manifesto JSON v1 externo inclui a matriz e `supplemental_results` por risco, vinculados a cada feature e agregados ao mesmo estado automático. Todos os cenários executados permanecem visíveis, inclusive achado suplementar que reprova com a matriz verde. A fonte e os arquivos avaliados devem coincidir, em bytes brutos, com os blobs da revisão Git declarada. O manifesto é consumido por `sdd-delivery`; o parecer `eval-report-<ts>.md` externo acrescenta contexto sem manter outra matriz divergente. Preserve a evidência original e use referências relativas ao diretório do manifesto.

Execute `python3 .harness/skills/sdd-evaluate/scripts/evaluation_manifest.py --help` e valide o manifesto com `--root`, `--manifest` externo e um `--feature` por feature incluída. `--ready` exige automático e aceite humano aprovados; validação estrutural não atesta verdade de runtime ou decisão humana.

Informe no chat o resultado por feature, pendências reais e caminhos externos para consumo pela entrega. Encerre somente os recursos e locks adquiridos pelo run, inclusive em erro. Não criar relatórios, evidências, QA ou documentação de entrega no repositório consumidor, mesmo ignorados.

## Reference Index

| Recurso | Quando consultar |
| --- | --- |
| `references/contract-verification.md` | Extrair cada critério e teste lean/full |
| `references/testes-e-navegacao.md` | Selecionar camadas, jornadas, papéis e riscos |
| `references/soft-fail-ambiente.md` | Readiness, retry S2, budget e teardown |
| `references/bdd-acceptance.md` | Derivar caso de uso, cenário e ação de teste |
| `references/catalogo-erros-dominio.md` | Verificar sad path e mensagem exata |
| `references/playwright-prova.md` | Capturar prova UI/E2E externa |
| `references/grader-autocritica.md` | Conferir asserção discriminante e side effect |
| `references/state-machine-status.md` | Agregar estados e decidir encaminhamento |
| `references/teste-humano-gate.md` | Preparar roteiro externo e registrar veredito humano |
| `references/report-format.md` | Produzir o manifesto v1 externo e o parecer |
| `scripts/evaluation_manifest.py` | Validar cobertura, hashes, estados e fontes |
