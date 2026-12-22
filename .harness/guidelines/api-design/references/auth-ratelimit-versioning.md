# Autenticacao, autorizacao, rate limiting e versionamento

> Referência desta guideline: fechar os aspectos transversais do contrato — quem pode chamar, quanto pode chamar, e como a API evolui. Leia quando ha auth, limite ou versao em jogo. So contrato; enforcement de codigo sai dos guidelines de stack.

## Autenticacao

```text
# Bearer token (usuario)
GET /api/v1/users
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...

# API key (server-to-server)
GET /api/v1/data
X-API-Key: sk_live_abc123
```

Regra de contrato: **todo endpoint declara** sua autenticacao (Bearer JWT / API key / publico). "Publico" e uma escolha explicita, nunca um esquecimento. Na Secao 5, o campo **Authentication** por endpoint carrega isso.

## Autorizacao (o contrato descreve a regra, nao o codigo)

Dois padroes que o contrato deve declarar por endpoint:

- **Ownership (nivel de recurso):** o usuario so acessa o proprio recurso. `GET /orders/:id` -> 404 se nao existe, **403** se existe mas nao e dele. (Preferir 404 a 403 quando revelar existencia ja e vazamento.)
- **RBAC (papel):** acao restrita a papel. `DELETE /users/:id` exige papel `admin` -> 403 caso contrario.

No contrato, cada endpoint sensivel declara a regra ("owner-only", "admin-only") e o status de negacao (403/404). Cada uma dessas negacoes vira item `API-<CAP>-NN` de falha no `contract-writer` (ex.: `API-ORDER-03` credencial de outro dono -> 403).

## Rate limiting

```text
HTTP/1.1 200 OK
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1640000000

# ao estourar
HTTP/1.1 429 Too Many Requests
Retry-After: 60
{ "error": { "code": "rate_limit_exceeded", "message": "Rate limit exceeded. Try again in 60 seconds." } }
```

Tiers tipicos (declarar so se a API realmente os tem — nao inventar para CRUD interno):

| Tier        | Limite    | Janela      | Uso                |
| ----------- | --------- | ----------- | ------------------ |
| Anonimo     | 30/min    | por IP      | endpoints publicos |
| Autenticado | 100/min   | por usuario | acesso padrao      |
| Premium     | 1000/min  | por API key | planos pagos       |
| Interno     | 10000/min | por servico | service-to-service |

## Versionamento

**Por path (recomendado):**

```text
/api/v1/users
/api/v2/users
```

- Pros: explicito, facil de rotear, cacheavel. Cons: URL muda entre versoes.

**Por header (alternativa):** `Accept: application/vnd.myapp.v2+json` — URL limpa, mas mais dificil de testar/documentar.

### Estrategia

1. Comece em `/api/v1/` — nao versione ate precisar.
2. Mantenha no maximo **2 versoes ativas** (atual + anterior).
3. Deprecacao: anuncie (6 meses para API publica) -> header `Sunset: <data>` -> **410 Gone** apos a data.
4. **Nao-quebrante** (nao gera versao): novo campo na resposta, novo query param opcional, novo endpoint.
5. **Quebrante** (gera versao): remover/renomear campo, mudar tipo, mudar estrutura de URL, mudar metodo de auth.

Regra de ouro: so a mudanca **quebrante** cria versao nova. Aditivo e compativel.

## Fronteira contrato vs codigo

O contrato declara **qual** esquema de auth, **qual** regra de autorizacao, **quais** tiers e **qual**
estrategia de versao. O **enforcement** (dependencia que valida o token, decorator de permissao, middleware
de rate limit, roteamento de versao) sai de `guidelines/fastapi`. Aqui, nenhum codigo de impl.
