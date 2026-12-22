# contract-verification

> Mini-skill (uma responsabilidade): ler o `contract.md` e executar cada criterio
> end-to-end (HTTP API / UI / E2E), transformando a definicao de "pronto" em
> verificacao observavel — nunca em deducao por leitura de codigo.

## Papel

Em full, use os itens P0D de `contract.md`. Em lean, use as linhas da matriz da seção 7 de `spec.md`. Consulte a feature e os NFRs do PRD para recuperar o comportamento aceito. Os implementadores e o avaliador usam os mesmos IDs. Documento legado sem cerimônia explícita pode usar o contrato existente.

Confirme a fonte de aceite e o artefato executável antes do setup. Se faltar cobertura documental ou implementação, liste cada ID afetado como `pending`, com motivo e prova ainda necessária. Se o ambiente que seria executável falhar ao subir, registre a execução como `aborted`.

Esta mini-skill cobre duas coisas: (1) parsear o contrato em criterios atomicos e
(2) executar cada criterio end-to-end coletando prova.

## 1. Parsear o contrato em criterios atomicos

Decomponha ações combinadas, mantendo o vínculo com o ID publicado. Para cada item de contrato ou linha da matriz, extraia:

- `id` — ID estável do critério no PRD (por exemplo `F01-AC01`). Em full, registre também o ID do item P0D.
- `descricao` — o que precisa estar funcionando ("login valido leva ao
  dashboard").
- `tipo` — canal de verificacao: `api`, `ui` ou `e2e`.
- `acoes` — a sequencia concreta (navegar / preencher / clicar / chamar
  endpoint / esperar).
- `asercao` — o que comprova o sucesso (status 200, texto visivel, redirecionou).
- `dominio` — trivial/CRUD vs. critico (arquitetura, seguranca, autenticacao,
  permissao, dependencia nova).
- `flag` — marcadores como `MANUAL` (correcao manual exigida).

Regra de atomicidade: se um item do contrato mistura duas verificacoes ("faz
login E lista pedidos"), decomponha em cenários e asserções com provas próprias,
preservando o ID publicado do critério e o vínculo com cada teste da fonte.
Não crie novos IDs de aceite nem reescreva o PRD/contrato durante a avaliação.
Consolide os cenários na linha do par critério/teste do manifesto; somente
`passed` se todas as asserções exigidas pelo par foram comprovadas. Uma mudança
no comportamento aceito retorna à `sdd-spec`.

Se um criterio tocar dominio critico ou vier marcado `MANUAL`, ele nao entra no
caminho de auto-fix: e verificado, seu veredito e registrado, e escala para
humano (ver `state-machine-status` e o gate do SKILL.md).

## 2. Executar cada criterio end-to-end

A verificacao e sempre contra o ambiente efemero (ver `soft-fail-ambiente`),
nunca contra dev/producao. Cada tipo tem seu canal de prova:

### tipo `api`

Chamada HTTP real ao endpoint e asercao sobre a resposta observada (status,
corpo, header/cookie). Ferramentas: `curl` para chamada crua; guideline `pytest`
para checagens de integracao/contrato de API mais estruturadas. A prova e a
resposta capturada (status + trecho do corpo), registrada no relatorio.

Exemplo de asercao (nao e codigo de aplicacao, e verificacao):

```text
CRITERIO C1 (api): POST /login com credencial valida
  acao:    curl -i -X POST <base>/login -d '<payload de teste>'
  asercao: HTTP 200 + cookie de sessao presente
  prova:   status-line + header capturados no eval-report
```

### tipo `ui`

Estado de tela real dirigido por Playwright: um elemento visivel, um texto
presente, um botao que ainda existe apos deploy. Pega regressao visual/de fluxo
que teste unitario nao captura. A prova e 1 screenshot (ver `playwright-prova`)
mais a asercao sobre o DOM/texto.

### tipo `e2e`

Fluxo completo de ponta a ponta atravessando UI e backend (ex.: abre tela ->
preenche -> submete -> confirma efeito na proxima tela). Dirigido por Playwright.
A prova e 1 screenshot no ponto de asercao final do fluxo.

## Resultado por criterio

Cada par critério/teste produz uma linha `results` no manifesto externo definido
em `report-format.md`: `criterion`, `test`, `status`, `observed`, `evidence` e
`reason` quando não executado ou bloqueado. Preserve os IDs da origem. O `ok`
booleano legado não distingue ausência de execução, bloqueio e defeito; não é
suficiente como contrato de saída.

Falha de execucao (excecao ao rodar a acao) tambem reprova o item — mas antes de
cravar `fail`, passe pela triagem de soft-fail: pode ser ambiente, nao produto.

## Regra dura

Um criterio so e considerado atendido com PROVA executada. Proibido aprovar por
inspecao de codigo, diff ou "parece correto". Sem evidencia observada, o maximo e
`pending` (reavaliar), nunca `clean`. Entrega esta lista de `ResultadoCriterio`
para `state-machine-status` classificar o run. O resultado prova os cenários
executados; a matriz completa não garante ausência de falhas fora desses cenários.
