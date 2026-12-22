> Aplique esta análise se a própria superfície da feature justificar, incluindo entradas, papéis, fronteiras, dados sensíveis e integrações externas. Para múltiplas fronteiras, represente atores, processos, fluxos e ativos em um DFD e use STRIDE para levantar ameaças relevantes. Registre defesa, critério do PRD, verificação positiva ou negativa e evidência observável. Se o PRD não tiver critério para uma proteção necessária, resolva a lacuna na origem antes de gerar a spec. Os IDs exemplificativos antigos abaixo não substituem os IDs publicados no PRD.

> Mini-skill (uma responsabilidade): transformar os requisitos transversais que o PRD ja capturou (OWASP / LGPD / OTel) em artefatos concretos e verificaveis dentro do `spec.md` (7 secoes) — coluna, contrato, decisao, migration ou funcao de teste. Ler no Step 4 (Generate SPEC), so quando o gate transversal do SKILL.md bate. Se nenhum gate bater, pule (economia de tokens).

# Seguranca / Privacidade / Observabilidade NO SPEC (nao no PRD)

O PRD ja capturou os requisitos transversais na entrevista (sub-skills `seguranca-owasp.md`, `privacidade-lgpd.md`, `observabilidade-otel.md` da skill `sdd-prd`). Esta sub-skill e a **contraparte no sdd-spec**: pega esses requisitos — que no PRD sao intencoes rastreaveis (Capabilities, Acceptance Criteria, notas candidatas a ADR) — e os transforma em artefatos concretos dentro do `spec.md`. Decisao e risco de seguranca ficam no `spec.md` (Secao 3 marcada como candidata a ADR; Secao 1 NFR + Secao 7 teste). O `plan.md` recebe a ordem dos SIs, ações, testes e IDs dos critérios de segurança, conforme `../templates/plan.md`; a decisão completa permanece na seção 3 da spec.

> **Regra de ouro:** no PRD, seguranca e "o que" e "por que". No SPEC, e "onde", "com que tipo/coluna/status HTTP/assercao". Nada de seguranca pode ficar como intencao: cada requisito vira coluna de tabela, contrato de endpoint, decisao com trade-off, migration ou funcao de teste nomeada.

**Quando ler:** feature-alvo com, no PRD, requisitos marcados por qualquer das tres areas — recebe input de usuario / tem authz / expoe API (OWASP); trata dado de pessoa natural (LGPD); roda como servico em producao (OTel).

---

## Mapa mestre — de onde (PRD) para onde (spec.md)

> **Origem no layout v2:** a coluna "Requisito no PRD (origem)" resolve para `docs/prd/functional/F##-<slug>.md`
> (Capabilities/Acceptance da feature) e `docs/prd/non-functional/NFR##-<slug>.md` (os transversais que a
> feature declara em `Conforms to:`). Ver a tabela "Onde vive cada bloco do PRD" no AGENTS.md (Secao 3).

Esta tabela **estende** a `mapeamento-prd-spec.md`. Aplique junto.

| Requisito no PRD (origem)                     | Area         | Secao(oes) do spec.md de destino                                     | Forma concreta que assume no spec                                                            |
| --------------------------------------------- | ------------ | -------------------------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| Nivel ASVS + modelo de ameacas                | OWASP        | 1 Technical Overview (Scope) + bloco "NFRs de Seguranca"             | Nivel-alvo declarado + lista de NFRs numerados `NFR-SEC-NN`                                  |
| Decisoes de auth / cripto / segredos / sessao | OWASP        | 3 Technical Decisions (marcada `candidato a ADR`)                    | Linha na tabela de decisoes com trade-off; marca de ADR quando estrutural (fase de decisões da sdd-design-docs) |
| Authz sempre no servidor / anti-IDOR          | OWASP        | 5 API Contracts (campo Authentication + ownership)                   | Cada endpoint declara authz e checagem de posse                                              |
| Validacao server-side / injecao               | OWASP        | 5 API Contracts (tabela Request com coluna Validation) + 3 Decisions | Regra de validacao por campo + query parametrizada como decisao                              |
| Rate limit em endpoints sensiveis             | OWASP        | 5 API Contracts (por endpoint) + bloco NFRs                          | Limite numerico + resposta 429 documentada                                                   |
| Logging sem PII/segredo + erro na fronteira   | OWASP + OTel | 3 Decisions + 7 Testing Strategy                                     | Contrato de log estruturado + teste que assere ausencia de PII                               |
| Inventario de dados pessoais/sensiveis        | LGPD         | 6 Data Model (colunas marcadas)                                      | Coluna anotada `[PII]` / `[SENSIVEL]` + finalidade + base legal                              |
| Minimizacao / retencao / descarte             | LGPD         | 6 Data Model + 3 Decisions + 7 Testing                               | Coluna de retencao + job de expurgo + teste de retencao                                      |
| Direitos do titular (art. 18)                 | LGPD         | 5 API Contracts (endpoints de direitos) + 7 Testing                  | Endpoints de acesso/correcao/eliminacao/portabilidade + testes                               |
| Consentimento (coleta/registro/revogacao)     | LGPD         | 6 Data Model (tabela de consentimento) + 5 API Contracts             | Tabela `consent` + endpoints grant/revoke                                                    |
| Sinais / backend / semconv OTel               | OTel         | 1 Overview (Scope) + 2 Architecture Impact                           | Sinais adotados + spans no diagrama de fluxo                                                 |
| Instrumentacao (endpoints, DB, filas)         | OTel         | 2 Architecture Impact + 4 Component Overview                         | Spans nos nos do Mermaid + modulo de telemetria nos arquivos                                 |
| trace_id/span_id em todo log                  | OTel         | 3 Decisions (contrato de log) + 7 Testing                            | Campos obrigatorios no log + assercao `trace_id presente`                                    |
| SLIs/SLOs + health/readiness                  | OTel         | bloco NFRs + 5 API Contracts (endpoints health) + 7 Testing          | SLO numerico + endpoints `/health` `/ready` + teste                                          |

---

## Onde criar o bloco "NFRs de Seguranca / Privacidade / Observabilidade"

O template padrao tem 7 secoes e **nao** tem uma secao dedicada a NFR. Nao invente uma 8a secao numerada. Em vez disso, **acrescente um bloco nomeado logo apos a Secao 1 (Technical Overview)**, no mesmo nivel de subtitulo que "Scope":

```markdown
## 1. Technical Overview

**What:** ...
**Why:** ...
**Scope:** ...

**Non-Functional Requirements (Security / Privacy / Observability):**

Nivel ASVS alvo: **L2** (a feature trata dado pessoal e expoe API autenticada).

| ID          | Categoria       | Requisito verificavel                                                                                      | Origem (PRD)         | Verificado por                         |
| ----------- | --------------- | ---------------------------------------------------------------------------------------------------------- | -------------------- | -------------------------------------- |
| NFR-SEC-01  | AuthZ (A01)     | Todo endpoint sob `/api/v1/documents/*` valida posse do recurso (owner == session.user) antes de responder | PRD F04 Capabilities | test_authz_*                           |
| NFR-SEC-02  | Validacao (A03) | 100% dos campos de entrada validados no servidor por schema; nenhuma query concatena string                | PRD F04 Acceptance   | test_injection_*                       |
| NFR-SEC-03  | Rate limit      | `POST /login` e `POST /documents` limitados a 10 req/min por IP; excedente -> 429                          | PRD F04 / NFR01      | test_rate_limit_*                      |
| NFR-PRIV-01 | LGPD art. 18    | Titular consegue exportar (portabilidade) e eliminar seus dados via endpoint autenticado                   | PRD F04 Acceptance   | test_lgpd_rights_*                     |
| NFR-PRIV-02 | LGPD art. 16    | Documentos sao expurgados 90 dias apos soft-delete por job agendado                                        | NFR02 (LGPD art.16)  | test_retention_*                       |
| NFR-OBS-01  | OTel            | Todo log estruturado inclui `trace_id` e `span_id`; nenhum log carrega PII                                 | NFR03                | test_log_has_trace_id, test_log_no_pii |
| NFR-OBS-02  | SLO             | Disponibilidade 99,9% mensal; p95 de `GET /documents` < 300ms                                              | NFR03                | test_health, painel/alerta             |
```

Cada `NFR-*` e **rastreavel** (origem no PRD) e **testavel** (coluna "Verificado por" aponta funcao de teste da Secao 7). Um NFR sem teste correspondente e um smell — force o par.

---

## OWASP — do PRD ao spec.md, area por area

### 1. NFRs de seguranca (Secao 1)

- Traga o **nivel ASVS** decidido no PRD e declare-o no bloco NFR. Se o PRD nao fixou, infira pela superficie: dado pessoal/sensivel ou API exposta => **L2**; sistema critico/financeiro => **L3**; interno simples => **L1**. Documente a inferencia como assumption.
- Transforme cada item do checklist OWASP do PRD que se aplica a esta feature em uma linha `NFR-SEC-NN` verificavel. Evite requisito vago: "sistema deve ser seguro" -> "senhas com bcrypt cost>=12; nenhum endpoint responde sem authz server-side".

### 2. Decisoes de arquitetura de seguranca -> Secao 3 (candidatas a ADR)

As notas "candidatas a ADR" do PRD viram **linhas concretas na tabela da Secao 3 (Technical Decisions)**, com trade-off explicito. Quando a decisao e estrutural (afeta multiplas features ou dificil de reverter), **marque a linha com `candidato a ADR — fase de decisões da sdd-design-docs`** — nao promova a ADR no `plan.md`, que organiza SIs com ações, testes e critérios. A marca preserva a rastreabilidade: o processo ADR da fase 2 de `sdd-design-docs` consome a linha e produz o ADR (formato MADR) como artefato proprio.

Exemplo de linha na Secao 3:

```markdown
| Decisao      | Abordagem escolhida                                                                                | Alternativa considerada           | Trade-off                                                                            |
| ------------ | -------------------------------------------------------------------------------------------------- | --------------------------------- | ------------------------------------------------------------------------------------ |
| Autorizacao  | RBAC + checagem de ownership no service layer, sempre server-side (nunca confiar em id do cliente) | Checagem so na UI / so no gateway | Uma consulta extra de posse por request; elimina IDOR (A01)                          |
| Sessao       | ID opaco de 32 bytes em cookie HttpOnly+Secure+SameSite=Lax, validado no DB                        | JWT stateless no cookie           | 1 lookup por request; permite revogacao imediata (logout/ban) sem lista de revogacao |
| Segredos     | Lidos de env / secret manager; `.env` no gitignore; nunca hardcode (A05)                           | Config commitada                  | Exige provisionamento de env; remove risco de vazar em VCS                           |
| Anti-injecao | Queries parametrizadas via ORM; input validado por schema antes do service (A03)                   | String interpolada                | Zero SQL dinamico concatenado                                                        |
```

Criterio para MARCAR como `candidato a ADR`: escolha de estrategia de auth (sessao opaca vs JWT), modelo de autorizacao (RBAC vs ABAC), local dos segredos (vault vs env), politica de cripto em repouso. A decisao (com trade-off) vive na Secao 3; a marca sinaliza que a `sdd-design-docs` deve materializa-la em um ADR (Contexto / Opcoes / Decisao / Consequencias). NAO escreva o ADR no `plan.md`.

### 3. Endpoints com authz e validacao -> Secao 5 (API Contracts)

Todo endpoint da Secao 5 DEVE declarar:

- **Authentication:** o esquema (ex.: `JWT Bearer`, `Session cookie`, `Public`).
- **Authorization:** o predicado de acesso — role exigida E/OU checagem de posse. Antidoto de IDOR: nao basta "estar logado", tem que "ser dono".
- **Coluna Validation** na tabela de Request: regra por campo (tipo, tamanho, enum, regex) validada no servidor.
- **Codigos de erro** cobrindo 401 (nao autenticado), 403 (autenticado sem permissao), 422 (validacao), 429 (rate limit).

Exemplo:

```markdown
### Endpoint: Get Document

- **Method:** GET
- **Path:** `/api/v1/documents/{id}`
- **Authentication:** Session cookie (obrigatorio)
- **Authorization:** `document.owner_id == session.user.id` OU `session.user.is_admin`. Falha -> 403/404 (retornar 404 para nao-dono evita enumeracao — documentar a escolha)

**Request (path + query):**

| Field | Type   | Required | Validation     | Description    |
| ----- | ------ | -------- | -------------- | -------------- |
| `id`  | `uuid` | Yes      | UUID v4 valido | Documento alvo |

**Error Codes:**

| Code                  | HTTP Status | Description                                     |
| --------------------- | ----------- | ----------------------------------------------- |
| `DOC_UNAUTHENTICATED` | 401         | Sem sessao valida                               |
| `DOC_FORBIDDEN`       | 403         | Sessao valida, sem posse/role                   |
| `DOC_NOT_FOUND`       | 404         | Documento inexistente (ou ocultado de nao-dono) |
| `DOC_RATE_LIMITED`    | 429         | Excedeu 60 req/min                              |
```

### 4. Rate limiting

No PRD e "endpoints sensiveis com anti-automacao". No spec vira **numero + resposta**: por endpoint sensivel (login, signup, criacao de recurso caro), declare o limite (ex.: `10 req/min por IP`), a janela, e o `429` na tabela de erros. Registre a estrategia (token bucket, sliding window, lib) como linha na Secao 3.

### 5. Landing explicito de A06, A10 e politica de credenciais

- **A06 — Vulnerable and Outdated Components (SCA / scan de dependencias):** vira um **NFR** no bloco da Secao 1 (ex.: `NFR-SEC-04 | A06 | Nenhuma dependencia com CVE critico/alto conhecido em producao; lockfile fixado`) + uma **nota de job de CI na Secao 7**: o pipeline roda um scanner de dependencias (SCA) que falha o build ao encontrar CVE acima do limiar. A config do scanner e artefato de ops referenciado; o spec so fixa o requisito e o gate no CI.
- **A10 — SSRF (fetch de URL fornecida pelo usuario):** so aplica quando a feature busca uma URL vinda do usuario (webhook, import por URL, preview de link, avatar por URL). Vira uma **decisao na Secao 3** (ex.: allowlist de hosts/esquemas, bloqueio de IPs privados/link-local/metadata `169.254.169.254`, sem seguir redirects para rede interna; trade-off documentado) + **validacao de input do endpoint na Secao 5** (coluna Validation do campo de URL: esquema `https` apenas, host na allowlist, resolve para IP publico) e erro dedicado (ex.: `URL_BLOCKED` 400/422). Se a feature nao faz fetch de URL do usuario, pule A10.
- **Politica de credenciais (senha / recuperacao / bloqueio):** vira **NFR na Secao 1** (ex.: `NFR-SEC-05 | A07 | Senha com hash bcrypt cost>=12; minimo 8 chars; bloqueio temporario apos N tentativas; token de recuperacao de uso unico e expiravel`) + **endpoints na Secao 5** para o ciclo de credencial: `POST /auth/login`, `POST /auth/password/forgot`, `POST /auth/password/reset`, e o mecanismo de lockout refletido nos error codes (ex.: `423 Locked` ou `429` apos N falhas). O token de recuperacao (uso unico, expiravel, invalidado apos uso) e um contrato do endpoint de reset.

---

## LGPD — do PRD ao spec.md

### 1. Data model com campos pessoais/sensiveis marcados -> Secao 6

A tabela "campo | pessoal? | sensivel? | finalidade | base legal | retencao" do PRD vira **anotacao direta nas colunas da Secao 6 (Data Model)**. Estenda a tabela de colunas com a marcacao LGPD e adicione uma tabela de classificacao logo abaixo:

```markdown
### Table: `user`

| Column              | Type           | Nullable | Default             | Description                                                      |
| ------------------- | -------------- | -------- | ------------------- | ---------------------------------------------------------------- |
| `id`                | `uuid`         | No       | `gen_random_uuid()` | PK                                                               |
| `email`             | `varchar(255)` | No       | -                   | **[PII]** identificador de login                                 |
| `full_name`         | `varchar(120)` | No       | -                   | **[PII]** nome do titular                                        |
| `cpf`               | `varchar(11)`  | Yes      | -                   | **[PII]** documento; armazenado cifrado (AES-GCM)                |
| `health_note`       | `text`         | Yes      | -                   | **[SENSIVEL art.5-II]** dado de saude; cifrado + acesso auditado |
| `consent_marketing` | `boolean`      | No       | `false`             | base legal = consentimento (art. 7-I)                            |
| `deleted_at`        | `timestamptz`  | Yes      | -                   | soft-delete; expurgo em D+90                                     |

**Classificacao LGPD (art. 5 / 7 / 15-16):**

| Coluna              | Pessoal? | Sensivel? | Finalidade                | Base legal                     | Retencao                |
| ------------------- | -------- | --------- | ------------------------- | ------------------------------ | ----------------------- |
| `email`             | Sim      | Nao       | autenticacao/contato      | execucao de contrato (art.7-V) | enquanto conta ativa    |
| `cpf`               | Sim      | Nao       | emissao fiscal            | obrigacao legal (art.7-II)     | 5 anos apos ultima nota |
| `health_note`       | Sim      | Sim       | recurso de acessibilidade | consentimento (art.11-I)       | ate revogacao           |
| `consent_marketing` | Sim      | Nao       | prova de consentimento    | legitimo interesse (art.7-IX)  | 5 anos                  |
```

Regras concretas que o spec deve fixar (nao deixar como intencao):

- **Minimizacao (art. 6-III):** todo campo pessoal precisa de finalidade na tabela. Campo sem finalidade -> proposta de remocao, registrada em Assumptions.
- **Dado sensivel (art. 5-II):** exige cifra em repouso (coluna com nota `cifrado`) e, quando o PRD pediu, auditoria de acesso (tabela `access_log` na Secao 6).
- **Cifra:** decida o algoritmo/estrategia na Secao 3 (ex.: AES-256-GCM a nivel de aplicacao vs TDE do banco) com trade-off.

### 2. Direitos do titular (art. 18) -> Secao 5 (endpoints) + Secao 7 (testes)

As user stories de direitos do titular do PRD viram **endpoints reais** na Secao 5:

```markdown
| Direito (art. 18)               | Endpoint                   | Metodo | AuthZ                              |
| ------------------------------- | -------------------------- | ------ | ---------------------------------- |
| Acesso / confirmacao (II)       | `/api/v1/me/data`          | GET    | dono da conta                      |
| Correcao (III)                  | `/api/v1/me/data`          | PATCH  | dono                               |
| Portabilidade (V)               | `/api/v1/me/export`        | POST   | dono; devolve JSON assinado        |
| Eliminacao (VI)                 | `/api/v1/me`               | DELETE | dono; dispara expurgo/anonimizacao |
| Revogacao de consentimento (IX) | `/api/v1/me/consents/{id}` | DELETE | dono                               |
```

### 3. Consentimento e retencao -> Secao 6 + Secao 3

- **Consentimento:** tabela `consent` (`id`, `user_id [PII]`, `purpose`, `granted_at`, `revoked_at`, `source_ip [PII]`) para registrar e revogar (art. 8). Endpoints grant/revoke na Secao 5.
- **Retencao/descarte (art. 15/16):** coluna de retencao no data model + **decisao de mecanismo** na Secao 3 (job agendado que anonimiza/deleta ao vencer o prazo) + teste na Secao 7. Anonimizacao (nao delecao) quando ha necessidade estatistica.
- **Log sem PII:** cruza com OTel — o contrato de log estruturado deve excluir campos `[PII]`/`[SENSIVEL]`; a Secao 7 tera um teste que falha se PII aparecer no log.

### 4. Dados de crianca/adolescente (art. 14) -> coluna + endpoint + teste, QUANDO aplica

So aplica se a feature trata dados de menores. Nesse caso o requisito do PRD vira concreto:

- **Data Model (Secao 6):** flag `is_minor` / faixa etaria + consentimento parental (`parental_consent_at`, `guardian_id [PII]`), base legal art. 14.
- **API Contracts (Secao 5):** age-gate no cadastro (data de nascimento com validacao) + fluxo de coleta de consentimento parental antes de ativar a conta do menor.
- **Testing (Secao 7):** `test_minor_requires_parental_consent` (conta de menor nao ativa sem consentimento do responsavel).

Se a feature nao trata menores, declare "art. 14 nao se aplica" numa Assumption e pule.

### 5. Governanca LGPD que NAO desce para o spec (fica no PRD)

Alguns itens do PRD sao **governanca organizacional**, nao artefato de codigo — nao viram coluna, endpoint nem teste. Declare-os explicitamente **fora do escopo do spec** numa linha de Assumptions com o artigo citado, para nao ficarem orfaos:

- **Encarregado/DPO (art. 41):** papel organizacional; fica no PRD.
- **Registro das operacoes de tratamento / ROPA (art. 37):** documento de conformidade; fica no PRD/compliance.
- **Plano de resposta a incidente (art. 48):** runbook de ops; referenciado no PRD.
- **Transferencia internacional / operadores (art. 33):** quando o dado sai do BR ou vai para um sub-operador, registre **uma nota no Data Model (Secao 6)** marcando o campo/tabela que cruza fronteira e a salvaguarda (clausula-padrao, pais adequado) + **uma decisao na Secao 3** se muda a arquitetura (regiao do bucket/DB). O contrato juridico em si fica no PRD/compliance.

Regra: item de governanca que nao gera artefato -> declarado fora do escopo do spec (Assumption), com artigo citado.

---

## OTel — do PRD ao spec.md

### 1. Sinais e instrumentacao -> Secao 1 (Scope) + Secao 2 (Architecture Impact)

- Declare no Scope da Secao 1 os sinais adotados (traces / metrics / logs) e o backend/coletor (OTel Collector, vendor). Resource attributes obrigatorios: `service.name`, `service.version`, `deployment.environment`.
- No **diagrama Mermaid da Secao 2**, marque os nos que emitem span. Cada dependencia instrumentada (DB, cache, API externa, fila) vira um no com anotacao de span:

```mermaid
graph TD
    Req["POST /api/v1/documents (span: http.server)"] --> Svc["DocumentService (span: create_document)"]
    Svc --> DB["Postgres INSERT (span: db.query)"]
    Svc --> Queue["Enqueue processing (span: publish)"]
    Queue --> Worker["Worker consume (span propagado via W3C traceparent)"]
```

- Na Secao 4 (Component Overview), inclua o modulo de telemetria (ex.: `app/_lib/telemetry.py` — inicializa tracer/meter, injeta `trace_id` no logger) como arquivo New.

### 2. Correlacao trace_id em logs -> Secao 3 (contrato de log) + Secao 7 (assercao)

Fixe o **contrato de structured logging** como decisao na Secao 3:

```markdown
| Decisao    | Abordagem escolhida                                                                                                                                   | Alternativa        | Trade-off                                                      |
| ---------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------ | -------------------------------------------------------------- |
| Logging    | JSON estruturado; todo registro carrega `timestamp`, `level`, `message`, `trace_id`, `span_id`, `service.name`. Campos [PII]/[SENSIVEL] NUNCA logados | Log de texto livre | Parsing e correlacao triviais no backend; disciplina de campos |
| Propagacao | W3C Trace Context (`traceparent`) entre HTTP e workers async                                                                                          | Sem propagacao     | Trace ponta a ponta atravessa filas                            |
```

### 3. SLIs/SLOs e health -> bloco NFR + Secao 5 + Secao 7

- SLIs/SLOs do PRD viram linhas `NFR-OBS-*` com numero (p95 < 300ms, erro < 0,1%, disponibilidade 99,9%) + janela + alerta/error budget.
- **Metricas de negocio do PRD -> instrumento OTel nomeado:** cada metrica de negocio capturada no PRD (ex.: documentos processados, tokens consumidos, conversoes) vira um instrumento declarado na Secao 4 (Component Overview) e no modulo de telemetria — `Counter`/`Histogram`/`UpDownCounter` com nome, unidade e atributos (ex.: `documents.processed` counter, unit `{document}`, attrs `status`, `tenant`). O ponto de emissao entra na Secao 2/4; o alvo/limiar de negocio, se houver, vira linha `NFR-OBS-*`.
- **Error budget e alertas -> artefato de ops, referenciado (nao inventado no plan):** o error budget deriva do SLO (`budget = 1 - SLO`; SLO 99,9% -> 0,1%/mes) e entra como nota na linha `NFR-OBS` do SLO. A regra de alerta (burn-rate/threshold) e artefato de observabilidade de ops: referencie-a por nome no bloco NFR da Secao 1 (ex.: "alerta `slo-burn-fast` dispara a 2% de budget em 1h") sem criar secao no `plan.md`. O `plan.md` so recebe o step "configurar alerta X", nunca a config em si.
- Endpoints de saude entram na Secao 5:

```markdown
| Endpoint             | Metodo | Auth   | Verifica                                          |
| -------------------- | ------ | ------ | ------------------------------------------------- |
| `/health` (liveness) | GET    | Public | processo vivo; retorna 200 sem tocar dependencias |
| `/ready` (readiness) | GET    | Public | conexao com DB e fila OK; 503 se dependencia fora |
```

---

## Testing Strategy — Secao 7 (o coracao acionavel)

Todo NFR do bloco da Secao 1 precisa aparecer aqui como **funcao de teste nomeada**. A Secao 7 lista arquivos de teste + tabela de funcoes; adicione uma trilha de seguranca/privacidade/observabilidade (estilo/framework alinhados ao guideline `pytest` ou equivalente da stack).

```markdown
**Test File Structure (trilha transversal):**

| Test File                             | Test Type   | Target                    | Coverage Goal                  |
| ------------------------------------- | ----------- | ------------------------- | ------------------------------ |
| `tests/security/test_authz.py`        | Integration | authz por endpoint (IDOR) | 100% dos endpoints protegidos  |
| `tests/security/test_injection.py`    | Integration | validacao/injecao         | payloads maliciosos rejeitados |
| `tests/security/test_rate_limit.py`   | Integration | limitador                 | 429 apos limite                |
| `tests/privacy/test_lgpd_rights.py`   | Integration | direitos do titular       | acesso/export/delete           |
| `tests/privacy/test_retention.py`     | Integration | job de expurgo            | dado sumindo em D+prazo        |
| `tests/observability/test_logging.py` | Unit        | contrato de log           | trace_id presente, PII ausente |
| `tests/observability/test_health.py`  | Integration | health/readiness          | 200/503 corretos               |

**Funcoes (exemplos por area):**

| Test Function                                     | Descricao                     | Assercoes                                                      |
| ------------------------------------------------- | ----------------------------- | -------------------------------------------------------------- |
| `test_authz_non_owner_gets_403_or_404`            | usuario A tenta ler doc de B  | status 403/404; corpo nao vaza dados de B                      |
| `test_authz_missing_session_gets_401`             | request sem cookie            | 401                                                            |
| `test_injection_sql_payload_is_rejected`          | `id="1 OR 1=1"`               | 422; nenhuma linha extra retornada; query parametrizada        |
| `test_rate_limit_blocks_after_threshold`          | 11 logins em 1 min            | 11a -> 429; header Retry-After                                 |
| `test_lgpd_export_returns_all_user_data`          | titular chama export          | JSON contem todos os campos [PII] do titular e so dele         |
| `test_lgpd_delete_removes_or_anonymizes`          | titular deleta conta          | dados pessoais anonimizados/removidos; refs quebradas tratadas |
| `test_retention_job_purges_expired`               | avanca relogio +91d           | registro soft-deletado e expurgado                             |
| `test_log_line_contains_trace_id`                 | executa endpoint, captura log | cada linha JSON tem `trace_id` e `span_id` nao vazios          |
| `test_log_never_contains_pii`                     | dispara fluxo com CPF/email   | nenhum log contem valor de campo [PII]/[SENSIVEL]              |
| `test_health_returns_200_and_ready_reflects_deps` | derruba DB fake               | `/health`=200; `/ready`=503                                    |
```

**Rastreabilidade obrigatoria:** feche a Secao 7 com a tabela `NFR-* -> funcao de teste`, espelhando a coluna "Verificado por" do bloco NFR. Todo `NFR-SEC/PRIV/OBS` sem teste e um gap que bloqueia o spec.

---

## Handoff — para ONDE vao decisoes e riscos de seguranca

> O `plan.md` segue o template de Dependências e Passos de implementação. Cada SI liga ações e testes aos critérios de origem; decisões completas e análise de riscos permanecem na spec, sem criar seção ADR no plano.

Por isso, decisoes e riscos de seguranca sao roteados para o `spec.md`:

- **Decisoes estruturais de seguranca** (auth, cripto, segredos, retencao/anonimizacao, modelo de autorizacao) -> **Secao 3 (Technical Decisions)**, cada uma como linha com trade-off explicito e **marcada `candidato a ADR — fase de decisões da sdd-design-docs`**. O ADR em si NAO e escrito aqui: o processo ADR da fase 2 de `sdd-design-docs` consome as linhas marcadas e produz o ADR como artefato proprio.
- **Riscos de seguranca** (IDOR, vazamento de PII em log, ausencia de rate limit, expurgo que nao roda) -> **nao viram "tabela de Riscos"**. Cada risco vira:
  - um **NFR verificavel** no bloco NFR da **Secao 1** (ex.: `NFR-SEC-01` cobre IDOR; `NFR-OBS-01` cobre PII em log); e
  - um **caso de teste de seguranca** na **Secao 7 (Testing Strategy)** que falha se o risco se materializar (ex.: `test_authz_non_owner_gets_403_or_404`, `test_log_never_contains_pii`, `test_rate_limit_blocks_after_threshold`, `test_retention_job_purges_expired`).
    O par NFR (Secao 1) + teste (Secao 7) e o que torna o risco gerenciado e verificavel.
- **SIs no `plan.md`:** ordem, ações, testes e critérios rastreáveis. Instrumentação ou retenção entram somente quando exigidas pelo PRD, com gate e etapa consumidora identificados; não adicione controles ou requisitos por força de exemplos.

---

## Checklist de saida (rodar antes de salvar o spec.md)

- [ ] Nivel ASVS declarado no bloco NFR da Secao 1
- [ ] Cada requisito OWASP/LGPD/OTel aplicavel do PRD virou uma linha `NFR-*` verificavel
- [ ] Toda decisao candidata a ADR do PRD esta na Secao 3 com trade-off (e marcada `candidato a ADR — fase de decisões da sdd-design-docs` se estrutural; NAO escrita no plan.md)
- [ ] Nenhum risco de seguranca virou "tabela de Riscos" no plan.md (inexistente): cada risco esta como NFR na Secao 1 + caso de teste na Secao 7
- [ ] Todo endpoint da Secao 5 declara Authentication + Authorization (posse/role) e erros 401/403/422/429
- [ ] Toda tabela de Request tem coluna Validation server-side por campo
- [ ] Rate limit com numero + janela + resposta 429 nos endpoints sensiveis
- [ ] Data Model (Secao 6) tem colunas [PII]/[SENSIVEL] marcadas + tabela de classificacao (finalidade/base legal/retencao)
- [ ] Endpoints de direitos do titular (art. 18) na Secao 5, quando LGPD aplica
- [ ] Tabela(s) de consentimento e/ou auditoria na Secao 6, quando aplicavel
- [ ] Mecanismo de retencao/descarte/anonimizacao decidido (Secao 3) + testado (Secao 7)
- [ ] Contrato de log estruturado (trace_id/span_id, sem PII) na Secao 3
- [ ] Spans marcados no Mermaid (Secao 2) + modulo de telemetria na Secao 4
- [ ] SLIs/SLOs numericos no bloco NFR + endpoints /health e /ready na Secao 5
- [ ] Secao 7 tem testes de authz, injection, rate limit, direitos do titular, retencao, trace_id-no-log, no-PII-no-log, health
- [ ] Tabela final de rastreabilidade `NFR-* -> funcao de teste` fechando a Secao 7
- [ ] Nenhum requisito de seguranca restou como intencao (todo item e coluna/contrato/decisao/migration/teste)

**Fontes:** OWASP Top 10 (2021), Proactive Controls, ASVS · Lei 13.709/2018 (LGPD), gov.br/anpd · opentelemetry.io (semantic conventions, logs). Espelho da entrevista do PRD nas sub-skills `seguranca-owasp.md`, `privacidade-lgpd.md`, `observabilidade-otel.md` da skill `sdd-prd`.
