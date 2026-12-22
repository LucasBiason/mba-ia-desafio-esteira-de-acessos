# execucao-browser-real

> Mini-skill (uma responsabilidade): subir o server da aplicacao, garantir o
> Playwright CLI correto, abrir um browser real (headless por padrao) e executar
> a sequencia de acoes do contrato (navegar/preencher/clicar/esperar) com UMA
> assercao por passo, tratando falha como reprovacao do item.

## O que esta reference cobre

Apenas a **execucao no browser real**. Nao valida contrato (isso e
`prerequisito-contrato`) e nao decide como nomear/arquivar evidencia (isso e
`screenshot-por-criterio`). Aqui o foco e: ter o binario certo, ter a aplicacao
no ar, dirigir o browser e reportar cada passo como atomico.

## Pre-condicao: o pacote CERTO

Erro classico: ao pedir "instale o Playwright CLI", a maioria dos ambientes
instala o **Playwright normal** por engano. O alvo desta skill e o pacote com
sufixo `/cli@latest` (voltado a agentes, CLI + skill), NAO o Playwright de
biblioteca de aplicacao e NAO o Playwright via MCP.

```bash
# CORRETO (pacote CLI voltado a agentes):
npm install -g @playwright/cli@latest      # sufixo /cli@latest
playwright-cli install --skills            # instala a capacidade de dirigir o browser
```

`playwright-cli install --skills` habilita as capacidades do browser:
geracao de testes, storage state, tracing, video recording, navegacao,
teclado/mouse, tabs, network, dev tools e snapshots — todas com referencias
prontas. Se o binario `playwright-cli` nao existir, PARE: e bloqueio (o pacote
errado foi instalado).

Detalhes de setup/instalacao e patterns aprofundados vivem no guideline de stack
`playwright`; esta reference so depende do binario correto estar disponivel.

## Subir o server da aplicacao

A verificacao ocorre contra a aplicacao **rodando** (local/server ja provido),
nunca contra um sumario. Padroes comuns (usar o que o projeto define, sem
inventar comando):

```bash
docker compose up -d        # sobe dependencias/servicos
npm ci                      # instala deps do projeto (quando aplicavel)
npm run dev                 # ou o alvo de serve definido pelo projeto
```

Confirme que a rota base responde antes de dirigir o browser. Se a app nao subir,
o item nao pode ser verificado -> reprovacao com evidencia do motivo.

Rede externa e proibida (network deny): a app sob teste e local/server ja provido;
nao buscar recursos de terceiros.

## Abrir o browser e executar os passos

- **Headless por padrao**: o browser roda como processo, sem abrir janela.
  Modo visivel apenas quando o pedido for inspecao humana explicita.
- Para cada item do contrato: executar a **acao** (navegar para X, preencher Y,
  clicar Z, esperar W) e, em seguida, a **assercao** que comprova o sucesso.
- **Uma assercao por passo**; o item e binario: passou / nao passou.
- **Esperar de forma explicita** o estado alvo (elemento visivel, texto presente,
  navegacao concluida) antes de assertar — nunca assumir timing.

Esqueleto de acoes por passo (semantica, nao codigo de aplicacao):

```
navegar   -> ir para a rota do passo
preencher -> setar valores nos campos do passo
clicar    -> acionar o gatilho (submit/botao)
esperar   -> aguardar o estado alvo (texto/elemento/navegacao)
assertar  -> validar o estado alvo (UMA assercao) -> ok/nao-ok
```

## Reporte por item (atomico)

- Sucesso do passo = acao executou E assercao verdadeira.
- **Falha de execucao** (excecao, timeout, elemento ausente) tambem **reprova** o
  item — registrar o erro junto ao item, nao abortar a bateria inteira.
- Continuar os demais itens do contrato; a decisao de "pronto" e global.
- A feature so esta **pronta** quando TODOS os itens passam.

Nos passos que o contrato marcar como observaveis, dispare a captura de evidencia
delegando para `screenshot-por-criterio` (nomeada pelo ID do criterio).

## Anti-padrao a evitar

Com guidance fraco, um agente entrega um sumario plausivel ("para rodar
localmente faca docker compose, copie o .env de exemplo, migre, rode dev/test")
**sem ter executado de fato**. Isso NAO conta como verificacao: sem browser real
dirigido e sem assercao observada, o item nao pode ser dado como passou.

## Escopo de escrita

Evidencias e relatorios apenas em `docs/**`. Nunca escrever em `.vault/**`,
`.env*`, `SOUL.md`, `MEMORY.md`, `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`.
