# decisions-output — contrato do arquivo versionado `docs/decisions/`

> Referência interna: definir o CONTRATO do artefato "Technical Decisions Fase N" que vive em `docs/decisions/`, ponte Research -> Plan no nivel arquitetural. NAO confundir com o ADR: o ADR (`docs/adr/`) registra UMA decisao ja FECHADA e imutavel; `docs/decisions/` registra o resultado da PESQUISA de uma fase (opcoes A/B/C + recomendacao), grep-avel, consumido por `sdd-prd`, `sdd-spec` e `pesquisa fundamentada do PRD`. Ler ao consolidar decisoes de pesquisa ou ao situar de onde vem a decisao que o sdd-design-docs materializa.

## O que e (e o que NAO e)

- **`docs/decisions/`** = saida versionada da PESQUISA de fase. Formato "Technical Decisions Fase N": por decisao tecnica, contexto + opcoes A/B/C (funcionamento/pros/contras) + **recomendacao** + status. Grep-avel para as fases seguintes nao reinventarem a solucao.
- **`docs/adr/`** = artefato formal MADR de UMA decisao ESTRUTURAL ja fechada (3 Es), imutavel, com back-link ao spec. Um por decisao.

Fluxo entre os dois:

```
pesquisa fundamentada do PRD  --> docs/decisions/  (opcoes A/B/C + recomendacao; recomendacao != decisao)
                        |
                        v  (confirmação fecha a decisão na arquitetura ou na spec)
sdd-spec (Secao 3) -->  marca "candidato a ADR"
                        |
                        v
sdd-design-docs, fase 2  -->  docs/adr/ADR-NNNN  (materializa SO os que passam os 3 Es)
```

**Regra de ouro:** `docs/decisions/` guarda a **recomendacao** (pode ser contrariada pelo humano). `docs/adr/` guarda a **decisao fechada**. Recomendacao != decisao; nem toda decisao vira ADR (so as que passam o gate de `decision-check.md`/`quando-adr.md`).

## Contrato do arquivo

- **Local:** `docs/decisions/` (escopo global do projeto, transversal as features — igual a `docs/adr/`).
- **Nome:** `decisions-fase-<N>.md` (ex.: `decisions-fase-02.md`), ou por tema quando a pesquisa nao e por fase (`decisions-<slug>.md`).
- **Grep-avel:** cada decisao tem um cabecalho estavel `### TD-<N>.<i> <titulo>` e um campo `Status:` numa linha propria, para `grep -nE "^Status:|^### TD-"` varrer o historico sem abrir tudo.

### Esqueleto

```markdown
# Technical Decisions — Fase <N> (<nome da fase>)

> Ponte Research -> Plan. Recomendacao != decisao: o humano fecha no spec (Secao 3).
> Consumido por: sdd-prd (waves respeitam o historico), sdd-spec (fecha e marca ADR),
> pesquisa fundamentada do PRD (nao reinventa solucao ja pesquisada).

## Sumario (grep-avel)

| ID     | Decisao            | Status   | Recomendacao |
| ------ | ------------------ | -------- | ------------ |
| TD-2.1 | Estrategia de auth | decidido | Opcao B      |
| TD-2.2 | Store principal    | pendente | Opcao A      |

## TD-<N>.<i> <titulo da decisao>

- **Status:** pendente | decidido | descartado
- **Contexto:** o problema e as forcas (por que ha decisao a tomar).
- **Opcoes:**
  - **A — <nome>:** funcionamento; pros; contras.
  - **B — <nome>:** funcionamento; pros; contras.
  - **C — <nome>:** funcionamento; pros; contras.
- **Recomendacao:** qual opcao e por que (rastreavel; NAO e a decisao final).
- **Decisao (quando fechada):** opcao escolhida pelo humano + link para a Secao 3 do spec / ADR-NNNN se materializado.
```

Minimo A/B: pelo menos DUAS opcoes reais comparadas (senao nao havia decisao a pesquisar). C e opcional. Sem opcao unica "disfarcada de decisao".

## Quem consome (contratos)

- **sdd-prd** — LE `docs/decisions/` como entrada versionada para que features/waves respeitem o historico arquitetural; registra ponteiros para as TDs que embasaram cada wave. NAO reabre a decisao; so a respeita.
- **sdd-spec** — LE `docs/decisions/` (entrada da fase) no bloco de Contexto; o gate humano FECHA a decisao (escolhe a opcao), grava na Secao 3 e marca `candidato a ADR — fase de decisões da sdd-design-docs` quando a decisao passa os 3 Es. E aqui que recomendacao vira decisao.
- **pesquisa fundamentada do PRD** — GRAVA o arquivo (a pesquisa persiste aqui, nao em relatorio efemero); nas fases seguintes, LE as TDs ja fechadas para nao reinventar/reimplementar solucao.
- **sdd-design-docs** — a fase 2 lê a pesquisa para identificar opções e recomendações. Confirma a fonte da escolha antes de formalizar: arquitetura/entrevista aprovada ou seção 3 da spec quando existente. Uma recomendação não é aprovação. O ADR cita a TD em _More Information_ para rastrear a pesquisa, sem exigir spec inexistente.

## Regra de status e imutabilidade (alinhada ao ADR)

- `pendente` -> `decidido` (humano fechou) -> nunca reescrever a decisao fechada em silencio.
- Mudanca de rumo apos `decidido`: NAO editar a TD antiga no lugar; registrar uma TD nova que a supersede (ou reabrir a fase via `sdd-spec`), preservando o historico — mesmo principio do `status-lifecycle.md` do ADR.
- `descartado` = opcao avaliada e nao escolhida; mantida como registro (por que NAO foi feito tambem e conhecimento).

## Fronteira com o ADR (nao duplicar)

- Uma TD `decidido` que passa os 3 Es -> vira ADR (o ADR expande a decisao, com Considered Options herdando as opcoes A/B/C da TD). A TD permanece: e o registro da pesquisa; o ADR e o registro formal da decisao estrutural.
- Uma TD `decidido` que NAO passa os 3 Es (decisao local/reversivel) -> fica so em `docs/decisions/` + nota no spec; nao vira ADR. Ver `quando-adr.md`.
