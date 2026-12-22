> Use `../templates/spec.md` como estrutura obrigatória e mantenha as sete seções. Exemplos de títulos e critérios históricos neste guia servem para entender o conteúdo de cada seção. Para novas specs, use títulos e IDs do template atual, mantenha a matriz de teste e registre justificativa explícita quando uma dimensão não se aplicar.

> Mini-skill (uma responsabilidade): definir as 7 secoes do `spec.md` (o FDD por feature). Reference de detalhe do Step 4.1. Regra geral: a spec descreve estrutura, contratos e testes — **nunca codigo real de aplicacao**. Repetir requisito de produto do PRD e proibido. O mapeamento PRD -> SPEC vive em `mapeamento-prd-spec.md`. As specs TRANSVERSAIS (matriz de autorizacao, catalogo de erros de dominio, events/messages) vivem em `specs-transversais.md` — nao criar 8a secao numerada para elas; entram como blocos transversais nomeados apos a Secao 1 ou ancorados a Secao 5/6.

# spec.md — Frontmatter e as 7 secoes

### Frontmatter Obrigatorio

Todo `spec.md` inicia com frontmatter YAML declarando a feature e o modo de cerimonia (conforme herdado do PRD ou calibrado pela complexidade):

```yaml
---
feature: F##
ceremony: lean # ou 'full' (full exige contract.md e avaliacao independente pelo evaluator)
---
```

### 1. Technical Overview

- **What:** o que sera implementado.
- **Why:** motivacao tecnica (nao business).
- **Scope:** incluido vs excluido.
- (Se a feature tem requisitos transversais, o bloco **NFRs de Seguranca/Privacidade/Observabilidade** entra logo apos esta secao — ver `seguranca-no-spec.md`. Nao criar 8a secao numerada.)

### 2. Architecture Impact

- Lista de componentes afetados com **file paths** + **diagrama Mermaid** (componentes e fluxo de dados). Para fluxos nao-triviais, use a guideline `diagram-generation`.
- **Regra de aspas no Mermaid (obrigatoria):** envolver o label em aspas duplas quando contiver `/ \ ( ) [ ] { } |` ou `"`. Ex. errado `A[/login page]` (a `/` inicial abre um trapezio que nunca fecha); certo `A["/login page"]`. Errado `B[src/app/page.tsx (RSC)]`; certo `B["src/app/page.tsx (RSC)"]`. Identificadores ASCII simples podem ficar sem aspas: `[SiteHeader]`, `[Hero]`, `[Database]`. Regra de bolso: se o label tem path, anotacao de tipo, parentese ou pontuacao alem de espacos/hifens, coloque aspas.

**Patterns de diagrama:**

Frontend-only:

```mermaid
graph TD
    A[User] --> B[Component]
    B --> C[State Management]
    C --> D[UI Update]
```

Fullstack:

```mermaid
graph TD
    A[User] --> B[Frontend]
    B --> C[API Client]
    C --> D[API Endpoint]
    D --> E[Service Layer]
    E --> F[Database]
```

Com servicos externos:

```mermaid
graph TD
    A[User] --> B[Frontend]
    B --> C[Backend API]
    C --> D[Service Layer]
    D --> E[Database]
    D --> F[External API]
```

### 3. Technical Decisions

Tabela: `Decision | Chosen Approach | Alternative Considered | Trade-off`.

- **Marca de ADR:** toda decisao estrutural (dificil de reverter ou que afeta multiplas features — ex.: estrategia de auth, modelo de autorizacao, local de segredos, cripto em repouso, particionamento de dados) recebe a marca `candidato a ADR — fase de decisões da sdd-design-docs`. O ADR NAO e escrito aqui: o processo ADR da fase 2 de `sdd-design-docs` consome as linhas marcadas e produz o ADR (formato MADR: Contexto / Opcoes / Decisao / Consequencias) como artefato proprio. A marca preserva a rastreabilidade.

### 4. Component Overview

Tabelas por camada:

- Frontend/Backend: `File Path | New/Modified | Purpose | Key Responsibilities`.
- Database: `Migration File | Tables Affected | Operation | Notes`.

Alinhe a colocacao de cada componente (camada, pasta, nome) ao padrao observado no Step 1.3 e ao guideline pertinente (`clean-arch`, `ddd-tatico`, `fastapi`, `react`) — sem colar snippets.

### 5. API Contracts

Para contratos de API aplicáveis, consulte `.harness/guidelines/api-design/GUIDELINE.md` e suas referências pertinentes. Ela é uma guideline de contrato, não uma skill separada.


Por endpoint: Method, Path, Authentication (e Authorization quando ha authz). Use a guideline `.harness/guidelines/api-design/GUIDELINE.md` para o contrato detalhado. `sdd-design-docs` fornece fronteiras arquiteturais; o processo interno `contract-writer.md` prepara itens de verificação, sem gerar OpenAPI automaticamente.

- Tabela de **Request**: `Field | Type | Required | Validation | Description` + JSON de request.
- Tabela de **Response**: `Field | Type | Description` + JSON de response.
- Tabela de **Error codes**: `Code | HTTP Status | Description`.

**Exemplo completo — Endpoint: Record Token Usage**

- **Method:** POST
- **Path:** `/api/v1/analytics/token-usage`
- **Authentication:** JWT Bearer

**Request:**

| Field          | Type      | Required | Validation                   | Description       |
| -------------- | --------- | -------- | ---------------------------- | ----------------- |
| `resource_id`  | `uuid`    | Yes      | valid UUID                   | Reference to item |
| `service`      | `string`  | Yes      | enum: provider_a, provider_b | AI provider       |
| `tokens_input` | `integer` | Yes      | min: 0                       | Input tokens      |

**Request Example:**

```json
{
  "resource_id": "550e8400-e29b-41d4-a716-446655440000",
  "service": "provider_a",
  "tokens_input": 1500
}
```

**Response (Success - 201):**

| Field               | Type      | Description           |
| ------------------- | --------- | --------------------- |
| `status`            | `string`  | Always "success"      |
| `data.id`           | `uuid`    | Created record ID     |
| `data.resource_id`  | `uuid`    | Item reference        |
| `data.tokens_total` | `integer` | Computed total tokens |
| `data.cost_usd`     | `decimal` | Calculated cost       |

**Response Example:**

```json
{
  "status": "success",
  "data": {
    "id": "660e8400-e29b-41d4-a716-446655440001",
    "resource_id": "550e8400-e29b-41d4-a716-446655440000",
    "service": "provider_a",
    "tokens_input": 1500,
    "tokens_total": 1500,
    "cost_usd": 0.0045
  }
}
```

**Error Codes:**

| Code       | HTTP Status | Description              |
| ---------- | ----------- | ------------------------ |
| `TOKEN001` | 400         | Invalid service provider |
| `TOKEN002` | 404         | Resource not found       |

### 6. Data Model

Por tabela:

- Colunas: `Column | Type | Nullable | Default | Description`.
- **Indexes:** `Index Name | Columns | Type | Purpose`.
- **Constraints:** `Constraint | Type | Definition | Purpose`.
- **Cross-Database Notes:** uuid com GUID helper p/ Postgres/SQLite; `decimal(10,4)` em vez de `money`; `varchar(N)` enum em vez de ENUM nativo no SQLite; `timestamptz` com fallback `datetime`.

**Exemplo completo:**

**Table: `table_name`**

| Column  | Type           | Nullable | Default             | Description |
| ------- | -------------- | -------- | ------------------- | ----------- |
| `id`    | `uuid`         | No       | `gen_random_uuid()` | Primary key |
| `field` | `varchar(255)` | No       | -                   | Description |

**Indexes:**

| Index Name       | Columns | Type  | Purpose            |
| ---------------- | ------- | ----- | ------------------ |
| `ix_table_field` | `field` | btree | Query optimization |

**Constraints:**

| Constraint     | Type        | Definition                    | Purpose               |
| -------------- | ----------- | ----------------------------- | --------------------- |
| `pk_table`     | PRIMARY KEY | `id`                          | Unique identifier     |
| `fk_table_ref` | FOREIGN KEY | `ref_id REFERENCES other(id)` | Referential integrity |

**Migration Example:**

```sql
CREATE TABLE table_name (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    field VARCHAR(255) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX ix_table_field ON table_name(field);
```

### 7. Testing Strategy

- Estrutura de arquivos de teste: `Test File | Test Type | Target | Coverage Goal`.
- Por arquivo, lista de funcoes: `Test Function | Description | Assertions`.
- Estilo/framework alinhados ao padrao do codebase e ao guideline `pytest` (ou equivalente da stack).
- **Testes acoplados aos Implementation Steps:** cada teste desta secao rastreia para o `SI<fase>.<inc>` que o produz no `plan.md` (ver `plan-md.md`). O guia de testes (carregado como skill no Bloco 1) decide o shape (unidade/integracao/e2e). Todo criterio de aceite do PRD/NFR e toda entrada do catalogo de erros de dominio (sad path) tem 1 funcao de teste aqui.
- **Cerimonia `lean`:** os criterios de aceite tecnicos ficam EMBUTIDOS nesta secao (sem contract.md apartado); `sdd-implement` executa seus checks e entrega a `sdd-evaluate` em sessão independente do construtor. **Cerimonia `full`:** esta secao alimenta o `contract.md` (via contract-writer) que o `evaluator` independente consome. Ver `cerimonia-lean-full.md`.

## Content Guidelines (SPEC)

- **DO:** paths completos com responsabilidades; exemplos JSON detalhados; tipos/validacoes/error codes; schemas completos com indices/constraints; exemplos de migration SQL; nomes/funcoes de teste especificos; Mermaid para arquitetura; trade-offs nas decisoes; marca `candidato a ADR` no estrutural; referenciar padroes existentes ("Follow X pattern from feature Y / guideline Z").
- **DON'T:** codigo real de aplicacao; instrucoes passo-a-passo; repetir requisitos do PRD; time estimates; user stories/justificativa de negocio.
