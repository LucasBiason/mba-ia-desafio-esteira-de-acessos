---
name: sdd-codereview
description: "Revisa diff, PR ou branch em sessão independente de quem escreveu, a partir de spec, contrato e ADR. Confere escopo e provas de build, testes e lint, avalia lógica, arquitetura, segurança, banco e performance, e registra achados confirmados no código por severidade. Use when: revisar feature ou branch antes do merge. NÃO use para: avaliação formal de critérios de aceite com testes reais (use sdd-evaluate), reescrita ampla fora do escopo ou implementação das correções (use sdd-fix-runner). Keywords: code review, revisão de código, pr review, diff, OWASP, N+1."
domain: sdd
tags: [sdd, sdd-codereview, evaluation, harness, owasp, seguranca, report]
version: 1.0.0
risk_tier: medium
based_on: Spec-Driven Development + harness engineering (agente-revisa-agente) + OWASP/STRIDE
permissions:
  files:
    read: ["docs/**", ".harness/**", "AGENTS.md", "README*", "src/**", "app/**", "apps/**", "packages/**", "services/**", "frontend/**", "backend/**", "web/**", "lib/**", "internal/**", "tests/**", "test/**", "scripts/**", "config/**", "migrations/**", "db/**", "**/package.json", "**/pyproject.toml", "**/go.mod", "**/Cargo.toml", "**/composer.json", "**/Gemfile", "**/pom.xml", "**/*.csproj", "**/Dockerfile", "**/docker-compose*.yml", "**/compose*.yaml"]
    deny_read: [".vault/**", "**/.vault/**", ".env*", "**/.env*", "**/*.pem", "**/*.key", "**/id_rsa", "**/id_ed25519", "**/.netrc"]
    write: []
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
    allow: ["git", "ls", "find", "cat", "head", "grep", "rg"]
    deny: "*"
references:
  - references/dimensoes-review.md
  - references/seguranca-owasp-stride.md
  - references/classificacao-e-report.md
  - references/ia-no-review.md
  - references/integracao-harness.md
  - references/simplificacao.md
---

# sdd-codereview — Orquestrador de Code Review Assistido por IA (Alto Impacto)

Revisa um **diff / PR / branch** e entrega um **relatorio priorizado** de achados, numa **sessao independente** de quem escreveu o codigo. **Esta skill e um ORQUESTRADOR**: nao carrega todo o conteudo — em cada dimensao, LEIA apenas a reference pertinente (lazy-load). O objetivo e review de **alto impacto** (cacar bug real que quebra em producao), nao "assinar embaixo".

A revisão investiga bugs, segurança e aderência ao contrato e avalia duplicação e complexidade evitável. A simplificação é uma fase desta revisão. Registre cada achado com impacto e evidência e use `references/simplificacao.md` para propor a menor alteração compatível com o comportamento aprovado.

**Tres verdades que governam a skill:**

1. **Code review nao e assinar embaixo.** Aprovar sem revisar de verdade e pior do que nao ter review — cria falsa seguranca (o selo "aprovado" existe, o risco continua escondido).
2. **Quem assina e voce (humano).** A IA amplia a **capacidade** de revisar, nao transfere a **responsabilidade**. Todo achado da IA e **hipotese, nao veredito** — confirma abrindo o arquivo antes de afirmar.
3. **Nao existe codigo perfeito, existe codigo melhor.** O criterio e "facil de ler e debugar" (o plantao das 6h entende?), nao "usar o metodo mais novo do framework".

**Principio de evaluation (agente-revisa-agente):** o gerador nao se autoavalia (o agente que escreveu e "otimista patologico"). Esta skill roda como **sessao separada** (contexto independente) usando o artefato de estado — spec / contract / ADR / PRD — como referencia do que deveria ter sido feito. **Nunca a mesma sessao que implementou aprova o proprio codigo.**

**Regra de contexto:** revisar **contra** o contexto, nunca no vacuo. Sem PRD/spec/contract/ADR, a IA "revisa no vacuo", gasta token e erra. Carregue o contexto SDD da feature antes de julgar.

Resultados, hipóteses, contadores de tentativas, roteiros e provas ficam no chat ou no diretório externo confirmado da execução, fora de todos os repositórios envolvidos. Não crie relatórios ou evidências no consumidor, mesmo ignorados. Vincule o registro à revisão e aos arquivos afetados; sem destino externo acessível, informe persistência pendente. Não leia nem copie segredos para o registro.

## Fluxo

Diagrama do fluxo da skill — espelha a tabela de etapas, os gates e os aborts do corpo textual. **Fonte de verdade = o corpo textual; se divergir, o texto manda e o diagrama e corrigido na mesma mudanca** (regra anti-drift). Os gates humanos e as travas ficam sempre visiveis (losango `{}`) — sao o contrato da skill.

```mermaid
flowchart TB
    START["Alvo: diff / PR / branch<br/>+ contexto SDD (spec / contract / ADR / PRD)"] --> E1["Etapa 1: resolver diff + carregar contexto SDD"]

    subgraph SCOPE["Etapa 1 — Escopo and contexto"]
        E1 --> GSCOPE{"PR resolve so a spec?<br/>Da pra entender sem a spec?"}
        GSCOPE -->|"nao (carona / ilegivel)"| ACHSCOPE["Achado de escopo / legibilidade<br/>(carona fora de escopo vira outro PR)"]
        GSCOPE -->|"sim"| E2
        ACHSCOPE --> E2
    end

    subgraph GATES["Etapa 2 — Gates deterministicos (primeiro, baratos)"]
        E2{"Build + testes + lint + scan de secret passam?"}
        E2 -->|"nao"| WAIT["wait for author<br/>(nem entra na revisao cara)"]
    end

    E2 -->|"sim"| E3

    subgraph DIM["Etapa 3 — Revisao por dimensao (cruza guideline de stack)"]
        E3["Varrer dimensoes: legibilidade, arquitetura, reuso,<br/>erros, BANCO (N+1 / indice / transaction), perf"]
        E3 --> DELEG["Revisar por stack; delegar somente se disponível e autorizado<br/>(inclui análise de simplificação)"]
    end

    DELEG --> E4

    subgraph SEC["Etapa 4 — Seguranca (gated por risco)"]
        E4{"Endpoint publico / auth / pagamento / PII?"}
        E4 -->|"sim"| OWASP["Rodar OWASP / STRIDE"]
        E4 -->|"nao"| E5
        OWASP --> E5
    end

    subgraph CLASS["Etapa 5 — Confirmar and classificar"]
        E5["Abrir cada arquivo alterado e CONFIRMAR o achado<br/>(achado da IA e hipotese, nao veredito)"]
        E5 --> LVL["Classificar em 3 niveis:<br/>bloqueante / importante / opcional"]
    end

    LVL --> GCRIT{"Etapa 6: dominio critico?<br/>(arquitetura / seguranca / auth / dependencia / pagamento / PII)"}
    GCRIT -->|"sim"| HUMAN["Escalar para decisao humana obrigatoria<br/>(revisor nao aprova sozinho)"]
    GCRIT -->|"nao (CRUD trivial / mecanico)"| REPORT
    HUMAN --> REPORT["Relatorio priorizado + veredito<br/>(aprovado / com sugestoes / precisa correcoes)"]
    WAIT --> REPORT
```

## Regra de token economy (LEIA ISTO)

- NAO leia todas as references de uma vez. Leia a reference da dimensao **so ao entrar nela**.
- `dimensoes-review.md` ao varrer as dimensoes tecnicas; `seguranca-owasp-stride.md` **so** quando o gate de risco disparar (endpoint publico / auth / pagamento / PII); `classificacao-e-report.md` ao montar o relatorio; `ia-no-review.md` para a disciplina de IA (confirmar achado, custo, responsabilidade); `integracao-harness.md` quando a duvida e **onde isso encaixa** no fluxo.
- Contexto demais entope a janela -> compactacao -> alucinacao. Limite a revisão ao diff, aos arquivos alterados e aos contratos ou dependências que expliquem o comportamento. Se algum arquivo versionado tiver um caminho fora dos diretórios usuais, use Git sobre o caminho exato do diff; mantenha as exclusões de leitura na triagem.

## Fluxo (ordem importa)

| Etapa                               | Reference a ler ao entrar              | O que produz                                                         |
| ----------------------------------- | -------------------------------------- | -------------------------------------------------------------------- |
| 1. Escopo & contexto                | `references/integracao-harness.md`     | Diff resolvido + PRD/spec/contract/ADR carregados; escopo == critérios publicados?  |
| 2. Gates deterministicos (primeiro) | `references/ia-no-review.md`           | build + testes + lint + scan de secret; falhou -> "wait for author"  |
| 3. Revisao por dimensao             | `references/dimensoes-review.md`       | Achados por dimensao (legibilidade, arq., reuso, erros, BANCO, perf) |
| 4. Seguranca (gated por risco)      | `references/seguranca-owasp-stride.md` | OWASP/STRIDE conforme o gate de rigor                                |
| 5. Confirmar & classificar          | `references/classificacao-e-report.md` | Achados confirmados (abre o arquivo) + 3 niveis + veredito           |
| 6. Escalar critico / relatorio      | `references/ia-no-review.md`           | Dominio critico -> humano; relatorio priorizado final                |

**Por que os gates vem antes da revisao dimensional:** build / testes / lint / secret sao deterministicos (passa / nao-passa) e baratos. Se o basico ja falha, devolve como "wait for author" sem gastar julgamento. So codigo que passa nos gates merece a revisao cara.

A revisão é consultiva e permanece de leitura sobre o código, os documentos e o índice Git. Não crie tickets nem exija cards: o pedido, o PRD e os critérios publicados definem o recorte. Correções seguem para `sdd-fix-runner`; decisões de integração continuam humanas.

## GATE de escopo (etapa 1, antes de tudo)

- **O PR resolve so a spec?** Refatoracao / melhoria fora de escopo vira **outro recorte autorizado / outro PR** — nao aprovar carona. PR pequeno e reversivel revisa melhor.
- **Da pra entender o que faz sem ler a spec?** Se nao, ja e um achado de legibilidade.

## GATE de dominio critico (etapa 6, antes de aprovar)

Escalar para **decisao humana obrigatoria** (o agente revisor nao aprova sozinho): nova arquitetura, definicao de camadas / abstracoes, fluxo de produto, dependencia nova, e tudo que toca **seguranca / autenticacao / permissao / pagamento / PII**. CRUD trivial e mudanca mecanica o agente revisor resolve. Ver `references/ia-no-review.md`.

## Guidelines de stack (o codigo real vive la, nao aqui)

Ao revisar dimensoes tecnicas, cruze com o guideline da stack do diff — a skill julga o "o que" (dimensao/risco); o guideline traz o padrao concreto da linguagem:

- **python**, **fastapi** — backend Python / API.
- **react**, **typescript** — frontend.
- **secops** — checklist de seguranca aplicada (cruza com a etapa 4).
- **clean-arch** — camadas / acoplamento / dependency rule (cruza com a dimensao de arquitetura).

A skill nunca inlina codigo de stack; ela aponta o guideline pertinente. Ver `references/dimensoes-review.md`.

## Skills externas que o sdd-codereview invoca

- **Reviewers especializados por stack** — quando estiverem disponíveis e a delegação for autorizada, escolha apenas os pertinentes ao diff e consolide seus achados confirmados. Sem reviewer externo, faça a análise em sessão independente usando os guidelines da stack; não invente uma skill ou trate a ausência de um plugin como reprovação do código.
- **Simplificação interna** — quando o review detecta camada desnecessária ou complexidade sem benefício, registra a sugestão e aplica o roteiro interno de simplificação. Ver `references/integracao-harness.md`.

## Simplificação no review

Leia `references/simplificacao.md` quando o diff introduzir duplicação, estado derivável ou camada desnecessária. Registre a sugestão com impacto e prova, preservando o contrato dos chamadores.

## Como invocar

1. Receba o alvo: um diff (`git diff`), um branch, ou um PR (via MCP GitHub/ADO). Resolva e carregue o **contexto SDD** da feature (spec / contract / ADR / PRD).
2. Rode o **gate de escopo**. Depois os **gates deterministicos** (etapa 2). Falhou -> "wait for author", nem entra na revisao cara.
3. Passou -> revisao por dimensao (etapa 3) + seguranca gated (etapa 4), cruzando o guideline da stack. **Abra os arquivos alterados para confirmar cada achado** antes de reportar (reduz falso positivo). Delegue apenas quando houver reviewer pertinente disponível e autorização; preserve o parecer independente em qualquer modo.
4. Classifique cada achado em 3 niveis, escale dominio critico ao humano, entregue o **relatorio priorizado** com veredito.

> Posicao no fluxo SDD: roda **depois** do `sdd-implement` e `sdd-evaluate` (revisa o que foi implementado, contra spec/contract/ADR) e **antes** do `sdd-delivery`. Complementa o evaluator (verificacao funcional binaria) e a rubric (atributos graduais). Ver `references/integracao-harness.md`.

## Regras (Always / Never)

Bloco consolidado. O orquestrador e o ponto unico de verdade das regras — as references detalham, nao reduplicam.

**Always:**

- Revisar em **sessao independente** de quem escreveu (agente-revisa-agente); nunca o gerador aprova o proprio codigo.
- Revisar **contra o contexto** (PRD / spec / contract / ADR); sem contexto, carregar antes — nao revisar no vacuo.
- Rodar **gates deterministicos primeiro** (build / testes / lint / scan secret); so revisar a fundo o que passa.
- **Abrir o arquivo alterado e confirmar** cada achado antes de reporta-lo (achado da IA e hipotese, nao veredito).
- Cacar **bug de correcao** (o que quebra / vaza / corrompe / viola contrato); avaliar complexidade pelo roteiro interno de simplificação.
- Dar atencao redobrada a **banco de dados** (indice, consulta em loop, N+1, transaction, carregar entidade inteira) — e o que mais escapa da IA e mais caro em producao.
- Classificar cada achado em 3 niveis: **bloqueante** (vermelho, nao sobe) / **importante** (amarelo, corrige ou vira debito) / **opcional** (verde, criterio do autor).
- Escalar **dominio critico** (arquitetura / seguranca / auth / dependencia / pagamento / PII) para decisao humana.
- Escrever achado **especifico e construtivo**: trecho exato + porque quebra em producao + sugestao com exemplo; mira no codigo, nao na pessoa.
- Fechar com **veredito** (aprovado / aprovado com sugestoes / precisa correcoes) e relatorio priorizado.

**Never:**

- "Assinar embaixo" — aprovar sem revisar de verdade (pior do que nao ter review).
- Tratar sugestao da IA como veredito (ela soa confiante mesmo errada) — confirmar sempre.
- Revisar no vacuo (sem PRD / ADR / spec) ou com o repo cru inteiro na janela (entope -> alucina).
- Bloquear PR por **preferencia pessoal** ou "deixar moderno"; o criterio e legivel / debugavel, nao novo.
- Aprovar carona de refatoracao fora do escopo da spec.
- Nitpicking pessoal, critica a pessoa, comentario aberto de elogio que trava o PR.
- Deixar o agente revisor decidir sozinho em dominio critico (seguranca / auth / arquitetura / dependencia).
- Vazar segredo / PII no relatorio; expor stack / SQL de erro real do sistema no report.

## Reference Index

Lazy-load: leia a reference **so ao entrar na etapa** correspondente. Nao carregue todas de uma vez (token economy).

- `references/dimensoes-review.md` — carregar QUANDO varrer as dimensoes tecnicas (etapa 3): legibilidade, arquitetura, reuso, tratamento de erro, banco (N+1 / indice / transaction) e performance, e ao decidir qual guideline de stack cruzar.
- `references/seguranca-owasp-stride.md` — carregar QUANDO o gate de risco da etapa 4 disparar (endpoint publico / auth / pagamento / PII) e for rodar OWASP / STRIDE.
- `references/classificacao-e-report.md` — carregar QUANDO for confirmar cada achado abrindo o arquivo, classificar nos 3 niveis (bloqueante / importante / opcional) e montar o relatorio priorizado com veredito (etapa 5).
- `references/ia-no-review.md` — carregar QUANDO precisar da disciplina de IA no review (etapa 2 e 6): confirmar achado como hipotese, custo de token, responsabilidade humana e escalonamento de dominio critico.
- `references/integracao-harness.md` — carregar QUANDO a duvida for onde a skill encaixa no fluxo SDD (etapa 1): resolver o diff, carregar contexto SDD, posicao ante `sdd-implement` e `sdd-evaluate` / `sdd-delivery` e simplificação de complexidade no review.

- `references/simplificacao.md` — apoio interno carregado quando esta capacidade for necessária.
