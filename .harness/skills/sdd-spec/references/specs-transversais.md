> Mini-skill (uma responsabilidade): definir as SPECS TRANSVERSAIS que nascem no plano de fase FORA dos Implementation Steps (matriz de autorizacao, catalogo de erros de dominio, events/messages), alem das ja existentes Data Model (Secao 6) e API Contracts (Secao 5). Ler no Bloco 4 (Geracao) do Step 4. NAO reduplica o formato das 7 secoes (spec-md-7-secoes.md) nem o metodo do catalogo de erros do evaluator (aponta para ele).

# Specs transversais (SI-level, fora dos steps)

Alem dos Implementation Steps (comportamento fase a fase), o plano de fase carrega **especificacoes tecnicas transversais**: contratos que valem para a fase inteira e nao pertencem a um SI unico. Cada uma NASCE como parte do planejamento (nao e anexo posterior) e tem rastreabilidade ao PRD/decisoes.

Duas ja existem no `spec.md` de 7 secoes: **Data Model** (Secao 6) e **API Contracts** (Secao 5). Esta reference formaliza as TRES que faltavam — matriz de autorizacao, catalogo de erros de dominio e events/messages — e as amarra as duas existentes.

## Regra de proporcionalidade (nao inflar)

Fase so de INFRAESTRUTURA (Docker, migration base, filtros globais) NAO gera matriz de autorizacao / catalogo de erros / events — plano enxuto e correto. So gerar o bloco transversal quando a fase tem a superficie correspondente:

| Bloco transversal         | So gerar quando a fase...                                   |
| ------------------------- | ----------------------------------------------------------- |
| Data Model (Sec 6)        | cria/altera tabela/entidade                                 |
| API Contracts (Sec 5)     | expoe endpoint / cruza fronteira de API                     |
| Matriz de autorizacao     | tem endpoint/recurso com controle de acesso (authn/authz)   |
| Catalogo de erros dominio | tem regra de negocio que pode ser violada por um ator       |
| Events / messages         | dispara side effect assincrono / background / fila / broker |

## 1. Matriz de autorizacao (NOVA)

Tabela por recurso/acao, respondendo QUEM pode fazer O QUE. Deriva dos endpoints da Secao 5 + dos NFR de seguranca declarados em `Conforms to:` (ver `seguranca-no-spec.md`).

Formato: `Recurso/Acao | Publico | Autenticado | Permissao/Role exigida | Regra (owner-only, tenant-scoped, etc.)`.

| Recurso / Acao        | Publico | Autenticado | Permissao exigida | Regra                        |
| --------------------- | ------- | ----------- | ----------------- | ---------------------------- |
| `GET /videos`         | nao     | sim         | —                 | tenant-scoped ao usuario     |
| `POST /videos`        | nao     | sim         | `video:create`    | —                            |
| `DELETE /videos/{id}` | nao     | sim         | `video:delete`    | owner-only (dono do recurso) |

Regras:

- Toda linha da Secao 5 (API Contracts) com `Authentication`/`Authorization` DEVE ter uma linha aqui — sem orfaos.
- Distinguir **authn** (esta logado?) de **authz** (tem permissao?) e de **regra de propriedade** (owner-only/tenant-scoped) — sao 3 colunas distintas, nao uma so.
- Decisao estrutural de authz (modelo RBAC vs ABAC, onde mora a policy) recebe a marca `candidato a ADR — fase de decisões da sdd-design-docs` na Secao 3.
- Cada violacao de autorizacao gera uma entrada no catalogo de erros (bloco 2) e um teste de sad path na Secao 7.

## 2. Catalogo de erros de dominio (NOVA no sdd-spec; metodo ja existe no evaluator)

> **Nao duplicar.** O **metodo** de montar o catalogo (fronteira dura dominio-SIM/framework-NAO, estrutura da entrada, como o evaluator o consome) ja vive em `sdd-evaluate/references/catalogo-erros-dominio.md`. Esta secao so diz **como o sdd-spec produz** as entradas do catalogo no plano de fase — a autoridade do formato/fronteira e a reference do evaluator; alinhe-se a ela, nao a reescreva.

Papel no sdd-spec: ao planejar a fase, para cada regra de negocio que pode ser violada por um ator, registrar a linha do catalogo que a implementacao devera emitir e o evaluator devera assertar.

- **Fronteira dura (herdada do evaluator):** SO erros de **dominio de negocio** entram (mensagem estavel, voltada ao ator, expressando regra violada). Erros de **framework/validacao sintatica/plumbing** (stack trace, `TypeError`, "Validation failed" generico, 500 nao tratado, 404 de rota, timeout de infra) NAO viram criterio de aceite e NAO entram no catalogo.
- **Estrutura de cada entrada** (mesma do evaluator): `codigo` (status HTTP + codigo de dominio) · `mensagem exata` (string literal a assertar) · `trigger` (condicao de dominio que dispara) · `invariante` (regra violada) · `superficie` (corpo HTTP / toast / campo de form).
- Cada entrada nasce de um **invariante derivado** (ver `consequencias-rf.md`): campo `UNIQUE` -> erro de colisao; saldo/estoque -> erro de insuficiencia; estado de maquina -> erro de transicao invalida.
- Cada entrada do catalogo tem 1 teste de sad path correspondente na Secao 7 (rastreabilidade — erro sem teste e gap).

Exemplo de entrada (a linha que o sdd-spec grava no plano):

```text
codigo:        409 CONFLICT
mensagem exata:"E-mail ja cadastrado"
trigger:       POST /users com e-mail que ja existe
invariante:    unicidade de e-mail (UNIQUE)
superficie:    corpo HTTP (campo message) + toast na tela de cadastro
```

## 3. Events / messages (NOVA)

Efeitos assincronos que a fase dispara (background job, mensagem em fila/broker, webhook, evento de dominio). Fora dos SIs porque um evento cruza multiplos steps (produtor num SI, consumidor em outro).

Formato: `Evento/Mensagem | Trigger (o que dispara) | Payload (campos-chave) | Consumidor(es) | Entrega (at-least-once / exactly-once / best-effort) | Falha (retry/DLQ/compensacao)`.

| Evento           | Trigger                     | Payload          | Consumidor       | Entrega       | Falha       |
| ---------------- | --------------------------- | ---------------- | ---------------- | ------------- | ----------- |
| `video.uploaded` | upload confirmado (Secao 5) | `video_id, size` | worker de encode | at-least-once | retry + DLQ |
| `video.encoded`  | encode terminado            | `video_id, url`  | notificador      | at-least-once | retry 3x    |

Regras:

- Todo evento tem **produtor** (o SI/endpoint que o emite) e **consumidor** identificados — evento sem consumidor e ruido; consumidor sem produtor e gap.
- Declarar **semantica de entrega** e **estrategia de falha** (retry/DLQ/compensacao) — casa direto com "casos de falha + rollback" da 5a categoria (`consequencias-rf.md`).
- Efeito assincrono que altera dados dispara verificacao de **race/concorrencia** (dois eventos na mesma entidade) — projetar em `consequencias-rf.md`.
- Evento em dominio critico (pagamento, auth) recebe marca `candidato a ADR` se a escolha de broker/semantica for estrutural.

## Rastreabilidade dos 3 blocos

- **Matriz de autorizacao** <- endpoints da Secao 5 + NFR de seguranca (`Conforms to:` -> `seguranca-no-spec.md`).
- **Catalogo de erros** <- invariantes do Data Model (Secao 6) + regras de negocio das Capabilities (PRD) + 5a categoria (`consequencias-rf.md`).
- **Events/messages** <- side effects declarados nas Capabilities/Experience do PRD + decisoes de arquitetura assincrona (`docs/decisions/`).

Nenhum dos 3 cria uma 8a secao numerada obrigatoria: entram como blocos transversais nomeados apos a Secao 1 (junto do bloco NFR de `seguranca-no-spec.md`) ou anexados as secoes que os originam (autorizacao junto da Secao 5; erros junto da Secao 5/6; events como bloco proprio quando ha assincronismo). O criterio e rastreabilidade, nao numeracao.
