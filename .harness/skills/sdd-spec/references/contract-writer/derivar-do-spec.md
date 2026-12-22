# Derivar itens do spec + PRD — copia e expande, nunca inventa

> Mini-skill (uma responsabilidade): mapear o que o `spec.md` e o PRD Secao 9 ja definiram para
> itens do contrato, por superficie. Leia isto nas etapas 1 e 3 (resolver input / derivar itens). O
> principio inegociavel: **todo item aponta de volta para uma fonte no spec ou no PRD** — sem fonte,
> nao ha item.

## Etapa 1 — Resolver input e carregar fonte

1. Trabalhe sobre a feature e o rascunho já resolvidos pela `sdd-spec`. Resolva a feature: por ID (`F02`), nome (`Authentication System`) ou path
   (`docs/specs/F02-authentication-system/`). O contrato mora ao lado do spec: `docs/specs/<feature>/contract.md`.
2. Carregue como fonte:
   - **Rascunho de `spec.md`** da feature — obrigatório, sem exigir publicação prévia (Secao 5 API Contracts, Secao 6 Data Model, Secao 7
     Testing Strategy, e Secoes 2/4 para os Prerequisites).
   - **Critérios da feature em `docs/prd/functional/`**, incluindo Segurança e os NFRs em `Conforms to:`, são obrigatórios. A seção 9 do índice fornece o contexto e os critérios de integração entre features.
3. Se faltar spec ou ACs, PARE (gate no orquestrador) e devolva ao `sdd-spec`/`sdd-prd`.

## Etapa 3 — Mapa fonte -> item por superficie

| Superficie   | Fonte no spec/PRD                                                                                           | Vira item...                                                                                   |
| ------------ | ----------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| **HTTP API** | Secao 5 (API Contracts) do spec: cada endpoint com request/response/error codes                             | `API-<CAP>-NN` por comportamento verificavel do endpoint (sucesso, cada error code, validacao) |
| **UI**       | Secao 7 (Testing Strategy) do spec + Experience/UX flows do PRD (Capabilities/Experience -> Secao 6 do PRD) | `UI-<CAP>-NN` por tela/estado observavel (render, estado vazio, progresso, erro, fallback)     |
| **E2E**      | Bloco Cross-Feature Integration da Secao 9 do PRD + fluxos multi-passo                                      | `E2E-<CAP>-NN` por fluxo ponta a ponta (ex.: entrar -> inscrever -> login -> logout)           |

Alem dos itens:

- **Prerequisites (Runtime services):** Secao 2 (Architecture Impact) do spec + Secao 4 (Component
  Overview) do spec — os servicos, rotas e tabelas ja listados.
- **Persistent state (seed):** Secao 6 (Data Model) do spec + o que as ACs pressupoem ("usuario
  logado" -> handle `alice` com sessao).
- **Static inputs (fixtures):** Testing Strategy (Secao 7 do spec) e Error Handling do PRD — os
  inputs de borda que os itens exercitam (arquivo invalido, oversize, codec ruim).

## Regra de derivacao (copia e expande, nunca inventa)

Para cada item candidato, responda: **"que linha do spec ou que AC do PRD justifica este item?"**

- Tem fonte (endpoint da Secao 5 / tela da Secao 7 / AC da Secao 9) -> vira item, marcando `cobre
F01-AC01 (use o ID completo real da origem)`.
- Nao tem fonte -> **NAO** e item. Ou a feature precisa desse comportamento e entao o spec/PRD esta
  incompleto (devolve ao `sdd-spec`), ou o comportamento nao existe (nao inventa).

Expandir e permitido e esperado: um endpoint da Secao 5 com 2 error codes vira 1 item de sucesso + 2
de falha + os de validacao. O que nao se pode e **criar comportamento novo** — so operacionalizar o
que ja esta especificado.

## Cobertura das ACs (o proposito do contrato)

- Todo critério funcional, de segurança e de NFR associado à feature precisa de **>=1 item P0D** que o cobre. Sem
  isso, a cobertura nao fecha e o contrato nao esta pronto.
- Uma AC pode ser coberta por varios itens (ex.: "login funciona" -> API-LOGIN-01 sucesso +
  API-LOGIN-02 credencial invalida + UI-LOGIN-01 + E2E-LOGIN-01).
- Um item cobre pelo menos uma AC; item que nao cobre nenhuma AC e suspeito — provavelmente e
  detalhe de implementacao, nao criterio de aceite (reavalie ou remova). Ver `item-ids-cobertura.md`.

## Superficies que a feature pode nao ter

- **Feature backend-only** (sem front): so `HTTP API`; omitir sub-headers UI e E2E. Ver
  `edge-cases.md`.
- **Feature so de UI/estatica** (landing sem API propria): so `UI` (+ E2E se houver fluxo); sem
  `HTTP API`.
- Nunca criar um sub-header vazio "para completar" — omitir a superficie ausente.

## Modo batch (varias features de uma wave)

Gatilho: input referencia uma wave inteira ou multiplas features (`todas as features da wave 1`,
lista de IDs).

1. Resolva a lista de features alvo (da Secao 8 do PRD (docs/prd/index.md, Dependency Graph) —
   Grafo de dependências / Ondas de execução (aliases legados: Dependency Graph / Execution Waves)).
2. Para CADA feature: rode o gate (spec+ACs existem?), derive itens, numere e feche cobertura —
   **numeracao de itens e independente por feature** (cada `contract.md` comeca do 01 por
   capability).
3. Apresente um **plano consolidado**: por feature, contagem de itens por superficie e cobertura P0D
   (ex.: `F01: API 4/UI 6/E2E 2 — 5/5 P0D; F02: ...`). Liste features que reprovaram o gate
   (spec/AC faltando) sem escrever nada delas.
4. Devolva os contratos no rascunho ao orquestrador da `sdd-spec`. Ele apresenta o pacote para revisão e aguarda confirmação explícita do conteúdo antes de publicar, conforme `../batch-mode.md`. Uma feature bloqueada não cancela as demais.
