# Step 2 — Load Context

> Mini-skill (uma responsabilidade): carregar, por completo, o contexto que guia a implementacao — spec + plan + contract + acceptance criteria do PRD. Regra-chave: **localizar conteudo pela forma (semanticamente), nunca por numero fixo de secao**. E lazy: nao explora o codebase avidamente.

## O que ler por completo

- **`spec.md`** da feature-alvo — Component Overview, Data Model, API Contracts, Business Rules, UX Flows, Error Handling, Testing Strategy, Assumptions/Decisions.
- **`contract.md`** da feature full — critérios, ações e resultados esperados. Use a spec para os contratos técnicos. Quando um resultado esperado no contrato divergir da spec, encaminhe o conflito à `sdd-spec` antes de implementar.
- **`plan.md`** — fases e passos em ordem.
- **O conteudo de acceptance-criteria do PRD para esta feature** — localizado **semanticamente**, nao por numero de secao.

## Como localizar os acceptance criteria no PRD

Quando a spec declarar `prd_source`, use esse arquivo funcional e os NFRs associados. Leia os IDs das tabelas de aceite e segurança. Para documentos legados, localize pelo conteúdo.

- **Headings tipicos:** "Acceptance Criteria", "Criterios de Aceitacao", "AC".
- **Formato tipico:** lista de checkbox `- [ ]` escopada a feature (por ID ou nome).
- Localiza tambem qualquer checklist **cross-feature / de integracao** que referencie esta feature (como consumidor ou provider).
- **NAO assume numero fixo de secao** — acha o conteudo pela forma.

Se não há critérios de aceite publicados para a feature, registre a lacuna e encaminhe à `sdd-spec` antes de implementar. Checklist vazio não comprova conclusão nem autoriza inferir os critérios pelo código.

## Identificacao do Modo de Cerimonia (lean vs. full)

- Inspecione o frontmatter do `spec.md` (ou `plan.md`) buscando o campo `ceremony: lean | full`.
- **Modo lean.** A seção 7 da spec traz a matriz de testes. O Step 6 executa a verificação da implementação e entrega as evidências. Em uma avaliação independente posterior, `sdd-evaluate` usa a matriz como entrada.
- **Modo full.** O contrato é obrigatório. O Step 6 emite o relatório de prontidão e o entrega à sessão independente de `sdd-evaluate` com os resultados da implementação.

## Protocolo JIT-Read (Just-in-Time Context)

- **Leitura sob Demanda Estrita:** NUNCA leia arquivos inteiros do codebase previamente. Inspecione apenas as assinaturas e trechos necessarios usando grep/ripgrep e leituras parciais de linhas/offsets.
- **Isolamento de Token:** Ao iniciar cada fase do Step 5, carregue apenas a documentação da biblioteca pertinente e o guideline correspondente, pelos caminhos realmente existentes no projeto.

## Saida

`spec.md` + `plan.md` (+ `contract.md` se houver) carregados e o conjunto de acceptance criteria (per-feature + cross-feature) extraidos do PRD. Alimenta o Step 3.
