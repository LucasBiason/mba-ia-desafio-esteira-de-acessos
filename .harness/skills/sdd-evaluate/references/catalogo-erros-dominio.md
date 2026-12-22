# catalogo-erros-dominio

> Mini-skill (uma responsabilidade): definir o que o evaluator assere no `Then` do
> sad path — a **mensagem de erro EXATA + o trigger de dominio** que a dispara —
> e a fronteira dura: **so erros de dominio de negocio contam**; erros genericos
> de framework/validacao NAO viram criterio de aceite.

## Papel

Um cenario BDD de sad path (ver `bdd-acceptance`) so discrimina a regra de negocio
se o `Then` casa com a mensagem de erro EXATA que o dominio deve emitir, disparada
pelo trigger certo. "Lancou algum erro" e falso conforto: um `TypeError` sintatico
tambem lanca. O evaluator audita a assinatura do erro, nao so a sua existencia
(ver `grader-autocritica`, pergunta 2).

Esta reference NAO e um catalogo fixo de mensagens de um projeto — cada produto
tem as suas. Ela e o **metodo** de montar e aplicar o catalogo a partir do
`contract.md`/spec, e a regra de fronteira do que entra nele.

## 1. Fronteira dura: dominio SIM, framework NAO

O catalogo lista SO erros de **dominio de negocio** — os que representam uma regra
do negocio sendo violada, com mensagem estavel voltada ao ator. Ficam de FORA
(nao sao AC, nao entram no catalogo, nao viram veredito de produto):

| Entra (erro de dominio)                            | Fica de fora (framework / plumbing)                    |
| -------------------------------------------------- | ------------------------------------------------------ |
| "E-mail ja cadastrado" (invariante de unicidade)   | Stack trace / `TypeError` / `NullPointerException`     |
| "Saldo insuficiente para a transferencia"          | "Validation failed" generico do validador da stack     |
| "Pedido ja finalizado nao pode ser cancelado"      | 400 automatico por payload malformado (parser)         |
| "Cupom expirado"                                   | 500 nao tratado / erro de conexao com o banco          |
| "Usuario nao tem permissao para esta acao" (authz) | 404 de rota inexistente do roteador                    |
| "Estoque insuficiente para o item"                 | Timeout de rede / erro transitorio de infra (ambiente) |

Regra: se a mensagem descreve uma **regra de negocio violada por um ator**, e
dominio -> entra no catalogo, e AC do sad path. Se descreve uma **falha tecnica /
de plumbing / de validacao sintatica da stack**, NAO e AC de dominio: ou e ambiente
(triagem soft-fail, ver `soft-fail-ambiente`), ou e ruido que nao deve ancorar
veredito de produto.

Motivo: erro de framework e instavel (muda de versao, de lib, de config) e nao
expressa intencao de negocio. Ancorar um AC nele torna a avaliacao fragil e
mascara se a regra de dominio existe de fato.

## 2. Estrutura de cada entrada do catalogo

Cada erro de dominio esperado vira uma linha, derivada do spec/contract da feature:

| Campo            | O que e                                                              |
| ---------------- | -------------------------------------------------------------------- |
| `codigo`         | status HTTP + codigo de dominio quando houver (ex.: 409 CONFLICT)    |
| `mensagem exata` | o texto ESTAVEL que o ator recebe (string literal a assertar)        |
| `trigger`        | a condicao de dominio que dispara (ex.: e-mail ja existe no banco)   |
| `invariante`     | a regra violada (ex.: e-mail e unico; saldo nao pode ficar negativo) |
| `superficie`     | onde e observado: corpo HTTP, toast na UI, campo de formulario       |

Exemplo:

```text
codigo:        409 CONFLICT
mensagem exata:"E-mail ja cadastrado"
trigger:       POST /users com e-mail que ja existe (handle seed_user)
invariante:    unicidade de e-mail
superficie:    corpo HTTP (campo message) + toast na tela de cadastro
```

## 3. Como o evaluator usa o catalogo

Item a item, no sad path de cada AC (ver `bdd-acceptance`, secao 3):

1. **Casar mensagem** — o `Then` do cenario compara o texto observado com a
   `mensagem exata` do catalogo (igualdade estavel, nao "contem qualquer erro").
2. **Casar trigger** — confirmar que a condicao de dominio (o `trigger`) foi de
   fato reproduzida no `Given/When`; senao o teste nao exercitou a regra.
3. **Casar codigo** — o status/codigo bate (ex.: 409, nao 400/500 aleatorio).
4. **Veredito** — os tres casam -> AC de sad path `ok=true` (regra de dominio
   comprovada). Qualquer um falha -> `ok=false` com observacao do mismatch.

Distincao critica na hora de reprovar: se o erro observado for de **framework**
(stack trace, 500 nao tratado, validacao sintatica) em vez do erro de dominio
esperado, isso e **falha de produto** (a regra de dominio nao esta implementada /
esta mascarada por erro tecnico) -> `fail`, com nota de que faltou o erro de
dominio. NAO confundir com flakiness de ambiente (5xx transitorio que some ao
repetir -> `pending`, ver `soft-fail-ambiente`).

## 4. Regra dura

- Um AC de sad path so e `clean` se a mensagem de erro de **dominio** exata + o
  trigger + o codigo casarem, comprovados por prova executada — nunca por leitura
  de codigo.
- Erro de framework/validacao/plumbing **nunca** e criterio de aceite de dominio:
  ou e ambiente (soft-fail), ou e sinal de que a regra de dominio nao existe
  (falha de produto). Ele nao vira linha do catalogo.
- Erro de dominio que toca seguranca/authz/permissao segue o gate de dominio
  critico do SKILL.md: registra veredito e **escala humano**, sem auto-fix.

## Saida

Devolve a `bdd-acceptance` / `state-machine-status`, por AC de sad path:

- `ok` — mensagem+trigger+codigo de dominio casaram.
- `evidencia` — corpo/status/tela capturados com a mensagem observada.
- `observacao` — mismatch (mensagem diferente, codigo errado, ou erro de framework
  no lugar do erro de dominio => falha de produto).
