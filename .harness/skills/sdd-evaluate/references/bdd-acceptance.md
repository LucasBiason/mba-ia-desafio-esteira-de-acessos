# bdd-acceptance

> Mini-skill (uma responsabilidade): formalizar a cadeia que o evaluator percorre
> por criterio de aceite do `contract.md` — **caso de uso -> cenario BDD
> (Given/When/Then) -> teste E2E** — consumida item a item, com templates por
> tipo de superficie e a regra dura de gate de execucao real.

## Papel

O `contract.md` entrega criterios de aceite (ACs) atomicos por superficie. Esta
mini-skill diz COMO cada AC vira prova executada: nao basta "checar se passou".
Cada AC e materializado como uma cadeia rastreavel de tres elos, consumida um por
vez (nunca em lote):

```text
CRITERIO DE ACEITE (do contract.md)
   -> CASO DE USO       (o que o ator faz e o resultado esperado no dominio)
      -> CENARIO BDD    (Given / When / Then — o comportamento observavel)
         -> TESTE E2E   (a execucao real que produz a prova: HTTP/UI/banco)
```

Regra de consumo **item a item**: o evaluator abre um AC, deriva o caso de uso,
escreve o cenario BDD, executa o E2E, captura a prova, crava o veredito atomico e
so entao passa ao proximo AC. Nunca acumular todos os E2E para o fim (isso mascara
falha e estoura contexto). Um AC pode exigir vários cenários BDD e provas;
preserve sempre seu ID publicado e os testes da fonte de aceite. Consolide os
cenários em cada par critério/teste do manifesto, sem inventar critérios.

Esta reference define a FORMA (templates); o COMO rodar (driver Playwright,
runner pytest, subir stack) mora em `playwright-prova`, `contract-verification` e
`soft-fail-ambiente`. O catalogo de mensagens de erro de dominio esperadas no
`Then` do sad path mora em `catalogo-erros-dominio`.

## 1. Do AC ao caso de uso

O caso de uso nomeia o ATOR + a ACAO + o RESULTADO no vocabulario do dominio (nao
da stack). Extrai-se direto da `descricao` do criterio parseado em
`contract-verification`.

```text
AC (contract.md): "cadastro com e-mail ja usado e rejeitado com 409"
CASO DE USO:      ator = visitante; acao = cadastrar com e-mail existente;
                  resultado esperado = rejeicao por conflito (e-mail unico e invariante)
```

Regra: se o caso de uso precisa de "E" ("cadastra E envia e-mail"), decomponha
os efeitos em cenários e asserções separados conforme `contract-verification`,
mantendo o ID do AC e o vínculo ao teste publicado. O avaliador não altera o
aceite; mudanças de contrato retornam à `sdd-spec`.

## 2. Do caso de uso ao cenario BDD (Given/When/Then)

O cenario BDD e a especificacao comportamental observavel do caso de uso. Tres
clausulas, sem ambiguidade:

- **Given** — estado pre-condicao (seed/handles do contrato, ator, dado de teste).
- **When** — a acao unica que dispara o comportamento (a chamada/interacao).
- **Then** — o resultado OBSERVAVEL que comprova o AC (status + corpo, texto na
  tela, registro persistido, side effect, mensagem de erro EXATA).

O `Then` e o que o teste E2E vai assertar; ele precisa ser **discriminante** (ver
`grader-autocritica`): `Then responde 200` e fraco; `Then responde 200 E corpo
tem id definido E status ACTIVE` discrimina a regra de negocio. Cada branch
(caminho feliz, sad path, limite) é um cenário BDD separado, vinculado ao ID
publicado e ao teste correspondente; não se torna um novo AC por decisão do avaliador.

## 3. Templates de cenario por tipo de superficie

Um template por tipo. O `tipo` vem do parse do contrato (`api` / `ui` / `e2e`).
Alem dos tres tipos de superficie, ha templates para as tres consequencias que a
5a categoria de validacao projeta: atomicidade de banco, side effect e seguranca.

### 3.1. Endpoint HTTP (metodo/path/entrada/resposta/erro)

Para AC de tipo `api`. O cenario cobre metodo + path + payload de entrada +
resposta esperada (happy) e resposta de erro (sad).

```text
CENARIO AC-<id> (api): <metodo> <path> — <intencao>
  Given: <seed/handle do contrato> + payload de entrada <fixture de teste>
  When:  <metodo> <path> com <corpo/headers>
  Then (happy): HTTP <status esperado> + <asercao no corpo/headers/cookie>
  Then (sad):   HTTP <status de erro> + mensagem de dominio EXATA
                (ver catalogo-erros-dominio) — NAO erro generico de framework
  E2E:  curl -i / pytest de integracao contra a stack efemera
  Prova: status-line + trecho do corpo capturados no eval-report
```

Exemplo:

```text
CENARIO AC-API-signup-02 (api): POST /users — e-mail duplicado
  Given: usuario com e-mail "teste@ex.com" ja semeado (handle seed_user)
  When:  POST /users com {"email":"teste@ex.com", ...}
  Then:  HTTP 409 + corpo.message == "E-mail ja cadastrado"
  E2E:   curl -i -X POST <base>/users -d '<fixture>'
  Prova: status 409 + corpo capturados
```

### 3.2. UI (estado de tela observavel)

Para AC de tipo `ui`. O `Then` e um estado de DOM/texto; a prova e 1 screenshot no
ponto da asercao (ver `playwright-prova`).

```text
CENARIO AC-<id> (ui): <tela> — <intencao>
  Given: app efemero de pe + <estado inicial da tela>
  When:  <acao unica na UI (click/fill/goto)>
  Then:  <elemento/texto visivel que comprova o AC>
  E2E:   Playwright dirige a acao ate o ponto de asercao
  Prova: 1 screenshot em shots/<ts>/<id>-<slug>.png
```

### 3.3. E2E de fluxo (UI + backend ponta a ponta)

Para AC de tipo `e2e`: atravessa tela -> backend -> proxima tela / efeito.

```text
CENARIO AC-<id> (e2e): <fluxo> — <intencao>
  Given: app + banco efemeros prontos (readiness confirmada)
  When:  <sequencia: goto -> fill -> submit>
  Then:  <efeito confirmado na proxima tela> E <efeito persistido no banco>
  E2E:   Playwright do inicio ao ponto de asercao final + checagem no banco real
  Prova: 1 screenshot no ponto final + confirmacao do registro no banco
```

### 3.4. Atomicidade de banco (transacao tudo-ou-nada)

Projecao da consequencia "COLISAO / violacao de CONSTRAINT / rollback". Verifica
que uma operacao que envolve N escritas ou commita TUDO ou NADA — nunca estado
parcial.

```text
CENARIO AC-<id> (atomicidade): <operacao> e atomica
  Given: banco efemero em estado conhecido (contagem inicial registrada)
  When:  disparar a operacao com uma etapa FORCADA a falhar (ex.: 2a insercao viola UNIQUE)
  Then:  nenhuma escrita parcial persistiu (contagem final == inicial)
         E a resposta e o erro de dominio esperado (catalogo-erros-dominio)
  E2E:   executar a operacao + SELECT de contagem/estado no banco real apos a falha
  Prova: contagem antes/depois capturada + status de erro
```

### 3.5. Side effect (efeito colateral fora da resposta)

Projecao da consequencia "ENTIDADES RELACIONADAS e SIDE EFFECTS". A claim
implicita (ex.: "cadastra E envia e-mail") tem de ser verificada no destino do
efeito, nao so na resposta da chamada.

```text
CENARIO AC-<id> (side-effect): <acao> dispara <efeito colateral>
  Given: <estado inicial> + <sink do efeito observavel> (ex.: MailPit local, fila, tabela de auditoria)
  When:  <acao que deve disparar o efeito>
  Then:  a resposta principal esta ok E o efeito colateral e OBSERVAVEL no sink
         (e-mail no MailPit, mensagem na fila, linha de auditoria gravada)
  E2E:   executar a acao + inspecionar o sink real (nao mock)
  Prova: evidencia do sink (e-mail capturado / item na fila / registro)
```

### 3.6. Seguranca (authz / negacao de acesso)

Projecao de dominio critico. Verifica que a autorizacao NEGA o que deve negar. Um
AC de seguranca reprovado ou tocando authz/permissao **escala para humano** (ver
gate do SKILL.md) — nunca vira auto-fix silencioso.

```text
CENARIO AC-<id> (seguranca): <recurso> exige <permissao>
  Given: ator SEM a permissao exigida (ou sem sessao valida)
  When:  <acesso ao recurso protegido>
  Then:  HTTP 401/403 + mensagem de dominio + o recurso NAO foi exposto/alterado
         (verificar tambem que nada vazou no corpo)
  E2E:   chamada autenticada como ator sem permissao + confirmacao de nao-efeito
  Prova: status 401/403 + corpo capturado + estado do recurso inalterado
  Gate:  dominio critico -> registra veredito e ESCALA humano (nao auto-fix)
```

## 4. Do cenario BDD ao teste E2E (execucao real — regra dura)

O `Then` so vale com PROVA executada. O teste E2E roda contra a **stack efemera de
verdade** (ver `soft-fail-ambiente`), nunca por deducao de codigo:

- **Gate de execucao real** (herdado do FR-013 / NFR-006): o app tem de estar DE
  PE e o E2E tem de conectar no **banco de verdade** (efemero, com migrations e
  seed aplicados) — nao "teste verde dentro de container sem conexao". Criterios
  objetivos minimos antes de assertar qualquer AC: app sobe sem erro, conecta no
  banco, health/`GET /` responde, migrations rodaram.
- Sem app de pe / sem banco conectado -> o AC nao pode ser `clean`; no maximo
  `pending` (ver `state-machine-status`), e se o ambiente nem sobe -> `aborted`.
- Falha na execucao do E2E passa pela triagem de `soft-fail-ambiente` ANTES de
  virar `fail`: flakiness de infra e `pending`, nao reprovacao de produto.
- A prova de cada tipo: `api` = status+corpo capturados; `ui`/`e2e` = 1 screenshot
  no ponto de asercao; `atomicidade`/`side-effect` = leitura do banco/sink real.

## Saida (o que devolve ao evaluator)

Por AC consumido, esta cadeia entrega a `state-machine-status`:

- `id` do AC + tipo + o cenario BDD (Given/When/Then) que o formaliza.
- `ok` atomico — o `Then` foi comprovado pela prova executada (nao por deducao).
- `evidencia` — screenshot e/ou resposta HTTP e/ou leitura de banco/sink.
- `observacao` — no sad path, a mensagem de erro esperada casou com o catalogo de
  dominio; ou o sinal de ambiente que dispara soft-fail.

Regra dura final: **um AC so e `clean` com a cadeia inteira provada** — caso de
uso derivado, cenario BDD escrito, E2E executado contra ambiente real, prova
capturada. Faltando qualquer elo, o AC nao passa.
