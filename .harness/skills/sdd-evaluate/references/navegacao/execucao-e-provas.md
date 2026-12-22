# Execucao (4 estados) e provas

> Referência interna de navegação de `sdd-evaluate`. Carregar na Fase 5 quando a execucao for pedida (execute os casos definidos no contrato). Use a ferramenta de navegador disponível para executar os casos e registrar provas.

## Os 4 estados por caso

| Estado            | Quando                                          | O que registrar                                   |
| :---------------- | :---------------------------------------------- | :------------------------------------------------ |
| **passou**        | todos os steps e asserções ok                    | prova por AC UI/E2E no ponto da asserção            |
| **nao-executado** | caso nao rodado (fora do escopo desta run)      | motivo (ex.: "so estrutura")                      |
| **falhou**        | step falhou por bug PROPRIO da tela             | screenshot + trecho do console + step que quebrou |
| **bloqueado**     | dependencia a montante falhou (dependency tree) | qual no raiz bloqueou                             |

> `bloqueado` != `falhou`: nao contar cascata como bug. Corrigir a raiz e re-testar a subarvore.

## Provas

- Capture **um screenshot por AC UI/E2E**, aprovado ou reprovado, no ponto da asserção, conforme `../playwright-prova.md`. Reuse essa mesma captura na jornada e no relatório; não gere uma imagem por step nem duplique a prova. Diagnósticos adicionais são coletados apenas quando a falha os exigir.
- **Leitura do console** do browser (erros JS, requests 4xx/5xx) anexada ao caso `falhou`.
- Nomeie as provas com o ID do critério e o timestamp do run no diretório externo autorizado do run, conforme `../playwright-prova.md`, e relacione papel/rota no relatório. Um caso aprovado sem a prova obrigatória permanece `pending`.

## Executar a jornada

- **Preferir Playwright CLI + skill:** roda o teste e devolve so o veredito + provas. A leitura de pagina via MCP
  traz o DOM inteiro para o contexto (caro) — evitar em navegacao.
- **Reuso de sessão:** logar 1x por papel e reutilizar o contexto efêmero quando não contaminar a asserção. Não abrir/copiar cookies ou `storageState` para logs, provas ou repositórios.

## Integracao

- Alimenta o `evaluator` (a prova e2e do aceite) e o `plan` de front (UI contracts). O report de estados vai para o
  `eval-report-<ts>.md` da feature.
