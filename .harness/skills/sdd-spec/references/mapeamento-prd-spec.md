> Mini-skill (uma responsabilidade): rotear cada bloco do PRD para o destino certo no `spec.md` e garantir rastreabilidade PRD -> SPEC em todas as features. Reference de detalhe do Step 4. Aplicar consistentemente.

# Mapeamento PRD -> SPEC + rastreabilidade

**Origem dos blocos:** cada feature ancora em `docs/prd/functional/F##-<slug>.md` (blocos Consumes/Provides/Core Scope/Full Scope/Capabilities/Experience/Error Handling/Acceptance Criteria) e nos `NFR##` que a feature declara na linha `Conforms to:` (transversais em `docs/prd/non-functional/NFR##-<slug>.md`). O `docs/prd/index.md` e a fonte do Dependency Graph e dos criterios Cross-Feature Integration. _Fallback legado_ (retrocompat): PRD unico `docs/PRD.md`, com os mesmos blocos numa unica secao por feature.

## Tabela PRD -> SPEC mapping

| PRD block                                                      | Spec.md destination                                                          |
| -------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| Consumes                                                       | Scope (input contracts) + API Contracts (quando o input chega via API)       |
| Provides                                                       | Scope (output contracts) + API Contracts (quando o output e exposto via API) |
| Core Scope                                                     | Scope -> "Included"                                                          |
| Full Scope additions                                           | Visão técnica e cobertura dos critérios registrados no PRD                  |
| Capabilities                                                   | Requirements / Business Rules                                                |
| Experience                                                     | Requirements / UX Flows                                                      |
| Error Handling                                                 | Error Handling (por endpoint na Secao 5 + fluxo de fallback)                 |
| Per-feature acceptance criteria                                | Testing Strategy -> acceptance tests                                         |
| Cross-Feature Integration criteria (que referenciam a feature) | Testing Strategy -> integration tests                                        |
| Decisao candidata a ADR (nota no PRD)                          | Technical Decisions (Secao 3) marcada `candidata a ADR — sdd-design-docs`   |

> Requisitos transversais (OWASP/LGPD/OTel) tem mapeamento estendido proprio em `seguranca-no-spec.md` — aplique junto com esta tabela quando o gate transversal bater. A origem desses requisitos sao os `NFR##` que a feature declara em `Conforms to:` (`non-functional/NFR##-<slug>.md`), nao a feature em si.

## Regras de rastreabilidade

- **Origem explicita:** cada parte relevante da spec deve poder apontar de que bloco de `functional/F##-<slug>.md` (ou de que `NFR##` em `Conforms to:`) veio (registrar em Assumptions/Decisions no Step 3). A spec e o FDD da feature: rastreia o PRD como contexto, sem reescrever o produto.
- **Conforms to -> NFR:** para cada `NFR##` listado na linha `Conforms to:` do `functional/F##.md`, aplique os requisitos/AC do respectivo `non-functional/NFR##-<slug>.md` via `seguranca-no-spec.md`; cada NFR referenciado deve deixar rastro concreto na spec (coluna/contrato/decisao/teste), nunca ficar orfao.
- **Nao repetir produto:** o mapeamento TRANSFORMA (requisito de produto -> artefato tecnico verificavel); nunca copia a narrativa de negocio para dentro da spec.
- **Consumes/Provides -> contratos:** se o input/output cruza a fronteira da API, ele DEVE aparecer na Secao 5 (API Contracts), nao so no Scope.
- **Acceptance -> teste:** todo criterio de aceite do `functional/F##.md` (feature) MAIS os AC dos `NFR##` em `Conforms to:` tem uma funcao de teste correspondente na Secao 7. Criterio sem teste e um gap.
- **Cross-Feature Integration:** criterios do `docs/prd/index.md` (fonte de verdade do cross-feature) que citam a feature como consumidor ou provider viram **integration tests** nomeados na Secao 7.
- **Recorte de escopo:** mantenha cobertura completa dos critérios publicados para esta feature. Se houver entrega parcial, confirme primeiro a divisão e os critérios no PRD.

## Content Guidelines do mapeamento

- **DO:** aplicar a tabela em toda feature; registrar a origem PRD de cada decisao/assumption; transformar requisito em coluna/contrato/decisao/teste.
- **DON'T:** deixar um bloco do PRD sem destino; copiar texto de negocio; inventar requisito que o PRD nao trouxe.
