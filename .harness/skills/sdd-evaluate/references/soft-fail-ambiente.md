# soft-fail-ambiente

> Mini-skill (uma responsabilidade): subir o ambiente efemero isolado, esperar
> readiness e distinguir flakiness de infraestrutura de falha real de produto —
> para nao reprovar (fail) o que era so ambiente (pending).

## Papel

O evaluator nao prova nada sem um alvo para executar contra. Esta mini-skill
cuida do ciclo de vida da stack efemera (setup e teardown) e, principalmente, da
heuristica de soft-fail: uma falha causada por ambiente (container ainda subindo,
migration nao aplicada, porta ocupada, timeout de rede local) NAO e falha do
codigo e nao deve virar `fail`. Vira `pending` (aguardar / reavaliar) ou, se o
ambiente nem sobe, `aborted`.

Consome o guideline `pytest` (checagens de readiness/integracao) e comandos de
orquestracao de containers permitidos no SKILL.md. Sem acesso a rede externa: tudo
roda contra a stack local do run.

## 1. Subir ambiente efemero e isolado

- Portas e volumes proprios do run (nunca as do dev/producao). Isolamento e o que
  garante que o evaluator nao contamina nem depende do ambiente do usuario.
- Aplicar migrations e seed idempotente do run antes de verificar (seed via upsert
  pode rodar N vezes sem quebrar; serve de garantia).
- Esperar READINESS de verdade, nao um sleep fixo: fazer poll de health/endpoint
  ate responder, com timeout. So comecar a verificar criterios depois de ready.
- Registrar portas efemeras e tempo ate readiness para o relatorio.

Se o ambiente nao subir dentro do timeout (health nunca responde, migration falha
de forma irrecuperavel): status do run -> `aborted`. Nao ha produto para avaliar;
nao e `fail`.

## 2. Heuristica de soft-fail (o ponto central)

Ao ver um criterio falhar, classifique a causa ANTES de cravar veredito:

| Sinal observado                                 | Diagnostico provavel  | Veredito                        |
| ----------------------------------------------- | --------------------- | ------------------------------- |
| Connection refused / porta nao responde         | stack ainda subindo   | ambiente -> `pending`           |
| Timeout de navegacao / rede local               | latencia de warm-up   | ambiente -> `pending`           |
| 5xx transitorio que some ao repetir             | dependencia iniciando | ambiente -> `pending`           |
| Migration/seed nao aplicada                     | setup incompleto      | ambiente -> `pending`/`aborted` |
| Asercao de negocio falha de forma estavel       | regressao de produto  | produto -> `fail`               |
| Elemento/texto esperado nunca aparece (estavel) | bug real de UI/fluxo  | produto -> `fail`               |

Regra prática de retry (reexecução limitada): **S2 = no máximo duas reexecuções do mesmo critério**, além da execução inicial: até três tentativas no total. O contador pertence ao critério nesta execução; trocar a hipótese não o reinicia. Um budget de execução menor encerra antes. Registre tentativas e sinais observados no relatório.

1. Falha com sinal de ambiente -> reexecutar o critério até o teto S2 definido acima.
2. Se estabilizar em sucesso -> `clean` (registrar que houve retry no relatorio).
3. Uma falha só vira `fail` quando houver prova de defeito do produto, por exemplo uma asserção de negócio que falha com ambiente pronto. Repetir um erro de conexão, timeout ou setup incompleto não o transforma em bug do código.
4. Se o teto S2 for atingido sem prova conclusiva por causa ambiental, interrompa: critério `pending` com causa e condição de retomada; execução `aborted` pelo circuit breaker. Isso é um bloqueio de execução, nunca `clean`, `human-pass` ou falha de produto presumida, e não aciona `sdd-fix-runner`.

Prioridade: na duvida, `pending` vence `fail`. Melhor reavaliar do que acusar o
codigo de um problema de infra.

## 3. Circuit breaker e budget

- **Circuit breaker S2:** duas reexecuções por critério, além da inicial (máximo três tentativas). Se a causa ambiental não for resolvida, corta o run como `aborted`, mantém o critério `pending` e não aciona `sdd-fix-runner`.
- **budget esgotado**: orcamento de execucao do run acabou -> encerra, status
  coerente (`aborted`), sem auto-fix.

Ambos sao condicoes externas de corte (ver gate no SKILL.md e `state-machine-
status`): encerram o run sem transformar em ciclo automatico de correcao.

## 4. Teardown (sempre)

- Derrubar a stack efemera ao fim do run, mesmo se o veredito for `fail`/`aborted`.
- Libere somente locks adquiridos e identificados como pertencentes a este run. Um `.orchestrate.lock` preexistente ou de outro processo deve ser preservado, sem removê-lo para liberar a próxima execução.
- Confira e registre o teardown observado. Se não conseguir encerrar algum recurso próprio, informe o recurso e a condição de limpeza pendente; não afirme teardown concluído por dedução.

Higiene inegociavel: nunca deixar containers efemeros de pe nem lock retido. Um
run que termina sem teardown e um run que suja o ambiente do proximo.
