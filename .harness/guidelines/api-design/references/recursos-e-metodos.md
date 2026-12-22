# Recursos, metodos e status codes

> Referência desta guideline: nomear recurso/URL, escolher o metodo HTTP certo e o status code semantico. Leia ao desenhar a linha do endpoint na Secao 5. So convencoes de contrato; codigo de impl vive nos guidelines de stack (`guidelines/fastapi`, `guidelines/typescript`).

## Naming de recurso / URL

Recurso e **substantivo, plural, minusculo, kebab-case**. Hierarquia por sub-recurso quando ha posse/relacao.

```text
GET    /api/v1/users
GET    /api/v1/users/:id
POST   /api/v1/users
PUT    /api/v1/users/:id
PATCH  /api/v1/users/:id
DELETE /api/v1/users/:id

# sub-recurso (posse/relacao)
GET    /api/v1/users/:id/orders
POST   /api/v1/users/:id/orders

# acao que NAO mapeia CRUD -> verbo, com parcimonia
POST   /api/v1/orders/:id/cancel
POST   /api/v1/auth/login
POST   /api/v1/auth/refresh
```

Certo vs errado:

```text
# BOM
/api/v1/team-members            # kebab-case multi-palavra
/api/v1/orders?status=active    # filtro em query param
/api/v1/users/123/orders        # aninhado por posse

# RUIM
/api/v1/getUsers                # verbo na URL
/api/v1/user                    # singular (use plural)
/api/v1/team_members            # snake_case na URL
/api/v1/users/123/getOrders     # verbo no aninhado
```

Regra: verbo em URL so para acoes fora do CRUD (`/cancel`, `/login`, `/refresh`). O resto e substantivo + metodo HTTP.

## Semantica de metodo

| Metodo | Idempotente | Safe | Usar para                     |
| ------ | ----------- | ---- | ----------------------------- |
| GET    | Sim         | Sim  | Ler recurso(s)                |
| POST   | Nao         | Nao  | Criar recurso, acionar acao   |
| PUT    | Sim         | Nao  | Substituicao total do recurso |
| PATCH  | Nao\*       | Nao  | Atualizacao parcial           |
| DELETE | Sim         | Nao  | Remover recurso               |

\*PATCH pode ser idempotente com implementacao adequada.

- **Safe** = nao altera estado (so GET). **Idempotente** = repetir tem o mesmo efeito (GET/PUT/DELETE).
- Nunca alterar estado em GET; nunca usar POST para o que e leitura pura.

## Status codes (referencia)

```text
# Sucesso
200 OK                    — GET, PUT, PATCH (com corpo)
201 Created               — POST (incluir header Location)
204 No Content            — DELETE, PUT (sem corpo)

# Erro do cliente
400 Bad Request           — JSON malformado, validacao sintatica
401 Unauthorized          — sem autenticacao / invalida
403 Forbidden             — autenticado, mas sem permissao
404 Not Found             — recurso nao existe
409 Conflict              — duplicidade, conflito de estado
422 Unprocessable Entity  — JSON valido, dado semanticamente invalido
429 Too Many Requests     — rate limit estourado

# Erro do servidor
500 Internal Server Error — falha inesperada (nunca expor detalhe)
502 Bad Gateway           — upstream falhou
503 Service Unavailable   — sobrecarga temporaria (incluir Retry-After)
```

Regras de status:

- Create -> **201** + header `Location: /api/v1/users/<id>`.
- Delete/replace sem corpo -> **204**.
- **401** (nao autenticado) e diferente de **403** (autenticado, sem permissao).
- Validacao -> **400** (sintatica) ou **422** (semantica), nunca 500.
- Conflito de estado/duplicidade -> **409**.
- Nunca 200 com `success:false` no corpo — o status HTTP carrega o resultado.

## Anti-padroes comuns

```text
# RUIM: 200 para tudo
{ "status": 200, "success": false, "error": "Not found" }

# BOM: status HTTP semantico
HTTP/1.1 404 Not Found
{ "error": { "code": "not_found", "message": "User not found" } }

# RUIM: 500 para erro de validacao   -> BOM: 400/422 com detalhe por campo
# RUIM: 200 para recurso criado       -> BOM: 201 + Location
```

## Fronteira contrato vs codigo

Este arquivo define **contrato** (qual URL, qual metodo, qual status). A implementacao dessas rotas
(decorators de rota, mapeamento de status, tratamento de excecao) sai do guideline da stack:
`guidelines/fastapi` para backend Python, `guidelines/typescript` para client/Node. Nao escrever impl aqui.
