---
name: playwright-cli
description: >-
  Skill interna de execucao de testes E2E/UI via Playwright CLI (nao MCP, nao
  Playwright normal) em browser real. Sobe o server da aplicacao, abre o browser
  (headless por padrao), navega/preenche/clica/espera+assercao e tira screenshot
  por criterio nomeado pelo ID do contrato (ex.: UI-UPLOAD-02-rejected.png).
  Consumida pelo evaluator e por implement-feature para verificacao funcional
  observavel. Proibido criar arquivos/pastas E2E manuais.
domain: sdd
tags: [e2e, ui, browser, verificacao-funcional, playwright, evaluator, harness]
version: 1.0.0
risk_tier: medium
based_on: "Spec-Driven Development + harness engineering (verificacao funcional em browser real)"
permissions:
  files:
    read: ["**"]
    write: ["docs/**"]
    deny_write:
      - ".vault/**"
      - "AGENTS.md"
      - "CLAUDE.md"
      - "GEMINI.md"
      - "**/.env*"
      - "**/SOUL.md"
      - "**/MEMORY.md"
  network:
    allow: []
    deny: "*"
  shell:
    allow:
      - "playwright-cli *"
      - "npm run *"
      - "npm ci"
      - "docker compose *"
      - "node *"
    deny: "*"
references:
  - execucao-browser-real
  - screenshot-por-criterio
  - prerequisito-contrato
---

# playwright-cli

## Proposito

Skill interna que executa **verificacao funcional em browser real** usando o
**Playwright CLI** — o pacote voltado a agentes (CLI + skill), NAO o Playwright
via MCP e NAO o Playwright de biblioteca de aplicacao. O agente sobe o server da
aplicacao, abre um browser (headless por padrao, visivel apenas quando se pede
inspecao), executa a sequencia de acoes do contrato (navegar, preencher, clicar,
esperar) com uma assercao por passo, e captura **screenshot nomeado pelo ID do
criterio** para virar evidencia auditavel.

Testes de codigo (unitarios/integracao) verificam logica, mas nao pegam
regressoes de front-end (elemento que sumiu, submit que quebra, fluxo que trava
depois de um deploy). Esta skill cobre o lado **binario e observavel** do
comportamento: cada item do contrato passou ou nao passou, com evidencia.

Consumidores tipicos:

- **evaluator** — roda o contrato de verificacao e coleta evidencias (passou/nao
  passou por item + screenshots) para alimentar rubrica/relatorio.
- **implement-feature** — verifica no browser que a feature entregue satisfaz o
  contrato antes de declarar "pronto".

Guideline de stack consumido (nao criado por esta skill): **playwright**
(guideline `tech-*` de instalacao/setup/patterns do Playwright CLI).

Skills externas chamadas: **nenhuma**.

## Regra de token economy

O SKILL.md e um **orquestrador enxuto**: le somente esta pagina para decidir
QUAL reference abrir. NAO carregue as references de antemao — cada uma e
lazy-load e cobre UMA responsabilidade. Abra no maximo a(s) reference(s) que a
tarefa atual exige. Comandos, seletores de exemplo, convencao de nomes e o
formato do contrato vivem nas references, nunca aqui.

## Roteamento (tarefa -> reference)

| Tarefa                                                                           | Reference                 |
| -------------------------------------------------------------------------------- | ------------------------- |
| Subir server, instalar CLI certo, abrir browser, navegar/clicar/esperar+assercao | `execucao-browser-real`   |
| Capturar screenshot por criterio e nomear/arquivar como evidencia                | `screenshot-por-criterio` |
| Ler/validar o contrato de verificacao antes de executar (gate)                   | `prerequisito-contrato`   |

## Fluxo de fases

```
[1] prerequisito-contrato   -> GATE: existe contrato com IDs? senao, PARA.
[2] execucao-browser-real   -> sobe server + CLI correto + browser real; roda os passos.
[3] screenshot-por-criterio -> evidencia nomeada por ID em cada passo relevante.
[4] relatorio               -> pronto SO se todos os itens passam; devolve evidencias.
```

## Gate (bloqueante)

Antes de qualquer execucao no browser, o **contrato de verificacao** precisa
existir e ter itens identificados por ID (ver `prerequisito-contrato`). Sem
contrato, "navega e ve se funciona" e vago e a avaliacao perde o sentido — a
skill NAO executa e reporta a ausencia do contrato como bloqueio. Alem disso, o
pacote instalado precisa ser o **Playwright CLI** (sufixo `/cli@latest`), nunca o
Playwright normal; se o binario correto nao estiver disponivel, e bloqueio.

## Como invocar

Chamada tipica (pelo evaluator ou por implement-feature):

- Entrada: caminho/ID do **contrato de verificacao** da feature + URL/rota base da
  aplicacao ja no ar (ou instrucao de como subi-la).
- Saida: relatorio por item (passou/nao passou) + **screenshots** nomeados por ID
  do criterio (ex.: `UI-UPLOAD-02-rejected.png`), em `docs/**`.

Sequencia interna:

1. Abrir `prerequisito-contrato` -> validar contrato e IDs (gate).
2. Abrir `execucao-browser-real` -> subir server, garantir CLI correto, abrir
   browser headless, executar acoes + assercoes por passo.
3. Abrir `screenshot-por-criterio` -> capturar e nomear evidencia por ID.
4. Consolidar: feature pronta apenas se TODOS os itens do contrato passam.

## Regras

### Always

- SEMPRE exigir o **contrato de verificacao** com IDs antes de executar (gate).
- SEMPRE usar o **Playwright CLI** (pacote com sufixo `/cli@latest`); confirmar
  que nao e o Playwright normal.
- SEMPRE rodar em browser **real**, **headless por padrao**; visivel so quando o
  pedido for inspecao humana.
- SEMPRE uma **assercao por passo**; item e atomico (passou / nao passou).
- SEMPRE nomear screenshot pelo **ID do criterio** (ex.: `UI-...-NN-<estado>.png`)
  e gravar em `docs/**`.
- SEMPRE considerar a feature pronta somente quando **todos** os itens passam.
- SEMPRE tratar falha de execucao (excecao/timeout) como **reprovacao** do item,
  com evidencia.

### Never

- NUNCA criar arquivos/pastas de teste E2E manuais fora do fluxo desta skill.
- NUNCA usar o Playwright via MCP nem o Playwright de biblioteca de aplicacao
  quando o alvo e esta verificacao (o canal aqui e o CLI).
- NUNCA declarar "pronto" com base em sumario plausivel sem execucao real
  observada (subir docker/migrate/dev sem rodar de fato NAO conta).
- NUNCA escrever fora de `docs/**`; NUNCA tocar `.vault/**`, `.env*`, `SOUL.md`,
  `MEMORY.md`, `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`.
- NUNCA fazer chamadas de rede externas (network deny total); a app sob teste e
  local/server ja provido.
- NUNCA colocar codigo real de aplicacao no contrato — contrato define O QUE
  verificar; codigo de stack vive no guideline `playwright`.
