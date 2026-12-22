# Formato de resposta e de erro

> Referência desta guideline: padronizar o payload de sucesso e de erro do contrato. Leia ao preencher as tabelas Response / Error da Secao 5. Consistencia > preferencia pessoal: siga o envelope ja usado no projeto.

## Resposta de sucesso (envelope `data`)

Recurso unico:

```json
{
  "data": {
    "id": "abc-123",
    "email": "alice@example.com",
    "name": "Alice",
    "created_at": "2026-01-15T10:30:00Z"
  }
}
```

Colecao (com paginacao — ver `paginacao-filtragem.md`):

```json
{
  "data": [
    { "id": "abc-123", "name": "Alice" },
    { "id": "def-456", "name": "Bob" }
  ],
  "meta": { "total": 142, "page": 1, "per_page": 20, "total_pages": 8 },
  "links": {
    "self": "/api/v1/users?page=1&per_page=20",
    "next": "/api/v1/users?page=2&per_page=20",
    "last": "/api/v1/users?page=8&per_page=20"
  }
}
```

## Resposta de erro (codigo + mensagem + detalhe por campo)

```json
{
  "error": {
    "code": "validation_error",
    "message": "Request validation failed",
    "details": [
      {
        "field": "email",
        "message": "Must be a valid email address",
        "code": "invalid_format"
      },
      {
        "field": "age",
        "message": "Must be between 0 and 150",
        "code": "out_of_range"
      }
    ]
  }
}
```

- `code`: string estavel, legivel por maquina (`validation_error`, `not_found`, `rate_limit_exceeded`) — o cliente ramifica por ela, nao pela `message`.
- `message`: legivel por humano; pode mudar sem quebrar cliente.
- `details`: lista por campo em erro de validacao (`field`, `message`, `code`).
- **Nunca** vazar stack trace, erro de SQL ou detalhe interno no corpo.

## Dois envelopes (escolher 1 e manter)

- **A — com wrapper `data`** (recomendado para API publica/parceiro): sucesso em `{ data, meta?, links? }`, erro em `{ error }`. Previsivel, extensivel.
- **B — flat** (comum em API interna): sucesso retorna o recurso direto; erro retorna `{ error }`. Distingue pelo status HTTP.

Regra: escolher um por API e **ser consistente** — nunca misturar. Novo endpoint segue o envelope dos existentes.

## Tabelas da Secao 5 (o formato do spec)

O contrato da Secao 5 materializa isto em tabelas (o primitivo que o `sdd-spec` ja traz):

- **Request:** `Field | Type | Required | Validation | Description` + exemplo JSON.
- **Response (Success - <status>):** `Field | Type | Description` + exemplo JSON.
- **Error Codes:** `Code | HTTP Status | Description` (ex.: `AUTH001 | 400 | Invalid service provider`).

Esta referência define **como** esses campos devem se comportar (envelope, codes estaveis, detalhe por campo); as tabelas sao onde isso vira contrato verificavel — e cada linha de Error Codes vira um item `API-<CAP>-NN` no `contract-writer`.

## Fronteira contrato vs codigo

O **formato** do envelope segue esta guideline; o **serializer/schema** que produz esse formato (modelos Pydantic
de response, exception handlers) vem de `guidelines/fastapi`; os **tipos do client** que consomem o envelope
vem de `guidelines/typescript`. Aqui, nenhum codigo de impl.
