> Mini-skill (uma responsabilidade): consolidar as decisoes tecnicas E rodar o GATE DE VALIDACAO (Bloco 2 do plan-phase) que PARA em gap antes de gerar. Rastreabilidade explicita ao PRD.

# Step 3 — Summary, Assumptions e Gate de Validacao

Este step materializa o **Bloco 2 (Validacao)** do plan-phase (ver `plan-phase-4-blocos.md`). Nao e so um sumario: e o gate que confronta as fontes do Contexto e **PARA quando ha gap**, antes de deixar a Geracao (Step 4) comecar.

## Passos (apos as respostas do Step 2)

1. **Sumariza** as decisoes tecnicas tomadas.
2. **Lista assumptions** derivadas de: PRD, padroes do codebase (Step 1.3) e respostas da entrevista (Step 2).
3. **Nota explicitamente** quais blocos do PRD informaram quais partes da spec (traceability — a rota canonica esta em `mapeamento-prd-spec.md`).

## Gate de validacao (5 categorias — PARA em gap)

Confrontar as fontes do Contexto (PRD + `docs/decisions/` + fases anteriores + guia de testes) e procurar gap por 5 categorias:

1. **Inconsistencia** — duas fontes se contradizem.
2. **Ambiguidade** — requisito aberto a mais de uma leitura.
3. **Decisao faltante** — caminho tecnico nao escolhido.
4. **Dependencia/gap** — a fase depende de algo nao especificado/implementado.
5. **Consequencias nao mapeadas dos requisitos funcionais** — projetar o comportamento derivado (colisao/UNIQUE/overflow, entidades relacionadas + side effects, concorrencia/race, casos de falha + rollback). LEIA `consequencias-rf.md`. Regra-mae: abstrair o PADRAO, nao corrigir so o exemplo.

**Comportamento do gate:**

- Se ha gap, **PARE antes de gerar**. Liste as ambiguidades/decisoes faltantes como **perguntas numeradas** e apresente as opcoes lado a lado para conferencia.
- **Single-feature:** devolve as perguntas ao usuario; so avanca para o Step 4 apos respondidas. Nao normaliza lacuna como definicao.
- **Batch Mode:** o subagente registra default apenas para decisão técnica de baixo risco, como proposta rastreável. Lacuna de produto, segurança, contrato ou escolha de alto impacto volta ao orquestrador; o rascunho afetado permanece bloqueado até esclarecimento. Ver `edge-cases.md` e `batch-mode.md`.
- Auditoria de plano: cruzar deliverables x decisões x sumário. Alternativas rejeitadas podem permanecer documentadas; duas escolhas vigentes incompatíveis exigem resolver a divergência antes da geração/publicação. O lint sinaliza coocorrências lexicais para revisão semântica, sem decidir se uma escolha foi rejeitada ou se há conflito real.

## Nota Batch (sem respostas de entrevista)

Sem resposta humana, um default técnico de baixo risco é uma **proposta**, nunca resposta de entrevista ou decisão aprovada:

- Lista o default em assumptions;
- Nomeia a **linha da policy** que o produziu;
- Sinaliza (flag) para revisao/override.

## Saida

Decisoes sumarizadas + lista de assumptions rastreaveis (origem no PRD/codebase/entrevista ou linha da Auto-Accept Policy) + **gate de validação resolvido** (sem lacuna obrigatória de produto, segurança ou contrato em nenhum modo; propostas técnicas de baixo risco ficam identificadas para revisão). So com o gate fechado o Step 4 (Geracao) pode comecar.
