# teste-humano-gate

> Mini-skill (uma responsabilidade): APOS o evaluator automatico converger para
> `clean`, PREPARAR o artefato de teste manual (colecao `.http` REST Client OU
> Postman) que o HUMANO roda contra o servidor real, e REGISTRAR o veredito
> humano na state machine. A skill nao decide: ela materializa o gate e grava o
> resultado que o humano informou. Suite verde != validado.

## Por que este gate existe (licao das aulas 22 e 25)

O evaluator automatico (sessao B, sem conluio) verifica cada critério do contrato full ou da matriz lean contra a superfície real aplicável (HTTP, UI, banco ou CLI). Isso pega muita coisa -- mas nao pega tudo. Duas falhas reais
da secao 07 passaram por 100+ testes verdes E pela avaliacao automatica:

- **fase do ciclo** -- o endpoint `register` deu **500 em runtime**. Causa: o template
  Handlebars nao foi copiado para `dist/` (o build nao copia assets nao-TS). Os
  testes rodam em TypeScript, nunca tocam o artefato buildado -> "erro totalmente
  silencioso". So o teste manual, subindo o servidor real e batendo no endpoint,
  pegou.
- **fase do ciclo** -- o `logout` revoga o refresh token mas **nao revoga o access
  token**. Nenhum contrato/teste previa isso. So apareceu testando na mao com o
  `.http`, seguindo o ciclo login -> usar token -> logout -> tentar de novo, e
  **inspecionando o estado no banco via MCP Postgres** (coluna `revoked`).

Conclusao inegociavel: **suite verde (e eval automatico verde) NAO significa
validado**. Existe uma classe de bug -- runtime no servidor real, ciclo de
sessao/token, estado persistido -- que so um humano exercitando o fluxo pega. Por
isso o teste humano e um gate DISTINTO do eval automatico, com status proprio.

Principio inegociavel (eixo humano): o humano e o revisor; a IA e a executora. A
skill PREPARA o roteiro e REGISTRA o que o humano decidiu. Ela **nao** roda o
roteiro por conta propria nem "passa" o gate sozinha. Nunca marque `human-pass`
sem o humano ter informado o resultado.

## Onde entra no fluxo

O gate abre por feature **depois** do automático clean dessa feature, incluindo verificações suplementares (ver `state-machine-status`). Critério falho ou inconclusivo da mesma feature impede sua abertura. O resultado humano de uma feature não elimina falhas ou pendências de outras, nem torna clean o run inteiro.

```
eval automatico -> clean  ==>  ABRE gate humano (human-pending)
                                 |
                humano roda o .http/Postman + inspeciona banco (MCP)
                                 |
              +------------------+------------------+
              |                                     |
         human-pass                            human-fail
   (aceite humano aprovado)         (achado de runtime; volta ao loop:
                                      sdd-fix-runner ou re-plano de fase)
```

## Os tres status do gate humano

Estende a state machine de quatro status (`clean`/`fail`/`pending`/`aborted`)
com o eixo humano separado. `human-pass` registra aceite; a conclusão da feature ainda exige revisão e integração verificadas por `sdd-delivery`.

| Status          | Quem produz | Significado                                                              |
| --------------- | ----------- | ------------------------------------------------------------------------ |
| `human-pending` | a skill     | eval automatico deu `clean`; artefato manual pronto; aguardando o humano |
| `human-fail`    | o humano    | humano rodou o roteiro e achou bug/lacuna de runtime; NAO esta done      |
| `human-pass`    | o humano    | humano informou aprovação; revisão e integração seguem em delivery         |

Regras:

- `clean` permanece no eixo automático. Quando há runtime, o eixo humano fica `human-pending` até decisão explícita; nenhum eixo substitui o outro.
- Só o humano informa `human-pass`. Sem runtime cabe a dispensa justificada; riscos com decisão humana explícita não admitem skip. Esse gate não comprova merge nem revisão de código.
- `human-fail` reabre o ciclo: o achado vira input do `sdd-fix-runner` (fix
  pontual) ou do re-plano de fase (correcao estrutural) -- a mesma triagem do loop
  de correcao. Registre no relatorio os passos e a evidencia de uma friccao recorrente. Se ela for do harness, encaminhe aos mantenedores do MiniBrain.
- Override explicito `skip human test`: so quando NAO ha superficie de runtime a
  exercitar (ex.: mudanca puramente interna sem endpoint/UI/token). Registrar o
  motivo do skip no relatorio; nunca skip silencioso.

## O que a skill PRODUZ (o artefato do humano)

Gerar/atualizar UM roteiro executavel cobrindo os caminhos de runtime que a suite
pode nao pegar. Duas opcoes (o humano escolhe a ferramenta que usa):

### Opcao A -- colecao `.http` (REST Client) [default, fase do ciclo]

Um arquivo `api.http` no diretório externo autorizado da avaliação com TODOS os
endpoints em ordem logica, variaveis reusaveis e **captura de token entre
chamadas** (o refresh/access token de uma response alimenta a proxima request).
Exatamente o que a fase do ciclo monta. Estrutura minima:

```
@baseUrl = http://localhost:3000

### health (o app esta de pe?)
GET {{baseUrl}}/

### registrar usuario (caminho feliz)
# @name register
POST {{baseUrl}}/auth/register
Content-Type: application/json

{ "email": "user@example.com", "password": "..." }

### registrar de novo -> espera 409 (sad path de dominio)
POST {{baseUrl}}/auth/register
Content-Type: application/json

{ "email": "user@example.com", "password": "..." }

### login -> captura os dois tokens da response
# @name login
POST {{baseUrl}}/auth/login
Content-Type: application/json

{ "email": "user@example.com", "password": "..." }

@accessToken = {{login.response.body.accessToken}}
@refreshToken = {{login.response.body.refreshToken}}

### rota autenticada (usa o token capturado)
GET {{baseUrl}}/me
Authorization: Bearer {{accessToken}}

### token invalido -> espera 401
GET {{baseUrl}}/me
Authorization: Bearer token-invalido

### logout -> 204
POST {{baseUrl}}/auth/logout
Authorization: Bearer {{accessToken}}

### apos logout, reusar o access token -> DEVE falhar (401)
# (fase do ciclo: o gate humano pega access token nao revogado)
GET {{baseUrl}}/me
Authorization: Bearer {{accessToken}}
```

O roteiro deve cobrir, quando existirem: caminho feliz, sad path com o codigo de
status esperado (409/403/401), ciclo completo de sessao/token (login -> usar ->
logout -> reusar) e os passos de confirmacao fora-de-banda (ex.: link de e-mail
no MailPit) que a fase do ciclo/25 executa na mao.

### Opcao B -- colecao Postman

Mesma cobertura em uma colecao Postman (endpoints ordenados, variaveis de
ambiente, extracao de token via test script entre requests). Usar quando o humano
prefere Postman. As ferramentas `postman` (skill/command) e o MCP Postman existem
no ambiente -- este reference so as referencia; a skill nao automatiza a execucao,
so gera a colecao para o humano rodar.

Nao gere as duas por padrao: uma so, na ferramenta que o humano usa (`.http` e o
default da aula). Regra de escrita de arquivo do evaluator: o artefato vai no
diretório externo autorizado do run, conforme `report-format.md`; nunca no
repositório consumidor, mesmo ignorado, nem sob `.vault/**`.

## O passo de inspecao de estado (banco via MCP)

O roteiro HTTP nao basta para o ciclo de sessao/token. O humano tambem inspeciona
o **estado persistido** -- na aula, via MCP Postgres, sem SQL na mao:

- listar usuarios apos register (confirmar hash Argon2, `is_confirmed=false`);
- apos confirmar o e-mail, reconsultar (`is_confirmed=true`);
- listar refresh tokens apos logout (confirmar `revoked=true`);
- comparar com o access token (a lacuna da fase do ciclo: refresh revogado, access nao).

A skill LISTA no roteiro quais consultas de estado o humano deve fazer; o humano
as executa (MCP do banco do projeto) e informa o resultado. A skill nao roda o
MCP por ele.

## O que a skill REGISTRA (a saida)

No manifesto e no parecer externos (ver `report-format.md`), registrar o gate de
gate humano:

- caminho do artefato gerado (`api.http` ou colecao Postman);
- checklist dos caminhos de runtime cobertos (feliz / sad path / ciclo de sessao
  / inspecao de banco);
- o veredito humano informado por AC: `human-pending` / `human-fail` /
  `human-pass` (ou `skip human test` com motivo);
- para cada `human-fail`: o que o humano observou (bug de runtime, lacuna de
  contrato, decisao implicita) e o roteamento (fix pontual vs re-plano vs
  alimenta retro/PRD).

Enquanto houver algum AC em `human-pending` ou `human-fail`, o criterio de aceite
da feature **nao** e "done". Done = todos os ACs com superficie de runtime em
`human-pass` (ou `skip human test` justificado).

## Fronteira (o que NAO fazer)

- NUNCA marcar `human-pass` sem o humano ter informado o resultado; a skill
  prepara e registra, nao decide.
- NUNCA tratar `clean` do eval automatico como veredito final quando ha
  superficie de runtime -- sempre rebaixar para `human-pending`.
- NUNCA rodar o roteiro `.http`/Postman ou o MCP do banco "por conveniencia" para
  fechar o gate: isso reintroduz o conluio (a IA validando a si mesma) que a
  secao existe para quebrar.
- NUNCA skip silencioso: todo `skip human test` carrega motivo no relatorio.
