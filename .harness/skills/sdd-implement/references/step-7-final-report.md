# Step 7 — Final Report

> Mini-skill (uma responsabilidade): enviar o report para o chat. O status vem do **Step 6.5**, nunca de "acho que terminei". O report e efemero (chat); nenhum arquivo e escrito.

## Template

```
Feature F<ID> — <name>

Status: success | completed with regressions | incomplete | aborted at SI <id>
Avaliação independente: pendente | referência externa da avaliação correspondente
Gate humano: human-pending | decisão já informada após automático clean | skip human test (sem runtime e com motivo)
SIs: <N> completed / <M> total; checkpoints: <hash por SI, quando autorizado>
Branch: <current-branch>

Acceptance Criteria (re-checked in Step 6.3):
✓ <AC text> (covered by <test name>)
✗ <AC text> (test failed after <K> retries: <error summary>)
— <AC text> (no test covers this AC)

Cross-feature integration (if any):
✓ <criterion> (covered by <test name>)
...

Missing from spec (from Step 6.2):
- <file/export/contract that the spec required and is missing>
...

Contract violations (from Step 6.3b):
- <interface surface that diverged from contract.md>
...

Regressions (from Step 6.1 or 6.3):
- <test name> started failing during this run: <error>
...

Deviations:
- <what was adapted and why>
...

Soft-fails:
- <what was skipped and why, including runtime smoke checks not exercised>
...

Pre-existing failures:
- <test name>: failed on entry to this run; left as-is
...

Overrides applied:
- Retry limit: 3 → unlimited
...

Overrides ignored:
- "<text>" (reason)
...

Abort reason (if status is aborted): <error>
```

## Regras do report

- O **Status** vem exclusivamente do Step 6.5.
- Se **abortado**, o report ainda **lista o que as fases commitadas alcancaram** e marca claramente **qual fase falhou e por que**.
- Se **`completed with regressions`** ou **`incomplete`**, o report deixa claro **quais checks falharam** para o usuario saber o que corrigir.
- O checklist de AC, sua rastreabilidade e a secao `Contract violations` sao **immutable core** — nunca omitidos.
- Com todas as verificações obrigatórias comprovadas, apresente `success (avaliação independente pendente; human-pending quando há runtime)`. Verificação pulada ou indisponível mantém `incomplete`, nunca sucesso. O relatório de prontidão não é aceite independente nem decisão humana.

## Passagem à avaliação

Comunique no chat a revisão avaliada, alterações locais relevantes, caminhos da spec e do build e, por SI, os IDs, comandos, resultados observados e lacunas. Se houver registro externo, informe seu caminho confirmado e mantenha nele o vínculo ao checkout, aos documentos e aos checkpoints; sem destino externo disponível, declare a persistência pendente. Indique o contrato full ou a matriz lean como fonte de aceite e `sdd-evaluate <ID>` em sessão separada quando houver revisão executável. Não crie relatório ou handoff no consumer, nem inclua provas operacionais no staging. A comunicação do resultado conclui a execução da skill.
