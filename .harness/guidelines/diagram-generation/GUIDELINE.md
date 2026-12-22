---
name: diagram-generation
description: Guideline de diagramacao tecnica (C4 + Mermaid) consultada por sdd-spec e sdd-design-docs, incluindo o processo ADR interno da fase 2. Orienta gate de valor, tipo, sintaxe, niveis C4 e validacao real; deriva os elementos das fontes textuais e carrega referencias sob demanda.
domain: sdd
tags: [sdd, diagrama, mermaid, c4, arquitetura, documentacao]
version: 1.0.0
risk_tier: low
based_on: Spec-Driven Development + harness engineering (C4 model / c4model.com + Mermaid / mermaid.js.org como padroes tecnicos)
permissions:
  files:
    read: ["docs/**", "**/*.md", "src/**", "package.json", "pyproject.toml"]
    write: ["docs/**"]
    deny_write:
      [
        ".vault/**",
        "AGENTS.md",
        "CLAUDE.md",
        "GEMINI.md",
        "**/.env*",
        "**/SOUL.md",
        "**/MEMORY.md",
      ]
  network: { allow: [], deny: "*" }
  shell:
    allow: ["mkdir", "ls", "find"]
    deny: "*"
references:
  - references/quando-diagramar.md
  - references/c4-model.md
  - references/mermaid-catalog.md
  - references/integracao-sdd.md
---

# diagram-generation — guideline de diagramação técnica (C4 + Mermaid)

Produz diagramas que **reduzem a carga cognitiva** de quem le um artefato SDD (o `spec.md` na sua secao de impacto arquitetural, ADRs e design docs). **Esta é uma guideline consultada pelas skills**: não carrega todo o conteúdo de uma vez — em cada tarefa, LEIA apenas a reference pertinente. Isso mantem a janela de contexto enxuta (economia de tokens).

**Principio orientador:** o **documento e a fonte de verdade** e o **diagrama e uma projecao** dele. Um diagrama existe para substituir um texto confuso, uma tabela ou uma leitura de codigo obvia. Se nao reduz carga cognitiva, e ruido — e ruido em documentacao e divida de manutencao. Diagrama nao e etapa obrigatoria: e opcional e justificado.

**Limite da guideline:** nenhum diagrama pode inventar conteúdo. Os nodes de um diagrama saem da **lista de componentes / file paths** que o artefato ja levantou (a secao de arquitetura do spec, as opcoes do ADR). A skill responsável aplica as orientações para escolher o tipo, escrever a fonte e conferir a estrutura. A guideline não executa um renderizador por si. Relate apenas a validação realmente realizada e apresente a figura na revisão do artefato, reutilizando aprovações existentes sem um gate adicional da guideline.

## Regra de token economy (LEIA ISTO)

- NAO leia todas as references de uma vez. Leia a reference **so ao entrar na tarefa** que ela cobre.
- O gate ("isto merece um diagrama?") e a decisao mais importante e mora em `references/quando-diagramar.md` — leia essa PRIMEIRO, antes de qualquer desenho.
- `references/c4-model.md` so quando o alvo e **arquitetura** (sistemas / containers / componentes). `references/mermaid-catalog.md` so ao **escolher o tipo** e escrever a sintaxe. `references/integracao-sdd.md` so quando a duvida e **onde o diagrama vive** ou **como spec / ADR / design docs o consomem**.
- Ao terminar a tarefa e persistir o diagrama, o conteudo da reference pode sair do foco.

## Tabela de roteamento (tarefa -> reference)

| Tarefa                                                             | Reference a ler ao entrar        | O que resolve                                                          |
| ------------------------------------------------------------------ | -------------------------------- | ---------------------------------------------------------------------- |
| Decidir SE algo merece diagrama (o gate)                           | `references/quando-diagramar.md` | Filtros deve / nao-deve, casos de fronteira, arvore de decisao         |
| Diagramar arquitetura (sistemas, containers, componentes, code)    | `references/c4-model.md`         | Os 4 niveis C4 (C1-C4), o que entra / nao-entra, regra de parcimonia   |
| Escolher o tipo Mermaid e escrever a sintaxe                       | `references/mermaid-catalog.md`  | Tipo por proposito, regra de aspas / escape, rendering, acessibilidade |
| Saber onde o diagrama vive / como spec, ADR e design docs consomem | `references/integracao-sdd.md`   | Secao de arquitetura + ADRs, inline vs `docs/diagrams/`, nomenclatura  |

## GATE — "isto merece um diagrama?" (rode SEMPRE, antes de desenhar)

Antes de gerar **qualquer** diagrama, aplique o **teste de valor**: _"Este diagrama substitui um texto confuso, uma tabela ou uma leitura de codigo — reduzindo a carga cognitiva do leitor?"_. Se a resposta e **nao**, PARE e nao gere.

O que aparece aqui e **RESUMO**. A fonte normativa do gate — os 6 casos "NAO DEVE", os gatilhos "DEVE", os casos de fronteira e a arvore de decisao — e `references/quando-diagramar.md`; ao rodar o gate de verdade, LEIA essa reference e nao decida so pelo resumo. Rejeicoes mais comuns (resumo, nao a lista completa):

- Sequencia linear trivial (A->B->C sem ramo) -> vira frase ou lista numerada.
- Algo que uma **tabela** expressa melhor (comparacoes, matriz de config, campos de uma unica entidade).
- Codigo obvio (classe com 2 campos, funcao de 3 linhas, DTO trivial).
- Diagrama decorativo (existe so para "a doc parecer completa").

A lista completa em `quando-diagramar.md` inclui ainda "detalhe volatil no nivel errado" e "repeticao de outro diagrama". **O gate e obrigatorio** — a escolha do tipo e a construção só prosseguem se houver valor para o leitor.

## Como aplicar dentro da skill responsável

1. Receba o alvo a documentar (uma feature, uma decisao, um fluxo) e a **lista de componentes / file paths** que o artefato ja levantou. Sem essa lista, o diagrama não tem fonte — volte ao artefato (spec / ADR / design doc).
2. **Rode o gate** (secao acima; fonte normativa em `references/quando-diagramar.md`). Se reprovar, entregue a alternativa textual (frase / lista / tabela) em vez de diagrama.
3. Aprovado o gate: se o alvo e **arquitetura**, LEIA `references/c4-model.md` e escolha o nivel (parcimonia: Context + Container por padrao; Component e Code so com justificativa). Para fluxo / estado / dados / sequencia, pule direto ao catalogo.
4. LEIA `references/mermaid-catalog.md`, escolha o tipo pelo proposito, aplique a regra de aspas / escape e as convencoes de rendering / acessibilidade.
5. Para decidir **onde** gravar (inline vs `docs/diagrams/`) e a nomenclatura, LEIA `references/integracao-sdd.md`.

> **Posição no fluxo SDD:** esta guideline é consultada pela `sdd-spec` na geração da especificação e pela `sdd-design-docs` na fase 3 de diagramas e, quando útil, no processo ADR da fase 2. A esteira principal continua `sdd-prd → sdd-spec → sdd-implement → sdd-evaluate → sdd-delivery`; Design Docs a apoia conforme a necessidade. A guideline não é uma skill ou etapa independente e não cria um fluxo separado de ADR.

## Regras (Always / Never)

Bloco consolidado, fundamentado nos padroes tecnicos C4 (c4model.com) + Mermaid (mermaid.js.org). Estas Regras (Always / Never) sao o orientações consolidadas desta guideline. Ja o GATE (deve / nao-deve, casos de fronteira, arvore de decisao) tem **fonte normativa unica em `references/quando-diagramar.md`** — o que este GUIDELINE.md mostra do gate e resumo, nao fonte concorrente. Onde uma regra Never abaixo espelha um caso do gate, a reference e a autoridade (evita o drift de motor duplo).

**Always:**

- Rodar o gate ("isto merece um diagrama?") ANTES de desenhar; se reprovar, entregar frase ou tabela.
- Tratar o **documento como fonte de verdade** e o diagrama como projecao: derivar os nodes da lista de componentes / file paths do artefato; a lista vem ANTES do diagrama (a lista e a verdade acessivel, o diagrama e a vista).
- Escolher o tipo Mermaid pelo **proposito** (arquitetura -> C4; fluxo com ramo -> flowchart; estados + eventos -> stateDiagram-v2; entidades + cardinalidade -> erDiagram; participantes + ordem temporal -> sequenceDiagram; estrutura OO critica -> classDiagram).
- Escapar corretamente no Mermaid: envolver o label em **aspas duplas** quando contiver `/ \ ( ) [ ] { } |` ou `"`; usar `#quot;` para aspas literais dentro do label e `<br/>` para quebra de linha.
- Declarar **direcao explicita** (`graph TD` / `graph LR`) e dar **titulo / legenda** ao diagrama (frontmatter `title:` ou `<Tipo> - <Feature/Escopo>`), que serve tambem de texto acessivel.
- Por padrao em arquitetura, gerar **Context + Container** (os dois niveis de maior retorno); descer para Component / Code so com justificativa de valor.
- Marcar o diagrama como **projeção revisável** e incluí-lo na revisão do artefato responsável. Reutilizar decisões e aprovações existentes; esclarecer apenas escolhas ainda abertas. Se texto e diagrama divergem, corrigir a representação ou a fonte com evidência, sem inventar fluxo.
- Distinguir revisão textual de renderização: usar o renderizador disponível quando possível e registrar indisponibilidade sem afirmar sucesso de execução.

**Never:**

- Diagramar sequencia linear trivial (A->B->C sem ramo) — e frase ou lista numerada.
- Gerar diagrama decorativo (existe so para "ficar bonito / completo", sem responder pergunta).
- Duplicar o que uma **tabela** expressa melhor (comparacoes, matriz de config, campos de uma unica entidade).
- Over-detail de codigo: desenhar classe / funcao / DTO obvio (o anti-padrao "Code diagram" que o proprio C4 desencoraja fora de componentes criticos).
- Colocar detalhe de deploy (clustering, load balancing, failover, replicas) no Container diagram — isso vai para um **deployment diagram** separado (regra C4).
- Confundir "nivel C4" com "tipo Mermaid": fluxos, sequencias e estados **nao sao niveis C4** (sao diagramas dinamicos complementares); e "container" C4 **nao e** Docker.
- Duplicar o mesmo Mermaid inline **e** em `docs/diagrams/` — extraiu para arquivo, o artefato passa a referenciar por link.
- Inventar conteudo (no fabrication): nenhum node, relacao ou estado que nao esteja ancorado na lista textual do artefato.
