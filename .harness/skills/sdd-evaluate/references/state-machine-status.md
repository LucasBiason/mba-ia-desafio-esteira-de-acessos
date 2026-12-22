# state-machine-status

> Mini-skill (uma responsabilidade): classificar o veredito de cada criterio e do
> run inteiro na state machine de quatro status (clean / fail / pending /
> aborted), definindo transicoes e quando NAO acionar o sdd-fix-runner.

## Os quatro status

Cada avaliacao converge para exatamente um destes estados. Um por criterio, e um
consolidado para o run.

| Status    | Sinal   | Acao       | Efeito                    |
| --------- | ------- | ---------- | ------------------------- |
| `clean`   | check   | prosseguir | proxima etapa do pipeline |
| `fail`    | x       | falha      | encerra o ciclo           |
| `pending` | relogio | aguardar   | reavaliar depois          |
| `aborted` | stop    | abortar    | encerra o ciclo           |

- **clean** — todos os criterios do contrato passaram COM prova executada. E o
  unico caminho para prosseguir.
- **fail** — pelo menos um criterio reprovou com evidencia de falha real do
  produto (nao de ambiente). Encerra; pode disparar caminho de correcao (abaixo).
- **pending** — nao ha veredito definitivo ainda: prova ausente/inconclusiva, ou
  a falha tem cheiro de ambiente (ver `soft-fail-ambiente`). Aguarda e reavalia.
- **aborted** — o run foi cortado por condição externa (circuit breaker S2: duas reexecuções além da inicial, máximo três tentativas por critério, conforme `soft-fail-ambiente.md`;
  budget esgotado, ambiente que nao subiu). Encerra sem veredito de produto.

## Consolidacao criterio -> run

Os casos do manifesto externo distinguem `passed` (passou), `failed` (falhou),
`not-run` (não executado) e `blocked` (bloqueado). `passed` corresponde a prova
`clean` do cenário; `failed` a `fail`; `not-run`/`blocked` permanecem `pending`.
`aborted` é estado do run interrompido, mantendo os casos não comprovados.
Cada verificação em `supplemental_results`, vinculada à feature, entra na mesma agregação, mesmo que todos os critérios da matriz tenham passado. Uma falha suplementar não pode ser ocultada por cobertura completa.
O eixo humano é registrado separadamente por feature; nunca trocar o status
automático por `human-pass`. Consulte `report-format.md` para o contrato único.

Regra de agregacao do run a partir dos `ResultadoCriterio`:

1. Se o ambiente nao subiu ou o run foi cortado (circuit breaker / budget) ->
   `aborted`, mantendo explicitamente os casos da matriz ou verificações
   suplementares afetados como `blocked`/`not-run`, com causa e retomada.
   Sem ao menos um caso inconclusivo, não reclassifique `fail`/`clean` apenas
   por acrescentar um texto de interrupção.
2. Senao, se algum criterio esta sem prova conclusiva ou marcado como flakiness
   de ambiente -> `pending` (o run inteiro fica pendente ate reavaliar).
3. Senao, se algum criterio reprovou com falha real de produto -> `fail`.
4. Senao (todos passaram com prova) -> `clean`.

`pending` tem prioridade sobre `fail` de proposito: nao se crava reprovacao de
produto enquanto houver duvida de ambiente. Isso evita marcar como bug do codigo
o que era instabilidade de infra.

## Diagrama de transicoes

```mermaid
stateDiagram-v2
    [*] --> Avaliando: evaluator avalia resultados

    Avaliando --> Clean: todos criterios com prova
    Avaliando --> Fail: falha real de produto
    Avaliando --> Pending: prova ausente / sinal de ambiente
    Avaliando --> Aborted: circuit breaker / budget / ambiente caiu

    Clean --> [*]: prosseguir
    Fail --> [*]: encerra
    Pending --> Avaliando: reavaliar
    Aborted --> [*]: encerra

    Fail --> FixRunner: aplicar correcoes (se auto-fix permitido)
    FixRunner --> Avaliando: requer correcao -> novo ciclo
```

## Transicao para sdd-fix-runner (auto-fix)

Um `fail` PODE seguir para o `sdd-fix-runner` (aplicar correcoes -> reexecutar novo
ciclo -> o evaluator reavalia). Isso e a triagem automatica: o agente revisor
resolve o mecanico, o humano fica com o critico.

## Quando NUNCA ir para sdd-fix-runner (gate)

O `fail`/veredito e registrado e o run encerra SEM loop de auto-fix quando:

- **MANUAL** — o criterio exige correcao manual (marcado no contrato).
- **dominio critico** — arquitetura, seguranca, autenticacao, permissao ou
  dependencia nova: escala para revisao humana, nunca auto-fix.
- **Circuit breaker S2** — teto ambiental definido em `soft-fail-ambiente.md`: duas reexecuções além da inicial por critério. Sem prova conclusiva, corta o run como `aborted`, preserva o critério `pending` e a condição de retomada; persistência ambiental não comprova bug de produto.
- **budget esgotado** — orcamento de execucao do run acabou.
- **status pr-blocked** — PR ja bloqueado por outra causa.

Nesses casos o status correto costuma ser `fail` (com nota "requer humano") ou
`aborted` (quando o corte foi externo, como budget/circuit breaker), nunca uma
transicao silenciosa para `sdd-fix-runner`.

## Saida

Devolve para `report-format`:

- O status consolidado do run (um dos quatro).
- O status por criterio, com a razao (prova, falha de produto, sinal de
  ambiente, escala humana, corte externo).
- A decisao sobre sdd-fix-runner (acionado / bloqueado + motivo).
