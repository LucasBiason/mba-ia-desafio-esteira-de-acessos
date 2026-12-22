# IDs de item, prioridade P0D e matriz de cobertura

> Mini-skill (uma responsabilidade): numerar os itens de forma estavel, classificar prioridade e
> fechar a rastreabilidade (cobertura de ACs + handles sem orfaos). Leia isto na etapa 4
> (numerar/priorizar/cobrir), depois de derivar os itens (ver `derivar-do-spec.md`).

## Convencao de ID: `<SURFACE>-<CAPABILITY>-NN`

- **SURFACE:** `API` (HTTP API), `UI` (tela/estado), `E2E` (fluxo ponta a ponta). Prefixo fixo por
  superficie.
- **CAPABILITY:** vocabulario do dominio, MAIUSCULO — `UPLOAD`, `LOGIN`, `LOGOUT`, `REGISTER`,
  `SESSION`, `EMPTY`, `PROGRESS`, `THUMB-FALLBACK`. Vem da capacidade da feature, nao de nome de
  arquivo/classe.
- **NN:** sequencial de 2 digitos, zero-pad, **por (surface, capability)** — reinicia a cada
  capability. Ex.: `API-UPLOAD-01`, `API-UPLOAD-02`, `UI-UPLOAD-01`, `UI-EMPTY-01`, `E2E-UPLOAD-01`.
- IDs sao **estaveis**: uma vez publicados, nao renumerar (o evaluator e o eval-report referenciam
  por ID). Item removido deixa o numero vago; item novo pega o proximo — nao reaproveitar numero.

Exemplos de vocabulario: `API-UPLOAD-01..03`, `UI-UPLOAD-*`, `UI-EMPTY-*`, `UI-PROGRESS-*`,
`UI-NONBLOCK-*`, `UI-THUMB-FALLBACK-*`, `E2E-UPLOAD-*`.

## Prioridade: P0D vs deferred

- **P0D (Priority-0 / Definition-of-Done):** pelo menos um item cobre cada critério funcional, de segurança e de NFR associado à feature. Prioridade de execução não remove nenhum critério do aceite.
- **deferred:** verificação adicional fora do aceite obrigatório. Não substitui cobertura de um critério publicado; uma entrega parcial exige confirmar o recorte e atualizar o PRD antes.
- Regra: a barra de qualidade do ciclo `sdd-implement e sdd-evaluate` e sobre os **P0D**. Marcar item
  demais como P0D trava a entrega; de menos, entrega incompleta. Espelhe a prioridade que o PRD
  (Secao 8 Priority Legend + Secao 9) ja atribuiu — nao reclassifique por conta propria.

## Matriz de cobertura (fecha a rastreabilidade)

Antes de escrever o arquivo, valide as duas direcoes:

1. **AC -> item (cobertura):** cada critério funcional, de segurança e de NFR aplicável tem >=1 item que a cobre. Monte mentalmente a
   tabela `AC-n -> [IDs que cobrem]`. AC P0D sem item = buraco -> ou deriva o item que faltou (se ha
   fonte no spec), ou o spec esta incompleto (devolve).
2. **item -> AC (justificativa):** cada item aponta `cobre F01-AC01 (ID completo real da origem)`. Item que nao cobre AC nenhuma =
   suspeito (detalhe de implementacao disfarcado de aceite) -> remove ou reavalia.

Sumario final no contrato: `N/N P0D ACs covered` (P0D cobertas / total P0D). **Tem que ser N/N**
(100%) para o contrato estar pronto. Complementa com contagem: `API: a, UI: u, E2E: e — total M
items`.

## Atributos graduais ficam FORA da matriz (viram rubric)

- A matriz cobre critérios verificáveis. Se um critério obrigatório do PRD for apenas gradual ou vago, resolva sua formulação na origem antes de publicar; não o retire da barra P0D. Uma revisão qualitativa complementar não substitui o aceite obrigatório. Ver `integracao-harness.md` e `edge-cases.md`.
- Do lado binario de uma AC mista, capture so o verificavel (ex.: "carrega em < 2s" pode virar item
  com assercao de tempo; "bonita" nao).

## Handles sem orfaos (Persistent state / Static inputs)

- Todo handle de `Persistent state` (seed) e todo `Static input` (fixture) precisa de clausula
  **`Usado por: <IDs>`** (ou `Used by:` legado) apontando os itens que o consomem.
- **Handle orfao** (nenhum item usa) = ruido -> **remove do contrato**. Seed/fixture existe para
  servir item; sem consumidor, nao ha razao.
- Direcao inversa: se um item menciona um handle ("alice esta logada", "usa o fixture oversize"),
  esse handle tem que estar declarado em Persistent state / Static inputs. Item que referencia handle
  nao declarado = contrato quebrado.

## Checklist antes de escrever (etapa 5)

- [ ] Todo item tem ID `<SURFACE>-<CAP>-NN` estavel e unico.
- [ ] Todo item marca `P0D|deferred` e `cobre F01-AC01 (ID completo real da origem)`.
- [ ] Todo critério publicado tem >=1 item (cobertura fecha em N/N).
- [ ] Nenhuma AC gradual virou item binario (foi para rubric).
- [ ] Todo handle de seed/fixture tem `Used by:` (zero orfaos); todo handle citado por item esta
      declarado.
- [ ] Itens agrupados nos sub-headers HTTP API / UI / E2E (omitindo superficie ausente).
- [ ] Sumário `Cobertura` presente e batendo com a contagem real.
