# adr-template — o template MADR integral

> Referência interna: fornecer o template MADR e as convencoes de fidelidade para preencher um ADR. Referência de detalhe do processo ADR na fase 2 de sdd-design-docs. Formato **MADR** (Markdown Any Decision Records, adr.github.io/madr) com as raizes classicas (Context / Decision / Status / Consequences). O ADR é preenchido a partir da decisão e do trade-off na fonte confirmada (PRD, arquitetura, entrevista ou seção 3 da spec), com rastreabilidade — nunca de conteúdo inventado.

## Arquivo

Caminho: `docs/adr/ADR-NNNN-titulo-com-hifens.md`. `NNNN` = sequencial de 4 digitos com zero-padding; slug em minusculas separado por hifens. Numeracao e ordem definidas em `numbering-and-index.md`.

## Template (fiel ao MADR)

```markdown
---
status: proposed # proposed | rejected | accepted | deprecated | superseded by ADR-XXXX
date: AAAA-MM-DD # data da ultima mudanca de status
decision-makers: [quem decide]
consulted: [quem foi consultado — tem expertise] # opcional
informed: [quem e informado — so toma ciencia] # opcional
source: ../design/architecture.md # caminho relativo real da origem
source_section: "Decisões" # seção real da origem
feature: F03 # opcional, quando ligada a feature
spec: ../specs/F03-video-upload/spec.md # opcional, só se esta spec existe e é origem
spec_section: "3. Technical Decisions" # opcional, quando a origem é spec
---

# ADR-NNNN: {frase imperativa curta — "Usar X para Y"}

## Context and Problem Statement

{Descreve as forcas em jogo — tecnicas, de projeto, de negocio — em linguagem
neutra, afirmando fatos. 2 a 3 frases ou um paragrafo curto. Pode terminar com
a pergunta que o ADR responde. Referenciar a fonte real da decisão. Quando é spec, por exemplo:
"Decisao registrada na Secao 3 do spec da feature F03 (../specs/F03-video-upload/spec.md)."}

## Decision Drivers <!-- opcional -->

- {driver 1 — requisito nao-funcional, restricao, forca que empurra a escolha}
- {driver 2}

## Considered Options

- {Opcao 1}
- {Opcao 2}
- {Opcao 3}

## Decision Outcome

Opcao escolhida: "{Opcao X}", porque {justificativa que amarra a escolha aos
Decision Drivers — por que resolve o problema / e a unica que atende ao driver
decisivo / e o melhor trade-off}.

<!-- Redigir a decisao em frases completas, voz ativa: "Vamos usar..." -->

### Consequences <!-- obrigatoria p/ status accepted -->

- Positiva: {bom — o que melhora / passa a ser possivel}
- Negativa: {ruim — custo, divida, restricao nova assumida}
- Neutra: {muda o contexto sem ser claramente bom/ruim}

### Confirmation <!-- opcional -->

{Como se verifica que a implementacao respeita este ADR: revisao de arquitetura,
teste, lint de dependencias, ADR-check no CI, fitness function.}

## Pros and Cons of the Options <!-- opcional, mas forte -->

### {Opcao 1}

{descricao curta | link | exemplo}

- Bom, porque {argumento}
- Ruim, porque {argumento}
- Neutro, porque {argumento}

### {Opcao 2}

- Bom, porque {argumento}
- Ruim, porque {argumento}

## More Information <!-- opcional -->

{Evidencias adicionais, acordo do time, quando reavaliar, ADRs relacionados,
links, diagrama de apoio (Mermaid via guideline diagram-generation).
Registrar aqui `Supersedes ADR-YYYY` / `Superseded by ADR-XXXX`.}
```

## Convencoes de fidelidade (MADR)

- **Titulo** = `ADR-NNNN:` + frase imperativa curta representando problema + solucao (adaptacao ao imperativo "Usar X para Y").
- **Secoes obrigatorias minimas (MADR):** _Context and Problem Statement_, _Considered Options_, _Decision Outcome_. As demais sao opcionais.
- **Consequences** e **obrigatoria para qualquer ADR `accepted`** (regra do sdd-design-docs): uma decisao sem consequencias registradas nao agrega valor historico. Categorizar em Positiva/Negativa/Neutra (Good/Bad/Neutral do MADR).
- **Pros and Cons** usa o mesmo tripe Bom/Ruim/Neutro por opcao.
- **Voz ativa e afirmativa** na decisao ("Vamos usar...", nao "Poderia-se usar...").

## Como preencher a partir da fonte confirmada (regra de ouro)

- **Considered Options** e **Decision Outcome** vêm da fonte confirmada (decisão e trade-off) e das opções que o PRD, arquitetura, entrevista ou spec realmente discutiram. Se a fonte só registrou UMA opção e a escolha, registre-a como escolhida e cite no _Context_ que as alternativas não foram exploradas na fonte — **nao invente** opcoes concorrentes.
- **Decision Drivers** vem dos requisitos nao-funcionais / criterios de aceite que o spec e o PRD ja capturaram.
- **Consequences** vêm do trade-off explícito da fonte confirmada; expanda em Positiva/Negativa/Neutra sem acrescentar consequencia sem evidência na fonte.
- Se falta informacao para uma secao obrigatoria, isso e sinal de que a decisão ainda não está madura: resolva a lacuna na entrevista, no PRD ou na spec de origem. Não preencha com suposição.

## Diagrama de apoio (opcional)

Se a decisao e de topologia/fluxo, consulte a guideline `.harness/guidelines/diagram-generation/GUIDELINE.md` para produzir um Mermaid do "antes vs depois" e embuta em _Context and Problem Statement_ ou _More Information_. O diagrama ILUSTRA a decisao ja tomada — nao a substitui nem dispensa as secoes textuais obrigatorias.

## Saida

Um arquivo `docs/adr/ADR-NNNN-<slug>.md` preenchido. Se a decisao substitui/depreca/rejeita outra, ler `status-lifecycle.md` para preencher `status` e os campos `Supersedes`/`Superseded by`.
