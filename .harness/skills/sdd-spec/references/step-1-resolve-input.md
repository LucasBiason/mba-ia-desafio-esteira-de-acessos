> Mini-skill (uma responsabilidade): localizar o PRD e a feature-alvo, checar prontidao de dependencias/Foundation, disparar a Codebase Pattern Discovery e apresentar o entendimento ao usuario. **Nao ha escrita de spec aqui** — e resolucao e exploracao.

# Step 1 — Resolve Input and Pre-Analysis

Subdividido em 1.1 a 1.6. A parte pesada de exploracao (1.3) tem reference propria: `codebase-pattern-discovery.md`.

## 1.1 — Identify the PRD and the target feature

- Aceita input livre: ID (`F03`), nome (`Video Upload`), path (`docs/prd/functional/F03-*.md` ou `docs/prd/index.md F03`) ou combinacao.
- Localiza o PRD: referencia do usuario ou `docs/prd/index.md` (layout v2 — usa `docs/prd/functional/*` como fonte das features). Para um PRD legado em arquivo único, confirme com o usuário a adaptação à estrutura atual antes de gerar novas specs. Se houver mais de uma fonte plausível, peça esclarecimento.
- Identifica a feature por ID/nome; se ambiguo, **confirma**; se inexistente, **lista** as features da secao de features do PRD e pede esclarecimento.
- **PRD e obrigatorio.** Sem PRD, PARE e mande usar a skill `sdd-prd`. Nao caia em entrevista nao estruturada.

## 1.2 — Check dependency readiness and Foundation features (greenfield)

- Le a secao de Dependency Graph do PRD. Para cada dependencia, checa se esta implementada (arquivos-fonte existem). Se nao: avisa `F<X> depends on F<Y> (not yet implemented). Continue anyway?` e so segue se confirmado.
- Se o PRD tem subseção **Fundação** (alias legado **Foundation Features**), aplica **deteccao de estado**: procura arquivos caracteristicos que a feature deveria criar (schema/migration ORM p/ DB Foundation; modulo de sessao/middleware p/ auth; layout/template raiz p/ layout; etc.). **Nao** confiar em marcadores genericos (pasta `src/`, `package.json`) — qualquer scaffolding (`create-next-app`, `rails new`, `django-admin startproject`) ja os cria. Detalhe completo desta deteccao em `codebase-pattern-discovery.md`.
- **Estados:** Greenfield = zero Foundation implementadas; Partial Foundation = algumas; Foundation complete = todas.
- **Cenarios:** (1) greenfield + target E Foundation -> segue sem aviso; (2) greenfield + target NAO e Foundation -> avisa e recomenda comecar pela primeira Foundation; (3) Partial Foundation + target nao e uma das Foundations restantes -> lista pendentes e avisa risco de conflito de arquivos; Foundation complete -> pula todos os checks de Foundation.
- _Nota Batch:_ o orquestrador faz esses checks 1x (B.2/B.3) e filtra antes do dispatch; sub-agents pulam todo prompt "warn/Continue anyway?".

## 1.3 — Codebase Pattern Discovery (delega)

Explorar o codebase antes de escrever a spec (antes da entrevista no single; antes de preparar os rascunhos no lote). **Obrigatorio sempre que o codebase for nao-vazio.** LEIA `codebase-pattern-discovery.md` e execute as 2 camadas (baseline + broad). Nao esperar o usuario fornecer paths.

## 1.4 — Empty codebase handling (delega)

Se o codebase for vazio ou so scaffolding, o tratamento (perguntas de stack no Step 2 e nota do lote) esta em `codebase-pattern-discovery.md`. Resumo: pula as 2 camadas e planeja perguntar as questoes transversais de stack so 1x (primeira feature).

## 1.5 — Read the PRD feature data

Extrai a definicao completa da feature: nome/ID; bloco **Consumes**; bloco **Provides**; **Core Scope**; **Full Scope additions**; **Capabilities**; **Experience**; **Error Handling**; criterios de aceite per-feature da secao de Acceptance Criteria; criterios de **Cross-Feature Integration** que referenciam a feature (como consumidor ou provider). A rota de cada bloco ate a spec esta em `mapeamento-prd-spec.md`.

## 1.6 — Present understanding to the user

Apresenta o bloco padrao:

- **Feature:** nome + ID.
- **Technical Summary:** 1-2 frases de Capabilities + Experience.
- **Observed codebase patterns:** Layer 1 + Layer 2 (ou "empty — stack e escopo a confirmar").
- **PRD context loaded:** confirma que leu a feature.

Diz que vai esclarecer decisoes tecnicas que PRD/codebase nao respondem. _Nota Batch:_ sub-agents pulam (nao ha usuario interativo); o plano consolidado do orquestrador (B.4) cobre.

## 1.6b — Carregar contexto do Bloco 1 (decisoes + guia de testes)

Alem do PRD, o Bloco 1 (Contexto) do plan-phase (ver `plan-phase-4-blocos.md`) carrega deliberadamente:

- **`docs/decisions/`** — decisoes tecnicas versionadas da research. ENTRADA quando a fase tem decisao arquitetural real: quando a feature exige decisão de arquitetura ainda sem evidência, investigue os padrões ou leve a questão para a entrevista. Em mudanças estruturais, sinalize a necessidade de validação em `sdd-design-docs`.
- **Guia de testes do projeto** — consulte a guideline `test-guide` instalada e o apoio em `../../sdd-evaluate/references/testes-e-navegacao.md` quando precisar decidir a camada de evidência de cada SI. As referências são carregadas conforme o caso.
- **Fases anteriores** — specs/plans ja gerados no projeto (padroes fixados) + estado das Foundation (Step 1.2).

## 1.7 — Preflight de Staleness (sources_mtime) e Protocolo Abort-with-Command

- **Detecao de Staleness:** Se a feature ja possuir `docs/specs/<id>-<slug>/spec.md` gerada anteriormente, compare o `mtime` da spec com o `mtime` dos arquivos de PRD (`docs/prd/index.md` e `docs/prd/functional/F##-*.md`). Se o PRD for mais recente, emita alerta de **STALENESS**: a especificacao upstream foi alterada e a spec precisa ser sincronizada.
- **Protocolo Abort-with-Command:** Se qualquer pre-requisito obrigatorio faltar (ex.: PRD ausente ou feature inexistente no indice), NUNCA tente inventar dados ou prosseguir. Aborte imediatamente no formato padrao:
  ```text
  [PORTAO FALHOU] sdd-spec: PRD ausente ou nao localizado.
  Comando de recuperacao:
    sdd-prd --greenfield
  ```

## Saida

PRD e feature localizados, staleness verificado, dependencias/Foundation classificadas, padroes do codebase mapeados (Layer 1+2), entendimento apresentado. Alimenta o Step 2.
