# Paginacao, filtragem, ordenacao e sparse fieldsets

> Referência desta guideline: desenhar o contrato de endpoints de **colecao** (lista). Leia so quando o endpoint retorna lista. Endpoint de recurso unico nao precisa disto.

## Paginacao: offset vs cursor

### Offset (simples)

```text
GET /api/v1/users?page=2&per_page=20
# SELECT ... ORDER BY created_at DESC LIMIT 20 OFFSET 20
```

- **Pros:** facil; permite "pular para a pagina N".
- **Cons:** lento em offset grande (`OFFSET 100000`); inconsistente com insercoes concorrentes.

### Cursor (escalavel)

```text
GET /api/v1/users?cursor=eyJpZCI6MTIzfQ&limit=20
# SELECT ... WHERE id > :cursor_id ORDER BY id ASC LIMIT 21   (1 extra p/ saber has_next)
```

```json
{ "data": [], "meta": { "has_next": true, "next_cursor": "eyJpZCI6MTQzfQ" } }
```

- **Pros:** performance constante independentemente da posicao; estavel com insercoes concorrentes.
- **Cons:** nao pula para pagina arbitraria; cursor e opaco.

### Qual usar

| Caso                                    | Paginacao                      |
| --------------------------------------- | ------------------------------ |
| Admin/dashboard, dataset pequeno (<10K) | Offset                         |
| Infinite scroll, feed, dataset grande   | Cursor                         |
| API publica                             | Cursor (default) + offset opc  |
| Resultado de busca                      | Offset (usuario espera pagina) |

Regra: **cursor por padrao** em dados grandes/publicos; offset em admin/pequeno. Documentar qual no contrato.

## Filtragem

```text
# igualdade simples
GET /api/v1/orders?status=active&customer_id=abc-123

# operadores de comparacao (notacao de colchete)
GET /api/v1/products?price[gte]=10&price[lte]=100
GET /api/v1/orders?created_at[after]=2026-01-01

# multiplos valores (virgula)
GET /api/v1/products?category=electronics,clothing

# campo aninhado (ponto)
GET /api/v1/orders?customer.country=US
```

## Ordenacao

```text
GET /api/v1/products?sort=-created_at            # prefixo - = desc
GET /api/v1/products?sort=-featured,price,-created_at   # multi-campo
```

## Busca full-text e sparse fieldsets

```text
GET /api/v1/products?q=wireless+headphones       # busca geral
GET /api/v1/users?email=alice                    # busca por campo

# sparse fieldsets (reduz payload)
GET /api/v1/users?fields=id,name,email
GET /api/v1/orders?fields=id,total,status&include=customer.name
```

## No contrato (Secao 5) e no contract-writer

- Documentar no contrato **quais** filtros/sort/campos o endpoint suporta (nao "aceita qualquer coisa"): vira parte da tabela Request (query params).
- Cada comportamento de colecao verificavel (pagina retorna N, `has_next` correto, filtro aplica, sort ordena) pode virar item `API-<CAP>-NN` no `contract-writer`.
- Nao suportar filtro/sort arbitrario sem declarar — superficie nao declarada e superficie nao verificavel.

## Fronteira contrato vs codigo

O **contrato de query params** (nomes, operadores aceitos, envelope de paginacao) segue esta guideline. A
**implementacao** (parse de query, aplicacao no ORM, construcao do cursor) sai de `guidelines/fastapi`.
Aqui, nenhum codigo de impl — apenas a forma do contrato.
