---
name: sdd-implement
description: "Executa uma FASE ja planejada SI a SI no fluxo canonico de engenharia: preflight obrigatorio (branch dedicada, deps, sanidade do plano, estado externo), loop por Step Implementation com trava de 3 tentativas + gate humano, e fechamento global (suite + typecheck + build + deliverables + relatorio). Use when: implementar uma fase planejada em sessao dedicada, a partir de spec.md + plan.md com contract.md (se full) ou secao 7 (se lean). NÃO use para: planejar features ou criar planos/specs (use sdd-spec), avaliar aceite em sessao independente zero conluio (use sdd-evaluate), ou definir arquitetura (use sdd-design-docs). Keywords: implement, implement-phase, implementar fase, fechamento de fase, execucao de plano, loop por SI, estado externo, codificacao, tdd."
domain: sdd
tags:
  [
    sdd,
    implement,
    implement-phase,
    preflight,
    si-loop,
    progress,
    git,
    verificacao,
    seguranca,
  ]
version: 2.0.0
risk_tier: high
based_on: Spec-Driven Development + harness engineering MiniBrain
permissions:
  files:
    read:
      [
        "src/**",
        "tests/**",
        "docs/**",
        "**/*.md",
        "package.json",
        "pyproject.toml",
        "Makefile",
        "Cargo.toml",
        "vitest.config.*",
        "jest.config.*",
        "tsconfig.json",
        "pytest.ini",
        "setup.cfg",
        "tox.ini",
        "playwright.config.*",
      ]
    deny_read: [".vault/**", "**/.vault/**", ".env*", "**/.env*", "**/*.pem", "**/*.key", "**/id_rsa", "**/id_ed25519", "**/.netrc"]
    write: ["docs/**", "src/**", "app/**", "apps/**", "packages/**", "services/**", "frontend/**", "backend/**", "web/**", "lib/**", "internal/**", "tests/**", "test/**", "scripts/**", "config/**", "migrations/**", "db/**", "package.json", "pyproject.toml", "Makefile", "tsconfig.json", "vitest.config.*", "jest.config.*", "pytest.ini", "playwright.config.*", "compose*.yaml", "docker-compose*.yml", "Dockerfile", "requirements*.txt", "uv.lock", "package-lock.json", "pnpm-lock.yaml", "yarn.lock", "Cargo.toml", "Cargo.lock", "go.mod", "go.sum"]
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
    allow:
      [
        "git status",
        "git log",
        "git diff",
        "git add",
        "git commit",
        "git rev-parse",
        "git branch",
        "npm",
        "pnpm",
        "yarn",
        "node",
        "python",
        "python3",
        "pytest",
        "make",
        "cargo",
        "ruff",
        "tsc",
        "vitest",
        "jest",
        "playwright",
      ]
    deny: "*"
references:
  - references/step-1-resolve-input.md
  - references/step-2-load-context.md
  - references/step-3-apply-overrides.md
  - references/preflight.md
  - references/step-4-preflight-dependency.md
  - references/progress-file.md
  - references/task-list.md
  - references/si-loop.md
  - references/janela-de-contexto.md
  - references/step-5-execute-phases.md
  - references/fechamento-fase.md
  - references/step-6-final-verification.md
  - references/step-7-final-report.md
  - references/overrides.md
  - references/edge-cases.md
  - references/seguranca-no-implement.md
---

# sdd-implement — Executor de Fase SI a SI (Harness Industrial)

Skill que **executa uma fase ja planejada** a partir de `spec.md` + `plan.md`, com a fonte de aceite da cerimônia como restrição ativa. Adota o **algoritmo canonico do MiniBrain**: um **preflight** obrigatorio prepara o ambiente numa branch dedicada, um **loop por Step Implementation (SI)** implementa e testa cada SI um por vez, uma **trava de 3 tentativas** escala para intervencao humana, o estado externo guarda a memoria operacional, e o **fechamento** valida a fase inteira (suite completa, typecheck, build, deliverables) antes do relatorio final.

**Camada MiniBrain:** preserva retry-loop com circuit breaker, budget/journaling, avaliacao sem conluio (evaluator em sessao limpa), politica de modelo, gate de execucao real e fail-fast de env tipado. A skill cria checkpoints por SI na branch dedicada quando autorizados e nunca abre PR sozinha. Saida: commits de checkpoint, registro externo da fase e chat report final.

## Persistência e checkpoints

Resultados, feedback, handoffs, roteiros, resumos e evidências de execução são comunicados no chat. Quando um arquivo operacional for indispensável, use somente o destino externo já disponibilizado e autorizado na sessão/cliente, com caminho real confirmado fora do checkout e dos demais repositórios envolvidos. Não crie esses artefatos no consumer, nem em `docs/` ou diretórios ignorados. Sem destino externo acessível, declare a persistência pendente no chat; não prometa retomada durável nem presuma acesso global ao filesystem.

O estado externo identifica checkout, branch/revisão e hashes de spec/plano/fonte de aceite, além da prova individual de cada SI (`references/progress-file.md`). Checkpoints Git contêm somente arquivos elegíveis da implementação; nunca incluem o estado, relatórios, provas ou roteiros internos. Confira procedência e necessidade de cada documento antes do staging. Documentação de produto segue os caminhos canônicos de `sdd-prd`, `sdd-spec` e `sdd-design-docs`.

> **ATENCAO — risco alto.** Esta skill escreve código e roda scripts do projeto. Commit e staging só ocorrem com autorização explícita já fornecida para esse recorte; sem ela, preserve o diff e continue as verificações autorizadas, sem bloquear a implementação por uma decisão de entrega. Soft-fail para servicos externos que precisam de rede em testes.

## Regra de token economy

- NAO leia todas as references de uma vez. Leia a reference da etapa **so ao entrar nela**.
- `references/overrides.md` so no Step 3. `references/edge-cases.md` so quando surgir ambiguidade. `references/seguranca-no-implement.md` so no fechamento e **so quando o spec tem bloco NFR** (gatilho abaixo).
- Ao terminar uma etapa com resultado persistido (SI commitado, estado externo atualizado, report enviado), o conteudo da reference pode sair do foco.
- NAO explore o codebase upfront com varredura ampla. Abra arquivos preguicosamente conforme os SIs requerem. Um SI por vez mantem a janela com sobra (limites observados do cliente — detalhe em `references/janela-de-contexto.md`).

## Contract-as-constraint (regra estrutural)

O `contract.md` da cerimônia full contém as provas exigidas e restringe a implementação. A seção 7 de `spec.md` cumpre esse papel em lean. Quando a spec e a fonte de aceite divergirem sobre comportamento ou interface, registre a divergência e encaminhe para `sdd-spec` antes de implementar. Detalhes internos observados no código seguem a adaptação do Step 5.2.

## Fluxo

```mermaid
flowchart TB
    START["Plano de implementacao da fase<br/>(spec.md + plan.md + fonte de aceite)"] --> S1["Step 1-3: Resolver input, carregar contexto, aplicar overrides"]

    subgraph PREP["Preflight — conferir ambiente e plano"]
        PG{"Spec publicada e lint estrito aprovado?"}
        PG -->|"não"| ABORTS["Reportar diagnóstico para sdd-spec"]
        PG -->|"sim"| PB{"Branch main/dev<br/>OU workspace sujo?"}
        PB -->|"sim"| ABORTB["Pausa: preservar mudanças locais<br/>resolver branch e recorte autorizado"]
        PB -->|"nao"| PDEP["Conferir dependências da stack confirmada"]
        PDEP --> PSAN{"Plano sao?<br/>(tem SIs? deliverables? mapa de deps?)"}
        PSAN -->|"nao (sem SIs)"| ABORTP["ABORTA: plano sem Implementation Steps"]
        PSAN -->|"sim"| PPROG["Resolver estado externo vinculado ao checkout/revisao<br/>(sem destino: persistencia pendente no chat)"]
    end

    S1 --> PG
    PPROG --> TL["Montar task list: 1 item por SI<br/>(SI + fase.indice + titulo), ordem = mapa de deps, status pending"]

    subgraph LOOPBOX["Loop por SI — um por vez, SEM paralelo"]
        LOOP{"Proximo SI<br/>(status pending)"}
        LOOP --> M1["Marcar in-progress + ler plano do SI<br/>(descricao, technical actions, testes, deps, criterios)"]
        M1 --> M2["Carregar boas praticas on-demand<br/>+ implementar technical actions (no escopo)"]
        M2 --> M3["Carregar guia de testes + rodar SO os testes deste SI"]
        M3 --> TCHECK{"Testes passam?"}
        TCHECK -->|"nao (< 3 tentativas):<br/>ler erro, causa-raiz, escopo, sem atalho"| M2
        TCHECK -->|"3 falhas: PARA e escala"| HELP{"Gate humano<br/>(intervencao; SI segue in-progress)"}
        HELP --> M2
        TCHECK -->|"verificação obrigatória sem prova"| PENDING["Manter SI in-progress; registrar bloqueio<br/>sem contar falha ambiental como retry"]
        PENDING --> REPORT
        TCHECK -->|"sim"| DONE["Marcar completed + atualizar estado externo<br/>+ checkpoint autorizado so da implementacao"]
        DONE --> MODE{"Modo?"}
        MODE -->|"padrao: perguntar se continua"| LOOP
        MODE -->|"continuo (explicito): seguir"| LOOP
    end

    TL --> LOOP
    MODE -->|"acabaram os SIs"| FINAL
    ABORTS --> REPORT
    ABORTB -->|"nao entra no loop nem no fechamento"| REPORT
    ABORTP -->|"nao entra no loop nem no fechamento"| REPORT

    subgraph FINAL["Fechamento da fase (apos ultimo SI)"]
        F1["Suite completa (full-suite re-run)"]
        F1 --> F2["Typecheck da stack, quando aplicável"]
        F2 --> F3["Build do projeto, quando aplicável"]
        F3 --> F4["Checar deliverables x checklist + contract re-check<br/>+ smoke contra o ARTEFATO BUILDADO (dist), nao TS<br/>+ assets nao-TS copiados ao dist (nest-cli assets/watch)"]
        F4 --> SEC{"spec tem bloco NFR de seguranca?"}
        SEC -->|"sim"| SECGATE["Gate seguranca-no-implement<br/>(NFR sem teste que passa = reprova)"]
        SEC -->|"nao"| STATUS
        SECGATE --> STATUS{"Status: success so com tudo verde"}
    end

    STATUS --> REPORT
    REPORT --> EVAL["sdd-evaluate em sessão independente<br/>automático clean antes do gate humano"]
    REPORT["Relatorio final consolidado (chat efemero)<br/>+ estado externo consolidado -> retroalimenta plano/rules/processo"]
```

| Etapa                    | Reference a ler ao entrar                                                                                                                   | O que produz                                                                                                           |
| ------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| 1. Resolve Input         | `references/step-1-resolve-input.md`                                                                                                        | feature/fase-alvo + PRD localizados; extra instructions                                                                |
| 2. Load Context          | `references/step-2-load-context.md`                                                                                                         | spec, plano, critérios do PRD e fonte de aceite da cerimônia                                                       |
| 3. Apply Overrides       | `references/step-3-apply-overrides.md` (+ `references/overrides.md`)                                                                        | defaults ajustados; before/after registrado                                                                            |
| 4. Preflight | `references/preflight.md` (+ `references/step-4-preflight-dependency.md` e `references/progress-file.md`)                                                                                 | branch dedicada + limpa, deps, plano sao, estado externo lido/criado (ABORTA)                                          |
| 5. Loop por SI           | `references/task-list.md` (contrato) + `references/si-loop.md` + `references/janela-de-contexto.md` + `references/step-5-execute-phases.md` | task list montada; cada SI implementado, testado, commitado, estado externo, com gestao de janela embutida             |
| 6. Fechamento da fase    | `references/fechamento-fase.md` (+ `references/step-6-final-verification.md`)                                                               | suite + typecheck + build + deliverables + smoke no **dist** (assets nao-TS) + prontidão para avaliação independente e roteiro humano (passo 8) |
| 7. Relatorio final       | `references/step-7-final-report.md`                                                                                                         | chat report consolidado com o status do fechamento                                                                     |

**Preflight (etapa 4):** aplique `references/preflight.md`: branch protegida ou árvore suja pausa; plano sem SIs, lint reprovado ou dependência ausente aborta antes de implementar. Uma retomada sem commits só aceita o diff da própria execução comprovado pelo registro externo, conforme o preflight. Resolva o registro externo e seu vínculo ao checkout/revisão; leia/crie somente no destino externo confirmado. Sem destino, informe a persistência pendente no chat e não prometa retomada durável. A conclusão dos SIs continua exigindo prova individual.

**Task list como contrato de execucao (etapa 5):** monte a **task list** — um item por SI do `plan.md`, na ordem do mapa de dependencias, cada um `pending`/`in-progress`/`completed` (no maximo UM `in-progress`). Ela define o que roda **ENTRE cada SI** (só os testes daquele SI + estado externo + checkpoint quando autorizado) vs. **NO FIM** (suite completa + typecheck/build + deliverables no fechamento). A ordem e o que roda em cada ponto NAO dependem da interpretacao do modelo. Corpo do loop em `references/si-loop.md`; formato e regra "um SI por vez" em `references/task-list.md`.

**Overrides** (ler no Step 3, ou quando o input trouxer instrucao em linguagem natural): `references/overrides.md` — tabela completa (retry limit, autonomy/pause, commit strategy, validation skips, phase selection, external services/stubs) + o **immutable core** (o checklist de AC, sua rastreabilidade ao PRD e a obediencia ao contrato de interface nao podem ser sobrescritos).

**Gestão da janela de contexto (etapa 5):** leia `references/janela-de-contexto.md`. Use os limites e a telemetria realmente oferecidos pelo cliente, mantendo o estado externo por SI antes de uma compactação ou retomada. Percentuais só orientam quando medidos e definidos para o perfil em uso; não presumir degradação de um modelo em uma faixa universal. A indisponibilidade de telemetria é uma limitação registrada, nunca falha de teste ou retry do SI.

**Edge cases** (ler ao encontrar ambiguidade em qualquer etapa): `references/edge-cases.md`.

## Gatilho de seguranca-no-implement (fechamento, ADITIVO)

No fechamento da fase (`references/fechamento-fase.md`, passo 6), LEIA e aplique `references/seguranca-no-implement.md` **somente quando o `spec.md` da feature tem o bloco NFR de seguranca** (`NFR-SEC-*` / `NFR-PRIV-*` / `NFR-OBS-*`). Se o spec nao tem esse bloco, pule (economia de tokens). Regra dura: **um NFR sem teste que passa reprova o fechamento**, mesmo que toda a verificacao funcional tenha passado — nao ha "success com ressalvas de seguranca".

## Guidelines consumidos (codigo de stack vive aqui)

Spec e contrato NUNCA carregam codigo real de aplicacao. Ao implementar cada SI (etapa 5), consulte **on-demand** so os trechos do guideline pertinente a stack do SI (nunca um guideline que o SI nao usa):

- `python`, `fastapi`, `pytest` — backend Python / API / testes.
- **react**, **typescript** — frontend.
- **node**, **typescript** — backend Node somente quando confirmado pela spec e pelos manifests; consulte `.harness/guidelines/node/GUIDELINE.md` sob demanda. Preserve o runtime compartilhado próprio do projeto e confira sua API instalada, sem inventar toolkit ou migrar camadas por detectar TypeScript.
- `clean-arch` — organizacao de camadas / dependencias.
- `playwright` — E2E de superficies de UI (usado tambem no smoke check do fechamento).

Em um SI FastAPI que cria ou altera a fundação de um serviço, leia também `.harness/guidelines/fastapi/references/toolkit-contract.md` e `references/service-templates.md` dessa guideline. Preencha os templates aprovados na spec, confirme a API e a origem do runtime instalado e preserve as customizações existentes. Não gere um substituto do toolkit nem migre camadas apenas por detectar a linguagem Python.

## Fechamento e avaliação independente

O fechamento confirma a prontidão da implementação com suíte, build, smoke e evidências produzidas por SI. Registre a revisão, os comandos executados e os critérios pendentes em estado externo. Entregue esse contexto e a fonte de aceite a uma sessão separada de `sdd-evaluate`.

**Smoke contra o build, nao contra o TS (fase do ciclo).** No fechamento (`references/fechamento-fase.md`, passo 5), o smoke check roda contra o **ARTEFATO BUILDADO** (`dist`), nao contra o dev-server em TS, quando a stack tem etapa de build — e verifica que os **assets nao-TS** que o runtime carrega (templates Handlebars, `.json`) foram copiados para o `dist` (em NestJS: `nest-cli.json` `compilerOptions.assets` + `watchAssets`). Regra citavel: **"teste verde em TS != produto no build"** — asset ausente do dist e bug SILENCIOSO que 100+ testes verdes nao pegam; e falha dura, nao soft-fail.

**Gate de teste HUMANO após avaliação independente (não automatizável).** O `success` do fechamento e status **automatico**, nao "fase concluida". Quando a fase tem superficie de runtime, um **gate de teste humano** e obrigatorio (`references/fechamento-fase.md`, passo 8): a skill **PREPARA** o roteiro no chat ou no destino externo confirmado quando um `api.http`/Postman for indispensável, e entrega as verificações pendentes à sessão independente. `sdd-evaluate` só abre o gate humano após automático clean e registra a decisão informada (`human-pass`/`human-fail`). Não passa o gate sozinha nem declara done por dedução. O formato do **teste-humano-gate de `sdd-evaluate`** não autoriza gravar roteiro ou evidência no repo. `human-fail` alimenta a triagem e o estado externo. Tanto em lean quanto em full, o fechamento não concede aceite nem substitui a avaliação independente; `sdd-delivery` confere revisão, integração e aceite antes de concluir a feature.

## Como invocar

1. Receba o input livre (ID `F09`, nome `Video Upload`, path da pasta/arquivo da fase, path do PRD, e/ou instrucoes extras). Invocacao **sempre manual** — a skill nao dispara a fase sozinha.
2. Steps 1-3: resolver input, carregar contexto (spec+plan+contract+AC, modo de cerimonia), aplicar overrides.
3. **Preflight (etapa 4):** aplique as travas de `references/preflight.md`. Se qualquer trava dura dispara, ABORTA/pausa antes de tocar o codebase.
4. **Loop por SI (etapa 5):** monte a task list e percorra um SI por vez (`references/si-loop.md`), com a trava de 3 tentativas e o estado externo.
5. **Fechamento (etapa 6):** suite + typecheck + build + deliverables + smoke contra o **build (dist)** com check de assets nao-TS + gatilho de seguranca; derive o status.
6. **Gate de teste humano (passo 8 do fechamento):** quando a fase tem superficie de runtime, prepare o roteiro (`api.http`/Postman) e registre `human-pending`, com a avaliação independente ainda pendente. A decisão humana ocorre após automático clean em `sdd-evaluate`; dispensa só cabe sem runtime e com justificativa. Cross-ref: teste-humano-gate do `sdd-evaluate`.
7. Envie o **relatorio final consolidado** (etapa 7). O commit/PR alem dos checkpoints e passo humano.

## Regras (Always / Never)

Este SKILL.md e o **ponto unico de verdade** das regras — as references de etapa nao as reduplicam.
**Always:**
- Exigir `spec.md` + `plan.md` na pasta-alvo; abortar sem eles.
- **Preflight antes de qualquer codigo:** exigir branch dedicada (nao `main`/`master`/`dev`) e workspace limpo (ABORTA/pausa se nao); instalar deps se faltarem; validar que o plano tem SIs (ABORTA se nao); ler/criar o estado externo. Contrato em `references/preflight.md`.
- Montar a **task list** (1 item por SI, ordem do mapa de dependencias, status `pending`/`in-progress`/`completed`) e percorrer **um SI por vez, sem paralelo** — no maximo UM `in-progress`. Entre cada SI: so os testes daquele SI + estado externo + commit de checkpoint; suite/typecheck/build ficam para o fechamento. Contrato em `references/task-list.md`; corpo do loop em `references/si-loop.md`.
- Aplicar a **trava de 3 tentativas** (default) nos testes de cada SI: ler erro -> causa-raiz -> escopo -> sem atalho; apos o limite, **PARAR e escalar para intervencao humana** (o SI segue `in-progress`, nunca `completed` com teste vermelho).
- Atualizar o **estado externo** disponível a cada SI que fecha (status, testes, resultados e observações), **antes** de avançar. Sem destino acessível, comunicar o estado e a persistência pendente no chat, sem criar fallback no repo. Formato em `references/progress-file.md`.
- Tratar a fonte de aceite como restrição ativa. Em caso de divergência de comportamento ou interface, encaminhar o caso à `sdd-spec` antes de implementar.
- Localizar AC e dependencia no PRD **semanticamente**, nunca por numero fixo de secao.
- Commitar 1 checkpoint por SI quando autorizado, staging **apenas** os arquivos elegíveis da implementação. Excluir estado, relatórios, provas e roteiros operacionais; conferir procedência dos documentos. Usar o estilo do projeto e identificar o SI exato, por exemplo `feat(F<ID>): <SI-id> <titulo>`.
- Consultar **on-demand** o guideline de stack pertinente ao SI; codigo de stack vem do guideline, nao do spec/contrato.
- Adaptar a divergencias menores spec/codigo (nome de coluna/arquivo/path, tipos compativeis); logar toda adaptacao sob `Deviations`.
- Rodar validacao por SI; diferenciar **hard-fail** (retry <= limite, default 3) de **soft-fail** (skip + log) de **pre-existing failure** (log, nao retry).
- Para SIs que produzem superficie de runtime (UI, rota HTTP, migration, CLI), exercita-las de verdade contra ambiente local (subir o app, conectar ao banco real) antes de declarar done, ou registrar a verificação obrigatória pendente, sem marcar o SI `completed`. Fail-fast de env tipado.
- Executar o **fechamento** por completo antes de reportar — suite completa, typecheck/TSC, build, deliverables x checklist, contract re-check, smoke check. Contrato em `references/fechamento-fase.md`.
- Rodar o **smoke check contra o ARTEFATO BUILDADO (`dist`)**, nao contra o dev-server em TS, quando a stack tem etapa de build; verificar que os **assets nao-TS** (templates/Handlebars/`.json`) foram copiados para o `dist` (em NestJS: `nest-cli.json` `compilerOptions.assets` + `watchAssets`). Asset ausente do dist = falha dura ("teste verde em TS != produto no build"), nao soft-fail.
- Quando a fase tem superficie de runtime, **PREPARAR o roteiro de teste humano** (`api.http`/Postman) e **marcar `human-pending`** no relatorio; entregar o roteiro a `sdd-evaluate`, que abre o gate somente após automático clean em sessão independente, tanto em lean quanto em full. A skill nao "passa" esse gate sozinha (cross-ref: teste-humano-gate do `sdd-evaluate`).
- Derivar o status final exclusivamente do fechamento. Reportar `success` so quando todo check esta verde. O `success` do fechamento e status **automatico**: não equivale a avaliação independente, aceite humano ou integração da entrega.
- Registrar no estado externo as **observacoes fora de escopo** (lacunas do plano) para retroalimentar decisoes/rules/plano da proxima fase.
**Never:**
- Criar ou versionar estado, relatórios, feedback, handoffs, roteiros, resumos ou evidências de execução no consumer, inclusive em caminhos ignorados. Não usar `docs/` como fallback operacional.
- Comecar a implementar em `main`/`master`/`dev` ou sobre working tree sujo (o preflight ABORTA/pausa).
- **Criar ou trocar branch** — a skill commita na branch dedicada que o humano ja preparou.
- **Commitar sem os checkpoints de SI, abrir PR, ou commitar em horario/estado nao autorizado** — o commit/PR alem dos checkpoints e passo humano/explicito.
- Declarar a run `success` quando o fechamento achou regressoes, missing-from-spec, contract violations, ou falhas nao-resolvidas — mesmo se cada SI commitou limpo.
- Declarar a fase ou feature concluída pelo fechamento próprio. A avaliação independente e o aceite humano aplicável permanecem pendentes; o fechamento da entrega exige também revisão e integração comprovadas. A skill nunca fabrica decisão humana.
- Rodar o smoke check so contra o dev-server em TS (ignorando o `dist`) ou ignorar assets nao-TS ausentes do build — e o bug silencioso da fase do ciclo.
- Pular o report de AC ou sua rastreabilidade ao PRD (immutable core).
- Reinterpretar ou "relaxar" o contrato de interface para fazer o codigo passar.
- Pular o fechamento (suite completa / typecheck / build / deliverables).
- Abortar em divergencias cosmeticas de nome/path/tipo.
- Abortar por dependencia externa faltando **para um teste** — registrar soft-fail no teste e a pendência do SI; o código que chama o serviço ainda pode ser escrito, sem declarar validação nem avançar sobre dependência não comprovada.
- Usar `git add -A` ou `git add .`. Pular git hooks (`--no-verify`).
- Contar pre-existing test failures contra o retry budget.
- Reprocessar SIs cuja conclusão individual já foi comprovada no Step 5.1 por progresso, evidência e arquivos/commit correspondentes. Uma mensagem de commit da fase nunca conclui seus demais SIs.
- Inserir stubs de servico em modulos de producao — stubs so em arquivos de teste.
- Explorar o codebase upfront com varredura ampla — ler arquivos preguicosamente conforme os SIs requerem.
- **Implementar todos os SIs e so testar no fim** (anti-padrao "rodar tudo no final") — acumula erro, difunde o diagnostico e estoura tokens. O contrato e um SI por vez.
- Rodar a suite completa / typecheck / build a cada SI — esse custo e do fechamento, NAO do loop.
- Marcar um SI `completed` com teste obrigatório vermelho, pulado ou sem prova, ou avançar sem registrar seu estado externamente ou comunicar no chat a persistência pendente.
- Usar o modo contínuo sem pedido explícito, ou avançar sem preservar o estado do SI pelo destino externo disponível ou pelo relato no chat.
## Overrides (resumo)
Instrucoes free-form sobrescrevem defaults (retry limit, autonomia, commit strategy, validation, phase selection, stubs em testes). Immutable core: checklist de AC, rastreabilidade ao PRD e obediencia ao contrato de interface nao podem ser sobrescritos. Tabela completa em `references/overrides.md`.
## Reference Index
Leia a reference da etapa **so ao entrar nela** (progressive disclosure / token economy).
| Arquivo                                     | Carregar QUANDO                                     | Por que                                                                                                                                                         |
| :------------------------------------------ | :-------------------------------------------------- | :-------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `references/step-1-resolve-input.md`        | Step 1                                              | Resolver feature/fase-alvo + PRD + instrucoes extras                                                                                                            |
| `references/step-2-load-context.md`         | Step 2                                              | Carregar spec, plano, critérios do PRD e fonte de aceite                                                                                                  |
| `references/step-3-apply-overrides.md`      | Step 3                                              | Aplicar overrides; registrar before/after                                                                                                                       |
| `references/preflight.md`                   | Etapa 4 (preflight, antes de qualquer codigo)       | Travas de branch/workspace/deps/sanidade do plano; cria/le estado externo (ABORTA)                                                                              |
| `references/step-4-preflight-dependency.md` | Etapa 4 (trava de dependencia entre features)       | Aborta se a feature-alvo depende de uma feature ainda nao implementada no codebase                                                                              |
| `references/progress-file.md`               | Etapa 4 (ao criar/ler) e etapa 5 (ao atualizar)     | Destino externo, vínculo ao checkout/revisão e prova por SI                                                                                         |
| `references/task-list.md`                   | Etapa 5 (ao entrar, antes de implementar)           | Contrato de execucao: formato da task list, "um SI por vez", ENTRE cada SI vs. NO FIM                                                                           |
| `references/si-loop.md`                     | Etapa 5 (durante o loop)                            | Corpo do loop por SI: passos, trava de 3 tentativas, gate humano, execucao real                                                                                 |
| `references/janela-de-contexto.md`          | Etapa 5 (durante o loop, ao gerir a janela)         | Gestao da janela: limites observados do cliente, registro externo antes da compactação, retomada e telemetria disponível |
| `references/step-5-execute-phases.md`       | Etapa 5 (detalhe de implementacao/validacao/commit) | Regras de git, done-check, hard/soft/pre-existing fail, adaptacao                                                                                               |
| `references/fechamento-fase.md`             | Etapa 6                                             | Suite + typecheck + build + deliverables + smoke no **dist** (assets nao-TS) + status + **preparação do roteiro humano** (passo 8) + passagem à avaliação independente |
| `references/step-6-final-verification.md`   | Etapa 6 (verificação da implementação)       | Sub-checks do fechamento e derivacao de status                                                                                                                  |
| `references/step-7-final-report.md`         | Etapa 7                                             | Montar o chat report final consolidado                                                                                                                          |
| `references/overrides.md`                   | Step 3 (ou quando o input traz instrucao livre)     | Tabela completa de overrides + immutable core                                                                                                                   |
| `references/edge-cases.md`                  | Qualquer etapa, ao surgir ambiguidade               | Catalogo de edge cases                                                                                                                                          |
| `references/seguranca-no-implement.md`      | Fechamento, so se o spec tem bloco NFR de seguranca | Gate de seguranca (NFR sem teste que passa = reprova)                                                                                                           |
