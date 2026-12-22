# playwright-prova

> Mini-skill (uma responsabilidade): dirigir um browser real com Playwright para
> verificar criterios ui/e2e e capturar screenshots por cenário como
> PROVA nomeada e vinculavel ao relatorio.

## Papel

Testes de codigo verificam logica, mas nao pegam regressao visual e de fluxo no
front-end: um botao que sumiu, um formulario que nao submete, um fluxo que quebra
apos deploy. A verificacao funcional no browser observa o que o usuario
observaria. O screenshot e a materializacao do principio "prova, nao deducao":
sem imagem capturada no ponto de asercao, o criterio ui/e2e nao passa.

Consulte o guideline `playwright` e use o driver Playwright disponível no
projeto ou cliente. `playwright-cli` é uma opção somente quando instalada;
não presuma sua presença. Sem driver autorizado, registre a prova UI como
pendente e a condição de retomada.

## 1. Regra de captura

- **Ao menos 1 screenshot por cenário** verificado via ui/e2e, relacionado ao
  par critério/teste publicado. Um critério com múltiplos cenários pode exigir
  várias capturas; não descarte provas nem crie IDs de aceite para forçar 1:1.
- Capturar NO PONTO DA ASERCAO: depois da acao e no estado que comprova o
  criterio (dashboard carregado, mensagem de erro visivel, elemento presente).
  Screenshot antes da asercao nao prova nada.
- Nome do arquivo carrega o id do criterio e o timestamp do run, para o
  `report-format` vincular sem ambiguidade:

  ```text
  shots/<ts>/<idCriterio>-<slug-curto>.png
  ex.: shots/2026-07-20T18-40/C2-dashboard.png
  ```

- Guardar no diretório externo do run autorizado na sessão, conforme
  `report-format.md`. Use caminho relativo ao manifesto; nunca `docs/**` ou outra
  pasta do consumidor, mesmo ignorada. Não persistir cookies/storageState de sessão como prova.

## 2. Passo de verificacao ui/e2e

Cada criterio ui/e2e vira uma sequencia navegavel: acao -> asercao -> screenshot.
Padrao conceitual (verificacao, nao codigo de aplicacao):

```text
CRITERIO C2 (e2e): login valido -> dashboard
  1. goto <base>/login
  2. fill campo email  (dado de teste)
  3. fill campo senha  (dado de teste)
  4. click submit
  5. asercao: texto "Dashboard" visivel   <- ponto de prova
  6. screenshot -> shots/<ts>/C2-dashboard.png
```

- A asercao sobre o DOM/texto e o que decide `ok`; o screenshot e a evidencia
  auditavel dela. Os dois andam juntos: asercao falsa com screenshot => `fail`
  documentado; asercao verdadeira com screenshot => `clean` provado.
- Falha ao executar um passo (elemento nao encontrado, timeout de navegacao)
  reprova o item — mas antes de cravar `fail`, passe por `soft-fail-ambiente`:
  timeout de navegacao costuma ser ambiente, nao regressao de produto.

## 3. Isolamento e higiene

- Rodar contra o AMBIENTE EFEMERO do run, nunca dev/producao (ver `soft-fail-
ambiente`). O base URL aponta para a stack local do run.
- Browser headless por padrao; sessao limpa por criterio quando o estado anterior
  pode contaminar a proxima asercao.
- Nao capturar dados sensiveis na tela; usar sempre dados de teste do contrato.

## Saida

Para cada criterio ui/e2e, devolve a `contract-verification`:

- `ok` — resultado da asercao.
- `evidencia` — caminhos das capturas dos cenários, no formato nomeado acima.
- `observacao` — motivo curto se `ok=false` ou sinal de ambiente se timeout/flaky.

Essa evidencia e o que preenche a coluna "Prova" da matriz em `eval-report-
format`. Um screenshot ausente e, por definicao, um criterio que nao pode ser
`clean`.
